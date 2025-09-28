# playwright_manager.py
import threading
import asyncio
import os
import tempfile
from playwright.async_api import async_playwright, TimeoutError as PWTimeout

class PlaywrightManager:
    def __init__(self, headless=True, download_dir=None):
        self.headless = headless
        self.download_dir = download_dir or os.path.join(os.path.expanduser("~"), "Downloads", "MyBrowser")
        os.makedirs(self.download_dir, exist_ok=True)
        self._thread = None
        self.loop = None
        self._started = threading.Event()
        self.pw = None
        self.browser = None
        self.context = None
        self.blocklist = set()

    def start(self):
        """Start Playwright in a background thread and create a single context for reuse."""
        def _run():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            self.loop.run_until_complete(self._setup())
            self._started.set()
            self.loop.run_forever()
            # cleanup if loop stops
            try:
                self.loop.run_until_complete(self._shutdown())
            except Exception:
                pass

        self._thread = threading.Thread(target=_run, daemon=True)
        self._thread.start()
        # wait until setup done (or timeout)
        if not self._started.wait(timeout=10):
            raise RuntimeError("PlaywrightManager failed to start within 10s")

    async def _setup(self):
        self.pw = await async_playwright().start()
        self.browser = await self.pw.chromium.launch(headless=self.headless)
        # single shared context (change strategy if you want per-tab contexts)
        self.context = await self.browser.new_context(accept_downloads=True)
        await self.context.route("**/*", self._route_handler)

    async def _shutdown(self):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.pw:
            await self.pw.stop()

    async def _route_handler(self, route, request):
        url = request.url
        if any(b in url for b in self.blocklist):
            await route.abort()
        else:
            await route.continue_()

    # ------------- synchronous wrappers -------------
    def get_title(self, url: str, timeout: int = 15) -> str:
        """
        Synchronous wrapper: schedules coroutine on the background loop and waits for result.
        Safe to call from the main thread (e.g., pywebview API).
        """
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started; call start() first")
        coro = self._get_title(url, timeout)
        fut = asyncio.run_coroutine_threadsafe(coro, self.loop)
        return fut.result(timeout=timeout + 5)

    async def _get_title(self, url: str, timeout: int = 15) -> str:
        page = await self.context.new_page()
        try:
            await page.goto(url, timeout=timeout * 1000)
            # wait for load to ensure title is available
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
        if self.loop:
            self.loop.call_soon_threadsafe(self.loop.stop)
            # join the thread for graceful shutdown (optional)
            if self._thread:
                self._thread.join(timeout=3)
