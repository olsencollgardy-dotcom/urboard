from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    import datetime as dt
    from PIL import Image
    from io import BytesIO
    out=Path(_O)
    def sample68(h=6,lang='en'):
        z=p8(7,h,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':lang})
        z.set_default_timeout(3900)
        z.evaluate("""() => {
          localStorage.setItem('urboard.v65.garden',JSON.stringify({total:33,days:{'2026-12-07':3}}));
          localStorage.setItem('urboard.v65.orchard',JSON.stringify({n:27,k:[]}));
          put('items','z1',{t:'Blender',k:'Blender',lane:'now',min:40,step:'Open the scene and check the light.'});
          put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[{id:'b1',ref:'z1',kind:'task',t:'Blender',win:'any',min:40,done:false}]})
        }""")
        z.wait_for_timeout(650)
        return z
    z=sample68(12)
    z.set_viewport_size({'width':1400,'height':920})
    z.wait_for_timeout(600)
    print(z.errs[:1])
    for h in [12,18,22,6]:
        z.clock.set_system_time(dt.datetime(2026,12,7,h,0,tzinfo=_W8))
        z.clock.fast_forward(61000)
        z.wait_for_timeout(150)
        z.evaluate("document.getAnimations().filter(a=>a.constructor.name==='CSSTransition').forEach(a=>a.finish())")
        z.locator('#ubGarden').screenshot(path=_O+f'/69-{h}.png')
        check('69 sky '+str(h),z.locator('#ubGarden .ubSkyG').get_attribute('data-p')==str({6:0,12:1,18:2,22:3}[h]))
    check('69 desktop fills card',z.evaluate("""() => {let g=document.querySelector('#ubGarden'),v=g.querySelector('svg');return v.clientHeight>=174&&v.clientWidth===g.clientWidth&&v.clientHeight===g.clientHeight}"""))
    for h in [5,8,17,20]:
        def skySteps(minute):
            z.clock.set_system_time(dt.datetime(2026,12,7,h-1,minute,tzinfo=_W8))
            z.clock.fast_forward(60001);z.wait_for_timeout(80)
            return z.evaluate("""() => {let g=document.querySelector('#ubGarden svg');return Array.from({length:10},(_,i)=>g.style.getPropertyValue('--g'+i).match(/[0-9]+/g).map(Number)).flat()}""")
        a=skySteps(58);b69=skySteps(59)
        check('69 no hard change at '+str(h),max(abs(x-y) for x,y in zip(a,b69))<5)
    z.locator('#nowv').screenshot(path=_O+'/69-now.png')
    z.click('#ubGarden');z.wait_for_timeout(650)
    z.locator('.ubScene').screenshot(path=_O+'/69-pop.png')
    z.keyboard.press('Escape')
    for w in [320,390,880,1150]:
        z.set_viewport_size({'width':w,'height':800});z.wait_for_timeout(360)
        check('69 layout '+str(w),z.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    check('69 no errors',not z.errs,str(z.errs))
    # Synthetic city and forecast only. Fail if a disabled weather feature sends a request.
    z.context.close()
    calls=[]
    def weather69(route):
        url=route.request.url;calls.append(url)
        if 'geocoding-api' in url:route.fulfill(json={'results':[{'id':2,'name':'Example town','country':'UK','latitude':51.51,'longitude':-0.13}]})
        else:route.fulfill(json={'current':{'temperature_2m':12.5,'apparent_temperature':10.1,'weather_code':3,'is_day':1,'time':'2026-12-07T10:00'}})
    z=sample68(10)
    z.route('https://*.open-meteo.com/**',weather69)
    z.wait_for_timeout(200)
    z.click('#ubWb')
    check('69 no default request',not calls)
    z.fill('.ubWxQ input','Example');z.click('[data-w=q]');z.click('.ubWxC')
    z.wait_for_timeout(500)
    check('69 opt in',len(calls)==2 and '13°' in z.inner_text('#ubWb') and '10°' in z.inner_text('#ubWxS'),str(calls))
    z.screenshot(path=_O+'/69-weather.png')
    z.keyboard.press('Escape')
    z.set_viewport_size({'width':320,'height':750})
    check('69 fits weather',z.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    z.click('#ubWb')
    check('69 cache',len(calls)==2)
    z.unroute('https://*.open-meteo.com/**')
    z.route('https://*.open-meteo.com/**',lambda route:route.fulfill(status=503,body='Unavailable'))
    z.click('[data-w=r]');z.wait_for_timeout(350)
    check('69 failed refresh preserves real reading', '13°' in z.inner_text('#ubWb') and 'Could not' in z.inner_text('#ubWxS'))
    z.click('[data-w=o]');z.clock.fast_forward(1850000);z.wait_for_timeout(150)
    check('69 forget',len(calls)==2 and not z.evaluate("JSON.parse(localStorage.getItem('urboard.v65.wxcity'))"))
    check('69 app errors',not z.errs,str(z.errs))
    z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),"exec"),{"__file__":str(p)})
