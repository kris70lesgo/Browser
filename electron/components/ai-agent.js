/**
 * AI Agent for Browser Control
 * Handles natural language commands and converts them to browser actions
 */

class BrowserAIAgent {
    constructor() {
        this.isProcessing = false;
        this.currentPage = '';
        this.commandHistory = [];
    }

    /**
     * Process natural language command
     * Examples: "open strip website", "search machine learning", "go back"
     */
    async processCommand(userInput, pageContent = '') {
        console.log('🤖 [AGENT] Processing command:', userInput);
        
        if (this.isProcessing) {
            console.warn('⚠️ [AGENT] Already processing a command');
            return { success: false, message: 'Already processing...' };
        }

        this.isProcessing = true;
        this.currentPage = pageContent;

        try {
            // Call backend AI to understand and execute the command
            const response = await fetch('http://localhost:5000/api/ai-chat-with-actions', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: userInput,
                    page_content: pageContent
                })
            });

            if (!response.ok) {
                throw new Error(`API error: ${response.status}`);
            }

            const data = await response.json();
            console.log('📡 [AGENT] API Response:', data);

            if (data.success) {
                // Log command
                this.commandHistory.push({
                    timestamp: new Date(),
                    command: userInput,
                    action: data.action,
                    status: 'success'
                });

                // Execute action if present
                if (data.action && data.action !== 'none') {
                    console.log('⚡ [AGENT] Executing action:', data.action, 'with params:', data.action_params);
                    await this.executeAction(data.action, data.action_params);
                }

                return {
                    success: true,
                    message: data.message,
                    action: data.action,
                    actionParams: data.action_params
                };
            } else {
                throw new Error(data.error || 'Unknown error');
            }

        } catch (error) {
            console.error('❌ [AGENT] Error:', error);
            this.commandHistory.push({
                timestamp: new Date(),
                command: userInput,
                action: null,
                status: 'error',
                error: error.message
            });

            return {
                success: false,
                message: 'Error: ' + error.message,
                error: error.message
            };
        } finally {
            this.isProcessing = false;
        }
    }

    /**
     * Execute browser action
     */
    async executeAction(action, params) {
        console.log(`⚙️  [AGENT] Executing: ${action} with params: ${params}`);

        try {
            const { ipcRenderer } = window;
            
            if (!ipcRenderer) {
                throw new Error('IPC not available');
            }

            switch (action.toLowerCase()) {
                case 'navigate':
                    console.log('📍 [AGENT] Navigating to:', params);
                    ipcRenderer.send('navigate', params);
                    break;

                case 'search':
                    console.log('🔍 [AGENT] Searching for:', params);
                    const searchUrl = `https://www.google.com/search?q=${encodeURIComponent(params)}`;
                    ipcRenderer.send('navigate', searchUrl);
                    break;

                case 'go-back':
                    console.log('⬅️  [AGENT] Going back');
                    ipcRenderer.send('go-back');
                    break;

                case 'go-forward':
                    console.log('➡️  [AGENT] Going forward');
                    ipcRenderer.send('go-forward');
                    break;

                case 'reload':
                    console.log('🔄 [AGENT] Reloading page');
                    ipcRenderer.send('reload');
                    break;

                default:
                    console.warn('⚠️  [AGENT] Unknown action:', action);
            }

            return { success: true };

        } catch (error) {
            console.error('❌ [AGENT] Action execution error:', error);
            throw error;
        }
    }

    /**
     * Get command history
     */
    getHistory() {
        return this.commandHistory;
    }

    /**
     * Clear history
     */
    clearHistory() {
        this.commandHistory = [];
        console.log('🧹 [AGENT] History cleared');
    }

    /**
     * Quick command examples
     */
    static examples() {
        return [
            'open strip website',
            'open github',
            'search machine learning',
            'search python tutorial',
            'go back',
            'go forward',
            'reload',
            'navigate to wikipedia.org'
        ];
    }
}

// Create global instance
window.browserAIAgent = new BrowserAIAgent();

console.log('✅ [AGENT] Browser AI Agent loaded');
console.log('📝 [AGENT] Example commands:', BrowserAIAgent.examples());
