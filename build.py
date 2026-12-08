import json
from PIL import Image, ImageDraw
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
# usage: python3 build.py  → rebuilds ./site/ from board.html + landing.html (commit site/; Netlify publishes it as is)
D = os.path.join(HERE, 'site') + '/'
s = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'board.html'), encoding='utf-8').read()
T = "<title>Frank's board</title>"
assert s.count(T) == 1 and s.count('</body>') == 1
plain = s.replace(T, '<title>UrBoard</title>', 1)  # the download: the same board as one file, no install bits
s = s.replace(T, '<title>UrBoard</title>' + '<link rel="manifest" href="../manifest.webmanifest"><meta name="theme-color" content="#0b0b0f"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="UrBoard"><link rel="apple-touch-icon" href="../icon-192.png">', 1)
# installable + offline only on a real web address; the board inside Claude never gets this file
s = s.replace('</body>', "<script>if('serviceWorker' in navigator&&window.isSecureContext&&!window.claude)navigator.serviceWorker.register('../sw.js').catch(()=>{})</script></body>")
import os, shutil
os.makedirs(D + 'app', exist_ok=True)
open(D + 'app/index.html', 'w', encoding='utf-8').write(s)
open(D + 'urboard.html', 'w', encoding='utf-8').write(plain)
shutil.copy(os.path.join(HERE, 'landing.html'), D + 'index.html')
json.dump({"id": "urboard", "name": "UrBoard", "short_name": "UrBoard", "description": "UrBoard, Frank's day planner: tasks, rhythms, goals, notes and voice notes, synced through his own Supabase.", "lang": "pl", "categories": ["productivity"], "start_url": "./app/", "scope": "./", "display": "standalone", "background_color": "#0b0b0f", "theme_color": "#0b0b0f",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(D + 'manifest.webmanifest', 'w'), indent=1)
# app files: network first (updates arrive), the saved copy when offline; Supabase and other sites are never cached
open(D + 'sw.js', 'w').write("""const C='urboard-v9',F=['./','index.html','app/','app/index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))));self.clients.claim()});
// network first (updates arrive), the saved copy when offline; other sites (Supabase, Dropbox) are never cached
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put(e.request,k))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match(/\\/app\\//.test(u.pathname)?'app/index.html':'index.html'))))});
""")
for n in (192, 512):
    S = n * 4; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    for y in range(S):  # pink → violet, Candy Pop colours
        t = y / S; d.line([(0, y), (S, y)], fill=(int(255 - 70 * t), int(92 + 10 * t), int(170 + 70 * t), 255))
    w = S // 14
    for i, yy in enumerate((.33, .5, .67)):  # a little board: three rows, two ticked
        y = int(S * yy); x0 = int(S * .22)
        d.rounded_rectangle([x0, y - int(1.5 * w), x0 + 3 * w, y + int(1.5 * w)], radius=w // 2, outline='white', width=w // 2)
        if i < 2: d.line([(x0 + .7 * w, y), (x0 + 1.35 * w, y + .75 * w), (x0 + 2.4 * w, y - .85 * w)], fill='white', width=w // 2)
        d.rounded_rectangle([x0 + 4 * w, y - w // 2, int(S * .8), y + w // 2], radius=w // 2, fill=(255, 255, 255, 235 if i < 2 else 140))
    im.resize((n, n), Image.LANCZOS).save(D + f'icon-{n}.png')
# the apps check version.json to fetch a newer board by themselves; v only moves when the board itself changed
import hashlib, time
h = hashlib.sha256(plain.encode('utf-8')).hexdigest()[:16]
try: old = json.load(open(D + 'version.json'))
except Exception: old = {}
json.dump({'v': old['v'] if old.get('h') == h else int(time.time()), 'h': h}, open(D + 'version.json', 'w'))
print('built', open(D + 'version.json').read())
