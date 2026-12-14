from pathlib import Path
import sys,subprocess
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
s=(root/'board.html').read_text(encoding='utf-8')
code=s[s.index('function agenda75('):s.index('// Time estimates never')]
code+="""
let seed=289;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n}
function check(v,label){if(!v)throw Error(label)}
for(let j=0;j<800;j++){
 const m=rnd(1440),end=Math.min(1440,m+rnd(180)),b=Array.from({length:6},()=>{const s=m+rnd(250)-50;return [s,s+1+rnd(40)]}),r=Array.from({length:12},(_,k)=>({id:String(k),min:rnd(99)+1}));
 const out=agenda75(r,b,m,end);
 check(out.length<=3&&new Set(out.map(t=>t.id)).size===out.length&&out.filter(t=>t.partial).length<=1,'count');
 for(const [k,t] of out.entries()){
  check(t.start%5===0&&t.start>=m&&t.start+t.min<=end,'bounds')
  check(!b.some(([a,e])=>t.start<e&&a<t.start+t.min),'busy')
  check(!k||t.start>=out[k-1].start+out[k-1].min+5,'break')
  check(t.partial?t.min>=10&&t.min<r[+t.id].min:t.min===r[+t.id].min,'length')
 }
}
console.assert=check;

{
// run after the js above is defined
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const R=(id,min)=>({id,min});
const T=(id,start,min,partial=false)=>({id,start,min,partial});
let rows=[R('a',30),R('b',20)],busy=[[540,600]];
const snap=JSON.stringify([rows,busy]);
console.assert(eq(agenda75(rows,busy,480,720),[T('a',480,30),T('b',515,20)]),'basic + 5min break');
console.assert(JSON.stringify([rows,busy])===snap,'inputs not mutated');
console.assert(eq(agenda75([R('a',90),R('b',20)],[[500,600]],480,720),[T('b',480,20),T('a',600,90)]),'earlier gap kept');
console.assert(eq(agenda75([R('a',120)],[],480,540),[T('a',480,60,true)]),'partial when no full slot');
console.assert(eq(agenda75([R('a',120)],[],480,488),[]),'partial needs >=10');
console.assert(eq(agenda75([R('a',120),R('b',120)],[],480,540),[T('a',480,60,true)]),'only one partial');
console.assert(eq(agenda75([R('a',120),R('b',30)],[],480,540),[T('b',480,30),T('a',515,25,true)]),'full first, partial in leftover');
console.assert(eq(agenda75(['t0','t1','t2','t3','t4'].map(i=>R(i,10)),[],480,720),[T('t0',480,10),T('t1',495,10),T('t2',510,10)]),'maxN default 3');
console.assert(eq(agenda75([R('a',10),R('b',10)],[[600,660],[500,620],[490,495]],480,720),[T('a',480,10),T('b',660,10)]),'unsorted overlapping busy');
console.assert(eq(agenda75([R('a',10)],[],481,600),[T('a',485,10)]),'5min grid');
console.assert(eq(agenda75([{id:1,min:5},R('x',NaN),null,R('y',15),R('y',10)],'junk',480,600),[T('y',480,15)]),'junk rows/busy, dup id once');
console.assert(eq(agenda75([R('a',10)],[[NaN,5],[700,650]],480,720),[T('a',480,10)]),'bad/swapped busy');
console.assert(eq(agenda75([R('a',10)],[],600,480),[]),'end before now');
console.assert(eq(agenda75([R('a',10)],[],480,600,0),[]),'maxN 0');
console.assert(eq(agenda75(null,[],480,600),[]),'rows not array');
console.assert(eq(agenda75([R('a',10)],[],NaN,600),[]),'NaN now');
console.log('agenda75 tests done');
}

{
const H=(n,w,p,a,ar='x')=>Array.from({length:n},()=>({a:ar,w,planned:p,actual:a}));
let r=pace75([],'x','am',28);console.assert(r.min===30&&r.samples===0&&!r.local,'empty');
r=pace75(H(4,'am',10,12),'x','am',30);console.assert(r.min===40&&r.samples===4&&r.local,'local');
r=pace75([...H(3,'am',10,12),...H(2,'pm',10,10)],'x','am',30);console.assert(!r.local&&r.samples===5&&r.min===40,'area fallback');
r=pace75([10,11,12,10,50].flatMap(a=>H(1,'am',10,a)),'x','am',20);console.assert(r.samples===4&&r.min===25,'outlier');
r=pace75(H(4,'am',10,30),'x','am',30);console.assert(r.min===45,'cap 50%');
r=pace75(H(4,'am',10,5),'x','am',30);console.assert(r.min===30,'no shorten');
r=pace75([null,{a:'x',w:'am',planned:0,actual:5},{a:'x',w:'am',planned:10,actual:-1},{a:'y',w:'am',planned:10,actual:30},{a:'x',w:'noon',planned:10,actual:30},...H(1,'am',10,10)],'x','am',20);console.assert(r.samples===1&&r.min===20,'invalid');
r=pace75([...H(5,'am',10,15),...H(12,'am',10,10)],'x','am',20);console.assert(r.samples===12&&r.min===20,'last 12');
try{pace75([],'x','am',0);console.assert(false,'no throw')}catch(e){console.assert(e instanceof RangeError,'throw')}
console.assert(rank75(1,0,0,0,0,0)>rank75(0,1,1,1,1,4),'star');
console.assert(rank75(0,1,0,0,0,0)>rank75(0,0,1,1,1,4),'due');
console.assert(rank75(0,0,1,0,0,0)>rank75(0,0,0,1,1,4),'resume');
console.assert(rank75(0,0,0,1,0,0)>rank75(0,0,0,0,1,4),'planned');
console.assert(rank75(0,0,0,0,0,3)>rank75(0,0,0,0,1,2),'learned>now');
console.assert(rank75(0,0,0,0,1,0)>rank75(0,0,0,0,0,0),'now');
console.assert(rank75(0,0,0,0,0)===rank75(0,0,0,0,0,2)&&rank75(0,0,0,0,0,9)===rank75(0,0,0,0,0,4),'learned default/clamp');
}

{
const A=(c,m)=>{if(!c)throw Error(m)},S=JSON.stringify;
// agenda75
const R=[{id:'a',min:30},{id:'b',min:45},{id:'c',min:20},{id:'d',min:15}],B=[[620,650],[700,705]],R0=S([R,B]);
const s=agenda75(R,B,601,900);
A(S([R,B])===R0,'agenda mutates input');
A(s.length>0&&s.length<=3,'count 1..3');
let parts=0;
s.forEach((x,k)=>{const r=R.find(y=>y.id===x.id);A(r,'unknown id');A(x.start%5===0&&x.start>=605&&x.start+x.min<=900,'grid/window');A(!B.some(([a,b])=>x.start<b&&a<x.start+x.min),'overlaps busy');if(x.partial){parts++;A(x.min>=10&&x.min<r.min,'bad partial')}else A(x.min===r.min,'full min changed');if(k)A(x.start>=s[k-1].start+s[k-1].min+5,'no 5 min break')});
A(parts<=1,'more than one partial');
A(new Set(s.map(x=>x.id)).size===s.length,'duplicate id');
A(S(agenda75(R,B,601,900))===S(s),'not deterministic');
A(agenda75(R,[],600,900)[0].id==='a','rank order ignored');
A(agenda75(R,[],600,900,1).length<=1,'maxN ignored');
A(agenda75(R,[[0,1440]],600,900).length===0,'all busy');
A(agenda75([],[],600,900).length===0,'empty rows');
A(agenda75([{id:'x',min:60}],[],600,608).length===0,'partial under 10');
A(agenda75(R,[[590,615]],600,900)[0].start>=615,'busy before now');
A(agenda75(R,[],1430,1440).every(x=>x.start+x.min<=1440),'past midnight');
// pace75: (history,area,window,estimate) -> {min,samples}
const H=(k,act,pl=30,a='w',w='am')=>Array.from({length:k},()=>({a,w,actual:act,planned:pl}));
const h6=H(6,60),h0=S(h6);
let p=pace75(h6,'w','am',30);
A(S(h6)===h0,'pace mutates');
A(p.samples===6&&p.min>30&&Number.isInteger(p.min),'slow history not learned');
A(pace75(H(6,10),'w','am',30).min>=30,'estimate shortened');
A(pace75(H(3,60),'w','am',30).samples<4,'too few samples');
A(pace75(h6,'x','am',30).samples===0,'area leak');

}
console.log('PASS 800 scheduling simulations')
"""
subprocess.run(['node','-'],input=code,text=True,check=True)

