from pathlib import Path
import sys
p=Path(__file__).with_name('test_board.py').resolve()
s=p.read_text(encoding="utf-8")
a=s[:s.index('    pg = page()')]+s[s.index('    def mk(ctx, *scripts, url=PAGE):'):s.index('    c29 = b.new_context')]+s[s.index('    # Now with nothing for this hour: Pick for me'):s.index('\n',s.index("    check('v51 Pick for me puts"))]+s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]+r'''
    z=p8(7,10,0,{'lastd':'2026-12-06','dayp':'2026-12-07','lang':'pl'})
    z.set_default_timeout(3900)
    z.evaluate("""() => {
        for(const [id,i] of window.__cols.items)put('items',id,{...i,lane:'done'});
        put('items','y1',{t:'Study for exam',k:'Biologia',ubGroup:'school',lane:'now',min:10})
        put('items','y2',{t:'Roblox level',k:'Roblox',ubGroup:'self',lane:'next',min:15,d:'2026-12-05'})
        put('items','y3',{t:'Essay',k:'Essay',ubGroup:'school',lane:'now',min:25,d:'2026-12-01'})
        put('plan','2026-12-07',{date:'2026-12-07',hours:4,blocks:[{id:'by1',ref:'y1',kind:'task',t:'Study for exam',win:'any',min:10,mit:true}]})
    }""")
    z.wait_for_timeout(600)
    z.click('[data-fit74]');z.click('[data-size74="15"]')
    check('74 priority beats due date',z.get_attribute('[data-do74]','data-id74')=='y1')
    z.click('[data-group74=school]')
    check('74 school only',z.get_attribute('[data-do74]','data-id74')=='y1' and not z.is_visible('[data-more74]'))
    z.click('[data-group74=self]')
    check('74 personal only',z.get_attribute('[data-do74]','data-id74')=='y2')
    z.evaluate("put('events','busy',{t:'Visit',d:'2026-12-07',at:'09:45',end:'11:00'})")
    z.wait_for_timeout(350)
    z.click('[data-do74]')
    check('74 stale click checked',not z.is_visible('#focus') and not z.is_visible('[data-do74]'))
    z.evaluate("put('events','busy',{t:'Visit',d:'2026-12-07',at:'11:45',end:'12:00'})")
    z.wait_for_timeout(400);z.click('[data-size74="15"]');z.click('[data-do74]')
    check('74 focus from suggestion',z.is_visible('#focus') and 'Roblox' in z.inner_text('#focus'))
    check('74 no script errors',not z.errs)
    b.close()
sys.exit(1 if fails else 0)
'''
exec(compile(a,str(p),'exec'),{'__file__':str(p)})

