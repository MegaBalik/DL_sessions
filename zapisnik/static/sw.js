const cacheName="zapisnik-public-v1";
const fallback="/static/offline.html";
self.addEventListener("install",e=>e.waitUntil(caches.open(cacheName).then(c=>c.addAll([
  fallback,"/static/fonts/fonts.css","/static/fonts/NunitoSans-Bold.ttf","/static/modra-empty.webp"
]))));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(keys=>Promise.all(
  keys.filter(k=>k.startsWith("zapisnik-public-")&&k!==cacheName).map(k=>caches.delete(k))
)).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{
  const r=e.request,url=new URL(r.url);
  if(r.method!=="GET"||url.origin!==self.location.origin)return;
  if(url.pathname.startsWith("/static/")){
    e.respondWith(fetch(r).catch(()=>caches.match(r)));
  }else if(r.mode==="navigate"){
    e.respondWith(fetch(r).catch(()=>caches.match(fallback)));
  }
});
