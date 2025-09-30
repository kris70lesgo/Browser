# browser_main.py - Advanced Customizable Browser with CEF Python

import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import json
import webbrowser
from datetime import datetime
import urllib.parse

# Import CEF Python
try:
    from cefpython3 import cefpython as cef
except ImportError:
    print("CEF Python not installed. Run: pip install cefpython3")
    sys.exit(1)

# Import our custom modules
from browser_ui import BrowserUI
from browser_features import BrowserFeatures
from browser_customization import BrowserCustomization

class AdvancedBrowser:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced Browser - Maximum Customization")
        self.root.geometry("1400x900")
        self.root.configure(bg='#2b2b2b')
        
        # Initialize modules
        self.ui = BrowserUI(self.root, self)
        self.features = BrowserFeatures(self)
        self.customization = BrowserCustomization(self)
        
        # Browser state
        self.browser = None
        self.current_url = "https://google.com"
        self.is_loading = False
        
        # Settings
        self.settings = {
            'home_page': 'https://google.com',
            'user_agent': 'Advanced Browser 1.0 (Windows NT 10.0; Win64; x64)',
            'javascript_enabled': True,
            'images_enabled': True,
            'plugins_enabled': True,
            'ad_blocking': False,
            'dark_theme': True,
            'auto_save_session': True,
            'developer_mode': False
        }
        
        # Load saved settings
        self.load_settings()
        
        # Setup keyboard shortcuts
        self.setup_shortcuts()
        
    def start(self):
        """Start the browser application"""
        print("🚀 Starting Advanced Browser...")
        
        # Initialize UI
        self.ui.create_interface()
        
        # Start CEF browser after UI is ready
        self.root.after(100, self.initialize_cef_browser)
        
        # Setup cleanup
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start message loop
        self.root.after(10, self.cef_message_loop)
        
        print("✅ Browser started successfully!")
        self.root.mainloop()
    
    def initialize_cef_browser(self):
        """Initialize CEF browser with custom settings"""
        try:
            # CEF settings
            settings = {
                'debug': self.settings['developer_mode'],
                'log_severity': cef.LOGSEVERITY_INFO if self.settings['developer_mode'] else cef.LOGSEVERITY_WARNING,
                'user_agent': self.settings['user_agent'],
                'multi_threaded_message_loop': False,
            }
            
            # Initialize CEF
            cef.Initialize(settings)
            print("✅ CEF initialized")
            
            # Browser settings
            browser_settings = {
                'javascript_access_clipboard': True,
                'javascript_close_windows': False,
                'javascript_disabled': not self.settings['javascript_enabled'],
                'plugins_disabled': not self.settings['plugins_enabled'],
                'images_disabled': not self.settings['images_enabled'],
            }
            
            # Create browser window
            window_info = cef.WindowInfo()
            window_info.SetAsChild(self.ui.browser_frame.winfo_id())
            
            # Create browser
            self.browser = cef.CreateBrowserSync(
                window_info,
                url=self.current_url,
                settings=browser_settings
            )
            
            # Set up browser callbacks
            self.setup_browser_callbacks()
            
            # Set up JavaScript bindings
            self.setup_javascript_bindings()
            
            print("✅ Browser instance created")
            
        except Exception as e:
            print(f"❌ Error initializing browser: {e}")
            messagebox.showerror("Browser Error", f"Failed to initialize browser: {e}")
    
    def setup_browser_callbacks(self):
        """Set up browser event callbacks"""
        # Load events
        self.browser.SetClientCallback("OnLoadStart", self.on_load_start)
        self.browser.SetClientCallback("OnLoadEnd", self.on_load_end)
        self.browser.SetClientCallback("OnLoadError", self.on_load_error)
        
        # Navigation events
        self.browser.SetClientCallback("OnBeforeBrowse", self.on_before_browse)
        
        # Context menu
        self.browser.SetClientCallback("OnBeforeContextMenu", self.on_before_context_menu)
        
        # Download events
        self.browser.SetClientCallback("OnBeforeDownload", self.on_before_download)
        
    def setup_javascript_bindings(self):
        """Set up custom JavaScript functions"""
        bindings = cef.JavascriptBindings()
        
        # Custom browser functions
        bindings.SetFunction("showAlert", self.js_show_alert)
        bindings.SetFunction("customAction", self.js_custom_action)
        bindings.SetFunction("saveBookmark", self.js_save_bookmark)
        bindings.SetFunction("getSettings", self.js_get_settings)
        
        self.browser.SetJavascriptBindings(bindings)
    
    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Navigation shortcuts
        self.root.bind('<Control-l>', lambda e: self.ui.url_entry.focus_set())
        self.root.bind('<Control-r>', lambda e: self.reload_page())
        self.root.bind('<F5>', lambda e: self.reload_page())
        self.root.bind('<Control-h>', lambda e: self.go_home())
        
        # Browser shortcuts
        self.root.bind('<Control-t>', lambda e: self.features.new_tab())
        self.root.bind('<Control-w>', lambda e: self.features.close_tab())
        self.root.bind('<Control-shift-t>', lambda e: self.features.reopen_closed_tab())
        
        # Developer shortcuts
        self.root.bind('<F12>', lambda e: self.open_developer_tools())
        self.root.bind('<Control-shift-i>', lambda e: self.open_developer_tools())
        
        # Custom shortcuts
        self.root.bind('<Control-shift-c>', lambda e: self.customization.open_css_injector())
        self.root.bind('<Control-shift-j>', lambda e: self.customization.open_js_injector())
    
    # Navigation methods
    def navigate_to_url(self, url=None):
        """Navigate to specified URL"""
        if url is None:
            url = self.ui.url_var.get().strip()
        
        if not url:
            return
            
        # Add protocol if missing
        if not url.startswith(('http://', 'https://', 'file://', 'about:')):
            url = 'https://' + url
        
        if self.browser:
            self.current_url = url
            self.browser.LoadUrl(url)
            self.features.add_to_history(url)
            self.ui.update_navigation_buttons()
    
    def go_back(self):
        """Navigate back"""
        if self.browser and self.browser.CanGoBack():
            self.browser.GoBack()
            self.ui.update_navigation_buttons()
    
    def go_forward(self):
        """Navigate forward"""
        if self.browser and self.browser.CanGoForward():
            self.browser.GoForward()
            self.ui.update_navigation_buttons()
    
    def reload_page(self):
        """Reload current page"""
        if self.browser:
            self.browser.Reload()
    
    def stop_loading(self):
        """Stop page loading"""
        if self.browser:
            self.browser.StopLoad()
    
    def go_home(self):
        """Navigate to home page"""
        self.navigate_to_url(self.settings['home_page'])
    
    # Browser event handlers
    def on_load_start(self, browser, frame):
        """Called when page starts loading"""
        self.is_loading = True
        self.ui.on_load_start()
        print(f"🔄 Loading: {frame.GetUrl()}")
    
    def on_load_end(self, browser, frame, http_code):
        """Called when page finishes loading"""
        self.is_loading = False
        self.current_url = frame.GetUrl()
        self.ui.on_load_end(self.current_url, http_code)
        print(f"✅ Loaded: {self.current_url} (HTTP {http_code})")
        
        # Auto-inject custom CSS/JS if enabled
        if self.customization.auto_inject_enabled:
            self.customization.auto_inject_customizations()
    
    def on_load_error(self, browser, frame, error_code, error_text, failed_url):
        """Called when page loading fails"""
        self.is_loading = False
        self.ui.on_load_error(error_code, error_text, failed_url)
        print(f"❌ Load error: {error_text} ({failed_url})")
    
    def on_before_browse(self, browser, frame, request, is_redirect):
        """Called before navigation"""
        url = request.GetUrl()
        print(f"🔗 Navigating to: {url}")
        
        # Apply URL filtering if enabled
        if self.settings['ad_blocking'] and self.features.is_blocked_url(url):
            print(f"🛡️ Blocked: {url}")
            return True  # Cancel navigation
        
        return False  # Allow navigation
    
    def on_before_context_menu(self, browser, frame, params, model):
        """Called before showing context menu"""
        # Add custom context menu items
        model.Clear()
        
        # Standard items
        model.AddItem(1, "Back")
        model.AddItem(2, "Forward")
        model.AddItem(3, "Reload")
        model.AddSeparator()
        model.AddItem(4, "View Page Source")
        model.AddItem(5, "Inspect Element")
        model.AddSeparator()
        model.AddItem(6, "Save Page As...")
        model.AddItem(7, "Print Page")
        model.AddSeparator()
        
        # Custom items
        model.AddItem(100, "Inject Custom CSS")
        model.AddItem(101, "Run JavaScript")
        model.AddItem(102, "Block This Domain")
        model.AddItem(103, "Add to Bookmarks")
    
    def on_before_download(self, browser, download_item, callback):
        """Called before download starts"""
        download_path = filedialog.asksaveasfilename(
            initialname=download_item.GetSuggestedFileName(),
            title="Save Download As"
        )
        
        if download_path:
            callback.Continue(download_path, show_dialog=False)
            print(f"📥 Download started: {download_path}")
        else:
            callback.Continue("", show_dialog=False)
    
    # JavaScript binding functions
    def js_show_alert(self, message):
        """JavaScript callable alert function"""
        messagebox.showinfo("Page Alert", message)
    
    def js_custom_action(self, action, data):
        """JavaScript callable custom action function"""
        print(f"🎯 Custom action: {action} with data: {data}")
        # Handle custom actions from web pages
        if action == "bookmark_page":
            self.features.add_bookmark(data.get('url'), data.get('title'))
        elif action == "change_theme":
            self.customization.change_theme(data.get('theme'))
    
    def js_save_bookmark(self, url, title):
        """JavaScript callable bookmark function"""
        self.features.add_bookmark(url, title)
        return {"success": True, "message": "Bookmark saved"}
    
    def js_get_settings(self):
        """JavaScript callable settings getter"""
        return self.settings
    
    # Developer tools
    def open_developer_tools(self):
        """Open developer tools"""
        if self.browser:
            self.browser.ShowDevTools()
    
    def get_page_source(self):
        """Get current page source"""
        if self.browser:
            self.browser.GetSource(self.on_get_source)
    
    def on_get_source(self, source):
        """Handle page source result"""
        # Show source in new window
        source_window = tk.Toplevel(self.root)
        source_window.title("Page Source")
        source_window.geometry("800x600")
        
        text_widget = tk.Text(source_window, wrap=tk.NONE)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', source)
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(source_window, orient=tk.VERTICAL, command=text_widget.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=v_scrollbar.set)
    
    # Settings management
    def load_settings(self):
        """Load settings from file"""
        try:
            if os.path.exists('browser_settings.json'):
                with open('browser_settings.json', 'r') as f:
                    saved_settings = json.load(f)
                    self.settings.update(saved_settings)
                print("✅ Settings loaded")
        except Exception as e:
            print(f"⚠️ Could not load settings: {e}")
    
    def save_settings(self):
        """Save settings to file"""
        try:
            with open('browser_settings.json', 'w') as f:
                json.dump(self.settings, f, indent=4)
            print("✅ Settings saved")
        except Exception as e:
            print(f"❌ Could not save settings: {e}")
    
    # CEF message loop
    def cef_message_loop(self):
        """CEF message loop"""
        cef.MessageLoopWork()
        self.root.after(10, self.cef_message_loop)
    
    # Cleanup
    def on_closing(self):
        """Handle application closing"""
        print("🛑 Closing browser...")
        
        # Save settings
        self.save_settings()
        
        # Save session if enabled
        if self.settings['auto_save_session']:
            self.features.save_session()
        
        # Close browser
        if self.browser:
            self.browser.CloseBrowser()
        
        # Shutdown CEF
        cef.Shutdown()
        
        # Destroy window
        self.root.destroy()
        print("✅ Browser closed")

def main():
    """Main entry point"""
    print("🌟 Advanced Browser with Maximum Customization")
    print("=" * 50)
    
    try:
        browser = AdvancedBrowser()
        browser.start()
    except KeyboardInterrupt:
        print("\n🛑 Browser interrupted by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()