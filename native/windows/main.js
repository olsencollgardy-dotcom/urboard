// UrBoard for Windows: the board in its own window, no browser. Data syncs through Supabase once signed in (Settings → Sync).
// At start it looks for a newer board on GitHub (free, every change pushed to the repo) and on the website, and takes the newest one
// (kept for offline), so updates arrive without reinstalling.
const { app, BrowserWindow, shell, ipcMain, dialog } = require('electron');
const path = require('path'), fs = require('fs');

const SRC = ['https://raw.githubusercontent.com/olsencollgardy-dotcom/urboard/main/site/', 'https://urboard.netlify.app/'];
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
  let v = 0; try { v = +fs.readFileSync(vf, 'utf8') || 0; } catch (_) {}
  try {
    const ver = async s => ({ s, v: +(await (await fetch(s + 'version.json?t=' + Date.now(), { cache: 'no-store', signal: AbortSignal.timeout(3000) })).json()).v || 0 });
    const best = (await Promise.allSettled(SRC.map(ver))).filter(r => r.status === 'fulfilled').map(r => r.value).sort((a, b) => b.v - a.v)[0];
    if (best && best.v > Math.max(v, BUNDLED)) {
      const html = await (await fetch(best.s + 'urboard.html?t=' + Date.now(), { cache: 'no-store', signal: AbortSignal.timeout(20000) })).text();
      if (html.length > 100000 && html.includes('</html>')) { fs.writeFileSync(f, html); fs.writeFileSync(vf, String(best.v)); v = best.v; }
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
  win.loadFile(await boardFile());
}

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.whenReady().then(() => open());
app.on('window-all-closed', () => app.quit());
