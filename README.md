# Unified Browser

A modern browser application built with Electron frontend and Python backend, providing a unified browsing experience with unlimited customization capabilities.

## 🌟 Features

### Core Browsing
- **Modern Web Engine**: CEF Python integration for full Chromium compatibility (Python ≤ 3.12)
- **Fallback Mode**: PyWebView and system browser integration for newer Python versions
- **Custom UI**: Dark/Light/Blue themes with full customization
- **Smart Navigation**: Auto-complete, search suggestions, and URL validation

### Advanced Customization
- **CSS Injection**: Live CSS editing and injection into web pages
- **JavaScript Injection**: Custom JavaScript execution with safety controls
- **User Scripts**: Persistent script management for site automation
- **Ad Blocker**: Built-in content filtering and ad blocking
- **Custom Themes**: Create and apply custom page themes

### Browser Management
- **Bookmarks**: Full bookmark management with import/export
- **History**: Complete browsing history with search and filtering
- **Downloads**: Download manager with progress tracking
- **Session Management**: Auto-save and restore browsing sessions
- **Tab Management**: Multi-tab support (CEF mode)

### Developer Tools
- **JavaScript Console**: Built-in console for debugging
- **Network Monitor**: Traffic monitoring and analysis
- **Developer Tools**: Full Chrome DevTools integration
- **Page Inspector**: Element inspection and modification

## 🚀 Installation

### Requirements
```bash
pip install tkinter  # Usually included with Python
pip install pywebview  # For enhanced browsing (optional)
pip install cefpython3  # For full browser experience (Python ≤ 3.12)
```

### Quick Start
```bash
python launch_browser.py
```

The launcher automatically detects your Python version and runs the best available browser mode.

## 🔧 Usage

### Running the Browser

**Automatic (Recommended):**
```bash
python launch_browser.py
```

**CEF Python Mode (Python ≤ 3.12):**
```bash
python browser_main.py
```

**Fallback Mode (Any Python version):**
```bash
python browser_main_fallback.py
```

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+L` | Focus address bar |
| `Ctrl+R` / `F5` | Reload page |
| `Ctrl+T` | New tab |
| `Ctrl+W` | Close tab/window |
| `Ctrl+H` | Go home |
| `Ctrl+D` | Bookmark page |
| `Ctrl+J` | JavaScript injector |
| `Ctrl+Shift+C` | CSS injector |
| `F12` | Developer tools |
| `Ctrl+Shift+Delete` | Clear history |

### Customization Examples

**CSS Injection (Dark Mode):**
```css
body {
    background-color: #2b2b2b !important;
    color: #ffffff !important;
}
```

**JavaScript Injection (Remove Ads):**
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