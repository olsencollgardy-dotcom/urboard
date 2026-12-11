# v93: repeating tasks, "waits for" dependencies, ready-made task rules. Synthetic data only.
# Run from the repository root: python tests/test_v93c.py (Playwright for Python and Node on PATH; NODE may point at node).
from pathlib import Path as P
import os, subprocess as sp

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')

# ---- 1. repNext93 in Node
eng = src[src.index('const REP93='):src.index('const blocker93=')]
js = eng + r"""
const assert=require('node:assert/strict');
const N=(r,f,t)=>repNext93(r,f,t);
assert.equal(N('day','2026-12-14','2026-12-14'),'2026-12-15');
assert.equal(N('wd','2026-12-18','2026-12-18'),'2026-12-21');      // Friday -> Monday
assert.equal(N('wd','2026-12-19','2026-12-19'),'2026-12-21');      // Saturday -> Monday
assert.equal(N('week','2026-12-14','2026-12-14'),'2026-12-21');
assert.equal(N('2week','2026-12-28','2026-12-28'),'2027-01-11');
assert.equal(N('month','2027-01-31','2027-01-31'),'2027-02-28');   // clamps to month end
assert.equal(N('month','2026-12-31','2026-12-31'),'2027-01-31');
assert.equal(N('year','2028-02-29','2028-02-29'),'2029-02-28');
assert.equal(N('week','2026-11-02','2026-12-14'),'2026-12-21');    // overdue: next one after today, same weekday
assert.equal(N('month','2026-10-15','2026-12-14'),'2026-12-15');
assert.equal(N('day','','2026-12-14'),'2026-12-15');               // no date: from today
assert.equal(N('week','2026-12-30','2026-12-14'),'2027-01-06');    // early finish: next after the due day
assert.equal(N('bad','2026-12-14','2026-12-14'),'');
assert.equal(N('day','2026-12-14','x'),'');
console.log('PASS repNext93: 14 cases');
"""
node = os.environ.get('NODE') or 'node'
sp.run([node, '-'], input=js.encode(), check=True)

# ---- 2. the board
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test93c={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  for(const i of [...items])if(!['d1','d2','d3'].includes(i.id))put('items',i.id,null);
  const add=(id,x)=>put('items',id,{id,k:id,kind:'',lane:'next',n:940+id.length,min:20,d:'',step:'',note:'',since:iso(plus(T(),-2)),done:'',ubGroup:'work',...x});
  add('d1',{t:'Send the draft to the editor',k:'Send draft',n:941});
  add('d2',{t:'Publish the article',k:'Publish',n:942});
  add('d3',{t:'Water the office plants',k:'Plants',n:943,rep93:'week',d:iso(T())});
  ubWrite(bucket78('rule90'),null);
 },
 ready(){return ['d1','d2','d3'].every(byId)&&items.length===3},
 it(id){return byId(id)||null},
 all(){return items.map(i=>({id:i.id,t:i.t,d:i.d,lane:i.lane,rep93:i.rep93||'',from:i.rep93from||'',n:i.n}))},
 finish(id){const i=byId(id);upd(i,laneCh(i,'done'),'Finished')},
 undo(){undo()},
 avail(id){return available79(byId(id))},
 edit(id){openItem(byId(id))},close(){if(sh.open)sh.close()},
 rule(){rule90(0)},
 board(){go('board');renderBoard()},
 day(n){return iso(plus(T(),n||0))},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test93c-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O93 = _O
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test93c.setup({str(pl).lower()})'); pg.wait_for_function('test93c.ready()')
        return pg
    def fits(pg, sel='#flow76'):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2') and pg.locator(sel).evaluate('e=>e.scrollWidth<=e.clientWidth+2')
    pg = start(); ev = pg.evaluate
    td, wk = ev('test93c.day(0)'), ev('test93c.day(7)')
    # repeating: finishing brings the next copy in one undo step
    ev("test93c.board()"); pg.wait_for_selector('#v-board [data-ck="d3"]')
    pg.click('#v-board [data-ck="d3"]'); pg.wait_for_function("test93c.all().length===4")
    a = ev('test93c.all()'); nx = [x for x in a if x['from'] == 'd3']
    check('v93c: finishing a weekly task adds the next one a week later', len(nx) == 1 and nx[0]['d'] == wk and nx[0]['lane'] == 'next' and nx[0]['rep93'] == 'week' and nx[0]['t'] == 'Water the office plants', str(nx))
    check('v93c: the finished one remembers its next copy (no double on a second tick)', ev("test93c.it('d3').rep93n") == nx[0]['id'] and ev("test93c.it('d3').lane") == 'done')
    try: pg.wait_for_function("document.getElementById('toast').innerText.includes('Next one:')", timeout=15000); ok = True
    except Exception: ok = False
    check('v93c: it says when the next one is (after the message on screen)', ok, pg.inner_text('#toast'))
    ev('test93c.undo()'); pg.wait_for_function("test93c.all().length===3")
    check('v93c: Undo takes back both the tick and the next copy', ev("test93c.it('d3').lane") == 'next' and not ev("test93c.it('d3').rep93n"))
    # quick add understands "every week" / "co tydzień"
    pg.fill('#q', 'Check the backups every week'); pg.wait_for_timeout(200)
    hint = pg.evaluate("document.getElementById('pv')?.innerText||''")
    check('v93c: quick add shows that it repeats', 'Every week' in hint, hint)
    pg.keyboard.press('Enter'); pg.wait_for_function("test93c.all().length===4")
    q = [x for x in ev('test93c.all()') if x['t'] == 'Check the backups']
    check('v93c: quick add saves the repeat, title without the words, due today', len(q) == 1 and q[0]['rep93'] == 'week' and q[0]['d'] == td, str(q))
    pg.fill('#q', 'Write the weekly report'); pg.wait_for_timeout(150); pg.keyboard.press('Enter'); pg.wait_for_function("test93c.all().length===5")
    q = [x for x in ev('test93c.all()') if x['t'] == 'Write the weekly report']
    check('v93c: a plain “weekly” in a title is left alone (only “every …” repeats)', len(q) == 1 and q[0]['rep93'] == '', str(q))
    # waits for
    ev("test93c.edit('d2')"); pg.wait_for_selector('select[name="after93"]')
    opts = pg.evaluate("[...document.querySelector('select[name=after93]').options].map(o=>o.value)")
    check('v93c: Edit offers Repeat and Waits for', pg.is_visible('select[name="rep93"]') and 'd1' in opts and 'd2' not in opts, str(opts))
    pg.select_option('select[name="after93"]', 'd1'); pg.wait_for_function("test93c.it('d2').after93==='d1'")
    pg.wait_for_timeout(700); pg.screenshot(path=O93 + '/v93c-edit390.png')
    ev('test93c.close()'); pg.wait_for_timeout(200)
    check('v93c: a waiting task is not planned or picked for Now', ev("test93c.avail('d2')") is False and ev("test93c.avail('d1')") is True)
    ev("test93c.edit('d1')"); pg.wait_for_selector('select[name="after93"]')
    opts = pg.evaluate("[...document.querySelector('select[name=after93]').options].map(o=>o.value)")
    check('v93c: no loops (the first task cannot wait for the one waiting for it)', 'd2' not in opts, str(opts))
    ev('test93c.close()'); pg.wait_for_timeout(200)
    ev("test93c.board()"); pg.click('#v-board [data-x="d2"]'); pg.wait_for_timeout(300)
    check('v93c: the row says what it waits for', 'Waits for: Send draft' in pg.inner_text('#v-board'))
    pg.click('#v-board [data-ck="d1"]')
    try: pg.wait_for_function("document.getElementById('toast').innerText.includes('Ready now: Publish')", timeout=15000); ok = True
    except Exception: ok = False
    check('v93c: finishing the first one says the next can start', ok and ev("test93c.avail('d2')") is True, pg.inner_text('#toast'))
    # ready-made rules
    ev('test93c.rule()'); pg.wait_for_selector('[data-tpl93]')
    check('v93c: Task rules offers ready-made rules when none is saved', pg.locator('[data-tpl93]').count() == 5)
    pg.click('[data-tpl93="2"]'); pg.wait_for_timeout(150)
    v = pg.evaluate("[when90.value,action90.value,also93.value,step93.value,document.querySelector('.more93').open]")
    check('v93c: a ready-made rule fills the sheet', v == ['reply', 'next', 'step', 'Read the reply', True], str(v))
    pg.click('[data-tpl93="0"]'); pg.wait_for_timeout(150)
    v = pg.evaluate("[when90.value,action90.value,also93.value]")
    shown = pg.evaluate("[...document.querySelectorAll('.rule90 .sxb b')].slice(1,3).map(e=>e.textContent)")
    check('v93c: picking another one replaces it, and the menus show it', v == ['due', 'now', ''] and shown == ['Due by today', 'Move to Now'], str([v, shown]))
    pg.screenshot(path=O93 + '/v93c-rules390.png')
    check('v93c: rule sheet still fits', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()
    # PL
    pg = start(True); ev = pg.evaluate
    ev("test93c.board()"); pg.fill('#q', 'Podlej kwiaty co tydzień'); pg.wait_for_timeout(200)
    hint = pg.evaluate("document.getElementById('pv')?.innerText||''")
    check('v93c PL: quick add understands co tydzień', 'Co tydzień' in hint, hint)
    pg.keyboard.press('Enter'); pg.wait_for_function("test93c.all().length===4")
    q = [x for x in ev('test93c.all()') if x['t'] == 'Podlej kwiaty']
    check('v93c PL: saved as weekly', len(q) == 1 and q[0]['rep93'] == 'week', str(q))
    ev("test93c.edit('d2')"); pg.wait_for_selector('select[name="rep93"]')
    tx = pg.inner_text('#sh') if pg.locator('#sh').count() else pg.inner_text('dialog[open]')
    check('v93c PL: Edit is in Polish', 'Powtarzaj' in tx and 'Czeka na' in tx, tx[:300])
    pg.screenshot(path=O93 + '/v93c-pl390.png')
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v93c CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace93c.py', 'exec'), {'__file__': str(p)})
