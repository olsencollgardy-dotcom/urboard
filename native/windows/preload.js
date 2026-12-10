// Gives the board the same PC access the Claude desktop app gives it (music bar, notification bell, copies to a PC folder), through the
// same window.claude.use('desktop') the board already uses. Kept narrow: only PowerShell runs, files only inside your user folder,
// and nothing until you allow it once.
const { contextBridge, ipcRenderer } = require('electron');
const cp = require('child_process'), fs = require('fs/promises'), os = require('os'), path = require('path');

const home = os.homedir();
const inHome = p => { const a = path.resolve(String(p).replace(/^~(?=$|[\\/])/, home)); if (a !== home && !a.startsWith(home + path.sep)) throw new Error('Only files inside your user folder.'); return a; };
const isPS = c => /^powershell(\.exe)?$/i.test(path.basename(String(c)));
let ok = ipcRenderer.sendSync('access:get');
const need = () => { if (!ok) throw new Error('Not allowed yet.'); };

const desktop = {
  app: { dock: { setIcon: async () => ({ written: false }) } },
  permissions: {
    state: async () => (ok ? 'granted' : 'prompt'),
    request: async () => { ok = await ipcRenderer.invoke('access:ask'); return { 'full-access': ok ? 'granted' : 'denied' }; },
  },
  childProcess: {
    spawn: (cmd, args) => {
      need(); if (!isPS(cmd)) throw new Error('Only PowerShell runs here.');
      const p = cp.spawn('powershell.exe', (args || []).map(String), { windowsHide: true });
      const str = f => d => f(d.toString('utf8'));
      return {
        stdout: { on: (e, f) => { p.stdout.on(e, str(f)); } },
        stderr: { on: (e, f) => { p.stderr.on(e, str(f)); } },
        on: (e, f) => { p.on(e, (a, b) => f(a instanceof Error ? a.message : a, b)); },
        kill: async () => { p.kill(); },
      };
    },
    exec: (c, o) => new Promise((res, rej) => {
      try { need(); } catch (e) { return rej(e); }
      if (!/^powershell(\.exe)?\s/i.test(String(c))) return rej(new Error('Only PowerShell runs here.'));
      cp.exec(String(c), { timeout: (o && o.timeout) || 15000, windowsHide: true }, (e, so, se) => (e ? rej(new Error(String(se || e.message))) : res({ stdout: so, stderr: se, code: 0 })));
    }),
  },
  fs: {
    exists: async p => { try { await fs.access(inHome(p)); return true; } catch (_) { return false; } },
    mkdir: async (p, o) => { need(); await fs.mkdir(inHome(p), { recursive: !!(o && o.recursive) }); },
    writeFile: async (p, d, enc) => { need(); await fs.writeFile(inHome(p), d, enc || 'utf8'); },
    readdir: async p => (await fs.readdir(inHome(p), { withFileTypes: true })).map(e => ({ name: e.name, isFile: e.isFile(), isDirectory: e.isDirectory(), isSymbolicLink: e.isSymbolicLink() })),
    rm: async p => { need(); await fs.rm(inHome(p)); },
  },
};

// the PC extras run PowerShell, so they're offered on Windows only; on a Mac the board runs like the website, in its own window
contextBridge.exposeInMainWorld('claude', { use: async name => (name === 'desktop' && process.platform === 'win32' ? desktop : null) });
