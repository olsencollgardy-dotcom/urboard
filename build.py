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
s = s.replace(T, '<title>UrBoard</title>' + '<link rel="manifest" href="../manifest.webmanifest"><meta name="theme-color" content="#0f0d0c"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="UrBoard"><link rel="apple-touch-icon" href="../icon-192.png">', 1)
# installable + offline only on a real web address; the board inside Claude never gets this file
s = s.replace('</body>', "<script>if('serviceWorker' in navigator&&window.isSecureContext&&!window.claude)navigator.serviceWorker.register('../sw.js').catch(()=>{})</script></body>")
import os, shutil
os.makedirs(D + 'app', exist_ok=True)
open(D + 'app/index.html', 'w', encoding='utf-8').write(s)
open(D + 'urboard.html', 'w', encoding='utf-8').write(plain)
shutil.copy(os.path.join(HERE, 'landing.html'), D + 'index.html')
shutil.copy(os.path.join(HERE, 'og.png'), D + 'og.png')  # the picture a shared link shows (tests/og_image.py makes it)
json.dump({"id": "urboard", "name": "UrBoard", "short_name": "UrBoard", "description": "UrBoard, Frank's day planner: tasks, rhythms, goals, notes and voice notes, synced through his own Supabase.", "lang": "pl", "categories": ["productivity"], "start_url": "./app/", "scope": "./", "display": "standalone", "background_color": "#0f0d0c", "theme_color": "#0f0d0c",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(D + 'manifest.webmanifest', 'w'), indent=1)
# app files: network first (updates arrive), the saved copy when offline; Supabase and other sites are never cached
open(D + 'sw.js', 'w').write("""const C='urboard-v10',F=['./','index.html','app/','app/index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))));self.clients.claim()});
// network first (updates arrive), the saved copy when offline; other sites (Supabase, Dropbox) are never cached
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put(e.request,k))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match(/\\/app\\//.test(u.pathname)?'app/index.html':'index.html'))))});
""")
# app icon: three progress rings (red, green, blue) on near-black, like Today's rings; full-bleed square so phones can mask it
import math
def rings(S, bg=(11, 11, 15, 255), k=1.0):
    S4 = S * 4; im = Image.new('RGBA', (S4, S4), bg); d = ImageDraw.Draw(im); c = S4 / 2; w = S4 * .085 * k
    for r, col, end in ((.34, (255, 55, 95), 250), (.245, (48, 209, 88), 200), (.15, (10, 132, 255), 290)):
        R = S4 * r * k; bb = [c - R, c - R, c + R, c + R]; d.ellipse(bb, outline=(tuple(int(col[i] * .24 + bg[i] * .76) for i in range(3)) + (255,)) if bg[3] else col + (60,), width=int(w)); d.arc(bb, -90, end - 90, fill=col + (255,), width=int(w))
        for a in (-90, end - 90):  # round caps
            x, y = c + math.cos(math.radians(a)) * (R - w / 2), c + math.sin(math.radians(a)) * (R - w / 2); d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col + (255,))
    return im.resize((S, S), Image.LANCZOS)
for n in (192, 512):
    rings(n).save(D + f'icon-{n}.png')
# Windows: a rounded square (smooth, anti-aliased corners, transparent outside) and an .ico with every size Windows shows
def winicon(S):
    S4 = S * 4; base = rings(S4, k=.9); m = Image.new('L', (S4, S4), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, S4 - 1, S4 - 1], radius=int(S4 * .225), fill=255)
    out = Image.new('RGBA', (S4, S4), (0, 0, 0, 0)); out.paste(base, (0, 0), m); return out.resize((S, S), Image.LANCZOS)
W = winicon(1024); W.resize((512, 512), Image.LANCZOS).save(D + 'icon-win.png')
W.save(D + 'icon-win.ico', sizes=[(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (96, 96), (128, 128), (256, 256)])
# Mac: the same rounded square inside the usual Dock margin (824 of 1024), so it sits the size of other Mac icons
M = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); M.paste(W.resize((824, 824), Image.LANCZOS), (100, 100)); M.save(D + 'icon-mac.png')
# Windows 10 Start tiles (UrBoard.VisualElementsManifest.xml): without these logos Windows ignores the manifest's dark plate
T = os.path.join(HERE, 'native', 'windows', 'VisualElements') + '/'
if os.path.isdir(T):
    for n, S, k, cy in (('Logo', 150, .35, .45), ('SmallLogo', 70, .55, .5)):
        L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); s = round(S * k); L.paste(W.resize((s, s), Image.LANCZOS), (round((S - s) / 2), round(S * cy - s / 2))); L.save(T + n + '.png')
A = os.path.join(HERE, 'native', 'android', 'assets') + '/'  # the Android app's icon (adaptive: rings in the middle, plain background)
if os.path.isdir(A):
    rings(1024).save(A + 'icon-only.png'); rings(1024, bg=(0, 0, 0, 0), k=.72).save(A + 'icon-foreground.png'); Image.new('RGBA', (1024, 1024), (11, 11, 15, 255)).save(A + 'icon-background.png')
# the apps check version.json to fetch a newer board by themselves; v only moves when the board itself changed
import hashlib, time
h = hashlib.sha256(plain.encode('utf-8')).hexdigest()[:16]
try: old = json.load(open(D + 'version.json'))
except Exception: old = {}
json.dump({'v': old['v'] if old.get('h') == h else int(time.time()), 'h': h}, open(D + 'version.json', 'w'))
V = json.load(open(D + 'version.json'))['v']
for f in ('app/index.html', 'urboard.html'):  # the board knows which version it is (Settings › More), without changing the hash above
    x = open(D + f, encoding='utf-8').read(); open(D + f, 'w', encoding='utf-8').write(x.replace('const BV=0/*build*/', 'const BV=%d/*build*/' % V, 1))
print('built', open(D + 'version.json').read())
