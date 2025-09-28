# playwright_manager.py
import threading
import asyncio
import os
from playwright.async_api import async_playwright, TimeoutError as PWTimeout

class PlaywrightManager:
    """
    Background Playwright runner with a synchronous API usable from the main thread.
    Start with .start(), call .get_title(url) and stop with .stop().
    """

    def __init__(self, headless=True, download_dir=None):
        self.headless = headless
        self.download_dir = download_dir or os.path.join(os.path.expanduser("~"), "Downloads", "MyBrowser")
        os.makedirs(self.download_dir, exist_ok=True)

        self._thread = None
        self.loop = None
        self._started = threading.Event()

        # will be populated in async setup
        self.pw = None
        self.browser = None
        self.context = None
        self.blocklist = set()

    def start(self, wait_timeout: float = 10.0):
        """Start playwright in a background thread and create the browser & context."""
        def _run():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            self.loop.run_until_complete(self._setup())
            self._started.set()
            self.loop.run_forever()
            # cleanup if the loop stops
            try:
                self.loop.run_until_complete(self._shutdown())
            except Exception:
                pass

        self._thread = threading.Thread(target=_run, daemon=True)
        self._thread.start()

        if not self._started.wait(timeout=wait_timeout):
            raise RuntimeError("PlaywrightManager failed to start within timeout")

    async def _setup(self):
        self.pw = await async_playwright().start()
        # note: headless True recommended for background usage
        self.browser = await self.pw.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(accept_downloads=True)
        await self.context.route("**/*", self._route_handler)

    async def _shutdown(self):
        if self.context:
            await self.context.close()
            self.context = None
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.pw:
            await self.pw.stop()
            self.pw = None

    async def _route_handler(self, route, request):
        # simple substring-based blocklist
        url = request.url
        if any(block in url for block in self.blocklist):
            await route.abort()
        else:
            await route.continue_()

    # ----------------- sync wrappers -----------------
    def get_title(self, url: str, timeout: int = 15) -> str:
        """Synchronously fetch the page title (schedules coroutine on internal loop)."""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._get_title(url, timeout), self.loop)
        return fut.result(timeout=timeout + 5)

    async def _get_title(self, url: str, timeout: int = 15) -> str:
        page = await self.context.new_page()
        try:
            # navigate with timeout in milliseconds
            await page.goto(url, timeout=timeout * 1000)
            # try to ensure title is ready
            try:
                await page.wait_for_load_state("load", timeout=timeout * 1000)
            except Exception:
                pass
            title = await page.title()
            return title or ""
        finally:
            await page.close()

    def add_block_rule(self, substr: str):
        self.blocklist.add(substr)

    def remove_block_rule(self, substr: str):
        self.blocklist.discard(substr)

    def stop(self):
        """Stop the background loop and wait briefly for thread exit."""
        if self.loop:
            self.loop.call_soon_threadsafe(self.loop.stop)
        if self._thread:
            self._thread.join(timeout=3)
