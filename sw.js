// Saves the guide on the device so it opens with no internet.
// Only touches caches that start with "ootq-taner-" (other apps share this web address).
const VERSION = 'ootq-taner-75176264';
const FILES = ['./', './index.html', './data.js', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'no-cache'})))));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('ootq-taner-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('message', e => { if (e.data === 'SKIP_WAITING') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  const path = new URL(req.url).pathname;
  // Only the app's own page is answered with the saved app (not other files in this folder).
  if (req.mode === 'navigate' && (path.endsWith('/') || path.endsWith('/index.html'))) {
    e.respondWith(caches.match('./index.html', {cacheName: VERSION}).then(r => r || fetch(req)));
    return;
  }
  e.respondWith(caches.match(req, {cacheName: VERSION, ignoreSearch: true}).then(r => r || fetch(req)));
});
