# Accessibility audit of the app with axe-core: every main screen and Settings, phone and PC, light and dark, the tests' made-up board.
# axe-core is not in this repo: give its file with AXE=path/to/axe.min.js (npm package axe-core), or put it in
# tests/out/dl-axe-core/package/axe.min.js. Run: python tests/a11y_axe.py [--strict]
# --strict exits 1 when anything serious or critical is found (for CI).
from pathlib import Path as P
import os, sys, json

axe = os.environ.get('AXE') or str(P('tests/out/dl-axe-core/package/axe.min.js').resolve())
if not P(axe).exists(): sys.exit('axe-core not found: set AXE=path/to/axe.min.js')
strict = '--strict' in sys.argv
p = P('tests/test_board.py').resolve(); z = p.read_text(encoding='utf-8-sig')
body = r'''
    AXE_SRC = open(AXE_PATH, encoding='utf-8').read()
    found = {}
    def run(x, where):
        x.add_script_tag(content=AXE_SRC)
        r = x.evaluate("""async()=>{const r=await axe.run(document,{resultTypes:['violations'],rules:{'region':{enabled:false}}});
          return r.violations.map(v=>({id:v.id,impact:v.impact,help:v.help,n:v.nodes.length,nodes:v.nodes.slice(0,4).map(n=>(n.target||[]).join(' ')+' :: '+(n.failureSummary||'').split('\\n').slice(1,2).join(''))}))}""")
        for v in r:
            k = v['id']; e = found.setdefault(k, {'impact': v['impact'], 'help': v['help'], 'where': [], 'nodes': []})
            e['where'].append(where + ' (' + str(v['n']) + ')'); e['nodes'] += [n for n in v['nodes'] if n not in e['nodes']][:3]
    for scheme in ('light', 'dark'):
        for w, h, tag in ((390, 844, 'phone'), (1280, 900, 'pc')):
            for v in ('today', 'cal', 'board', 'goals', 'habits', 'notes'):
                x = page(w, h, scheme=scheme, mobile=w < 600); x.wait_for_timeout(500)
                if v != 'today': x.evaluate(f"go('{v}')")
                x.wait_for_timeout(700); run(x, f'{tag}-{scheme}-{v}'); x.close()
            x = page(w, h, scheme=scheme, mobile=w < 600); x.wait_for_timeout(500); x.click('#viewB'); x.wait_for_timeout(700)
            run(x, f'{tag}-{scheme}-settings'); x.close()
    order = {'critical': 0, 'serious': 1, 'moderate': 2, 'minor': 3}
    bad = 0
    for k, e in sorted(found.items(), key=lambda kv: order.get(kv[1]['impact'], 9)):
        bad += e['impact'] in ('critical', 'serious')
        print(f"[{e['impact']}] {k}: {e['help']}\n   on: {', '.join(e['where'][:6])}{' …' if len(e['where']) > 6 else ''}")
        for n in e['nodes'][:3]: print('   -', n[:220])
    print(f"AXE: {len(found)} rule(s) broken, {bad} serious or critical")
    b.close()
    if STRICT and bad: raise SystemExit(1)
'''
exec(compile(z[:z.index('    pg = page()')] + body, 'a11y_axe', 'exec'), {'__file__': str(p), 'AXE_PATH': axe, 'STRICT': strict})
