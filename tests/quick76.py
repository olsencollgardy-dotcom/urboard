from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    for width in [390,1280,320]:
        z=p8(7,10,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':'pl' if width<500 else 'en'})
        z.set_default_timeout(3900)
        z.set_viewport_size({'width':width,'height':844})
        def ck(label,ok):check('76 '+str(width)+' '+label,ok)
        def fit():return z.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('dialog[open]')].every(x=>x.scrollWidth<=x.clientWidth+2)")
        def plan():return z.evaluate("window.__cols.plan.get('2026-12-07').blocks")
        z.evaluate("""() => {
         for(const [id,i] of window.__cols.items)put('items',id,{...i,lane:'done',done:''});
         for(const [id,i] of (window.__cols.events||[]))put('events',id,{...i,d:'2025-01-01'});
         for(const [id,d,extra] of [['old','2026-11-25'],['a','2026-12-05'],['b','2026-12-06'],['c','2026-12-07'],['x','2026-12-06',{sample:1}],['y','2026-12-06',{kind:'buy'}]])
          put('items',id,{t:'Synthetic',lane:'done',done:d,...extra});
         put('items','y4',{t:'Fixed',k:'Fixed',lane:'now',min:20});
         put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[{id:'by4',ref:'y4',kind:'task',at:'11:00',min:20}]});
         put('plan','2026-12-06',{date:'2026-12-06',blocks:[{id:'b1',ref:'b',kind:'task',done:true,act:17},{id:'b1',ref:'b',kind:'task',done:true,act:17},{id:'b2',ref:'b',kind:'task',done:true,act:9,slice75:true}]});
         put('events','meet',{t:'Class',d:'2026-12-07',at:'10:20',end:'10:40'});
         window.open=()=>{window.externalAttempt=true}
        }""")
        z.wait_for_timeout(600)
        print('startup',z.errs[:2])
        z.click('[data-stats76]')
        ck('completed dates and separate blocks',z.locator('#flow76 tbody tr').evaluate_all("a=>a.map(r=>[...r.cells].slice(1).map(x=>+x.textContent))")==[[1,2],[1,2],[0,2],[0,2],[0,26]])
        ck('progress fit',fit())
        z.wait_for_timeout(480);z.screenshot(path=_O+'/stats76-'+str(width)+'.png')
        z.click('#close76');z.click('#nowv [data-plan76]')
        sample='School exam 20 min next task email alex@example.org jutro\nShopping 15 min'
        z.fill('#input76',sample)
        ck('ignore exam inside address',z.input_value('[data-group76="1"]')=='self')
        ck('three actions',z.locator('.row76').count()==3)
        ck('calendar preview and editable areas',len(plan())==1 and '10:00' in z.inner_text('#rows76') and z.input_value('[data-group76="0"]')=='school')
        ck('fit',fit())
        z.wait_for_timeout(480);z.screenshot(path=_O+'/plan76-'+str(width)+'.png')
        z.evaluate("put('events','other',{t:'Event',d:'2026-12-07',at:'10:00',end:'10:16'})")
        z.wait_for_timeout(380);z.click('#do76')
        ck('conflict recheck',len(plan())==1 and z.is_visible('#tip76'))
        z.click('#do76');z.wait_for_timeout(500)
        rows=plan()
        ck('scheduled around event',len(rows)==3 and rows[0]['at']=='11:00' and all(v['at']>='10:40' for v in rows))
        ck('local draft',z.evaluate("Object.values(JSON.parse(localStorage.getItem('urboard.v65.mail70drafts')||'{}')).some(x=>x.auto75&&x.to==='alex@example.org')"))
        ck('prepared steps',z.evaluate("Object.keys(localStorage).some(x=>x.includes('steps74.i76'))"))
        ck('no repeated tasks',z.evaluate("[...window.__cols.items].filter(([id])=>id.startsWith('i76')).length===3"))
        ck('tomorrow stays off today',z.evaluate("[...window.__cols.items.values()].some(i=>i.d==='2026-12-08'&&i.t.includes('alex'))"))
        z.click('#nowv [data-plan76]');z.fill('#input76',sample)
        ck('duplicate prevention',z.is_disabled('#do76'))
        z.click('#flow76 summary');z.check('#auto76')
        ck('automatic prep',z.evaluate("!!localStorage.getItem('urboard.v65.steps74.y4')"))
        z.uncheck('#auto76');z.click('#close76')
        z.click('#nowv [data-plan76]');z.fill('#input76','<img src=x onerror=alert(1)>')
        ck('safe preview',z.locator('#rows76 img').count()==0)
        z.fill('#input76','');z.click('#mic76')
        z.evaluate("put('notes','n76',{t:'Capital of Spain: Madrid',cat:'study',pr:2,at:new Date().toISOString()})")
        z.wait_for_timeout(320)
        z.wait_for_timeout(400)
        m=z
        z=page(width,844,mobile=width<500,mock=False,hash='#notes')
        z.set_default_timeout(3900)
        if z.is_hidden('#noteMic'):z.evaluate("""document.querySelector('[data-v="notes"]').click()""")
        z.wait_for_timeout(350)
        z.evaluate("""() => {
         window.SpeechRecognition=class {
          start(){window.rr=this}
          stop(){this.onend()}
         };window.emit76=(texts,fin=true)=>rr.onresult({resultIndex:0,results:texts.map(transcript=>Object.assign([{transcript}],{isFinal:fin}))})
         document.getElementById('noteMic').click()
        }""")
        z.wait_for_timeout(300)
        z.evaluate("emit76(['First new report','next task exam']);emit76(['report next task exam tomorrow'])")
        ck('merge repeated phrase',z.input_value('#noteT')=='First new report next task exam tomorrow')
        z.click('#undo76');ck('undo phrase',z.input_value('#noteT')=='First new report next task exam')
        z.evaluate("emit76(['hello '.repeat(830)+'ending']);emit76(['last words'],false)")
        z.click('#noteMic');z.wait_for_timeout(400)
        ck('long dictation and stop',z.evaluate("document.getElementById('noteT').value.endsWith('ending last words')&&document.getElementById('noteT').value.length>4000"))
        z.click('#tasks76');ck('oversized task kept editable',z.locator('.row76 input:disabled').count()>=1)
        z.click('#close76')
        z.evaluate("""() => {document.getElementById('noteF').requestSubmit()}""")
        z.wait_for_timeout(500)
        z.locator('[data-note] [data-nact="edit"]').first.click()
        ck('note preserved',z.locator('#sh textarea').first.input_value().endswith('ending last words'))
        z.keyboard.press('Escape')
        ck('speech errors',not z.errs)
        z.context.close();z=m
        z.click('[data-note="n76"] [data-study76]')
        ck('recall before reveal',not z.is_visible('#ans76'))
        z.click('#show76');ck('answer from note',z.inner_text('#ans76')=='Madrid' and fit())
        z.click('[data-rate76="0"]')
        ck('review tomorrow', '2026-12-08' in z.inner_text('#rev76'))
        z.click('#close76')
        z.evaluate("""() => {window.Capacitor={nativePromise:(p,name)=>name==='start'?new Promise(r=>window.finish76=r):Promise.resolve({speechRecognition:'granted'})};document.getElementById('noteMic').click()}""")
        z.wait_for_timeout(200)
        z.evaluate("document.getElementById('noteMic').click();window.finish76({matches:['Last Android sentence']})")
        z.wait_for_timeout(350)
        ck('native result after stop',z.input_value('#noteT')=='Last Android sentence')
        ck('no errors or external action',not z.errs and not z.evaluate('!!window.externalAttempt'))
        print('errors',z.errs[:3])
        z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
