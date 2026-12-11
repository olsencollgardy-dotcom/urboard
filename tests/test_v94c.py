# v94: Calendar's day as a timeline (List / Timeline): events and timed plan blocks on an hour grid, overlapping ones side by side,
# a now line on today, and a tap on an empty time starts a new event there. Synthetic data only. Run: python tests/test_v94c.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test94c={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;try{localStorage.removeItem('urboard.calday94')}catch(_){}CDV94='list';
  for(const e of [...events])put('events',e.id,null);
  const d=iso(T());
  const ev=(id,x)=>put('events',id,{id,d,at:'',end:'',loc:'',al:'',src:'app',...x});
  ev('e1',{t:'Lecture',at:'09:00',end:'10:00',loc:'Room 2'});
  ev('e2',{t:'Lab',at:'09:30',end:'10:30'});
  ev('e3',{t:'Call the bank',at:'14:00'});
  ev('e4',{t:'Holiday'});
  put('items','x1',{id:'x1',k:'Write the essay',t:'Write the essay',kind:'',lane:'next',n:941,min:45,d:'',step:'',note:'',since:d,done:''});
  put('plan',d,{date:d,hours:6,blocks:[{id:'x1',ref:'x1',kind:'task',t:'Write the essay',min:45,win:'pm',at:'12:00',done:false}]});
  go('cal');
 },
 ready(){return ['e1','e2','e3','e4'].every(id=>events.some(e=>e.id===id))&&byId('x1')},
 render(){renderCal()},
 mode(){try{return localStorage.getItem('urboard.calday94')}catch(_){return ''}},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test94c-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O94 = _O
    def start(pl=False, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test94c.setup({str(pl).lower()})'); pg.wait_for_function('test94c.ready()')
        pg.evaluate('test94c.render()'); pg.wait_for_selector('#cday [data-cdv94="time"]')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    pg = start(); ev = pg.evaluate
    check('v94c: the day shows as a list first, with a List / Timeline choice', pg.get_attribute('#cday [data-cdv94="list"]', 'aria-pressed') == 'true' and pg.locator('#cday .tl94').count() == 0)
    pg.click('#cday [data-cdv94="time"]'); pg.wait_for_selector('#cday .tl94')
    check('v94c: Timeline puts the timed events and the timed plan block on the hour grid', pg.locator('#cday .tl94 .tli94').count() == 4 and pg.locator('#cday .tl94 .tl94b').count() == 1)
    check('v94c: all-day events stay above the grid', 'Holiday' in pg.inner_text('#cday') and pg.locator('#cday .tl94 [data-ev="e4"]').count() == 0)
    r1 = ev("(()=>{const r=document.querySelector('#cday [data-ev=e1]').getBoundingClientRect();return [r.left,r.width,r.height,r.top]})()")
    r2 = ev("(()=>{const r=document.querySelector('#cday [data-ev=e2]').getBoundingClientRect();return [r.left,r.width,r.height,r.top]})()")
    r3 = ev("(()=>{const r=document.querySelector('#cday [data-ev=e3]').getBoundingClientRect();return [r.left,r.width,r.height,r.top]})()")
    check('v94c: overlapping events sit side by side, each half as wide', abs(r1[1] - r2[1]) < 2 and r2[0] > r1[0] + r1[1] - 4 and r3[1] > r1[1] * 1.8, f'{r1} {r2} {r3}')
    check('v94c: an hour is 44 px tall, and the half-hour start sits half an hour lower', 38 <= r1[2] <= 44 and 20 <= r2[3] - r1[3] <= 24, f'{r1} {r2}')
    check('v94c: an event without an end shows as an hour', 38 <= r3[2] <= 44, str(r3))
    check('v94c: today has a now line', pg.locator('#cday .now94').count() == 1)
    check('v94c: the choice is remembered on this device', ev('test94c.mode()') == 'time')
    pg.wait_for_timeout(300); pg.screenshot(path=O94 + '/v94c-timeline390.png', full_page=True)
    check('v94c: fits the phone', fits(pg))
    ev("document.querySelector('#cday .tlg94').scrollIntoView({block:'start'})"); pg.wait_for_timeout(150)
    g = ev("(()=>{const g=document.querySelector('#cday .tlg94'),r=g.getBoundingClientRect(),lo=+g.dataset.lo94;return [r.left+r.width-12, r.top+(16*60-lo)/60*44+10]})()")
    pg.mouse.click(g[0], g[1]); pg.wait_for_selector('#sh [name="at"]')
    check('v94c: a tap on an empty time opens a new event starting then, one hour long', pg.input_value('#sh [name="at"]') == '16:00' and pg.input_value('#sh [name="end"]') == '17:00', pg.input_value('#sh [name="at"]') + ' ' + pg.input_value('#sh [name="end"]'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(350)
    pg.locator('#cday [data-ev="e1"]').scroll_into_view_if_needed(); pg.click('#cday [data-ev="e1"]'); pg.wait_for_selector('#sh [name="t"]')
    check('v94c: a tap on an event opens it', pg.input_value('#sh [name="t"]') == 'Lecture')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(350)
    pg.click('#cday [data-cdv94="list"]'); pg.wait_for_timeout(150)
    check('v94c: List brings the plain list back', pg.locator('#cday .tl94').count() == 0 and 'Lecture' in pg.inner_text('#cday'))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    check('v94c PL: in Polish', pg.inner_text('#cday [data-cdv94="time"]') == 'Oś czasu' and pg.inner_text('#cday [data-cdv94="list"]') == 'Lista')
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(w=1280, h=900, scheme='dark'); ev = pg.evaluate
    pg.click('#cday [data-cdv94="time"]'); pg.wait_for_selector('#cday .tl94'); pg.wait_for_timeout(300)
    pg.screenshot(path=O94 + '/v94c-timeline1280-dark.png', full_page=True)
    check('v94c: on a PC the timeline fits the day pane beside the month', fits(pg) and ev("document.querySelector('#cday .tl94').getBoundingClientRect().right<=document.querySelector('#cday').getBoundingClientRect().right+1"))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v94c CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace94c.py', 'exec'), {'__file__': str(p)})
