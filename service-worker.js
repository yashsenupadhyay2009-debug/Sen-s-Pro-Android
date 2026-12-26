const CACHE='senspro-v4-icon';
const ASSETS=['./','./index.html','./style.css','./app.js','./manifest.json','./icon.svg','./icon.png','./icon-192.png','./icon-512.png'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 const url=new URL(event.request.url);
 if(event.request.method==='POST'&&url.pathname.endsWith('/share-target/')){
  event.respondWith((async()=>{try{const data=await event.request.formData();const files=data.getAll('files');const file=files.find(f=>f&&f.name&&f.name.toLowerCase().endsWith('.senpro'));if(file){const cache=await caches.open(CACHE);await cache.put('./__incoming_senpro__',new Response(await file.arrayBuffer(),{headers:{'Content-Type':'application/octet-stream','X-File-Name':encodeURIComponent(file.name)}}));}return Response.redirect('./?shared=1',303)}catch(e){return Response.redirect('./?shared-error=1',303)}})());return;
 }
 if(event.request.method!=='GET')return;
 event.respondWith(caches.match(event.request).then(cached=>cached||fetch(event.request).then(response=>{if(response.ok&&(url.origin===location.origin||url.hostname==='cdn.sheetjs.com')){const copy=response.clone();caches.open(CACHE).then(c=>c.put(event.request,copy))}return response}).catch(()=>caches.match('./index.html'))));
});
