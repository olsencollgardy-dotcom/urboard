# v95: own events that repeat (every day, weekday, week, 2 weeks, month, year; until a day; a day skipped) and events over
# several days. They show on every day they happen, in the month, the day list, the days view, reminders and the .ics file.
# Synthetic data only. Run: python tests/test_v95b.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test95b={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;try{localStorage.removeItem('urboard.calday94')}catch(_){}CDV94='list';
  for(const e of [...events])put('events',e.id,null);
  const d=iso(T()),D=k=>iso(plus(T(),k));CALD=d;CALM=d.slice(0,7);
  const ev=(id,x)=>put('events',id,{id,d,at:'',end:'',loc:'',al:'',src:'app',...x});
  ev('w1',{t:'Lab group',at:'10:00',end:'11:30',rr:'week'});
  ev('d1',{t:'Stretch',at:'07:30',end:'07:45',rr:'day',ru:D(3)});
  ev('m1',{t:'Rent',d:D(-40),rr:'month'});
  ev('t1',{t:'Trip',d:D(1),d2:D(3)});
  ev('t2',{t:'Night shift',d:D(5),d2:D(6),at:'22:00',end:'06:00'});
  ev('x1',{t:'Feed thing',d:D(2),at:'12:00',end:'13:00',lnk:1,rr:'day'});
  go('cal');
 },
 ready(){return ['w1','d1','m1','t1','t2','x1'].every(id=>events.some(e=>e.id===id))},
 on(k){return evDay(iso(plus(T(),k))).map(e=>e.id+(okt(e.at)?'@'+e.at+(okt(e.end)?'-'+e.end:''):'')).sort()},
 rent(){const a=pd(events.find(e=>e.id==='m1').d);const out=[];for(let k=0;k<70;k++){const x=plus(T(),k);if(evDay(iso(x)).some(e=>e.id==='m1'))out.push(x.getDate())}return [a.getDate(),out]},
 wd(){const e={id:'q',t:'q',d:iso(T()),rr:'wd'};return [...Array(14)].map((_,k)=>{const x=plus(T(),k);return [x.getDay(),!!occ95(e,iso(x))]})},
 two(){const e={id:'q',t:'q',d:iso(T()),rr:'2week'};return [0,7,14,21,28].map(k=>!!occ95(e,iso(plus(T(),k))))},
 yr(){const e={id:'q',t:'q',d:'2024-02-29',rr:'year'};return [occ95(e,'2025-02-28'),occ95(e,'2028-02-29')].map(x=>!!x)},
 ics(){return icsBuild()},
 skip(k){const e=events.find(e=>e.id==='w1');return e.ex||[]},
 dsk(k){return iso(plus(T(),k))},
 add(d,at){openEv(null,d||iso(T()),at)},
 open(id,d){openEv(events.find(e=>e.id===id),d)},
 rrOf(t){return (events.find(e=>e.t===t)||{}).rr||''},
 d2Of(t){return (events.find(e=>e.t===t)||{}).d2||''},
 pick(d,m){if(m)calMode88=m;CALD=d;CALM=d.slice(0,7);renderCal()},
 ev(id){const e=events.find(e=>e.id===id);return e?JSON.parse(JSON.stringify(e)):null},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95b-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test95b.setup({str(pl).lower()})'); pg.wait_for_function('test95b.ready()')
        pg.evaluate('renderCal()'); pg.wait_for_selector('#cday [data-cdv94="days"]')
        return pg
    pg = start(); ev = pg.evaluate
    t0, t1, t3, t4, t7 = ev('test95b.on(0)'), ev('test95b.on(1)'), ev('test95b.on(3)'), ev('test95b.on(4)'), ev('test95b.on(7)')
    check('v95b: a weekly event is on its day and the same weekday a week later, not in between', 'w1@10:00-11:30' in t0 and 'w1@10:00-11:30' in t7 and not any(x.startswith('w1') for x in t1 + t3 + t4), f'{t0} {t1} {t7}')
    check('v95b: a daily event stops after its Repeat until day', all(any(x.startswith('d1@07:30') for x in d) for d in (t0, t1, t3)) and not any(x.startswith('d1') for x in t4 + t7))
    check('v95b: a 3-day trip shows on each of its days and not after', all('t1' in d for d in (t1, ev('test95b.on(2)'), t3)) and 't1' not in t4 and 't1' not in t0)
    n5, n6, n7 = ev('test95b.on(5)'), ev('test95b.on(6)'), ev('test95b.on(7)')
    check('v95b: a night shift over two days runs to midnight on the first and from midnight on the second', 't2@22:00-23:59' in n5 and 't2@00:00-06:00' in n6 and not any(x.startswith('t2') for x in n7), f'{n5} {n6}')
    check('v95b: a linked-calendar event never repeats here (its feed already lists each one)', not any(x.startswith('x1') for x in ev('test95b.on(3)')) and any(x.startswith('x1') for x in ev('test95b.on(2)')))
    day, hits = ev('test95b.rent()')
    check('v95b: a monthly event comes back on the same date each month', len(hits) >= 2 and all(h == day for h in hits), f'{day} {hits}')
    check('v95b: every weekday skips Saturday and Sunday', all(on == (wd not in (0, 6)) for wd, on in ev('test95b.wd()')))
    check('v95b: every 2 weeks skips the week in between', ev('test95b.two()') == [True, False, True, False, True])
    check('v95b: a yearly event on 29 February only comes back in leap years', ev('test95b.yr()') == [False, True])
    # the screens
    pg.click('#cday [data-cdv94="days"]'); pg.wait_for_selector('#cday .tlw95'); pg.wait_for_timeout(200)
    check('v95b: the days view shows the weekly event today and the trip in the all-day row on the next days', pg.locator(f'#cday .tlg94[data-tl94="{ev("test95b.dsk(0)")}"] [data-ev="w1"]').count() == 1 and pg.locator('#cday .adr95 [data-ev="t1"]').count() == 2)
    check('v95b: repeating events have no drag grip (the series would move)', pg.locator('#cday [data-ev="w1"] [data-rs94]').count() == 0)
    pg.screenshot(path=O95 + '/v95b-days390.png', full_page=True)
    pg.click('#cday [data-cdv94="list"]'); pg.wait_for_timeout(200)
    check('v95b: in the day list a repeating event has the repeat mark', pg.locator('#cday .evr[data-ev="w1"] .rr95').count() == 1)
    nx = ev('test95b.dsk(2)'); ev(f"test95b.pick('{nx}','month')"); pg.wait_for_timeout(200)
    check('v95b: a trip day says which day of the trip it is', 'day 2 of 3' in pg.inner_text('#cday .evr[data-ev="t1"]'), pg.inner_text('#cday'))
    check('v95b: the month shows a dot on the days the repeats fall on', pg.locator(f'#cgrid [data-cd="{nx}"] i b').count() >= 2)
    # Coming up lists each occurrence
    check('v95b: Coming up lists the repeat on the days it happens', pg.inner_text('#v-cal').count('Stretch') >= 3)
    # .ics out
    ics = ev('test95b.ics()')
    check('v95b: the .ics file sends a repeating event once, with its rule', ics.count('SUMMARY:Lab group') == 1 and 'RRULE:FREQ=WEEKLY' in ics and 'RRULE:FREQ=DAILY;UNTIL=' in ics and 'RRULE:FREQ=MONTHLY' in ics)
    check('v95b: the .ics file gives a trip its last day', 'SUMMARY:Trip' in ics and ics.count('DTEND;VALUE=DATE:' + ev('test95b.dsk(4)').replace('-', '')) >= 1)
    # the form: delete one day or all
    wk = ev('test95b.dsk(7)'); ev(f"test95b.pick('{wk}')")
    pg.wait_for_timeout(200); pg.click('#cday .evr[data-ev="w1"]'); pg.wait_for_selector('#sh [name="rr"]')
    check('v95b: the form shows Repeat with the repeat chosen, and Repeat until', pg.input_value('#sh [name="rr"]') == 'week' and ev("!document.querySelector('#sh [name=\"ru\"]').closest('label').hidden"))
    btns = pg.locator('#sh [data-act]').all_inner_texts()
    check('v95b: Delete asks: only this day, or all', any(b.startswith('Delete only') for b in btns) and 'Delete all' in btns, str(btns))
    pg.locator('#sh [data-act]', has_text='Delete only').click(); pg.wait_for_timeout(250)
    check('v95b: Delete only this day skips that day and keeps the rest', ev('test95b.skip()') == [wk] and not any(x.startswith('w1') for x in ev('test95b.on(7)')) and any(x.startswith('w1') for x in ev('test95b.on(14)')))
    check('v95b: it says what was skipped', 'Skipped' in pg.inner_text('#toast'))
    pg.click('#toast button'); pg.wait_for_timeout(250)
    check('v95b: Undo brings the day back', ev('test95b.skip()') == [] and any(x.startswith('w1') for x in ev('test95b.on(7)')))
    # a new event: Repeat until stays hidden until a repeat is picked
    ev("test95b.add('','15:00')"); pg.wait_for_selector('#sh [name="rr"]')
    check('v95b: on a new event Repeat until stays hidden until something repeats', ev("document.querySelector('#sh [name=\"ru\"]').closest('label').hidden"))
    pg.fill('#sh [name="t"]', 'Choir'); pg.locator('#sh [name="t"]').dispatch_event('change')
    pg.select_option('#sh [name="rr"]', 'week'); pg.wait_for_timeout(100)
    check('v95b: picking a repeat shows Repeat until and saves it', ev("!document.querySelector('#sh [name=\"ru\"]').closest('label').hidden") and ev("test95b.rrOf('Choir')") == 'week')
    pg.fill('#sh [name="d2"]', ev('test95b.dsk(-3)')); pg.locator('#sh [name="d2"]').dispatch_event('change'); pg.wait_for_timeout(100)
    check('v95b: a last day before the first day is refused', not ev("test95b.d2Of('Choir')"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    ev("test95b.open('w1',test95b.dsk(7))"); pg.wait_for_selector('#sh [name="rr"]')
    btns = pg.locator('#sh [data-act]').all_inner_texts()
    check('v95b PL: in Polish', 'Powtarzaj do' in pg.inner_text('#sh') and 'Ostatni dzień' in pg.inner_text('#sh') and 'Usuń wszystkie' in btns and any(b.startswith('Usuń tylko') for b in btns), str(btns))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v95b CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95b.py', 'exec'), {'__file__': str(p)})
