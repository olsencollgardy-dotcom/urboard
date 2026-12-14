from pathlib import Path
import sys
p=Path(__file__).resolve().with_name('test_board.py')
s=p.read_text(encoding="utf-8")
ls=s.splitlines(True)
a=s[:s.index('    pg = page()')]+"    import json as _j\n"+''.join(ls[1169:1226])+ls[2461]+r'''
    srv['wake_mode']='ok'
    srv['docs']['items|demo77']={'coll':'items','id':'demo77','data':{'t':'Write report about local recycling','note':'Three schools joined; Results in April','lane':'now','n':4,'min':15},'updated_at':'2030-01-01T00:00:00.001+00:00'}
    srv['docs']['chat|c00000001']={'coll':'chat','id':'c00000001','data':{'title':'Old','at':'2025-01-01T10:00:00.000Z','turns':[['old','','wait']]*18},'updated_at':'2030-01-01T00:00:00.002+00:00'}
    srv['clk'][0]=2
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    ctx.route('https://**',lambda rt:rt.fulfill(status=404,body=''))
    ctx.route('https://*.supabase.co/**',sb_route)
    z=ctx.new_page();z.errs=[];z.on('pageerror',lambda e:z.errs.append(str(e)));z.set_default_timeout(12000)
    z.add_init_script(SIGNED)
    z.add_init_script("window.Capacitor={isNativePlatform:()=>true,PluginHeaders:[{name:'SpeechRecognition'},{name:'BoardWidgets',methods:[{name:'shareDraft'}]}],nativeCallback:()=>1,addListener:()=>{},nativePromise:async(p,m,x)=>{if(p==='BoardWidgets'&&m==='shareDraft')window.sent80=x.text;if(m==='requestPermissions')return {speechRecognition:'granted'};if(m==='start')return {matches:['What next?']};return {actions:[]}}}")
    z.goto(PAGE+'#today');z.wait_for_timeout(3300)
    z.evaluate("""() => {
      const now=new Date(), dt=new Date(now-now.getTimezoneOffset()*60000).toISOString().slice(0,10)
      put('plan',dt,{date:dt,hours:4,blocks:[{id:'xx',ref:'demo77',min:15,kind:'task',done:false,win:'any',mit:true}]});
    }""")
    z.click('#viewB');z.click('#setD [data-set="astWho"][data-v="bit"]');z.keyboard.press('Escape')
    z.wait_for_timeout(800)
    def tap():z.click('#abody',position={'x':40,'y':12});z.wait_for_timeout(650)
    def action(a):z.click('[data-do82="'+a+'"]')
    def room():return z.evaluate("""()=>['#abub','#abq','#mic82','#abf button[type=submit]'].every(s=>{let b=document.querySelector(s).getBoundingClientRect();return b.width>0&&b.top>=-1&&b.right<=innerWidth+1&&b.left>=-1&&b.bottom<=innerHeight+1})""")
    def wakes():return [v for v in map(_j.loads,srv.get('wake',[])) if 'thread' in v]
    def shot(name):
        if _os.environ.get('PREVIEW82'):z.screenshot(path=str(Path(_os.environ['PREVIEW82'])/(name+'.png')))
    tap();check('82 mobile fit',room());shot('idle82')
    z.click('#mic82');z.wait_for_timeout(400)
    check('82 dictates for review only',z.input_value('#abq')=='What next?' and not wakes())
    z.press('#abq','Enter')
    check('82 relevant suggestion','recycling' in z.inner_text('#panel82') and room())
    action('split')
    check('82 three small steps',z.locator('#panel82 li').count()==3 and room())
    action('back');action('plan');shot('plan82')
    check('82 time budget','min' in z.inner_text('#panel82') and room())
    action('save');z.wait_for_timeout(300)
    for _ in range(25):
        if any(k.startswith('notes|') for k in srv['docs']):break
        z.wait_for_timeout(200)
    check('82 explicit note',any('recycling' in str(v) for k,v in srv['docs'].items() if k.startswith('notes|')))
    action('back');action('draft')
    check('82 draft stays local',not wakes() and 'schools' in z.inner_text('#abt') and room())
    action('back')
    for w,h in [(320,568),(390,410),(1280,800),(390,844)]:
        z.set_viewport_size({'width':w,'height':h});z.wait_for_timeout(550)
        check('82 fit '+str((w,h)),room())
    z.fill('#abq','Explain a low waste habit');z.press('#abq','Enter')
    for _ in range(50):
        if wakes():break
        z.wait_for_timeout(300)
    check('82 single wake',len(wakes())==1 and z.is_disabled('#abq'))
    tid=wakes()[0]['thread'];doc=srv['docs']['chat|'+tid]
    check('82 clean context','Explain a low waste habit' in doc['data']['turns'][0][0] and 'schools' not in str(doc) and tid!='c00000001')
    z.click('#abx')
    def reply(d,s,clock):
        d['data']['turns'][0]=[d['data']['turns'][0][0],s]
        d.update(dev='urboard-android81',updated_at='2030-01-01T00:00:%02d.456+00:00'%clock)
        z.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    reply(doc,'Carry a refillable bottle today.',43)
    z.wait_for_function("document.querySelector('#abt').innerText.includes('refillable')",timeout=24000)
    tap();shot('chat82')
    check('82 answer inside bubble',z.is_enabled('#abq') and 'refillable' in z.inner_text('#abt') and room())
    z.fill('#abq','One more idea');z.press('#abq','Enter')
    for _ in range(55):
        if len(wakes())==2:break
        z.wait_for_timeout(300)
    nxt=wakes()[-1]['thread']
    check('82 isolated follow-up',len(wakes())==2 and nxt!=tid and 'refillable' in str(srv['docs']['chat|'+nxt]))
    reply(srv['docs']['chat|'+nxt],'<b>second</b>',48)
    z.wait_for_function("document.querySelector('#abt').innerText.includes('second')",timeout=24000)
    check('82 replies are plain text',not z.locator('#abt b').count())
    action('new')
    srv['wake_mode']='off'
    z.fill('#abq','Only test the retry');z.press('#abq','Enter')
    z.wait_for_selector('[data-do82="retry"]',timeout=20000)
    failed=wakes()[-1]['thread']
    check('82 new chat resets context','refillable' not in str(srv['docs']['chat|'+failed]) and 'One more idea' not in str(srv['docs']['chat|'+failed]))
    srv['wake_mode']='ok'
    action('retry')
    for _ in range(35):
        if len(wakes())==4:break
        z.wait_for_timeout(300)
    check('82 retry reuses row',len(wakes())==4 and wakes()[-1]['thread']==failed and z.is_disabled('#abq'))
    reply(srv['docs']['chat|'+failed],'Test done',55)
    z.wait_for_function("document.querySelector('#abt').innerText.includes('Test done')",timeout=24000)
    z.reload();z.wait_for_timeout(2200);tap()
    check('82 restores answer without another wake','Test done' in z.inner_text('#abt') and len(wakes())==4)
    check('82 old thread unchanged',srv['docs']['chat|c00000001']['data']['turns']==[['old','','wait']]*18)
    check('82 no browser errors',not z.errs,str(z.errs)[:200])
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
