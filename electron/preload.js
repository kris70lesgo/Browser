const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
    // Navigation
    navigate: (url) => ipcRenderer.invoke('navigate', url),
    goBack: () => ipcRenderer.invoke('go-back'),
    goForward: () => ipcRenderer.invoke('go-forward'),
    refresh: () => ipcRenderer.invoke('refresh'),
    
    // Page info
    getPageInfo: () => ipcRenderer.invoke('get-page-info'),
    getScreenshot: () => ipcRenderer.invoke('get-screenshot'),
    
    // Bookmarks
    getBookmarks: () => ipcRenderer.invoke('get-bookmarks'),
    addBookmark: (bookmark) => ipcRenderer.invoke('add-bookmark', bookmark),
    
    // History
    getHistory: () => ipcRenderer.invoke('get-history'),
    
    // Customization
    injectCSS: (css) => ipcRenderer.invoke('inject-css', css),
    injectJS: (js) => ipcRenderer.invoke('inject-js', js),
    
    // Backend status
    checkBackend: () => ipcRenderer.invoke('check-backend'),
    
    // Window controls
    minimizeWindow: () => ipcRenderer.invoke('minimize-window'),
    maximizeWindow: () => ipcRenderer.invoke('maximize-window'),
    closeWindow: () => ipcRenderer.invoke('close-window'),
    
    // Event listeners
    onBackendStatus: (callback) => ipcRenderer.on('backend-status', callback),
    removeAllListeners: (channel) => ipcRenderer.removeAllListeners(channel)
});