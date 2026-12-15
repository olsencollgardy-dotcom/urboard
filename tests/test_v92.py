# v92: email draft -> "I sent it" -> tracked follow-up. Synthetic data only, nothing is sent (window.open is stubbed).
# Run from the repository root: python tests/test_v92.py  (needs Playwright for Python and Node on PATH, like tests/test_board.py)
from pathlib import Path as P
import os

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
src = P('board.html').read_text(encoding='utf-8')
hook = r"""window.test92={
 setup(pl){
  LANG=pl?'pl':'en';i18n();SY.on=false;window.__opened=0;window.__url='';
  window.open=(...a)=>{window.__opened++;window.__url=String(a[0]||'');return null};
  const td=iso(T()),tm=iso(plus(T(),1));
  put('items','m92',{id:'m92',t:pl?'Napisz do anna@example.com w sprawie faktury':'Email anna@example.com about the invoice',k:'Invoice',lane:'next',n:92,kind:'',d:td,min:15,step:'',note:'',since:'',done:''});
  put('plan',td,{date:td,hours:6,blocks:[{id:'bm',kind:'task',ref:'m92',t:'Invoice',min:15,at:'14:00'}]});
  put('plan',tm,{date:tm,hours:6,blocks:[{id:'bm2',kind:'task',ref:'m92',t:'Invoice',min:15,at:'09:00'}]});
  ubWrite(docKey77('m92'),null);
 },
 ready(){const i=byId('m92');return !!i&&!!plans[iso(plus(T(),1))]},
 open(){open77(byId('m92'))},close(){if(sh.open)sh.close()},
 it(){return byId('m92')||null},count(){return items.filter(i=>i.id==='m92').length},
 blocks(n){return (plans[iso(plus(T(),n||0))]?.blocks||[]).filter(b=>b.ref==='m92').map(b=>b.id+':'+(b.done?1:0))},
 doc(){return ubRead(docKey77('m92'))},
 key(){return key92('m92')},
 confirm(c,fu,base){return confirm92(byId('m92'),c,fu,'Invoice','',base)},
 syncOff(c,base){SY.on=true;const at=SY.at;SY.at=0;const r=confirm92(byId('m92'),c,'',  'Invoice','',base);SY.on=false;SY.at=at;return r},
 remote(ch){put('items','m92',{...byId('m92'),...ch})},
 rem(){S.rem={...(S.rem&&typeof S.rem==='object'?S.rem:{}),on:true,morning:'08:00'};const keep=items;items=items.filter(i=>i.id==='m92');try{return remPlan(Date.now()).map(x=>x.title+' '+x.body).join(' | ')}finally{items=keep}},
 row(){F='';go('board');renderBoard()},
 day(n){return iso(plus(T(),n||0))},
 mail(id,d){put('mail',id,{id,why:'',imp:2,url:'https://mail.google.com/mail/u/0/#inbox/'+id,...d})},nmail(){return mails.length},
 now(calm){S.dayp=iso(T());S.backd='';ubWrite(bucket78('simple80'),!!calm);if(sh.open)sh.close();go('today');TMODE='now';renderToday();const e=document.querySelector('#nowv [data-fu92]');return e?e.textContent.trim():''},
 fmt(n){return fmt(iso(plus(T(),n||0)))},
};
"""
assert 'let DAPP=null,MB=null' in src
src = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
f = o / 'test92-board.html'; f.write_text(src, encoding='utf8')
os.environ['BOARD'] = str(f.resolve())

body = r"""
    O92 = _O
    def fits(pg):
        return pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2') and pg.locator('#flow76').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600)
        pg.set_default_timeout(4000)
        pg.evaluate(f'test92.setup({str(pl).lower()})')
        pg.wait_for_function('test92.ready()')
        return pg
    def txt(pg, sel):
        return pg.locator(sel).inner_text() if pg.locator(sel).count() else ''

    # ---- EN, phone
    pg = start()
    ev = pg.evaluate
    ev('test92.open()'); pg.wait_for_selector('#gmail77')
    check('v92: the email draft opens with no follow-up prompt yet', txt(pg, '#s92box').strip() == '' and ev('test92.it().lane') == 'next')
    pg.click('#gmail77'); pg.wait_for_selector('#yes92')
    url = ev('window.__url')
    check('v92: Open in Gmail opens compose (stubbed, nothing sent)', ev('window.__opened') == 1 and 'mail.google.com' in url and 'view=cm' in url, url[:80])
    it = ev('test92.it()')
    check('v92: opening compose alone changes nothing on the task', it['lane'] == 'next' and 'sent92' not in it and it['d'] == ev('test92.day(0)') and ev('test92.blocks(0)') == ['bm:0'], str(it))
    tok = ev('test92.doc().cmp92.id')
    pg.click('#gmail77'); pg.wait_for_timeout(100)
    check('v92: opening compose twice keeps one pending confirmation', ev('test92.doc().cmp92.id') == tok and pg.locator('#yes92').count() == 1)
    pg.screenshot(path=O92 + '/v92-ask390.png')
    check('v92: prompt fits the phone', fits(pg))
    # cancelled compose
    pg.click('#no92'); pg.wait_for_timeout(100)
    check('v92: cancelled compose (Not yet) clears the prompt and keeps the task', pg.locator('#yes92').count() == 0 and not ev('test92.doc().cmp92') and ev('test92.it().lane') == 'next' and 'sent92' not in ev('test92.it()'))
    ev('test92.close()'); ev('test92.open()'); pg.wait_for_selector('#gmail77')
    check('v92: reopening after a cancelled compose asks nothing, and no follow-up reminder', pg.locator('#yes92').count() == 0 and 'Follow up:' not in ev('test92.rem()'), ev('test92.rem()'))
    # compose left open, sheet closed and reopened: still asks, still unchanged
    pg.click('#gmail77'); pg.wait_for_selector('#yes92')
    tok = ev('test92.doc().cmp92.id')
    ev('test92.close()'); ev('test92.open()'); pg.wait_for_selector('#yes92')
    check('v92: reopening while a compose is unconfirmed asks again and changes nothing', ev('test92.it().lane') == 'next')
    # picker
    pg.click('#yes92'); pg.wait_for_selector('#ok92')
    pick = txt(pg, '.pick92')
    check('v92: I sent it offers a follow-up day (In 2 days chosen)', 'In 2 days' in pick and pg.locator('[data-d92="2"]').get_attribute('aria-pressed') == 'true' and pg.input_value('#day92') == ev('test92.day(2)'), pick)
    check("v92: the plan change is shown before confirming", 'Marks today’s block done' in pick and 'Removes it from' in pick, pick)
    pg.screenshot(path=O92 + '/v92-pick390.png')
    check('v92: day picker fits the phone', fits(pg))
    # stale sync: the task changes elsewhere while the picker is open
    base = ev('test92.key()')
    ev("test92.remote({d:test92.day(3)})"); pg.wait_for_function("test92.it().d===test92.day(3)")
    pg.click('#ok92'); pg.wait_for_timeout(150)
    check('v92: a change that synced in meanwhile is refused, nothing written', 'Task changed' in txt(pg, '#msg92') and ev('test92.it().lane') == 'next' and 'sent92' not in ev('test92.it()'), txt(pg, '#msg92'))
    r = ev(f"test92.syncOff('{tok}', test92.key())")
    check('v92: while sync is not ready, confirming is refused', r.get('err') == 'sync' and ev('test92.it().lane') == 'next', str(r))
    r = ev(f"test92.confirm('{tok}', test92.day(-1), test92.key())")
    check('v92: a past follow-up day is refused', r.get('err') == 'day' and ev('test92.it().lane') == 'next', str(r))
    pg.click('#back92'); pg.click('#yes92'); pg.wait_for_selector('#day92')
    pg.fill('#day92', ev('test92.day(1)'))
    pg.click('[data-d92="0"]'); pg.click('[data-d92="2"]')
    check('v92: switching choices keeps the picker consistent', pg.input_value('#day92') == ev('test92.day(2)'))
    pg.fill('#day92', ev('test92.day(1)'))
    pg.click('#ok92')
    pg.wait_for_function("test92.it().lane==='wait'")
    it = ev('test92.it()')
    tm = ev('test92.day(1)')
    check('v92: I sent it → Waiting with the chosen follow-up day', it['follow90'] == tm and it['d'] == tm and it['await90'] == 'anna@example.com' and it['sent92']['c'] == tok and it['sent92']['n'] == 1, str(it))
    pg.wait_for_function("test92.blocks(1).length===0")
    check("v92: today's block is marked done, tomorrow's is removed (in the same undo step)", ev('test92.blocks(0)') == ['bm:1'] and ev('test92.blocks(1)') == [])
    pg.wait_for_selector('.sent92')
    st = txt(pg, '#s92box')
    check('v92: the next action is shown (follow up tomorrow if no reply)', 'Next: follow up tomorrow if no reply.' in st and 'Reply received' in st and pg.locator('#yes92').count() == 0, st)
    check('v92: the toast says what happened', 'Sent. Follow up tomorrow' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    rm = ev('test92.rem()')
    check("v92: the morning reminder reuses Waiting's follow-up", 'Follow up:' in rm and 'Invoice' in rm, rm[:200])
    # duplicates: repeat confirmation and reopen
    r = ev(f"test92.confirm('{tok}', test92.day(2), test92.key())")
    check('v92: confirming the same compose again adds nothing', r.get('err') == 'dup' and ev('test92.it().sent92.n') == 1 and ev('test92.it().follow90') == tm, str(r))
    ev('test92.close()'); ev('test92.open()'); pg.wait_for_selector('.sent92')
    check('v92: reopening shows the follow-up, never a second I sent it', pg.locator('#yes92').count() == 0 and pg.locator('.sent92').count() == 1)
    pg.screenshot(path=O92 + '/v92-status390.png')
    # undo tracking
    pg.click('#s92box [data-s92="undo"]')
    pg.wait_for_function("test92.it().lane==='next'")
    it = ev('test92.it()')
    pg.wait_for_function("test92.blocks(1).length===1")
    check('v92: Undo tracking restores the task, date and plan', it['d'] == ev('test92.day(3)') and 'sent92' not in it and not it.get('follow90') and ev('test92.blocks(0)') == ['bm:0'] and ev('test92.blocks(1)') == ['bm2:0'], str(it))
    check('v92: after undo the unconfirmed compose can be confirmed again', pg.locator('#yes92').count() == 1)
    # confirm again, then stale undo is refused
    pg.click('#yes92'); pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='wait'")
    d2 = ev('test92.day(2)')
    check('v92: default follow-up is in 2 days', ev('test92.it().follow90') == d2)
    ev("test92.remote({follow90:test92.day(5),d:test92.day(5)})"); pg.wait_for_function("test92.it().follow90===test92.day(5)")
    pg.click('#s92box [data-s92="undo"]'); pg.wait_for_timeout(200)
    check('v92: undo after a later change is refused (no overwrite)', ev('test92.it().lane') == 'wait' and ev('test92.it().follow90') == ev('test92.day(5)') and 'overwrite' in pg.inner_text('#toast'), pg.inner_text('#toast'))
    # follow-up day reached → write follow-up → second round
    ev("test92.remote({follow90:test92.day(0),d:test92.day(0)})"); pg.wait_for_function("test92.it().follow90===test92.day(0)")
    ev('test92.close()'); ev('test92.open()'); pg.wait_for_selector('#s92box [data-s92="write"]')
    check('v92: on the follow-up day it says so and offers a follow-up draft', 'No reply yet? Follow up today.' in txt(pg, '#s92box'))
    pg.click('#s92box [data-s92="write"]'); pg.wait_for_timeout(100)
    check('v92: Write follow-up fills a ready draft to review', pg.input_value('#subject77').startswith('Follow-up: ') and 'following up' in pg.input_value('#out77') and ev('window.__opened') == 3)
    pg.click('#gmail77'); pg.wait_for_selector('#yes92')
    tok2 = ev('test92.doc().cmp92.id')
    check('v92: a new compose gets a new confirmation', tok2 != tok and ev('test92.it().sent92.n') == 1)
    pg.click('#yes92'); pg.click('[data-d92="7"]'); pg.click('#ok92')
    pg.wait_for_function("test92.it().sent92.n===2")
    check('v92: the second round updates the same task, no duplicate task', ev('test92.it().follow90') == ev('test92.day(7)') and ev('test92.count()') == 1)
    # reply received from the task row
    ev('test92.close()'); ev('test92.row()'); pg.wait_for_selector('#wait [data-x="m92"]', state='attached')
    pg.locator('#wait [data-x="m92"]').scroll_into_view_if_needed(); pg.click('#wait [data-x="m92"]')
    pg.wait_for_selector('.det .sent92')
    check('v92: the Waiting row shows the next step and Reply received', 'Reply received' in txt(pg, '.det .sent92'), txt(pg, '.det .sent92'))
    pg.click('.det .sent92 [data-s92="reply"]')
    pg.wait_for_function("test92.it().lane==='done'")
    check('v92: Reply received finishes the task and records it', bool(ev('test92.it().sent92.r')) and ev('test92.it().sent92.n') == 2)
    pg.click('#toast button'); pg.wait_for_function("test92.it().lane==='wait'")
    check('v92: Reply received can be undone from the toast', ev('test92.it().follow90') == ev('test92.day(7)'))
    assert not pg.errs, pg.errs
    pg.close()

    # ---- Copy instead of Gmail (another mail app): the same confirmation
    pg = start(); ev = pg.evaluate
    ev("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async s=>{window.__clip=s}}})")
    ev('test92.open()'); pg.click('#copy77'); pg.wait_for_selector('#yes92')
    a = txt(pg, '.ask92')
    check('v92: Copy (for another mail app) asks the same question, nothing changed', 'Copied. Did you send it?' in a and ev('test92.it().lane') == 'next' and ev('window.__opened') == 0 and 'Hello' in ev('window.__clip'), a)
    pg.click('#copy77'); pg.wait_for_timeout(100)
    tc = ev('test92.doc().cmp92.id')
    pg.click('#gmail77'); pg.wait_for_timeout(100)
    check('v92: Copy then Gmail is still one pending confirmation', ev('test92.doc().cmp92.id') == tc and pg.locator('#yes92').count() == 1)
    pg.click('#yes92'); pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='wait'")
    check('v92: confirmed after Copy → Waiting', ev('test92.it().sent92.c') == tc)
    assert not pg.errs, pg.errs
    pg.close()

    # ---- No follow-up path, desktop
    pg = start(False, 1180, 900); ev = pg.evaluate
    ev('test92.open()'); pg.click('#gmail77'); pg.click('#yes92'); pg.click('[data-d92="0"]')
    check('v92: No follow-up turns the button into Mark done', txt(pg, '#ok92') == 'Mark done' and pg.locator('#day92').count() == 0)
    pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='done'")
    check('v92: No follow-up → task done, nothing waiting', ev('test92.it().sent92.fu') == '' and not ev('test92.it().follow90'))
    pg.click('#s92box [data-s92="undo"]'); pg.wait_for_function("test92.it().lane==='next'")
    check('v92: undo after No follow-up', 'sent92' not in ev('test92.it()'))
    pg.screenshot(path=O92 + '/v92-desk1180.png')
    check('v92: fits the desktop', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()

    # ---- Now: a due follow-up is one prompt, in full and calm Now
    pg = start(); ev = pg.evaluate
    ev('test92.open()'); pg.click('#gmail77'); pg.click('#yes92'); pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='wait'")
    check('v92 Now: no follow-up prompt before its day', ev('test92.now(false)') == '' and ev('test92.now(true)') == '')
    ev("test92.remote({follow90:test92.day(0),d:test92.day(0)})"); pg.wait_for_function("test92.it().follow90===test92.day(0)")
    n1 = ev('test92.now(false)')
    check('v92 Now: on the day, Now shows one Follow up prompt', n1.startswith('Follow up: Invoice') and 'one tap away' in n1 and pg.locator('#nowv [data-fu92]').count() == 1, n1)
    opened = ev('window.__opened')
    pg.click('#nowv [data-fu92]'); pg.wait_for_selector('#subject77')
    try: pg.wait_for_function("(document.getElementById('subject77')?.value||'').startsWith('Follow-up: ')", timeout=3000)
    except Exception: pass
    check('v92 Now: tapping it opens the follow-up draft to review, nothing sent or changed', pg.input_value('#subject77').startswith('Follow-up: ') and 'following up' in pg.input_value('#out77') and ev('window.__opened') == opened and ev('test92.it().lane') == 'wait', str([pg.input_value('#subject77'), pg.input_value('#out77')[:80], ev('window.__opened'), opened, ev('test92.it().lane')]))
    n2 = ev('test92.now(true)')
    check('v92 Now: calm Now (PC and phone default) shows it as one visible button', n2 == 'Follow up: Invoice' and pg.locator('#nowv [data-fu92]').is_visible(), n2)
    pg.screenshot(path=O92 + '/v92-now390.png')
    ev('test92.now(false)'); pg.click('#nowv [data-fux92]')
    pg.wait_for_function("test92.now(false)===''")
    check('v92 Now: Hide for today hides it in both views', ev('test92.now(true)') == '')
    ev('test92.row()'); pg.wait_for_selector('#wait [data-x="m92"]', state='attached')
    pg.locator('#wait [data-x="m92"]').scroll_into_view_if_needed(); pg.click('#wait [data-x="m92"]')
    pg.wait_for_selector('.det .sent92 [data-s92="open"]'); pg.click('.det .sent92 [data-s92="open"]'); pg.wait_for_selector('#subject77')
    pg.wait_for_function("document.querySelector('#subject77').value.startsWith('Follow-up: ')")
    check('v92: Write follow-up in the Waiting row opens the ready follow-up draft', 'following up' in pg.input_value('#out77') and ev('test92.it().lane') == 'wait')
    assert not pg.errs, pg.errs
    pg.close()

    # ---- A reply in the board's mail list (from Claude's Gmail check) is suggested, never applied by itself
    pg = start(); ev = pg.evaluate
    ev('test92.open()'); pg.click('#gmail77'); pg.click('#yes92'); pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='wait'")
    old = "new Date(Date.parse(test92.it().sent92.at)-60000).toISOString()"
    new = "new Date(Date.parse(test92.it().sent92.at)+60000).toISOString()"
    ev(f"test92.mail('g0',{{subj:'Re: The invoice',from:'Anna Example',at:{old}}})")
    ev(f"test92.mail('g1',{{subj:'Weekly newsletter',from:'Shop',at:{new}}})")
    ev(f"test92.mail('g2',{{subj:'Re: The invoice',from:'Anna Example',at:{new},done:true}})")
    pg.wait_for_function('test92.nmail()>=3')
    check('v92 reply: older, unrelated or done mail is not taken as a reply', ev('test92.now(false)') == '' and ev('test92.it().lane') == 'wait')
    ev(f"test92.mail('g3',{{subj:'RE: The invoice',from:'Anna Example',at:{new}}})")
    pg.wait_for_function('test92.nmail()>=4')
    n = ev('test92.now(false)')
    check('v92 reply: a matching reply shows in Now as one question', n.startswith('Reply from Anna Example?') and 'RE: The invoice' in n and ev('test92.it().lane') == 'wait', n)
    pg.click('#nowv [data-fu92]'); pg.wait_for_selector('.sent92')
    st = txt(pg, '#s92box')
    check('v92 reply: the email shows it with Reply received and a Gmail link, no follow-up draft', 'Looks like a reply: RE: The invoice' in st and pg.locator('#s92box a[href^="https://mail.google.com/"]').count() == 1 and pg.locator('#s92box [data-s92="write"]').count() == 0 and not pg.input_value('#subject77').startswith('Follow-up'), st)
    pg.click('#s92box [data-s92="reply"]'); pg.wait_for_function("test92.it().lane==='done'")
    check('v92 reply: one tap confirms it', bool(ev('test92.it().sent92.r')) and ev('test92.now(false)') == '')
    ev("test92.setup(false)"); pg.wait_for_function('test92.ready()')
    ev("test92.remote({t:'Email bob.stone@example.com about the lease'})"); pg.wait_for_function("test92.it().t.includes('bob')")
    ev('test92.open()'); pg.click('#gmail77'); pg.click('#yes92'); pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='wait'")
    ev(f"test92.mail('g4',{{subj:'Quick question',from:'Bob Stone',at:{new}}})")
    pg.wait_for_function("test92.now(false).startsWith('Reply from Bob Stone?')")
    check('v92 reply: matched by the sender name from the address too', True)
    ev(f"test92.mail('g4',{{subj:'Quick question',from:'Bob Stone',at:{new},done:true}})")
    pg.wait_for_function("test92.now(false)===''")
    ev(f"test92.mail('g5',{{subj:'Hi',from:'B.',addr:'Bob.Stone@example.com',at:{new}}})")
    pg.wait_for_function("test92.now(false).startsWith('Reply from B.?')")
    check('v92 reply: matched by the sender address when Claude records it', True)
    assert not pg.errs, pg.errs
    pg.close()

    # ---- PL
    pg = start(True); ev = pg.evaluate
    ev('test92.open()'); pg.click('#gmail77'); pg.wait_for_selector('#yes92')
    a = txt(pg, '.ask92')
    check('v92 PL: prompt in Polish', 'Wiadomość wysłana?' in a and 'Wysłane' in a and 'Jeszcze nie' in a, a)
    pg.click('#yes92'); pg.wait_for_selector('#ok92')
    k = txt(pg, '.pick92')
    check('v92 PL: picker in Polish', 'Za 2 dni' in k and 'Śledź odpowiedź' in k and 'Oznacza dzisiejszy blok jako zrobiony' in k, k)
    pg.click('#ok92'); pg.wait_for_function("test92.it().lane==='wait'")
    pg.wait_for_selector('.sent92')
    s = txt(pg, '#s92box')
    check('v92 PL: next step in Polish', 'Dalej: przypomnij się' in s and 'Jest odpowiedź' in s and 'Cofnij śledzenie' in s, s)
    pg.screenshot(path=O92 + '/v92-pl390.png')
    check('v92 PL: fits the phone', fits(pg))
    assert not pg.errs, pg.errs
    pg.close()
    b.close()
assert not fails, fails
print('ALL v92 CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace92.py', 'exec'), {'__file__': str(p)})
