# v94: habits you can tick (one tap, today or an earlier day), the habit page (month, positive numbers, a short note), and the v94 polish.
# Synthetic data only: made-up habits. Run from the repository root: python tests/test_v94.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test94={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  for(const r of [...rh])put('rhythms',r.id,null);
  put('rhythms','hA',{id:'hA',name:'Stretching',type:'want',times:3,per:15,chunk:15,win:'am',col:'green',icon:'dot',gain:[],why:'',o:1});
  put('rhythms','hB',{id:'hB',name:'Reading',type:'want',times:5,per:20,chunk:20,win:'eve',col:'purple',icon:'dot',gain:[],why:'',o:2});
  const d=iso(plus(T(),-2)),d2=iso(plus(T(),-9));
  put('plan',d,{date:d,hours:6,blocks:[{id:'hA.x',ref:'hA',kind:'rh',min:15,win:'am',done:true,note94:'Felt loose after'}]});
  put('plan',d2,{date:d2,hours:6,blocks:[{id:'hA.y',ref:'hA',kind:'rh',min:15,win:'am',done:true}]});
 },
 ready(){return rhById('hA')&&rhById('hB')&&plans[iso(plus(T(),-2))]},
 hit(id,d){return hitOn(rhById(id),d||iso(T()))},
 mins(id,d){return mins(id,d||iso(T()))},
 back(n){return iso(plus(T(),-n))},
 habits(){go('habits')},
 open(id){habit94(rhById(id))},close(){if(sh.open)sh.close()},
 stat(id){return hstat94(rhById(id),iso(T()).slice(0,7))},
 today(){return iso(T())},
 wk(id){return hits(rhById(id))},
 note(id){return ((plans[iso(T())]||{}).blocks||[]).find(b=>b.ref===id&&b.note94)?.note94||''},
 left(){const n=T();return new Date(n.getFullYear(),n.getMonth()+1,0).getDate()-n.getDate()},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test94-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O94 = _O
    def start(pl=False, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test94.setup({str(pl).lower()})'); pg.wait_for_function('test94.ready()')
        pg.evaluate('test94.habits()'); pg.wait_for_selector('#rhy [data-ci94="hA"]')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2') and (not pg.locator('#flow76').count() or pg.locator('#flow76').evaluate('e=>e.scrollWidth<=e.clientWidth+2'))
    pg = start(); ev = pg.evaluate
    check('v94: each good habit has its own check-in button beside the row, not inside it', pg.locator('#rhy .rrw94 > .rr + .ci94').count() == 2 and pg.locator('#rhy .rr .ci94').count() == 0)
    check('v94: the button is named for the habit and says it is not done yet', pg.get_attribute('[data-ci94="hA"]', 'aria-label') == 'Check in: Stretching' and pg.get_attribute('[data-ci94="hA"]', 'aria-pressed') == 'false')
    w0 = ev("test94.wk('hA')")
    pg.click('[data-ci94="hA"]'); pg.wait_for_function("test94.hit('hA')")
    check('v94: one tap checks it in for today, with the minutes it asks for', ev("test94.mins('hA')") == 15)
    pg.wait_for_selector('#rhy [data-ci94="hA"].on')
    check('v94: the row shows it done and the week count goes up', pg.get_attribute('[data-ci94="hA"]', 'aria-pressed') == 'true' and f'{w0 + 1}/3' in pg.inner_text('#rhy .rrw94'), repr(pg.inner_text('#rhy .rrw94')))
    check('v94: the message says what happened, with Undo', 'Checked in: Stretching' in pg.inner_text('#toast') and pg.is_visible('#toast button:has-text("Undo")'), pg.inner_text('#toast'))
    check('v94: the tap did not open the habit page', not ev('sh.open'))
    pg.click('#toast button:has-text("Undo")'); pg.wait_for_function("!test94.hit('hA')")
    check('v94: Undo takes the check-in back', ev("test94.mins('hA')") == 0)
    pg.click('[data-ci94="hA"]'); pg.wait_for_function("test94.hit('hA')"); pg.wait_for_selector('#rhy [data-ci94="hA"].on')
    pg.click('[data-ci94="hA"]'); pg.wait_for_function("!test94.hit('hA')")
    check('v94: tapping a done habit again marks it not done', ev("test94.mins('hA')") == 0 and 'Not done: Stretching' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    pg.click('#rhy .rr[data-rh="hA"]'); pg.wait_for_selector('#h94 .hm94')
    tx = pg.inner_text('#flow76')
    check('v94: tapping the habit opens its page, titled with its name', pg.inner_text('#flow76 .ch h2') == 'Stretching' and 'Check in today' in tx and '3 days a week' in tx, tx[:300])
    st = ev("test94.stat('hA')")
    check('v94: the page counts only what was done (days this month, days in all), never missed days', st['all'] == 2 and 'missed' not in tx.lower() and 'streak' not in tx.lower() and '2 days in all' in tx, str(st))
    check('v94: the month shows the done days filled in', pg.locator(f'#h94 [data-hd94="{ev("test94.back(2)")}"].on').count() == 1 or ev("test94.back(2)")[:7] != ev("test94.today()")[:7])
    check('v94: future days cannot be ticked', pg.locator('#h94 .hd94:disabled').count() == ev("test94.left()"))
    check('v94: notes from earlier check-ins are listed', 'Felt loose after' in tx)
    check('v94: the page fits a phone', fits(pg))
    pg.wait_for_timeout(450); pg.screenshot(path=O94 + '/v94-habit390.png')
    pg.click('#hci94'); pg.wait_for_function("test94.hit('hA')"); pg.wait_for_selector('#hn94')
    check('v94: Check in today from the page; it then says Done today and asks how it went', 'Done today' in pg.inner_text('#hci94') and pg.is_visible('#hn94'), pg.inner_text('#h94')[:200])
    pg.fill('#hn94', 'Short one today'); pg.press('#hn94', 'Enter'); pg.locator('#hn94').evaluate('e=>e.dispatchEvent(new Event("change"))')
    pg.wait_for_function("test94.note('hA')==='Short one today'")
    check('v94: the note is kept with today\'s check-in', True)
    d5 = ev("test94.back(5)")
    if d5[:7] == ev("test94.today()")[:7]:
        pg.click(f'#h94 [data-hd94="{d5}"]'); pg.wait_for_function(f"test94.hit('hA','{d5}')")
        check('v94: tapping an earlier day checks it in for that day', ev(f"test94.mins('hA','{d5}')") == 15)
        pg.wait_for_selector(f'#h94 [data-hd94="{d5}"].on')
        pg.click(f'#h94 [data-hd94="{d5}"]'); pg.wait_for_function(f"!test94.hit('hA','{d5}')")
        check('v94: and tapping it again takes it back', ev(f"test94.mins('hA','{d5}')") == 0)
    pg.click('#h94 [data-hm94="-1"]'); pg.wait_for_timeout(100)
    check('v94: the month arrows go back, and not past this month', pg.locator('#h94 [data-hm94="1"]:not([disabled])').count() == 1)
    pg.click('#hed94'); pg.wait_for_timeout(400)
    check('v94: Edit habit opens the editor', ev('sh.open') and 'Days a week' in pg.inner_text('#sh'), pg.inner_text('#sh')[:200])
    ev('test94.close()')
    pg.evaluate("go('cal')"); pg.wait_for_timeout(300)
    check('v94 polish: Compare days uses the board\'s own arrow, not the browser\'s triangle', ev("getComputedStyle(document.querySelector('#compare89>summary')).listStyleType") == 'none' and ev("getComputedStyle(document.querySelector('#compare89>summary'),'::before').content") == '""')
    pg.evaluate("go('board')"); pg.wait_for_timeout(300)
    check('v94 polish: on a phone every card on Tasks shares one left edge', len(set(ev("[...document.querySelectorAll('#v-board .card')].filter(c=>c.offsetHeight).map(c=>getComputedStyle(c).paddingLeft)"))) == 1)
    pg.evaluate("go('today')"); pg.wait_for_timeout(300)
    check('v94 polish: Workspace and One thing share a row on a phone (v97: inside More tools)', abs(ev("document.querySelector('#nowv .one97 .ubWork').getBoundingClientRect().top-document.querySelector('#nowv .one97 [data-simple80]').getBoundingClientRect().top")) < 12)
    c = ev("(()=>{const m=s=>s.match(/[\\d.]+/g).map(Number),L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};const d=m(getComputedStyle(document.querySelector('#sub')).color),bg=[242,242,247],a=d[3]??1,f=[0,1,2].map(i=>d[i]*a+bg[i]*(1-a));return (L(bg)+.05)/(L(f)+.05)})()")
    check('v94 polish: grey secondary text reads at 4.5:1 or more on the light page', c >= 4.5, str(c))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    check('v94 PL: the button is in Polish', pg.get_attribute('[data-ci94="hB"]', 'aria-label') == 'Odhacz: Reading')
    pg.click('#rhy .rr[data-rh="hB"]'); pg.wait_for_selector('#h94 .hm94')
    tx = pg.inner_text('#flow76')
    check('v94 PL: the habit page is in Polish', 'Odhacz dziś' in tx and 'dni w tym miesiącu' in tx and '5 dni w tygodniu' in tx, tx[:300])
    check('v94 PL: fits the phone', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(w=1280, h=860, scheme='dark'); ev = pg.evaluate
    pg.click('#rhy .rr[data-rh="hA"]'); pg.wait_for_selector('#h94 .hm94')
    pg.wait_for_timeout(450); pg.screenshot(path=O94 + '/v94-habit1280-dark.png')
    check('v94: the page works on a PC in dark too', fits(pg) and pg.is_visible('#hci94'))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v94 CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace94.py', 'exec'), {'__file__': str(p)})
