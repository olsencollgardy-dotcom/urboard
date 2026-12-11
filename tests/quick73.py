from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    def mk(ctx, *scripts, url=PAGE):'):s.index('    c29 = b.new_context')]+s[s.index('    FAKELN ='):s.index("    check('v41 reminders: the morning plan")]+r'''
    rm.set_default_timeout(3000)
    check("default reminder has details",any("Analiza" in x["title"] and "Sala" in x["body"] for x in L))
    rm.evaluate("setS({lang:'pl'})")
    rm.wait_for_timeout(350)
    rm.locator('[data-remsw="short"]').click()
    for icon in ['bell','leaf','star','']:
        rm.locator('[data-remsic="'+icon+'"]').click()
        rm.clock.run_for(3100)
        rm.wait_for_timeout(200)
        L=rm.evaluate("window.__ln.sched.at(-1)")
        check("icon "+(icon or 'default'),bool(L) and all(n.get('smallIcon')=='ic_stat_'+(icon or 'urboard') for n in L))
        check("short meal",any(n["title"]=="Śniadanie" for n in L),str([x['title'] for x in L])[:130])
        check("short event",any(n["title"]=="Analiza wykład" for n in L) and all(not n['body'] for n in L))
    check("saved short mode",rm.evaluate("!!window.__cols.meta.get('settings').rem.short"))
    check("no browser errors",not rm.errs,str(rm.errs)[:150])
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})

