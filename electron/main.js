const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const path = require('path');
const axios = require('axios');

// Python backend URL
const BACKEND_URL = 'http://localhost:5000';

class UnifiedBrowser {
    constructor() {
        this.mainWindow = null;
        this.isBackendReady = false;
        
        // Initialize app
        this.initializeApp();
    }

    initializeApp() {
        // App event listeners
        app.whenReady().then(() => {
            this.createMainWindow();
            this.setupIPC();
            this.checkBackendConnection();
        });

        app.on('window-all-closed', () => {
            if (process.platform !== 'darwin') {
                app.quit();
            }
        });

        app.on('activate', () => {
            if (BrowserWindow.getAllWindows().length === 0) {
                this.createMainWindow();
            }
        });
    }

    createMainWindow() {
        this.mainWindow = new BrowserWindow({
            width: 1400,
            height: 900,
            minWidth: 800,
            minHeight: 600,
            webPreferences: {
                nodeIntegration: false,
                contextIsolation: true,
                enableRemoteModule: false,
                preload: path.join(__dirname, 'preload.js')
            },
            titleBarStyle: 'hidden',
            titleBarOverlay: {
                color: '#2d3748',
                symbolColor: '#ffffff'
            },
            show: false,
            icon: path.join(__dirname, '../assets/icon.png')
        });

        // Load the main UI
        this.mainWindow.loadFile(path.join(__dirname, 'renderer/index.html'));

        // Show window when ready
        this.mainWindow.once('ready-to-show', () => {
            this.mainWindow.show();
        });

        // Handle external links
        this.mainWindow.webContents.setWindowOpenHandler(({ url }) => {
            shell.openExternal(url);
            return { action: 'deny' };
        });

        // Development tools
        if (process.env.NODE_ENV === 'development') {
            this.mainWindow.webContents.openDevTools();
        }
    }

    setupIPC() {
        // Navigation commands
        ipcMain.handle('navigate', async (event, url) => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/navigate`, { url });
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Go back
        ipcMain.handle('go-back', async () => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/back`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Go forward
        ipcMain.handle('go-forward', async () => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/forward`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Refresh page
        ipcMain.handle('refresh', async () => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/refresh`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Get current page info
        ipcMain.handle('get-page-info', async () => {
            try {
                const response = await axios.get(`${BACKEND_URL}/api/page-info`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Get screenshot
        ipcMain.handle('get-screenshot', async () => {
            try {
                const response = await axios.get(`${BACKEND_URL}/api/screenshot`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Bookmarks
        ipcMain.handle('get-bookmarks', async () => {
            try {
                const response = await axios.get(`${BACKEND_URL}/api/bookmarks`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        ipcMain.handle('add-bookmark', async (event, bookmark) => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/bookmarks`, bookmark);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // History
        ipcMain.handle('get-history', async () => {
            try {
                const response = await axios.get(`${BACKEND_URL}/api/history`);
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Customization
        ipcMain.handle('inject-css', async (event, css) => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/inject-css`, { css });
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        ipcMain.handle('inject-js', async (event, js) => {
            try {
                const response = await axios.post(`${BACKEND_URL}/api/inject-js`, { js });
                return response.data;
            } catch (error) {
                return { success: false, error: error.message };
            }
        });

        // Backend status
        ipcMain.handle('check-backend', async () => {
            return { ready: this.isBackendReady };
        });

        // Window controls
        ipcMain.handle('minimize-window', () => {
            this.mainWindow.minimize();
        });

        ipcMain.handle('maximize-window', () => {
            if (this.mainWindow.isMaximized()) {
                this.mainWindow.unmaximize();
            } else {
                this.mainWindow.maximize();
            }
        });

        ipcMain.handle('close-window', () => {
            this.mainWindow.close();
        });
    }

    async checkBackendConnection() {
        try {
            const response = await axios.get(`${BACKEND_URL}/api/health`);
            this.isBackendReady = response.status === 200;
        } catch (error) {
            this.isBackendReady = false;
            console.error('Backend not ready:', error.message);
            
            // Retry after 2 seconds
            setTimeout(() => this.checkBackendConnection(), 2000);
        }

        // Notify renderer about backend status
        if (this.mainWindow) {
            this.mainWindow.webContents.send('backend-status', this.isBackendReady);
        }
    }
}

// Initialize the application
new UnifiedBrowser();