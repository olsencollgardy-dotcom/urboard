// UrBoard for Windows: the board in its own window, no browser. Data syncs through Supabase once signed in (Settings → Sync).
const { app, BrowserWindow, shell } = require('electron');
const path = require('path');

if (!app.requestSingleInstanceLock()) app.quit();
let win = null;

function open() {
  win = new BrowserWindow({
    width: 1280, height: 860, minWidth: 360, minHeight: 500, title: 'UrBoard', backgroundColor: '#0b0b0f', autoHideMenuBar: true,
    icon: path.join(__dirname, 'www', 'icon.png'),
    webPreferences: { contextIsolation: true, sandbox: true },
  });
  win.loadFile(path.join(__dirname, 'www', 'index.html'));
  // links (Supabase, Dropbox, help pages) open in the normal browser, never inside the app
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
}

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.whenReady().then(open);
app.on('window-all-closed', () => app.quit());
