/**
 * Hamburger Menu Component
 * Features:
 * - History management (view, search, clear)
 * - Settings (theme, AI model, domains)
 * - Bookmarks management
 * - Quick actions
 * - Modern UI with animations
 */

class HamburgerMenu {
    constructor(container) {
        this.container = document.querySelector(container) || document.body;
        this.isOpen = false;
        this.currentTab = 'quick-actions';
        this.history = [];
        this.menuButton = null;
        this.menuDropdown = null;
        this.settings = {
            theme: 'dark',
            aiModel: 'openai/gpt-3.5-turbo',
            darkMode: true,
            enableNotifications: true
        };
        
        console.log('📋 HamburgerMenu constructor called with container:', container);
        this.init();
    }

    init() {
        try {
            console.log('📋 Initializing HamburgerMenu...');
            this.getOrCreateMenuButton();
            console.log('✅ Menu button ready:', this.menuButton?.id);
            
            this.createMenuDropdown();
            console.log('✅ Menu dropdown created:', this.menuDropdown?.id);
            
            this.attachEventListeners();
            console.log('✅ Event listeners attached');
            
            this.loadHistory();
            console.log('✅ History loaded:', this.history.length, 'items');
            
            this.loadSettings();
            console.log('✅ Settings loaded');
            
            console.log('✅ HamburgerMenu fully initialized');
        } catch (error) {
            console.error('❌ Error initializing HamburgerMenu:', error);
        }
    }

    getOrCreateMenuButton() {
        // Try to find existing menu button in navbar
        let button = document.getElementById('menu-btn');
        
        console.log('📋 Looking for menu button with ID menu-btn...');
        console.log('📋 Found:', !!button);
        
        if (!button) {
            console.log('⚠️ Menu button not found, creating one...');
            // Create new hamburger button if it doesn't exist
            button = document.createElement('button');
            button.id = 'menu-btn';
            button.className = 'action-button';
            button.title = 'Menu (Settings & History)';
            button.innerHTML = '<i class="fas fa-bars"></i>';
            
            // Add to navbar at the end
            const navbar = document.querySelector('.navbar') || document.querySelector('#nav-bar');
            console.log('📋 Navbar found:', !!navbar);
            if (navbar) {
                navbar.appendChild(button);
                console.log('✅ Menu button created and added to navbar');
            } else {
                console.error('❌ Could not find navbar!');
                document.body.appendChild(button);
            }
        } else {
            console.log('✅ Found existing menu button');
        }
        
        this.menuButton = button;
        console.log('📋 menuButton set to:', this.menuButton.id, this.menuButton.className);
    }

    createMenuDropdown() {
        const menu = document.createElement('div');
        menu.id = 'hamburger-menu';
        menu.className = 'hamburger-menu hidden';
        
        menu.innerHTML = `
            <div class="hamburger-menu-content">
                <!-- Header -->
                <div class="hamburger-header">
                    <h2>Menu</h2>
                    <button class="hamburger-close" title="Close">✕</button>
                </div>

                <!-- Tabs Navigation -->
                <div class="hamburger-tabs">
                    <button class="tab-btn active" data-tab="quick-actions">⚡ Quick</button>
                    <button class="tab-btn" data-tab="history">📋 History</button>
                    <button class="tab-btn" data-tab="settings">⚙️ Settings</button>
                    <button class="tab-btn" data-tab="bookmarks">🔖 Bookmarks</button>
                </div>

                <!-- Tab Contents -->
                <div class="hamburger-tabs-content">
                    <!-- Quick Actions Tab -->
                    <div class="tab-content active" data-tab="quick-actions">
                        <div class="quick-actions">
                            <button class="quick-action-btn" data-action="home">
                                <span>🏠</span>
                                <span>Home</span>
                            </button>
                            <button class="quick-action-btn" data-action="reload">
                                <span>🔄</span>
                                <span>Reload</span>
                            </button>
                            <button class="quick-action-btn" data-action="screenshot">
                                <span>📷</span>
                                <span>Screenshot</span>
                            </button>
                            <button class="quick-action-btn" data-action="clear-cache">
                                <span>🗑️</span>
                                <span>Clear Cache</span>
                            </button>
                            <button class="quick-action-btn" data-action="dev-tools">
                                <span>🛠️</span>
                                <span>Dev Tools</span>
                            </button>
                        </div>
                    </div>

                    <!-- History Tab -->
                    <div class="tab-content" data-tab="history">
                        <div class="history-container">
                            <div class="history-search">
                                <input 
                                    type="text" 
                                    placeholder="Search history..." 
                                    class="history-search-input"
                                    id="history-search"
                                >
                            </div>
                            <div class="history-list scrollbar-thin" id="history-list">
                                <div class="empty-state">No history yet</div>
                            </div>
                            <div class="history-actions">
                                <button class="history-btn danger" id="clear-history">Clear History</button>
                            </div>
                        </div>
                    </div>

                    <!-- Settings Tab -->
                    <div class="tab-content" data-tab="settings">
                        <div class="settings-container">
                            <div class="settings-group">
                                <label>Theme</label>
                                <select class="settings-select" id="theme-select">
                                    <option value="dark">Dark</option>
                                    <option value="light">Light</option>
                                    <option value="auto">Auto</option>
                                </select>
                            </div>

                            <div class="settings-group">
                                <label>AI Model</label>
                                <select class="settings-select" id="ai-model-select">
                                    <option value="openai/gpt-3.5-turbo">GPT-3.5 Turbo</option>
                                    <option value="openai/gpt-4">GPT-4</option>
                                    <option value="openai/gpt-4o">GPT-4 Omni</option>
                                </select>
                            </div>

                            <div class="settings-group">
                                <label class="checkbox-label">
                                    <input type="checkbox" id="notifications-toggle" checked>
                                    <span>Enable Notifications</span>
                                </label>
                            </div>

                            <div class="settings-divider"></div>

                            <div class="settings-info">
                                <h4>Security Settings</h4>
                                <button class="settings-btn" id="manage-domains">
                                    Manage Allowed Domains
                                </button>
                                <button class="settings-btn" id="view-security">
                                    View Security Log
                                </button>
                            </div>

                            <div class="settings-divider"></div>

                            <div class="settings-info">
                                <h4>About</h4>
                                <p>Unified Browser v1.0.0</p>
                                <p class="text-xs text-gray-500">Powered by Electron & Python</p>
                            </div>
                        </div>
                    </div>

                    <!-- Bookmarks Tab -->
                    <div class="tab-content" data-tab="bookmarks">
                        <div class="bookmarks-container">
                            <div class="bookmarks-actions">
                                <button class="bookmarks-btn primary" id="add-bookmark">
                                    + Add Current Page
                                </button>
                            </div>
                            <div class="bookmarks-list scrollbar-thin" id="bookmarks-list">
                                <div class="empty-state">No bookmarks yet</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Add to document
        document.body.appendChild(menu);
        this.menuDropdown = menu;
        console.log('✅ Menu dropdown added to DOM:', menu.id);
    }

    attachEventListeners() {
        try {
            console.log('📋 [ATTACH] Attaching event listeners...');
            
            // Menu button toggle - PRIMARY METHOD
            if (this.menuButton) {
                console.log('📋 [ATTACH] Button found, attaching handlers:', this.menuButton.id);
                
                // Method 1: onclick (most reliable)
                const self = this;
                this.menuButton.onclick = function(e) {
                    console.log('⚡ [CLICK] onclick handler fired!');
                    e.preventDefault();
                    e.stopPropagation();
                    console.log('⚡ [CLICK] Toggling menu, current state:', self.isOpen);
                    self.toggleMenu();
                };
                
                // Method 2: addEventListener (backup)
                this.menuButton.addEventListener('click', function(e) {
                    console.log('⚡ [CLICK] addEventListener handler fired!');
                    e.preventDefault();
                    e.stopPropagation();
                    self.toggleMenu();
                });
                
                console.log('✅ [ATTACH] Button click handlers attached');
            } else {
                console.error('❌ [ATTACH] Menu button not found!');
                // Try to find it again
                const retry = document.getElementById('menu-btn');
                console.error('❌ [ATTACH] Retry search for menu-btn:', !!retry);
            }

            // Close menu button
            const closeBtn = document.querySelector('.hamburger-close');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => this.closeMenu());
            }

            // Tab switching
            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    console.log('📋 Tab clicked:', e.target.dataset.tab);
                    this.switchTab(e.target.dataset.tab);
                });
            });

            // Quick actions
            document.querySelectorAll('.quick-action-btn').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const action = e.currentTarget.dataset.action;
                    console.log('📋 Quick action:', action);
                    this.handleQuickAction(action);
                });
            });

            // History search
            const historySearch = document.getElementById('history-search');
            if (historySearch) {
                historySearch.addEventListener('input', (e) => this.filterHistory(e.target.value));
            }

            // Clear history
            const clearHistoryBtn = document.getElementById('clear-history');
            if (clearHistoryBtn) {
                clearHistoryBtn.addEventListener('click', () => this.clearHistory());
            }

            // Settings
            document.getElementById('theme-select')?.addEventListener('change', (e) => this.changeSetting('theme', e.target.value));
            document.getElementById('ai-model-select')?.addEventListener('change', (e) => this.changeSetting('aiModel', e.target.value));
            document.getElementById('notifications-toggle')?.addEventListener('change', (e) => this.changeSetting('enableNotifications', e.target.checked));
            
            // Settings buttons
            document.getElementById('manage-domains')?.addEventListener('click', () => this.showDomainsDialog());
            document.getElementById('view-security')?.addEventListener('click', () => this.showSecurityLog());

            // Bookmarks
            document.getElementById('add-bookmark')?.addEventListener('click', () => this.addBookmark());

            // Close menu when clicking outside
            document.addEventListener('click', (e) => {
                if (this.isOpen && !e.target.closest('#hamburger-menu') && !e.target.closest('#menu-btn')) {
                    console.log('📋 Clicked outside menu, closing');
                    this.closeMenu();
                }
            });

            console.log('✅ All event listeners attached');
        } catch (error) {
            console.error('❌ Error attaching event listeners:', error);
        }
    }

    toggleMenu() {
        console.log('� [TOGGLE] Toggle called, current isOpen:', this.isOpen);
        console.log('🔄 [TOGGLE] menuDropdown exists:', !!this.menuDropdown);
        if (this.isOpen) {
            console.log('🔄 [TOGGLE] Currently open, closing...');
            this.closeMenu();
        } else {
            console.log('🔄 [TOGGLE] Currently closed, opening...');
            this.openMenu();
        }
    }

    openMenu() {
        console.log('▶️  [OPEN] Opening menu...');
        console.log('▶️  [OPEN] menuDropdown:', this.menuDropdown);
        console.log('▶️  [OPEN] menuDropdown ID:', this.menuDropdown?.id);
        console.log('▶️  [OPEN] menuDropdown className before:', this.menuDropdown?.className);
        
        if (!this.menuDropdown) {
            console.error('❌ [OPEN] Menu dropdown element not found!');
            // Try to find it
            const found = document.getElementById('hamburger-menu');
            console.error('❌ [OPEN] Searched for #hamburger-menu:', !!found);
            if (found) {
                console.log('▶️  [OPEN] Found menu! Using it instead');
                this.menuDropdown = found;
            } else {
                return;
            }
        }
        
        console.log('▶️  [OPEN] Removing hidden class...');
        this.menuDropdown.classList.remove('hidden');
        console.log('▶️  [OPEN] Hidden class removed');
        console.log('▶️  [OPEN] menuDropdown className after:', this.menuDropdown?.className);
        
        this.menuButton?.classList.add('active');
        this.isOpen = true;
        
        // Verify it's actually visible
        const hasHiddenClass = this.menuDropdown.classList.contains('hidden');
        const displayStyle = window.getComputedStyle(this.menuDropdown).display;
        console.log('✅ [OPEN] Menu opened - has hidden class:', hasHiddenClass, 'computed display:', displayStyle);
    }

    closeMenu() {
        console.log('⏹️  [CLOSE] Closing menu...');
        if (this.menuDropdown) {
            console.log('⏹️  [CLOSE] Adding hidden class...');
            this.menuDropdown.classList.add('hidden');
            console.log('⏹️  [CLOSE] Hidden class added');
        } else {
            console.error('❌ [CLOSE] menuDropdown not found');
        }
        this.menuButton?.classList.remove('active');
        this.isOpen = false;
        console.log('✅ [CLOSE] Menu closed, isOpen now:', this.isOpen);
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tabName);
        });

        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.toggle('active', content.dataset.tab === tabName);
        });

        this.currentTab = tabName;

        // Load content for specific tabs
        if (tabName === 'history') {
            this.renderHistory();
        } else if (tabName === 'bookmarks') {
            this.renderBookmarks();
        }
    }

    handleQuickAction(action) {
        const { ipcRenderer } = window;
        
        switch(action) {
            case 'home':
                if (ipcRenderer) ipcRenderer.send('go-home');
                break;
            case 'reload':
                if (ipcRenderer) ipcRenderer.send('reload');
                break;
            case 'screenshot':
                this.takeScreenshot();
                break;
            case 'clear-cache':
                if (confirm('Clear browser cache? This cannot be undone.')) {
                    // Clear local storage and cache
                    localStorage.clear();
                    sessionStorage.clear();
                    alert('Cache cleared');
                }
                break;
            case 'dev-tools':
                if (ipcRenderer) ipcRenderer.send('open-dev-tools');
                break;
        }
        
        this.closeMenu();
    }

    async takeScreenshot() {
        try {
            const { ipcRenderer } = window;
            if (!ipcRenderer) {
                alert('Screenshot not available');
                return;
            }

            const screenshot = await ipcRenderer.invoke('take-screenshot');
            if (screenshot) {
                // Create download link
                const link = document.createElement('a');
                link.href = screenshot;
                link.download = `screenshot-${Date.now()}.png`;
                link.click();
                alert('Screenshot saved!');
            }
        } catch (error) {
            console.error('Screenshot error:', error);
            alert('Failed to take screenshot');
        }
    }

    addHistory(url, title = '') {
        const entry = {
            url,
            title: title || url,
            timestamp: new Date().toLocaleString(),
            time: Date.now()
        };

        // Add to beginning and keep last 100 entries
        this.history.unshift(entry);
        this.history = this.history.slice(0, 100);

        this.saveHistory();
    }

    loadHistory() {
        try {
            const saved = localStorage.getItem('browser-history');
            this.history = saved ? JSON.parse(saved) : [];
        } catch (error) {
            console.error('Error loading history:', error);
            this.history = [];
        }
    }

    saveHistory() {
        try {
            localStorage.setItem('browser-history', JSON.stringify(this.history));
        } catch (error) {
            console.error('Error saving history:', error);
        }
    }

    renderHistory() {
        const historyList = document.getElementById('history-list');
        if (!historyList) {
            console.error('❌ History list element not found');
            return;
        }

        if (this.history.length === 0) {
            historyList.innerHTML = '<div class="empty-state">No history yet</div>';
            return;
        }

        // Sort history by timestamp (most recent first)
        const sortedHistory = [...this.history].sort((a, b) => (b.time || 0) - (a.time || 0));

        historyList.innerHTML = sortedHistory.map((entry, index) => `
            <div class="history-item" data-url="${this.escapeHtml(entry.url)}">
                <div class="history-item-content">
                    <div class="history-item-title">${this.escapeHtml(entry.title)}</div>
                    <div class="history-item-url">${this.escapeHtml(entry.url)}</div>
                    <div class="history-item-time">${entry.timestamp}</div>
                </div>
                <div class="history-item-actions">
                    <button class="history-item-btn visit" title="Visit">
                        ↗️
                    </button>
                    <button class="history-item-btn delete" title="Delete">
                        🗑️
                    </button>
                </div>
            </div>
        `).join('');

        // Attach event listeners to history items
        document.querySelectorAll('.history-item').forEach(item => {
            // Make entire item clickable
            item.style.cursor = 'pointer';
            item.addEventListener('click', (e) => {
                if (!e.target.closest('.history-item-btn')) {
                    const url = item.dataset.url;
                    console.log('📋 Navigating to history item:', url);
                    const { ipcRenderer } = window;
                    if (ipcRenderer) {
                        ipcRenderer.send('navigate', url);
                        this.closeMenu();
                    }
                }
            });
        });

        // Visit button
        document.querySelectorAll('.history-item-btn.visit').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const url = btn.closest('.history-item').dataset.url;
                console.log('📋 Visiting history item:', url);
                const { ipcRenderer } = window;
                if (ipcRenderer) {
                    ipcRenderer.send('navigate', url);
                    this.closeMenu();
                }
            });
        });

        // Delete button
        document.querySelectorAll('.history-item-btn.delete').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const url = btn.closest('.history-item').dataset.url;
                this.history = this.history.filter(entry => entry.url !== url);
                this.saveHistory();
                this.renderHistory();
            });
        });

        console.log('✅ History rendered with', sortedHistory.length, 'items');
    }

    filterHistory(query) {
        const historyList = document.getElementById('history-list');
        const items = historyList.querySelectorAll('.history-item');

        items.forEach(item => {
            const text = item.textContent.toLowerCase();
            item.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
        });
    }

    clearHistory() {
        if (confirm('Clear all browsing history? This cannot be undone.')) {
            this.history = [];
            this.saveHistory();
            this.renderHistory();
        }
    }

    addBookmark() {
        const { ipcRenderer } = window;
        if (!ipcRenderer) {
            alert('Bookmarks not available');
            return;
        }

        ipcRenderer.invoke('get-url').then(url => {
            if (!url) {
                alert('No page to bookmark');
                return;
            }

            const title = prompt('Bookmark title:', url);
            if (!title) return;

            const bookmark = {
                url,
                title,
                timestamp: new Date().toLocaleString()
            };

            let bookmarks = JSON.parse(localStorage.getItem('browser-bookmarks') || '[]');
            bookmarks.push(bookmark);
            localStorage.setItem('browser-bookmarks', JSON.stringify(bookmarks));

            alert('Bookmark added!');
            this.renderBookmarks();
        });
    }

    renderBookmarks() {
        const bookmarksList = document.getElementById('bookmarks-list');
        if (!bookmarksList) return;

        const bookmarks = JSON.parse(localStorage.getItem('browser-bookmarks') || '[]');

        if (bookmarks.length === 0) {
            bookmarksList.innerHTML = '<div class="empty-state">No bookmarks yet</div>';
            return;
        }

        bookmarksList.innerHTML = bookmarks.map((bookmark, index) => `
            <div class="bookmark-item">
                <div class="bookmark-content">
                    <div class="bookmark-title">${this.escapeHtml(bookmark.title)}</div>
                    <div class="bookmark-url">${this.escapeHtml(bookmark.url)}</div>
                </div>
                <div class="bookmark-actions">
                    <button class="bookmark-btn visit" title="Visit" data-url="${this.escapeHtml(bookmark.url)}">
                        ↗️
                    </button>
                    <button class="bookmark-btn delete" title="Delete" data-index="${index}">
                        🗑️
                    </button>
                </div>
            </div>
        `).join('');

        // Event listeners
        document.querySelectorAll('.bookmark-btn.visit').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const { ipcRenderer } = window;
                if (ipcRenderer) ipcRenderer.send('navigate', e.target.dataset.url);
                this.closeMenu();
            });
        });

        document.querySelectorAll('.bookmark-btn.delete').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const index = parseInt(e.target.dataset.index);
                let bookmarks = JSON.parse(localStorage.getItem('browser-bookmarks') || '[]');
                bookmarks.splice(index, 1);
                localStorage.setItem('browser-bookmarks', JSON.stringify(bookmarks));
                this.renderBookmarks();
            });
        });
    }

    loadSettings() {
        try {
            const saved = localStorage.getItem('browser-settings');
            if (saved) {
                this.settings = { ...this.settings, ...JSON.parse(saved) };
            }
        } catch (error) {
            console.error('Error loading settings:', error);
        }
    }

    changeSetting(key, value) {
        this.settings[key] = value;
        localStorage.setItem('browser-settings', JSON.stringify(this.settings));
        
        // Apply theme if changed
        if (key === 'theme') {
            this.applyTheme(value);
        }
    }

    applyTheme(theme) {
        const html = document.documentElement;
        if (theme === 'dark') {
            html.style.colorScheme = 'dark';
        } else if (theme === 'light') {
            html.style.colorScheme = 'light';
        }
    }

    showDomainsDialog() {
        const { ipcRenderer } = window;
        if (!ipcRenderer) {
            alert('Domain management not available');
            return;
        }

        ipcRenderer.invoke('backend-get', '/api/security-info').then(result => {
            if (result.success) {
                const domains = result.data.config.allowed_domains;
                alert(`Allowed Domains (${domains.length}):\n\n${domains.join('\n')}`);
            }
        });
    }

    showSecurityLog() {
        const { ipcRenderer } = window;
        if (!ipcRenderer) {
            alert('Security log not available');
            return;
        }

        ipcRenderer.invoke('backend-get', '/api/security-info').then(result => {
            if (result.success && result.data.recent_actions) {
                const actions = result.data.recent_actions;
                const log = actions.map(a => `${new Date(a.timestamp * 1000).toLocaleString()} - ${a.action} (${a.status})`).join('\n');
                alert(`Recent Security Events:\n\n${log || 'No events logged'}`);
            }
        });
    }

    saveSettings() {
        localStorage.setItem('browser-settings', JSON.stringify(this.settings));
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    // Test/Debug methods
    test_menuExists() {
        console.log('Menu test - dropdown exists:', !!this.menuDropdown);
        console.log('Menu test - button exists:', !!this.menuButton);
        return !!this.menuDropdown && !!this.menuButton;
    }
    
    test_openMenu() {
        console.log('Test - forcing menu open');
        this.openMenu();
        return this.isOpen;
    }
    
    test_closeMenu() {
        console.log('Test - forcing menu close');
        this.closeMenu();
        return !this.isOpen;
    }
}

// Make available globally
window.HamburgerMenu = HamburgerMenu;
