// オフラインでも動くようにする簡易Service Worker
// ページ本体は通信を優先し、つながらないときだけ保存済みのものを使う。VERSION は build.py が自動で更新する
const VERSION = "joho1-e183732e0c";
const FILES = ["./", "./index.html", "./manifest.json", "./icon-192.png", "./icon-512.png", "./icon-180.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(FILES.map((f) => new Request(f, { cache: "reload" })))));
  self.skipWaiting();
});

// 同じドメインにある別アプリのキャッシュは消さない（joho1- で始まるものだけ整理する）
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k.startsWith("joho1-") && k !== VERSION).map((k) => caches.delete(k))))
  );
  self.clients.claim();
});

const cached = (req) => caches.open(VERSION).then((c) => c.match(req, { ignoreSearch: true }));

async function page(req) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 4000); // 電波が弱いときは4秒で保存済みに切り替える
  try {
    const r = await fetch(req.url, { cache: "no-cache", signal: ctl.signal });
    if (r.ok) return r;
    return (await cached("./index.html")) || r;
  } catch (err) {
    return (await cached("./index.html")) || Response.error();
  } finally {
    clearTimeout(timer);
  }
}

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.registration.scope)) return;
  if (e.request.mode === "navigate") e.respondWith(page(e.request));
  else e.respondWith(cached(e.request).then((r) => r || fetch(e.request)));
});
