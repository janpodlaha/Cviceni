/* Uloží celou aplikaci do telefonu, aby fungovala bez internetu.
   Nová verze se stáhne na pozadí a ukáže se při dalším otevření. */
const V="cviceni-684f4d1154",F=["./", "ikona-192.png", "ikona-512.png", "ikona-maska-512.png", "manifest.webmanifest", "pismo/barlow-condensed-latin-600.woff2", "pismo/barlow-condensed-latin-700.woff2", "pismo/barlow-condensed-latin-ext-600.woff2", "pismo/barlow-condensed-latin-ext-700.woff2", "pismo/barlow-latin-400.woff2", "pismo/barlow-latin-500.woff2", "pismo/barlow-latin-600.woff2", "pismo/barlow-latin-ext-400.woff2", "pismo/barlow-latin-ext-500.woff2", "pismo/barlow-latin-ext-600.woff2", "pismo/pismo.css", "postava.js", "three.min.js"];
self.addEventListener("install",e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:"reload"})))).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith("cviceni-")&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);if(e.request.method!=="GET"||u.origin!==location.origin)return;
 e.respondWith(caches.open(V).then(c=>c.match(e.request.mode==="navigate"?"./":e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)))});
