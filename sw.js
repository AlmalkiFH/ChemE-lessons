// Offline support: pages are network-first (so new lessons appear);
// assets are served from cache and refreshed in the background (stale-while-revalidate).
const CACHE = 'ej-v84';
const CORE = ['./', './index.html', './assets/style.css', './assets/app.js', './manifest.webmanifest'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  // audio streams with range requests; let the browser handle it directly (Safari needs 206 responses)
  if (req.headers.has('range') || req.url.includes('/audio/') || req.url.endsWith('.mp3')) return;
  const isPage = req.mode === 'navigate' || req.url.endsWith('.json');
  if (isPage) {
    e.respondWith(fetch(req).then(r => {
      const copy = r.clone(); caches.open(CACHE).then(c => c.put(req, copy)); return r;
    }).catch(() => caches.match(req).then(r => r || caches.match('./index.html'))));
  } else {
    e.respondWith(caches.match(req).then(hit => {
      const net = fetch(req).then(r => {
        if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
        return r;
      }).catch(() => hit);
      return hit || net;
    }));
  }
});

// Lesson alerts: show the notification and open the lesson when tapped.
// Each lesson has its own tag, so a new lesson never silently replaces the last one; a duplicate of the same lesson
// replaces its earlier copy without sounding twice. After showing it, the phone sends a receipt to the alert service.
self.addEventListener('push', e => {
  let d = {}; try { d = e.data ? e.data.json() : {}; } catch (_) { d = { body: e.data && e.data.text() }; }
  const shown = self.registration.showNotification(d.title || 'ChE Mētis', {
    body: d.body || 'A new lesson is out.', icon: 'assets/icon-192.png?v=2', badge: 'assets/badge-96.png',
    tag: d.note ? 'note-' + d.note : d.lesson ? 'lesson-' + d.lesson : 'lesson', renotify: !d.retry, data: { url: d.url || './' },
  });
  const receipt = shown.then(() => d.ack && (d.lesson || d.note) ? self.registration.pushManager.getSubscription() : null)
    .then(s => s && fetch(d.ack, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(d.note ? { endpoint: s.endpoint, note: d.note } : { endpoint: s.endpoint, lesson: d.lesson }) }))
    .catch(() => {});
  e.waitUntil(Promise.all([shown, receipt]));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = new URL(e.notification.data && e.notification.data.url || './', self.registration.scope).href;
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(ws => {
    for (const w of ws) if ('focus' in w) { w.navigate ? w.navigate(url) : null; return w.focus(); }
    return clients.openWindow(url);
  }));
});
