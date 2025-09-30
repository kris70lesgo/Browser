# browser_ui.py - Custom UI Components and Styling

import tkinter as tk
from tkinter import ttk
import threading
from datetime import datetime

class BrowserUI:
    def __init__(self, root, browser_app):
        self.root = root
        self.app = browser_app
        
        # UI Components
        self.menubar = None
        self.toolbar = None
        self.browser_frame = None
        self.status_bar = None
        self.sidebar = None
        
        # Navigation components
        self.url_var = tk.StringVar(value="https://google.com")
        self.url_entry = None
        self.back_btn = None
        self.forward_btn = None
        self.reload_btn = None
        self.stop_btn = None
        
        # Status components
        self.status_var = tk.StringVar(value="Ready")
        self.progress_var = tk.DoubleVar()
        self.progress_bar = None
        
        # Theme settings
        self.current_theme = "dark"
        self.themes = {
            "dark": {
                "bg": "#2b2b2b",
                "fg": "#ffffff",
                "toolbar_bg": "#3c3c3c",
                "button_bg": "#555555",
                "button_fg": "#ffffff",
                "entry_bg": "#404040",
                "entry_fg": "#ffffff",
                "accent": "#0078d4"
            },
            "light": {
                "bg": "#ffffff",
                "fg": "#000000",
                "toolbar_bg": "#f0f0f0",
                "button_bg": "#e1e1e1",
                "button_fg": "#000000",
                "entry_bg": "#ffffff",
                "entry_fg": "#000000",
                "accent": "#0078d4"
            },
            "blue": {
                "bg": "#1e3a8a",
                "fg": "#ffffff",
                "toolbar_bg": "#1e40af",
                "button_bg": "#3b82f6",
                "button_fg": "#ffffff",
                "entry_bg": "#1e40af",
                "entry_fg": "#ffffff",
                "accent": "#60a5fa"
            }
        }
        
    def create_interface(self):
        """Create the complete browser interface"""
        self.create_menu_bar()
        self.create_toolbar()
        self.create_main_area()
        self.create_status_bar()
        self.apply_theme()
        
        print("✅ UI Interface created")
    
    def create_menu_bar(self):
        """Create the menu bar with all options"""
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        
        # File menu
        file_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Tab", command=self.app.features.new_tab, accelerator="Ctrl+T")
        file_menu.add_command(label="New Window", command=self.new_window)
        file_menu.add_command(label="New Incognito Window", command=self.new_incognito_window)
        file_menu.add_separator()
        file_menu.add_command(label="Open File...", command=self.open_file)
        file_menu.add_command(label="Save Page As...", command=self.save_page)
        file_menu.add_separator()
        file_menu.add_command(label="Print...", command=self.print_page, accelerator="Ctrl+P")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.app.on_closing)
        
        # Edit menu
        edit_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Cut", command=self.cut, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Find...", command=self.find_in_page, accelerator="Ctrl+F")
        edit_menu.add_command(label="Find Next", command=self.find_next, accelerator="F3")
        
        # View menu
        view_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Reload", command=self.app.reload_page, accelerator="F5")
        view_menu.add_command(label="Force Reload", command=self.force_reload, accelerator="Ctrl+F5")
        view_menu.add_command(label="Stop", command=self.app.stop_loading, accelerator="Esc")
        view_menu.add_separator()
        view_menu.add_command(label="Zoom In", command=self.zoom_in, accelerator="Ctrl++")
        view_menu.add_command(label="Zoom Out", command=self.zoom_out, accelerator="Ctrl+-")
        view_menu.add_command(label="Reset Zoom", command=self.reset_zoom, accelerator="Ctrl+0")
        view_menu.add_separator()
        view_menu.add_command(label="Full Screen", command=self.toggle_fullscreen, accelerator="F11")
        view_menu.add_command(label="Toggle Sidebar", command=self.toggle_sidebar, accelerator="Ctrl+Shift+E")
        
        # Tools menu
        tools_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Downloads", command=self.show_downloads)
        tools_menu.add_command(label="History", command=self.show_history)
        tools_menu.add_command(label="Bookmarks", command=self.show_bookmarks)
        tools_menu.add_separator()
        tools_menu.add_command(label="Developer Tools", command=self.app.open_developer_tools, accelerator="F12")
        tools_menu.add_command(label="JavaScript Console", command=self.open_js_console)
        tools_menu.add_command(label="Network Monitor", command=self.open_network_monitor)
        tools_menu.add_separator()
        tools_menu.add_command(label="Clear Browsing Data", command=self.clear_browsing_data)
        
        # Customize menu
        customize_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Customize", menu=customize_menu)
        customize_menu.add_command(label="Themes", command=self.show_theme_selector)
        customize_menu.add_command(label="Custom CSS", command=self.app.customization.open_css_injector)
        customize_menu.add_command(label="JavaScript Injection", command=self.app.customization.open_js_injector)
        customize_menu.add_command(label="Ad Blocker", command=self.toggle_ad_blocker)
        customize_menu.add_command(label="User Scripts", command=self.manage_user_scripts)
        customize_menu.add_separator()
        customize_menu.add_command(label="Settings", command=self.open_settings)
        
        # Help menu
        help_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_toolbar(self):
        """Create the main toolbar with navigation and tools"""
        self.toolbar = tk.Frame(self.root, height=50)
        self.toolbar.pack(fill=tk.X, padx=5, pady=2)
        self.toolbar.pack_propagate(False)
        
        # Navigation frame
        nav_frame = tk.Frame(self.toolbar)
        nav_frame.pack(side=tk.LEFT, padx=5)
        
        # Navigation buttons
        self.back_btn = tk.Button(nav_frame, text="⬅", width=3, command=self.app.go_back)
        self.back_btn.pack(side=tk.LEFT, padx=1)
        
        self.forward_btn = tk.Button(nav_frame, text="➡", width=3, command=self.app.go_forward)
        self.forward_btn.pack(side=tk.LEFT, padx=1)
        
        self.reload_btn = tk.Button(nav_frame, text="⟳", width=3, command=self.app.reload_page)
        self.reload_btn.pack(side=tk.LEFT, padx=1)
        
        self.stop_btn = tk.Button(nav_frame, text="⏹", width=3, command=self.app.stop_loading)
        self.stop_btn.pack(side=tk.LEFT, padx=1)
        
        self.home_btn = tk.Button(nav_frame, text="🏠", width=3, command=self.app.go_home)
        self.home_btn.pack(side=tk.LEFT, padx=1)
        
        # URL frame
        url_frame = tk.Frame(self.toolbar)
        url_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # Security indicator
        self.security_label = tk.Label(url_frame, text="🔒", width=2)
        self.security_label.pack(side=tk.LEFT)
        
        # URL entry with autocomplete
        self.url_entry = tk.Entry(url_frame, textvariable=self.url_var, font=('Arial', 12))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.url_entry.bind('<Return>', lambda e: self.app.navigate_to_url())
        self.url_entry.bind('<KeyRelease>', self.on_url_change)
        self.url_entry.bind('<FocusIn>', self.on_url_focus)
        
        # Go button
        self.go_btn = tk.Button(url_frame, text="🌐", width=3, command=self.app.navigate_to_url)
        self.go_btn.pack(side=tk.LEFT, padx=2)
        
        # Action buttons frame
        action_frame = tk.Frame(self.toolbar)
        action_frame.pack(side=tk.RIGHT, padx=5)
        
        # Bookmark button
        self.bookmark_btn = tk.Button(action_frame, text="⭐", width=3, command=self.bookmark_current_page)
        self.bookmark_btn.pack(side=tk.LEFT, padx=1)
        
        # Settings button
        self.settings_btn = tk.Button(action_frame, text="⚙", width=3, command=self.open_settings)
        self.settings_btn.pack(side=tk.LEFT, padx=1)
        
        # Menu button
        self.menu_btn = tk.Button(action_frame, text="☰", width=3, command=self.show_main_menu)
        self.menu_btn.pack(side=tk.LEFT, padx=1)
    
    def create_main_area(self):
        """Create the main browsing area"""
        # Main container
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Sidebar (initially hidden)
        self.sidebar = tk.Frame(main_container, width=250)
        self.sidebar_visible = False
        
        # Browser frame
        self.browser_frame = tk.Frame(main_container, bg='white')
        self.browser_frame.pack(fill=tk.BOTH, expand=True)
    
    def create_status_bar(self):
        """Create the status bar"""
        self.status_bar = tk.Frame(self.root, height=25)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_bar.pack_propagate(False)
        
        # Status label
        self.status_label = tk.Label(self.status_bar, textvariable=self.status_var, anchor='w')
        self.status_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(self.status_bar, length=200, mode='determinate', variable=self.progress_var)
        self.progress_bar.pack(side=tk.RIGHT, padx=5, pady=2)
        
        # Zoom level
        self.zoom_var = tk.StringVar(value="100%")
        self.zoom_label = tk.Label(self.status_bar, textvariable=self.zoom_var)
        self.zoom_label.pack(side=tk.RIGHT, padx=5)
    
    def apply_theme(self):
        """Apply the current theme to all UI components"""
        theme = self.themes[self.current_theme]
        
        # Root window
        self.root.configure(bg=theme["bg"])
        
        # Toolbar
        self.toolbar.configure(bg=theme["toolbar_bg"])
        
        # Buttons
        button_style = {
            'bg': theme["button_bg"],
            'fg': theme["button_fg"],
            'activebackground': theme["accent"],
            'activeforeground': theme["button_fg"],
            'bd': 1,
            'relief': 'raised'
        }
        
        buttons = [self.back_btn, self.forward_btn, self.reload_btn, self.stop_btn, 
                  self.home_btn, self.go_btn, self.bookmark_btn, self.settings_btn, self.menu_btn]
        
        for btn in buttons:
            if btn:
                btn.configure(**button_style)
        
        # URL entry
        self.url_entry.configure(
            bg=theme["entry_bg"],
            fg=theme["entry_fg"],
            insertbackground=theme["entry_fg"]
        )
        
        # Status bar
        self.status_bar.configure(bg=theme["toolbar_bg"])
        self.status_label.configure(bg=theme["toolbar_bg"], fg=theme["fg"])
        self.zoom_label.configure(bg=theme["toolbar_bg"], fg=theme["fg"])
        
        # Security label
        self.security_label.configure(bg=theme["toolbar_bg"], fg=theme["fg"])
        
        print(f"✅ Applied {self.current_theme} theme")
    
    def change_theme(self, theme_name):
        """Change the UI theme"""
        if theme_name in self.themes:
            self.current_theme = theme_name
            self.apply_theme()
            self.app.settings['current_theme'] = theme_name
    
    # Event handlers
    def on_url_change(self, event):
        """Handle URL entry changes for autocomplete"""
        # Implement autocomplete functionality
        current_text = self.url_var.get()
        # Add autocomplete logic here
    
    def on_url_focus(self, event):
        """Handle URL entry focus"""
        self.url_entry.select_range(0, tk.END)
    
    def on_load_start(self):
        """Handle page load start"""
        self.status_var.set("Loading...")
        self.progress_var.set(10)
        self.reload_btn.configure(text="⏹")
        
    def on_load_end(self, url, http_code):
        """Handle page load completion"""
        self.status_var.set("Ready")
        self.progress_var.set(100)
        self.url_var.set(url)
        self.reload_btn.configure(text="⟳")
        self.update_navigation_buttons()
        self.update_security_indicator(url)
        
        # Hide progress bar after delay
        self.root.after(1000, lambda: self.progress_var.set(0))
    
    def on_load_error(self, error_code, error_text, failed_url):
        """Handle page load error"""
        self.status_var.set(f"Error: {error_text}")
        self.progress_var.set(0)
        self.reload_btn.configure(text="⟳")
    
    def update_navigation_buttons(self):
        """Update navigation button states"""
        if self.app.browser:
            # Update back button
            if self.app.browser.CanGoBack():
                self.back_btn.configure(state='normal')
            else:
                self.back_btn.configure(state='disabled')
                
            # Update forward button
            if self.app.browser.CanGoForward():
                self.forward_btn.configure(state='normal')
            else:
                self.forward_btn.configure(state='disabled')
    
    def update_security_indicator(self, url):
        """Update security indicator based on URL"""
        if url.startswith('https://'):
            self.security_label.configure(text="🔒", fg="green")
        elif url.startswith('http://'):
            self.security_label.configure(text="🔓", fg="orange")
        else:
            self.security_label.configure(text="ℹ", fg="gray")
    
    # UI Actions
    def bookmark_current_page(self):
        """Bookmark the current page"""
        if self.app.browser:
            url = self.app.current_url
            # Get page title
            self.app.browser.ExecuteFunction("document.title", self.on_get_title_for_bookmark)
    
    def on_get_title_for_bookmark(self, title):
        """Handle title result for bookmarking"""
        self.app.features.add_bookmark(self.app.current_url, title or "Untitled")
    
    def show_theme_selector(self):
        """Show theme selection dialog"""
        theme_window = tk.Toplevel(self.root)
        theme_window.title("Select Theme")
        theme_window.geometry("300x200")
        theme_window.transient(self.root)
        theme_window.grab_set()
        
        tk.Label(theme_window, text="Choose a theme:", font=('Arial', 12, 'bold')).pack(pady=10)
        
        for theme_name in self.themes.keys():
            btn = tk.Button(theme_window, text=theme_name.title(), width=20,
                          command=lambda t=theme_name: [self.change_theme(t), theme_window.destroy()])
            btn.pack(pady=5)
    
    def toggle_sidebar(self):
        """Toggle sidebar visibility"""
        if self.sidebar_visible:
            self.sidebar.pack_forget()
            self.sidebar_visible = False
        else:
            self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
            self.sidebar_visible = True
    
    def show_main_menu(self):
        """Show main menu popup"""
        # Create popup menu
        popup = tk.Menu(self.root, tearoff=0)
        popup.add_command(label="New Tab", command=self.app.features.new_tab)
        popup.add_command(label="History", command=self.show_history)
        popup.add_command(label="Bookmarks", command=self.show_bookmarks)
        popup.add_command(label="Downloads", command=self.show_downloads)
        popup.add_separator()
        popup.add_command(label="Settings", command=self.open_settings)
        
        # Show popup at button location
        try:
            popup.tk_popup(self.menu_btn.winfo_rootx(), self.menu_btn.winfo_rooty() + self.menu_btn.winfo_height())
        finally:
            popup.grab_release()
    
    # Placeholder methods for menu actions
    def new_window(self): pass
    def new_incognito_window(self): pass
    def open_file(self): pass
    def save_page(self): pass
    def print_page(self): pass
    def cut(self): pass
    def copy(self): pass
    def paste(self): pass
    def find_in_page(self): pass
    def find_next(self): pass
    def force_reload(self): pass
    def zoom_in(self): pass
    def zoom_out(self): pass
    def reset_zoom(self): pass
    def toggle_fullscreen(self): pass
    def show_downloads(self): pass
    def show_history(self): pass
    def show_bookmarks(self): pass
    def open_js_console(self): pass
    def open_network_monitor(self): pass
    def clear_browsing_data(self): pass
    def toggle_ad_blocker(self): pass
    def manage_user_scripts(self): pass
    def open_settings(self): pass
    def show_shortcuts(self): pass
    def show_about(self): pass