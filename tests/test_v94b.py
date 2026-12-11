# v94: ask your notes. A question in the notes search shows the passages that answer it (each opens its note);
# with AI on, one tap answers from those passages only, with numbered sources.
# Synthetic data only: made-up study notes; the AI is a stand-in that returns a fixed answer. Run: python tests/test_v94b.py
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test94b={
 setup(pl,ai){
  LANG=pl?'pl':'en';i18n();SY.on=false;
  for(const n of [...notes])put('notes',n.id,null);
  const add=(id,x,full)=>put('notes',id,{id,t:x,cat:'',pr:2,lv:0,at:new Date().toISOString(),...(full?{full:1}:{})});
  add('nA','Cell biology\nMitochondria make most of the cell’s ATP. They have two membranes, and the inner one folds into cristae.\nRibosomes build proteins.',1);
  add('nB','Physics test on Friday: bring a calculator. Chapters 3 and 4 only.');
  add('nC','Fotosynteza zachodzi w chloroplastach. Chlorofil pochłania światło czerwone i niebieskie.',1);
  window.__asked=[];
  SAM=ai?Object.assign(async(q)=>{window.__asked.push(q);return {text:'Mitochondria make most of the ATP [1]. The inner membrane folds into cristae [1].'}},{json:async()=>({})}):null;
  go('notes');renderNotes();
 },
 ready(){return notes.length===3},
 q(x){$('noteQ').value=x;$('noteQ').dispatchEvent(new Event('input'))},
 ps(x){return passages94(x).map(r=>[r.n.id,r.s])},
 asked(){return window.__asked||[]},
 open(){return sh.open?sh.dataset.note||'':''},
 close(){if(sh.open)sh.close()},
 fakeSR(text){window.webkitSpeechRecognition=window.SpeechRecognition=class{start(){setTimeout(()=>{this.onresult&&this.onresult({resultIndex:0,results:[Object.assign([{transcript:text}],{isFinal:true})]});this.onend&&this.onend()},60)}stop(){this.onend&&this.onend()}abort(){}};$('qMic94').hidden=!vOK94()},
 like(x){return items.filter(i=>new RegExp(x,'i').test(i.t||'')).length},
 noSR(){window.webkitSpeechRecognition=window.SpeechRecognition=undefined;$('qMic94').hidden=!vOK94()},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test94b-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
body = r"""
    O94 = _O
    def start(pl=False, ai=True, w=390, h=844, scheme='light'):
        pg = page(w, h, scheme=scheme, mobile=w < 600); pg.set_default_timeout(4000)
        pg.evaluate(f'test94b.setup({str(pl).lower()},{str(ai).lower()})'); pg.wait_for_function('test94b.ready()')
        return pg
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    pg = start(); ev = pg.evaluate
    r = ev("test94b.ps('What do mitochondria make?')")
    check('v94b: the best passage for a question comes first, from the right note', r and r[0][0] == 'nA' and 'ATP' in r[0][1], str(r))
    r = ev("test94b.ps('when is the physics test')")
    check('v94b: a question without a question mark works too', r and r[0][0] == 'nB', str(r))
    r = ev("test94b.ps('gdzie zachodzi fotosynteza')")
    check('v94b: Polish questions find Polish notes (word endings may differ)', r and r[0][0] == 'nC', str(r))
    check('v94b: words that are not in any note find nothing', ev("test94b.ps('volcano eruption lava')") == [])
    ev("test94b.q('mitochondria')"); pg.wait_for_timeout(150)
    check('v94b: a single search word stays a plain search (no answer box)', pg.locator('#ask94').count() == 0)
    ev("test94b.q('What do mitochondria make?')"); pg.wait_for_selector('#ask94')
    tx = pg.inner_text('#ask94')
    check('v94b: a question shows From your notes with the passages and their note', 'From your notes' in tx and 'ATP' in tx and 'Cell biology' in tx, tx[:300])
    check('v94b: the words from the question are marked in the passage', pg.locator('#ask94 mark').count() >= 1)
    check('v94b: one passage is counted in the singular', '1 passage' in tx and '1 passages' not in tx, tx[:200])
    check('v94b: nothing was sent to the AI before the tap', ev('test94b.asked().length') == 0)
    pg.screenshot(path=O94 + '/v94b-ask390.png')
    pg.click('#ans94'); pg.wait_for_selector('#ansT94 .cite94')
    q = ev('test94b.asked()[0]')
    check('v94b: the AI gets only the question and the numbered passages (with the sentences around them), and is told to cite them', 'What do mitochondria make?' in q and '[1]' in q and 'only these passages' in q and 'Physics test' not in q and 'two membranes' in q, q[:600])
    check('v94b: the answer shows with its sources as numbers you can tap', pg.locator('#ansT94 .cite94').count() == 2 and 'Mitochondria make most of the ATP' in pg.inner_text('#ansT94') and '[' not in pg.inner_text('#ansT94'), pg.inner_text('#ansT94'))
    pg.click('#ansT94 .cite94 >> nth=0'); pg.wait_for_function("test94b.open()==='nA'")
    check('v94b: tapping a source opens that note', ev('test94b.open()') == 'nA')
    ev('test94b.close()'); pg.wait_for_timeout(300)
    pg.click('#ask94 .src94 >> nth=0'); pg.wait_for_function("test94b.open()==='nA'")
    check('v94b: tapping a passage opens its note too', True)
    ev('test94b.close()'); pg.wait_for_timeout(300)
    check('v94b: the answer stays while the question stays', pg.locator('#ansT94 .cite94').count() == 2)
    check('v94b: fits the phone', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(ai=False); ev = pg.evaluate
    ev("test94b.q('When is the physics test?')"); pg.wait_for_selector('#ask94')
    check('v94b: without AI the passages still show, and it says what AI would add', pg.locator('#ans94').count() == 0 and 'With AI on' in pg.inner_text('#ask94') and 'calculator' in pg.inner_text('#ask94'))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True); ev = pg.evaluate
    ev("test94b.q('Gdzie zachodzi fotosynteza?')"); pg.wait_for_selector('#ask94')
    tx = pg.inner_text('#ask94')
    check('v94b PL: in Polish', 'Z twoich notatek' in tx and 'Odpowiedz z tych notatek' in tx and 'chloroplastach' in tx, tx[:300])
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(); ev = pg.evaluate
    ev("test94b.fakeSR('Call the dentist tomorrow 10 min; buy milk')")
    check('v94b voice: the add bar has a mic where this device can listen', pg.is_visible('#qMic94') and pg.get_attribute('#qMic94', 'aria-label') == 'Say tasks')
    pg.click('#qMic94'); pg.wait_for_selector('#rows76 input', timeout=5000)
    tx = pg.inner_text('#flow76')
    check('v94b voice: one tap opens Make tasks, listens, and lists what was said as separate tasks to check', 'dentist' in tx.lower() and 'milk' in tx.lower() and pg.locator('#rows76 input[type=checkbox]').count() >= 2, tx[:400])
    check('v94b voice: nothing is added before you confirm', ev("test94b.like('dentist|milk')") == 0)
    ev('test94b.close()'); pg.wait_for_timeout(300)
    ev("test94b.noSR()")
    check('v94b voice: no mic where the device cannot listen', not pg.is_visible('#qMic94'))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(w=1280, h=860, scheme='dark'); ev = pg.evaluate
    ev("test94b.q('What do mitochondria make?')"); pg.wait_for_selector('#ask94')
    pg.click('#ans94'); pg.wait_for_selector('#ansT94 .cite94'); pg.wait_for_timeout(200)
    pg.screenshot(path=O94 + '/v94b-ask1280-dark.png')
    check('v94b: on a PC the box spans the notes grid', ev("document.querySelector('#ask94').offsetWidth>=document.querySelector('#notes').offsetWidth-2"))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v94b CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace94b.py', 'exec'), {'__file__': str(p)})
