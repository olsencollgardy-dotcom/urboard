"""Run with python3 tests/test_widgets.py. No network or real board storage."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

source = (Path(__file__).resolve().parents[1] / "board.html").read_text()
bridge = """
window.records = key => Object.values(JSON.parse(localStorage['frank-board.local'])[key]||{});
window.minutes = () => records('plan').flatMap(p=>p.blocks)
    .filter(b=>b.ref==='read'&&b.done).reduce((total,b)=>total+b.min,0);
window.actions = [{type:'task'}];
window.Capacitor = {
    PluginHeaders:[{name:'BoardWidgets'}],
    isNativePlatform:()=>true,
    nativeCallback:(plugin, method, args, handler)=>{
        if(plugin==='BoardWidgets')window.tap=handler;
    },
    nativePromise:async(plugin, method, data)=>{
        if(plugin!=='BoardWidgets')return {};
        if(method==='actions')return {actions:window.actions.splice(0)};
        if(method==='update')window.model=data;
        return {};
    }
};
localStorage.setItem('frank-board.local', JSON.stringify({
    items:{work:{t:'Practice',lane:'now',min:20}},
    plan:{[day]:{blocks:[
        {id:'work',ref:'work',kind:'task',min:20,mit:true},
        {id:'read1',ref:'read',kind:'rh',min:10,done:true},
        {id:'read2',ref:'read',kind:'rh',min:30}
    ]}},
    rhythms:{read:{name:'Read',type:'need',per:30,times:5,chunk:10}},
    events:{tomorrow:{d:tomorrow,t:'Session',at:'09:00'}}
}));
"""


def test_widgets():
    today = datetime.now(timezone.utc).date()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True,
                                has_touch=True, timezone_id="UTC")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(4000)
        page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=source)
                   if route.request.is_navigation_request() else route.abort())
        page.add_init_script(f"const day='{today}',tomorrow='{today + timedelta(days=1)}';" + bridge)
        page.goto("https://localhost/")
        page.wait_for_function("window.model && model.habits.length")
        model = page.evaluate("window.model")
        assert model["tasks"] and model["events"][0]["date"] == str(today + timedelta(days=1))
        assert model["habits"][0]["progress"] == 1/3

        def tap(kind, item="", day=str(today)):
            page.evaluate("a=>{actions.push(a);window.tap()}", {"type": kind, "id": item, "day": day})

        field = page.locator("dialog[open] input[autofocus]")
        field.fill("#school")
        field.press("Enter")
        assert field.evaluate("e=>!e.validity.valid")
        field.fill("Synthetic task")
        field.press("Enter")
        page.wait_for_function("records('items').some(i=>i.t==='Synthetic task')")
        tap("idea")
        field.fill("Synthetic idea")
        field.press("Enter")
        page.wait_for_function("records('notes').some(n=>n.cat==='idea'&&n.t==='Synthetic idea')")
        tap("complete", "read", "2000-01-01")
        page.wait_for_timeout(150)
        assert page.evaluate("minutes()") == 10
        tap("complete", "read")
        tap("complete", "read")
        page.wait_for_function("model.habits[0].progress===1")
        assert page.evaluate("minutes()") == 30
        tap("calendar", model["events"][0]["date"])
        page.wait_for_function("!document.getElementById('v-cal').hidden")
        page.evaluate("""() => {
            put('habits','distract',{name:'Scrolling',swap:'Walk',min:20,lvl:3});
            ubWrite(bucket78('habit79'),'distract');
        }""")
        page.wait_for_function('model.return79')
        tap('return79')
        page.wait_for_selector('#resume79')
        page.click('#resume79')
        page.fill('#out77','My first real edit')
        page.click('#close76')
        page.wait_for_function('model.resume79',timeout=6500)
        tap('resume79','work')
        page.wait_for_selector('#out77')
        assert page.input_value('#out77')=='My first real edit'
        page.click('#close76')
        tap("start", "work")
        page.wait_for_function("model.focus.end> Date.now()")
        page.click("#fPause")
        page.wait_for_function("model.focus.remaining>0 && !model.focus.end")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    test_widgets()
    print("PASS widget actions and snapshots")
