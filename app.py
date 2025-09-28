# app.py
import os
import json
import webview
from datetime import datetime

# import your manager (make sure playwright_manager.py is in project root or python path)
from playwright_manager import PlaywrightManager

# Start Playwright manager (runs its own event loop in a background thread)
pm = PlaywrightManager(headless=True)
pm.start()  # this should return quickly; PlaywrightManager should set up its event loop in background

# Simple API exposed to JS
class API:
    def fetch_title(self, url):
        """
        Called from JS: await pywebview.api.fetch_title(url)
        Returns a JSON-serializable dict so frontend can easily handle errors.
        """
        try:
            # Use PlaywrightManager's synchronous wrapper which schedules work on the background loop
            title = pm.get_title(url, timeout=15)
            return {"ok": True, "title": title}
        except Exception as e:
            # include error string for quick debugging in frontend
            return {"ok": False, "error": str(e)}

    def ping(self):
        return {"ok": True, "time": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    # compute file:// absolute path to your index.html inside templates/
    index_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "templates", "index.html"))
    index_url = f"file://{index_path}"

    api = API()
    window = webview.create_window(
        "Browser wrapper",
        url=index_url,
        js_api=api,
        width=1000,
        height=700,
        resizable=True
    )

    try:
        # This call blocks until the window closes
        webview.start(debug=True)
    finally:
        # clean shutdown of Playwright background loop/resources
        try:
            pm.stop()
        except Exception:
            # swallow errors on shutdown, but you can log if needed
            pass
