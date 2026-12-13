const CACHE = "lektorsky-zapisnik-static-v2";
const ASSETS = ["/static/app.css", "/static/app.js", "/static/vendor/htmx.min.js", "/static/fonts/nunito-sans-v15-latin-ext-600.woff2", "/static/fonts/open-sans-v40-latin-ext-regular.woff2", "/static/brand/digitalni-lektori.svg", "/static/brand/star.webp", "/static/brand/books.webp", "/static/brand/logo.png", "/static/brand/app-icon.svg", "/static/offline.html"];
self.addEventListener("install", event => event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(ASSETS))));
self.addEventListener("activate", event => event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith("lektorsky-zapisnik-static-") && key !== CACHE).map(key => caches.delete(key)))).then(() => self.clients.claim())));
self.addEventListener("fetch", event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== self.location.origin) return;
  // Never cache authenticated HTML, API responses, exports or financial mutations.
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(caches.open(CACHE).then(async cache => {
      const cached = await cache.match(request);
      const network = fetch(request).then(response => {
        if (response.ok) cache.put(request, response.clone());
        return response;
      });
      if (cached) { event.waitUntil(network.catch(() => {})); return cached; }
      return network;
    }));
  } else if (request.mode === "navigate") {
    event.respondWith(fetch(request).catch(() => caches.match("/static/offline.html")));
  }
});
