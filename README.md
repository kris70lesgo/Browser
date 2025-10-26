# Unified Browser with AI# Unified Browser



A modern desktop browser powered by Electron and Python, featuring AI-powered webpage analysis with OpenRouter integration.A modern browser application built with Electron frontend and Python backend, providing a unified browsing experience with unlimited customization capabilities and AI-powered webpage analysis.



## ✨ Features## 🌟 Features



### 🤖 AI-Powered Analysis### AI-Powered Analysis ✨ NEW

- **Instant Summarization**: AI summarizes webpage content in bullet points- **Smart Page Summarization**: AI summarizes webpages in bullet points

- **Smart Q&A**: Ask questions about the current page and get AI-powered answers- **Content Explanation**: Complex concepts explained in simple terms

- **Content Extraction**: Automatically extract key information from webpages- **Information Extraction**: AI extracts key information from pages

- **Concept Explanation**: Complex topics explained in simple, understandable terms- **Question Answering**: Ask questions about the current webpage

- **Privacy-First**: No data storage—all analysis happens in-memory and securely- **Real-time Analysis**: Instant responses powered by OpenRouter API

- **Real-Time Processing**: Powered by OpenRouter API with GPT-3.5-Turbo- **Privacy-Focused**: No data storage, temporary in-memory processing



### 🌐 Core Browsing### Core Browsing

- **Modern Rendering**: Electron with Chromium engine for flawless page rendering- **Modern Web Engine**: Electron with Chromium rendering engine

- **Glass-Morphism UI**: Beautiful translucent design with dark theme- **BrowserView Implementation**: Pixel-perfect web content rendering

- **Responsive Homepage**: Quick-access homepage with search functionality- **Custom UI**: Dark theme with modern glass-morphism design

- **Full Navigation**: Back, forward, reload, and bookmark controls- **Smart Homepage**: Beautiful new tab page with quick links

- **Translucent Search**: Glass-morphism search bar on homepage

## 🚀 Quick Start

### Advanced Customization

### Prerequisites- **CSS Injection**: Live CSS editing and injection into web pages

- **Python 3.10+**- **JavaScript Injection**: Custom JavaScript execution with safety controls

- **Node.js 18+**- **User Scripts**: Persistent script management for site automation

- **OpenRouter API Key** (free tier available at https://openrouter.ai)- **Ad Blocker**: Built-in content filtering and ad blocking

- **Custom Themes**: Create and apply custom page themes

### Installation

### Browser Management

1. **Clone or download the repository**- **Bookmarks**: Full bookmark management with import/export

   ```bash- **History**: Complete browsing history with search and filtering

   cd Browser- **Downloads**: Download manager with progress tracking

   ```- **Session Management**: Auto-save and restore browsing sessions

- **Screenshot Capture**: Take and save webpage screenshots

2. **Get your OpenRouter API Key**

   - Visit https://openrouter.ai and sign up (free)### Developer Tools

   - Copy your API key from the dashboard- **JavaScript Console**: Built-in console for debugging

- **Network Monitor**: Traffic monitoring and analysis

3. **Create `.env` file** in the project root:- **Developer Tools**: Full Chrome DevTools integration

   ```- **Page Inspector**: Element inspection and modification

   OPENROUTER_API_KEY=your-api-key-here

   ```## 🚀 Installation & Setup



4. **Install dependencies**### Quick Start (Recommended)

   ```bash```bash

   pip install -r backend/requirements.txt# Run interactive setup guide

   npm installpython quickstart.py

   ``````



5. **Start the browser**This will:

   ```bash1. Guide you through API key setup

   python start_unified_browser.py2. Install all dependencies

   ```3. Validate your configuration

4. Start the browser

That's it! The browser will launch with the Flask backend automatically.

### Manual Setup

## 💬 Using AI Features

#### Requirements

### Access AI Chat- Python 3.10+

1. Click the **Robot Icon** (🤖) in the navigation bar- Node.js 18+

2. The AI Chat panel opens on the right side- OpenRouter API key (free tier available)

3. Type your question about the current webpage

#### Step 1: Get API Key

### Quick Action Buttons```

- **📋 Summarize** - Get a bullet-point summary1. Visit: https://openrouter.ai

- **🔍 Explain** - Break down complex concepts2. Sign up (free)

- **📝 Extract** - Pull out key information3. Copy your API key

- **👶 Simplify** - Remove technical jargon4. Set environment variable:

   - Windows: setx OPENROUTER_API_KEY "your-key-here"

### Example Prompts   - macOS/Linux: export OPENROUTER_API_KEY="your-key-here"

``````

"What is this page about?"

"Summarize the main points"#### Step 2: Install Dependencies

"Explain this to someone who doesn't know the topic"```bash

"What are the key statistics?"# Backend Python packages

```pip install -r backend/requirements.txt



## 📁 Project Structure# Frontend Node packages

npm install

``````

Browser/

├── electron/                    # Frontend application#### Step 3: Start Browser

│   ├── main.js                 # Main process with IPC```bash

│   └── renderer/               # UI componentspython start_unified_browser.py

│       ├── index.html          # Main browser UI```

│       ├── home.html           # Homepage

│       ├── ai-chat.html        # AI chat panel### Validation

│       ├── app.js              # Frontend logicCheck your setup with:

│       └── styles.css          # Styling```bash

├── backend/                    # Python API serverpython check_setup.py

│   ├── server.py              # Flask API with AI endpoint```

│   └── requirements.txt        # Python dependencies

├── start_unified_browser.py    # Main launcher## 🔧 Usage

├── .env                        # Environment variables (create this)

├── .env.example                # Template for .env### Basic Navigation

└── package.json                # Node.js dependencies- **Type URL/Search**: Use the address bar

```- **Navigation Buttons**: Home, Back, Forward, Reload

- **Quick Links**: Fast access to popular sites

## 🔧 Configuration

### Using AI Features

### Environment Variables1. Click the **Robot icon** (🤖) in the navigation bar

Create a `.env` file in the project root:2. **AI Chat panel** opens on the right

```3. **Ask your question** about the current page

OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here4. **Get instant AI response**

```

#### Quick Actions

**Never** commit this file. It's already in `.gitignore`.- 📋 **Summarize** - Get page summary in bullet points

- 🔍 **Explain** - Complex concepts in simple terms  

## 🐛 Troubleshooting- 📝 **Extract** - Pull all important information

- 👶 **Simplify** - Remove technical jargon

### Browser won't start

```bash#### Example Questions

# Verify Python dependencies```

pip install -r backend/requirements.txt"What is this page about?"

"Summarize the main points"

# Verify Node dependencies"Explain this like I'm 10 years old"

npm install"What are the key facts?"

"Extract all the information"

# Check setup```

python check_setup.py

```### Advanced Features

- **Take Screenshot**: Capture current webpage

### AI features not working- **Developer Tools**: F12 for debugging

- Ensure `.env` file exists with valid API key- **Custom Scripts**: Inject JavaScript/CSS

- Check that Flask backend is running (port 5000)

- Verify API key is valid at https://openrouter.ai### Running the Browser



### Port 5000 already in use**Automatic (Recommended):**

```bash```bash

# Find and kill process using port 5000python launch_browser.py

# Windows:```

netstat -ano | findstr :5000

taskkill /PID <PID> /F**CEF Python Mode (Python ≤ 3.12):**

```bash

# Linux/macOS:python browser_main.py

lsof -i :5000```

kill -9 <PID>

```**Fallback Mode (Any Python version):**

```bash

## 📋 Developmentpython browser_main_fallback.py

```

### Architecture

- **Electron (Node.js)**: Desktop UI, window management, IPC communication### Keyboard Shortcuts

- **Flask (Python)**: REST API backend, AI integration

- **OpenRouter API**: LLM provider (GPT-3.5-Turbo model)| Shortcut | Action |

- **IPC Bridge**: Secure communication between Electron and Python|----------|--------|

| `Ctrl+L` | Focus address bar |

### Key Files| `Ctrl+R` / `F5` | Reload page |

| `Ctrl+T` | New tab |

| File | Purpose || `Ctrl+W` | Close tab/window |

|------|---------|| `Ctrl+H` | Go home |

| `electron/main.js` | Electron main process, window creation, IPC handlers || `Ctrl+D` | Bookmark page |

| `backend/server.py` | Flask API server, OpenRouter integration || `Ctrl+J` | JavaScript injector |

| `start_unified_browser.py` | Application launcher, backend startup || `Ctrl+Shift+C` | CSS injector |

| `F12` | Developer tools |

## 📝 License| `Ctrl+Shift+Delete` | Clear history |



MIT License - feel free to use and modify.### Customization Examples



## 🤝 Support**CSS Injection (Dark Mode):**

```css

- **Issues**: Check troubleshooting sectionbody {

- **API Key Help**: See https://openrouter.ai/docs    background-color: #2b2b2b !important;

- **Feature Ideas**: Open an issue in the repository    color: #ffffff !important;

}

---```



**Unified Browser** — Browse smarter, not harder. 🚀**JavaScript Injection (Remove Ads):**

```javascript
document.querySelectorAll('.ad, .advertisement').forEach(el => el.remove());
```

**User Script (Auto-scroll):**
```javascript
setInterval(() => {
    window.scrollBy(0, 100);
}, 1000);
```

## 📁 File Structure

```
Browser/
├── browser_main.py              # CEF Python browser (main)
├── browser_main_fallback.py     # Fallback browser
├── launch_browser.py            # Smart launcher
├── browser_ui.py                # UI components and theming
├── browser_features.py          # Bookmarks, history, downloads
├── browser_customization.py     # CSS/JS injection, themes
├── app.py                       # Original hybrid browser
├── playwright_manager.py        # Browser automation backend
├── requirements.txt             # Dependencies
└── ~/.advanced_browser/         # User data directory
    ├── bookmarks.db            # Bookmarks database
    ├── history.db              # Browsing history
    ├── downloads.db            # Download history
    ├── custom.css              # Custom CSS
    ├── custom.js               # Custom JavaScript
    ├── settings.json           # Browser settings
    ├── session.json            # Session data
    └── user_scripts/           # User scripts directory
```

## 🎨 Themes

### Built-in Themes
- **Dark**: Modern dark theme with blue accents
- **Light**: Clean light theme
- **Blue**: Blue-focused theme

### Custom Themes
Create custom themes through the Customization menu or by editing theme files directly.

## 🔧 Advanced Configuration

### Settings File (`~/.advanced_browser/settings.json`)
```json
{
  "home_url": "https://google.com",
  "current_theme": "dark",
  "enable_javascript": true,
  "enable_plugins": true,
  "user_agent": "Advanced Browser 1.0",
  "download_directory": "~/Downloads",
  "auto_save_session": true,
  "enable_ad_blocker": true
}
```

### Content Filters (`~/.advanced_browser/filters.json`)
```json
{
  "ad_selectors": [".ad", ".advertisement", "[class*='ad-']"],
  "blocked_domains": ["doubleclick.net", "googlesyndication.com"],
  "blocked_keywords": ["advertisement", "sponsored"]
}
```

## 🛠 Development

### Architecture
- **Modular Design**: Separate modules for UI, features, and customization
- **Event-Driven**: Asynchronous event handling for responsive UI
- **Database Storage**: SQLite for persistent data (bookmarks, history)
- **Cross-Platform**: Works on Windows, macOS, and Linux

### Extending the Browser
1. **Add UI Components**: Modify `browser_ui.py`
2. **Add Features**: Extend `browser_features.py`
3. **Add Customization**: Enhance `browser_customization.py`
4. **Add Integrations**: Create new modules and import in main files

## 🐛 Troubleshooting

### Common Issues

**CEF Python Installation Fails:**
```bash
# Try specific version
pip install cefpython3==66.0

# For Windows issues
pip install --upgrade setuptools wheel
```

**Python 3.13 Compatibility:**
- Use `browser_main_fallback.py` or `launch_browser.py`
- CEF Python doesn't support Python 3.13 yet

**PyWebView Issues:**
```bash
# Install with specific backend
pip install pywebview[qt]  # For Qt backend
pip install pywebview[gtk] # For GTK backend (Linux)
```

**Database Errors:**
- Delete `~/.advanced_browser/*.db` files to reset
- Check file permissions in the data directory

### Performance Tips
- Enable ad blocker for faster page loading
- Use custom CSS to hide heavy elements
- Disable auto-save session for better performance
- Clear history and cache regularly

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues, feature requests, or questions:
- Check the troubleshooting section above
- Review the code documentation
- Create an issue in the repository

---

**Advanced Browser** - Maximum customization, maximum control. 🌐✨