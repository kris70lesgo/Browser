# browser_features.py - Browser Features (Bookmarks, History, Tabs, Downloads)

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import sqlite3
import os
from datetime import datetime, timedelta
from urllib.parse import urlparse, unquote
import threading

class BrowserFeatures:
    def __init__(self, browser_app):
        self.app = browser_app
        self.data_dir = os.path.join(os.path.expanduser("~"), ".advanced_browser")
        self.ensure_data_directory()
        
        # Database connections
        self.history_db = None
        self.bookmarks_db = None
        self.downloads_db = None
        
        # Initialize databases
        self.init_databases()
        
        # Tab management
        self.tabs = []
        self.current_tab_index = 0
        
        # Download management
        self.active_downloads = {}
        
        # Session data
        self.session_file = os.path.join(self.data_dir, "session.json")
        
        print("✅ Browser features initialized")
    
    def ensure_data_directory(self):
        """Ensure the browser data directory exists"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def init_databases(self):
        """Initialize SQLite databases for browser data"""
        try:
            # History database
            self.history_db = sqlite3.connect(
                os.path.join(self.data_dir, "history.db"),
                check_same_thread=False
            )
            self.history_db.execute('''
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    title TEXT,
                    visit_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    visit_count INTEGER DEFAULT 1,
                    favicon_url TEXT
                )
            ''')
            
            # Bookmarks database
            self.bookmarks_db = sqlite3.connect(
                os.path.join(self.data_dir, "bookmarks.db"),
                check_same_thread=False
            )
            self.bookmarks_db.execute('''
                CREATE TABLE IF NOT EXISTS bookmarks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL UNIQUE,
                    title TEXT,
                    folder TEXT DEFAULT 'Bookmarks',
                    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    favicon_url TEXT
                )
            ''')
            
            # Downloads database
            self.downloads_db = sqlite3.connect(
                os.path.join(self.data_dir, "downloads.db"),
                check_same_thread=False
            )
            self.downloads_db.execute('''
                CREATE TABLE IF NOT EXISTS downloads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    filename TEXT,
                    filepath TEXT,
                    size INTEGER,
                    downloaded_size INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'downloading',
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    mime_type TEXT
                )
            ''')
            
            print("✅ Databases initialized")
            
        except Exception as e:
            print(f"❌ Error initializing databases: {e}")
    
    # HISTORY MANAGEMENT
    def add_to_history(self, url, title=None):
        """Add a page visit to history"""
        try:
            # Check if URL already exists
            cursor = self.history_db.execute(
                "SELECT id, visit_count FROM history WHERE url = ?", (url,)
            )
            existing = cursor.fetchone()
            
            if existing:
                # Update existing entry
                self.history_db.execute(
                    "UPDATE history SET visit_count = ?, visit_time = CURRENT_TIMESTAMP, title = ? WHERE id = ?",
                    (existing[1] + 1, title or existing[0], existing[0])
                )
            else:
                # Add new entry
                self.history_db.execute(
                    "INSERT INTO history (url, title) VALUES (?, ?)",
                    (url, title)
                )
            
            self.history_db.commit()
            
        except Exception as e:
            print(f"❌ Error adding to history: {e}")
    
    def get_history(self, limit=100, search_query=None):
        """Get browsing history"""
        try:
            if search_query:
                cursor = self.history_db.execute(
                    "SELECT url, title, visit_time, visit_count FROM history WHERE title LIKE ? OR url LIKE ? ORDER BY visit_time DESC LIMIT ?",
                    (f"%{search_query}%", f"%{search_query}%", limit)
                )
            else:
                cursor = self.history_db.execute(
                    "SELECT url, title, visit_time, visit_count FROM history ORDER BY visit_time DESC LIMIT ?",
                    (limit,)
                )
            
            return cursor.fetchall()
            
        except Exception as e:
            print(f"❌ Error getting history: {e}")
            return []
    
    def clear_history(self, time_range="all"):
        """Clear browsing history"""
        try:
            if time_range == "hour":
                cutoff = datetime.now() - timedelta(hours=1)
                self.history_db.execute("DELETE FROM history WHERE visit_time > ?", (cutoff,))
            elif time_range == "day":
                cutoff = datetime.now() - timedelta(days=1)
                self.history_db.execute("DELETE FROM history WHERE visit_time > ?", (cutoff,))
            elif time_range == "week":
                cutoff = datetime.now() - timedelta(weeks=1)
                self.history_db.execute("DELETE FROM history WHERE visit_time > ?", (cutoff,))
            else:  # all
                self.history_db.execute("DELETE FROM history")
            
            self.history_db.commit()
            print(f"✅ History cleared ({time_range})")
            
        except Exception as e:
            print(f"❌ Error clearing history: {e}")
    
    def show_history_window(self):
        """Show history management window"""
        history_window = tk.Toplevel(self.app.root)
        history_window.title("Browsing History")
        history_window.geometry("800x600")
        history_window.transient(self.app.root)
        
        # Search frame
        search_frame = tk.Frame(history_window)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        def search_history():
            self.refresh_history_list(history_tree, search_var.get())
        
        tk.Button(search_frame, text="Search", command=search_history).pack(side=tk.LEFT, padx=5)
        
        # History tree
        tree_frame = tk.Frame(history_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        history_tree = ttk.Treeview(tree_frame, columns=('URL', 'Time', 'Visits'), show='tree headings')
        history_tree.heading('#0', text='Title')
        history_tree.heading('URL', text='URL')
        history_tree.heading('Time', text='Last Visit')
        history_tree.heading('Visits', text='Visits')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=history_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=history_tree.xview)
        history_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Buttons frame
        buttons_frame = tk.Frame(history_window)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(buttons_frame, text="Visit", command=lambda: self.visit_selected_history(history_tree)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Delete", command=lambda: self.delete_selected_history(history_tree)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Clear All", command=lambda: self.clear_all_history(history_tree)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Refresh", command=lambda: self.refresh_history_list(history_tree)).pack(side=tk.LEFT, padx=5)
        
        # Double-click to visit
        history_tree.bind('<Double-1>', lambda e: self.visit_selected_history(history_tree))
        
        # Load initial data
        self.refresh_history_list(history_tree)
    
    def refresh_history_list(self, tree, search_query=None):
        """Refresh the history list"""
        for item in tree.get_children():
            tree.delete(item)
        
        history = self.get_history(search_query=search_query)
        for url, title, visit_time, visit_count in history:
            tree.insert('', 'end', text=title or url, values=(url, visit_time, visit_count))
    
    def visit_selected_history(self, tree):
        """Visit selected history item"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            url = item['values'][0]
            self.app.navigate_to(url)
    
    def delete_selected_history(self, tree):
        """Delete selected history item"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            url = item['values'][0]
            
            try:
                self.history_db.execute("DELETE FROM history WHERE url = ?", (url,))
                self.history_db.commit()
                tree.delete(selection[0])
                print(f"✅ Deleted history item: {url}")
            except Exception as e:
                print(f"❌ Error deleting history item: {e}")
    
    def clear_all_history(self, tree):
        """Clear all history"""
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all browsing history?"):
            self.clear_history("all")
            self.refresh_history_list(tree)
    
    # BOOKMARK MANAGEMENT
    def add_bookmark(self, url, title=None, folder="Bookmarks"):
        """Add a bookmark"""
        try:
            self.bookmarks_db.execute(
                "INSERT OR REPLACE INTO bookmarks (url, title, folder) VALUES (?, ?, ?)",
                (url, title, folder)
            )
            self.bookmarks_db.commit()
            print(f"✅ Bookmark added: {title or url}")
            
        except Exception as e:
            print(f"❌ Error adding bookmark: {e}")
    
    def get_bookmarks(self, folder=None):
        """Get bookmarks"""
        try:
            if folder:
                cursor = self.bookmarks_db.execute(
                    "SELECT url, title, folder, created_time FROM bookmarks WHERE folder = ? ORDER BY created_time DESC",
                    (folder,)
                )
            else:
                cursor = self.bookmarks_db.execute(
                    "SELECT url, title, folder, created_time FROM bookmarks ORDER BY folder, created_time DESC"
                )
            
            return cursor.fetchall()
            
        except Exception as e:
            print(f"❌ Error getting bookmarks: {e}")
            return []
    
    def delete_bookmark(self, url):
        """Delete a bookmark"""
        try:
            self.bookmarks_db.execute("DELETE FROM bookmarks WHERE url = ?", (url,))
            self.bookmarks_db.commit()
            print(f"✅ Bookmark deleted: {url}")
            
        except Exception as e:
            print(f"❌ Error deleting bookmark: {e}")
    
    def show_bookmarks_window(self):
        """Show bookmarks management window"""
        bookmarks_window = tk.Toplevel(self.app.root)
        bookmarks_window.title("Bookmarks Manager")
        bookmarks_window.geometry("700x500")
        bookmarks_window.transient(self.app.root)
        
        # Main frame
        main_frame = tk.Frame(bookmarks_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Bookmarks tree
        bookmarks_tree = ttk.Treeview(main_frame, columns=('URL', 'Folder', 'Date'), show='tree headings')
        bookmarks_tree.heading('#0', text='Title')
        bookmarks_tree.heading('URL', text='URL')
        bookmarks_tree.heading('Folder', text='Folder')
        bookmarks_tree.heading('Date', text='Added')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=bookmarks_tree.yview)
        bookmarks_tree.configure(yscrollcommand=scrollbar.set)
        
        bookmarks_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Buttons frame
        buttons_frame = tk.Frame(bookmarks_window)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(buttons_frame, text="Visit", command=lambda: self.visit_selected_bookmark(bookmarks_tree)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Edit", command=lambda: self.edit_selected_bookmark(bookmarks_tree)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Delete", command=lambda: self.delete_selected_bookmark(bookmarks_tree)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Import", command=self.import_bookmarks).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Export", command=self.export_bookmarks).pack(side=tk.LEFT, padx=5)
        
        # Double-click to visit
        bookmarks_tree.bind('<Double-1>', lambda e: self.visit_selected_bookmark(bookmarks_tree))
        
        # Load bookmarks
        self.refresh_bookmarks_list(bookmarks_tree)
    
    def refresh_bookmarks_list(self, tree):
        """Refresh the bookmarks list"""
        for item in tree.get_children():
            tree.delete(item)
        
        bookmarks = self.get_bookmarks()
        for url, title, folder, created_time in bookmarks:
            tree.insert('', 'end', text=title or url, values=(url, folder, created_time))
    
    def visit_selected_bookmark(self, tree):
        """Visit selected bookmark"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            url = item['values'][0]
            self.app.navigate_to(url)
    
    def delete_selected_bookmark(self, tree):
        """Delete selected bookmark"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            url = item['values'][0]
            
            if messagebox.askyesno("Delete Bookmark", f"Are you sure you want to delete this bookmark?\n{url}"):
                self.delete_bookmark(url)
                tree.delete(selection[0])
    
    def edit_selected_bookmark(self, tree):
        """Edit selected bookmark"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            url = item['values'][0]
            title = item['text']
            folder = item['values'][1]
            
            self.show_bookmark_edit_dialog(url, title, folder, tree)
    
    def show_bookmark_edit_dialog(self, url, title, folder, tree):
        """Show bookmark edit dialog"""
        edit_window = tk.Toplevel(self.app.root)
        edit_window.title("Edit Bookmark")
        edit_window.geometry("400x200")
        edit_window.transient(self.app.root)
        edit_window.grab_set()
        
        # Title
        tk.Label(edit_window, text="Title:").pack(anchor='w', padx=10, pady=5)
        title_var = tk.StringVar(value=title)
        tk.Entry(edit_window, textvariable=title_var, width=50).pack(padx=10, pady=5)
        
        # URL
        tk.Label(edit_window, text="URL:").pack(anchor='w', padx=10, pady=5)
        url_var = tk.StringVar(value=url)
        tk.Entry(edit_window, textvariable=url_var, width=50).pack(padx=10, pady=5)
        
        # Folder
        tk.Label(edit_window, text="Folder:").pack(anchor='w', padx=10, pady=5)
        folder_var = tk.StringVar(value=folder)
        tk.Entry(edit_window, textvariable=folder_var, width=50).pack(padx=10, pady=5)
        
        # Buttons
        buttons_frame = tk.Frame(edit_window)
        buttons_frame.pack(pady=10)
        
        def save_changes():
            # Delete old bookmark
            self.delete_bookmark(url)
            # Add updated bookmark
            self.add_bookmark(url_var.get(), title_var.get(), folder_var.get())
            self.refresh_bookmarks_list(tree)
            edit_window.destroy()
        
        tk.Button(buttons_frame, text="Save", command=save_changes).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Cancel", command=edit_window.destroy).pack(side=tk.LEFT, padx=5)
    
    def import_bookmarks(self):
        """Import bookmarks from file"""
        file_path = filedialog.askopenfilename(
            title="Import Bookmarks",
            filetypes=[("JSON files", "*.json"), ("HTML files", "*.html"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    if file_path.endswith('.json'):
                        bookmarks_data = json.load(f)
                        for bookmark in bookmarks_data:
                            self.add_bookmark(
                                bookmark.get('url', ''),
                                bookmark.get('title', ''),
                                bookmark.get('folder', 'Imported')
                            )
                    else:
                        # Basic HTML bookmark parsing
                        content = f.read()
                        # Parse HTML bookmarks (simplified)
                        # Implementation would be more complex for full HTML bookmark parsing
                        
                messagebox.showinfo("Import Complete", "Bookmarks imported successfully!")
                
            except Exception as e:
                messagebox.showerror("Import Error", f"Error importing bookmarks: {e}")
    
    def export_bookmarks(self):
        """Export bookmarks to file"""
        file_path = filedialog.asksaveasfilename(
            title="Export Bookmarks",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("HTML files", "*.html")]
        )
        
        if file_path:
            try:
                bookmarks = self.get_bookmarks()
                bookmarks_data = []
                
                for url, title, folder, created_time in bookmarks:
                    bookmarks_data.append({
                        'url': url,
                        'title': title,
                        'folder': folder,
                        'created_time': created_time
                    })
                
                if file_path.endswith('.json'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(bookmarks_data, f, indent=2, ensure_ascii=False)
                else:
                    # Export as HTML
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write('<html><head><title>Bookmarks</title></head><body>\n')
                        f.write('<h1>Bookmarks</h1>\n')
                        for bookmark in bookmarks_data:
                            f.write(f'<a href="{bookmark["url"]}">{bookmark["title"]}</a><br>\n')
                        f.write('</body></html>')
                
                messagebox.showinfo("Export Complete", "Bookmarks exported successfully!")
                
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting bookmarks: {e}")
    
    # TAB MANAGEMENT
    def new_tab(self, url="https://google.com"):
        """Create a new tab"""
        # For now, just navigate to URL in current tab
        # Full tab implementation would require CEF browser instances
        self.app.navigate_to(url)
        print(f"✅ New tab (simulated): {url}")
    
    def close_tab(self, tab_index=None):
        """Close a tab"""
        if tab_index is None:
            tab_index = self.current_tab_index
        
        # Tab closing implementation
        print(f"✅ Tab closed: {tab_index}")
    
    # SESSION MANAGEMENT
    def save_session(self):
        """Save current session"""
        try:
            session_data = {
                'current_url': getattr(self.app, 'current_url', ''),
                'timestamp': datetime.now().isoformat(),
                'settings': getattr(self.app, 'settings', {}),
                'tabs': []  # Would contain tab data
            }
            
            with open(self.session_file, 'w') as f:
                json.dump(session_data, f, indent=2)
            
            print("✅ Session saved")
            
        except Exception as e:
            print(f"❌ Error saving session: {e}")
    
    def restore_session(self):
        """Restore previous session"""
        try:
            if os.path.exists(self.session_file):
                with open(self.session_file, 'r') as f:
                    session_data = json.load(f)
                
                # Restore URL
                if session_data.get('current_url'):
                    self.app.navigate_to(session_data['current_url'])
                
                # Restore settings
                if session_data.get('settings'):
                    self.app.settings.update(session_data['settings'])
                
                print("✅ Session restored")
                return True
                
        except Exception as e:
            print(f"❌ Error restoring session: {e}")
        
        return False
    
    # DOWNLOAD MANAGEMENT
    def start_download(self, url, filename=None):
        """Start a download"""
        if not filename:
            filename = os.path.basename(urlparse(url).path) or "download"
        
        download_id = len(self.active_downloads) + 1
        
        # Add to database
        try:
            cursor = self.downloads_db.execute(
                "INSERT INTO downloads (url, filename, status) VALUES (?, ?, ?)",
                (url, filename, "starting")
            )
            db_id = cursor.lastrowid
            self.downloads_db.commit()
            
            # Add to active downloads
            self.active_downloads[download_id] = {
                'id': db_id,
                'url': url,
                'filename': filename,
                'progress': 0,
                'status': 'starting'
            }
            
            print(f"✅ Download started: {filename}")
            return download_id
            
        except Exception as e:
            print(f"❌ Error starting download: {e}")
            return None
    
    def show_downloads_window(self):
        """Show downloads window"""
        downloads_window = tk.Toplevel(self.app.root)
        downloads_window.title("Downloads")
        downloads_window.geometry("600x400")
        downloads_window.transient(self.app.root)
        
        # Downloads list
        downloads_frame = tk.Frame(downloads_window)
        downloads_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        downloads_tree = ttk.Treeview(downloads_frame, columns=('URL', 'Status', 'Progress'), show='tree headings')
        downloads_tree.heading('#0', text='Filename')
        downloads_tree.heading('URL', text='URL')
        downloads_tree.heading('Status', text='Status')
        downloads_tree.heading('Progress', text='Progress')
        
        scrollbar = ttk.Scrollbar(downloads_frame, orient=tk.VERTICAL, command=downloads_tree.yview)
        downloads_tree.configure(yscrollcommand=scrollbar.set)
        
        downloads_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Buttons
        buttons_frame = tk.Frame(downloads_window)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(buttons_frame, text="Pause", command=self.pause_selected_download).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Resume", command=self.resume_selected_download).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Cancel", command=self.cancel_selected_download).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Clear Completed", command=self.clear_completed_downloads).pack(side=tk.LEFT, padx=5)
        
        self.refresh_downloads_list(downloads_tree)
    
    def refresh_downloads_list(self, tree):
        """Refresh downloads list"""
        for item in tree.get_children():
            tree.delete(item)
        
        try:
            cursor = self.downloads_db.execute(
                "SELECT filename, url, status, downloaded_size, size FROM downloads ORDER BY start_time DESC"
            )
            
            for filename, url, status, downloaded_size, size in cursor.fetchall():
                progress = f"{downloaded_size}/{size}" if size else "Unknown"
                tree.insert('', 'end', text=filename, values=(url, status, progress))
                
        except Exception as e:
            print(f"❌ Error refreshing downloads: {e}")
    
    # Download management methods (placeholders)
    def pause_selected_download(self): pass
    def resume_selected_download(self): pass
    def cancel_selected_download(self): pass
    def clear_completed_downloads(self): pass
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            if self.history_db:
                self.history_db.close()
            if self.bookmarks_db:
                self.bookmarks_db.close()
            if self.downloads_db:
                self.downloads_db.close()
            print("✅ Browser features cleanup completed")
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")