// Service worker: makes the app work offline and delivers updates.
// To release an update: change the files, bump VERSION in build_pwa.py, rebuild, upload.
const VERSION = '1.3.1-9f020dea31';
const CACHE = 'rubik-' + VERSION;
const FILES = [
 "./",
 "index.html",
 "manifest.webmanifest",
 "fonts.css",
 "fonts/be-vietnam-pro-latin-400-normal.woff2",
 "fonts/be-vietnam-pro-latin-500-normal.woff2",
 "fonts/be-vietnam-pro-latin-700-normal.woff2",
 "fonts/be-vietnam-pro-latin-800-normal.woff2",
 "fonts/be-vietnam-pro-latin-ext-400-normal.woff2",
 "fonts/be-vietnam-pro-latin-ext-500-normal.woff2",
 "fonts/be-vietnam-pro-latin-ext-700-normal.woff2",
 "fonts/be-vietnam-pro-latin-ext-800-normal.woff2",
 "fonts/be-vietnam-pro-vietnamese-400-normal.woff2",
 "fonts/be-vietnam-pro-vietnamese-500-normal.woff2",
 "fonts/be-vietnam-pro-vietnamese-700-normal.woff2",
 "fonts/be-vietnam-pro-vietnamese-800-normal.woff2",
 "icons/apple-touch-icon.png",
 "icons/favicon-32.png",
 "icons/icon-192.png",
 "icons/icon-512.png",
 "icons/maskable-192.png",
 "icons/maskable-512.png",
 "vendor/three.min.js",
 "vendor/cube.js",
 "vendor/solve.js"
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('rubik-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  e.respondWith(
    caches.match(req, {ignoreSearch: true}).then(hit => hit ||
      fetch(req).catch(() => req.mode === 'navigate' ? caches.match('index.html') : Response.error()))
  );
});
