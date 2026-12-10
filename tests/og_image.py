# Makes og.png, the picture a shared link shows (1200×630): the page's black, its rings and its headline. Run it again if the headline changes:
#   python3 tests/og_image.py   → og.png in the repo root (build.py copies it into site/)
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'og.png')
def ring(r, col, pct, w):
    base = f'cx="100" cy="100" r="{r}" fill="none" stroke-width="{w}"'
    return (f'<circle {base} stroke="{col}" stroke-opacity=".22"/>'
            f'<circle {base} stroke="{col}" stroke-linecap="round" pathLength="100" stroke-dasharray="{pct} 100" transform="rotate(-90 100 100)"/>')
RINGS = ring(84, '#ff375f', 69, 22) + ring(59, '#30d158', 56, 22) + ring(34, '#0a84ff', 81, 22)
ICON = '<svg width="56" height="56" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#0b0b0f" stroke="#2a2326"/><g fill="none" stroke-width="5.4" stroke-linecap="round" transform="rotate(-90 32 32)"><circle cx="32" cy="32" r="21.8" stroke="#ff375f" pathLength="100" stroke-dasharray="69 100"/><circle cx="32" cy="32" r="15.7" stroke="#30d158" pathLength="100" stroke-dasharray="56 100"/><circle cx="32" cy="32" r="9.6" stroke="#0a84ff" pathLength="100" stroke-dasharray="81 100"/></g></svg>'
HTML = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800&display=swap" rel="stylesheet"><style>
html,body{{margin:0;width:1200px;height:630px;background:#000;color:#f7f2f2;font-family:Inter,system-ui,sans-serif;overflow:hidden}}
.w{{position:absolute;inset:0;padding:70px 84px;display:flex;flex-direction:column;justify-content:space-between}}
.logo{{display:flex;align-items:center;gap:18px;font-size:36px;font-weight:700;letter-spacing:-.02em}}
h1{{font-size:128px;line-height:.92;letter-spacing:-.05em;font-weight:800;margin:0;max-width:660px}}
p{{font-size:31px;color:#ab9da0;margin:0;font-weight:500;letter-spacing:-.01em}}
.r{{position:absolute;right:-110px;top:50%;width:590px;height:590px;transform:translateY(-50%)}}
</style></head><body><svg class="r" viewBox="0 0 200 200">{RINGS}</svg>
<div class="w"><div class="logo">{ICON}UrBoard</div><h1>Jedno zadanie naraz.</h1><p>Plan dnia na telefonie, komputerze i w Claude.</p></div></body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch(); x = b.new_page(viewport={'width': 1200, 'height': 630})
    x.set_content(HTML); x.wait_for_timeout(1500); x.evaluate('document.fonts.ready'); x.wait_for_timeout(300)
    print('font:', x.evaluate("document.fonts.check('800 128px Inter')"))
    x.screenshot(path=OUT); b.close()
print('wrote', os.path.abspath(OUT), os.path.getsize(OUT))
