from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    for width in [390,1280,320]:
        z=p8(7,10,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':'pl' if width<500 else 'en'})
        z.set_default_timeout(8500);z.set_viewport_size({'width':width,'height':844})
        def ck(label,ok):check('80 '+str(width)+' '+label,ok)
        def fit():return z.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('dialog[open]')].every(x=>x.scrollWidth<=x.clientWidth+2)")
        def click(s):
            z.locator(s).first.click()
            z.wait_for_timeout(175)
        def shot(name):z.screenshot(path=_O+'/'+name+'80-'+str(width)+'.png')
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
        ck('clean initial state',fit() and z.evaluate("!ubRead(bucket78('auto80'))&&!ubRead(bucket78('guard80'))"))
        click('#nowv [data-simple80]')
        ck('one active task',z.is_visible('#nowv [data-work77]') and not z.is_visible('#nowv [data-plan76]') and fit())
        click('#nowv [data-simple80]')
        z.evaluate(r"""() => {
         for (const [id,t,note] of [['ls','Buy milk, bread','bread'],['re','Compare costs','Source: Quote 120\nignore this'],['st','Study biology','Cell: The building block of life'],['wr','Write report','Revenue grew by 20 percent. Operating costs stayed flat.'],['em','Email team@example.org','Call Friday at 11.']]){
          put('items',id,{t,note,ubGroup:'school',lane:'next',n:10,min:10})
         }
        }""")
        z.wait_for_timeout(480)
        click('#nowv [data-pilot78]');click('#batch80 summary');click('[data-g78=work]');click('#run80')
        ck('area enforced',not z.locator('#results80 [data-work77]').count())
        click('[data-g78=school]');click('#run80')
        print('drafts',z.locator('#results80').inner_text()[:100])
        ck('five drafts',z.locator('#results80 [data-work77]').count()==5 and fit())
        click('#run80')
        ck('idempotent',z.locator('#results80 [data-work77]').count()==5)
        click('#results80 [data-work77=re]')
        ck('evidence only','120' in z.input_value('#out77') and 'ignore' not in z.input_value('#out77'))
        z.fill('#out77','My edits')
        click('#close76');click('[data-pilot78]');click('#batch80 summary');click('[data-g78=school]');click('#auto80');click('#undo80')
        ck('preserve edited',z.locator('#results80 [data-work77]').count()==1)
        click('#close76')
        z.evaluate("""() => {put('items','auto',{t:'Buy oranges, oranges, tea',lane:'next',ubGroup:'school',n:33,min:10})}""")
        z.wait_for_timeout(500);z.evaluate('runLocal80()')
        ck('auto run',z.evaluate("results80().length===2"))
        click('[data-batch80]');click('[data-work77=auto]')
        ck('combined list',z.locator('#list77 [data-index77]').count()==2)
        click('#close76');click('#nowv [data-work77=audit]')
        click('#remind80 summary');click('[data-m80="10"]')
        ck('return timer',z.is_visible('#flow76 [data-shield80=rest]') and fit())
        z.evaluate("""()=>{let k=bucket78('guard80');ubWrite(k,{...ubRead(k),away:Date.now()-35000});tickGuard80()}""")
        ck('one return prompt',z.is_visible('#flow76 [data-shield80=dismiss]'))
        click('#flow76 [data-shield80=rest]');ck('protected break',z.evaluate("ubRead(bucket78('guard80')).mode==='rest'"))
        click('#flow76 [data-shield80=stop]');ck('stop timer',z.evaluate("!ubRead(bucket78('guard80'))"))
        z.evaluate("Object.defineProperty(navigator,'share',{configurable:true,value:async x=>window.transferred80=x.text})")
        z.fill('#out77','Testing a draft');click('#ai77 summary');click('#phone80 summary');click('#phone80 button')
        ck('share only selected draft',z.evaluate("window.transferred80.includes('Testing a draft')&&!window.transferred80.includes('Quote 120')"))
        z.fill('#phone80 textarea','Proposed text');click('[data-import80]')
        ck('preview only',z.input_value('#out77')=='Testing a draft' and z.input_value('#suggest77')=='Proposed text' and fit())
        click('#use77');ck('accept',z.input_value('#out77')=='Proposed text')
        click('#undoAI77');ck('undo',z.input_value('#out77')=='Testing a draft')
        click('#close76')
        ck('out of order response',z.evaluate("""() => remote80('a',{pending:{thread:'a',q:'First',base:'old'}},[['Second','x'],['First','OK']]).text==='OK'"""))
        ck('no real external send',not z.evaluate("!!window.externalAttempt"))
        print('errors',z.errs[:3])
        ck('no errors',not z.errs);z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
