# v93: working together on a task (assign, comments with @mentions, history, Assigned to me, Mentions).
# Synthetic data only: fictional people at example.com. Run from the repository root: python tests/test_v93b.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test93b={
 setup(pl,signed){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  if(signed)SY.ses={...(SY.ses||{}),email:'sam@example.com'};
  SY.members=[{email:'sam@example.com',owner:true},{email:'ola.nowak@example.com',owner:false},{email:'ben@example.com',owner:false}];
  for(const i of [...items])if(!['t1','t2','t3'].includes(i.id))put('items',i.id,null);
  const add=(id,x)=>put('items',id,{id,k:id,kind:'',lane:'next',n:931,min:30,d:'',step:'',note:'',since:iso(plus(T(),-3)),done:'',ubGroup:'work',...x});
  add('t1',{t:'Prepare the budget slides',min:40});
  add('t2',{t:'Book the meeting room',min:10});
  add('t3',{t:'Collect the survey answers',min:25});
  ubWrite(bucket78('seen93'),null);
 },
 ready(){return ['t1','t2','t3'].every(byId)&&items.length===3},
 it(id){return byId(id)||null},
 team(id){team93(byId(id))},close(){if(sh.open)sh.close()},
 board(){go('board');renderBoard()},
 avail(id){return available79(byId(id))},
 ment(x){return mentions93(x)},
 newm(){return mentionsNew93().length},
 comment(id,by,x,m){const c=byId(id);put('items',id,{...c,cm93:[...(c.cm93||[]),{id:'r'+Math.random(),by,at:new Date().toISOString(),x,m}]})},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test93b-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O93 = _O
    def start(pl=False, signed=True, w=390, h=844):
        pg = page(w, h, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test93b.setup({str(pl).lower()},{str(signed).lower()})'); pg.wait_for_function('test93b.ready()')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2') and pg.locator('#flow76').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
    pg = start(); ev = pg.evaluate
    m = ev("test93b.ment('Can @ola check this with @ben@example.com and @nobody?')")
    check('v93b: @mentions match existing members by first name or address, unknown names are ignored', m == ['ola.nowak@example.com', 'ben@example.com'], str(m))
    ev("test93b.team('t1')"); pg.wait_for_selector('#who93')
    tx = pg.inner_text('#flow76')
    check('v93b: the sheet offers Me and the existing members', 'Me' in tx and 'Ola Nowak' in tx and 'Ben' in tx and 'Nobody is invited or notified' in tx, tx[:300])
    pg.screenshot(path=O93 + '/v93b-team390.png')
    check('v93b: team sheet fits the phone', fits(pg))
    pg.click('[data-as93="ola.nowak@example.com"]'); pg.wait_for_function("test93b.it('t1').who93==='ola.nowak@example.com'")
    check('v93b: assigning saves who and when', ev("test93b.it('t1').wa93.who") == 'ola.nowak@example.com' and 'Assigned to Ola Nowak' in pg.inner_text('#who93'))
    check('v93b: a task assigned to someone else is not planned for me', ev("test93b.avail('t1')") is False and ev("test93b.avail('t2')") is True)
    pg.fill('#cmIn93', 'Slides are in the shared folder, @ola please add the totals')
    pg.click('#cmGo93'); pg.wait_for_function("(test93b.it('t1').cm93||[]).length===1")
    c = ev("test93b.it('t1').cm93[0]")
    check('v93b: a comment keeps author, time, text and mentions', c['by'] == 'sam@example.com' and c['m'] == ['ola.nowak@example.com'] and 'totals' in c['x'], str(c))
    pg.wait_for_timeout(400)
    check('v93b: the comment shows with the mention marked', pg.locator('#cms93 mark').count() == 1 and 'Comments · 1' in pg.inner_text('#cm93box > summary'))
    pg.click('#hist93 > summary'); pg.wait_for_timeout(100)
    h = pg.inner_text('#hist93')
    check('v93b: history lists created, assigned and the comment', 'Created' in h and 'Assigned · Ola Nowak' in h and 'Comment · Sam' in h, h)
    pg.screenshot(path=O93 + '/v93b-history390.png')
    ev('test93b.close()'); pg.wait_for_timeout(250)
    pg.click('#toast button')
    pg.wait_for_function("(test93b.it('t1').cm93||[]).length===0")
    check('v93b: Undo takes the comment back', ev("test93b.it('t1').who93") == 'ola.nowak@example.com')
    ev("test93b.team('t1')"); pg.wait_for_selector('#who93')
    pg.click('[data-as93="me"]'); pg.wait_for_function("test93b.it('t1').who93==='me'")
    check('v93b: assigned to me is planned again', ev("test93b.avail('t1')") is True)
    pg.click('#who93 .lnk'); pg.wait_for_function("!test93b.it('t1').who93")
    check('v93b: Unassign clears it', ev("test93b.it('t1').wa93") is None)
    ev('test93b.close()')
    # Board filters
    ev("put('items','t1',{...test93b.it('t1'),who93:'sam@example.com'})")
    ev("put('items','t2',{...test93b.it('t2'),who93:'ben@example.com'})")
    ev("test93b.comment('t3','ben@example.com','@sam can you look at question 4?',['sam@example.com'])")
    ev('test93b.board()'); pg.wait_for_selector('[data-f93="me"]')
    check('v93b: Board shows Assigned to me, Assigned to others and Mentions', pg.locator('[data-f93]').count() == 3 and ev('test93b.newm()') == 1)
    pg.click('[data-f93="me"]'); pg.wait_for_timeout(300)
    vis = pg.evaluate("[...document.querySelectorAll('#v-board [data-x]')].filter(e=>e.offsetParent).map(e=>e.dataset.x)")
    check('v93b: Assigned to me shows only my tasks', 't1' in vis and 't2' not in vis and 't3' not in vis, str(vis))
    pg.click('[data-f93="men"]'); pg.wait_for_timeout(300)
    vis = pg.evaluate("[...document.querySelectorAll('#v-board [data-x]')].filter(e=>e.offsetParent).map(e=>e.dataset.x)")
    check('v93b: Mentions shows tasks where someone mentioned me, and marks them read', vis == ['t3'] or ('t3' in vis and 't1' not in vis), str(vis))
    check('v93b: mentions count resets once seen', ev('test93b.newm()') == 0)
    pg.click('[data-f93="men"]'); pg.wait_for_timeout(250)
    bd = pg.evaluate("[...document.querySelectorAll('#v-board .row')].filter(r=>r.offsetParent).map(r=>[r.querySelector('[data-x]')?.dataset.x,r.querySelector('.who93b')?.textContent||''])")
    check('v93b: rows show who has the task (Me, or initials)', ['t1', 'Me'] in bd and ['t2', 'B'] in bd, str(bd))
    pg.screenshot(path=O93 + '/v93b-board390.png')
    # Activity inbox
    check('v93b: Activity shows in the team row', pg.locator('[data-actv93]').count() == 1)
    pg.click('[data-actv93]'); pg.wait_for_selector('.act93')
    at = pg.inner_text('.act93')
    check('v93b: Activity lists the comment, newest first, with who', 't3' in at and 'Ben' in at and 'question 4' in at, at[:300])
    pg.screenshot(path=O93 + '/v93b-activity390.png')
    pg.click('.row93'); pg.wait_for_selector('#who93')
    check('v93b: an Activity row opens that task', 'Collect the survey answers' in pg.inner_text('#flow76'))
    ev('test93b.close()'); pg.wait_for_timeout(200)
    # notices: a mention or an assignment that came in by sync
    ev("ubWrite(bucket78('note93'),Date.now()-1000)")
    ev("put('items','t2',{...test93b.it('t2'),who93:'sam@example.com',wa93:{at:new Date().toISOString(),who:'sam@example.com',by:'ola.nowak@example.com'}})")
    ev("notice93()")
    try: pg.wait_for_function("document.getElementById('toast').innerText.includes('gave you a task')", timeout=12000); ok = True
    except Exception: ok = False
    check('v93b: an assignment from someone else is announced once', ok and 'Ola Nowak' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    ev("notice93()"); pg.wait_for_timeout(300)
    check('v93b: not announced twice', ev("+ubRead(bucket78('note93'),0)>Date.now()-5000"))
    pg.wait_for_timeout(300); ev("ubWrite(bucket78('note93'),Date.now()-1000)")
    ev("test93b.comment('t1','ben@example.com','Totals look right',[])"); ev("notice93()")
    try: pg.wait_for_function("document.getElementById('toast').innerText.includes('Ben commented')", timeout=12000); ok = True
    except Exception: ok = False
    check('v93b: a comment from someone else on my task is announced', ok, pg.inner_text('#toast'))
    assert not pg.errs, pg.errs
    pg.close()
    # keyboard shortcuts (PC)
    pg = start(False, True, 1180, 800); ev = pg.evaluate
    pg.keyboard.press('3'); pg.wait_for_timeout(250)
    check('v93b keys: 3 opens Tasks', ev("document.querySelector('#tabsTop [aria-selected=true]')?.dataset.view") == 'board')
    pg.keyboard.press('1'); pg.wait_for_timeout(250)
    check('v93b keys: 1 opens Today', ev("document.querySelector('#tabsTop [aria-selected=true]')?.dataset.view") == 'today')
    pg.keyboard.press('n'); pg.wait_for_timeout(250)
    check('v93b keys: N puts the cursor in Add', ev("document.activeElement.id") == 'q')
    pg.keyboard.type('5'); pg.wait_for_timeout(200)
    check('v93b keys: typing in a field is left alone', ev("document.querySelector('#tabsTop [aria-selected=true]')?.dataset.view") != 'habits' and pg.input_value('#q') == '5')
    pg.fill('#q', ''); ev("document.activeElement.blur()")
    pg.keyboard.press('?'); pg.wait_for_selector('.keys93')
    check('v93b keys: ? lists the shortcuts', 'Switch tabs' in pg.inner_text('.keys93'))
    pg.keyboard.press('4'); pg.wait_for_timeout(200)
    check('v93b keys: nothing fires over an open sheet', ev("document.querySelector('#tabsTop [aria-selected=true]')?.dataset.view") != 'goals')
    pg.screenshot(path=O93 + '/v93b-keys1180.png')
    assert not pg.errs, pg.errs
    pg.close()
    # Not signed in: Me still works, no member list needed
    pg = start(False, False); ev = pg.evaluate
    ev("test93b.team('t2')"); pg.wait_for_selector('#who93')
    pg.fill('#asIn93', 'Alex'); pg.click('#asGo93'); pg.wait_for_function("test93b.it('t2').who93==='Alex'")
    check('v93b: a typed name can be assigned without any account', 'Assigned to Alex' in pg.inner_text('#who93'))
    assert not pg.errs, pg.errs
    pg.close()
    # PL
    pg = start(True); ev = pg.evaluate
    ev("test93b.team('t1')"); pg.wait_for_selector('#who93')
    tx = pg.inner_text('#flow76')
    check('v93b PL: the sheet is in Polish', 'Praca razem' in tx and 'Przypisz' in tx and 'Komentarze · 0' in tx and 'Nikt nie dostaje zaproszenia' in tx, tx[:300])
    pg.screenshot(path=O93 + '/v93b-pl390.png')
    check('v93b PL: fits the phone', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v93b CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace93b.py', 'exec'), {'__file__': str(p)})
