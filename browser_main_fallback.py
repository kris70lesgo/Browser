# browser_main_fallback.py - Advanced Browser with tkinter.html compatibility

import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
import threading
import os
import sys
import json
from datetime import datetime

# Try to import webview as fallback
try:
    import webview
    WEBVIEW_AVAILABLE = True
    print("✅ PyWebView available")
except ImportError:
    WEBVIEW_AVAILABLE = False
    print("⚠️ PyWebView not available, using basic browser")

# Import our custom modules
try:
    from browser_ui import BrowserUI
    from browser_features import BrowserFeatures
    from browser_customization import BrowserCustomization
    print("✅ All browser modules imported successfully")
except ImportError as e:
    print(f"❌ Error importing browser modules: {e}")
    sys.exit(1)

class AdvancedBrowserFallback:
    def __init__(self):
        # Initialize main window
        self.root = tk.Tk()
        self.root.title("Advanced Browser - Fallback Mode")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Browser state
        self.current_url = "https://google.com"
        self.is_loading = False
        self.webview_window = None
        
        # Settings
        self.settings = {
            'home_url': 'https://google.com',
            'current_theme': 'dark',
            'enable_javascript': True,
            'enable_plugins': True,
            'user_agent': 'Advanced Browser 1.0',
            'download_directory': os.path.join(os.path.expanduser("~"), "Downloads"),
            'auto_save_session': True,
            'enable_ad_blocker': True
        }
        
        # Initialize components
        self.ui = None
        self.features = None
        self.customization = None
        
        self.init_components()
        self.setup_window()
        self.setup_keyboard_shortcuts()
        
        print("✅ Advanced Browser (Fallback Mode) initialized")
    
    def init_components(self):
        """Initialize browser components"""
        try:
            # Initialize features first (no dependencies)
            self.features = BrowserFeatures(self)
            
            # Initialize customization
            self.customization = BrowserCustomization(self)
            
            # Initialize UI (depends on features and customization)
            self.ui = BrowserUI(self.root, self)
            
            print("✅ All components initialized")
            
        except Exception as e:
            print(f"❌ Error initializing components: {e}")
            messagebox.showerror("Initialization Error", f"Failed to initialize browser components: {e}")
    
    def setup_window(self):
        """Setup the main window"""
        try:
            # Create the UI
            if self.ui:
                self.ui.create_interface()
            
            # Create browser area
            self.create_browser_area()
            
            # Set window icon (if available)
            try:
                self.root.iconbitmap(default="browser.ico")
            except:
                pass  # Icon file not found
            
            # Handle window closing
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            print("✅ Window setup completed")
            
        except Exception as e:
            print(f"❌ Error setting up window: {e}")
    
    def create_browser_area(self):
        """Create the browser display area"""
        if WEBVIEW_AVAILABLE:
            self.create_webview_browser()
        else:
            self.create_basic_browser()
    
    def create_webview_browser(self):
        """Create browser using PyWebView"""
        try:
            # Create a frame for the webview
            self.browser_container = tk.Frame(self.ui.browser_frame, bg='white')
            self.browser_container.pack(fill=tk.BOTH, expand=True)
            
            # Add instruction label
            self.instruction_label = tk.Label(
                self.browser_container, 
                text="Click 'Open in WebView' to browse in a separate window",
                font=('Arial', 14),
                bg='white',
                fg='gray'
            )
            self.instruction_label.pack(expand=True)
            
            # Add WebView button
            webview_frame = tk.Frame(self.browser_container, bg='white')
            webview_frame.pack(pady=20)
            
            self.webview_btn = tk.Button(
                webview_frame,
                text="Launch WebView Browser",
                font=('Arial', 12, 'bold'),
                bg='#0078d4',
                fg='white',
                command=self.launch_webview_browser,
                width=25,
                height=2
            )
            self.webview_btn.pack(pady=10)
            
            # Add info label
            info_label = tk.Label(
                webview_frame,
                text="WebView provides full browser functionality in a separate window",
                font=('Arial', 10),
                bg='white',
                fg='gray'
            )
            info_label.pack()
            
            print("✅ WebView browser area created")
            
        except Exception as e:
            print(f"❌ Error creating WebView browser: {e}")
            self.create_basic_browser()
    
    def create_basic_browser(self):
        """Create basic browser interface"""
        try:
            # Create a frame for basic browser
            self.browser_container = tk.Frame(self.ui.browser_frame, bg='white')
            self.browser_container.pack(fill=tk.BOTH, expand=True)
            
            # Current page info
            self.page_info_frame = tk.Frame(self.browser_container, bg='#f0f0f0', height=60)
            self.page_info_frame.pack(fill=tk.X, padx=10, pady=10)
            self.page_info_frame.pack_propagate(False)
            
            self.current_url_label = tk.Label(
                self.page_info_frame,
                text=f"Current URL: {self.current_url}",
                font=('Arial', 12, 'bold'),
                bg='#f0f0f0',
                anchor='w'
            )
            self.current_url_label.pack(fill=tk.X, padx=10, pady=5)
            
            # Browser actions frame
            actions_frame = tk.Frame(self.browser_container, bg='white')
            actions_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            # Title
            title_label = tk.Label(
                actions_frame,
                text="Advanced Browser - Basic Mode",
                font=('Arial', 18, 'bold'),
                bg='white',
                fg='#333'
            )
            title_label.pack(pady=20)
            
            # Description
            desc_label = tk.Label(
                actions_frame,
                text="This browser provides advanced features for web browsing.\nUse the toolbar above to navigate and customize your experience.",
                font=('Arial', 12),
                bg='white',
                fg='#666',
                justify='center'
            )
            desc_label.pack(pady=10)
            
            # Action buttons
            buttons_frame = tk.Frame(actions_frame, bg='white')
            buttons_frame.pack(pady=30)
            
            # Open in system browser button
            self.system_browser_btn = tk.Button(
                buttons_frame,
                text="Open in System Browser",
                font=('Arial', 12, 'bold'),
                bg='#0078d4',
                fg='white',
                command=self.open_in_system_browser,
                width=25,
                height=2
            )
            self.system_browser_btn.pack(pady=10)
            
            # Features buttons
            features_frame = tk.Frame(actions_frame, bg='white')
            features_frame.pack(pady=20)
            
            tk.Button(features_frame, text="Bookmarks", font=('Arial', 11), 
                     command=self.features.show_bookmarks_window, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(features_frame, text="History", font=('Arial', 11), 
                     command=self.features.show_history_window, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(features_frame, text="Downloads", font=('Arial', 11), 
                     command=self.features.show_downloads_window, width=15).pack(side=tk.LEFT, padx=5)
            
            # Customization buttons
            custom_frame = tk.Frame(actions_frame, bg='white')
            custom_frame.pack(pady=10)
            
            tk.Button(custom_frame, text="CSS Injector", font=('Arial', 11), 
                     command=self.customization.open_css_injector, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(custom_frame, text="JS Injector", font=('Arial', 11), 
                     command=self.customization.open_js_injector, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(custom_frame, text="Themes", font=('Arial', 11), 
                     command=self.ui.show_theme_selector, width=15).pack(side=tk.LEFT, padx=5)
            
            print("✅ Basic browser interface created")
            
        except Exception as e:
            print(f"❌ Error creating basic browser: {e}")
    
    def launch_webview_browser(self):
        """Launch standalone WebView browser"""
        if not WEBVIEW_AVAILABLE:
            messagebox.showerror("WebView Error", "PyWebView is not available")
            return
        
        try:
            import subprocess
            import sys
            
            # Launch standalone WebView browser with current URL
            subprocess.Popen([
                sys.executable, 
                "webview_browser.py", 
                self.current_url
            ])
            
            print(f"✅ Launched WebView browser: {self.current_url}")
            messagebox.showinfo("WebView Launched", 
                              f"WebView browser launched with URL:\n{self.current_url}\n\n"
                              "The WebView window runs independently and supports:\n"
                              "• Full web browsing\n"
                              "• Custom CSS/JS injection\n"
                              "• All modern web features")
            
        except Exception as e:
            print(f"❌ Error launching WebView browser: {e}")
            messagebox.showerror("Launch Error", f"Failed to launch WebView browser: {e}")
    
    def open_webview_window(self):
        """Open WebView in a separate window (deprecated - use launch_webview_browser)"""
        # Redirect to the new method
        self.launch_webview_browser()
    
    def open_in_system_browser(self):
        """Open current URL in system default browser"""
        try:
            webbrowser.open(self.current_url)
            print(f"✅ Opened in system browser: {self.current_url}")
        except Exception as e:
            print(f"❌ Error opening system browser: {e}")
            messagebox.showerror("Browser Error", f"Failed to open system browser: {e}")
    
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        try:
            # Navigation shortcuts
            self.root.bind('<Control-l>', lambda e: self.ui.url_entry.focus_set())
            self.root.bind('<Control-r>', lambda e: self.reload_page())
            self.root.bind('<F5>', lambda e: self.reload_page())
            self.root.bind('<Control-w>', lambda e: self.on_closing())
            self.root.bind('<Control-t>', lambda e: self.features.new_tab())
            self.root.bind('<Control-h>', lambda e: self.go_home())
            
            # Feature shortcuts
            self.root.bind('<Control-d>', lambda e: self.add_bookmark())
            self.root.bind('<Control-Shift-Delete>', lambda e: self.features.clear_history())
            self.root.bind('<Control-j>', lambda e: self.customization.open_js_injector())
            self.root.bind('<Control-Shift-c>', lambda e: self.customization.open_css_injector())
            
            # Developer shortcuts
            self.root.bind('<F12>', lambda e: self.open_developer_tools())
            self.root.bind('<Control-Shift-i>', lambda e: self.open_developer_tools())
            
            print("✅ Keyboard shortcuts configured")
            
        except Exception as e:
            print(f"❌ Error setting up shortcuts: {e}")
    
    # Navigation methods
    def navigate_to_url(self):
        """Navigate to URL from the address bar"""
        url = self.ui.url_var.get().strip()
        if url:
            self.navigate_to(url)
    
    def navigate_to(self, url):
        """Navigate to a specific URL"""
        try:
            # Ensure URL has protocol
            if not url.startswith(('http://', 'https://', 'file://')):
                if '.' in url and not ' ' in url:
                    url = 'https://' + url
                else:
                    # Search query
                    url = f'https://www.google.com/search?q={url.replace(" ", "+")}'
            
            self.current_url = url
            self.ui.url_var.set(url)
            
            # Update display
            if hasattr(self, 'current_url_label'):
                self.current_url_label.config(text=f"Current URL: {url}")
            
            # Add to history
            self.features.add_to_history(url)
            
            # Update WebView if open
            if WEBVIEW_AVAILABLE and self.webview_window:
                try:
                    self.webview_window.load_url(url)
                except:
                    pass  # WebView might be closed
            
            print(f"✅ Navigated to: {url}")
            
        except Exception as e:
            print(f"❌ Navigation error: {e}")
            messagebox.showerror("Navigation Error", f"Failed to navigate: {e}")
    
    def go_back(self):
        """Go back in history"""
        print("⬅️ Go back (simulated)")
    
    def go_forward(self):
        """Go forward in history"""
        print("➡️ Go forward (simulated)")
    
    def reload_page(self):
        """Reload current page"""
        if WEBVIEW_AVAILABLE and self.webview_window:
            try:
                self.webview_window.load_url(self.current_url)
            except:
                pass
        print(f"🔄 Reloaded: {self.current_url}")
    
    def stop_loading(self):
        """Stop page loading"""
        print("⏹ Stop loading")
    
    def go_home(self):
        """Navigate to home page"""
        self.navigate_to(self.settings['home_url'])
    
    def add_bookmark(self):
        """Add current page to bookmarks"""
        self.features.add_bookmark(self.current_url, f"Page at {self.current_url}")
        messagebox.showinfo("Bookmark", "Page bookmarked successfully!")
    
    def open_developer_tools(self):
        """Open developer tools"""
        messagebox.showinfo("Developer Tools", 
                          "Developer tools are available in the WebView window.\n"
                          "Use the CSS and JavaScript injectors for customization.")
    
    def save_settings(self):
        """Save browser settings"""
        try:
            settings_file = os.path.join(self.features.data_dir, "settings.json")
            with open(settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
            print("✅ Settings saved")
        except Exception as e:
            print(f"❌ Error saving settings: {e}")
    
    def load_settings(self):
        """Load browser settings"""
        try:
            settings_file = os.path.join(self.features.data_dir, "settings.json")
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    loaded_settings = json.load(f)
                    self.settings.update(loaded_settings)
                print("✅ Settings loaded")
        except Exception as e:
            print(f"❌ Error loading settings: {e}")
    
    def on_closing(self):
        """Handle application closing"""
        try:
            print("🔄 Saving session and settings...")
            
            # Save current session
            if self.features:
                self.features.save_session()
            
            # Save settings
            self.save_settings()
            
            # Cleanup components
            if self.features:
                self.features.cleanup()
            if self.customization:
                self.customization.cleanup()
            
            print("✅ Browser closing gracefully")
            
        except Exception as e:
            print(f"❌ Error during closing: {e}")
        finally:
            self.root.quit()
            self.root.destroy()
    
    def run(self):
        """Start the browser application"""
        try:
            print("🚀 Starting Advanced Browser...")
            
            # Load settings
            self.load_settings()
            
            # Restore session if enabled
            if self.settings.get('auto_save_session', True):
                self.features.restore_session()
            
            # Start the main loop
            self.root.mainloop()
            
        except KeyboardInterrupt:
            print("\n⚠️ Browser interrupted by user")
            self.on_closing()
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            messagebox.showerror("Fatal Error", f"Browser encountered a fatal error: {e}")

def main():
    """Main entry point"""
    try:
        print("=" * 60)
        print("🌐 Advanced Browser - Fallback Mode")
        print("=" * 60)
        
        # Check dependencies
        print("Checking dependencies...")
        
        if WEBVIEW_AVAILABLE:
            print("✅ PyWebView available - Enhanced browsing mode")
        else:
            print("⚠️ PyWebView not available - Basic mode only")
            print("   Install with: pip install pywebview")
        
        # Create and run browser
        browser = AdvancedBrowserFallback()
        browser.run()
        
    except Exception as e:
        print(f"❌ Failed to start browser: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()