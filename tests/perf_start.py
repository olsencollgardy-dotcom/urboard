# Start-up timing: how long until Now is drawn (ready), first paint (fcp) and DOMContentLoaded (dcl), 3 runs each at normal
# and 4x slower CPU, with the tests' made-up board. Run: python tests/perf_start.py   (BOARD=path to time another copy)
from pathlib import Path as P
import sys, json
p=P('tests/test_board.py').resolve();z=p.read_text(encoding='utf-8-sig')
body=r'''
    import time, json
    res={}
    for rate in (1,4):
        out=[]
        for k in range(3):
            c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); x=c.new_page()
            x.add_init_script(MOCK)
            cdp=c.new_cdp_session(x); cdp.send('Emulation.setCPUThrottlingRate',{'rate':rate})
            t0=time.time(); x.goto(PAGE); x.wait_for_function("document.querySelector('#nowv')&&document.querySelector('#nowv').offsetHeight>0"); t1=time.time()
            m=x.evaluate("(()=>{const n=performance.getEntriesByType('navigation')[0],p=performance.getEntriesByType('paint');return {dcl:Math.round(n.domContentLoadedEventEnd),load:Math.round(n.loadEventEnd),fcp:Math.round((p.find(e=>e.name==='first-contentful-paint')||{}).startTime||0),long:performance.getEntriesByType('longtask')?.length||0}})()")
            m['ready']=round((t1-t0)*1000); out.append(m); c.close()
        res[rate]=out
    print(json.dumps(res))
    b.close()
'''
exec(compile(z[:z.index('    pg = page()')]+body,'perf94','exec'),{'__file__':str(p)})
