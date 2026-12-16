"""Local UrBoard status. No desktop automation, account access or model calls.
Default is read-only. --verify runs the latest targeted synthetic tests headlessly.
--focus also runs the longer focus suite. --installed tests the local installation.
"""
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT, OUT = HERE.parent, HERE / 'out'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

def latest(prefix, suffix, directory):
    result = []
    for p in directory.glob(prefix + '*' + suffix):
        m = re.fullmatch(re.escape(prefix)+r'(\d+)'+re.escape(suffix), p.name)
        if m:
            result.append((int(m[1]),p))
    return max(result, default=(0,None))

def summary(log):
    lines = log.read_text(encoding="utf-8-sig",errors="replace").splitlines()
    passed = sum(s.startswith("PASS ") for s in lines)
    failed = sum(s.startswith("FAIL ") for s in lines)
    bad = failed or any(s.startswith(("Traceback ","FAILED:")) for s in lines)
    return passed, failed, bool(bad)

def status():
    src,build = ROOT/'board.html',ROOT/'site/urboard.html'
    target = Path(os.environ['APPDATA'])/'UrBoard/board.html' if os.getenv('APPDATA') else None
    h = digest(build)
    eq = bool(h and target and digest(target)==h)
    fresh = False
    if h and src.exists():
        def canonical(p):
            return re.sub(r'const BV=\d+/\*build\*/','const BV=0/*build*/',p.read_text(encoding='utf8')).replace("<title>Frank's board</title>","<title>UrBoard</title>",1)
        fresh = canonical(src)==canonical(build)
    print("Source matches build", fresh, "| Installed matches build", eq, "| Build hash", (h or 'missing')[:12])
    n,usage=latest('usage','.json',OUT)
    if usage:
        try:
            u=json.loads(usage.read_text(encoding='utf-8-sig'))
            jobs=u.get('claude',[])
            if jobs and all(isinstance(j,dict) for j in jobs):
                print("Historical v%d"%n,"| Claude jobs",len(jobs),"| 5h observations",[jobs[0]['before'][0]]+[j['after'][0] for j in jobs],"| Codex",u.get('codexMeter','unknown'))
                print("Recorded output tokens | Claude",sum(j.get('output_tokens',0) for j in jobs),"| Codex",u.get('codex',{}).get('output_tokens','unknown'))
        except (ValueError,TypeError,KeyError,IndexError):
            print("Incomplete usage snapshot",usage.name)
    for name in ['all','focus','installed']:
        k,path=latest(name,'.log',OUT)
        if path:
            ok,fail,bad=summary(path)
            print("Archived",path.name,ok,"PASS",fail,"FAIL", "check log" if bad else "")
    return build,target

def run(test,board):
    OUT.mkdir(exist_ok=True)
    env=dict(os.environ,BOARD=str(board),PYTHONUTF8='1')
    env['PATH']=str(Path(sys.executable).parent.parent/'Lib/site-packages/playwright/driver')+os.pathsep+env.get('PATH','')
    log=OUT/('brief-'+test.stem+'.log')
    before=digest(board)
    with log.open('wb') as f:
        r=subprocess.run([sys.executable,'-u',str(test)],env=env,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=300,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    ok,fail,bad=summary(log)
    success=bool(ok and not bad and not r.returncode and before and digest(board)==before)
    print(test.name,ok,"PASS",fail,"FAIL", "verified" if success else "inspect "+str(log))
    return success

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for option in ('verify','focus','installed'):
        ap.add_argument('--'+option,action='store_true')
    a=ap.parse_args()
    build,target=status()
    if a.verify or a.focus:
        board=target if a.installed else build
        if not board or not board.exists():sys.exit("No target")
        tests=[latest('quick','.py',HERE)[1]] if a.verify else []
        if a.focus:tests.append(HERE/'quick_focus.py')
        if not all([bool(t) and run(t,board) for t in tests]):sys.exit(1)

