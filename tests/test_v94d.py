# v94: Calendar timeline, part 2: drag an event or one of today's blocks to a new time (mouse at once, a finger after a short hold),
# Undo takes it back, linked-calendar events stay put, a quick swipe only scrolls, and Replan shows when something was missed.
# Synthetic data only. Run: python tests/test_v94d.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test94d={
 setup(){
  LANG='en';i18n();SY.on=false;try{localStorage.setItem('urboard.calday94','time')}catch(_){}CDV94='time';
  for(const e of [...events])put('events',e.id,null);
  const d=iso(T());
  const ev=(id,x)=>put('events',id,{id,d,at:'',end:'',loc:'',al:'',src:'app',...x});
  ev('e1',{t:'Lecture',at:'09:00',end:'10:00'});
  ev('e3',{t:'Call the bank',at:'14:00'});
  ev('e5',{t:'Feed thing',at:'16:00',end:'17:00',lnk:1});
  put('items','x1',{id:'x1',k:'Write the essay',t:'Write the essay',kind:'',lane:'next',n:941,min:45,d:'',step:'',note:'',since:d,done:''});
  put('plan',d,{date:d,hours:6,blocks:[{id:'x1',ref:'x1',kind:'task',t:'Write the essay',min:45,win:'pm',at:'12:00',done:false}]});
  go('cal');
 },
 ready(){return ['e1','e3','e5'].every(id=>events.some(e=>e.id===id))&&byId('x1')&&plans[iso(T())]},
 render(){renderCal()},
 ev(id){const e=events.find(e=>e.id===id);return e?[e.at,e.end]:null},
 blk(id){const b=(plans[iso(T())]?.blocks||[]).find(b=>b.id===id);return b?b.at:null},
 shOpen(){return !!document.getElementById('sh').open},
 rev(){return !!document.getElementById('reviewSheet87')},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test94d-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O94 = _O
    def start(w=390, h=844):
        pg = page(w, h, mobile=w < 600, clock=True, at=TD + 'T18:00:00'); pg.set_default_timeout(4000)
        pg.evaluate('test94d.setup()'); pg.wait_for_function('test94d.ready()')
        pg.evaluate('test94d.render()'); pg.wait_for_selector('#cday .tl94')
        return pg
    def mid(pg, sel):
        pg.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block:'center'}})"); pg.wait_for_timeout(150)
        r = pg.locator(sel).bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + min(12, r['height'] / 2)
        assert pg.evaluate(f"document.elementFromPoint({x},{y}).closest('{sel}')!==null"), 'something covers ' + sel
        return x, y
    def wait_for(pg, js, ms=2500):
        try: pg.wait_for_function(js, timeout=ms); return True
        except Exception: return False
    pg = start(1180, 900); ev = pg.evaluate
    check('v94d: a moved-able event says so, a linked-calendar one does not', pg.locator('#cday [data-ev="e1"][data-mv94]').count() == 1 and pg.locator('#cday [data-ev="e5"][data-mv94]').count() == 0)
    x, y = mid(pg, '#cday [data-ev="e1"]')
    pg.mouse.move(x, y); pg.mouse.down()
    for k in range(1, 9): pg.mouse.move(x, y + k * 11)
    check('v94d: while dragging, the time on the event follows', '11:00' in pg.inner_text('#cday [data-ev="e1"] small'), pg.inner_text('#cday [data-ev="e1"] small'))
    pg.mouse.up()
    check('v94d: drag an event down two hours with the mouse → it moves, its end too', wait_for(pg, "JSON.stringify(test94d.ev('e1'))==JSON.stringify(['11:00','12:00'])"), str(ev("test94d.ev('e1')")))
    pg.wait_for_timeout(150)
    check('v94d: letting go does not open the event', not ev('test94d.shOpen()'))
    check('v94d: it says where it went, with Undo', 'Moved to 11:00: Lecture' in pg.inner_text('#toast') and pg.is_visible('#toast button'), pg.inner_text('#toast'))
    pg.click('#toast button')
    check('v94d: Undo puts it back', wait_for(pg, "test94d.ev('e1')[0]==='09:00'"), str(ev("test94d.ev('e1')")))
    pg.wait_for_selector('#cday .tl94')
    x, y = mid(pg, '#cday [data-bk94="x1"]')
    pg.mouse.move(x, y); pg.mouse.down()
    for k in range(1, 6): pg.mouse.move(x, y + k * 11 + 1)
    pg.mouse.up()
    check('v94d: drag one of today\'s blocks 1¼ hours later → its time changes', wait_for(pg, "test94d.blk('x1')==='13:15'"), str(ev("test94d.blk('x1')")))
    pg.wait_for_selector('#cday .tl94')
    x, y = mid(pg, '#cday [data-ev="e5"]')
    pg.mouse.move(x, y); pg.mouse.down()
    for k in range(1, 9): pg.mouse.move(x, y + k * 11)
    pg.mouse.up(); pg.wait_for_timeout(400)
    check('v94d: a linked-calendar event stays put', ev("test94d.ev('e5')")[0] == '16:00')
    ev("document.getElementById('sh').open&&document.getElementById('sh').close()"); pg.wait_for_timeout(300)
    check('v94d: a missed block looks faded and Replan shows with how many', pg.locator('#cday .tl94m').count() == 1 and pg.locator('#cday [data-rp94]').count() == 1 and pg.inner_text('#cday [data-rp94]').endswith('1'), pg.inner_text('#cday .tlhd94'))
    pg.click('#cday [data-rp94]')
    check('v94d: Replan opens the replan sheet', wait_for(pg, 'test94d.rev()'))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(); ev = pg.evaluate
    cdp = pg.context.new_cdp_session(pg)
    def touch(kind, x, y):
        cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if kind == 'touchEnd' else [{'x': x, 'y': y}]})
    x, y = mid(pg, '#cday [data-ev="e3"]')
    touch('touchStart', x, y)
    for k in range(1, 7): touch('touchMove', x, y + k * 12); pg.wait_for_timeout(16)
    touch('touchEnd', x, y + 72); pg.wait_for_timeout(500)
    check('v94d phone: a quick swipe over an event only scrolls, nothing moves', ev("test94d.ev('e3')")[0] == '14:00')
    ev("document.getElementById('sh').open&&document.getElementById('sh').close()"); pg.wait_for_timeout(300)
    x, y = mid(pg, '#cday [data-ev="e3"]')
    touch('touchStart', x, y); pg.wait_for_timeout(420)
    for k in range(1, 9): touch('touchMove', x, y + k * 5.5); pg.wait_for_timeout(16)
    touch('touchEnd', x, y + 44)
    check('v94d phone: hold, then drag an event one hour → it moves (no end stays no end)', wait_for(pg, "JSON.stringify(test94d.ev('e3'))==JSON.stringify(['15:00',''])"), str(ev("test94d.ev('e3')")))
    pg.wait_for_timeout(200)
    check('v94d phone: the hold-and-drag does not open the event', not ev('test94d.shOpen()'))
    check('v94d phone: the page still fits', ev('document.documentElement.scrollWidth<=innerWidth+2'))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v94d CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace94d.py', 'exec'), {'__file__': str(p)})
