// 인터넷이 되면 항상 새 화면, 안 되면 저장해 둔 화면
const C='hm-web';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','manifest.webmanifest','icon-192.png','app-5.10.20-3a910e46.enc'])))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
const put=async(q,r)=>{const c=await caches.open(C),k=q.mode==='navigate'?'./':q.url;if(k.includes('.enc'))for(const o of await c.keys())if(o.url.includes('.enc')&&o.url!==k)await c.delete(o);await c.put(k,r)};
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||/\/(invite|passkey|google|privacy|terms|social|talk)\//.test(u.pathname)||u.origin!==location.origin||!u.pathname.startsWith(new URL('./',location).pathname))return;
  e.respondWith(fetch(e.request,e.request.mode==='navigate'?{}:{cache:'no-cache'}).then(r=>{if(r.ok)e.waitUntil(put(e.request,r.clone()));return r}).catch(()=>caches.match(e.request.mode==='navigate'?'./':e.request).then(m=>m||Response.error())))});
