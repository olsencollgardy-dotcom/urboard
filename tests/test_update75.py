"""Run with python tests/test_update75.py [staged project directory]. No network or personal data."""
import json,sys,hashlib,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
def read(path):return (root/path).read_text(encoding="utf-8")
def digest(b):return hashlib.sha256(b.encode()).hexdigest()
info=json.loads(read("site/version.json"))
html=read("site/urboard.html")
assert digest(html)==info["sha256"]
assert f"const BV={info['v']}/*build*/" in html
print("PASS release digest and build ID")
loader=read("native/loader.html").replace("__V__","1000")
def payload(v):return "<html><body>UPDATED "+'x'*120000+f"const BV={v}/*build*/</body></html>"
with sync_playwright() as pw:
 br=pw.chromium.launch()
 c=br.new_context()
 p=c.new_page()
 p.set_default_timeout(3900)
 current=1001
 mode='valid'
 def handle(route):
  u=route.request.url
  if u=='https://app.test/index.html':return route.fulfill(content_type='text/html',body=loader)
  if u=='https://app.test/board.html':return route.fulfill(content_type='text/html',body='<html>BUILTIN</html>')
  if u=='https://app.test/app.html':return route.fulfill(content_type='text/html',body=html)
  if u.startswith('https://raw.githubusercontent.com/') and mode!='offline':
   data=payload(current-1 if mode=='wrong-version' else current)
   if 'version.json' in u:
    d={'v':current,'sha256':digest(data)}
    if mode=='missing':del d['sha256']
    return route.fulfill(json=d)
   if 'urboard.html' in u:return route.fulfill(content_type="text/html",body=data.replace('UPDATED','TAMPERED') if mode=='corrupt' else data)
  return route.abort()
 c.route('**/*',handle)
 def boot(label,expect):
  p.goto('https://app.test/index.html')
  p.wait_for_function("s=>document.body.innerText.startsWith(s)",arg=expect)
  assert 'TAMPERED' not in p.inner_text('body')
  print("PASS",label)
 for mode in ('missing','corrupt','wrong-version'):
  boot(mode,'BUILTIN')
 mode='valid'
 boot('valid newer board','UPDATED')
 mode='offline'
 boot('valid cache offline','UPDATED')
 p.evaluate("""()=>{const v=JSON.parse(localStorage['urboard.app']);v.html=v.html.replace('UPDATED','TAMPERED');localStorage['urboard.app']=JSON.stringify(v)}""")
 boot('reject damaged cache offline','BUILTIN')
 p.add_init_script("window.Capacitor={isNativePlatform:()=>true,PluginHeaders:[{name:'SpeechRecognition',methods:[]}],nativeCallback:()=>0,nativePromise:()=>Promise.resolve({})}")
 current=info['v']+5
 mode='corrupt'
 p.goto('https://app.test/app.html')
 p.wait_for_function('!!window.__preUpdate')
 p.evaluate('window.__preUpdate()')
 assert not p.evaluate("localStorage.getItem('urboard.app')")
 print('PASS reject damaged background download')
 mode='valid'
 p.evaluate('window.__preUpdate()')
 assert p.evaluate("JSON.parse(localStorage['urboard.app']).sha256")==digest(payload(current))
 print('PASS verified background download')
 br.close()
src=read("native/windows/main.js")
checker=src[src.index("const crypto75"):src.index("const BUNDLED")]
subprocess.run(["node","-"],input=checker+"""
const x='x'.repeat(120000)+'const BV=1001/*build*/</html>',h=crypto75.createHash('sha256').update(x).digest('hex');
if(!valid75(x,1001,h)||valid75(x,1002,h)||valid75(x+'bad',1001,h)||valid75(x,1001,null))throw Error('checksum failure')
console.log('PASS Windows update checks')
""",text=True,check=True)

