# How smooth the phone swipe between tabs is: frame gaps while the finger moves and after it lets go,
# on a phone-sized page with the sample day, the CPU slowed down like a mid-range phone (RATE, default 4).
#   python3 tests/perf_swipe.py                 → this board.html
#   python3 tests/perf_swipe.py old.html        → another copy, to compare (e.g. git show HEAD~1:board.html > /tmp/old.html)
#   RATE=1 LOOK=noir RUNS=5 python3 tests/perf_swipe.py
# A frame gap over 20 ms is a dropped frame at 60 Hz. Real touches go through Chrome's input pipeline (CDP), not synthetic events.
import json, os, sys, time
from playwright.sync_api import sync_playwright

BOARD = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'board.html'))
RATE = float(os.environ.get('RATE', '4')); LOOK = os.environ.get('LOOK', 'noir'); RUNS = int(os.environ.get('RUNS', '3'))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 384, 'height': 832}, device_scale_factor=2.8125, is_mobile=True, has_touch=True, locale='pl-PL')
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + BOARD + '#today'); pg.wait_for_timeout(800)
    pg.locator('#welc button').nth(1).click(); pg.wait_for_timeout(600)
    pg.evaluate("l => setS({look: l, skin: l === 'noir' ? 'noir' : 'classic', lang: 'pl'})", LOOK); pg.wait_for_timeout(600)
    for v in ['cal', 'board', 'goals', 'habits', 'notes', 'today']:
        pg.evaluate("v => go(v)", v); pg.wait_for_timeout(250)
    pg.wait_for_timeout(2500)
    cdp = ctx.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': RATE})
    touch = lambda kind, x=0, y=0: cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if kind == 'touchEnd' else [{'x': x, 'y': y}]})
    rows = []
    for run in range(RUNS):
        for d in (-1, 1):  # to the next tab, then back
            pg.evaluate("() => { window.__fr = []; cancelAnimationFrame(window.__raf || 0); const f = t => { window.__fr.push(t); window.__raf = requestAnimationFrame(f) }; window.__raf = requestAnimationFrame(f) }")
            pg.wait_for_timeout(300)
            x0 = 300 if d < 0 else 84; t0 = pg.evaluate('performance.now()')
            touch('touchStart', x0, 520); time.sleep(0.016)
            for i in range(1, 19): touch('touchMove', x0 + d * i * 12, 520); time.sleep(0.016)
            t1 = pg.evaluate('performance.now()'); touch('touchEnd'); time.sleep(0.9)
            fr = pg.evaluate('window.__fr'); view = pg.evaluate("location.hash")
            gaps = lambda a, z: [y - x for x, y in zip(*(lambda f: (f, f[1:]))([t for t in fr if a <= t <= z]))]
            gd, gr = gaps(t0, t1), gaps(t1, t1 + 700)
            rows.append((d, view, round(max(gd or [0])), sum(g > 20 for g in gd), round(max(gr or [0])), sum(g > 20 for g in gr)))
    print(f'rate {RATE}x, look {LOOK or "default"}: direction, tab after, drag worst ms, drag dropped, release worst ms, release dropped')
    for r in rows: print('  ', *r)
    if errs: print('errors:', errs[:3])
    b.close()
