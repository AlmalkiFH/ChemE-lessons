// Daily ChE push service (Cloudflare Worker, ES module).
// Bindings: KV namespace SUBS; secrets VAPID_PUBLIC, VAPID_PRIVATE (base64url raw keys), VAPID_SUBJECT (mailto: or https: URL);
// var SITE (https://fahad9022.github.io/ChemE-lessons). Cron trigger: daily, a few minutes after the lesson task.
//   POST /subscribe    body = PushSubscription JSON   -> stores it
//   POST /unsubscribe  body = { endpoint }            -> removes it
//   GET  /status                                     -> { subscribers, last }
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

async function sendOne(sub, payload, env) {
  const body = await encryptPayload(sub, payload);
  return fetch(sub.endpoint, {
    method: 'POST',
    headers: { Authorization: await vapidAuth(sub.endpoint, env), 'Content-Encoding': 'aes128gcm',
      'Content-Type': 'application/octet-stream', TTL: '86400', Urgency: 'normal', Topic: 'lesson' },
    body,
  });
}

const keyFor = async endpoint => 'sub:' + b64u.enc(await crypto.subtle.digest('SHA-256', enc.encode(endpoint))).slice(0, 32);

async function listSubs(env) {
  const out = []; let cursor;
  do {
    const r = await env.SUBS.list({ prefix: 'sub:', cursor });
    for (const k of r.keys) { const v = await env.SUBS.get(k.name, 'json'); if (v) out.push([k.name, v]); }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  return out;
}

async function broadcast(env, lesson) {
  const payload = JSON.stringify({
    title: `New lesson ${String(lesson.number).padStart(2, '0')}`,
    body: lesson.title,
    url: `${env.SITE}/lessons/L${String(lesson.number).padStart(2, '0')}.html`,
  });
  let sent = 0, removed = 0;
  for (const [name, sub] of await listSubs(env)) {
    try {
      const r = await sendOne(sub, payload, env);
      if (r.status === 404 || r.status === 410) { await env.SUBS.delete(name); removed++; }
      else if (r.ok) sent++;
    } catch (e) { /* keep subscription; try again next lesson */ }
  }
  return { sent, removed };
}

async function checkForNewLesson(env, force = false) {
  const r = await fetch(`${env.SITE}/lessons.json?t=${Date.now()}`, { cf: { cacheTtl: 0 } });
  if (!r.ok) return { error: `site ${r.status}` };
  const list = await r.json();
  const latest = list.reduce((a, b) => (b.number > a.number ? b : a));
  const last = Number(await env.SUBS.get('last') || 0);
  if (!last && !force) { await env.SUBS.put('last', String(latest.number)); return { primed: latest.number }; }
  if (latest.number <= last && !force) return { nothing_new: last };
  const res = await broadcast(env, latest);
  await env.SUBS.put('last', String(latest.number));
  return { lesson: latest.number, ...res };
}

const cors = env => ({ 'Access-Control-Allow-Origin': new URL(env.SITE).origin, 'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type', 'Content-Type': 'application/json' });
const json = (env, obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: cors(env) });

export default {
  async fetch(req, env) {
    const { pathname } = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(env) });
    if (req.method === 'GET' && pathname === '/status') {
      const n = (await env.SUBS.list({ prefix: 'sub:' })).keys.length;
      return json(env, { subscribers: n, last: Number(await env.SUBS.get('last') || 0) });
    }
    if (req.method !== 'POST') return json(env, { error: 'not found' }, 404);
    let body; try { body = await req.json(); } catch { return json(env, { error: 'bad json' }, 400); }
    let host; try { host = new URL(body.endpoint).hostname; } catch { return json(env, { error: 'bad endpoint' }, 400); }
    if (!ALLOWED_HOSTS.some(rx => rx.test(host))) return json(env, { error: 'endpoint not allowed' }, 400);
    const k = await keyFor(body.endpoint);
    if (pathname === '/subscribe') {
      if (!body.keys || !body.keys.p256dh || !body.keys.auth) return json(env, { error: 'missing keys' }, 400);
      await env.SUBS.put(k, JSON.stringify({ endpoint: body.endpoint, keys: { p256dh: body.keys.p256dh, auth: body.keys.auth } }));
      return json(env, { ok: true });
    }
    if (pathname === '/unsubscribe') { await env.SUBS.delete(k); return json(env, { ok: true }); }
    return json(env, { error: 'not found' }, 404);
  },
  async scheduled(event, env, ctx) { ctx.waitUntil(checkForNewLesson(env)); },
};
