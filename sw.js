// 画面は毎回新しいものを取りに行き、つながらないときだけ前に開いた画面を出す。記録の送受信には触らない
const C='athome-1',SHELL=['./','app.webmanifest','icon/192.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('athome-')&&x!=C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!='GET')return;
 if(q.mode=='navigate'&&u.origin==location.origin)return e.respondWith((async()=>{const c=await caches.open(C);try{const r=await fetch(q,{cache:'no-cache'});if(r.ok)e.waitUntil(c.put('./',r.clone()));return r}catch(x){return await c.match('./')||Promise.reject(x)}})());
 const own=u.origin==location.origin&&/\/(man|icon)\//.test(u.pathname),lib=['fonts.googleapis.com','fonts.gstatic.com','cdnjs.cloudflare.com'].includes(u.hostname);if(!own&&!lib)return;
 e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(q);if(h)return h;const r=await fetch(q);if(r.ok||r.type=='opaque')e.waitUntil(c.put(q,r.clone()).catch(()=>{}));return r})())});
