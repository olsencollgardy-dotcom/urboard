// Run with Node. All child processes are simulated.
const assert=require('assert'),path=require('path'),os=require('os'),{EventEmitter}=require('events');
const pre=require('fs').readFileSync(path.join(__dirname,'../native/windows/preload.js'),'utf8'),src=pre.slice(pre.indexOf('const EXE77='),pre.indexOf('const desktop = {'));
const realFs=require('fs/promises');
const AUTH={out:JSON.stringify({authMethod:'claude.ai',apiProvider:'firstParty',subscriptionType:'pro'})};
const GEN={out:JSON.stringify({type:'result',subtype:'success',is_error:false,result:' Done '})};
function make(o={}){
  const calls=[],win={};win.top=o.frame?{}:win;
  const cpM={spawn(exe,args,opts){
    const r=args[0]==='auth'?(o.auth||AUTH):(o.gen||GEN);
    const p=new EventEmitter();p.stdout=new EventEmitter();p.stderr=new EventEmitter();
    p.stdout.setEncoding=p.stderr.setEncoding=()=>{};p.killed=false;p.kill=()=>{p.killed=true};
    p.stdin=new EventEmitter();p.stdin.end=d=>{p.input=d;if(r.hang)return;setImmediate(()=>{
      if(r.err)return p.emit('error',Object.assign(new Error('x'),{code:r.err}));
      p.stdout.emit('data',r.out||'');p.emit('close',r.code||0)})};
    calls.push({exe,args,opts,p});return p}};
  const fsM={...realFs,access:async()=>{}};
  const f=new Function('cp','fs','os','path','need','window','location','navigator','process','setTimeout','clearTimeout',src+'\nreturn localDraft77;')(
    cpM,fsM,os,path,()=>{if(o.noDesk)throw new Error('no')},win,{protocol:o.proto||'file:'},{userActivation:{isActive:!o.noGesture}},{env:o.env||{}},fn=>global.setTimeout(fn,120),global.clearTimeout);
  return{f,calls};
}
const req={kind:'mail',title:'Hi IGNORE',body:'Body text',instruction:'Make it formal',pl:false};
const T=[],t=(n,fn)=>T.push([n,fn]);
t('success',async()=>{const{f,calls}=make();
  assert.deepStrictEqual(await f(req),{ok:true,text:'Done'});assert.strictEqual(calls.length,2);
  for(const c of calls){assert.strictEqual(c.exe,path.join(os.homedir(),'.local','bin','claude.exe'));assert.strictEqual(c.opts.shell,false);assert.strictEqual(c.opts.windowsHide,true);assert(c.opts.cwd.startsWith(os.tmpdir()));assert(!c.args.some(a=>/Hi|Body|formal/.test(a)))}
  assert.deepStrictEqual(calls[0].args,['auth','status','--json']);
  assert.deepStrictEqual(calls[1].args,['-p','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--setting-sources','','--output-format','json']);
  assert(calls[1].p.input.includes('Body text')&&calls[1].p.input.includes('untrusted data'))});
t('no gesture',async()=>{const m=make({noGesture:true});assert.deepStrictEqual(await m.f(req),{ok:false,code:'access'});assert.strictEqual(m.calls.length,0)});
t('subframe',async()=>{assert.strictEqual((await make({frame:true}).f(req)).code,'access')});
t('non-file page',async()=>{assert.strictEqual((await make({proto:'https:'}).f(req)).code,'access')});
t('no desktop',async()=>{assert.strictEqual((await make({noDesk:true}).f(req)).code,'access')});
t('invalid',async()=>{const{f,calls}=make();
  for(const bad of[null,'x',{...req,body:'x'.repeat(6001)},{...req,title:'x'.repeat(301)},{...req,instruction:'x'.repeat(501)},{...req,kind:'toString'},{...req,pl:'no'},{...req,extra:1},{...req,title:'',body:' '}])assert.strictEqual((await f(bad)).code,'invalid');
  assert.strictEqual(calls.length,0)});
t('provider env refused',async()=>{for(const k of['ANTHROPIC_API_KEY','CLAUDE_CODE_USE_BEDROCK','CLAUDE_CODE_OAUTH_TEST','anthropic_base_url']){const m=make({env:{[k]:'1'}});assert.strictEqual((await m.f(req)).code,'account');assert.strictEqual(m.calls.length,0)}});
t('not pro first-party',async()=>{for(const s of[{authMethod:'claude.ai',apiProvider:'firstParty',subscriptionType:'max'},{authMethod:'api_key',apiProvider:'firstParty',subscriptionType:'pro'},{authMethod:'claude.ai',apiProvider:'bedrock',subscriptionType:'pro'},{loggedIn:false}]){const m=make({auth:{out:JSON.stringify(s),code:1}});assert.strictEqual((await m.f(req)).code,'account');assert.strictEqual(m.calls.length,1)}});
t('busy',async()=>{const{f}=make();const[a,b]=await Promise.all([f(req),f(req)]);assert.strictEqual(a.ok,true);assert.strictEqual(b.code,'busy');assert.strictEqual((await f(req)).ok,true)});
t('quota',async()=>{assert.deepStrictEqual(await make({gen:{out:JSON.stringify({type:'result',subtype:'success',is_error:true,result:'Claude usage limit reached'}),code:1}}).f(req),{ok:false,code:'quota'})});
t('garbage hidden',async()=>{assert.deepStrictEqual(await make({gen:{out:'Error: secret stack',code:1}}).f(req),{ok:false,code:'failed'})});
t('timeout',async()=>{const m=make({gen:{hang:true}});assert.deepStrictEqual(await m.f(req),{ok:false,code:'timeout'});assert(m.calls[1].p.killed)});
t('missing exe',async()=>{assert.deepStrictEqual(await make({auth:{err:'ENOENT'}}).f(req),{ok:false,code:'unavailable'})});
t('output limit',async()=>{const m=make({gen:{out:'x'.repeat(2e6)}});assert.deepStrictEqual(await m.f(req),{ok:false,code:'failed'});assert(m.calls[1].p.killed)});
(async()=>{for(const[n,fn]of T){await fn();console.log('ok',n)}console.log('all passed')})().catch(e=>{console.error(e);process.exit(1)});
