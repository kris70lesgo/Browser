# app.py
import webview
import threading
import time
from urllib.parse import urlparse

# Import your Playwright manager
from playwright_manager import PlaywrightManager

# ---------- Global browser manager ----------
browser_manager = None
current_url = "https://google.com"

def initialize_browser():
    """Initialize Playwright browser in a separate thread"""
    global browser_manager
    browser_manager = PlaywrightManager(headless=False)  # Set to False to show browser
    browser_manager.start()
    browser_manager.navigate("https://google.com")

def normalize_url(url):
    """Add https:// if no protocol specified"""
    if not url.startswith(('http://', 'https://')):
        return 'https://' + url
    return url

# ---------- API exposed to the UI ----------
class API:
    def navigate(self, url):
        """Navigate to a URL using Playwright"""
        global current_url
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            normalized_url = normalize_url(url.strip())
            current_url = normalized_url
            
            # Navigate using Playwright
            browser_manager.navigate(normalized_url)
            
            return {"success": True, "url": normalized_url}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def go_back(self):
        """Go back in browser history"""
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            browser_manager.go_back()
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def go_forward(self):
        """Go forward in browser history"""
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            browser_manager.go_forward()
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def reload(self):
        """Reload current page"""
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            browser_manager.reload()
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_current_url(self):
        """Get the current URL"""
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            url = browser_manager.get_current_url()
            return {"success": True, "url": url}
        except Exception as e:
            return {"success": False, "error": str(e), "url": current_url}
    
    def get_title(self):
        """Get current page title"""
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            title = browser_manager.get_title()  # No URL parameter = get current page title
            return {"success": True, "title": title}
        except Exception as e:
            return {"success": False, "error": str(e), "title": "Page Title"}

    def ping(self):
        return {"ok": True, "message": "Browser is running"}



if __name__ == "__main__":
    # Initialize the browser in a separate thread
    threading.Thread(target=initialize_browser, daemon=True).start()
    
    window = webview.create_window(
        "MyBrowser",
        url="templates/index.html",  # Load your HTML interface
        width=1200,
        height=800,
        resizable=True,
        js_api=API()  # Expose the API to JavaScript
    )
    webview.start(debug=True)
