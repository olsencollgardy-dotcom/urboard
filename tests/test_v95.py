# v95: Calendar shows several days side by side (3 days on a phone, the week on a PC). An event drags to another day and time,
# its bottom edge drags to change when it ends, and one of today's blocks resizes the same way. Synthetic data only.
# Run: python tests/test_v95.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test95={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;try{localStorage.removeItem('urboard.calday94')}catch(_){}CDV94='list';
  for(const e of [...events])put('events',e.id,null);
  const d=iso(T()),d1=iso(plus(T(),1)),d2=iso(plus(T(),2));CALD=d;CALM=d.slice(0,7);
  const ev=(id,x)=>put('events',id,{id,d,at:'',end:'',loc:'',al:'',src:'app',...x});
  ev('e1',{t:'Lecture',at:'09:00',end:'10:00'});
  ev('e2',{t:'Gym',d:d1,at:'18:00',end:'19:00'});
  ev('e3',{t:'Trip',d:d2});
  ev('e4',{t:'From a feed',d:d1,at:'11:00',end:'12:00',lnk:1});
  put('items','x1',{id:'x1',k:'Write the essay',t:'Write the essay',kind:'',lane:'next',n:951,min:45,d:'',step:'',note:'',since:d,done:''});
  put('items','x2',{id:'x2',k:'Read chapter 4',t:'Read chapter 4',kind:'',lane:'next',n:952,min:30,d:'',step:'',note:'',since:d,done:''});
  put('items','x3',{id:'x3',k:'Call the clinic',t:'Call the clinic',kind:'',lane:'next',n:953,min:15,d:'',step:'',note:'',since:d,done:''});
  put('plan',d,{date:d,hours:6,blocks:[{id:'x1',ref:'x1',kind:'task',t:'Write the essay',min:45,win:'pm',at:'13:00',done:false}]});
  go('cal');
 },
 ready(){return ['e1','e2','e3','e4'].every(id=>events.some(e=>e.id===id))&&byId('x1')},
 render(){renderCal()},
 ev(id){const e=events.find(e=>e.id===id);return e?{d:e.d,at:e.at,end:e.end}:null},
 blk(){const b=(plans[iso(T())]?.blocks||[]).find(b=>b.id==='x1');return b?{at:b.at,min:b.min}:null},
 days(){return [iso(T()),iso(plus(T(),1)),iso(plus(T(),2))]},
 on(d,id){const p=d===iso(T())?today():plans[d];const b=(p?.blocks||[]).find(b=>b.ref===id&&okt(b.at)&&!b.done);return b?b.at:''},
 mode(){try{return localStorage.getItem('urboard.calday94')}catch(_){return ''}},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test95.setup({str(pl).lower()})'); pg.wait_for_function('test95.ready()')
        pg.evaluate('test95.render()'); pg.wait_for_selector('#cday [data-cdv94="days"]')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    def box(pg, sel):
        return pg.evaluate(f"(()=>{{const x=document.querySelector('{sel}');x.scrollIntoView({{block:'center'}});const r=x.getBoundingClientRect();return [r.left,r.top,r.width,r.height]}})()")
    def drag(pg, x0, y0, x1, y1):
        pg.mouse.move(x0, y0); pg.mouse.down()
        for k in range(1, 9): pg.mouse.move(x0 + (x1 - x0) * k / 8, y0 + (y1 - y0) * k / 8); pg.wait_for_timeout(16)
        pg.mouse.up(); pg.wait_for_timeout(250)
    pg = start(); ev = pg.evaluate
    check('v95: the day switch offers List, Timeline and 3 days on a phone', pg.inner_text('#cday [data-cdv94="days"]') == '3 days' and pg.locator('#cday [data-cdv94]').count() == 3)
    pg.click('#cday [data-cdv94="days"]'); pg.wait_for_selector('#cday .tlw95')
    D = ev('test95.days()')
    check('v95: 3 days shows today and the next two, side by side', pg.locator('#cday .tlw95 > .tlg94').count() == 3 and [pg.get_attribute(f'#cday .dhd95:nth-of-type({k + 1})', 'data-cd') for k in range(3)] == D, str(D))
    check('v95: each event sits in its own day column', pg.locator(f'#cday .tlg94[data-tl94="{D[0]}"] [data-ev="e1"]').count() == 1 and pg.locator(f'#cday .tlg94[data-tl94="{D[1]}"] [data-ev="e2"]').count() == 1)
    check('v95: today\'s timed block is on the grid too, and an all-day event sits in the all-day row', pg.locator(f'#cday .tlg94[data-tl94="{D[0]}"] .tl94b').count() == 1 and pg.locator('#cday .adr95 [data-ev="e3"]').count() == 1)
    check('v95: today has the now line', pg.locator(f'#cday .tlg94[data-tl94="{D[0]}"] .now94').count() == 1)
    check('v95: things that can change have a grip at the bottom; feed events do not', pg.locator('#cday [data-ev="e1"] [data-rs94]').count() == 1 and pg.locator('#cday [data-ev="e4"] [data-rs94]').count() == 0 and pg.locator('#cday .tl94b [data-rs94]').count() == 1)
    check('v95: the choice is remembered on this device', ev('test95.mode()') == 'days')
    check('v95: 3 days fits the phone', fits(pg))
    sc = ev("(()=>{const s=document.querySelector('#cday .tls95'),r=s.getBoundingClientRect(),e=document.querySelector('#cday [data-ev=e1]').getBoundingClientRect();return [r.height,s.scrollHeight,e.top-r.top]})()")
    check('v95: the days scroll in a box no taller than the screen, opened at the first thing of the day', sc[0] < 700 and sc[1] > sc[0] and 0 <= sc[2] < 120, str(sc))
    pg.wait_for_timeout(250); pg.screenshot(path=O95 + '/v95-days390.png', full_page=True)
    # drag e1 one column right (tomorrow) and an hour down
    bx = box(pg, '#cday [data-ev="e1"]'); cw = ev("document.querySelector('#cday .tlw95 > .tlg94').getBoundingClientRect().width")
    drag(pg, bx[0] + bx[2] / 2, bx[1] + 8, bx[0] + bx[2] / 2 + cw, bx[1] + 8 + 44)
    e1 = ev('test95.ev("e1")')
    check('v95: dragging an event sideways moves it to the next day, and down an hour moves the time', e1 == {'d': D[1], 'at': '10:00', 'end': '11:00'}, str(e1))
    check('v95: it says where it went', 'Moved to' in pg.inner_text('#toast') and '10:00' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    pg.click('#toast button'); pg.wait_for_timeout(250)
    check('v95: Undo puts it back on its day and time', ev('test95.ev("e1")') == {'d': D[0], 'at': '09:00', 'end': '10:00'}, str(ev('test95.ev("e1")')))
    # resize e2: its bottom grip half an hour down
    pg.wait_for_timeout(300); g = box(pg, '#cday [data-ev="e2"] [data-rs94]')
    drag(pg, g[0] + g[2] / 2, g[1] + g[3] / 2, g[0] + g[2] / 2, g[1] + g[3] / 2 + 22)
    check('v95: dragging the bottom edge changes when an event ends, in 15-minute steps', ev('test95.ev("e2")') == {'d': D[1], 'at': '18:00', 'end': '19:30'}, str(ev('test95.ev("e2")')))
    check('v95: it says the new end', 'Ends at 19:30' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    # resize today's block by 15 min
    pg.wait_for_timeout(300); g = box(pg, '#cday .tl94b [data-rs94]')
    drag(pg, g[0] + g[2] / 2, g[1] + g[3] / 2, g[0] + g[2] / 2, g[1] + g[3] / 2 + 11)
    check('v95: today\'s block resizes the same way (45 → 60 min)', ev('test95.blk()') == {'at': '13:00', 'min': 60}, str(ev('test95.blk()')))
    # a feed event stays where it is
    bx = box(pg, '#cday [data-ev="e4"]'); drag(pg, bx[0] + bx[2] / 2, bx[1] + 8, bx[0] + bx[2] / 2, bx[1] + 8 + 44)
    check('v95: a linked-calendar event does not move', ev('test95.ev("e4")') == {'d': D[1], 'at': '11:00', 'end': '12:00'})
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # a tap on a day's empty time opens a new event on that day
    ev("(()=>{const sc=document.querySelector('#cday .tls95');sc.scrollIntoView({block:'start'});sc.scrollTop=(15*60-+document.querySelector('#cday .tlg94').dataset.lo94)/60*44-120})()"); pg.wait_for_timeout(150)
    c = ev(f"(()=>{{const g=document.querySelector('#cday .tlg94[data-tl94=\"{D[2]}\"]'),r=g.getBoundingClientRect(),lo=+g.dataset.lo94;return [r.left+r.width/2, r.top+(15*60-lo)/60*44+10]}})()")
    pg.mouse.click(c[0], c[1]); pg.wait_for_selector('#sh [name="at"]')
    check('v95: a tap on an empty time in a day opens a new event on that day at that time', pg.input_value('#sh [name="at"]') == '15:00' and ev("document.querySelector('#sh [name=\"d\"]')?.value") == D[2], pg.input_value('#sh [name="at"]') + ' ' + str(ev("document.querySelector('#sh [name=\"d\"]')?.value")))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(350)
    ev("document.querySelector('#cday .tls95').scrollTop=200"); pg.click(f'#cday .dhd95[data-cd="{D[1]}"]'); pg.wait_for_timeout(250)
    check('v95: the box keeps its place when the calendar redraws', abs(ev("document.querySelector('#cday .tls95').scrollTop") - 200) < 2, str(ev("[document.querySelector('#cday .tls95').scrollTop, document.querySelector('#cday .tls95').scrollHeight, document.querySelector('#cday .tls95').clientHeight]")))
    check('v95: a tap on a day in the header picks that day, and the 3 days stay where they are', pg.get_attribute(f'#cday .dhd95[data-cd="{D[1]}"]', 'aria-pressed') == 'true' and pg.get_attribute('#cday .dhd95', 'data-cd') == D[0])
    # the tray: tasks with no time yet
    check('v95 tray: tasks with no time yet sit above the grid; one already timed today is not there', pg.locator('#cday .tray95 [data-tr95="x2"]').count() == 1 and pg.locator('#cday .tray95 [data-tr95="x1"]').count() == 0)
    def slot(d, hm):
        return ev(f"(()=>{{const sc=document.querySelector('#cday .tls95'),g=document.querySelector('#cday .tlg94[data-tl94=\"{d}\"]'),lo=+g.dataset.lo94;sc.scrollTop=({hm}-lo)/60*44-150;const r=g.getBoundingClientRect();return [r.left+r.width/2,r.top+({hm}-lo)/60*44+4]}})()")
    ev("document.querySelector('#cday .tray95').scrollIntoView({block:'start',behavior:'instant'})"); pg.wait_for_timeout(150)
    c = box(pg, '#cday [data-tr95="x2"]'); ev("document.querySelector('#cday .tray95').scrollIntoView({block:'start',behavior:'instant'})"); pg.wait_for_timeout(100)
    c = ev("(()=>{const x=document.querySelector('#cday [data-tr95=x2]');x.scrollIntoView({block:'center',inline:'center',behavior:'instant'});const r=x.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    to = slot(D[1], 16 * 60)
    drag(pg, c[0], c[1], to[0], to[1])
    check('v95 tray: dragging a task onto tomorrow at 16:00 plans it there', ev(f'test95.on("{D[1]}","x2")') == '16:00', str(ev(f'test95.on("{D[1]}","x2")')))
    check('v95 tray: it says where it went, and the task leaves the tray', 'Planned' in pg.inner_text('#toast') and pg.locator('#cday .tray95 [data-tr95="x2"]').count() == 0, pg.inner_text('#toast'))
    pg.click('#toast button'); pg.wait_for_timeout(250)
    check('v95 tray: Undo takes it off the day again', ev(f'test95.on("{D[1]}","x2")') == '' and pg.locator('#cday .tray95 [data-tr95="x2"]').count() == 1)
    ev("document.querySelector('#cday .tray95').scrollIntoView({block:'start',behavior:'instant'})"); pg.wait_for_timeout(100)
    ev("document.querySelector('#cday [data-tr95=x3]').scrollIntoView({block:'nearest',inline:'center',behavior:'instant'})"); pg.click('#cday [data-tr95="x3"]'); pg.wait_for_timeout(150)
    check('v95 tray: a tap picks a task and says to tap a time', pg.get_attribute('#cday [data-tr95="x3"]', 'aria-pressed') == 'true' and 'Call the clinic' in pg.inner_text('#cday .trh95'))
    to = slot(D[0], 17 * 60 + 30); pg.mouse.click(to[0], to[1]); pg.wait_for_timeout(250)
    check('v95 tray: then a tap on today at 17:30 plans it there (no new-event form)', ev(f'test95.on("{D[0]}","x3")') == '17:30' and pg.locator('#sh[open]').count() == 0, str(ev(f'test95.on("{D[0]}","x3")')))
    check('v95 tray: the block shows on today\'s column', pg.locator(f'#cday .tlg94[data-tl94="{D[0]}"] .tl94b').count() == 2)
    assert not pg.errs, pg.errs
    pg.close()
    # a finger: hold, then drag
    pg = start(); ev = pg.evaluate
    pg.click('#cday [data-cdv94="days"]'); pg.wait_for_selector('#cday .tray95'); D = ev('test95.days()')
    ev("document.querySelector('#cday .tray95').scrollIntoView({block:'start',behavior:'instant'})"); pg.wait_for_timeout(150)
    c = ev("(()=>{const x=document.querySelector('#cday [data-tr95=x2]');x.scrollIntoView({block:'center',inline:'center',behavior:'instant'});const r=x.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    to = slot(D[2], 9 * 60)
    cdp = pg.context.new_cdp_session(pg)
    def tp(kind, x, y): cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if kind == 'touchEnd' else [{'x': x, 'y': y}]})
    tp('touchStart', c[0], c[1]); pg.wait_for_timeout(420)
    for k in range(1, 11): tp('touchMove', c[0] + (to[0] - c[0]) * k / 10, c[1] + (to[1] - c[1]) * k / 10); pg.wait_for_timeout(20)
    tp('touchEnd', 0, 0); pg.wait_for_timeout(300)
    check('v95 tray: with a finger, hold then drag plans it too', ev(f'test95.on("{D[2]}","x2")') == '09:00', str(ev(f'test95.on("{D[2]}","x2")')))
    pg.screenshot(path=O95 + '/v95-tray390.png')
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    check('v95 PL: in Polish', pg.inner_text('#cday [data-cdv94="days"]') == '3 dni')
    pg.click('#cday [data-cdv94="days"]'); pg.wait_for_selector('#cday .tray95')
    check('v95 PL: the tray in Polish', 'Bez godziny' in pg.inner_text('#cday .trh95'))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(w=1280, h=900, scheme='dark'); ev = pg.evaluate
    check('v95: on a PC the choice says Week', pg.inner_text('#cday [data-cdv94="days"]') == 'Week')
    pg.click('#cday [data-cdv94="days"]'); pg.wait_for_selector('#cday .tlw95'); pg.wait_for_timeout(300)
    check('v95: on a PC the week shows 7 days, Monday first, under the month at full width', pg.locator('#cday .tlw95 > .tlg94').count() == 7 and ev("document.querySelector('#cday').getBoundingClientRect().width>900") and fits(pg))
    pg.screenshot(path=O95 + '/v95-week1280-dark.png', full_page=True)
    pg.click('#cday [data-cdv94="list"]'); pg.wait_for_timeout(200)
    check('v95: List puts the day pane back beside the month', ev("document.querySelector('#cday').getBoundingClientRect().width<700"))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v95 CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95.py', 'exec'), {'__file__': str(p)})
