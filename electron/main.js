const { app, BrowserWindow, BrowserView, ipcMain } = require('electron');
const path = require('path');
const axios = require('axios');

const BACKEND_URL = 'http://localhost:5000';

let mainWindow;
let browserView;

// Navigation and status bar heights
const NAV_HEIGHT = 60;
const STATUS_HEIGHT = 30;

function createWindow() {
    console.log('🚀 Creating Electron window...');
    
    try {
        mainWindow = new BrowserWindow({
            width: 1400,
            height: 900,
            minWidth: 800,
            minHeight: 600,
            webPreferences: {
                nodeIntegration: true,
                contextIsolation: false,
                webSecurity: false
            },
            titleBarStyle: 'default',
            show: false,
            autoHideMenuBar: true,
            backgroundColor: '#1e1e1e'
        });

        console.log('📄 Loading UI file...');
        mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));

        mainWindow.once('ready-to-show', () => {
            mainWindow.show();
            console.log('✅ Electron window ready!');
            
            // Create BrowserView after window is shown
            setTimeout(() => {
                createBrowserView();
            }, 500);
        });

        mainWindow.on('closed', () => {
            console.log('🔴 Window closed');
            if (browserView) {
                mainWindow.removeBrowserView(browserView);
                browserView = null;
            }
            mainWindow = null;
        });

        mainWindow.on('resize', () => {
            updateBrowserViewBounds();
        });

        setupIPC();
        
    } catch (error) {
        console.error('❌ Error creating window:', error);
        throw error;
    }
}

function createBrowserView() {
    try {
        console.log('🌐 Creating BrowserView...');
        
        browserView = new BrowserView({
            webPreferences: {
                nodeIntegration: false,
                contextIsolation: true,
                webSecurity: false,
                sandbox: false
            }
        });

        mainWindow.setBrowserView(browserView);
        updateBrowserViewBounds();

        // Setup BrowserView event listeners
        browserView.webContents.on('did-start-loading', () => {
            console.log('⏳ BrowserView started loading');
            if (mainWindow) {
                mainWindow.webContents.send('loading-started');
            }
        });

        browserView.webContents.on('did-stop-loading', () => {
            const url = browserView.webContents.getURL();
            console.log('✅ BrowserView finished loading:', url);
            if (mainWindow) {
                mainWindow.webContents.send('loading-stopped', url);
            }
        });

        browserView.webContents.on('did-fail-load', (event, errorCode, errorDescription, validatedURL) => {
            console.error('❌ BrowserView failed to load:', {
                errorCode,
                errorDescription,
                url: validatedURL
            });
            if (mainWindow) {
                mainWindow.webContents.send('loading-failed', errorDescription);
            }
        });

        browserView.webContents.on('did-navigate', (event, url) => {
            console.log('🔄 BrowserView navigated to:', url);
            if (mainWindow) {
                mainWindow.webContents.send('did-navigate', url);
            }
        });

        browserView.webContents.on('page-title-updated', (event, title) => {
            console.log('📝 Page title:', title);
            mainWindow.setTitle(`${title} - Unified Browser`);
        });

        console.log('✅ BrowserView created successfully');
        
    } catch (error) {
        console.error('❌ Error creating BrowserView:', error);
    }
}

function updateBrowserViewBounds() {
    if (!browserView || !mainWindow) {
        console.warn('⚠️ Cannot update bounds: browserView or mainWindow is null');
        return;
    }

    try {
        const bounds = mainWindow.getContentBounds();
        const newBounds = {
            x: 0,
            y: NAV_HEIGHT,
            width: bounds.width,
            height: bounds.height - NAV_HEIGHT - STATUS_HEIGHT
        };

        console.log('📐 Updating BrowserView bounds:', newBounds);
        browserView.setBounds(newBounds);
        browserView.setAutoResize({
            width: true,
            height: true
        });
        
    } catch (error) {
        console.error('❌ Error updating BrowserView bounds:', error);
    }
}
function setupIPC() {
    console.log('🔗 Setting up IPC handlers...');
    
    // Navigate to URL
    ipcMain.on('navigate', (event, url) => {
        console.log('🌐 Navigate command received:', url);
        
        if (!browserView) {
            console.error('❌ BrowserView not initialized');
            event.reply('navigation-error', 'BrowserView not ready');
            return;
        }

        try {
            // Add protocol if missing
            if (!url.startsWith('http://') && !url.startsWith('https://')) {
                url = 'https://' + url;
            }

            console.log('➡️ Loading URL in BrowserView:', url);
            browserView.webContents.loadURL(url);
            event.reply('navigation-started', url);
            
        } catch (error) {
            console.error('❌ Navigation error:', error);
            event.reply('navigation-error', error.message);
        }
    });

    // Go back
    ipcMain.on('go-back', (event) => {
        console.log('⬅️ Go back command');
        
        if (!browserView) {
            console.error('❌ BrowserView not initialized');
            return;
        }

        try {
            if (browserView.webContents.canGoBack()) {
                browserView.webContents.goBack();
                console.log('✅ Went back');
            } else {
                console.log('⚠️ Cannot go back - no history');
            }
        } catch (error) {
            console.error('❌ Go back error:', error);
        }
    });

    // Go forward
    ipcMain.on('go-forward', (event) => {
        console.log('➡️ Go forward command');
        
        if (!browserView) {
            console.error('❌ BrowserView not initialized');
            return;
        }

        try {
            if (browserView.webContents.canGoForward()) {
                browserView.webContents.goForward();
                console.log('✅ Went forward');
            } else {
                console.log('⚠️ Cannot go forward - no history');
            }
        } catch (error) {
            console.error('❌ Go forward error:', error);
        }
    });

    // Reload
    ipcMain.on('reload', (event) => {
        console.log('🔄 Reload command');
        
        if (!browserView) {
            console.error('❌ BrowserView not initialized');
            return;
        }

        try {
            browserView.webContents.reload();
            console.log('✅ Page reloaded');
        } catch (error) {
            console.error('❌ Reload error:', error);
        }
    });

    // Get navigation state
    ipcMain.handle('can-go-back', () => {
        if (!browserView) return false;
        return browserView.webContents.canGoBack();
    });

    ipcMain.handle('can-go-forward', () => {
        if (!browserView) return false;
        return browserView.webContents.canGoForward();
    });

    ipcMain.handle('get-url', () => {
        if (!browserView) return '';
        return browserView.webContents.getURL();
    });

    // Take screenshot
    ipcMain.handle('take-screenshot', async () => {
        console.log('📷 Screenshot command');
        
        if (!browserView) {
            console.error('❌ BrowserView not initialized');
            return null;
        }

        try {
            const image = await browserView.webContents.capturePage();
            console.log('✅ Screenshot captured');
            return image.toDataURL();
        } catch (error) {
            console.error('❌ Screenshot error:', error);
            return null;
        }
    });

    // Backend communication
    ipcMain.handle('backend-request', async (event, endpoint, data = {}) => {
        console.log('🔌 Backend request:', endpoint);
        try {
            const response = await axios.post(`${BACKEND_URL}${endpoint}`, data);
            console.log('✅ Backend response received');
            return { success: true, data: response.data };
        } catch (error) {
            console.error('❌ Backend request failed:', error.message);
            return { success: false, error: error.message };
        }
    });

    ipcMain.handle('backend-get', async (event, endpoint) => {
        console.log('🔌 Backend GET:', endpoint);
        try {
            const response = await axios.get(`${BACKEND_URL}${endpoint}`);
            console.log('✅ Backend response received');
            return { success: true, data: response.data };
        } catch (error) {
            console.error('❌ Backend GET failed:', error.message);
            return { success: false, error: error.message };
        }
    });

    console.log('✅ IPC handlers ready');
}

app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});