# Screenshots of every main screen (phone 390 and PC 1280, light and dark) with the test seed (made-up data).
# For looking at the design, not a test. Run from the repository root: python tests/shots94.py [out-folder]
from pathlib import Path as P
import os, sys

out = sys.argv[1] if len(sys.argv) > 1 else 'tests/out/shots94'
os.makedirs(out, exist_ok=True)
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
body = r"""
    OUT = __OUT__
    for scheme in ('light', 'dark'):
        for w, h, mob, tag in ((390, 844, True, 'phone'), (1280, 860, False, 'pc')):
            pg = page(w, h, scheme=scheme, mobile=mob)
            pg.wait_for_timeout(600)
            for v in ('today', 'cal', 'board', 'goals', 'habits', 'notes'):
                pg.evaluate(f"go('{v}')"); pg.wait_for_timeout(700)
                pg.screenshot(path=f'{OUT}/{tag}-{scheme}-{v}.png')
                if v in ('today', 'board') and tag == 'phone':
                    pg.screenshot(path=f'{OUT}/{tag}-{scheme}-{v}-full.png', full_page=True)
            pg.evaluate("openSettings()"); pg.wait_for_timeout(700)
            pg.screenshot(path=f'{OUT}/{tag}-{scheme}-settings.png')
            pg.close()
    b.close()
print('shots done')
""".replace('__OUT__', repr(out))
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/shots94-trace.py', 'exec'), {'__file__': str(p)})
