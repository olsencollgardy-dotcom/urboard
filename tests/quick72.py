from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+r'''
    import datetime as dt
    from urllib.parse import urlparse
    z=page(390,844,mobile=True)
    z.set_default_timeout(3900)
    def event(data,name='Example',uid='series'):
        return 'BEGIN:VEVENT\nUID:'+uid+'\nSUMMARY:'+name+'\n'+data+'\nEND:VEVENT\n'
    def parse(data,google=True,lo="2026-12-14",hi="2026-12-20"):
        return z.evaluate('args=>icsParse(...args)',[data,lo,hi,google])
    def dates(data,*args):return [e['d'] for e in parse(data,*args)]
    series=event('DTSTART:20220307T061000\nDTEND:20220307T062000\nRRULE:FREQ=WEEKLY;WKST=SU;BYDAY=MO,WE')
    check('72 old weekly series',dates(series)==['2026-12-14','2026-12-16'])
    daily=event('DTSTART:20230501T150000\nDTEND:20230501T160000\nRRULE:FREQ=DAILY;WKST=MO;INTERVAL=1')
    check('72 Google stop at 730',not dates(daily) and dates(daily,True,'2025-04-29','2025-05-01')==['2025-04-29'])
    check('72 non-Google feed unaffected',len(dates(daily,False))==7)
    check('72 count includes omitted days',dates(event('DTSTART:20261214\nRRULE:FREQ=DAILY;COUNT=3\nEXDATE:20261215'))==['2026-12-14','2026-12-16'])
    check('72 end excluded on multiday',dates(event('DTSTART;VALUE=DATE:20261213\nDTEND;VALUE=DATE:20261216'))==['2026-12-14','2026-12-15'])
    check('72 monthly and yearly',dates(event('DTSTART:20220101\nRRULE:FREQ=MONTHLY;BYDAY=3WE'))==['2026-12-16'] and dates(event('DTSTART:20221220\nRRULE:FREQ=YEARLY'))==['2026-12-20'])
    check('72 moved cancelled extra dates',dates(series+event('RECURRENCE-ID:20261214T061000\nDTSTART:20261215T075000')+event('RECURRENCE-ID:20261216T061000\nSTATUS:CANCELLED'))==['2026-12-15'])
    check('72 extra dates',dates(event('DTSTART:20261211\nRDATE:20261216,20261217\nEXDATE:20261216'))==['2026-12-17'])
    check('72 invalid dates',not dates(event('DTSTART:20261333')))
    check('72 malformed feed aborts',z.evaluate("""()=>{try{icsParse('BEGIN:VEVENT\\nSUMMARY:Incomplete','2026-12-14','2026-12-20')}catch(e){return true}return false}"""))
    check('72 no script errors',not z.errs,str(z.errs))
    z.context.close()
    # Mobile, synthetic private link. Source removed in Google, stale copy should disappear only on this link.
    U='https://calendar.google.com/calendar/ical/demo%40example.org/private-test/basic.ics'
    state={'events':{'old':{'lnk':'1','src':'ics','uid':'old','d':'2026-12-15','t':'Old daily'},'user':{'d':'2026-12-15','t':'Local'},'other':{'lnk':'2','d':'2026-12-15','t':'Other source'}},'meta':{'settings':{'lang':'en','cals':[{'id':'1','u':U,'n':'Demo','at':'2026-12-14T07:59:00Z','calRev':72}]}}}
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Europe/Warsaw')
    feed=['BEGIN:VCALENDAR\n'+''.join(event('DTSTART:20261201\nRRULE:FREQ=DAILY',str(i),'day'+str(i)) for i in range(5))+series+daily+'END:VCALENDAR']
    def route(r):
        if r.request.url.startswith('file:'):return r.continue_()
        if '/functions/v1/board-ics' in r.request.url:return r.fulfill(json={'ok':True,'ics':feed[0]})
        return r.fulfill(json=[])
    ctx.route('**/*',route)
    z=ctx.new_page();z.errs=[];z.on('pageerror',lambda e:z.errs.append(str(e)))
    z.set_default_timeout(8500)
    z.clock.install(time=dt.datetime.fromisoformat('2026-12-14T09:00:00+01:00'))
    z.add_init_script("localStorage.setItem('frank-board.local',JSON.stringify("+json.dumps(state)+"));localStorage.setItem('frank-board.sb',JSON.stringify({at:'tok',rt:'r',exp:Date.now()+3600000,email:'demo@example.org'}));")
    z.goto(PAGE+'#cal');z.wait_for_timeout(650)
    z.click('#icsLink');z.click('[data-refreshcal="1"]')
    z.wait_for_timeout(1100)
    E=lambda:z.evaluate("Object.values(JSON.parse(localStorage.getItem('frank-board.local')).events||{})")
    res=E()
    check('72 over 600 rows',len(res)>600,str(len(res)))
    check('72 series after full feed',any(e.get('t')=='Example' and e.get('d')=='2026-12-14' for e in res))
    check('72 only stale linked copy removed',sum(e.get('t') in ['Local','Other source'] for e in res)==2 and not any(e.get('t')=='Old daily' for e in res))
    if len(res)>600:
        z.click('#cgrid [data-cd="2026-12-14"]');z.locator('#cday .evr[data-ev]').first.click()
        check('72 source visible','Demo' in z.inner_text('[data-event-source]'))
        z.click('[data-muteone]');z.wait_for_timeout(250)
        check('72 hide one date only',len(z.locator('#cday .evr[data-ev]').all())==5 and len(E())==len(res))
        z.click('#cgrid [data-cd="2026-12-15"]')
        check('72 other occurrences unaffected',z.locator('#cday .evr[data-ev]').count()==7)
        z.click('#icsLink');z.click('[data-hidden72] summary');z.click('[data-calundo]');z.keyboard.press('Escape');z.wait_for_timeout(280)
        z.click('#cgrid [data-cd="2026-12-14"]');check('72 restore one',z.locator('#cday .evr[data-ev]').count()==6)
        z.locator('#cday .evr[data-ev]').first.click();z.click('[data-muteseries]');z.wait_for_timeout(260)
        z.click('#cgrid [data-cd="2026-12-13"]')
        check('72 history remains',z.locator('#cday .evr[data-ev]').count()==5)
        z.click('#cgrid [data-cd="2026-12-15"]')
        check('72 later hidden',z.locator('#cday .evr[data-ev]').count()==6)
        z.click('#icsLink');z.click('[data-refreshcal="1"]');z.wait_for_timeout(850)
        check('72 hidden after sync, raw unchanged',z.locator('#cday .evr[data-ev]').count()==6 and res==E())
        z.click('#icsLink');z.click('[data-hidden72] summary');z.click('[data-calundo]');z.keyboard.press('Escape');z.wait_for_timeout(260)
        check('72 series restored',z.locator('#cday .evr[data-ev]').count()==7)
        z.click('#cgrid [data-cd="2026-12-14"]');z.locator('#cday .evr[data-ev]').first.click();z.click('.calMute72 summary')
        z.fill('.calMute72 input','2026-12-13');z.click('[data-mutechosen]');z.wait_for_timeout(250)
        z.click('#cgrid [data-cd="2026-12-13"]');check('72 explicit date',z.locator('#cday .evr[data-ev]').count()==4)
        z.click('#cgrid [data-cd="2026-12-12"]');check('72 explicit past preserved',z.locator('#cday .evr[data-ev]').count()==5)
        feed[0]='BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:truncated'
        z.click('#icsLink');z.click('[data-refreshcal="1"]');z.wait_for_timeout(550)
        check('72 broken source cannot erase events',res==E())
    check('72 no phone errors',not z.errs,str(z.errs))
    ctx.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})
