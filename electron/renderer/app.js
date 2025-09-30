// Unified Browser Frontend Application
class UnifiedBrowserApp {
    constructor() {
        this.currentUrl = '';
        this.backendReady = false;
        this.isLoading = false;
        
        this.initializeApp();
        this.setupEventListeners();
        this.checkBackendStatus();
    }

    initializeApp() {
        console.log('Initializing Unified Browser App...');
        
        // Elements
        this.elements = {
            // Navigation
            backBtn: document.getElementById('back-btn'),
            forwardBtn: document.getElementById('forward-btn'),
            refreshBtn: document.getElementById('refresh-btn'),
            urlInput: document.getElementById('url-input'),
            goBtn: document.getElementById('go-btn'),
            
            // Tools
            bookmarkBtn: document.getElementById('bookmark-btn'),
            historyBtn: document.getElementById('history-btn'),
            customizeBtn: document.getElementById('customize-btn'),
            
            // Content
            welcomeScreen: document.getElementById('welcome-screen'),
            contentFrame: document.getElementById('content-frame'),
            screenshotContainer: document.getElementById('screenshot-container'),
            screenshotImg: document.getElementById('screenshot-img'),
            
            // Status
            backendStatus: document.getElementById('backend-status'),
            backendText: document.getElementById('backend-text'),
            pageInfo: document.getElementById('page-info'),
            loadingSpinner: document.getElementById('loading-spinner'),
            
            // Sidebar
            sidebar: document.getElementById('sidebar'),
            sidebarTitle: document.getElementById('sidebar-title'),
            sidebarContent: document.getElementById('sidebar-content'),
            closeSidebar: document.getElementById('close-sidebar'),
            
            // Modal
            customizeModal: document.getElementById('customize-modal'),
            closeCustomizeModal: document.getElementById('close-customize-modal'),
            
            // Window controls
            minimizeBtn: document.getElementById('minimize-btn'),
            maximizeBtn: document.getElementById('maximize-btn'),
            closeBtn: document.getElementById('close-btn')
        };
    }

    setupEventListeners() {
        // Navigation
        this.elements.backBtn.addEventListener('click', () => this.goBack());
        this.elements.forwardBtn.addEventListener('click', () => this.goForward());
        this.elements.refreshBtn.addEventListener('click', () => this.refresh());
        this.elements.goBtn.addEventListener('click', () => this.navigate());
        
        this.elements.urlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.navigate();
            }
        });

        // Tools
        this.elements.bookmarkBtn.addEventListener('click', () => this.addBookmark());
        this.elements.historyBtn.addEventListener('click', () => this.showHistory());
        this.elements.customizeBtn.addEventListener('click', () => this.showCustomizeModal());

        // Sidebar
        this.elements.closeSidebar.addEventListener('click', () => this.hideSidebar());

        // Modal
        this.elements.closeCustomizeModal.addEventListener('click', () => this.hideCustomizeModal());

        // Customization tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.switchTab(e.target.dataset.tab));
        });

        // Apply buttons
        document.getElementById('apply-css').addEventListener('click', () => this.applyCustomCSS());
        document.getElementById('apply-js').addEventListener('click', () => this.applyCustomJS());

        // Window controls
        this.elements.minimizeBtn.addEventListener('click', () => window.electronAPI.minimizeWindow());
        this.elements.maximizeBtn.addEventListener('click', () => window.electronAPI.maximizeWindow());
        this.elements.closeBtn.addEventListener('click', () => window.electronAPI.closeWindow());

        // Backend status listener
        window.electronAPI.onBackendStatus((event, ready) => {
            this.updateBackendStatus(ready);
        });

        // Click outside modal to close
        this.elements.customizeModal.addEventListener('click', (e) => {
            if (e.target === this.elements.customizeModal) {
                this.hideCustomizeModal();
            }
        });
    }

    async checkBackendStatus() {
        try {
            const result = await window.electronAPI.checkBackend();
            this.updateBackendStatus(result.ready);
            
            // Keep checking until backend is ready
            if (!result.ready) {
                setTimeout(() => this.checkBackendStatus(), 2000);
            }
        } catch (error) {
            console.error('Error checking backend:', error);
            this.updateBackendStatus(false);
            setTimeout(() => this.checkBackendStatus(), 2000);
        }
    }

    updateBackendStatus(ready) {
        this.backendReady = ready;
        this.elements.backendText.textContent = ready ? 'Connected' : 'Connecting...';
        this.elements.backendStatus.style.color = ready ? '#48bb78' : '#ed8936';
        
        // Enable/disable navigation buttons
        this.elements.goBtn.disabled = !ready;
        this.elements.refreshBtn.disabled = !ready;
    }

    setLoading(loading) {
        this.isLoading = loading;
        this.elements.loadingSpinner.style.display = loading ? 'block' : 'none';
        this.elements.pageInfo.textContent = loading ? 'Loading...' : 'Ready';
        
        // Disable buttons during loading
        this.elements.goBtn.disabled = loading || !this.backendReady;
        this.elements.refreshBtn.disabled = loading || !this.backendReady;
    }

    async navigate(url = null) {
        if (!this.backendReady) {
            this.showError('Backend not ready');
            return;
        }

        const targetUrl = url || this.elements.urlInput.value.trim();
        if (!targetUrl) return;

        // Add protocol if missing
        let fullUrl = targetUrl;
        if (!fullUrl.startsWith('http://') && !fullUrl.startsWith('https://')) {
            fullUrl = 'https://' + fullUrl;
        }

        this.setLoading(true);
        this.hideWelcomeScreen();

        try {
            const result = await window.electronAPI.navigate(fullUrl);
            
            if (result.success) {
                this.currentUrl = fullUrl;
                this.elements.urlInput.value = fullUrl;
                this.updatePageInfo(result);
                this.displayContent(result);
            } else {
                this.showError(result.error || 'Failed to navigate');
            }
        } catch (error) {
            this.showError('Navigation failed: ' + error.message);
        } finally {
            this.setLoading(false);
        }
    }

    async goBack() {
        if (!this.backendReady) return;

        this.setLoading(true);
        try {
            const result = await window.electronAPI.goBack();
            if (result.success) {
                this.updatePageInfo(result);
                this.displayContent(result);
            }
        } catch (error) {
            this.showError('Failed to go back: ' + error.message);
        } finally {
            this.setLoading(false);
        }
    }

    async goForward() {
        if (!this.backendReady) return;

        this.setLoading(true);
        try {
            const result = await window.electronAPI.goForward();
            if (result.success) {
                this.updatePageInfo(result);
                this.displayContent(result);
            }
        } catch (error) {
            this.showError('Failed to go forward: ' + error.message);
        } finally {
            this.setLoading(false);
        }
    }

    async refresh() {
        if (!this.backendReady) return;

        this.setLoading(true);
        try {
            const result = await window.electronAPI.refresh();
            if (result.success) {
                this.updatePageInfo(result);
                this.displayContent(result);
            }
        } catch (error) {
            this.showError('Failed to refresh: ' + error.message);
        } finally {
            this.setLoading(false);
        }
    }

    updatePageInfo(result) {
        if (result.title) {
            document.title = `${result.title} - Unified Browser`;
            this.elements.pageInfo.textContent = result.title;
        }
        
        if (result.url) {
            this.currentUrl = result.url;
            this.elements.urlInput.value = result.url;
        }

        // Update navigation button states
        this.elements.backBtn.disabled = !result.can_go_back;
        this.elements.forwardBtn.disabled = !result.can_go_forward;
    }

    displayContent(result) {
        // Hide all content containers
        this.elements.contentFrame.style.display = 'none';
        this.elements.screenshotContainer.style.display = 'none';

        if (result.screenshot) {
            // Show screenshot for problematic sites
            this.elements.screenshotImg.src = `data:image/png;base64,${result.screenshot}`;
            this.elements.screenshotContainer.style.display = 'flex';
        } else if (result.content && this.canUseIframe(result.url)) {
            // Show iframe for compatible content
            this.elements.contentFrame.src = result.url;
            this.elements.contentFrame.style.display = 'block';
        } else {
            // Fallback to screenshot
            this.getScreenshot();
        }
    }

    canUseIframe(url) {
        // List of domains known to block iframe embedding
        const blockedDomains = [
            'google.com',
            'youtube.com',
            'facebook.com',
            'twitter.com',
            'instagram.com',
            'linkedin.com'
        ];
        
        return !blockedDomains.some(domain => url.includes(domain));
    }

    async getScreenshot() {
        try {
            const result = await window.electronAPI.getScreenshot();
            if (result.success && result.screenshot) {
                this.elements.screenshotImg.src = `data:image/png;base64,${result.screenshot}`;
                this.elements.screenshotContainer.style.display = 'flex';
            }
        } catch (error) {
            console.error('Failed to get screenshot:', error);
        }
    }

    hideWelcomeScreen() {
        this.elements.welcomeScreen.style.display = 'none';
    }

    showError(message) {
        this.elements.pageInfo.textContent = `Error: ${message}`;
        this.elements.pageInfo.style.color = '#e53e3e';
        
        setTimeout(() => {
            this.elements.pageInfo.style.color = '';
            this.elements.pageInfo.textContent = 'Ready';
        }, 5000);
    }

    // Bookmark functionality
    async addBookmark() {
        if (!this.currentUrl) return;

        try {
            const title = document.title.replace(' - Unified Browser', '') || this.currentUrl;
            const result = await window.electronAPI.addBookmark({
                url: this.currentUrl,
                title: title
            });

            if (result.success) {
                this.showSuccess('Bookmark added');
            } else {
                this.showError('Failed to add bookmark');
            }
        } catch (error) {
            this.showError('Failed to add bookmark: ' + error.message);
        }
    }

    async showHistory() {
        try {
            const result = await window.electronAPI.getHistory();
            if (result.success) {
                this.showSidebar('History', this.renderHistory(result.history));
            }
        } catch (error) {
            this.showError('Failed to load history: ' + error.message);
        }
    }

    renderHistory(history) {
        if (!history || history.length === 0) {
            return '<p>No history found</p>';
        }

        return history.map(item => `
            <div class="list-item" onclick="navigateToUrl('${item.url}')">
                <div class="list-item-title">${item.title || 'Untitled'}</div>
                <div class="list-item-url">${item.url}</div>
            </div>
        `).join('');
    }

    showSidebar(title, content) {
        this.elements.sidebarTitle.textContent = title;
        this.elements.sidebarContent.innerHTML = content;
        this.elements.sidebar.style.display = 'flex';
    }

    hideSidebar() {
        this.elements.sidebar.style.display = 'none';
    }

    showCustomizeModal() {
        this.elements.customizeModal.style.display = 'flex';
    }

    hideCustomizeModal() {
        this.elements.customizeModal.style.display = 'none';
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tabName);
        });

        // Update tab panels
        document.querySelectorAll('.tab-panel').forEach(panel => {
            panel.classList.toggle('active', panel.id === `${tabName}-panel`);
        });
    }

    async applyCustomCSS() {
        const css = document.getElementById('custom-css').value;
        if (!css.trim()) return;

        try {
            const result = await window.electronAPI.injectCSS(css);
            if (result.success) {
                this.showSuccess('CSS applied successfully');
            } else {
                this.showError('Failed to apply CSS');
            }
        } catch (error) {
            this.showError('Failed to apply CSS: ' + error.message);
        }
    }

    async applyCustomJS() {
        const js = document.getElementById('custom-js').value;
        if (!js.trim()) return;

        try {
            const result = await window.electronAPI.injectJS(js);
            if (result.success) {
                this.showSuccess('JavaScript applied successfully');
            } else {
                this.showError('Failed to apply JavaScript');
            }
        } catch (error) {
            this.showError('Failed to apply JavaScript: ' + error.message);
        }
    }

    showSuccess(message) {
        this.elements.pageInfo.textContent = message;
        this.elements.pageInfo.style.color = '#48bb78';
        
        setTimeout(() => {
            this.elements.pageInfo.style.color = '';
            this.elements.pageInfo.textContent = 'Ready';
        }, 3000);
    }
}

// Global functions for HTML onclick handlers
window.navigateToUrl = function(url) {
    if (window.browserApp) {
        window.browserApp.navigate(url);
    }
};

window.refreshPage = function() {
    if (window.browserApp) {
        window.browserApp.refresh();
    }
};

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.browserApp = new UnifiedBrowserApp();
});