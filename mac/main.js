const { app, BrowserWindow, ipcMain, shell, Menu } = require('electron');
const path = require('path');
const fs = require('fs');

const dataDir = () => app.getPath('userData');
const dataFile = () => path.join(dataDir(), 'beles-data.json');
const backupDir = () => path.join(dataDir(), 'koshirmeler');

function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

// Read saved data synchronously so the page can render it immediately.
ipcMain.on('store:load', (e) => {
  try { e.returnValue = fs.readFileSync(dataFile(), 'utf8'); } catch { e.returnValue = null; }
});

// Write atomically (temp file + rename) and keep one backup per day, 60 days.
ipcMain.on('store:save', (e, json) => {
  try {
    fs.mkdirSync(dataDir(), { recursive: true });
    const tmp = dataFile() + '.tmp';
    fs.writeFileSync(tmp, json);
    fs.renameSync(tmp, dataFile());
    fs.mkdirSync(backupDir(), { recursive: true });
    fs.writeFileSync(path.join(backupDir(), `beles-${today()}.json`), json);
    const old = fs.readdirSync(backupDir()).filter((f) => f.endsWith('.json')).sort();
    for (const f of old.slice(0, Math.max(0, old.length - 60))) fs.unlinkSync(path.join(backupDir(), f));
    e.returnValue = true;
  } catch (err) {
    e.returnValue = false;
  }
});

ipcMain.on('store:openFolder', () => { shell.openPath(dataDir()); });

function createWindow() {
  const win = new BrowserWindow({
    width: 1280,
    height: 860,
    minWidth: 380,
    minHeight: 500,
    title: 'Белес есеп',
    backgroundColor: '#0d3b4f',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });
  win.loadFile(path.join(__dirname, 'app', 'index.html'));
  // Links to websites open in the normal browser, never inside the app.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https:\/\//.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e) => e.preventDefault());
}

const menu = Menu.buildFromTemplate([
  { role: 'appMenu', label: 'Белес есеп' },
  { label: 'Өңдеу', submenu: [
    { role: 'undo', label: 'Болдырмау' }, { role: 'redo', label: 'Қайталау' }, { type: 'separator' },
    { role: 'cut', label: 'Қию' }, { role: 'copy', label: 'Көшіру' }, { role: 'paste', label: 'Қою' },
    { role: 'selectAll', label: 'Барлығын белгілеу' },
  ] },
  { label: 'Көрініс', submenu: [
    { role: 'reload', label: 'Қайта жүктеу' }, { type: 'separator' },
    { role: 'zoomIn', label: 'Үлкейту' }, { role: 'zoomOut', label: 'Кішірейту' }, { role: 'resetZoom', label: 'Қалыпты өлшем' },
    { type: 'separator' }, { role: 'togglefullscreen', label: 'Толық экран' },
  ] },
  { label: 'Деректер', submenu: [
    { label: 'Деректер бумасын ашу', click: () => shell.openPath(dataDir()) },
  ] },
  { role: 'windowMenu', label: 'Терезе' },
]);

app.whenReady().then(() => {
  Menu.setApplicationMenu(menu);
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
