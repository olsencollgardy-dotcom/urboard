// Deliberately local. Extract the same pure rules the browser uses, without a real board.
const fs=require('fs'), path=require('path'),assert=require('assert').strict;
const s=fs.readFileSync(path.join(__dirname,'..','board.html'),'utf8');
const range=(a,b)=>{let i=s.indexOf(a),j=s.indexOf(b,i);assert.ok(i>=0&&j>i,a);return s.slice(i,j)+'\n'};
const pure=range('function agenda75(','const ceil5=')+range('const {split76,merge76,item:fromLine78}', 'function score76(')+range('const {make77','const {advise77')+range('// Rules78 autorun','// End78 autorun')+range('// Rules78 minutes','// End78 minutes')+range('// Outcomes79','// End outcomes79');
const {deliver78,split76,run78,make77,step79,when79,tally79,suggest79,trim79}=Function(pure+'return {deliver78,split76,run78,make77,step79,when79,tally79,suggest79,trim79}')()
const day='2026-12-07',task=(id,min,x={})=>({id,t:id,lane:'now',ubGroup:'work',min,...x});
const imp=task('priority',60,{star:true,d:day}),chores=[1,2,3].map(n=>task('a'+n,5));
const run=(items,gap,extra={})=>run78({items,now:600,busy:[[600+gap,780]],energy:100,span:180,limit:3,date:day,...extra});
for(let gap=10;gap<=55;gap+=5)for(let k=0;k<=3;k++){
 const ids=run([imp,...chores.slice(0,k)],gap);
 assert.equal(ids[0]?.id,'priority');assert.ok(ids[0].min>=10&&ids[0].min<=gap)
}
assert.equal(run([imp,...chores],30)[0].min,30);
assert.equal(run([{...imp,split79:false},...chores],30)[0].id,'a1');
assert.equal(run([imp,task('deadline',5,{hard79:'10:05',d:day})],30)[0].id,'deadline');
assert.equal(run([imp],55,{energy:20,low79:10})[0].min,10);
assert.equal(run([task('tomorrow',210,{d:'2026-12-08'})],90)[0].reason,'ahead');
console.log('PASS 40 priority cases and exception paths');
const cases=[["PL","Napisz do biura",1],["PL","Kup mleko, jajka i chleb",1],["PL","Sprawdź, czy wysłano wniosek",1],["PL","Pytanie: Kto zatwierdzi?",0],["PL","Decyzja: Wersja A",0],["PL","- [x] Zadzwoń do biura",0],["EN","- [ ] Book train",1],["EN","TODO: Pay invoice tomorrow",1],["EN","Buy fruit and milk",1],["EN","Decided: Use version B",0],["EN","Send the file\nCall the office",2],["EN","Q: Who approves?",0],["PL","Muszę jutro wysłać raport i zadzwonić do Oli",2],["PL","Kup mleko i napisz do biura",2],["PL","Jutro o 10 przygotuj prezentację, nie, jednak o 14",1],["PL","Wyślij fakturę jutro; zadzwoń w piątek",2],["PL","Zrób model donuta w Blenderze",1],["PL","Wysłałem już raport do klienta",0],["EN","Call with client went well",0],["EN","I need to book a train and call the office",2],["EN","Tomorrow I should review my notes",1],["EN","Email the client and update the invoice",2],["EN","Please finish the animation today",1],["EN","Finished the assignment yesterday",0]];
let matches=0;
for(const [lang,t,n] of cases){
 const a=deliver78(t,lang==='PL').actions;
 if(a.length!==n)console.log('Mismatch',t,a);else matches++
}
assert.equal(matches,cases.length);
assert.equal(split76('Muszę jutro wysłać raport i zadzwonić do Oli').length,2);
assert.ok(split76('Muszę jutro wysłać raport i zadzwonić do Oli').every(x=>x.due===1));
assert.equal(split76('Kup chleb i mleko').length,1);
for(const s of ['Nie drukuj biletów','Do not print tickets','Nie wysyłaj raportu'])assert.equal(deliver78(s,true).actions.length,0);
assert.deepEqual(deliver78('Wydrukuj bilety, nie mapę',true).actions,['Wydrukuj bilety, nie mapę']);
assert.deepEqual(deliver78('Print the tickets, not the map',false).actions,['Print the tickets, not the map']);
for(const [text,days] of [['Send by Friday',4],['Wyślij raport w piątek o 17:00',4],['Submit by 2026-12-11',4],['Wyślij raport 11 grudnia',4],['jutro',1],['dzisiaj',0],['pojutrze',2],['by tomorrow',1]])assert.equal(when79(text,day).due,days,text);
assert.equal(when79('Jutro o 10 przygotuj prezentację, nie, jednak o 14',day).at,'14:00');
assert.equal(when79('Tuesday, actually Friday',day).due,4);
assert.ok(when79('by 2026-02-31',day).uncertain);
console.log('PASS 24 capture examples, dates and corrections');
for(const [t,k] of [["Napisz do biura o nowy termin","mail"],["Spakuj ręcznik i okulary","list"],["Porównaj Blender i Maya","research"],["Powtórz słówka","study"],["Napisz raport miesięczny","write"],["Zrób model donuta w Blenderze","work"],["Sprawdź, czy wysłano wniosek","work"],["Przygotuj plecak na jutro","work"],["Popraw oświetlenie w Roblox Studio","work"],["Review the final render in Blender","work"],["Check the oven","work"],["Learn how to shade a sphere","study"]]){
 const result=make77({t},true);
 assert.equal(result.kind,k,t);
 assert.ok(step79({t},k,'big',true).trim().length>4)
}
console.log('PASS 12 task routes and first steps');
let e=[],time=Date.parse(day+'T11:00:00Z');
function record(k,sec,r='task1',v=0,d=day){e.push({id:'ev'+e.length,at:time+sec*1000,k,r,v,d,g:'school'})}
record('begin',0);record('pick',1,'task1',2);record('show',3);record('cue',4);record('edit',8);record('edit',12);record('done',20);
let result=()=>tally79(trim79(e,day),day).before;
assert.equal(result().finished,1);assert.equal(result().returns,1);assert.equal(result().median,5);
record('reopen',33);assert.equal(result().finished,0);
record('cue',50);record('break',51);record('edit',60);
assert.equal(result().returns,1);assert.equal(result().breaks,1);
record('cue',70);record('edit',500);assert.equal(result().returns,1);
assert.equal(tally79(e,'2026-12-21').stage,'trial');
assert.equal(tally79(e,'2027-01-05').stage,'review');
assert.equal(suggest79(e,'work'),null);
for(let n=0;n<6;n++){record('attempt',600+n*90,'practice'+n,n%2?25:10);if(!(n%2))record('edit',620+n*90,'practice'+n)}
assert.equal(suggest79(e,'school')?.minutes,10);
assert.equal(suggest79(e,'work'),null);
assert.ok(!JSON.stringify(trim79([...e,{...e[0],id:'ev999',k:'edit',text:'private note'}],day)).includes('private note'));
console.log('PASS recorded progress, recovery, reopening and personalized preference');

function verify79(api,assert){
 const R=[],C=[],S=[],D='2026-12-14';
 const route=[['Fix Blender rig weights','work'],['Script Roblox leaderboard','work'],['Model low-poly chair in Blender','work'],['Debug Roblox Studio datastore','work'],['Write Roblox datastore script','work'],['Export Blender model to Roblox 30 min','work'],['Fix bug in board.html','work'],['Call dentist','work'],['Compare Godot vs Unity for 2D','research'],['Which is cheaper, Allegro or Amazon?','research'],['Research cheap flights to Rome','research'],['Why does photosynthesis need light?','study'],['What is a derivative?','study'],['Review chapter 4 for exam','study'],['Buy milk, eggs and bread','list'],['Pack charger and passport','list'],['Email Anna about invoice','mail'],['Reply to John re: contract','mail'],['Write report on Q3 sales','write'],
 ['Popraw animację w Blenderze','work',1],['Zaskryptuj sklep w Roblox Studio','work',1],['Napisz skrypt Lua do Roblox','work',1],['Wyrenderuj scenę w Blenderze 45 min','work',1],['Zadzwoń do mamy','work',1],['Porównaj Blender i Maya','research',1],['Co jest lepsze: Allegro czy OLX?','research',1],['Zbadaj ceny prądu','research',1],['Dlaczego niebo jest niebieskie?','study',1],['Jak działa pochodna?','study',1],['Powtórz rozdział 3 na kolokwium','study',1],['Kup mleko, jajka i chleb','list',1],['Spakuj ładowarkę i paszport','list',1],['Napisz do Kasi w sprawie faktury','mail',1],['Odpisz szefowi','mail',1],['Napisz esej o Mickiewiczu','write',1],['Raport kwartalny','write',1]];
 for(const [t,e,pl] of route){let a;try{a=api.make77({t},!!pl).kind}catch(x){a='ERR'}R.push({t,expected:e,actual:a})}
 const cap=['Call Anna tomorrow|1','Email Bob and buy milk|2','Called the dentist yesterday|0',"Don't email Bob|0",'Do not call Ann on Friday|0','Fix the login bug on Monday|1','Send invoice, no wait, send quote|1','Call Tom — actually email Tom|1','The report is on the desk|0','Meeting notes from the call|0','Decided: use Postgres|0','Should we ship Friday?|0','Book flights, pay rent and call mom|3','- [x] Done item\n- [ ] Pay rent|1','Order review was positive|0','Sent the slides last week|0','Need to renew passport by Thursday|1','TODO: backup laptop|1','Email from Bob about lunch|0','Buy groceries on Saturday then clean kitchen|2','We will not update the server|0','Update the server and restart it|2','Coffee, keyboard, monitor|0','Remind me to water plants on Sunday|1','Finished the essay on Tuesday|0','Plan trip; check visa; pack bags|3','Call list is outdated|0','Print the tickets, not the map|1','Never mind the backup|0','Ask Kate whether the venue is free and book it|2',
 'Zadzwoń do Anny jutro|1','Napisz do Bartka i kup mleko|2','Dzwoniłem wczoraj do dentysty|0','Nie pisz do Bartka|0','Nie dzwoń w piątek do Ani|0','Napraw błąd logowania w poniedziałek|1','Wyślij fakturę, a nie, wyślij ofertę|1','Zadzwoń do Tomka, właściwie napisz maila|1','Raport leży na biurku|0','Notatki ze spotkania|0','Decyzja: zostajemy przy Postgresie|0','Czy wysyłamy w piątek?|0','Zarezerwuj lot, zapłać czynsz i zadzwoń do mamy|3','- [x] Zrobione\n- [ ] Zapłać czynsz|1','Zamówienie przyszło wczoraj|0','Wysłałam slajdy w zeszłym tygodniu|0','Muszę odnowić paszport do czwartku|1','TODO: kopia zapasowa laptopa|1','Mail od Bartka w sprawie obiadu|0','Kup zakupy w sobotę, potem posprzątaj kuchnię|2','Nie będziemy aktualizować serwera|0','Zaktualizuj serwer i go zrestartuj|2','Kawa, klawiatura, monitor|0','Przypomnij mi podlać kwiatki w niedzielę|1','Skończyłem esej we wtorek|0','Zaplanuj wyjazd; sprawdź wizę; spakuj torby|3','Lista zakupów jest nieaktualna|0','Wydrukuj bilety, nie mapę|1','Kopia zapasowa już niepotrzebna|0','Zapytaj Kasię, czy sala jest wolna, i ją zarezerwuj|2'];
 cap.forEach((s,j)=>{const k=s.lastIndexOf('|'),t=s.slice(0,k);let a;try{const r=api.deliver78(t,j>=30);a=Array.isArray(r&&r.actions)?r.actions.length:-1}catch(x){a=-1}C.push({t,expected:+s.slice(k+1),actual:a})});
 const I=(id,x)=>Object.assign({id,kind:'task',lane:'now',ubGroup:'work',min:30},x);
 const O=(items,x)=>Object.assign({items,now:480,date:D,span:180,limit:5},x);
 const run=o=>api.run78(o),sc=(id,f)=>{let ok=false;try{ok=!!f()}catch(x){}S.push({id,ok})};
 const free=(r,b)=>r.every((s,j)=>s.start>=480&&s.min>0&&b.every(([a,c])=>s.start+s.min<=a||s.start>=c)&&r.every((t,k)=>k===j||s.start+s.min<=t.start||t.start+t.min<=s.start));
 const ids=r=>r.map(s=>s.id),mix=()=>[I('a'),I('b',{star:true}),I('c',{d:'2026-12-13'}),I('d',{lane:'next',min:50})];
 sc('invalid',()=>[null,{},O([]),O(mix(),{date:'14.12.2026'}),O(mix(),{now:NaN}),O(mix(),{group:'x'})].every(o=>{const r=run(o);return Array.isArray(r)&&!r.length}));
 sc('unchanged-inputs',()=>{const o=O(mix(),{busy:[[500,520]],blocks:[{at:'10:00',min:30}],history:['zz']}),c=JSON.stringify(o);run(o);const m={t:'Fix Blender rig',note:'x'},mc=JSON.stringify(m);api.make77(m,true);assert.strictEqual(JSON.stringify(m),mc);return JSON.stringify(o)===c});
 sc('deterministic',()=>JSON.stringify(run(O(mix())))===JSON.stringify(run(O(mix()))));
 sc('overdue-first',()=>run(O(mix()))[0].id==='c');
 sc('future-due-excluded',()=>!ids(run(O([I('f',{d:'2026-12-15'}),I('a')]))).includes('f'));
 sc('bad-date-excluded',()=>!ids(run(O([I('x',{d:'tomorrow'}),I('a')]))).includes('x'));
 sc('appointment-blocks',()=>free(run(O(mix(),{blocks:[{at:'08:00',min:60},{at:'10:00',min:15}]})),[[480,540],[600,615]]));
 sc('busy-free-window',()=>{const r=run(O(mix(),{busy:[[480,600]]}));return r.length&&free(r,[[480,600]])&&r.every(s=>s.start+s.min<=660)});
 sc('no-window',()=>run(O(mix(),{busy:[[0,1440]]})).length===0);
 sc('limit',()=>run(O(mix(),{limit:2})).length<=2&&run(O(mix(),{limit:99})).length<=5);
 sc('dup-id-skipped',()=>!ids(run(O([I('a'),I('a',{star:true}),I('b')]))).includes('a'));
 sc('history-skipped',()=>!ids(run(O(mix(),{history:['b']}))).includes('b'));
 sc('energy-cap-25',()=>run(O([I('L',{min:90})],{energy:30})).every(s=>s.min<=25));
 sc('low79-cap-10',()=>{const r=run(O([I('L',{min:90,star:true}),I('M',{min:40})],{energy:20,low79:10}));return r.length&&r.every(s=>s.min<=10)});
 sc('split79-full-or-skip',()=>run(O([I('W',{min:120,split79:false}),I('a')],{span:60})).every(s=>s.id!=='W'||(s.min===120&&!s.partial)));
 sc('hard79-due-time',()=>{const r=run(O([I('p',{d:D,min:20}),I('h',{d:D,min:30,hard79:'09:00'})]));return r[0].id==='h'&&r[0].start+r[0].min<=540});
 sc('slice-before-chore',()=>{const r=run(O([I('c1',{min:20}),I('S',{lane:'next',star:true,min:90})],{span:30}));return r[0].id==='S'&&r[0].min>=10});
 sc('priority-monotone',()=>{const base=mix(),up=base.map(i=>i.id==='a'?Object.assign({},i,{star:true}):i);const p=x=>{const r=ids(run(O(x)));return r.includes('a')?r.indexOf('a'):99};return p(up)<=p(base)});
 sc('group-filter',()=>run(O([I('w'),I('s',{ubGroup:'school'})],{group:'school'})).every(s=>s.id==='s'));
 return {routing:R,capture:C,schedule:S,draftScenarios:[
  'Load v78 localStorage snapshot, open v79 on Windows Chrome and Android WebView: data migrates, version key bumps only after successful write+readback, reload shows identical tasks',
  'Simulate quota-exceeded / write failure during save: previous stored version stays intact, user sees PL/EN notice, no half-written state',
  'Energy <40 with low79=10: Today view shows 10-min slices, starred/due slice before chores, appointments never overlapped across midnight-free day',
  'Capture mixed PL/EN paste with negation, past events and correction: only real actions become tasks, undo restores prior list exactly',
  'Offline airplane mode + language toggle mid-session: no network calls, routing kinds and labels switch PL/EN without losing unsaved input'
 ]};
}

const review=verify79({run78,make77,step79,when79,deliver78},assert)
for(const k of ['routing','capture','schedule']){
 const failures=review[k].filter(x=>x.ok===false||x.actual!==x.expected)
 console.log('Extra cases',k,review[k].length-failures.length,'/',review[k].length)
 if(failures.length)console.log(JSON.stringify(failures))
 if(k==='schedule')assert.equal(failures.length,0)
 if(k==='routing')assert.ok(failures.length<=3)
 if(k==='capture')assert.ok(failures.length<=6)
}
