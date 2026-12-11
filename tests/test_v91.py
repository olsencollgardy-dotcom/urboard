# Run from repository root with Node and Playwright installed. Uses synthetic fixtures only.
from pathlib import Path as P
import os,json,subprocess as sp,sys,hashlib
o=P('tests/out')
o.mkdir(exist_ok=True,parents=True)
def read(f):return P(f).read_bytes()
def vcheck():return {'sha256':hashlib.sha256(read('board.html')).hexdigest()}


src=read('board.html').decode()
fn=src[src.index('function split91('):].split('\nfunction ',1)[0].split('\n\nconst ',1)[0]
fn=fn[:fn.index('\n}')+2]
alt="function split91({days=[],minutes,chunk,due=''}) {\n if(!Number.isInteger(minutes)||minutes<10||minutes>480||!Number.isInteger(chunk)||chunk<15||chunk>90||!Array.isArray(days))return [];\n const all=new Map([[0,[]]]);\n for(const {d,from,to,capacity,busy=[]} of days.slice(0,7)){\n  if((due&&d>due)||from>=to||capacity<10)continue;\n  const gaps=[];let cur=from;\n  for(const [a,b] of [...busy,[to+5,to+5]].sort((a,b)=>a[0]-b[0])){\n    let end=Math.min(a-5,to);\n    if(end-cur>=10)gaps.push([cur,end-cur]);\n    cur=Math.max(cur,b+5);\n  }\n  let best=[[],[],[],[]];best[0][0]=[];\n  for(const [st,len] of gaps){\n   for(let j=2;j>=0;j--)for(const [k,path] of best[j].entries()){\n    if(!path)continue;\n    for(let n=1;n<=3-j;n++){\n     const max=Math.min(n*chunk,len-(n-1)*5,capacity-k,minutes-k);\n     for(let v=n*10;v<=max;v++){\n      if(best[j+n][k+v])continue;\n      let left=v,a=st;const add=[];\n      for(let r=n;r;r--){const min=Math.min(chunk,left-10*(r-1));left-=min;add.push({d,at:String(Math.floor(a/60)).padStart(2,'0')+':'+String(a%60).padStart(2,'0'),min});a+=min+5}\n      best[j+n][k+v]=path.concat(add)\n     }\n    }\n   }\n  }\n  const last=[...all].sort((a,b)=>b[0]-a[0]);\n  for(const [k,path] of last)for(let j=1;j<=3;j++)for(let v=10;v<=Math.min(minutes-k,best[j].length-1);v++){\n   if(!best[j][v]||(all.get(k+v)?.length??99)<=path.length+j)continue;\n   all.set(k+v,path.concat(best[j][v]))\n  }\n }\n return all.get(minutes)||[]\n}".replace('function split91(', 'function reference91(')
check=r"""
const assert=require('node:assert/strict')
let seed=9100;const rnd=n=>{seed=seed*16807%2147483647;return seed%n}
let fit=0,no=0;
for(let j=0;j<600;j++){
 const days=Array.from({length:1+rnd(7)},(_,i)=>({d:'2026-12-'+(14+i),from:540+rnd(45),to:930+rnd(90),capacity:rnd(200),busy:Array.from({length:rnd(9)},()=>{const n=490+rnd(500);return[n,n+10+rnd(120)]})}));
 const q={days,minutes:10+rnd(240),chunk:15+rnd(70),due:rnd(2)?'':'2026-12-'+(14+rnd(7))},s=JSON.stringify(q);
 const result=split91(q),ref=reference91(q);
 assert.equal(JSON.stringify(q),s);
 assert.equal(result.length,ref.length,s);
 if(!result.length){no++;continue}
 fit++;
 let sum=0;
 for(const d of days){
  let spent=0,n=0,prev=-10;
  for(const x of result.filter(x=>x.d===d.d)){
   const t=+x.at.slice(0,2)*60+(+x.at.slice(3)),end=t+x.min;
   assert.ok(x.min>=10&&x.min<=q.chunk&&t>=d.from&&end<=d.to&&t>=prev+5);
   assert.ok(!q.due||x.d<=q.due);
   assert.ok(!d.busy.some(([u,v])=>t<v+5&&end+5>u));
   prev=end;n++;spent+=x.min;
  }
  assert.ok(n<=3&&spent<=d.capacity);sum+=spent
 }
 assert.equal(sum,q.minutes)
}
console.log('PASS 600 independent comparisons',fit,'scheduled',no,'no fit')
"""
sp.run(['node','-'],input=(fn+'\n'+alt+'\n'+check).encode(),check=True)


p=P('tests/test_board.py').resolve()
z=p.read_text(encoding="utf-8-sig")
src=read('board.html').decode()
js="""window.test91={initMore(){
 ubWrite(bucket78('rule90'),{list:[{rule:{when:'short',action:'star'},daily:true,last:'2001-01-01'},{rule:{when:'unplanned',action:'next'},daily:true,last:'2001-01-01'}]});
 ubWrite(bucket78('batch91'),{daily:true,last:'2001-01-01',group:'work'});
 const x=byId('c');x.locked=false;
},daily90,backRule90,saved(){return ubRead(bucket78('batchDocs91'))},current(){return byId('b')?.star&&byId('c')?.lane==='next'},
voice(){return [dictate91('Email school tomorrow, actually Friday'),dictate91('Kup chleb jutro, jednak w piątek'),dictate91('Call Tom at 9, actually at 10')]},
sample(){ubWrite('learn',{off:0,e:Array.from({length:8},(_,k)=>[k<4?'am':'pm','work',k<4?1:0,'m1',iso(T())])});return windowsLearn91()},
go,setup(pl){
 LANG=pl?'pl':'en';i18n();got.plan=got.items=got.notes=got.events=true;
 const td=iso(T()),next=iso(plus(T(),1));plans={};events=[{id:'m',d:td,t:'Meeting',at:'11:00',end:'11:50'}];rh=[];goals=[];
 items=[{id:'a',t:pl?'Modelowanie w Blenderze':'Texture the scene in Blender',lane:'next',ubGroup:'work',min:75,d:next,n:1,kind:''},{id:'b',t:'Review the worksheet',min:10,d:td,lane:'next',n:2,kind:'',ubGroup:'school'},{id:'c',t:'Confirm booking',min:25,lane:'later',n:3,kind:'',locked:true}];
 notes=[{id:'src',t:'Blender workshop: Blenderze study notes\\\\nTexture the Blender scene using an atlas. <img src=x onerror=alert()>',pr:1,cat:'study',at:new Date().toISOString()}];reset89();go('board');renderBoard()
},prep:()=>prep91(byId('a')),home(){const i=byId('a');i.lane='now';i.star=true;items=[i];plans={};ubWrite(bucket78('simple80'),true);go('today');TMODE='now';renderToday()},plan(){plan91(byId('a'))},
cap(){events.push({id:'m2',d:iso(T()),at:'10:00',end:'18:00'})},
unblock(){events=events.filter(e=>e.id!=='m2')},blocks(){return Object.values(plans).flatMap(p=>p.blocks||[]).filter(x=>x.part91)},all(){return items},notes(){return notes},
rules:rule90,draftBatch91,views91,dictate91,runBatch91,configs(){return configs91(ubRead(bucket78('rule90')))},multi(){return bundle91(this.configs())},cx(){return batchDone91().length},clear(){sh.close()},
habit(){rh=[{id:'test',name:'Stretch',type:'need',times:1,min:10}];habit91('test')},
team(){handoff89(byId('a'))},last(){return ubRead(bucket78('undoParts91'))},undo(){return undo91(bucket78('undoParts91'))},
};
"""
src=src.replace('let DAPP=null,MB=null',js+'let DAPP=null,MB=null').replace("const nowM=()=>{const d=new Date();","const nowM=()=>{return 630;const d=new Date();")
f=o/'test91-extras.html';f.write_text(src,encoding='utf8')
os.environ['BOARD']=str(f.resolve())
a=z[:z.index('    pg = page()')]+r"""
    from io import BytesIO
    from PIL import Image
    def snap(k):
        pg.wait_for_timeout(330)
        assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        if pg.locator('#flow76:visible').count():
            assert pg.locator('#flow76').evaluate("e=>e.scrollWidth<=e.clientWidth+2"),k
        im=Image.open(BytesIO(pg.screenshot()))
        if w>900:im.thumbnail((920,770))
        im.save(_O+'/'+k+str(w)+'.png')

    pg=page(390,844,mobile=True)
    pg.set_default_timeout(3900)
    ev=pg.evaluate
    ev('test91.setup(false);test91.initMore()')
    v=ev('test91.voice()')
    assert v==['Email school Friday','Kup chleb w piątek','Call Tom at 10'],v
    assert ev('test91.sample().k')=='am'
    print('PASS corrected day and time EN/PL and learned time window')
    ev("test91.daily90()")
    pg.wait_for_function("test91.current()")
    assert ev('test91.saved().length===1 && test91.saved()[0].id==="a"')
    assert ev("test91.backRule90()")
    pg.wait_for_function("!test91.current()")
    ev("test91.daily90()")
    assert not ev("test91.current()")
    print('PASS two-rule batch, draft automation, group match, undo and no daily repeat')
    assert not pg.errs,pg.errs
    pg.close()
    b.close()
assert not fails,fails
"""
exec(compile(a,'tests/out/extrasTrace91.py','exec'),{'__file__':str(p)})


p=P('tests/test_board.py').resolve()
z=p.read_text(encoding="utf-8-sig")
src=read('board.html').decode()
js="""window.test91={evening91,eveningPlan91,review87,resetE(){
 const d=iso(T());const i=byId('a');i.d='';i.min=25;window.clock91=1315;
 plans[d]={date:d,hours:6,blocks:[{kind:'task',ref:'a',id:'aa',t:i.t,min:25,at:'14:00',flex81:'14:00',flexMin81:25},{kind:'task',ref:'b',id:'bb',t:'Fixed',min:10,at:'15:00',fixed:true}]};
 events=[{d:iso(plus(T(),1)),at:'09:00',end:'11:00',id:'m'}]
},receipt(){return ubRead(bucket78('carryUndo91'))},undoCarry(){return undoCarry91(bucket78('carry91'),this.receipt())},
p(){return plans[iso(T())]?.blocks?.map(x=>x.id)},temp(){return schedule87().unscheduled},go,setup(pl){
 LANG=pl?'pl':'en';i18n();got.plan=got.items=got.notes=got.events=true;
 const td=iso(T()),next=iso(plus(T(),1));plans={};events=[{id:'m',d:td,t:'Meeting',at:'11:00',end:'11:50'}];rh=[];goals=[];
 items=[{id:'a',t:pl?'Modelowanie w Blenderze':'Texture the scene in Blender',lane:'next',ubGroup:'work',min:75,d:next,n:1,kind:''},{id:'b',t:'Review the worksheet',min:10,d:td,lane:'next',n:2,kind:'',ubGroup:'school'},{id:'c',t:'Confirm booking',min:25,lane:'later',n:3,kind:'',locked:true}];
 notes=[{id:'src',t:'Blender workshop: Blenderze study notes\\\\nTexture the Blender scene using an atlas. <img src=x onerror=alert()>',pr:1,cat:'study',at:new Date().toISOString()}];reset89();go('board');renderBoard()
},prep:()=>prep91(byId('a')),home(){const i=byId('a');i.lane='now';i.star=true;items=[i];plans={};ubWrite(bucket78('simple80'),true);go('today');TMODE='now';renderToday()},plan(){plan91(byId('a'))},
cap(){events.push({id:'m2',d:iso(T()),at:'10:00',end:'18:00'})},
unblock(){events=events.filter(e=>e.id!=='m2')},blocks(){return Object.values(plans).flatMap(p=>p.blocks||[]).filter(x=>x.part91)},all(){return items},notes(){return notes},
rules:rule90,draftBatch91,views91,dictate91,runBatch91,configs(){return configs91(ubRead(bucket78('rule90')))},multi(){return bundle91(this.configs())},cx(){return batchDone91().length},clear(){sh.close()},
habit(){rh=[{id:'test',name:'Stretch',type:'need',times:1,min:10}];habit91('test')},
team(){handoff89(byId('a'))},last(){return ubRead(bucket78('undoParts91'))},undo(){return undo91(bucket78('undoParts91'))},
};
"""
src=src.replace('let DAPP=null,MB=null',js+'let DAPP=null,MB=null').replace("const nowM=()=>{const d=new Date();","const nowM=()=>{return window.clock91??630;const d=new Date();")
f=o/'test91-carry.html';f.write_text(src,encoding='utf8')
os.environ['BOARD']=str(f.resolve())
a=z[:z.index('    pg = page()')]+r"""
    from io import BytesIO
    from PIL import Image
    def snap(k):
        pg.wait_for_timeout(330)
        assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        if pg.locator('#flow76:visible').count():
            assert pg.locator('#flow76').evaluate("e=>e.scrollWidth<=e.clientWidth+2"),k
        im=Image.open(BytesIO(pg.screenshot()))
        if w>900:im.thumbnail((920,770))
        im.save(_O+'/'+k+str(w)+'.png')

    w=390
    pg=page(390,844,mobile=True)
    pg.set_default_timeout(3900)
    ev=pg.evaluate
    ev('test91.setup(false);test91.resetE()')
    ev('test91.evening91()')
    assert ev('test91.p()')==['aa','bb']
    ev('test91.review87()')
    pg.click('#carry91 summary')
    pg.check('#evening91')
    pg.click('#close76')
    print('eligible', ev('test91.temp()'))
    assert ev('test91.eveningPlan91()?.rows.length')==1
    ev('test91.evening91()')
    pg.wait_for_function('test91.p()?.length===1')
    r=ev('test91.receipt().rows')
    assert r[0]['at']>='11:05' and r[0]['d']=='2026-12-07',r
    assert ev('test91.p()')==['bb']
    ev('test91.review87()')
    snap('evening91')
    pg.click('#undoCarry91')
    pg.wait_for_function('test91.p()?.length===2')
    ev('test91.evening91()')
    assert ev('test91.p()')==['aa','bb']
    assert not pg.errs,pg.errs
    print('PASS disabled by default, protected times and meetings, once per evening, undo')
    b.close()
assert not fails,fails
"""
exec(compile(a,'tests/out/carryTrace91.py','exec'),{'__file__':str(p)})


p=P('tests/test_board.py').resolve()
z=p.read_text(encoding="utf-8-sig")
src=read('board.html').decode()
js="""window.test91={go,setup(pl){
 LANG=pl?'pl':'en';i18n();got.plan=got.items=got.notes=got.events=true;
 const td=iso(T()),next=iso(plus(T(),1));plans={};events=[{id:'m',d:td,t:'Meeting',at:'11:00',end:'11:50'}];rh=[];goals=[];
 items=[{id:'a',t:pl?'Modelowanie w Blenderze':'Texture the scene in Blender',lane:'next',ubGroup:'work',min:75,d:next,n:1,kind:''},{id:'b',t:'Review the worksheet',min:10,d:td,lane:'next',n:2,kind:'',ubGroup:'school'},{id:'c',t:'Confirm booking',min:25,lane:'later',n:3,kind:'',locked:true}];
 notes=[{id:'src',t:'Blender workshop: Blenderze study notes\\\\nTexture the Blender scene using an atlas. <img src=x onerror=alert()>',pr:1,cat:'study',at:new Date().toISOString()}];reset89();go('board');renderBoard()
},prep:()=>prep91(byId('a')),home(){const i=byId('a');i.lane='now';i.star=true;items=[i];plans={};ubWrite(bucket78('simple80'),true);go('today');TMODE='now';renderToday()},plan(){plan91(byId('a'))},
cap(){events.push({id:'m2',d:iso(T()),at:'10:00',end:'18:00'})},
unblock(){events=events.filter(e=>e.id!=='m2')},blocks(){return Object.values(plans).flatMap(p=>p.blocks||[]).filter(x=>x.part91)},all(){return items},notes(){return notes},
rules:rule90,draftBatch91,views91,dictate91,runBatch91,configs(){return configs91(ubRead(bucket78('rule90')))},multi(){return bundle91(this.configs())},cx(){return batchDone91().length},clear(){sh.close()},
habit(){rh=[{id:'test',name:'Stretch',type:'need',times:1,min:10}];habit91('test')},
team(){handoff89(byId('a'))},last(){return ubRead(bucket78('undoParts91'))},undo(){return undo91(bucket78('undoParts91'))},
};
"""
src=src.replace('let DAPP=null,MB=null',js+'let DAPP=null,MB=null').replace("const nowM=()=>{const d=new Date();","const nowM=()=>{return 630;const d=new Date();")
f=o/'test91-app.html';f.write_text(src,encoding='utf8')
os.environ['BOARD']=str(f.resolve())
a=z[:z.index('    pg = page()')]+r"""
    from io import BytesIO
    from PIL import Image
    def snap(k):
        pg.wait_for_timeout(330)
        assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        if pg.locator('#flow76:visible').count():
            assert pg.locator('#flow76').evaluate("e=>e.scrollWidth<=e.clientWidth+2"),k
        im=Image.open(BytesIO(pg.screenshot()))
        if w>900:im.thumbnail((920,770))
        im.save(_O+'/'+k+str(w)+'.png')
    for w,h in [(390,844),(1366,920),(320,700)]:
        pg=page(w,h,mobile=w<700,scheme='light' if w!=320 else 'dark')
        pg.set_default_timeout(3900)
        ev=pg.evaluate
        ev("test91.setup("+('true' if w==320 else 'false')+")")
        pg.click('[data-do89=open]')
        pg.click('[data-do89=named]')
        pg.fill('#name91','Work')
        pg.click('#save91')
        pg.click('[data-use91]')
        assert not pg.errs,pg.errs
        ev("test91.prep()")
        assert '.blend' in pg.inner_text('.prep91')
        pg.click('#sources91 summary')
        pg.click('[data-src91]')
        assert pg.locator('#sources91 [data-full]').count()==1
        pg.click('[data-src91]')
        pg.click('[data-quote91]')
        assert 'atlas' in pg.input_value('#seed91')
        assert not pg.locator('#sources91 img').count()
        pg.click('#sources91 summary')
        snap("draft91")
        pg.click('#close76')
        ev('test91.prep()')
        assert 'atlas' in pg.input_value('#seed91')
        pg.click('#now91')
        pg.wait_for_selector('#focus')
        pg.click('#fExit')
        print('PASS named views, cited drafts, escaping, reopen and start',w)
        pg.close()
        pg=page(w,h,mobile=w<700,scheme='dark' if w==320 else 'light');ev=pg.evaluate
        pg.set_default_timeout(4300)
        ev('test91.setup('+('true' if w==320 else 'false')+');test91.plan()')
        snap('parts91')
        assert not pg.is_disabled('#book91')
        pg.click('[data-slot91="0"]')
        pg.fill('#at91','11:10')
        pg.click('#place91')
        assert pg.inner_text('#warning91')
        pg.fill('#at91','14:00')
        pg.click('#place91')
        assert '14:00' in pg.inner_text('#preview91')
        if w==1366:
            pg.drag_and_drop('[data-slot91="2"]','.load91 button:nth-child(2)')
            assert 'Mon' in pg.inner_text('#preview91')
        ev('test91.plan()')
        ev("test91.cap()")
        pg.click('#book91')
        assert pg.inner_text('#warning91') and not ev("test91.blocks().length")
        ev("test91.unblock(); test91.plan()")
        pg.click('#book91')
        pg.wait_for_function("test91.blocks().length===3")
        rows=ev('test91.blocks()')
        assert sum(r['min'] for r in rows)==75 and sum(bool(r['slice75']) for r in rows)==2,rows
        assert ev('test91.last().length>0')
        ev("test91.undo()")
        pg.wait_for_function("test91.blocks().length===0")
        print('PASS split, stale detection, guarded undo',w)
        ev("test91.rules()")
        pg.select_option('#when90','short')
        pg.check('#repeat90')
        pg.click('#saveRule90')
        ev('test91.rules()')
        pg.click('[data-rule91="1"]')
        pg.select_option('#when90','due')
        pg.select_option('#action90','later')
        pg.click('#saveRule90')
        assert ev('test91.configs().length')==2
        print('PASS multiple rules',w)
        ev("test91.draftBatch91()")
        pg.click('#create91')
        assert ev('test91.cx()')==2
        pg.click('#back91')
        assert ev('test91.cx()')==0
        pg.click('#close76')
        ev('test91.team()')
        pg.click('.thread91 summary')
        pg.fill('.thread91 textarea','Revised. <i>Hello</i>')
        pg.click('.thread91 button')
        pg.wait_for_selector('.thread91 article')
        assert not pg.locator('.thread91 article i').count()
        pg.click('#close76')
        ev('test91.habit()')
        pg.fill('#after91','Coffee')
        pg.click('#keep91')
        ev('test91.habit()')
        assert pg.input_value('#after91')=='Coffee'
        pg.click('#close76')
        ev('test91.home()')
        pg.wait_for_timeout(3300)
        snap('start91')
        assert pg.locator('[data-go81]').is_visible()
        assert '.blend' in pg.inner_text('.hero81')
        pg.click('[data-go81]')
        pg.wait_for_selector('#focus')
        pg.click('#fExit')
        assert not pg.errs,pg.errs
        print('PASS draft queue undo, team update, routine and home',w)
        pg.close()
    b.close()
assert not fails,fails
"""
(o/'trace91.py').write_text(a,encoding='utf8')
exec(compile(a,'tests/out/trace91.py','exec'),{'__file__':str(p)})
