# v95: habits with a number goal (8 glasses), done-or-not habits, chosen weekdays, a reminder time, archive, the list grouped by
# part of the day with today's first, and the gallery of ready habits. Synthetic data only. Run: python tests/test_v95d.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test95d={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  for(const r of [...rh])put('rhythms',r.id,null);
  const td=iso(T()),dow=T().getDay(),other=(dow+3)%7;
  const R=(id,x)=>put('rhythms',id,{id,name:x.name,type:'want',times:5,per:20,chunk:20,win:'pm',col:'blue',icon:'dot',gain:[],why:'',cat:'',sub:'',...x});
  R('w',{name:'Water',g95:'count',n95:4,u95:'glasses',win:'am'});
  R('v',{name:'Vitamins',g95:'once',win:'am'});
  R('s',{name:'Swim',per:30,dw95:[other],times:1,win:'pm',type:'need'});
  R('r',{name:'Read',per:20,win:'eve',rem95:'21:00'});
  R('o',{name:'Old habit',per:10,arch95:true});
  go('habits');
 },
 ready(){return ['w','v','s','r','o'].every(id=>rhById(id))},
 cnt(id,d){return cnt95(id,d||iso(T()))},
 hit(id){return hitOn(rhById(id),iso(T()))},
 day(k){return iso(plus(T(),k))},
 blocksOf(id){return (plans[iso(T())]?.blocks||[]).filter(b=>b.ref===id).length},
 derived(){return derive().blocks.filter(b=>b.kind==='rh').map(b=>b.ref)},
 rems(){return remPlan(Date.now()-1000).map(x=>x.title)},
 remOn(){commit([sCh({rem:{...remS(),on:true}})],null)},
 r(id){const r=rhById(id);return r?JSON.parse(JSON.stringify(r)):null},
 list(){return rhList().map(r=>r.id)},
 ci(id,d){return ci94(rhById(id),d)},
 open(id){openRh(rhById(id))},
 gal(){gallery95()},
 named(n){return rh.some(r=>r.name===n)},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95d-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600, clock=True, at='2026-12-09T10:00:00'); pg.set_default_timeout(4000)
        pg.evaluate(f'test95d.setup({str(pl).lower()})'); pg.wait_for_function('test95d.ready()'); pg.wait_for_selector('#rhy [data-ci94="w"]')
        return pg
    pg = start(); ev = pg.evaluate
    check('v95d: a count habit shows how far today is on its round button (0/4)', pg.inner_text('#rhy [data-ci94="w"]').strip() == '0/4')
    for k in range(3): pg.click('#rhy [data-ci94="w"]'); pg.wait_for_timeout(120)
    check('v95d: each tap adds one (3 of 4), and it says so', ev('test95d.cnt("w")') == 3 and pg.inner_text('#rhy [data-ci94="w"]').strip() == '3/4' and 'Water: 3 of 4 glasses' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    check('v95d: the taps keep one block for the day (no list of empty rows)', ev('test95d.blocksOf("w")') == 1)
    check('v95d: not done until the number is reached', not ev('test95d.hit("w")'))
    pg.click('#rhy [data-ci94="w"]'); pg.wait_for_timeout(150)
    check('v95d: the fourth tap makes it done today', ev('test95d.hit("w")') and pg.get_attribute('#rhy [data-ci94="w"]', 'aria-pressed') == 'true')
    pg.click('#rhy [data-ci94="w"]'); pg.wait_for_timeout(150)
    check('v95d: one more tap on a done count takes the day back', ev('test95d.cnt("w")') == 0 and not ev('test95d.hit("w")'))
    pg.click('#toast button'); pg.wait_for_timeout(200)
    check('v95d: Undo gives the count back', ev('test95d.cnt("w")') == 4)
    pg.click('#rhy [data-ci94="v"]'); pg.wait_for_timeout(150)
    check('v95d: a done-or-not habit is done with one tap', ev('test95d.hit("v")'))
    y = ev('test95d.day(-1)'); ev(f'test95d.ci("w","{y}")'); pg.wait_for_timeout(200)
    pg.wait_for_function(f'test95d.cnt("w","{y}")>0')
    check('v95d: a past day of a count habit fills at once', ev(f'test95d.cnt("w","{y}")') == 4)
    # weekdays and planning
    check('v95d: a habit on other weekdays is not planned today, and sits under Not today', 's' not in ev('test95d.derived()') and 'Not today' in pg.inner_text('#rhy') and pg.inner_text('#rhy').index('Not today') < pg.inner_text('#rhy').index('Swim'))
    check('v95d: count and done-or-not habits are check-ins, never time blocks in the plan', not any(x in ev('test95d.derived()') for x in ('w', 'v')))
    txt = pg.inner_text('#rhy')
    check('v95d: with several habits the list is grouped by part of the day', 'Morning' in txt and 'Evening' in txt and txt.index('Morning') < txt.index('Water') < txt.index('Evening') < txt.index('Read'))
    check('v95d: an archived habit leaves the list and the planning, and folds under Archived', 'o' not in ev('test95d.list()') and pg.locator('#rhy .arc95 summary', has_text='Archived · 1').count() == 1)
    check('v95d: a habit on chosen weekdays counts them as its weekly target', '0/1' in pg.inner_text('#rhy [data-rh="s"]'))
    # reminders
    ev('test95d.remOn()')
    check('v95d: a habit with a reminder time is reminded then, while it isn\'t done', 'Time for: Read' in ev('test95d.rems()'), str(ev('test95d.rems()'))[:300])
    pg.screenshot(path=O95 + '/v95d-habits390.png', full_page=True)
    # the form
    ev('test95d.open("w")'); pg.wait_for_selector('#sh [name="g95"]')
    check('v95d: the form shows Goal (a number), How many and Unit, and hides the minute fields', pg.input_value('#sh [name="g95"]') == 'count' and pg.input_value('#sh [name="n95"]') == '4' and ev("document.querySelector('#sh [name=\"per\"]').closest('label').hidden") and not ev("document.querySelector('#sh [name=\"n95\"]').closest('label').hidden"))
    pg.click('#sh [data-wd95="1"]'); pg.click('#sh [data-wd95="3"]'); pg.wait_for_timeout(150)
    check('v95d: weekday chips set the days, and Days a week follows them', ev('test95d.r("w")')['dw95'] == [1, 3] and ev('test95d.r("w")')['times'] == 2 and ev("document.querySelector('#sh [name=\"times\"]').closest('label').hidden"))
    pg.select_option('#sh [name="g95"]', ''); pg.wait_for_timeout(120)
    check('v95d: switching the goal to minutes brings the minute fields back', not ev("document.querySelector('#sh [name=\"per\"]').closest('label').hidden") and ev("document.querySelector('#sh [name=\"n95\"]').closest('label').hidden"))
    pg.locator('#sh [data-act]', has_text='Archive').click(); pg.wait_for_timeout(250)
    check('v95d: Archive moves it to Archived, with Undo', ev('test95d.r("w")')['arch95'] is True and 'Archived: Water' in pg.inner_text('#toast'))
    pg.click('#toast button'); pg.wait_for_timeout(200)
    # the gallery
    pg.click('#addR'); pg.wait_for_selector('#flow76 .gal95')
    check('v95d: + Add a rhythm opens ready habits and Make your own', pg.locator('#flow76 [data-g95]').count() >= 8 and pg.locator('#own95').count() == 1)
    pg.screenshot(path=O95 + '/v95d-gallery390.png')
    pg.locator('#flow76 [data-g95]', has_text='Drink water').click(); pg.wait_for_timeout(250)
    check('v95d: one tap adds a ready habit (a count of 8 glasses), with Undo', ev('test95d.named("Drink water")') and 'Added rhythm: Drink water' in pg.inner_text('#toast'))
    pg.click('#addR'); pg.wait_for_selector('#flow76 .gal95')
    check('v95d: a ready habit you already have is marked and can\'t be added twice', pg.locator('#flow76 [data-g95]:disabled', has_text='Drink water').count() == 1)
    pg.click('#own95'); pg.wait_for_selector('#sh [name="name"]')
    check('v95d: Make your own opens the empty form', pg.input_value('#sh [name="name"]') == '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    check('v95d PL: in Polish', 'Rano' in pg.inner_text('#rhy') and 'Nie dziś' in pg.inner_text('#rhy') and 'Archiwum' in pg.inner_text('#rhy'))
    pg.click('#addR'); pg.wait_for_selector('#flow76 .gal95')
    check('v95d PL: the gallery in Polish', 'Pij wodę' in pg.inner_text('#flow76') and 'Własny nawyk' in pg.inner_text('#flow76'))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v95d CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95d.py', 'exec'), {'__file__': str(p)})
