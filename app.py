# app.py
import webview
import asyncio
from automation.browser_tasks import get_title

class API:
    def fetch_title(self, url):
        # JS will call this synchronously; return the value
        return asyncio.run(get_title(url))

if __name__ == "__main__":
    api = API()
    window = webview.create_window(
        "Browser wrapper",
        url="templates/index.html",
        js_api=api,
        width=1000,
        height=700,
        resizable=True
    )
    webview.start(debug=True)