// Rx ワークベンチ service worker
const VERSION = "rx-v7";
const SHELL = ["./", "./index.html", "./pmda.json", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// 通信があれば最新を取り、3秒で返らなければ保存版を使う
function networkFirst(req) {
  return caches.open(VERSION).then(cache => {
    const net = fetch(req, { cache: "no-cache" }).then(res => { if (res && res.ok) cache.put(req, res.clone()); return res; });
    const timeout = new Promise(r => setTimeout(r, 3000)).then(() => cache.match(req, { ignoreSearch: true }));
    return Promise.race([net.catch(() => cache.match(req, { ignoreSearch: true })), timeout.then(m => m || net)])
      .then(res => res || cache.match("./index.html"));
  });
}
// フォント・アイコンは保存版を優先
function cacheFirst(req) {
  return caches.open(VERSION).then(cache => cache.match(req).then(hit => hit || fetch(req).then(res => {
    if (res && (res.ok || res.type === "opaque")) cache.put(req, res.clone());
    return res;
  })));
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    if (req.mode === "navigate" || url.pathname.endsWith("/index.html") || url.pathname.endsWith("/pmda.json")) { e.respondWith(networkFirst(req.mode === "navigate" ? new Request("./index.html") : req)); return; }
    e.respondWith(cacheFirst(req)); return;
  }
  if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") { e.respondWith(cacheFirst(req)); return; }
  // PMDA の PDF などは保存せずそのまま通信
});
