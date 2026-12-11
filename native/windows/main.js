// UrBoard for Windows: the board in its own window, no browser. Data syncs through Supabase once signed in (Settings → Sync).
// At start it looks for a newer board on GitHub (free, every change pushed to the repo) and on the website, and takes the newest one
// (kept for offline), so updates arrive without reinstalling.
const { app, BrowserWindow, shell, ipcMain, dialog } = require('electron');
const path = require('path'), fs = require('fs');

const SRC = ['https://raw.githubusercontent.com/olsencollgardy-dotcom/urboard/main/site/', 'https://urboard.netlify.app/'];
const crypto75 = require('node:crypto');
function valid75(html,v,hash){
  return Number.isSafeInteger(v)&&v>0&&typeof hash==='string'&&/^[a-f0-9]{64}$/.test(hash)&&
    html.length>100000&&html.length<=12000000&&html.includes('</html>')&&html.includes('const BV='+v+'/*build*/')&&
    crypto75.createHash('sha256').update(html,'utf8').digest('hex')===hash;
}
const BUNDLED = require('./www/version.json').v;
if (!app.requestSingleInstanceLock()) app.quit();
let win = null;

// the PC access the board asks for (music, notifications, folder copies): asked once, remembered
const accessFile = () => path.join(app.getPath('userData'), 'access.json');
let allowed = false;
ipcMain.on('access:get', e => { e.returnValue = allowed; });
ipcMain.handle('access:ask', async () => {
  if (allowed) return true;
  const r = await dialog.showMessageBox(win, {
    type: 'question', buttons: ['Allow', 'Not now'], defaultId: 0, cancelId: 1, title: 'UrBoard',
    message: 'Let UrBoard use this PC for music, notifications and backup copies?',
    detail: 'It runs small PowerShell scripts to see what music is playing and which chat messages arrived, and saves board copies in a folder inside your user folder. The same access the board has in the Claude desktop app.',
  });
  allowed = r.response === 0;
  if (allowed) fs.writeFileSync(accessFile(), JSON.stringify({ full: true }));
  return allowed;
});

async function boardFile() {
  const f = path.join(app.getPath('userData'), 'board.html'), vf = f + '.v';
  let v = 0;
  try {
    const n=+fs.readFileSync(vf,'utf8'), saved=fs.readFileSync(f,'utf8');
    if (valid75(saved,n,fs.readFileSync(f+'.sha256','utf8').trim())) v=n;
  } catch (_) {}
  try {
    const ver = async s => {
      const r=await fetch(s+'version.json?t='+Date.now(),{cache:'no-store',signal:AbortSignal.timeout(3000)});
      if(!r.ok)throw Error('version unavailable');
      const {v,sha256}=await r.json();
      if(!Number.isSafeInteger(v)||!/^[a-f0-9]{64}$/.test(sha256))throw Error('invalid version');
      return {s,v,sha256};
    };
    const best = (await Promise.allSettled(SRC.map(ver))).filter(r => r.status === 'fulfilled').map(r => r.value).sort((a, b) => b.v - a.v)[0];
    if (best && best.v > Math.max(v, BUNDLED)) {
      const html = await (await fetch(best.s + 'urboard.html?t=' + Date.now(), { cache: 'no-store', signal: AbortSignal.timeout(20000) })).text();
      if(valid75(html,best.v,best.sha256)){
        const changes=[[f,html],[f+'.sha256',best.sha256],[vf,String(best.v)]];
        for(const [name,value] of changes)fs.writeFileSync(name+'.next',value);
        v=0;
        for(const [name] of changes)fs.renameSync(name+'.next',name);
        v=best.v;
      }
    }
  } catch (_) {}
  return v > BUNDLED ? f : path.join(__dirname, 'www', 'board.html');
}

async function open() {
  try { allowed = JSON.parse(fs.readFileSync(accessFile(), 'utf8')).full === true; } catch (_) {}
  win = new BrowserWindow({
    width: 1280, height: 860, minWidth: 360, minHeight: 500, title: 'UrBoard', backgroundColor: '#0b0b0f', autoHideMenuBar: true,
    icon: path.join(__dirname, 'www', 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: false },
  });
  // links (Supabase, Dropbox, help pages) open in the normal browser, never inside the app
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate',(e,url)=>{
    if(url.split('#')[0]!==win.webContents.getURL().split('#')[0])e.preventDefault();
  });
  win.webContents.on('will-attach-webview',e=>e.preventDefault());
  win.loadFile(await boardFile());
}

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.whenReady().then(() => open());
app.on('window-all-closed', () => app.quit());
