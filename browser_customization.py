# browser_customization.py - Browser Customization System

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import os
import json
import re
from datetime import datetime

class BrowserCustomization:
    def __init__(self, browser_app):
        self.app = browser_app
        self.data_dir = os.path.join(os.path.expanduser("~"), ".advanced_browser")
        
        # Customization files
        self.custom_css_file = os.path.join(self.data_dir, "custom.css")
        self.custom_js_file = os.path.join(self.data_dir, "custom.js")
        self.user_scripts_dir = os.path.join(self.data_dir, "user_scripts")
        self.themes_file = os.path.join(self.data_dir, "custom_themes.json")
        self.filters_file = os.path.join(self.data_dir, "filters.json")
        
        # Ensure directories exist
        self.ensure_directories()
        
        # Ad blocker and content filters
        self.ad_blocker_enabled = True
        self.content_filters = self.load_content_filters()
        
        # User scripts
        self.user_scripts = {}
        self.load_user_scripts()
        
        # Custom themes
        self.custom_themes = self.load_custom_themes()
        
        print("✅ Browser customization system initialized")
    
    def ensure_directories(self):
        """Ensure all customization directories exist"""
        os.makedirs(self.user_scripts_dir, exist_ok=True)
    
    # CSS INJECTION SYSTEM
    def inject_custom_css(self, css_code=None):
        """Inject custom CSS into the current page"""
        if not css_code:
            css_code = self.load_custom_css()
        
        if css_code and self.app.browser:
            js_code = f"""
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
                
                return 'Custom CSS injected successfully';
            }})();
            """
            
            self.app.browser.ExecuteFunction(js_code, self.on_css_injected)
    
    def on_css_injected(self, result):
        """Handle CSS injection result"""
        print(f"✅ {result}")
    
    def load_custom_css(self):
        """Load custom CSS from file"""
        try:
            if os.path.exists(self.custom_css_file):
                with open(self.custom_css_file, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            print(f"❌ Error loading custom CSS: {e}")
        return ""
    
    def save_custom_css(self, css_code):
        """Save custom CSS to file"""
        try:
            with open(self.custom_css_file, 'w', encoding='utf-8') as f:
                f.write(css_code)
            print("✅ Custom CSS saved")
            return True
        except Exception as e:
            print(f"❌ Error saving custom CSS: {e}")
            return False
    
    def open_css_injector(self):
        """Open CSS injection window"""
        css_window = tk.Toplevel(self.app.root)
        css_window.title("CSS Injector")
        css_window.geometry("800x600")
        css_window.transient(self.app.root)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(css_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # CSS Editor tab
        css_frame = ttk.Frame(notebook)
        notebook.add(css_frame, text="CSS Editor")
        
        # CSS text area
        css_text = scrolledtext.ScrolledText(css_frame, wrap=tk.WORD, font=('Consolas', 11))
        css_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Load existing CSS
        css_text.insert('1.0', self.load_custom_css())
        
        # CSS buttons frame
        css_buttons_frame = tk.Frame(css_frame)
        css_buttons_frame.pack(fill=tk.X, padx=5, pady=5)
        
        def apply_css():
            css_code = css_text.get('1.0', tk.END).strip()
            self.inject_custom_css(css_code)
        
        def save_css():
            css_code = css_text.get('1.0', tk.END).strip()
            if self.save_custom_css(css_code):
                messagebox.showinfo("Success", "CSS saved successfully!")
        
        def load_css_file():
            file_path = filedialog.askopenfilename(
                title="Load CSS File",
                filetypes=[("CSS files", "*.css"), ("All files", "*.*")]
            )
            if file_path:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        css_text.delete('1.0', tk.END)
                        css_text.insert('1.0', f.read())
                except Exception as e:
                    messagebox.showerror("Error", f"Error loading CSS file: {e}")
        
        tk.Button(css_buttons_frame, text="Apply CSS", command=apply_css).pack(side=tk.LEFT, padx=5)
        tk.Button(css_buttons_frame, text="Save CSS", command=save_css).pack(side=tk.LEFT, padx=5)
        tk.Button(css_buttons_frame, text="Load File", command=load_css_file).pack(side=tk.LEFT, padx=5)
        tk.Button(css_buttons_frame, text="Clear", command=lambda: css_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=5)
        
        # CSS Examples tab
        examples_frame = ttk.Frame(notebook)
        notebook.add(examples_frame, text="Examples")
        
        examples_text = scrolledtext.ScrolledText(examples_frame, wrap=tk.WORD, font=('Consolas', 11), state='disabled')
        examples_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        css_examples = """
/* Hide advertisements */
.ad, .advertisement, [class*="ad-"], [id*="ad-"] {
    display: none !important;
}

/* Dark mode for websites */
body {
    background-color: #2b2b2b !important;
    color: #ffffff !important;
}

/* Custom fonts */
* {
    font-family: 'Arial', sans-serif !important;
}

/* Hide cookie banners */
[class*="cookie"], [id*="cookie"], [class*="gdpr"], [id*="gdpr"] {
    display: none !important;
}

/* Custom button styling */
button, input[type="button"], input[type="submit"] {
    background-color: #0078d4 !important;
    color: white !important;
    border: none !important;
    border-radius: 4px !important;
    padding: 8px 16px !important;
}

/* Remove autoplay from videos */
video {
    autoplay: false !important;
}

/* Increase text readability */
p, div, span {
    line-height: 1.6 !important;
    font-size: 16px !important;
}

/* Hide social media widgets */
[class*="social"], [id*="social"], [class*="share"], [id*="share"] {
    display: none !important;
}
        """
        
        examples_text.config(state='normal')
        examples_text.insert('1.0', css_examples.strip())
        examples_text.config(state='disabled')
        
        def copy_example():
            css_text.delete('1.0', tk.END)
            css_text.insert('1.0', css_examples.strip())
            notebook.select(css_frame)
        
        tk.Button(examples_frame, text="Copy to Editor", command=copy_example).pack(pady=5)
    
    # JAVASCRIPT INJECTION SYSTEM
    def inject_custom_js(self, js_code=None):
        """Inject custom JavaScript into the current page"""
        if not js_code:
            js_code = self.load_custom_js()
        
        if js_code and self.app.browser:
            # Wrap in try-catch for safety
            safe_js = f"""
            (function() {{
                try {{
                    {js_code}
                    return 'Custom JavaScript executed successfully';
                }} catch (error) {{
                    return 'JavaScript error: ' + error.message;
                }}
            }})();
            """
            
            self.app.browser.ExecuteFunction(safe_js, self.on_js_injected)
    
    def on_js_injected(self, result):
        """Handle JavaScript injection result"""
        print(f"✅ {result}")
    
    def load_custom_js(self):
        """Load custom JavaScript from file"""
        try:
            if os.path.exists(self.custom_js_file):
                with open(self.custom_js_file, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            print(f"❌ Error loading custom JavaScript: {e}")
        return ""
    
    def save_custom_js(self, js_code):
        """Save custom JavaScript to file"""
        try:
            with open(self.custom_js_file, 'w', encoding='utf-8') as f:
                f.write(js_code)
            print("✅ Custom JavaScript saved")
            return True
        except Exception as e:
            print(f"❌ Error saving custom JavaScript: {e}")
            return False
    
    def open_js_injector(self):
        """Open JavaScript injection window"""
        js_window = tk.Toplevel(self.app.root)
        js_window.title("JavaScript Injector")
        js_window.geometry("800x600")
        js_window.transient(self.app.root)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(js_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # JavaScript Editor tab
        js_frame = ttk.Frame(notebook)
        notebook.add(js_frame, text="JavaScript Editor")
        
        # JavaScript text area
        js_text = scrolledtext.ScrolledText(js_frame, wrap=tk.WORD, font=('Consolas', 11))
        js_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Load existing JavaScript
        js_text.insert('1.0', self.load_custom_js())
        
        # JavaScript buttons frame
        js_buttons_frame = tk.Frame(js_frame)
        js_buttons_frame.pack(fill=tk.X, padx=5, pady=5)
        
        def execute_js():
            js_code = js_text.get('1.0', tk.END).strip()
            self.inject_custom_js(js_code)
        
        def save_js():
            js_code = js_text.get('1.0', tk.END).strip()
            if self.save_custom_js(js_code):
                messagebox.showinfo("Success", "JavaScript saved successfully!")
        
        def load_js_file():
            file_path = filedialog.askopenfilename(
                title="Load JavaScript File",
                filetypes=[("JavaScript files", "*.js"), ("All files", "*.*")]
            )
            if file_path:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        js_text.delete('1.0', tk.END)
                        js_text.insert('1.0', f.read())
                except Exception as e:
                    messagebox.showerror("Error", f"Error loading JavaScript file: {e}")
        
        tk.Button(js_buttons_frame, text="Execute", command=execute_js).pack(side=tk.LEFT, padx=5)
        tk.Button(js_buttons_frame, text="Save", command=save_js).pack(side=tk.LEFT, padx=5)
        tk.Button(js_buttons_frame, text="Load File", command=load_js_file).pack(side=tk.LEFT, padx=5)
        tk.Button(js_buttons_frame, text="Clear", command=lambda: js_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=5)
        
        # JavaScript Examples tab
        examples_frame = ttk.Frame(notebook)
        notebook.add(examples_frame, text="Examples")
        
        examples_text = scrolledtext.ScrolledText(examples_frame, wrap=tk.WORD, font=('Consolas', 11), state='disabled')
        examples_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        js_examples = """
// Remove all advertisements
document.querySelectorAll('.ad, .advertisement, [class*="ad-"], [id*="ad-"]').forEach(el => el.remove());

// Auto-scroll to bottom
window.scrollTo(0, document.body.scrollHeight);

// Remove all videos
document.querySelectorAll('video').forEach(video => video.remove());

// Change all links to open in new tab
document.querySelectorAll('a').forEach(link => link.target = '_blank');

// Block all popup windows
window.open = function() { return null; };

// Auto-click "Accept Cookies" buttons
setTimeout(() => {
    const buttons = document.querySelectorAll('button, a');
    buttons.forEach(btn => {
        if (/accept|agree|ok|continue/i.test(btn.textContent)) {
            btn.click();
        }
    });
}, 2000);

// Replace all images with placeholders
document.querySelectorAll('img').forEach(img => {
    img.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iI2RkZCIvPjx0ZXh0IHg9IjUwIiB5PSI1MCIgZm9udC1mYW1pbHk9IkFyaWFsIiBmb250LXNpemU9IjE0IiBmaWxsPSIjOTk5IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkeT0iLjNlbSI+SW1hZ2U8L3RleHQ+PC9zdmc+';
});

// Dark mode toggle
if (document.body.style.backgroundColor !== 'rgb(43, 43, 43)') {
    document.body.style.backgroundColor = '#2b2b2b';
    document.body.style.color = '#ffffff';
    document.querySelectorAll('*').forEach(el => {
        el.style.backgroundColor = '#2b2b2b';
        el.style.color = '#ffffff';
    });
} else {
    document.body.style.backgroundColor = '';
    document.body.style.color = '';
    document.querySelectorAll('*').forEach(el => {
        el.style.backgroundColor = '';
        el.style.color = '';
    });
}

// Print all form data
const forms = document.querySelectorAll('form');
forms.forEach((form, index) => {
    console.log(`Form ${index}:`, new FormData(form));
});
        """
        
        examples_text.config(state='normal')
        examples_text.insert('1.0', js_examples.strip())
        examples_text.config(state='disabled')
        
        def copy_js_example():
            js_text.delete('1.0', tk.END)
            js_text.insert('1.0', js_examples.strip())
            notebook.select(js_frame)
        
        tk.Button(examples_frame, text="Copy to Editor", command=copy_js_example).pack(pady=5)
    
    # USER SCRIPTS SYSTEM
    def load_user_scripts(self):
        """Load user scripts from directory"""
        try:
            for filename in os.listdir(self.user_scripts_dir):
                if filename.endswith('.js'):
                    filepath = os.path.join(self.user_scripts_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.user_scripts[filename] = {
                            'code': f.read(),
                            'enabled': True,
                            'auto_run': False
                        }
            print(f"✅ Loaded {len(self.user_scripts)} user scripts")
        except Exception as e:
            print(f"❌ Error loading user scripts: {e}")
    
    def save_user_script(self, name, code, enabled=True, auto_run=False):
        """Save a user script"""
        try:
            if not name.endswith('.js'):
                name += '.js'
            
            filepath = os.path.join(self.user_scripts_dir, name)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            
            self.user_scripts[name] = {
                'code': code,
                'enabled': enabled,
                'auto_run': auto_run
            }
            
            print(f"✅ User script saved: {name}")
            return True
        except Exception as e:
            print(f"❌ Error saving user script: {e}")
            return False
    
    def run_user_script(self, script_name):
        """Run a specific user script"""
        if script_name in self.user_scripts and self.user_scripts[script_name]['enabled']:
            self.inject_custom_js(self.user_scripts[script_name]['code'])
    
    def run_auto_scripts(self):
        """Run all auto-run user scripts"""
        for script_name, script_data in self.user_scripts.items():
            if script_data['enabled'] and script_data['auto_run']:
                self.run_user_script(script_name)
    
    # CONTENT FILTERS & AD BLOCKER
    def load_content_filters(self):
        """Load content filters"""
        try:
            if os.path.exists(self.filters_file):
                with open(self.filters_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"❌ Error loading content filters: {e}")
        
        # Default filters
        return {
            'ad_selectors': [
                '.ad', '.ads', '.advertisement', '.banner',
                '[class*="ad-"]', '[id*="ad-"]', '[class*="google-ad"]',
                '.sponsored', '.promo', '.popup'
            ],
            'blocked_domains': [
                'doubleclick.net', 'googlesyndication.com', 'googleadservices.com',
                'facebook.com/tr', 'google-analytics.com', 'googletagmanager.com'
            ],
            'blocked_keywords': [
                'advertisement', 'sponsored', 'promotion', 'popup'
            ]
        }
    
    def save_content_filters(self):
        """Save content filters"""
        try:
            with open(self.filters_file, 'w', encoding='utf-8') as f:
                json.dump(self.content_filters, f, indent=2)
            print("✅ Content filters saved")
        except Exception as e:
            print(f"❌ Error saving content filters: {e}")
    
    def apply_ad_blocker(self):
        """Apply ad blocking rules"""
        if not self.ad_blocker_enabled or not self.app.browser:
            return
        
        # Build CSS to hide ad elements
        ad_selectors = ', '.join(self.content_filters['ad_selectors'])
        css_code = f"{ad_selectors} {{ display: none !important; }}"
        
        # Build JavaScript to remove ad elements
        js_code = f"""
        // Remove ad elements
        const adSelectors = {json.dumps(self.content_filters['ad_selectors'])};
        adSelectors.forEach(selector => {{
            document.querySelectorAll(selector).forEach(el => el.remove());
        }});
        
        // Block tracking scripts
        const blockedDomains = {json.dumps(self.content_filters['blocked_domains'])};
        const originalFetch = window.fetch;
        window.fetch = function(...args) {{
            const url = args[0];
            if (blockedDomains.some(domain => url.includes(domain))) {{
                return Promise.reject('Blocked by ad blocker');
            }}
            return originalFetch.apply(this, args);
        }};
        """
        
        # Apply both CSS and JavaScript
        self.inject_custom_css(css_code)
        self.inject_custom_js(js_code)
    
    def toggle_ad_blocker(self):
        """Toggle ad blocker on/off"""
        self.ad_blocker_enabled = not self.ad_blocker_enabled
        print(f"✅ Ad blocker {'enabled' if self.ad_blocker_enabled else 'disabled'}")
        
        if self.ad_blocker_enabled:
            self.apply_ad_blocker()
    
    # CUSTOM THEMES
    def load_custom_themes(self):
        """Load custom themes"""
        try:
            if os.path.exists(self.themes_file):
                with open(self.themes_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"❌ Error loading custom themes: {e}")
        return {}
    
    def save_custom_themes(self):
        """Save custom themes"""
        try:
            with open(self.themes_file, 'w', encoding='utf-8') as f:
                json.dump(self.custom_themes, f, indent=2)
            print("✅ Custom themes saved")
        except Exception as e:
            print(f"❌ Error saving custom themes: {e}")
    
    def create_theme(self, name, css_code):
        """Create a new custom theme"""
        self.custom_themes[name] = {
            'css': css_code,
            'created': datetime.now().isoformat()
        }
        self.save_custom_themes()
        print(f"✅ Theme created: {name}")
    
    def apply_theme(self, theme_name):
        """Apply a custom theme"""
        if theme_name in self.custom_themes:
            css_code = self.custom_themes[theme_name]['css']
            self.inject_custom_css(css_code)
            print(f"✅ Theme applied: {theme_name}")
    
    # PAGE MODIFICATION UTILITIES
    def remove_elements_by_selector(self, selector):
        """Remove elements by CSS selector"""
        js_code = f"""
        document.querySelectorAll('{selector}').forEach(el => el.remove());
        return `Removed elements matching: {selector}`;
        """
        if self.app.browser:
            self.app.browser.ExecuteFunction(js_code, self.on_js_injected)
    
    def modify_page_content(self, modifications):
        """Apply multiple page modifications"""
        js_commands = []
        
        for mod in modifications:
            if mod['type'] == 'remove':
                js_commands.append(f"document.querySelectorAll('{mod['selector']}').forEach(el => el.remove());")
            elif mod['type'] == 'hide':
                js_commands.append(f"document.querySelectorAll('{mod['selector']}').forEach(el => el.style.display = 'none');")
            elif mod['type'] == 'replace_text':
                js_commands.append(f"""
                document.querySelectorAll('{mod['selector']}').forEach(el => {{
                    el.textContent = el.textContent.replace(/{mod['from']}/g, '{mod['to']}');
                }});
                """)
        
        if js_commands and self.app.browser:
            combined_js = '\n'.join(js_commands) + "\nreturn 'Page modifications applied';"
            self.app.browser.ExecuteFunction(combined_js, self.on_js_injected)
    
    def cleanup(self):
        """Cleanup customization resources"""
        try:
            # Save current state
            self.save_content_filters()
            self.save_custom_themes()
            print("✅ Customization cleanup completed")
        except Exception as e:
            print(f"❌ Error during customization cleanup: {e}")