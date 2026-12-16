# Run from the repository root with Node and Playwright installed.
from pathlib import Path as P
import os,subprocess
o=P('tests/out')
o.mkdir(exist_ok=True,parents=True)
def run(fn,checks):
    code=src[src.index('function '+fn+'('):]
    code=code[:code.index('\nfunction ',10)]
    subprocess.run(['node','-'],input=("const assert=require('node:assert/strict');\n"+code+'\n'+checks).encode(),check=True)
    print('PASS',fn)
p=P('tests/test_board.py').resolve()
z=p.read_text(encoding="utf8")
old=False
src=P(os.environ.get('BOARD') or 'board.html').read_text(encoding='utf8')

run('progress89',"\nconst dd=n=>'2026-12-'+String(n).padStart(2,'0'),ts=n=>new Date(2026,11,n,12).getTime();\nconst days82=Array.from({length:14},(_,i)=>dd(i+1));\nconst items82=[{id:'A',t:'Raport',done:ts(10)},{id:'A',t:'Raport',done:ts(11)},{id:'B',t:'Mail',doneAt:ts(3)},\n  {id:'C',t:'Timer',started:ts(10),done:false},{id:'D',t:'Bez daty',done:true},{id:'S',t:'Przykład',sample:true,done:ts(10)}];\nconst plans82={\n  [dd(2)]:{sample:true,blocks:[{id:'x',ref:'x',kind:'task',done:true}]},\n  [dd(3)]:{blocks:[{id:'B',ref:'B',kind:'task',done:true}]},\n  [dd(9)]:{blocks:[{id:'r1.0',ref:'r1',kind:'rh',done:true,act:20}]},\n  [dd(10)]:{blocks:[{id:'A',ref:'A',kind:'task',done:true,act:12},{id:'A',ref:'A',kind:'task',done:true,act:12},\n    {id:'C',ref:'C',kind:'task',done:false,start:ts(10)},{id:'r1.0',ref:'r1',kind:'rh',done:false},{id:'S',ref:'S',kind:'task',done:true,act:30}]},\n  [dd(11)]:{blocks:[{id:'r1.0',ref:'r1',kind:'rh',done:false}]},\n  [dd(12)]:{blocks:[{id:'r1.0',ref:'r1',kind:'rh',done:false,start:ts(12)}]}};\nconst r82=progress89(items82,plans82,days82);\nassert.deepStrictEqual(r82.current,{completed:1,planned:2,kept:1,minutes:32,rhythms:[{id:'r1',name:'r1',planned:4,kept:1,late:3}]});\nassert.deepStrictEqual(r82.previous,{completed:1,planned:1,kept:1,minutes:0,rhythms:[]});\nconst e82={completed:0,planned:0,kept:0,minutes:0,rhythms:[]};\nassert.deepStrictEqual(progress89([],{},[]),{current:e82,previous:e82});\nassert.deepStrictEqual(progress89(null,null,null),{current:e82,previous:e82});\nconst p82=progress89(items82,plans82,[...Array(13).fill(''),dd(10)]);\nassert.deepStrictEqual(p82.current,{completed:1,planned:2,kept:1,minutes:12,rhythms:[{id:'r1',name:'r1',planned:1,kept:0,late:1}]});\nassert.strictEqual(progress89(items82,plans82,[dd(1),...days82]).current.completed,1);")

run('alternatives89',"\n{\n  const ds = [\n    { d: '2026-12-16', from: 540, to: 600, busy: [[560, 570]], capacity: 60 },\n    { d: '2026-12-17', from: 540, to: 1020, busy: [], capacity: 30 }\n  ];\n  const snap = JSON.stringify(ds);\n  const r = alternatives89({ days: ds, jobs: [\n    { id: 'a', min: 15, due: '', priority: 1 },\n    { id: 'b', min: 20, due: '2026-12-16', priority: 0 },\n    { id: 'c', min: 40, due: '2026-12-16', priority: 5 },\n    { id: 'd', min: 100, due: '', priority: 1 },\n    { id: 'a', min: 5, due: '', priority: 1 },\n    { id: 'e', min: 5, due: '2026-02-30', priority: 1 },\n    { id: 'f', min: 5, due: '2026-12-01', priority: 1 }\n  ] });\n  assert.strictEqual(JSON.stringify(ds), snap);\n  assert.deepStrictEqual(r.moves, [\n    { id: 'b', d: '2026-12-16', at: 575, min: 20 },\n    { id: 'a', d: '2026-12-16', at: 540, min: 15 },\n    { id: 'f', d: '2026-12-16', at: 555, min: 5 }\n  ].filter(m => m.id !== 'f'));\n  assert.deepStrictEqual(r.skipped, [\n    { id: 'a', reason: 'invalid' }, { id: 'e', reason: 'invalid' },\n    { id: 'f', reason: 'deadline' }, { id: 'c', reason: 'deadline' }, { id: 'd', reason: 'full' }\n  ]);\n  assert.deepStrictEqual(alternatives89({ days: ds, jobs: [{ id: 'x', min: 5, due: '', priority: 0 }], gap: -1 }),\n    { moves: [], skipped: [{ id: 'x', reason: 'invalid' }] });\n  assert.deepStrictEqual(alternatives89({ days: [ds[1], ds[0]], jobs: [] }), { moves: [], skipped: [] });\n  assert.deepStrictEqual(alternatives89(), { moves: [], skipped: [] });\n  let seed = 7;\n  const rnd = n => (seed = (Math.imul(seed, 48271) >>> 0) % 2147483647) % n;\n  for (let r2 = 0; r2 < 300; r2++) {\n    const days = [];\n    for (let k = 0; k < 9; k++) {\n      const busy = [];\n      for (let b = rnd(5); b--;) { const s = 540 + rnd(450); busy.push([s, s + 1 + rnd(70)]); }\n      days.push({ d: '2026-12-' + (16 + k), from: 540 + rnd(7), to: 1020 - rnd(7), busy, capacity: rnd(300) });\n    }\n    const js = [];\n    for (let q = 0; q < 12; q++) js.push({ id: 'j' + q, min: 1 + rnd(90), due: rnd(3) ? '2026-12-' + (14 + rnd(12)) : '', priority: rnd(5) });\n    const before = JSON.stringify({ days, js });\n    const out = alternatives89({ days, jobs: js });\n    assert.strictEqual(JSON.stringify({ days, js }), before);\n    assert.strictEqual(out.moves.length + out.skipped.length, js.length);\n    assert.strictEqual(new Set([...out.moves, ...out.skipped].map(x => x.id)).size, js.length);\n    for (const m of out.moves) assert.ok(m.d < '2026-12-23');\n    for (const x of days) {\n      const mine = out.moves.filter(m => m.d === x.d);\n      assert.ok(mine.reduce((s, m) => s + m.min, 0) <= x.capacity);\n      for (const m of mine) {\n        const j = js.find(y => y.id === m.id);\n        assert.ok(m.at % 5 === 0 && m.at >= x.from && m.at + m.min <= x.to && m.min === j.min);\n        assert.ok(!j.due || m.d <= j.due);\n      }\n      const all = [...x.busy.map(b => [b[0], b[1], 1]), ...mine.map(m => [m.at, m.at + m.min, 0])];\n      for (let a = 0; a < all.length; a++) for (let b = a + 1; b < all.length; b++) {\n        if (all[a][2] && all[b][2]) continue;\n        assert.ok(all[a][1] + 5 <= all[b][0] || all[b][1] + 5 <= all[a][0]);\n      }\n    }\n  }\n}")

fixture=o/('preview88old.html' if old else 'preview89.html')
insert="""window.qa88={go,openSettings,setTab,init(pl){
 LANG=pl?'pl':'en';i18n();const d=iso(T());
 items=[{id:'a88',t:pl?'Model ogrodu':'Garden model',k:pl?'Model ogrodu':'Garden model',lane:'now',min:35,kind:'',n:1,d},{id:'b88',t:pl?'Popraw oświetlenie':'Adjust lighting',k:pl?'Oświetlenie':'Lighting',lane:'next',min:20,kind:'',n:2}];
 plans={[d]:{date:d,hours:7,blocks:items.map((i,k)=>({id:i.id,ref:i.id,kind:'task',t:i.t,min:i.min,win:'any',done:false,at:k?'12:45':'09:30'}))}};
 events=[{id:'c88',t:pl?'Przegląd projektu':'Project review',d,at:'11:00',end:'11:30',loc:'Studio'},{id:'d88',t:pl?'Urodziny Oli':'Ola’s birthday',d,at:''},{id:'e88',t:pl?'Trening':'Training',d,at:'17:00',end:'18:00'},{id:'f88',t:pl?'Odebrać paczkę':'Collect parcel',d:iso(plus(T(),1)),at:'12:00',end:'12:20'}];
 fullCalendar72=events;rh=[];goals=[];CALD=d;CALM=d.slice(0,7);go('cal');renderCal()
},board(){
 got.items=got.plan=got.events=true;
 items[0].min=10;items[0].ubGroup='work';items[0].note='PRIVATE_EXAMPLE';
 items[1].ubGroup='school';items[1].min=35;
 go('board');renderBoard()
},review87,resetSlots(){const d=iso(T());items[0].d='';const b=plans[d].blocks[0];b.at='00:01';b.flex81=b.at;b.flexMin81=b.min;ubWrite(bucket78('options81'),{shift:false});events[3].at='09:00';events[3].end='10:00';go('today');review87()}, 
 later(){return later89().moves},plans(){return plans},conflict(){events[3].end='11:00'},plan76,notes(){notes=[{t:'Call Mark. Send the invoice. New task buy milk',id:'n89',cat:'idea'}];plan76(notes[0].t,null,'n89')},tasks(){return items},status76,reason89,localTask82,week(){rh=[{id:'piano',name:'Piano',type:'need',chunk:10,times:3,per:10,win:'pm'}];for(const k of [1,2,8]){const d=iso(plus(T(),-k));plans[d]={date:d,hours:6,blocks:[{id:'practice',ref:'piano',kind:'rh',min:10,done:k===8},{id:'r',ref:'r',kind:'task',min:5,done:k===2}]}}go('habits');renderHabits()},stop(){fend(true)},metrics:results89,day(){return CALD},setDay(d){CALD=d;CALM=d.slice(0,7);renderCal()}};
"""
src=src.replace('const nowM=()=>{const d=new Date();','const nowM=()=>{return 1150;const d=new Date();')
src=src.replace('let DAPP=null,MB=null',insert+'let DAPP=null,MB=null')
fixture.write_text(src,encoding='utf8')
os.environ['BOARD']=str(fixture.resolve())
a=z[:z.index('    pg = page()')]+r"""
    from io import BytesIO
    from PIL import Image
    def snap(k):
        pg.wait_for_timeout(420)
        im=Image.open(BytesIO(pg.screenshot()))
        if w>=900:im.thumbnail((850,690))
        im.save(_O+'/'+k+str(w)+('before' if old else 'after')+'.png')
    for w,h in ([(390,844),(1366,920)] if old else [(390,844),(1366,920),(320,670),(768,960)]):
        pg=page(w,h,mobile=w<900,scheme='dark' if w in (320,1366) else 'light')
        pg.set_default_timeout(3900)
        ev=pg.evaluate
        ev("qa88.init("+('true' if w in (320,768) else 'false')+")")
        ev('qa88.board()')
        snap("tasks89")
        def fits(q):
            a=pg.locator(q).first.evaluate('e=>[e.scrollWidth,e.clientWidth]')
            assert a[0]<=a[1]+2,(w,q,a)
        fits('html')
        def btn(name):pg.click('[data-do89="'+name+'"]')
        btn('short');btn('due');btn('open')
        pg.click('[data-group70=work]')
        assert pg.locator('#v-board [data-row]').count()==1
        btn('save');btn('clear')
        assert pg.locator('#v-board [data-row]').count()==2
        btn('restore')
        assert pg.locator('#v-board [data-row]').count()==1
        pg.click('#v-board [data-x=a88]')
        pg.wait_for_selector('#v-board [data-start89=a88]')
        pg.click('#v-board [data-brief89=a88]')
        assert 'PRIVATE_EXAMPLE' not in pg.input_value('#brief89')
        pg.click('#close76')
        btn('clear')
        print('PASS filters, saved view, private handoff',w)
        assert not pg.errs,pg.errs[:1]
        ev("qa88.go('cal')")
        pg.click('#compare89 summary')
        pg.wait_for_selector('#compare89 button')
        assert pg.locator('#compare89 button').count()==7
        fits('#compare89')
        pg.locator('#compare89 button').nth(1).click()
        pg.wait_for_selector('#cday [data-ev="f88"]')
        ev('qa88.resetSlots()')
        assert len(ev("qa88.later()"))==1
        assert ev("qa88.later()[0].at")==605
        pg.click("#find89")
        ev("qa88.conflict()")
        pg.click("#apply89")
        assert pg.inner_text("#warn89") and len(ev("qa88.plans()"))==1
        ev("qa88.review87()")
        pg.click("#find89")
        snap("move89")
        pg.click("#apply89")
        pg.wait_for_function("Object.keys(qa88.plans()).length===2")
        pg.wait_for_function("Object.values(qa88.plans()).some(p=>p.blocks.some(b=>b.at==='11:05'))")
        assert ev("qa88.later().length===0")
        ev("qa88.go('cal')")
        pg.wait_for_selector('#cday [data-peek89=a88]')
        ev("qa88.review87()")
        pg.click('#undo89')
        pg.wait_for_function("Object.keys(qa88.plans()).length===1")
        assert ev("qa88.later()[0].at===665")
        assert not pg.errs,pg.errs[:1]
        print('PASS 7 day schedule, source conflict, apply, calendar, undo',w)
        ev('qa88.notes()')
        assert pg.locator('#rows76 .row76').count()==3,pg.inner_text('#rows76')
        pg.click('[data-edit89="0"]')
        pg.fill('.editing89 textarea','Call Mark tomorrow 30 min')
        pg.click('[data-applyedit89="0"]')
        pg.uncheck('[data-row76="1"]')
        assert '30 min' in pg.inner_text('#rows76')
        fits('#flow76')
        snap("capture89")
        pg.click('#do76')
        pg.wait_for_function("qa88.tasks().filter(x=>x.sourceNote89==='n89').length===2")
        ev("qa88.plan76()")
        ev('''() => {window.SpeechRecognition=class {
        start(){let r=[{transcript:'Kup chleb. Zadzwoń do mamy. Nowe zadanie sprawdź raport'}];r.isFinal=true;setTimeout(()=>{this.onresult?.({resultIndex:0,results:[r]});this.onend?.()},60)}
        abort(){} stop(){}}}''')
        pg.click('#mic76')
        pg.wait_for_function("document.querySelectorAll('#rows76 .row76').length===3",timeout=4200)
        pg.fill('#input76','\n'.join('Review part '+str(i) for i in range(10)))
        assert pg.locator('#rows76 .row76').count()==10 and pg.is_disabled('#do76')
        pg.uncheck('[data-row76="8"]')
        pg.uncheck('[data-row76="9"]')
        assert not pg.is_disabled('#do76')
        pg.click('#close76')
        assert not pg.errs,pg.errs[:1]
        print('PASS note, review, simulated voice input and overflow',w)
        ev('qa88.week()')
        assert ev("qa88.metrics().current.rhythms[0].late===2")
        pg.click('#weekly89 summary')
        snap("weekly89")
        fits('#weekly89')
        pg.click('#practice89')
        pg.wait_for_selector('#focus')
        ev("qa88.stop()")
        assert ev("qa88.metrics().current.rhythms[0].kept===0")
        pg.click('#weekly89 [data-stats76]')
        assert '1 / 2' in pg.inner_text('#focusMetrics89')
        pg.click('#close76')
        ev('qa88.init('+('true' if w in (320,768) else 'false')+');qa88.board()')
        if pg.locator('#v-board [data-start89=a88]:visible').count():pg.click('#v-board [data-x=a88]')
        pg.click('#v-board [data-x=a88]')
        pg.click('#v-board [data-start89=a88]')
        pg.wait_for_selector('#focus')
        pg.click('#fExit')
        assert not pg.errs,pg.errs[:1]
        print('PASS weekly review, honest practice and start from task',w)
        pg.close()
    b.close()
assert not fails,fails
"""
P('tests/out/debug_v89.py').write_text(a,encoding='utf-8');exec(compile(a,'tests/out/debug_v89.py','exec'),{'__file__':str(p),'old':old})

