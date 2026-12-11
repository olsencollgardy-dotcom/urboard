# v93: richer task rules (conditions + and, two actions, otherwise path, run as soon as it matches, recent runs).
# Synthetic data only. Run from the repository root: python tests/test_v93.py (Playwright for Python and Node on PATH).
from pathlib import Path as P
import os, subprocess as sp

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_text(encoding='utf-8')

# ---- 1. the pure engine, in Node
eng = src[src.index('const W93='):src.index('function ctx93(')]
js = eng + r"""
const assert=require('node:assert/strict');
const D='2026-12-14',R=(id,x={})=>({id,t:id,kind:'',lane:'next',min:30,group:'work',d:'',star:false,...x});
const C=(x={})=>({day:D,nowCount:0,nowCap:3,reply:new Set(),...x});
const ids=r=>r.map(x=>x.id);
// basic match, two actions
let r=flow93([R('a',{t:'Pay the invoice'}),R('b',{t:'Read'})],{group:'',when:'text',text:'invoice',action:'star',also:'today'},C());
assert.deepEqual(r,[{id:'a',patch:{star:true,d:D},path:'match'}]);
// otherwise path
r=flow93([R('a',{t:'Pay the invoice'}),R('b',{t:'Read'})],{when:'text',text:'INVOICE',action:'star',otherwise:'later'},C());
assert.deepEqual(r.map(x=>[x.id,x.path,x.patch]),[['a','match',{star:true}],['b','else',{lane:'later'}]]);
// and-condition
r=flow93([R('a',{d:'2026-12-10',min:10}),R('b',{d:'2026-12-10',min:40}),R('c',{min:10})],{when:'overdue',and:'short',action:'now'},C());
assert.deepEqual(ids(r),['a']);
// Now cap respected, others still get other actions
r=flow93([R('a'),R('b'),R('c')],{when:'unplanned',action:'now',also:'star'},C({nowCount:2,nowCap:3}));
assert.deepEqual(r.map(x=>x.patch),[{lane:'now',star:true},{star:true},{star:true}]);
// later never parks a task due today or overdue
r=flow93([R('a',{d:D}),R('b',{d:'2026-12-20'})],{when:'plain',action:'later'},C());
assert.deepEqual(ids(r),['b']);
// dates
r=flow93([R('a'),R('b',{d:'2026-12-31'})],{when:'plain',action:'tomorrow'},C());
assert.deepEqual(r.map(x=>x.patch.d),['2026-12-15','2026-12-15']);
r=flow93([R('a',{d:'2026-12-28'})],{when:'plain',action:'week'},C({day:'2026-12-28'}));
assert.deepEqual(r[0].patch,{d:'2027-01-04'});
r=flow93([R('a',{d:'2026-12-20'}),R('b')],{when:'plain',action:'nodate'},C());
assert.deepEqual(r,[{id:'a',patch:{d:''},path:'match'}]);
// step only when empty, and needs text
r=flow93([R('a'),R('b',{step:'own step'})],{when:'plain',action:'step',step:'Open the file'},C());
assert.deepEqual(r,[{id:'a',patch:{step:'Open the file'},path:'match'}]);
assert.deepEqual(flow93([R('a')],{when:'plain',action:'step'},C()),[]);
assert.deepEqual(flow93([R('a')],{when:'text',action:'star'},C()),[]);
// waiting conditions only look at Waiting, follow2 moves the follow-up
const W=(id,x={})=>R(id,{lane:'wait',follow90:'2026-12-13',d:'2026-12-13',...x});
r=flow93([W('w'),W('x',{follow90:'2026-12-20'}),R('n')],{when:'fudue',action:'follow2',also:'star'},C());
assert.deepEqual(r,[{id:'w',patch:{follow90:'2026-12-16',d:'2026-12-16',star:true},path:'match'}]);
r=flow93([W('w'),W('x')],{when:'reply',action:'next',also:'step',step:'Read their reply'},C({reply:new Set(['x'])}));
assert.deepEqual(r,[{id:'x',patch:{lane:'next',step:'Read their reply'},path:'match'}]);
// exclusions: lanes, started, locked, timed, linked, hidden, sample, kinds, duplicates, other groups, bad dates
r=flow93([R('now',{lane:'now'}),R('done',{lane:'done'}),R('s',{started:true}),R('l',{locked:true}),R('t',{timed:true}),R('k',{linked:'x'}),R('h',{hidden:true}),R('sm',{sample:true}),R('e',{kind:'event'}),R('dup'),R('dup'),R('g',{group:'self'}),R('bd',{d:'14/12'}),R('ok')],{group:'work',when:'plain',action:'star'},C());
assert.deepEqual(ids(r),['ok']);
// invalid rules and inputs
for(const [rows,rule,ctx] of [[null,{when:'plain',action:'star'},C()],[[R('a')],null,C()],[[R('a')],{when:'nope',action:'star'},C()],[[R('a')],{when:'plain',action:'nope'},C()],[[R('a')],{when:'plain',action:'star',otherwise:'bad'},C()],[[R('a')],{when:'plain',action:'star',and:'bad'},C()],[[R('a')],{when:'plain',action:'star',group:'x'},C()],[[R('a')],{when:'plain',action:'star'},{day:'x'}]])assert.deepEqual(flow93(rows,rule,ctx),[]);
// at most 12, no mutation, deterministic
const many=Array.from({length:30},(_,i)=>R('m'+i));const snap=JSON.stringify(many);
r=flow93(many,{when:'plain',action:'star'},C());assert.equal(r.length,12);assert.equal(JSON.stringify(many),snap);
assert.deepEqual(flow93(many,{when:'plain',action:'star'},C()),r);
// nothing to change -> nothing returned
assert.deepEqual(flow93([R('a',{star:true})],{when:'starred',action:'star'},C()),[]);
// assign: only tasks without someone, needs a name, keeps who and when
r=flow93([R('a'),R('b',{who93:'Ben'})],{when:'plain',action:'assign',who:'Ola'},C({now:'2026-12-14T10:00:00.000Z'}));
assert.deepEqual(r,[{id:'a',patch:{who93:'Ola',wa93:{at:'2026-12-14T10:00:00.000Z',who:'Ola',by:'rule'}},path:'match'}]);
assert.deepEqual(flow93([R('a')],{when:'plain',action:'assign'},C()),[]);
// v93 detects richer rules only
assert.equal(v93({when:'due',action:'star'}),false);assert.equal(v93({when:'due',action:'star',otherwise:'later'}),true);assert.equal(v93({when:'text',text:'x',action:'star'}),true);assert.equal(v93({when:'due',action:'today'}),true);
console.log('PASS flow93 engine: 20 groups of cases');
"""
node = os.environ.get('NODE') or 'node'
sp.run([node, '-'], input=js.encode(), check=True)

# ---- 2. the rule sheet in the browser
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test93={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  for(const i of [...items])if(!['r1','r2','r3','r4'].includes(i.id))put('items',i.id,null);
  const td=iso(T()),add=(id,x)=>put('items',id,{id,k:id,kind:'',lane:'next',n:930,min:30,d:'',step:'',note:'',since:'',done:'',ubGroup:'work',...x});
  add('r1',{t:'Pay the invoice for the studio',min:10});
  add('r2',{t:'Invoice reminder to the landlord',lane:'later',min:20});
  add('r3',{t:'Draft the poster',min:45});
  add('r4',{t:'Plan the trip',lane:'later',d:iso(plus(T(),9)),min:30});
  ubWrite(bucket78('rule90'),null);ubWrite(bucket78('undo90'),null);ubWrite(bucket78('log93'),null);ubWrite(bucket78('fired93'),null);
 },
 ready(){return ['r1','r2','r3','r4'].every(byId)&&items.length===4},
 it(id){return byId(id)||null},
 open(i){rule90(i||0)},close(){if(sh.open)sh.close()},
 cfg(){return ubRead(bucket78('rule90'))},
 live(){return live93()},
 runs(){return ubRead(bucket78('log93'))||[]},
 old(){const r={group:'',when:'unplanned',action:'star'};return [v93(r),canon(changes90(r))===canon(triage90(source90(),r,{day:iso(T())}).map(({id,patch})=>{const prev=byId(id);return {id,c:'items',prev,next:{...prev,...patch}}}))]},
 path(ch){let used='';const s90=save90;save90=async c=>{used='checked';return s90(c)};const r=apply93(ch);save90=s90;return r.then(ok=>[ok,used||'normal'])},
 star(id){const i=byId(id);return [{c:'items',id,prev:i,next:{...i,star:!i.star}}]},
 date(id){const i=byId(id);return [{c:'items',id,prev:i,next:{...i,d:iso(plus(T(),3))}}]},
 day(n){return iso(plus(T(),n||0))},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test93-board.html'; f.write_text(s2, encoding='utf8')
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O93 = _O
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test93.setup({str(pl).lower()})'); pg.wait_for_function('test93.ready()')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2') and pg.locator('#flow76').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
    pg = start(); ev = pg.evaluate
    o1 = ev('test93.old()')
    check('v93: old rules still use the old engine, same result', o1 == [False, True], str(o1))
    ev('test93.open()'); pg.wait_for_selector('#when90')
    check('v93: the basic sheet stays simple (extra options folded)', not pg.is_visible('#and93') and pg.is_visible('#when90') and pg.is_visible('#action90'))
    pg.select_option('#when90', 'text')
    check('v93: Title contains asks for the text', not pg.is_visible('#text93'))  # folded until opened
    pg.click('.more93 > summary'); pg.wait_for_timeout(100)
    check('v93: the text field shows for Title contains', pg.is_visible('#text93'))
    pg.fill('#text93', 'invoice'); pg.select_option('#action90', 'star'); pg.select_option('#also93', 'today'); pg.select_option('#else93', 'later')
    pg.wait_for_timeout(150)
    pv = pg.inner_text('#preview90')
    check('v93: preview shows both paths before anything runs', 'Matches · 2' in pv and 'Otherwise · 1' in pv and 'Draft the poster' in pv and ev("test93.it('r3').lane") == 'next', pv)
    pg.screenshot(path=O93 + '/v93-rule390.png')
    check('v93: rule sheet fits the phone', fits(pg))
    pg.click('#apply90')
    pg.wait_for_function("test93.it('r1').star===true")
    td = ev('test93.day(0)')
    r1, r2, r3, r4 = (ev(f"test93.it('{k}')") for k in ('r1', 'r2', 'r3', 'r4'))
    check('v93: Run once applies match and otherwise in one step', r1['star'] and r1['d'] == td and r2['star'] and r2['d'] == td and r3['lane'] == 'later' and r4['lane'] == 'later' and not r4.get('star'), str([r1.get('d'), r2.get('d'), r3['lane'], r4['lane']]))
    check('v93: it is logged in Recent runs', ev('test93.runs()[0].kind') == 'once' and ev('test93.runs()[0].n') == 3)
    pg.click('#toast button'); pg.wait_for_function("test93.it('r1').star!==true")
    r1, r3 = ev("test93.it('r1')"), ev("test93.it('r3')")
    check('v93: Undo puts every task back (dates and lanes too)', r1.get('d', '') == '' and r3['lane'] == 'next' and not ev("test93.it('r2')").get('star'))
    # save as a live rule: runs as soon as it matches, once per task per day
    ev('test93.open()'); pg.wait_for_selector('#when90')
    pg.select_option('#when90', 'short'); pg.select_option('#action90', 'now')
    pg.click('.more93 > summary'); pg.select_option('#also93', 'step'); pg.wait_for_timeout(80)
    check('v93: Set a first step asks for the step', pg.is_visible('#step93'))
    pg.select_option('#else93', 'assign'); pg.wait_for_timeout(80)
    check('v93: Assign to asks for a name', pg.is_visible('#who93r'))
    pg.select_option('#else93', ''); pg.wait_for_timeout(80)
    check('v93: the name field hides again', not pg.is_visible('#who93r'))
    pg.fill('#step93', 'Open the bank page'); pg.check('#live93'); pg.click('#saveRule90'); pg.wait_for_timeout(200)
    c = ev('test93.cfg()')
    check('v93: rule saved with its live switch and fields', c['list'][0]['live'] is True and c['list'][0]['rule'] == {'group': '', 'when': 'short', 'action': 'now', 'also': 'step', 'step': 'Open the bank page'}, str(c))
    ev('test93.live()'); pg.wait_for_function("test93.it('r1').lane==='now'")
    check('v93: a live rule acts by itself, with undo in the toast', ev("test93.it('r1').step") == 'Open the bank page' and 'Task rules' in pg.inner_text('#toast') and ev('test93.runs()[0].kind') == 'live')
    ev("put('items','r1',{...test93.it('r1'),lane:'next'})"); pg.wait_for_function("test93.it('r1').lane==='next'")
    ev('test93.live()'); pg.wait_for_timeout(400)
    check('v93: a live rule fires once per task per day (no ping-pong)', ev("test93.it('r1').lane") == 'next')
    ev('test93.open()'); pg.wait_for_selector('#log93'); pg.click('.runs93 > summary')
    lg = pg.inner_text('#log93')
    check('v93: Recent runs lists what ran', 'As it matched' in lg and 'Run once' in lg and 'Pay the invoice' in lg, lg)
    ev('test93.close()')
    # schedule: time of day and weekdays
    ev('test93.open()'); pg.wait_for_selector('#repeat90')
    check('v93: the time and days show only for daily rules', not pg.is_visible('.when93'))
    pg.check('#repeat90'); pg.wait_for_timeout(80)
    check('v93: daily shows time and days', pg.is_visible('#at93') and pg.locator('[data-wd93]').count() == 7)
    pg.fill('#at93', '08:30'); pg.click('[data-wd93="6"]'); pg.click('[data-wd93="0"]'); pg.click('#saveRule90'); pg.wait_for_timeout(250)
    c = ev('test93.cfg()')['list'][0]
    check('v93: daily rule saves its time and weekdays', c['at93'] == '08:30' and sorted(c['days93']) == [1, 2, 3, 4, 5] and c['daily'] is True, str(c))
    sc = ev("[sched93({at93:'08:30',days93:[1,2,3,4,5]},new Date(2026,11,14,8,0)),sched93({at93:'08:30',days93:[1,2,3,4,5]},new Date(2026,11,14,8,30)),sched93({at93:'08:30',days93:[1,2,3,4,5]},new Date(2026,11,13,9,0)),sched93({},new Date(2026,11,13,1,0))]")
    check('v93: it waits for the time and skips other days', sc == [False, True, False, True], str(sc))
    # with cloud sync on, star/lane changes use the checked cloud commit; dates go the normal way
    a = ev("test93.path(test93.star('r3'))"); b2 = ev("test93.path(test93.date('r3'))")
    check('v93: star and lane changes use the checked cloud commit, other fields the normal save', a == [True, 'checked'] and b2 == [True, 'normal'], str([a, b2]))
    assert not pg.errs, pg.errs
    pg.close()
    # PL
    pg = start(True); ev = pg.evaluate
    ev('test93.open()'); pg.wait_for_selector('#when90'); pg.click('.more93 > summary')
    tx = pg.inner_text('#flow76')
    check('v93 PL: the sheet is in Polish', 'Więcej warunków i działań' in tx and 'W przeciwnym razie' in tx and 'Uruchamiaj też od razu' in tx, tx[:200])
    pg.screenshot(path=O93 + '/v93-pl390.png')
    check('v93 PL: fits the phone', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v93 CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace93.py', 'exec'), {'__file__': str(p)})
