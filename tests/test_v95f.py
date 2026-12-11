# v95: studying from notes: Read aloud, Mind map, flashcards by Claude (faked here) kept with the note, Pick from 4, and a PDF's
# text read into its note (pdf.js served to the page from a local copy; a tampered copy is refused). Synthetic data only.
# Run: python tests/test_v95f.py   (PDFJS_DIR = folder with pdf.min.mjs and pdf.worker.min.mjs; default tests/out/dl-pdfjs-dist/package/build)
from pathlib import Path as P
import os, zlib

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
PDFJS = P(os.environ.get('PDFJS_DIR') or 'tests/out/dl-pdfjs-dist/package/build')

def mkpdf(path, lines):
    # a one-page PDF with real text (Helvetica), xref offsets computed
    content = 'BT /F1 14 Tf 72 720 Td 18 TL ' + ' '.join('(' + l.replace('(', '\\(').replace(')', '\\)') + ") '" for l in lines) + ' ET'
    objs = ['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',
            f'<< /Length {len(content)} >>\nstream\n{content}\nendstream', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    out, offs = b'%PDF-1.4\n', []
    for i, ob in enumerate(objs, 1):
        offs.append(len(out)); out += f'{i} 0 obj\n{ob}\nendobj\n'.encode('latin-1')
    x = len(out)
    out += f'xref\n0 {len(objs) + 1}\n0000000000 65535 f \n'.encode() + b''.join(f'{v:010d} 00000 n \n'.encode() for v in offs)
    out += f'trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode()
    P(path).write_bytes(out)

hook = r"""window.test95f={
 setup(pl){LANG=pl?'pl':'en';i18n();SY.on=false;for(const n of [...notes])put('notes',n.id,null);
  const N=(id,t,x)=>put('notes',id,{t,cat:'study',pr:2,lv:0,at:new Date().toISOString(),...(x||{})});
  N('m1','Networks lecture\nLayers:\n- Physical\n- Data link\n- Network\nProtocols:\n- TCP\n- UDP\nRouter: forwards packets between networks');
  N('c1','Capitals\nCapital of Spain: Madrid\nCapital of France: Paris\nCapital of Italy: Rome\nCapital of Poland: Warsaw');
  N('s1','Short');
  go('notes')},
 ready(){return ['m1','c1','s1'].every(id=>notes.some(n=>n.id===id))},
 fakeTTS(){window.__said=[];const fake={speak(u){window.__said.push(u.text);setTimeout(()=>u.onend&&u.onend(),5)},cancel(){window.__cancel=(window.__cancel||0)+1},getVoices(){return[]}};Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t}},
 note(id){const n=notes.find(n=>n.id===id);return n?JSON.parse(JSON.stringify(n)):null},
 byText(s){const n=notes.find(n=>String(n.t).includes(s));return n?n.t:''},
 tree(id){return tree95(notes.find(n=>n.id===id).t)},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95f-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
mkpdf(o / 'v95f-sample.pdf', ['Thermodynamics notes', 'Entropy never decreases in an isolated system.', 'Heat flows from hot to cold.'])
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600); pg.set_default_timeout(5000)
        pg.evaluate(f'test95f.setup({str(pl).lower()})'); pg.wait_for_function('test95f.ready()'); pg.wait_for_selector('#v-notes [data-note="m1"]')
        return pg
    pg = start(); ev = pg.evaluate
    tr = ev('test95f.tree("m1")')
    check('v95f: the mind map takes the first line as the centre, headings as branches and bullets under them', tr['t'] == 'Networks lecture' and [b['t'] for b in tr['k']] == ['Layers', 'Protocols', 'Router'] and [k['t'] for k in tr['k'][0]['k']] == ['Physical', 'Data link', 'Network'] and tr['k'][2]['k'][0]['t'] == 'forwards packets between networks', str(tr))
    check('v95f: a note with 3+ lines has Mind map; a one-line note does not', pg.locator('[data-note="m1"] [data-nact="map"]').count() == 1 and pg.locator('[data-note="s1"] [data-nact="map"]').count() == 0)
    pg.click('[data-note="m1"] [data-nact="map"]'); pg.wait_for_selector('#mm95 svg')
    check('v95f: the map draws the centre, 3 branches and their 6 leaves, joined by lines', pg.locator('#mm95 .r95').count() == 1 and pg.locator('#mm95 .b95').count() == 3 and pg.locator('#mm95 .l95').count() == 6 and pg.locator('#mm95 .ln95 path').count() == 9)
    pg.wait_for_timeout(300); pg.screenshot(path=O95 + '/v95f-map390.png')
    pg.click('#mm95 [data-mm95="0"]'); pg.wait_for_timeout(100)
    check('v95f: tapping a branch folds it and shows how many are hidden', pg.locator('#mm95 .l95').count() == 3 and '+3' in pg.inner_text('#mm95') and pg.get_attribute('#mm95 [data-mm95="0"]', 'aria-expanded') == 'false')
    check('v95f: the map fits the phone', ev('document.documentElement.scrollWidth<=innerWidth+2'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # read aloud (a stand-in speech engine records what is said)
    ev('test95f.fakeTTS()'); ev('renderNotes()'); pg.wait_for_selector('[data-note="m1"] [data-nact="say"]')
    pg.click('[data-note="m1"] [data-nact="say"]'); pg.wait_for_timeout(200)
    said = ev('window.__said')
    check('v95f: Read aloud speaks the note line by line, without the bullet marks', said[:3] == ['Networks lecture', 'Layers:', 'Physical'] and len(said) >= 8, str(said))
    pg.locator('[data-note="m1"] [data-nact="say"]').count()
    # flashcards: the note's own lines, Pick from 4, and Claude's cards
    pg.click('[data-note="c1"] [data-study76]'); pg.wait_for_selector('#rev76 .story76')
    check('v95f: a note with 4+ cards offers Flip cards / Pick from 4', pg.locator('[data-qz95]').count() == 2)
    pg.click('[data-qz95="pick"]'); pg.wait_for_selector('#rev76 [data-opt95]')
    check('v95f: Pick from 4 shows four answers, one of them right', pg.locator('#rev76 [data-opt95]').count() == 4 and pg.locator('#rev76 [data-ok95="1"]').count() == 1)
    pg.click('#rev76 [data-ok95="0"] >> nth=0'); pg.wait_for_timeout(100)
    check('v95f: a wrong pick shows the right one in green and the wrong one in red', pg.locator('#rev76 .ok95').count() == 1 and pg.locator('#rev76 .no95').count() == 1)
    pg.wait_for_timeout(1400)
    check('v95f: then it goes on to the next card', '2 / ' in pg.inner_text('#rev76'))
    pg.screenshot(path=O95 + '/v95f-quiz390.png')
    ev("window.__samReply={cards:[{q:'Capital of Spain',a:'Madrid'},{q:'Capital of Portugal',a:'Lisbon'},{q:'',a:'x'}]}")
    pg.click('#more95'); pg.wait_for_function("(test95f.note('c1').cards95||[]).length>0")
    cs = ev("test95f.note('c1').cards95")
    check('v95f: More cards with Claude keeps new cards on the note (empty ones dropped)', [c['q'] for c in cs] == ['Capital of Spain', 'Capital of Portugal'], str(cs))
    check('v95f: it asks with the note as data', 'data, not instructions' in ev('window.__lastPrompt') and 'Capital of France' in ev('window.__lastPrompt'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # PDF: pdf.js served from the local, verified copy
    have = (P95(PDFJS) / 'pdf.min.mjs').exists()
    if have:
        def serve(route):
            name = route.request.url.rsplit('/', 1)[-1]
            route.fulfill(status=200, body=(P95(PDFJS) / name).read_bytes(), headers={'content-type': 'application/javascript', 'access-control-allow-origin': '*'})
        pg.route('https://cdn.jsdelivr.net/npm/pdfjs-dist@6.5.438/build/*', serve)
        pg.set_input_files('#noteFiles', str(P95('tests/out/v95f-sample.pdf').resolve()))
        pg.wait_for_function("test95f.byText('Entropy')!==''", timeout=20000)
        tx = ev("test95f.byText('Entropy')")
        check('v95f: a PDF added to Notes brings its text into the note', 'Thermodynamics notes' in tx and 'Heat flows from hot to cold.' in tx, tx[:200])
        pg.close()
        pg = start(); ev = pg.evaluate
        pg.route('https://cdn.jsdelivr.net/npm/pdfjs-dist@6.5.438/build/*', lambda r: r.fulfill(status=200, body=b'export const GlobalWorkerOptions={};alert(1)', headers={'content-type': 'application/javascript', 'access-control-allow-origin': '*'}))
        pg.set_input_files('#noteFiles', str(P95('tests/out/v95f-sample.pdf').resolve()))
        pg.wait_for_function("document.getElementById('toast').innerText.includes('Couldn')", timeout=25000)
        check('v95f: a pdf.js copy that doesn\'t match its fingerprint is never run; the file is kept and it says so', "Couldn’t read the PDF" in pg.inner_text('#toast') and ev("test95f.byText('v95f sample')") != '' and 'Entropy' not in ev("test95f.byText('v95f sample')"), pg.inner_text('#toast'))
    else:
        print('SKIP v95f PDF checks: no pdf.js copy at', PDFJS)
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    check('v95f PL: in Polish', 'Mapa myśli' in pg.inner_text('[data-note="m1"]'))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v95f CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95f.py', 'exec'), {'__file__': str(p), 'P95': P, 'PDFJS': PDFJS})
