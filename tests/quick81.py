from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    for width in [390,1280,320]:
        z=p8(7,10,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':'pl' if width<500 else 'en'})
        z.set_default_timeout(12000);z.set_viewport_size({'width':width,'height':844})
        def ck(label,ok):check('81 '+str(width)+' '+label,ok)
        def fit():return z.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('dialog[open]')].every(x=>x.scrollWidth<=x.clientWidth+2)")
        def click(s):
            z.locator(s).first.click()
            z.wait_for_timeout(175)
        def shot(name):z.screenshot(path=_O+'/'+name+'81-'+str(width)+'.png')
        z.evaluate("""() => {
         window.open=()=>window.externalAttempt=true;
         for(const [id,i] of window.__cols.items)put('items',id,{...i,lane:'done',done:''});
         for(const [id,i] of (window.__cols.events||[]))put('events',id,{...i,d:'2025-01-01'});
         put('items','audit',{t:'Napisz do biuro@example.org o zmianę terminu',ubGroup:'work',lane:'now',min:20,n:1});
         put('items','miss',{t:'Missed task',ubGroup:'work',lane:'now',min:15,n:2});
         put('habits','habit79',{name:'Scrolling',swap:'Take a breath',min:20,lvl:3});
         put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[{id:'p',kind:'task',ref:'audit',at:'10:00',min:20,done:false},{id:'early',kind:'task',ref:'miss',at:'08:00',min:15,done:false}]})
        }""")
        z.wait_for_timeout(620)
        z.evaluate("ubWrite(bucket78('simple80'),true);renderNow()")
        ck('one primary action',z.locator('#nowv .hero81 .pill.blue:visible').count()==1 and fit())
        ck('no competing timers',not z.is_visible('#nowv [data-lock2]') and z.is_visible('#ubGarden'))
        click('[data-go81]')
        ck('draft opens directly',z.is_visible('#out77') and fit())
        z.fill('#out77','Keep this version')
        click('#close76')
        click('[data-help81]')
        ck('offers smaller action',z.is_visible('#try81') and fit())
        click('#big81');click('#try81')
        ck('recovery respects edits',z.input_value('#out77')=='Keep this version')
        click('#close76');click('[data-more81]');click('.main81 [data-pilot78]')
        click('#easy81 summary')
        ck('new automations opt-in',not z.is_checked('#prep81') and not z.is_checked('#shift81') and not z.locator('#cloud81').count())
        click('#prep81');click('#shift81');click('#close76')
        z.evaluate("""() => {
         put('items','pack81',{t:'Buy bread, milk',lane:'now',n:3,min:10,star:true});
         put('items','flex81',{t:'Study solids',note:'Ice: frozen water',lane:'now',n:4,min:15});
         put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[
          {id:'fixed',kind:'task',ref:'miss',at:'09:00',min:10,done:false},
          {id:'flex',kind:'task',ref:'flex81',t:'Study solids',at:'09:20',flex81:'09:20',flexMin81:15,min:15,done:false},
          {id:'p',kind:'task',ref:'pack81',at:'10:00',min:10,done:false}
         ]});
         put('events','meet',{d:'2026-12-07',at:'10:10',end:'10:40',t:'Meeting'});
        }""")
        z.wait_for_timeout(1000)
        z.evaluate("document.dispatchEvent(new Event('visibilitychange'))");z.wait_for_timeout(5000)
        def times():return z.evaluate("window.__cols.plan.get('2026-12-07').blocks.map(x=>x.at)")
        print('moves',times(),z.errs[:1])
        ck('replans around meeting',times()==['09:00','10:40','10:00'])
        ck('prepared local output',z.evaluate("results80().some(x=>x.id==='pack81')"))
        z.evaluate("openDay81()");z.wait_for_timeout(350)
        ck('does not move twice',times()==['09:00','10:40','10:00'])
        click('[data-more81]');click('.main81 [data-pilot78]');click('#undo81')
        z.wait_for_timeout(550)
        ck('undo affects flexible only',times()==['09:00','09:20','10:00'])
        z.evaluate("openDay81()");z.wait_for_timeout(350)
        ck('respects undo',times()[1]=='09:20')
        ck('no board sends',not z.evaluate("!!window.externalAttempt"))
        ck('no history without trial',z.evaluate("memory81().length===0"))
        ck('one old chat stays excluded',z.evaluate("archived81({at:'2026-09-11T00:00:00.000Z',turns:Array(18).fill(['test','','wait'])})"))
        ck('small backlog handled',not z.evaluate("archived81({at:'2026-09-11T00:00:00.000Z',turns:Array(3).fill(['test','','wait'])})"))
        ck('no browser errors',not z.errs and fit())
        z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
