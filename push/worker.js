// ChE Mētis push service (Cloudflare Worker, ES module).
// Bindings: KV namespace SUBS; secrets VAPID_PUBLIC, VAPID_PRIVATE (base64url raw keys), VAPID_SUBJECT (mailto: or https: URL);
// var SITE (https://almalkifh.github.io/ChemE-lessons). Cron trigger: daily, a few minutes after the lesson task.
//   POST /subscribe    body = PushSubscription JSON   -> stores it
//   POST /unsubscribe  body = { endpoint }            -> removes it
//   POST /ack          body = { endpoint, lesson } or { endpoint, note } -> the phone's receipt: the alert reached it
//   GET  /status       -> { subscribers, last, lastsend, delivery, note: { last, lastsend, delivery } }
// Delivery: each lesson and each Thursday note is alerted once, with no re-sends. Lessons come from lessons.json,
// notes from notes.json; the push Topic is base64url of 'lesson-NN' or 'note-N'.
// Only push-service hosts are accepted as endpoints, so the list cannot be abused to send requests elsewhere.

const ALLOWED_HOSTS = [/\.push\.apple\.com$/, /^fcm\.googleapis\.com$/, /\.notify\.windows\.com$/,
  /^updates\.push\.services\.mozilla\.com$/, /\.push\.services\.mozilla\.com$/];

const enc = new TextEncoder();
const b64u = {
  enc(buf) { let s = ''; for (const b of new Uint8Array(buf)) s += String.fromCharCode(b);
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); },
  dec(str) { str = str.replace(/-/g, '+').replace(/_/g, '/'); while (str.length % 4) str += '=';
    return Uint8Array.from(atob(str), c => c.charCodeAt(0)); },
};
const concat = (...a) => { const o = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of a) { o.set(x, i); i += x.length; } return o; };

async function hmac(key, data) {
  const k = await crypto.subtle.importKey('raw', key, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return new Uint8Array(await crypto.subtle.sign('HMAC', k, data));
}
async function hkdf(salt, ikm, info, len) {
  const prk = await hmac(salt, ikm);
  return (await hmac(prk, concat(info, new Uint8Array([1])))).slice(0, len);
}

// RFC 8291 (aes128gcm) payload encryption
export async function encryptPayload(sub, payload) {
  const uaPub = b64u.dec(sub.keys.p256dh), auth = b64u.dec(sub.keys.auth);
  const as = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const asPub = new Uint8Array(await crypto.subtle.exportKey('raw', as.publicKey));
  const uaKey = await crypto.subtle.importKey('raw', uaPub, { name: 'ECDH', namedCurve: 'P-256' }, false, []);
  const ecdh = new Uint8Array(await crypto.subtle.deriveBits({ name: 'ECDH', public: uaKey }, as.privateKey, 256));
  const ikm = await hkdf(auth, ecdh, concat(enc.encode('WebPush: info\0'), uaPub, asPub), 32);
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const cek = await hkdf(salt, ikm, enc.encode('Content-Encoding: aes128gcm\0'), 16);
  const nonce = await hkdf(salt, ikm, enc.encode('Content-Encoding: nonce\0'), 12);
  const key = await crypto.subtle.importKey('raw', cek, 'AES-GCM', false, ['encrypt']);
  const plain = concat(enc.encode(payload), new Uint8Array([2]));
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, key, plain));
  const rs = new Uint8Array([0, 0, 16, 0]);                 // record size 4096
  return concat(salt, rs, new Uint8Array([asPub.length]), asPub, ct);
}

// RFC 8292 VAPID JWT (ES256)
export async function vapidAuth(endpoint, env) {
  const aud = new URL(endpoint).origin;
  const pub = b64u.dec(env.VAPID_PUBLIC);
  const jwk = { kty: 'EC', crv: 'P-256', d: env.VAPID_PRIVATE, x: b64u.enc(pub.slice(1, 33)), y: b64u.enc(pub.slice(33, 65)) };
  const key = await crypto.subtle.importKey('jwk', jwk, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const head = b64u.enc(enc.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' })));
  const body = b64u.enc(enc.encode(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: env.VAPID_SUBJECT })));
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, enc.encode(`${head}.${body}`));
  return `vapid t=${head}.${body}.${b64u.enc(sig)}, k=${env.VAPID_PUBLIC}`;
}

// Free-plan budget: one invocation may make ~50 outgoing requests and use ~10 ms CPU,
// so each cron run sends to at most BATCH subscribers and the next run continues from a saved cursor.
const BATCH = 25;

// Push Topic (RFC 8030): at most 32 characters of base64url. Apple's service also rejects a Topic that is not
// decodable base64url (e.g. 'lesson-12', 9 characters, gave BadWebPushTopic), so send the label base64url-encoded.
const topicFor = label => b64u.enc(enc.encode(label)).slice(0, 32);

async function sendOne(sub, payload, env, auth, label = 'lesson') {
  const body = await encryptPayload(sub, payload), topic = topicFor(label);
  return fetch(sub.endpoint, {
    method: 'POST',
    headers: { Authorization: auth, 'Content-Encoding': 'aes128gcm',
      'Content-Type': 'application/octet-stream', TTL: '86400', Urgency: 'high', Topic: topic },
    body,
  });
}

const keyFor = async endpoint => 'sub:' + b64u.enc(await crypto.subtle.digest('SHA-256', enc.encode(endpoint))).slice(0, 32);

// Subscriptions live in KV metadata, so one list() call returns a whole batch with no per-key reads.
async function sendBatch(env, job) {
  const page = await env.SUBS.list({ prefix: 'sub:', limit: BATCH, cursor: job.cursor || undefined });
  const auths = {};
  let sent = 0, removed = 0;
  for (const k of page.keys) {
    const sub = k.metadata; if (!sub || !sub.endpoint) continue;
    try {
      const aud = new URL(sub.endpoint).origin;
      auths[aud] = auths[aud] || await vapidAuth(sub.endpoint, env);      // one signature per push service per run
      const r = await sendOne(sub, job.payload, env, auths[aud], job.note ? `note-${job.note}` : `lesson-${job.lesson}`);
      job.codes = job.codes || {}; job.codes[r.status] = (job.codes[r.status] || 0) + 1;
      if (!r.ok && !job.err) job.err = (r.status + ' ' + (await r.text()).slice(0, 200));
      if (r.status === 404 || r.status === 410) { (job.dead = job.dead || []).push(k.name); removed++; }   // delete after the pass
      else if (r.ok) sent++;
    } catch (e) { job.err = job.err || ('exception ' + String(e).slice(0, 200)); }   // keep it; next lesson will retry
  }
  job.sent = (job.sent || 0) + sent; job.removed = (job.removed || 0) + removed;
  if (page.list_complete) {
    for (const name of job.dead || []) await env.SUBS.delete(name);
    const now = new Date().toISOString();
    const rep = { ...(job.note ? { note: job.note } : { lesson: job.lesson }), at: now, sent: job.sent, removed: job.removed, codes: job.codes || {}, err: job.err || null };
    await env.SUBS.put(job.note ? 'lastnotesend' : 'lastsend', JSON.stringify(rep));
    await env.SUBS.delete('job'); return { done: true, ...rep };
  }
  job.cursor = page.cursor; await env.SUBS.put('job', JSON.stringify(job));
  return { done: false, sent: job.sent };
}

// Alert text: title = lesson number and title; body = one-line hook, then read and listen times.
function alertFor(l, nn, env) {
  const bits = [];
  if (l.read_min) bits.push(`${l.read_min} min read`);
  const hook = l.teaser || '';
  return { title: `L${nn} · ${l.title}`, body: [hook, bits.join(' · ')].filter(Boolean).join('\n'),
           url: `${env.SITE}/lessons/L${nn}.html`, lesson: l.number, ack: env.ALERTS_URL ? `${env.ALERTS_URL}/ack` : undefined };
}

// Thumb Rule alert ("note" in the code): title = its number and its subject; body = one short line on the point, then the read time.
function noteAlertFor(n, env) {
  const nnn = String(n.number).padStart(3, '0');
  return { title: `Thumb Rule ${n.number} · ${n.alert_title || n.title}`, body: [n.teaser || n.subtitle || '', n.read_min ? `${n.read_min} min read` : ''].filter(Boolean).join('\n'),
           url: `${env.SITE}/notes/N${nnn}.html`, note: n.number, ack: env.ALERTS_URL ? `${env.ALERTS_URL}/ack` : undefined };
}

// A new note is alerted once. Notes start at 1, so with no 'lastnote' recorded the first note is still sent.
async function noteTick(env) {
  const r = await fetch(`${env.SITE}/notes.json?t=${Date.now()}`, { cf: { cacheTtl: 0 } });
  if (!r.ok) return { notes: `site ${r.status}` };
  const list = await r.json();
  if (!list.length) return { notes: 'none' };
  const latest = list.reduce((a, b) => (b.number > a.number ? b : a));
  const last = Number(await env.SUBS.get('lastnote') || 0);
  if (latest.number <= last) return { nothing_new: last };
  await env.SUBS.put('lastnote', String(latest.number));           // claim it before sending, so it is sent once
  return sendBatch(env, { note: latest.number, cursor: null, sent: 0, removed: 0, payload: JSON.stringify(noteAlertFor(latest, env)) });
}

async function tick(env) {
  const pending = await env.SUBS.get('job', 'json');
  if (pending) return sendBatch(env, pending);                      // finish the current lesson first
  const r = await fetch(`${env.SITE}/lessons.json?t=${Date.now()}`, { cf: { cacheTtl: 0 } });
  if (!r.ok) return { error: `site ${r.status}` };
  const list = await r.json();
  const latest = list.reduce((a, b) => (b.number > a.number ? b : a));
  const last = Number(await env.SUBS.get('last') || 0);
  if (!last) { await env.SUBS.put('last', String(latest.number)); return { primed: latest.number }; }
  if (latest.number <= last) return noteTick(env);                // no new lesson: look for a new note
  const nn = String(latest.number).padStart(2, '0');
  const job = { lesson: latest.number, cursor: null, sent: 0, removed: 0,
    payload: JSON.stringify(alertFor(latest, nn, env)) };
  await env.SUBS.put('last', String(latest.number));               // claim it before sending, so it is sent once
  return sendBatch(env, job);
}

const cors = env => ({ 'Access-Control-Allow-Origin': new URL(env.SITE).origin, 'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type', 'Content-Type': 'application/json' });
const json = (env, obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: cors(env) });

export { tick };
export default {
  async fetch(req, env) {
    const { pathname } = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(env) });
    if (req.method === 'GET' && pathname === '/status') {
      let n = 0, cursor; do { const p = await env.SUBS.list({ prefix: 'sub:', cursor }); n += p.keys.length; cursor = p.list_complete ? null : p.cursor; } while (cursor);
      const last = Number(await env.SUBS.get('last') || 0);
      const acks = []; let c2; do { const p = await env.SUBS.list({ prefix: `ack:${last}:`, cursor: c2 });
        for (const k of p.keys) acks.push(k.metadata && k.metadata.at); c2 = p.list_complete ? null : p.cursor; } while (c2);
      acks.sort();
      const lastnote = Number(await env.SUBS.get('lastnote') || 0);
      const nacks = []; let c3; do { const p = await env.SUBS.list({ prefix: `nack:${lastnote}:`, cursor: c3 });
        for (const k of p.keys) nacks.push(k.metadata && k.metadata.at); c3 = p.list_complete ? null : p.cursor; } while (c3);
      nacks.sort();
      return json(env, { subscribers: n, last, sending: !!(await env.SUBS.get('job')), lastsend: await env.SUBS.get('lastsend', 'json'),
        delivery: { lesson: last, received: acks.length, first_received: acks[0] || null, last_received: acks[acks.length - 1] || null },
        note: { last: lastnote, lastsend: await env.SUBS.get('lastnotesend', 'json'),
          delivery: { note: lastnote, received: nacks.length, first_received: nacks[0] || null, last_received: nacks[nacks.length - 1] || null } } });
    }
    if (req.method !== 'POST') return json(env, { error: 'not found' }, 404);
    let body; try { body = await req.json(); } catch { return json(env, { error: 'bad json' }, 400); }
    let host; try { host = new URL(body.endpoint).hostname; } catch { return json(env, { error: 'bad endpoint' }, 400); }
    if (!ALLOWED_HOSTS.some(rx => rx.test(host))) return json(env, { error: 'endpoint not allowed' }, 400);
    const k = await keyFor(body.endpoint);
    if (pathname === '/subscribe') {
      if (!body.keys || !body.keys.p256dh || !body.keys.auth) return json(env, { error: 'missing keys' }, 400);
      const sub = { endpoint: body.endpoint, keys: { p256dh: body.keys.p256dh, auth: body.keys.auth } };
      if (JSON.stringify(sub).length > 1000) return json(env, { error: 'too large' }, 400);
      await env.SUBS.put(k, '1', { metadata: sub });
      return json(env, { ok: true });
    }
    if (pathname === '/unsubscribe') { await env.SUBS.delete(k); return json(env, { ok: true }); }
    if (pathname === '/ack') {                        // receipt from the phone's service worker
      const isNote = body.note != null, num = Number(isNote ? body.note : body.lesson);
      const max = Number(await env.SUBS.get(isNote ? 'lastnote' : 'last') || 0);
      if (!Number.isInteger(num) || num < 1 || num > max) return json(env, { error: isNote ? 'bad note' : 'bad lesson' }, 400);
      const ak = `${isNote ? 'nack' : 'ack'}:${num}:${k}`;
      if (await env.SUBS.get(ak)) return json(env, { ok: true, dup: true });
      if (!(await env.SUBS.getWithMetadata(k)).metadata) return json(env, { error: 'not subscribed' }, 404);
      await env.SUBS.put(ak, '1', { metadata: { at: new Date().toISOString() }, expirationTtl: 60 * 864e2 });
      return json(env, { ok: true });
    }
    if (pathname === '/test') {                       // test alert to the caller's own, already-registered phone
      const rec = await env.SUBS.getWithMetadata(k);
      if (!rec.metadata) return json(env, { error: 'not subscribed' }, 404);
      if (await env.SUBS.get('t:' + k)) return json(env, { error: 'wait a few minutes' }, 429);
      await env.SUBS.put('t:' + k, '1', { expirationTtl: 300 });
      const payload = JSON.stringify({ title: 'ChE Mētis', body: 'Test alert: lesson notifications are working.', url: env.SITE + '/' });
      const r = await sendOne(rec.metadata, payload, env, await vapidAuth(rec.metadata.endpoint, env));
      return json(env, { ok: r.ok, status: r.status }, r.ok ? 200 : 502);
    }
    return json(env, { error: 'not found' }, 404);
  },
  async scheduled(event, env, ctx) { ctx.waitUntil(tick(env)); },
};
