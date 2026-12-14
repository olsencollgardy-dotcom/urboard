from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    for width in [390,1280,320]:
        z=p8(7,10,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':'pl' if width<500 else 'en'})
        z.set_default_timeout(6200);z.set_viewport_size({'width':width,'height':844})
        def ck(label,ok):check('78 '+str(width)+' '+label,ok)
        def fit():return z.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('dialog[open]')].every(x=>x.scrollWidth<=x.clientWidth+2)")
        def click(s):
            z.click(s)
            z.wait_for_timeout(270)
        z.evaluate("""() => {
         window.open=()=>window.externalAttempt=true;
         for(const [id,i] of window.__cols.items)put('items',id,{...i,lane:'done',done:''});
         for(const [id,i] of (window.__cols.events||[]))put('events',id,{...i,d:'2025-01-01'});
         put('events','meet',{t:'Class',d:'2026-12-07',at:'10:12',end:'11:00'});
         put('items','s78',{t:'Buy milk, cereal and tea',ubGroup:'self',lane:'next',min:10,n:4});
         put('items','m78',{t:'Email office@example.org about meeting',ubGroup:'work',lane:'now',min:15,n:5});
         put('items','d78',{t:'Read the chapter',ubGroup:'school',d:'2026-12-08',lane:'now',min:30,n:6});
         put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[]})
        }""")
        z.wait_for_timeout(680)
        def blocks():return z.evaluate("window.__cols.plan.get('2026-12-07').blocks")
        def pilot():
            click('#nowv [data-pilot78]')
            z.wait_for_timeout(320)
        print('startup',z.errs[:1])
        pilot()
        ck('preview and tomorrow excluded',z.locator('#upcoming78 .slot75').count()==2 and fit())
        click('[data-g78="work"]')
        ck('group only',z.locator('#upcoming78 .slot75').count()==1)
        click('#go78');z.wait_for_timeout(580)
        ck('respects booked meeting',len(blocks())==1 and blocks()[0]['at']=='11:00')
        ck('creates real editable draft',z.locator('#outputs78 button').count()==1)
        click('#back78');z.wait_for_timeout(490)
        ck('restores plan',not blocks() and not z.evaluate("Object.keys(localStorage).some(k=>k.endsWith('.m78')&&!!JSON.parse(localStorage[k]))"))
        pilot(); click('#pilot78 details summary')
        memo=('Decyzja: Wersja A\nPytanie: Kto zatwierdzi?\n- [ ] Napisz do biuro@example.org o zmianę terminu\n- Kup mleko, jajka i chleb\n- [x] Zadzwoń do biura' if width<500 else 'Decision: Version A\nQuestion: Who approves?\n- [ ] Write to office@example.org about changing the time\n- Buy milk, eggs and bread\n- [x] Call the office')
        z.fill('#memo78',memo);z.wait_for_timeout(340)
        ck('summary preview fits',fit() and 'example.org' in z.inner_text('#parsed78'))
        z.locator('#save78').scroll_into_view_if_needed();z.wait_for_timeout(340);z.screenshot(path=_O+'/memo78-'+str(width)+'.png')
        click('#save78');z.wait_for_timeout(700)
        def totals():return z.evaluate("[...window.__cols.items].filter(([k])=>k.startsWith('a78')).length")
        ck('actions only',totals()==2)
        ck('one summary',z.evaluate("[...(window.__cols.notes||[])].filter(([k])=>k.startsWith('na78')).length")==1)
        ck('unbroken time',z.evaluate("[...document.querySelectorAll('#outputs78 time')].every(e=>e.getBoundingClientRect().height<26)"))
        ck('new drafts',z.locator('#outputs78 button').count()==2 and fit())
        z.screenshot(path=_O+'/receipt78-'+str(width)+'.png')
        click('#pilot78 details summary');z.fill('#memo78',memo)
        ck('deduplicates on retry',z.is_disabled('#save78'))
        click('#outputs78 button:first-child')
        ck('prepared email',z.input_value('#to77').endswith('@example.org') and len(z.input_value('#out77'))>12)
        z.fill('#out77','My newer text');click('#close76');pilot();click('#back78')
        ck('undo protected',totals()==2)
        ck('no external sends',not z.evaluate("!!window.externalAttempt"))
        click('#close76')
        z.evaluate("""()=>{put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[]});
        for(const [id,i] of window.__cols.items)if(id.startsWith('a78'))put('items',id,{...i,lane:'done'});
        ubWrite(bucket78('pilot'),{on:true,group:'self'})}""")
        z.wait_for_timeout(620);z.evaluate('daily78()');z.wait_for_timeout(800)
        ck('daily executes requested group',len(blocks())==1 and blocks()[0]['ref']=='s78')
        z.evaluate("""()=>{put('items','new78',{t:'New personal task',lane:'next',min:15,ubGroup:'self'})}""")
        z.wait_for_timeout(620);z.evaluate("daily78()");z.wait_for_timeout(560)
        ck('once daily',len(blocks())==1)
        ck('no errors',not z.errs);print('errors',z.errs[:2])
        z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
