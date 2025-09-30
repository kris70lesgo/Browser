# webview_browser.py - Standalone WebView Browser

import webview
import sys
import os
import json
from urllib.parse import urlparse

class WebViewBrowser:
    def __init__(self, initial_url="https://google.com"):
        self.initial_url = initial_url
        self.data_dir = os.path.join(os.path.expanduser("~"), ".advanced_browser")
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Load settings
        self.settings = self.load_settings()
        
    def load_settings(self):
        """Load browser settings"""
        try:
            settings_file = os.path.join(self.data_dir, "settings.json")
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"❌ Error loading settings: {e}")
        
        return {
            'home_url': 'https://google.com',
            'user_agent': 'Advanced Browser WebView 1.0'
        }
    
    def inject_custom_scripts(self):
        """Inject custom CSS and JavaScript"""
        try:
            # Load custom CSS
            css_file = os.path.join(self.data_dir, "custom.css")
            if os.path.exists(css_file):
                with open(css_file, 'r', encoding='utf-8') as f:
                    css_code = f.read()
                    if css_code.strip():
                        js_inject_css = f"""
                        (function() {{
                            var style = document.createElement('style');
                            style.type = 'text/css';
                            style.id = 'custom-browser-css';
                            
                            // Remove existing custom CSS
                            var existing = document.getElementById('custom-browser-css');
                            if (existing) {{
                                existing.remove();
                            }}
                            
                            style.innerHTML = `{css_code}`;
                            document.head.appendChild(style);
                        }})();
                        """
                        webview.windows[0].evaluate_js(js_inject_css)
            
            # Load custom JavaScript
            js_file = os.path.join(self.data_dir, "custom.js")
            if os.path.exists(js_file):
                with open(js_file, 'r', encoding='utf-8') as f:
                    js_code = f.read()
                    if js_code.strip():
                        safe_js = f"""
                        (function() {{
                            try {{
                                {js_code}
                            }} catch (error) {{
                                console.log('Custom JS error:', error.message);
                            }}
                        }})();
                        """
                        webview.windows[0].evaluate_js(safe_js)
                        
        except Exception as e:
            print(f"❌ Error injecting scripts: {e}")
    
    def on_loaded(self):
        """Called when page is loaded"""
        print("✅ Page loaded in WebView")
        # Inject custom scripts after page loads
        self.inject_custom_scripts()
    
    def create_window(self):
        """Create the WebView window"""
        return webview.create_window(
            title='Advanced Browser - WebView Mode',
            url=self.initial_url,
            width=1200,
            height=800,
            resizable=True,
            fullscreen=False,
            minimized=False,
            on_top=False,
            shadow=True,
            focus=True,
            text_select=True
        )
    
    def run(self):
        """Start the WebView browser"""
        try:
            print("🚀 Starting WebView Browser...")
            print(f"📍 Initial URL: {self.initial_url}")
            
            # Create window
            window = self.create_window()
            
            # Add event handlers
            window.events.loaded += self.on_loaded
            
            # Start WebView
            webview.start(
                debug=False,
                http_server=False,
                user_agent=self.settings.get('user_agent', 'Advanced Browser WebView 1.0')
            )
            
        except Exception as e:
            print(f"❌ Error starting WebView browser: {e}")

def main():
    """Main entry point"""
    # Get URL from command line arguments
    initial_url = "https://google.com"
    if len(sys.argv) > 1:
        url = sys.argv[1]
        # Validate and format URL
        if not url.startswith(('http://', 'https://')):
            if '.' in url and not ' ' in url:
                url = 'https://' + url
            else:
                url = f'https://www.google.com/search?q={url.replace(" ", "+")}'
        initial_url = url
    
    print("=" * 60)
    print("🌐 Advanced Browser - WebView Mode")
    print("=" * 60)
    
    # Create and run browser
    browser = WebViewBrowser(initial_url)
    browser.run()

if __name__ == "__main__":
    main()