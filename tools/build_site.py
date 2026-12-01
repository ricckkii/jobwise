# Builds the standalone site from the artifact page (yardstick.html) into site/
import json,hashlib,shutil
body=open('yardstick.html').read()
ver=hashlib.sha1(body.encode()).hexdigest()[:8]
head='''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#1B3263">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Jobwise">
<meta name="description" content="Know if a job pays before you take it. Your data stays on your phone.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>:root{color-scheme:light}body{margin:0;font:14px system-ui,-apple-system,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>
</head><body>
'''
tail='''
<script>if('serviceWorker' in navigator){window.addEventListener('load',()=>{navigator.serviceWorker.register('sw.js').catch(()=>{})})}</script>
</body></html>
'''
open('site/index.html','w').write(head+body+tail)
json.dump({"name":"Jobwise","short_name":"Jobwise","description":"Know if a job pays before you take it.","start_url":"./","scope":"./","display":"standalone","background_color":"#EEF0F4","theme_color":"#1B3263",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open('site/manifest.webmanifest','w'),indent=1)
open('site/sw.js','w').write('''// Jobwise offline support. Caches the app itself; never sees or stores your data (that lives in the browser's storage on this device).
const CACHE='jobwise-%s';
const SHELL=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  // gas prices and the page itself: try the network first so updates arrive, fall back to cache offline
  if(u.pathname.endsWith('gas.json')||e.request.mode==='navigate'){
    e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(CACHE).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))));
    return;
  }
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
'''%ver)
shutil.copy('gas.json','site/gas.json')
open('site/README.md','w').write('''# Jobwise

Know if a job pays before you take it. A single-page app for small service businesses.

- All data stays in the browser on the user's device (localStorage + IndexedDB). Nothing is sent to any server; there is no analytics.
- `gas.json` holds the EIA weekly average retail gas prices and is refreshed weekly.
- Open on a phone and use "Add to Home Screen" to install it.
''')
print('built',ver)
