const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('belesStore', {
  load: () => ipcRenderer.sendSync('store:load'),
  save: (json) => ipcRenderer.sendSync('store:save', json),
  openFolder: () => ipcRenderer.send('store:openFolder'),
});
