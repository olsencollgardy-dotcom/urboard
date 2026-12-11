from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    MOCK=MOCK.replace("const sample = async (p, o) => {","const sample = async (p, o) => {if(window.mock77)return await window.mock77(p);")
    for width in [390,1280,320]:
        z=p8(7,10,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':'pl' if width<500 else 'en'})
        z.set_default_timeout(6200);z.set_viewport_size({'width':width,'height':844})
        def ck(label,ok):check('77 '+str(width)+' '+label,ok)
        def fit():return z.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('dialog[open]')].every(x=>x.scrollWidth<=x.clientWidth+2)")
        def click(s):
            z.click(s)
            z.wait_for_timeout(270)
        def openwork():
            click('#nowv [data-work77]')
            z.wait_for_timeout(360)
        def focus(t,cat='work',note=''):
            z.evaluate("""([t,cat,note])=>{
             const id='u'+(++window.ii);window.currentId=id;
             put('items',id,{t,cat,ubGroup:cat,lane:'now',min:20,n:1,note});
             put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[{id:'p'+id,kind:'task',ref:id,at:'10:00',min:20,done:false}]})
            }""",[t,cat,note])
            z.wait_for_timeout(620)
        z.evaluate("""() => {
         window.ii=0;window.open=(url)=>{window.externalAttempt=url}
         for(const [id,i] of window.__cols.items)put('items',id,{...i,lane:'done',done:''});
         for(const [id,i] of (window.__cols.events||[]))put('events',id,{...i,d:'2025-01-01'});
         put('events','meet',{t:'Class',d:'2026-12-07',at:'10:12',end:'11:00'});
         put('notes','a77',{t:'Supply figures in the report: 803',cat:'study',pr:2,at:new Date().toISOString()})
        }""")
        focus('Kup mleko, jajka i chleb' if width<500 else 'Buy milk, cereal and tea','self')
        print('startup',z.errs[:2])
        z.screenshot(path=_O+'/home77-'+str(width)+'.png')
        openwork()
        ck('automatic list',z.locator('#list77 input').count()==3)
        ck('schedule fit', '12' in z.inner_text('.guide77'))
        ck('fits on screen',fit())
        click('[data-index77="0"]')
        z.screenshot(path=_O+'/shopping77-'+str(width)+'.png')
        click('#finish77');ck('missing items guard',z.is_visible('#out77'))
        click('#close76');openwork()
        ck('resumes saved work',z.is_checked('[data-index77="0"]'))
        click('[data-index77="1"]');click('[data-index77="2"]')
        click('#finish77');z.wait_for_timeout(380)
        ck('finish closes task and session',z.evaluate("window.__cols.items.get(currentId).done==='2026-12-07'&&window.__cols.plan.get('2026-12-07').blocks[0].done"))
        click('#toast button:visible')
        ck('one undo restores both',z.evaluate("window.__cols.items.get(currentId).lane==='now'&&!window.__cols.plan.get('2026-12-07').blocks[0].done"))
        focus('Napisz do biuro@example.org o zmianę terminu spotkania z 10:00 na 12:00 w piątek' if width<500 else 'Email alex@example.org to reschedule the meeting from 10:00 to 12:00 on Friday')
        openwork()
        ck('recipient extracted',z.input_value('#to77').endswith('@example.org'))
        ck('meeting times retained',all(x in z.input_value('#out77') for x in ('10:00','12:00')))
        ck('email fits',fit())
        z.screenshot(path=_O+'/email77-'+str(width)+'.png')
        z.fill('#out77','My own draft');click('#close76');openwork()
        ck('draft saved on this device',z.input_value('#out77')=='My own draft')
        ck('no outgoing request',not z.evaluate("!!window.externalAttempt"))
        click('#gmail77');ck('compose only','view=cm' in z.evaluate("window.externalAttempt") and 'My+own+draft' in z.evaluate("window.externalAttempt"))
        click('#finish77');ck('confirmation required',z.is_visible('#finish77'))
        click('#close76')
        focus('Write report about shipping','work','Orders are up by 3%')
        openwork()
        ck('has actual source fact','3%' in z.input_value('#out77'))
        click('#tools77 summary');click('#append77')
        ck('selected source added','803' in z.input_value('#out77'))
        click('#note77');z.wait_for_timeout(450)
        ck('produces a saved note',z.evaluate("[...window.__cols.notes.values()].filter(n=>n.fromWork77===currentId&&n.t.includes('803')).length===1"))
        click('#close76')
        z.evaluate("""() => {
         window.requests=[];
         window.mock77=async(prompt)=>{requests.push(prompt);return {text:'Better draft: <img src=x>'}};
         window.__attempt=false;
        }""")
        openwork();click('#ai77 summary');z.fill('#instruction77','Make this shorter')
        before=z.input_value('#out77')
        click('#ask77')
        ck('AI drafts separately',z.input_value('#out77')==before and 'Better draft' in z.input_value('#suggest77') and z.locator('#proposed77 img').count()==0)
        ck('AI only receives selected work',z.evaluate("requests.length===1&&requests[0].includes('803')&&!requests[0].includes('example.org')"))
        click('#use77');ck('accept explicitly',z.input_value('#out77').startswith('Better draft'))
        click('#undoAI77');ck('roll back AI',z.input_value('#out77')==before)
        z.evaluate("() => {window.mock77=async()=>new Promise(r=>window.resolve77=r)}")
        print('asking',flush=True);click('#ask77');z.fill('#out77','More recent edit')
        z.evaluate("window.resolve77({text:'A different draft'})");z.wait_for_timeout(350)
        ck('no stale replacement',not z.locator('#use77').count() and z.input_value('#out77')=='More recent edit')
        click('#discard77');click('#close76')
        focus('Study biology','school')
        openwork();ck('active recall sheet','?' in z.input_value('#out77'))
        ck('study source fits',z.is_visible('#practice77') and fit())
        click('#begin77');ck('focus with work accessible',z.is_visible('#fWork77 [data-work77]'))
        click('#fWork77 [data-work77]');ck('real task in focus','?' in z.input_value('#out77'))
        click('#close76');click('#fExit')
        ck('page errors',not z.errs);print('errors',z.errs[:3])
        z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
