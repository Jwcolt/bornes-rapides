// Auteur : Claude (2026-12-23). Cache minimal de l'interface ; les données (data/) restent réseau d'abord.
const C="bornes-v7";
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(["./","index.html"]))));
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);if(u.pathname.includes("/data/"))return;
 e.respondWith(fetch(e.request,{cache:"no-store"}).catch(()=>caches.match(e.request)))});
