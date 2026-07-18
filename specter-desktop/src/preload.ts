import { contextBridge, ipcRenderer } from 'electron';

// Expose safe, specific APIs to the renderer process
contextBridge.exposeInMainWorld('specterAPI', {
  getSystemStatus: () => ipcRenderer.invoke('get-system-status'),
  onKernelMessage: (callback: (event: any, message: any) => void) => {
    ipcRenderer.on('kernel-message', callback);
  }
});

console.log('[Preload] Specter Desktop Context Bridge loaded.');
