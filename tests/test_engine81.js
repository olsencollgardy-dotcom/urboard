const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const source=fs.readFileSync(path.join(__dirname,"..","board.html"),"utf8").split("// Start decisions81")[1].split("// End decisions81")[0];
const {rank81,shift81,adapt81,prepare81,styles81,hero81}=Function(source+"\nreturn {rank81,shift81,adapt81,prepare81,styles81,hero81}")();
{

const C = { now: 600, day: '2026-12-14', energy: 80, free: 60 };
assert.strictEqual(rank81([], C) ?? rank81([{ id: 'x' }], { ...C, free: 0 }), null);
assert.deepStrictEqual(rank81([{ id: 'p', pinned: true }, { id: 'c', at: 605, min: 30 }], C), { id: 'c', why: 'clock', minutes: 30 });
assert.deepStrictEqual(rank81([{ id: 'r', at: 590, min: 30 }], C), { id: 'r', why: 'clock', minutes: 20 });
assert.deepStrictEqual(rank81([{ id: 'f', at: 700, min: 30 }, { id: 'd', done: true }, { id: 'b', blocked: true, pinned: true }, { id: 'x', min: 10 }], C), { id: 'x', why: 'fit', minutes: 10 });
assert.deepStrictEqual(rank81([{ id: 't', d: '2026-12-14' }, { id: 'o', d: '2026-12-10' }], C), { id: 'o', why: 'overdue', minutes: 25 });
assert.strictEqual(rank81([{ id: 'tiny', min: 3 }, { id: 'deep', min: 45 }], C).id, 'deep');
assert.deepStrictEqual(rank81([{ id: 'tiny', min: 3 }, { id: 'deep', min: 45 }], { ...C, energy: 30 }), { id: 'tiny', why: 'energy', minutes: 3 });
assert.deepStrictEqual(rank81([{ id: 'a', pinned: true, min: 90, avoid: 3 }, { id: 'b', pinned: true, min: 90 }], { ...C, energy: 40 }), { id: 'a', why: 'pin', minutes: 15 });
}
{

const B=(id,start,min,o={})=>({id,start,min,flex:true,done:false,priority:1,...o});
// overlapping + swapped calendar intervals
assert.deepStrictEqual(shift81([B('a',480,30)],[[600,650],[700,640]],{now:600,end:1440}),[{id:'a',from:480,to:700,min:30}]);
// round up to 5
assert.deepStrictEqual(shift81([B('a',480,30)],[],{now:603,end:1440}),[{id:'a',from:480,to:605,min:30}]);
// late night: exact fit to 1440, overflow rejected, end clamps
assert.deepStrictEqual(shift81([B('a',480,30)],[[1380,1410]],{now:1380,end:1500}),[{id:'a',from:480,to:1410,min:30}]);
assert.deepStrictEqual(shift81([B('a',480,35)],[[1380,1410]],{now:1380,end:1500}),[]);
assert.deepStrictEqual(shift81([B('a',480,30)],[],{now:1412,end:1440}),[]);
// fixed missed never moves; non-strict flex rejected; fixed block still protected
assert.deepStrictEqual(shift81([B('f',300,30,{flex:false})],[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81([B('f',300,30,{flex:'true'})],[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81([B('f',600,30,{flex:false}),B('a',300,30)],[],{now:600,end:1440}),[{id:'a',from:300,to:630,min:30}]);
// running / partially missed, done, future
assert.deepStrictEqual(shift81([B('r',590,30)],[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81([B('d',300,30,{done:true})],[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81([B('u',700,30)],[],{now:600,end:1440}),[]);
// duplicates and malformed
assert.deepStrictEqual(shift81([B('x',300,30),B('x',400,30)],[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81([B('n',null,30),B('z',300,0),B('h',300.5,30),B('p',300,30,{priority:NaN}),null,{}],[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81(null,[],{now:600,end:1440}),[]);
assert.deepStrictEqual(shift81([B('a',300,30)],[],{now:NaN,end:1440}),[]);
// order priority desc then earliest original, cap 3, no mutual overlap
const many=[B('a',300,30),B('b',420,30,{priority:3}),B('c',360,30,{priority:3}),B('e',400,30,{priority:2})];
assert.deepStrictEqual(shift81(many,[],{now:600,end:1440}),[
  {id:'c',from:360,to:600,min:30},{id:'b',from:420,to:630,min:30},{id:'e',from:400,to:660,min:30}]);
assert.strictEqual(shift81(many,[],{now:600,end:1440,limit:1}).length,1);
assert.deepStrictEqual(shift81(many,[],{now:600,end:1440,limit:0}),[]);
// pure + idempotent: frozen inputs, repeat call equal, applied moves not moved again
const fb=Object.freeze(many.map(Object.freeze)),fz=Object.freeze([Object.freeze([700,640])]);
const r1=shift81(fb,fz,{now:600,end:1440});
assert.deepStrictEqual(shift81(fb,fz,{now:600,end:1440}),r1);
const applied=many.map(b=>{const m=r1.find(x=>x.id===b.id);return m?{...b,start:m.to}:b;});
assert.deepStrictEqual(shift81(applied,fz,{now:600,end:1440}).map(x=>x.id),['a']);
}
{

const N = 1e7, E = (k, at, o) => Object.assign({ k, at, r: 'h1', g: 'work' }, o);
const S3 = [E('stuck', N - 3e5), E('stuck', N - 2e5), E('stuck', N - 1e5)];
assert.strictEqual(adapt81([], { now: N }), null);
assert.deepStrictEqual(adapt81(null, { r: 'h1', g: 'work', now: N, reason: 'big' }), { action: 'breakdown', hits: 0, learned: false });
assert.strictEqual(adapt81(S3.slice(1), { r: 'h1', g: 'work', now: N, reason: '' }), null);
assert.deepStrictEqual(adapt81(S3, { r: 'h1', g: 'work', now: N, reason: '' }), { action: 'tiny', hits: 3, learned: false });
assert.strictEqual(adapt81([E('stuck', 1), E('later', 2), E('big', 3), E('worked', 4), E('stuck', 5)], { r: 'h1', g: 'work', now: N }), null);
const R = S3.concat([E('rest', N - 5e4, { r: 'x' })]);
assert.strictEqual(adapt81(R, { r: 'h1', g: 'work', now: N }), null);
assert.deepStrictEqual(adapt81(R, { r: 'h1', g: 'work', now: N, reason: 'stuck' }), { action: 'tiny', hits: 3, learned: false });
assert.strictEqual(adapt81([E('dismiss', N - 5e5)].concat(S3), { r: 'h1', g: 'work', now: N }), null);
const L = [0, 1e6, 2e6].flatMap(t => [E('step', t, { r: 'h2', action: 'draft' }), E('worked', t + 6e5, { r: 'h2' })]);
assert.deepStrictEqual(adapt81(L, { r: 'h1', g: 'work', now: N, canDraft: true, reason: 'big' }), { action: 'draft', hits: 0, learned: true });
assert.deepStrictEqual(adapt81(L, { r: 'h1', g: 'work', now: N, canDraft: false, reason: 'big' }), { action: 'breakdown', hits: 0, learned: false });
const Late = [0, 3e6, 6e6].flatMap(t => [E('step', t, { r: 'h2', action: 'draft' }), E('worked', t + 15e5, { r: 'h2' })]);
assert.strictEqual(adapt81(Late, { r: 'h1', g: 'work', now: N, canDraft: true, reason: 'big' }).learned, false);
assert.strictEqual(adapt81(L, { r: 'h1', g: 'school', now: N, canDraft: true, reason: 'big' }).action, 'breakdown');
}
{

assert.strictEqual(prepare81(null,'en'),null);
assert.strictEqual(prepare81({t:'',note:''},'en'),null);
assert.deepStrictEqual(prepare81({t:'Buy',note:'milk; eggs\n- bread',kind:'list'},'en').checks,['milk','eggs','bread']);
assert.strictEqual(prepare81({t:'Buy',note:'milk',kind:'list'},'en').first,'Start with: milk');
assert.deepStrictEqual(prepare81({t:'Kup mleko, chleb i masło',kind:'list'},'pl').checks,['mleko','chleb','masło']);
assert.strictEqual(prepare81({t:'Buy',kind:'list'},'en'),null);
const m81=prepare81({t:'Email anna@x.pl',note:'invoice 12 sent;can you confirm payment date?',kind:'mail'},'en');
assert.strictEqual(m81.to,'anna@x.pl');
assert.ok(m81.body.includes('Invoice 12 sent.')&&m81.body.includes('Can you confirm payment date?'));
assert.ok(!m81.checks.includes('Add the recipient'));
const r81=prepare81({t:'Compare X vs Y',kind:'research'},'en');
assert.ok(/none yet/.test(r81.body)&&!/http/.test(r81.body+r81.checks.join('')));
assert.strictEqual(r81.first,'Search for: Compare X vs Y');
const o81=prepare81({t:'Meeting',note:'Decided: launch in May\nTODO: Tom sends deck\nmaybe hire contractor?',kind:'other'},'en');
assert.deepStrictEqual(o81.checks,['Tom sends deck','Clarify: maybe hire contractor?']);
assert.ok(o81.body.includes('Decisions\n- Decided: launch in May'));
assert.strictEqual(o81.first,'Do first: Tom sends deck');
assert.strictEqual(prepare81({t:'Wash car',kind:'other'},'en'),null);
assert.ok(prepare81({t:'Fix budget spreadsheet',kind:'other'},'en').first.startsWith('Open the file'));
assert.strictEqual(prepare81({t:'Naucz się biologii',note:'mitoza: podział komórki',kind:'study'},'pl').checks[0],'Czym jest mitoza?');
const w81=prepare81({t:'Write report',note:'sales up; costs flat',kind:'write'},'en');
assert.ok(w81.title==='Report'&&w81.body.includes('Sales up.'));
}
{

const E79=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
const EN79=(e,p)=>e,PL79=(e,p)=>p;
const x79=hero81({title:'<img onerror=x>',why:'a"b',step:'<b>',cta:'<go>',deadline:'<d>',rescue:'<r>',minutes:5,ready:true},EN79,E79);
assert.ok(!/<img|<b>|<go>|<d>|<r>/.test(x79));
assert.ok(x79.includes('&lt;img onerror=x&gt;')&&x79.includes('a&quot;b'));
assert.strictEqual((x79.match(/<button/g)||[]).length,3);
assert.strictEqual((x79.match(/data-go81/g)||[]).length,1);
assert.strictEqual((x79.match(/data-help81/g)||[]).length,1);
assert.strictEqual((x79.match(/data-more81/g)||[]).length,1);
assert.ok(x79.includes('~5 min'));
const p79=hero81({title:'Faktura',minutes:NaN},PL79,E79);
assert.ok(p79.includes('Zacznij')&&p79.includes('Więcej')&&p79.includes('Nie wiem, jak zacząć'));
assert.ok(!p79.includes('min<')&&!p79.includes('NaN'));
assert.ok(hero81({paused:true,cta:'Go'},PL79,E79).includes('Wznów'));
assert.ok(hero81(null,EN79,E79).includes('Choose one small thing'));
const long79=hero81({title:'x'.repeat(500)},EN79,E79);
assert.ok(long79.includes('…')&&!long79.includes('x'.repeat(121)));
assert.ok(styles81().includes('.hero81')&&styles81().includes('var(--accent'));
}
console.log("PASS decisions 81");
