from pathlib import Path
import sys
p=Path('tests/test_board.py').resolve()
s=p.read_text(encoding="utf-8")
ls=s.splitlines(True)
a=s[:s.index('    pg = page()')]+"    import json as _j\n"+''.join(ls[1169:1226])+ls[2461]+r'''
    srv['wake_mode']='ok'
    srv['docs']['items|demo77']={'coll':'items','id':'demo77','data':{'t':'Write report about local recycling','lane':'now','n':4,'min':15},'updated_at':'2030-01-01T00:00:00.001+00:00'}
    srv['clk'][0]=2
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    ctx.route('https://**',lambda rt:rt.fulfill(status=404,body=''))
    ctx.route('https://*.supabase.co/**',sb_route)
    z=ctx.new_page();z.errs=[];z.on('pageerror',lambda e:z.errs.append(str(e)));z.set_default_timeout(12000)
    z.add_init_script(SIGNED)
    z.add_init_script("window.Capacitor={isNativePlatform:()=>true,PluginHeaders:[],nativePromise:()=>Promise.resolve({})}")
    z.goto(PAGE+'#board');z.wait_for_timeout(2600)
    print('startup',len(srv['docs']),z.errs[:1])
    z.click('[data-x="demo77"]');z.click('[data-work77="demo77"]');z.click('#ai77 summary')
    check('phone relay offered', 'Ask Claude in the cloud' in z.inner_text('#ai77'))
    z.click('#probe77');z.wait_for_timeout(300)
    check('probe only',_j.loads(srv['wake'].pop())=={'probe':True} and 'settings found' in z.inner_text('#service77'))
    z.fill('#out77','Two local collections');z.fill('#instruction77','Summarize')
    check('no queue on edit',not any(k.startswith('chat|') for k in srv['docs']))
    z.click('#ask77')
    for _ in range(24):
        z.wait_for_timeout(350)
        if any(k.startswith('chat|draft77') for k in srv['docs']) and srv.get('wake'):break
    jobs=[j for k,j in srv['docs'].items() if k.startswith('chat|draft77')]
    check('one explicit request',len(jobs)==1)
    print('debug',len(jobs),len(srv.get('wake',[])),z.errs[:1],z.inner_text('#aiState77')[:92]);job=jobs[0]
    check('sends thread id only to wake service',len(srv.get('wake',[]))==1 and _j.loads(srv['wake'][0])=={'thread':job['id']})
    check('isolated reply request',job['data']['turns'][0][2]=='wait' and 'Two local collections' in job['data']['turns'][0][0])
    z.wait_for_timeout(2800)
    check('can close', 'Cloud accepted' in z.inner_text('#aiState77'))
    z.locator('#aiState77').scroll_into_view_if_needed();z.wait_for_timeout(250);z.screenshot(path=_O+'/cloud78.png')
    z.click('#close76')
    job['data']['turns'][0]=[job['data']['turns'][0][0],'Better recycling report']
    job['updated_at']='2031-02-01T01:00:00.500+00:00'
    z.wait_for_timeout(1150);z.reload();z.wait_for_timeout(9900)
    check('no re-fire after reload',len(srv['wake'])==1)
    if not z.is_visible('[data-work77="demo77"]'):z.click('[data-x="demo77"]')
    z.click('[data-work77="demo77"]');z.wait_for_timeout(700)
    print('response status',z.inner_text('#aiState77')[:92])
    check('review after reopening',z.input_value('#suggest77')=='Better recycling report' and z.input_value('#out77')=='Two local collections')
    z.click('#use77');check('applying result only edits local draft',z.input_value('#out77')=='Better recycling report' and srv['docs']['items|demo77']['data']['lane']=='now')
    check('no page errors',not z.errs)
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
