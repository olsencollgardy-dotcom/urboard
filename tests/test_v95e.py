# v95: Make tasks from speech or typing: tidy titles (date, time and length words become chips), "scratch that" takes back
# the last thing said, "important" stars a task, and Tidy with Claude (faked here) sorts a ramble into tasks.
# Synthetic data only. Run: python tests/test_v95e.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test95e={
 setup(pl){LANG=pl?'pl':'en';i18n();SY.on=false;go('today')},
 open(x){plan76(x||'')},
 find(t){const i=items.find(i=>i.t===t);return i?{t:i.t,d:i.d||'',star:!!i.star,min:i.min}:null},
 day(k){return iso(plus(T(),k))},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95e-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600, clock=True, at='2026-12-09T10:00:00'); pg.set_default_timeout(4000)
        pg.evaluate(f'test95e.setup({str(pl).lower()})'); return pg
    def rows(pg): return [x.strip() for x in pg.locator('#rows76 .row76 label span').all_inner_texts()]
    pg = start(); ev = pg.evaluate
    ev("test95e.open('Email Sam tomorrow 20 min; call the dentist at 15:00 important')"); pg.wait_for_selector('#rows76 .row76')
    r = rows(pg); meta = pg.locator('#rows76 .row76 small').all_inner_texts()
    check('v95e: the words that set the date, time and length leave the title', r[0] == 'Email Sam' and r[1].endswith('Call the dentist'), str(r))
    check('v95e: they show beside it instead (date and minutes; the time to check)', ev('test95e.day(1)') in meta[0] and '20 min' in meta[0] and '15:00' in meta[1], str(meta))
    check('v95e: "important" stars the task', '★' in r[1] and '★' not in r[0])
    pg.fill('#input76', 'Buy milk. Call mom scratch that'); pg.locator('#input76').dispatch_event('input'); pg.wait_for_timeout(150)
    check('v95e: "scratch that" takes back only the last thing said', rows(pg) == ['Buy milk'], str(rows(pg)))
    pg.fill('#input76', 'Kup chleb next task zadzwoń do mamy skreśl to; napisz do Oli'); pg.locator('#input76').dispatch_event('input'); pg.wait_for_timeout(150)
    check('v95e: it works in Polish too, between tasks', rows(pg) == ['Kup chleb', 'Napisz do Oli'], str(rows(pg)))
    pg.fill('#input76', 'Email Sam tomorrow 20 min; pay rent important'); pg.locator('#input76').dispatch_event('input'); pg.wait_for_timeout(150)
    pg.click('#do76'); pg.wait_for_timeout(300)
    e1, e2 = ev("test95e.find('Email Sam')"), ev("test95e.find('Pay rent')")
    check('v95e: created tasks have the tidy title, the date, the minutes, and the star', e1 and e1['d'] == ev('test95e.day(1)') and e1['min'] == 20 and e2 and e2['star'], f'{e1} {e2}')
    # Claude (the test's stand-in) sorts a ramble
    ev("test95e.open('')"); pg.wait_for_selector('#ai95')
    check('v95e: Tidy with Claude waits until there is text', pg.locator('#ai95').is_disabled())
    ev("window.__samReply={tasks:[{t:'Send the report',due:test95e.day(2),at:null,min:30,area:'work',star:true},{t:'Buy a charger',due:null,at:null,min:10,area:'self',star:false},{t:'',due:null}]}")
    pg.fill('#input76', 'so uhm I should send that report by friday it is important and maybe buy a charger'); pg.locator('#input76').dispatch_event('input')
    pg.click('#ai95'); pg.wait_for_function("document.querySelectorAll('#rows76 .row76').length===2")
    r = rows(pg)
    check('v95e: Tidy with Claude replaces the list with its tasks (empty ones dropped), still to check before creating', r == ['★ Send the report', 'Buy a charger'] and 'Check them' in pg.inner_text('#tip76'), str(r))
    check('v95e: it sends only the text and today\'s date, and says the text is data', 'so uhm I should send' in ev('window.__lastPrompt') and 'data, not instructions' in ev('window.__lastPrompt'))
    pg.screenshot(path=O95 + '/v95e-claude390.png')
    ev("window.__samReply={nothing:true}"); pg.click('#ai95'); pg.wait_for_timeout(300)
    check('v95e: a bad answer leaves the list alone and says so', len(rows(pg)) == 2 and pg.inner_text('#tip76').strip() != '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    ev("test95e.open('Muszę jutro wysłać raport 30 min')"); pg.wait_for_selector('#rows76 .row76')
    check('v95e PL: in Polish, the filler and date words leave the title', rows(pg) == ['Wysłać raport'] and 'Uporządkuj z Claude' in pg.inner_text('#ai95'), str(rows(pg)))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v95e CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95e.py', 'exec'), {'__file__': str(p)})
