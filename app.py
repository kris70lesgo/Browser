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
    try:
        browser_manager = PlaywrightManager(headless=True)  # CHANGED: headless=True to hide browser window
        browser_manager.start()
        
        # Try to navigate to Google, but don't fail if it doesn't work
        try:
            browser_manager.navigate("https://google.com")
            print("✅ Browser initialized and navigated to Google")
        except Exception as nav_error:
            print(f"⚠️ Browser initialized but initial navigation failed: {nav_error}")
            # Try a simpler page as fallback
            try:
                browser_manager.navigate("https://example.com")
                print("✅ Fallback navigation to example.com successful")
            except Exception as fallback_error:
                print(f"⚠️ Fallback navigation also failed: {fallback_error}")
                # Browser is still initialized, just without initial page
                
    except Exception as e:
        print(f"❌ Failed to initialize browser: {e}")
        browser_manager = None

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
    
    def get_page_content(self):
        """Get page content, preferring HTML but falling back to screenshot"""
        try:
            if not browser_manager:
                return {"success": False, "error": "Browser not initialized"}
            
            current_url = browser_manager.get_current_url()
            
            # List of sites that work well with HTML embedding
            html_friendly_sites = [
                'example.com', 'httpbin.org', 'jsonplaceholder.typicode.com',
                'en.wikipedia.org', 'stackoverflow.com', 'github.com',
                'developer.mozilla.org', 'w3schools.com', 'codepen.io',
                'news.ycombinator.com', 'reddit.com'
            ]
            
            # Sites that definitely need screenshots (complex/protected sites)
            screenshot_only_sites = [
                'google.com', 'youtube.com', 'facebook.com', 'twitter.com',
                'instagram.com', 'linkedin.com', 'openai.com', 'chatgpt.com',
                'chat.openai.com', 'netflix.com', 'amazon.com', 'microsoft.com',
                'apple.com', 'discord.com', 'slack.com'
            ]
            
            # Check if current site requires screenshot
            needs_screenshot = any(site in current_url.lower() for site in screenshot_only_sites)
            is_html_friendly = any(site in current_url.lower() for site in html_friendly_sites)
            
            if is_html_friendly and not needs_screenshot:
                # Try HTML content for friendly sites
                content = browser_manager.get_page_content()
                cleaned_content = self._clean_html_content(content, current_url)
                return {
                    "success": True, 
                    "type": "html", 
                    "content": cleaned_content,
                    "url": current_url
                }
            else:
                # Use screenshot for complex/protected sites or unknown sites
                screenshot_data = browser_manager.get_page_screenshot()
                if screenshot_data:
                    return {
                        "success": True, 
                        "type": "image", 
                        "content": screenshot_data,
                        "url": current_url
                    }
                else:
                    return {"success": False, "error": "Failed to capture page"}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _clean_html_content(self, html_content, base_url):
        """Clean HTML content to prevent iframe issues"""
        import re
        
        # Remove problematic elements that cause console errors
        cleaned = html_content
        
        # Remove X-Frame-Options related meta tags
        cleaned = re.sub(r'<meta[^>]*http-equiv[^>]*X-Frame-Options[^>]*>', '', cleaned, flags=re.IGNORECASE)
        
        # Remove Content Security Policy meta tags
        cleaned = re.sub(r'<meta[^>]*content-security-policy[^>]*>', '', cleaned, flags=re.IGNORECASE)
        
        # Remove or modify problematic JavaScript
        cleaned = re.sub(r'<script[^>]*>.*?if\s*\(\s*window\s*!=\s*window\.top\s*\).*?</script>', '', cleaned, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove external script references that might cause issues
        cleaned = re.sub(r'<script[^>]*src[^>]*google[^>]*></script>', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'<script[^>]*src[^>]*facebook[^>]*></script>', '', cleaned, flags=re.IGNORECASE)
        
        # Add base tag to handle relative URLs (but only if not already present)
        if '<base' not in cleaned.lower():
            base_tag = f'<base href="{base_url}">'
            cleaned = cleaned.replace('<head>', f'<head>{base_tag}', 1)
        
        return cleaned

    def ping(self):
        return {"ok": True, "message": "Browser is running"}



if __name__ == "__main__":
    # Initialize the browser in a separate thread
    threading.Thread(target=initialize_browser, daemon=True).start()
    
    window = webview.create_window(
        "MyBrowser - Unified Interface",
        url="templates/index.html",
        width=1400,  # Wider for better content display
        height=900,  # Taller for better content display
        resizable=True,
        js_api=API()  # Expose the API to JavaScript
    )
    webview.start(debug=True)
