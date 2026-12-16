# v95: shared lists. The board: make a list, add tasks to it, invite by link (can edit / can view), stop a link, rename,
# delete; Tasks shows the list's chip and filter; guests' changes show in Activity and as a notice. The guest page
# (pages/share.html): no account, a name once, tick / add / comment, view-only, a stopped link, Polish.
# The cloud (share95_* in supabase/share95.sql) is a fake here, so no real data is touched. Run: python tests/test_v95g.py
from pathlib import Path as P
import os, json

o = P('tests/out'); o.mkdir(exist_ok=True, parents=True)
src = P('board.html').read_bytes().decode('utf-8')
p = P('tests/test_board.py').resolve()
z = p.read_text(encoding='utf-8-sig')
hook = r"""window.test95g={
 setup(pl){LANG=pl?'pl':'en';i18n();SY.on=false;go('board')},
 cloud(){window.__rpc=[];window.__links=[];canShare95=()=>true;
  syRpc=async(fn,a)=>{window.__rpc.push([fn,a]);if(fn==='share95_links')return window.__links;
   if(fn==='share95_make'){const id='k'+window.__links.length,tok='TOK'+id+'xxxxxxxxxxxxxxxxxxxxxxxx';window.__links=[{id,list:a.p_list,name:a.p_name,role:a.p_role,at:'2026-12-16T10:00:00Z',seen:null,stopped:null},...window.__links];return{token:tok,links:window.__links}}
   if(fn==='share95_stop'){window.__links=window.__links.map(x=>x.id===a.p_id?{...x,stopped:'2026-12-16T11:00:00Z'}:x);return window.__links}
   throw{code:'http'}}},
 lists(){return lists95()},
 item(t){const i=items.find(i=>i.t===t);return i?JSON.parse(JSON.stringify(i)):null},
 guest(t,g){const i=items.find(i=>i.t===t);put('items',i.id,{...i,gl95:[...(i.gl95||[]),g]})},
 guestAdd(t,g){put('items','gzz'+Math.random().toString(36).slice(2,6),{t,k:t,kind:'',cat:'home',ubGroup:'self',sub:'',lane:'next',sh95:lists95()[0].id,gl95:[g]})},
 notice(){notice95()},
 primeNotice(){ubWrite(bucket78('note95'),Date.now()-1000)},
};
"""
s2 = src.replace('let DAPP=null,MB=null', hook + 'let DAPP=null,MB=null', 1)
assert s2 != src
f = o / 'test95g-board.html'; f.write_bytes(s2.encode('utf-8'))
os.environ['BOARD'] = str(f.resolve())
SHARE = str(P('pages/share.html').resolve())
body = r"""
    O95 = _O
    def start(pl=False, w=390, h=844):
        pg = page(w, h, mobile=w < 600); pg.set_default_timeout(5000)
        pg.evaluate(f'test95g.setup({str(pl).lower()})'); pg.wait_for_timeout(200); return pg
    pg = start(); ev = pg.evaluate
    pg.wait_for_selector('[data-shl95]')
    check('v95g: Tasks has a Shared lists button', pg.locator('[data-shl95]').count() >= 1)
    pg.click('[data-shl95] >> nth=0'); pg.wait_for_selector('#nl95')
    check('v95g: without Cloud sync it says inviting needs it, but lists can still be made', 'turn on Cloud sync' in pg.inner_text('#flow76'))
    pg.fill('#nlI95', 'Groceries'); pg.click('#nl95 button'); pg.wait_for_selector('#lv95')
    L = ev('test95g.lists()')
    check('v95g: a new shared list is kept in the settings (synced) and opens', len(L) == 1 and L[0]['n'] == 'Groceries' and pg.inner_text('#flow76 .ch h2') == 'Groceries', str(L))
    pg.fill('#atI95', 'Buy milk'); pg.click('#at95 button'); pg.wait_for_timeout(200)
    pg.fill('#atI95', 'Bread'); pg.press('#atI95', 'Enter'); pg.wait_for_timeout(200)
    m = ev("test95g.item('Buy milk')")
    check('v95g: tasks added here are in the list (and in Tasks)', m and m['sh95'] == L[0]['id'] and ev("test95g.item('Bread')")['sh95'] == L[0]['id'] and pg.locator('#lv95 .tk95').count() == 2)
    pg.click('#lv95 [data-tk95] >> nth=0'); pg.wait_for_timeout(200)
    check('v95g: a tick here finishes the task', ev("test95g.item('Bread')")['lane'] == 'done' or ev("test95g.item('Buy milk')")['lane'] == 'done')
    pg.click('#lv95 [data-tk95][aria-pressed="true"]'); pg.wait_for_timeout(200)
    check('v95g: and a second tick takes it back', ev("test95g.item('Bread')")['lane'] != 'done' and ev("test95g.item('Buy milk')")['lane'] != 'done')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # with the cloud (fake)
    ev('test95g.cloud()'); pg.context.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg.click('[data-shl95] >> nth=0'); pg.wait_for_selector('[data-sl95]'); pg.click('[data-sl95]'); pg.wait_for_selector('[data-inv95="edit"]')
    pg.click('[data-inv95="edit"]'); pg.wait_for_selector('#nlU95')
    url = pg.input_value('#nlU95'); rpc = ev('window.__rpc')
    check('v95g: Invite · can edit makes a link for this list only, on the guest page', url.startswith('https://olsencollgardy-dotcom.github.io/urboard/share.html#t=TOK') and any(r[0] == 'share95_make' and r[1]['p_list'] == L[0]['id'] and r[1]['p_role'] == 'edit' for r in rpc), url)
    check('v95g: it is copied, and it says the link can\'t be shown again', ev('navigator.clipboard.readText()') == url and 'only a fingerprint' in pg.inner_text('#lv95'))
    check('v95g: the link shows with its role and that it isn\'t opened yet', pg.locator('#lv95 .lkr95').count() == 1 and 'Can edit' in pg.inner_text('#lv95 .lkr95') and 'not opened yet' in pg.inner_text('#lv95 .lkr95'))
    pg.click('[data-inv95="view"]'); pg.wait_for_timeout(300)
    check('v95g: Invite · can view makes a view link', pg.locator('#lv95 .lkr95').count() == 2 and 'Link that can view' in pg.inner_text('#lv95 .nl95'))
    pg.screenshot(path=O95 + '/v95g-list390.png')
    pg.click('#lv95 [data-stop95] >> nth=0'); pg.wait_for_timeout(300)
    check('v95g: Stop link stops it, and it leaves the list', pg.locator('#lv95 .lkr95').count() == 1 and any(r[0] == 'share95_stop' for r in ev('window.__rpc')) and 'doesn’t open' in pg.inner_text('#toast'))
    pg.click('#rn95'); pg.fill('.rn95', 'Shopping'); pg.press('.rn95', 'Enter'); pg.wait_for_timeout(200)
    check('v95g: Rename changes its name', ev('test95g.lists()')[0]['n'] == 'Shopping' and pg.inner_text('#flow76 .ch h2') == 'Shopping')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # Tasks: chip, filter, mark, editor
    check('v95g: Tasks has a chip for the list with its open tasks, and the rows show they are shared', pg.locator('[data-f93^="sh:"]').count() == 1 and pg.locator('.sh95b').count() >= 2)
    pg.click('[data-f93^="sh:"]'); pg.wait_for_timeout(250)
    check('v95g: the chip filters Tasks to that list', pg.get_attribute('[data-f93^="sh:"]', 'aria-pressed') == 'true')
    pg.click('[data-f93^="sh:"]'); pg.wait_for_timeout(200)
    # a guest's changes come back
    ev('test95g.primeNotice()')
    ev("test95g.guest('Buy milk',{by:'Ola',at:new Date().toISOString(),op:'done'})"); ev("test95g.guestAdd('Eggs',{by:'Ola',at:new Date().toISOString(),op:'add',x:'Eggs'})")
    ev("document.getElementById('toast').classList.remove('on')")  # a notice waits for the message on screen
    ev('test95g.notice()'); pg.wait_for_timeout(200)
    check('v95g: a guest\'s change shows as a notice with Show', 'Ola' in pg.inner_text('#toast') and pg.is_visible('#toast button'), pg.inner_text('#toast'))
    pg.click('[data-actv93]'); pg.wait_for_selector('.act93')
    tx = pg.inner_text('.act93')
    check('v95g: Activity lists what the guest did, marked as a guest', 'Ola (guest)' in tx and 'Ticked off' in tx and 'Added' in tx, tx[:300])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('[data-shl95] >> nth=0'); pg.wait_for_selector('[data-sl95]'); pg.click('[data-sl95]'); pg.wait_for_selector('#dl95')
    pg.click('#dl95'); pg.wait_for_timeout(300)
    check('v95g: Delete list keeps its tasks in Tasks, unshared, and stops its links', ev('test95g.lists()') == [] and ev("test95g.item('Bread')") and 'sh95' not in ev("test95g.item('Bread')") and all(x['stopped'] for x in ev('window.__links')))
    assert not pg.errs, pg.errs
    pg.close()
    pg = start(pl=True)
    check('v95g PL: in Polish', 'Wspólne listy' in pg.inner_text('[data-shl95] >> nth=0'))
    pg.close()

    # the guest page, with a fake cloud
    st = {'items': [{'id': 'a1', 't': 'Buy milk', 'done': False, 'd': None, 'at': None, 'min': None, 'star': False, 'who': 'Frank', 'cm': [{'by': 'Frank', 'g': False, 'at': '2026-12-16T09:00:00Z', 'x': 'Oat, please'}]},
                    {'id': 'a2', 't': 'Bread', 'done': True, 'd': None, 'at': None, 'min': None, 'star': False, 'who': None, 'cm': []}], 'calls': [], 'role': 'edit', 'gone': False}
    def fake(route):
        bd = json.loads(route.request.post_data or '{}'); fn = route.request.url.rsplit('/', 1)[-1]; st['calls'].append([fn, bd])
        if st['gone'] or len(bd.get('p_token', '')) < 20: return route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': False, 'why': 'gone'}))
        if fn == 'share95_do':
            if st['role'] != 'edit': return route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': False, 'why': 'view'}))
            op = bd['p_op']
            if op['op'] == 'add': st['items'].insert(0, {'id': 'g' + str(len(st['items'])), 't': op['t'], 'done': False, 'cm': []})
            for i in st['items']:
                if i['id'] == op.get('id'):
                    if op['op'] in ('done', 'undone'): i['done'] = op['op'] == 'done'
                    if op['op'] == 'note': i['cm'].append({'by': bd['p_name'], 'g': True, 'at': '2026-12-16T10:00:00Z', 'x': op['x']})
        r = {'ok': True, 'role': st['role'], 'until': None, 'list': {'id': 'l1', 'n': 'Groceries', 'col': 'blue'}, 'items': st['items'], 'now': '2026-12-16T10:00:00Z'}
        route.fulfill(status=200, content_type='application/json', body=json.dumps(r))
    gctx = b.new_context(viewport={'width': 390, 'height': 844}, locale='en-GB', is_mobile=True, has_touch=True)
    gp = gctx.new_page(); gerr = []; gp.on('pageerror', lambda e: gerr.append(str(e)))
    gp.route('https://uvevyzrievrevwnlbnws.supabase.co/rest/v1/rpc/*', fake)
    gp.goto('file:///' + SHARE.replace('\\', '/') + '#t=TOKk0xxxxxxxxxxxxxxxxxxxxxxxx'); gp.wait_for_selector('.task')
    check('guest page: it opens the list with its tasks, done ones apart', gp.inner_text('h1') == 'Groceries' and gp.locator('.card').count() == 2 and 'Buy milk' in gp.inner_text('.card >> nth=0'))
    check('guest page: an edit link asks for a name first; ticks wait for it', gp.is_visible('#whoI') and gp.locator('[data-ck][disabled]').count() == 2)
    gp.fill('#whoI', 'Ola'); gp.click('#whoB'); gp.wait_for_timeout(150)
    check('guest page: then it says hi and lets you add', 'Hi, Ola' in gp.inner_text('#sub') and gp.is_visible('#addI'))
    gp.click('.task >> nth=0 >> [data-ck]'); gp.wait_for_timeout(300)
    check('guest page: a tick goes to the cloud with the name', any(c[0] == 'share95_do' and c[1]['p_op'] == {'op': 'done', 'id': 'a1'} and c[1]['p_name'] == 'Ola' for c in st['calls']) and st['items'][0]['done'])
    gp.fill('#addI', 'Eggs'); gp.press('#addI', 'Enter'); gp.wait_for_timeout(300)
    check('guest page: adding a task shows it', 'Eggs' in gp.inner_text('#list'))
    gp.click('[data-id="a1"] [data-cm]'); gp.wait_for_selector('[data-id="a1"] [data-cf] input')
    check('guest page: comments open with who wrote them', 'Oat, please' in gp.inner_text('[data-id="a1"] .cms') and 'Frank' in gp.inner_text('[data-id="a1"] .cms'))
    gp.fill('[data-id="a1"] [data-cf] input', 'Got it'); gp.press('[data-id="a1"] [data-cf] input', 'Enter'); gp.wait_for_timeout(300)
    check('guest page: a comment is sent and shows as from a guest', 'Got it' in gp.inner_text('[data-id="a1"] .cms') and 'Ola (guest)' in gp.inner_text('[data-id="a1"] .cms'))
    gp.screenshot(path=O95 + '/v95g-guest390.png')
    check('guest page: it fits the phone', gp.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
    gp.click('#lang'); gp.wait_for_timeout(100)
    check('guest page PL: one tap switches to Polish', 'Do zrobienia' in gp.inner_text('#list') and 'Cześć, Ola' in gp.inner_text('#sub'))
    gp.click('#lang')
    st['role'] = 'view'; gp.reload(); gp.wait_for_selector('.task')
    check('guest page: a view link shows View only, no ticks or adding', 'View only' in gp.inner_text('#sub') and not gp.is_visible('#addI') and gp.locator('[data-ck]:not([disabled])').count() == 0)
    st['gone'] = True; gp.reload(); gp.wait_for_timeout(600)
    check('guest page: a stopped link says so and shows nothing', 'stopped or has expired' in gp.inner_text('#msg') and gp.locator('.task').count() == 0)
    gp.goto('file:///' + SHARE.replace('\\', '/') + '#t=short'); gp.wait_for_timeout(300)
    check('guest page: a cut-off link says to open the whole link', 'isn’t complete' in gp.inner_text('#msg'))
    check('guest page: no errors', not gerr, str(gerr))
    gctx.close()
    b.close()
assert not fails, fails
print('ALL v95g CHECKS PASSED')
"""
a = z[:z.index('    pg = page()')] + body
exec(compile(a, 'tests/out/trace95g.py', 'exec'), {'__file__': str(p), 'SHARE': SHARE, 'json': json})
