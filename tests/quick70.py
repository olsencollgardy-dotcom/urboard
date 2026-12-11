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
    z=sample68(10,'pl')
    z.set_default_timeout(3900)
    z.set_viewport_size({'width':1366,'height':865})
    z.evaluate("""() => {
      window.open=(u)=>window.link70=u
      put('items','z1',{t:'ZTM – wniosek',k:'ZTM',lane:'now',step:'Sprawdź, czy wniosek poszedł.'});
      put('items','z2',{t:'Email teacher@example.org about coursework',k:'Assignment',cat:'school',lane:'next'});
      put('items','z3',{t:'Email client@example.org about project',k:'Client',cat:'work',lane:'next'});
      put('items','z4',{t:'Water plants',k:'Plants',cat:'home',lane:'next'});
    }""");z.wait_for_timeout(650)
    ht=lambda:z.locator('#ubGarden').bounding_box()['height']
    h=ht()
    z.click('#nowv [data-bx="b1"]');z.wait_for_timeout(320)
    check('70 fixed when expanded',abs(ht()-h)<2 and h<249,str([h,ht()]))
    z.click('[data-ease]');z.click('[data-why=big]');z.wait_for_timeout(300)
    check('70 fixed during help',abs(ht()-h)<2,str([h,ht()]))
    z.locator('#nowv').screenshot(path=_O+'/70-start.png')
    z.click('#ubEase [data-assist70]');check('70 prepared search','ZTM' in z.input_value('#query70') and not z.evaluate('!!window.link70'))
    z.screenshot(path=_O+'/70-confirmation.png')
    z.click('#lookup70');check('70 opens search explicitly',z.evaluate("link70.startsWith('https://mail.google.com/')&&link70.includes('ZTM')"))
    z.click('#follow70');check('70 letter prepared','wniosku' in z.input_value('#mail70b'))
    z.keyboard.press('Escape')
    z.click('[data-view=board]:visible');z.wait_for_timeout(500)
    z.click('[data-group70=school]');z.click('[data-mails70]')
    check('70 combined filter',z.is_visible('[data-x=z2]') and not z.is_visible('[data-x=z3]'))
    z.click('[data-write70=z2]');check('70 recipient and subject',z.input_value('#mail70to')=='teacher@example.org' and z.input_value('#mail70s')=='Coursework',z.input_value('#mail70s'))
    z.select_option('#mail70tp','update');z.fill('#mail70det','Friday & Monday');z.click('#mail70sv')
    z.screenshot(path=_O+'/70-mail.png')
    z.click('#mail70x');z.click('[data-write70=z2]');z.click('#mail70ro')
    check('70 saved locally','Friday & Monday' in z.input_value('#mail70b'))
    z.click('#mail70g');check('70 Gmail compose only',z.evaluate("new URL(link70).searchParams.get('to')==='teacher@example.org'&&new URL(link70).searchParams.get('body').includes('Friday & Monday')"))
    z.click('#mail70x');z.click('[data-first70=z2]');z.wait_for_timeout(450)
    check('70 priority today',z.evaluate("window.__cols.plan.get('2026-12-07').blocks.some(x=>x.ref==='z2'&&!x.done)"))
    z.click('[data-view=today]:visible');z.wait_for_timeout(400)
    check('70 hero chosen',z.get_attribute('#nowv [data-lock2]','data-lock2')=='z2')
    z.click('[data-ease]');z.click('#ubEase [data-assist70]');check('70 direct start draft',z.input_value('#mail70to')=='teacher@example.org')
    z.keyboard.press('Escape');z.click('[data-view=board]:visible');z.click('[data-group70=work]')
    check('70 work mail',z.is_visible('[data-x=z3]') and not z.is_visible('[data-x=z2]'))
    z.click('[data-group70=""]');z.click('[data-x=z4]');z.click('[data-move70=school]');z.wait_for_timeout(500)
    check('70 personal reassignment',z.evaluate("window.__cols.items.get('z4').ubGroup==='school'"))
    z.click('[data-group70=school]')
    z.screenshot(path=_O+'/70-groups.png')
    for w in [390,320]:
        z.set_viewport_size({'width':w,'height':830});z.wait_for_timeout(300)
        check('70 mobile '+str(w),z.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    z.click('[data-group70=""]');z.click('[data-new70]');z.wait_for_timeout(200)
    check('70 blank mail composer',z.is_visible('#mail70f') and z.input_value('#mail70to')=='')
    z.click('#mail70top')
    z.click('[data-view=today]:visible');z.wait_for_timeout(350)
    z.evaluate("""() => {localStorage.removeItem('urboard.tfoc');put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[{id:'p4',ref:'z4',kind:'task',t:'Plants',win:'any',min:10,done:false}]})}""")
    z.wait_for_timeout(550);z.click('[data-ease]');z.click('[data-why=big]');z.click('#ubEase [data-assist70]')
    check('70 notes generated', len(z.input_value('#outline70'))>20)
    z.click('#start70 summary');z.fill('#outline70','My edited outline');z.click('#note70');z.keyboard.press('Escape');z.click('#ubEase [data-assist70]')
    check('70 local notes restored',z.input_value('#outline70')=='My edited outline')
    z.click('#go70');check('70 one minute started',z.is_visible('#focus'))
    check('70 no errors',not z.errs,str(z.errs))
    z.context.close()
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),"exec"),{"__file__":str(p)})

