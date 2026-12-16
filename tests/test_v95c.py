# v95: Plan my week. Open tasks go into the free time of the next 7 days, earliest deadline first, inside work hours, around
# events; a task that can't fit before its deadline is listed, not booked; work hours can change; one Undo takes it all back.
# Synthetic data only. Run: python tests/test_v95c.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test95c={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;try{localStorage.removeItem('urboard.calday94')}catch(_){}CDV94='list';
  for(const e of [...events])put('events',e.id,null);
  for(const i of [...items])put('items',i.id,null);
  for(const d of Object.keys(plans))put('plan',d,null);
  const d=iso(T()),D=k=>iso(plus(T(),k));CALD=d;CALM=d.slice(0,7);
  const it=(id,x)=>put('items',id,{id,k:x.t,kind:'',lane:'next',n:960+Object.keys(x).length,min:30,d:'',step:'',note:'',since:d,done:'',...x});
  it('a',{t:'Essay draft',min:90,d:D(2),n:1});
  it('b',{t:'Lab report',min:150,d:D(4),n:2});
  it('c',{t:'Read article',min:30,n:3});
  it('z',{t:'Impossible thesis',min:480,d:D(0),n:4});
  for(let k=0;k<7;k++)put('events','ev'+k,{id:'ev'+k,t:'Classes',d:D(k),at:'09:00',end:'13:00',loc:'',al:'',src:'app'});
  commit([sCh({wh95:null,hWd:6,hWe:6})],null);
  go('cal');
 },
 ready(){return ['a','b','c','z'].every(id=>byId(id))&&events.some(e=>e.id==='ev6')},
 run(){return weekPlan95()},
 summary(){const r=weekPlan95();return{out:r.out.map(x=>({id:x.i.id,d:x.d,at:x.at,min:x.min})),risk:r.risk.map(x=>x.i.id),full:r.full.map(x=>x.i.id)}},
 booked(){const r=[];for(const [d,p] of Object.entries(plans))for(const b of p.blocks||[])if(b.wk95)r.push({id:b.ref,d,at:b.at,min:b.min});return r.sort((a,b)=>(a.d+a.at).localeCompare(b.d+b.at))},
 day(k){return iso(plus(T(),k))},
 wd(d){return pd(d).getDay()},
 wh(){return S.wh95||null},
 setWh(x){commit([sCh({wh95:x})],null)},
 open(){planWeek95()},
 cal(){CDV94='days';renderCal()},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95c-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600, clock=True, at='2026-12-07T07:00:00'); pg.set_default_timeout(4000)
        pg.evaluate(f'test95c.setup({str(pl).lower()})'); pg.wait_for_function('test95c.ready()')
        return pg
    def mm(at): return int(at[:2]) * 60 + int(at[3:])
    pg = start(); ev = pg.evaluate
    r = ev('test95c.summary()'); D = [ev(f'test95c.day({k})') for k in range(7)]
    out = r['out']
    check('v95c: a task that can\'t fit before its deadline is listed as at risk, not booked', r['risk'] == ['z'] and not any(x['id'] == 'z' for x in out), str(r['risk']))
    check('v95c: every placed block is inside work hours (09:00–18:00 on weekdays, 10:00–16:00 at the weekend) and after the 09–13 classes', all(mm(x['at']) >= 13 * 60 + 5 and mm(x['at']) + x['min'] <= (18 * 60 if ev(f"test95c.wd('{x['d']}')%6") else 16 * 60) for x in out), str(out))
    a = [x for x in out if x['id'] == 'a']; bb = [x for x in out if x['id'] == 'b']
    check('v95c: a 90-minute task goes in one piece, before its deadline', len(a) == 1 and a[0]['min'] == 90 and a[0]['d'] <= D[2], str(a))
    check('v95c: a 150-minute task goes in parts of up to 60 minutes, all before its deadline', sum(x['min'] for x in bb) == 150 and all(x['min'] <= 60 for x in bb) and all(x['d'] <= D[4] for x in bb), str(bb))
    check('v95c: parts of a long task are spread one a day when the deadline allows', len({x['d'] for x in bb}) == len(bb), str(bb))
    check('v95c: the earliest deadline goes first', min(x['d'] + x['at'] for x in a) <= min(x['d'] + x['at'] for x in bb))
    check('v95c: a task without a deadline is placed too, when there is room', any(x['id'] == 'c' for x in out))
    blocks = sorted([(x['d'], mm(x['at']), mm(x['at']) + x['min']) for x in out])
    check('v95c: no two placed blocks overlap', all(not (p1[0] == p2[0] and p2[1] < p1[2] + 5) for p1, p2 in zip(blocks, blocks[1:])), str(blocks))
    ev('test95c.open()'); pg.wait_for_selector('#wkGo95')
    txt = pg.inner_text('#flow76')
    check('v95c: the sheet says what will happen, lists the task at risk, and shows the plan by day', 'won’t fit before its deadline' in txt and 'Impossible thesis' in txt and 'Essay draft' in txt and 'Schedule all' in txt, txt[:300])
    pg.screenshot(path=O95 + '/v95c-sheet390.png', full_page=True)
    pg.click('#wkGo95'); pg.wait_for_timeout(300)
    bk = ev('test95c.booked()')
    check('v95c: Schedule all books exactly what was shown', sorted((x['id'], x['d'], x['at'], x['min']) for x in bk) == sorted((x['id'], x['d'], x['at'], x['min']) for x in out), str(bk))
    check('v95c: it says what happened, with Undo', 'Planned 3 tasks over the week' in pg.inner_text('#toast') and pg.locator('#toast button', has_text='Undo').count() == 1, pg.inner_text('#toast'))
    r2 = ev('test95c.summary()')
    check('v95c: planning again doesn\'t book the same tasks twice', not any(x['id'] in ('a', 'b', 'c') for x in r2['out']))
    pg.locator('#toast button', has_text='Undo').click(); pg.wait_for_timeout(250)
    check('v95c: one Undo takes the whole week\'s plan back', ev('test95c.booked()') == [])
    # work hours: weekdays 14:00–16:00 only, so the long task no longer fits
    ev("test95c.setWh({d0:'14:00',d1:'16:00',e0:'14:00',e1:'16:00'})")
    r3 = ev('test95c.summary()')
    check('v95c: shorter work hours change the plan: every block stays inside 14:00–16:00', all(mm(x['at']) >= 14 * 60 and mm(x['at']) + x['min'] <= 16 * 60 for x in r3['out']) and r3['out'] != out, str(r3))
    ev('test95c.open()'); pg.wait_for_selector('#flow76 .wh95')
    pg.click('#flow76 .wh95 summary'); pg.fill('#flow76 [data-wh95="d1"]', '13:00'); pg.locator('#flow76 [data-wh95="d1"]').dispatch_event('change'); pg.wait_for_timeout(200)
    check('v95c: an end before the start is refused and says so', ev('test95c.wh()')['d1'] == '16:00' and 'after the start' in pg.inner_text('#toast'))
    pg.fill('#flow76 [data-wh95="d1"]', '17:30'); pg.locator('#flow76 [data-wh95="d1"]').dispatch_event('change'); pg.wait_for_timeout(250)
    check('v95c: changing work hours in the sheet saves them and redraws the plan', ev('test95c.wh()')['d1'] == '17:30' and pg.locator('#flow76 .wh95[open]').count() == 1)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ev("test95c.setWh(null)")
    # the Calendar's days view: the link and the warning
    ev('test95c.cal()'); pg.wait_for_selector('#cday .wkb95')
    check('v95c: the days view has Plan my week and says a task won\'t fit before its deadline', pg.locator('#cday .wkb95 [data-wk95]').count() == 1 and '1 task won’t fit' in pg.inner_text('#cday .wkb95'))
    pg.click('#cday .wkb95 [data-wk95]'); pg.wait_for_selector('#wkGo95')
    check('v95c: the link opens Plan my week', pg.locator('#flow76 h2', has_text='Plan my week').count() == 1)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#flow76').count()
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    ev('test95c.open()'); pg.wait_for_selector('#wkGo95')
    check('v95c PL: in Polish', 'Zaplanuj tydzień' in pg.inner_text('#flow76 h2') and 'Zaplanuj wszystko' in pg.inner_text('#wkGo95') and 'Godziny pracy' in pg.inner_text('#flow76'))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v95c CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95c.py', 'exec'), {'__file__': str(p)})
