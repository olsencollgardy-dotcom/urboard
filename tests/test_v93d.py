# v93: Import tasks (Todoist / TickTick / any CSV / pasted lists). Synthetic data only.
# Run from the repository root: python tests/test_v93d.py (Playwright for Python and Node on PATH; NODE may point at node).
from pathlib import Path as P
import os, subprocess as sp

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
eng = src[src.index('function parseImport93('):src.index('function import93(')]
js = eng + r"""
const assert=require('node:assert/strict');
const D='2026-12-14',P=x=>parseImport93(x,D);
// Todoist CSV export (sections and notes are skipped, recurring dates understood)
const todo='TYPE,CONTENT,DESCRIPTION,PRIORITY,INDENT,AUTHOR,RESPONSIBLE,DATE,DATE_LANG,TIMEZONE\r\nsection,Errands,,,,,,,,\r\ntask,Renew the library card,Bring the old one,4,1,Sam (1),,2026-12-20,en,Europe/Warsaw\r\nnote,"just a note, with comma",,,,,,,,\r\ntask,"Water the ""big"" plant",,1,1,Sam (1),,every week,en,\r\ntask,Plan the trip,,1,2,,,,en,\r\n';
let r=P(todo);
assert.deepEqual(r,[{t:'Renew the library card',d:'2026-12-20',note:'Bring the old one',rep93:''},{t:'Water the "big" plant',d:D,note:'',rep93:'week'},{t:'Plan the trip',d:'',note:'',rep93:''}]);
// TickTick backup: notes above the header, completed rows skipped
const tick='"Date: 2026-12-14+0000"\n"Version: 7.1"\n"Status: \n0 Normal\n1 Completed\n2 Archived"\n"Folder Name","List Name","Title","Kind","Tags","Content","Is Check list","Start Date","Due Date","Reminder","Repeat","Priority","Status"\n"","Inbox","Call the plumber","TEXT","","Ask about Friday","N","","2026-12-16T09:00:00+0000","","","0","0"\n"","Inbox","Old finished task","TEXT","","","N","","","","","0","2"\n"","Inbox","Stretch","TEXT","","","N","","","","RRULE:FREQ=DAILY;INTERVAL=1","0","0"\n';
r=P(tick);
assert.deepEqual(r.map(x=>[x.t,x.d,x.rep93,x.note]),[['Call the plumber','2026-12-16','','Ask about Friday'],['Stretch',D,'day','']]);
// any spreadsheet with semicolons and Polish headers
r=P('Zadanie;Termin;Opis\nOddać książkę;20.12.2026;biblioteka\n;;\nZapłacić rachunek;;\n');
assert.deepEqual(r,[{t:'Oddać książkę',d:'2026-12-20',note:'biblioteka',rep93:''},{t:'Zapłacić rachunek',d:'',note:'',rep93:''}]);
// pasted lists: Markdown checklists, bullets, numbers, Things-style lines; headings and done ones skipped
r=P('# Shopping\n- [ ] Buy stamps\n- [x] Already done\n* Fix the shelf 2026-12-18\n1. Email the landlord\n☐ Return the parcel\n\nRead chapter 3\n');
assert.deepEqual(r.map(x=>[x.t,x.d]),[['Buy stamps',''],['Fix the shelf','2026-12-18'],['Email the landlord',''],['Return the parcel',''],['Read chapter 3','']]);
// bad dates ignored, long lists capped, empty input
assert.equal(P('Title,Due\nA,2026-02-31\n')[0].d,'');
assert.equal(P(Array.from({length:400},(_,i)=>'Task '+i).join('\n')).length,300);
assert.deepEqual(P(''),[]);assert.deepEqual(P(null),[]);
// a BOM and CRLF
assert.equal(P('﻿Title,Due\r\nOne,2026-12-15\r\n')[0].t,'One');
console.log('PASS parseImport93: 9 groups of cases');
"""
node = os.environ.get('NODE') or 'node'
sp.run([node, '-'], input=js.encode(), check=True)

p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test93d={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  for(const i of [...items])if(i.id!=='e1')put('items',i.id,null);
  put('items','e1',{id:'e1',k:'Stamps',t:'Buy stamps',kind:'',lane:'next',n:951,min:10,d:'',step:'',note:'',since:'',done:''});
 },
 ready(){return !!byId('e1')&&items.length===1},
 all(){return items.map(i=>({id:i.id,t:i.t,d:i.d,lane:i.lane,rep93:i.rep93||'',note:i.note||''}))},
 open(){import93()},
 board(){go('board');renderBoard()},
 undo(){undo()},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test93d-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O93 = _O
    O93SRC = open('board.html', encoding='utf-8').read()
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test93d.setup({str(pl).lower()})'); pg.wait_for_function('test93d.ready()')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2') and pg.locator('#flow76').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
    pg = start(); ev = pg.evaluate
    ev('test93d.board()'); pg.click('[data-do89="open"]'); pg.wait_for_selector('[data-do89="import93"]')
    check('v93d: Tasks › Filters offers Import tasks', pg.is_visible('[data-do89="import93"]'))
    pg.click('[data-do89="import93"]'); pg.wait_for_selector('#impT93')
    check('v93d: nothing to import until there is something', pg.is_disabled('#impGo93'))
    csv = 'TYPE,CONTENT,DESCRIPTION,PRIORITY,INDENT,AUTHOR,RESPONSIBLE,DATE,DATE_LANG,TIMEZONE\ntask,Buy stamps,,1,1,,,,en,\ntask,Renew the library card,Bring the old one,1,1,,,2026-12-20,en,\ntask,Water the plant,,1,1,,,every week,en,\n'
    pg.set_input_files('#impF93', files=[{'name': 'todoist.csv', 'mimeType': 'text/csv', 'buffer': csv.encode()}]); pg.wait_for_timeout(300)
    pv = pg.inner_text('#impP93')
    check('v93d: a Todoist file shows a preview and skips what is already here', 'Found 3' in pv and 'Already here: 1' in pv and 'Renew the library card' in pv and pg.inner_text('#impGo93') == 'Import 2', pv)
    pg.screenshot(path=O93 + '/v93d-import390.png')
    check('v93d: import sheet fits the phone', fits(pg))
    pg.click('[data-in93="later"]'); pg.click('#impGo93'); pg.wait_for_function('test93d.all().length===3')
    a = {x['t']: x for x in ev('test93d.all()')}
    check('v93d: imported into the chosen list with dates, notes and repeats', a['Renew the library card']['lane'] == 'later' and a['Renew the library card']['d'] == '2026-12-20' and a['Renew the library card']['note'] == 'Bring the old one' and a['Water the plant']['rep93'] == 'week', str(a))
    check('v93d: it says where they went', 'Imported 2 tasks → Tasks › Later' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    ev('test93d.undo()'); pg.wait_for_function('test93d.all().length===1')
    check('v93d: one Undo takes the whole import back', True)
    # paste
    ev('test93d.open()'); pg.wait_for_selector('#impT93')
    pg.fill('#impT93', '- [ ] Fix the shelf\n- [x] Done already\nCall the dentist 2026-12-18'); pg.wait_for_timeout(200)
    check('v93d: a pasted list works too', pg.inner_text('#impGo93') == 'Import 2' and '18' in pg.inner_text('#impP93'), pg.inner_text('#impP93'))
    pg.click('#impGo93'); pg.wait_for_function('test93d.all().length===3')
    check('v93d: pasted tasks go to Next by default', all(x['lane'] == 'next' for x in ev('test93d.all()')))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(True); ev = pg.evaluate
    hh = ev("helpHtml()")
    check('v93d: How it works has Automate and work together, with Task rules and Import', 'Automatyzacja i praca razem' in hh and 'data-hlp="rules"' in hh and 'data-hlp="import"' in hh)
    check('v93d: What is new has this release', '["2026-12-15", ["Rules, repeats and teamwork", "Reguły, powtarzanie i praca razem"]' in O93SRC[O93SRC.index('const NEWS=['):O93SRC.index('const NEWS=[')+60000])
    ev('test93d.open()'); pg.wait_for_selector('#impT93')
    tx = pg.inner_text('#flow76')
    check('v93d PL: import is in Polish', 'Importuj zadania' in tx and 'Albo wklej zadania' in tx and 'Wybierz plik' in tx, tx[:300])
    pg.screenshot(path=O93 + '/v93d-pl390.png')
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v93d CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace93d.py', 'exec'), {'__file__': str(p)})
