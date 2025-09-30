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
        self.page = None  # Add persistent page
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
        self.browser = await self.pw.chromium.launch(
            headless=self.headless,
            args=[
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--window-size=1920,1080'
            ]
        )
        self.context = await self.browser.new_context(
            accept_downloads=True,
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        await self.context.route("**/*", self._route_handler)
        # Create persistent page for navigation
        self.page = await self.context.new_page()

    async def _shutdown(self):
        if self.page:
            await self.page.close()
            self.page = None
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
    def navigate(self, url: str, timeout: int = 30) -> str:
        """Navigate to a URL"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._navigate(url, timeout), self.loop)
        return fut.result(timeout=timeout + 10)

    async def _navigate(self, url: str, timeout: int = 30):
        if not self.page:
            raise RuntimeError("Page not initialized")
        try:
            # Navigate with networkidle wait for better dynamic content loading
            await self.page.goto(url, timeout=timeout * 1000, wait_until="networkidle")
            
            # Additional wait for JavaScript-heavy sites
            await self.page.wait_for_timeout(2000)  # 2 second additional wait
            
            # Try to wait for common loading indicators to disappear
            try:
                await self.page.wait_for_function(
                    "document.readyState === 'complete'", 
                    timeout=5000
                )
            except Exception:
                pass
                
        except Exception as e:
            # More specific error handling
            if "net::ERR_ABORTED" in str(e):
                raise RuntimeError(f"Navigation was aborted. The site may have redirected or cancelled the request: {url}")
            elif "net::ERR_NAME_NOT_RESOLVED" in str(e):
                raise RuntimeError(f"Could not resolve domain name: {url}")
            elif "net::ERR_INTERNET_DISCONNECTED" in str(e):
                raise RuntimeError("No internet connection available")
            elif "timeout" in str(e).lower():
                raise RuntimeError(f"Navigation timed out after {timeout} seconds: {url}")
            else:
                raise RuntimeError(f"Navigation failed: {str(e)}")

    def go_back(self, timeout: int = 15):
        """Go back in browser history"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._go_back(timeout), self.loop)
        return fut.result(timeout=timeout + 5)

    async def _go_back(self, timeout: int = 15):
        if not self.page:
            raise RuntimeError("Page not initialized")
        try:
            await self.page.go_back(timeout=timeout * 1000, wait_until="domcontentloaded")
        except Exception as e:
            if "timeout" in str(e).lower():
                raise RuntimeError("Go back operation timed out")
            elif "no previous page" in str(e).lower() or "cannot go back" in str(e).lower():
                raise RuntimeError("No previous page to go back to")
            else:
                raise RuntimeError(f"Go back failed: {str(e)}")

    def go_forward(self, timeout: int = 15):
        """Go forward in browser history"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._go_forward(timeout), self.loop)
        return fut.result(timeout=timeout + 5)

    async def _go_forward(self, timeout: int = 15):
        if not self.page:
            raise RuntimeError("Page not initialized")
        try:
            await self.page.go_forward(timeout=timeout * 1000, wait_until="domcontentloaded")
        except Exception as e:
            if "timeout" in str(e).lower():
                raise RuntimeError("Go forward operation timed out")
            elif "no next page" in str(e).lower() or "cannot go forward" in str(e).lower():
                raise RuntimeError("No next page to go forward to")
            else:
                raise RuntimeError(f"Go forward failed: {str(e)}")

    def reload(self, timeout: int = 15):
        """Reload the current page"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._reload(timeout), self.loop)
        return fut.result(timeout=timeout + 5)

    async def _reload(self, timeout: int = 15):
        if not self.page:
            raise RuntimeError("Page not initialized")
        try:
            await self.page.reload(timeout=timeout * 1000, wait_until="domcontentloaded")
        except Exception as e:
            if "timeout" in str(e).lower():
                raise RuntimeError("Page reload timed out")
            else:
                raise RuntimeError(f"Reload failed: {str(e)}")

    def get_current_url(self) -> str:
        """Get the current URL"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._get_current_url(), self.loop)
        return fut.result(timeout=10)

    async def _get_current_url(self) -> str:
        if not self.page:
            raise RuntimeError("Page not initialized")
        return self.page.url

    def get_title(self, url: str = None, timeout: int = 15) -> str:
        """Get page title. If url provided, navigate first, otherwise get current title."""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._get_title(url, timeout), self.loop)
        return fut.result(timeout=timeout + 5)

    async def _get_title(self, url: str = None, timeout: int = 15) -> str:
        if url:
            # Legacy behavior - create temporary page for getting title
            page = await self.context.new_page()
            try:
                await page.goto(url, timeout=timeout * 1000)
                try:
                    await page.wait_for_load_state("load", timeout=timeout * 1000)
                except Exception:
                    pass
                title = await page.title()
                return title or ""
            finally:
                await page.close()
        else:
            # Get title from persistent page
            if not self.page:
                raise RuntimeError("Page not initialized")
            return await self.page.title()

    def get_page_content(self):
        """Get the HTML content of the current page"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._get_page_content(), self.loop)
        return fut.result(timeout=15)

    async def _get_page_content(self) -> str:
        """Get the HTML content of the current page"""
        if not self.page:
            raise RuntimeError("Page not initialized")
        try:
            content = await self.page.content()
            return content
        except Exception as e:
            return f"<html><body><p>Error loading content: {str(e)}</p></body></html>"

    def get_page_screenshot(self):
        """Get a screenshot of the current page as base64"""
        if not self.loop:
            raise RuntimeError("PlaywrightManager not started. Call start() first.")
        fut = asyncio.run_coroutine_threadsafe(self._get_page_screenshot(), self.loop)
        return fut.result(timeout=30)

    async def _get_page_screenshot(self) -> str:
        """Get a screenshot of the current page as base64"""
        if not self.page:
            raise RuntimeError("Page not initialized")
        try:
            # Wait for any remaining dynamic content
            await self.page.wait_for_timeout(3000)  # 3 seconds for dynamic content
            
            # Try to scroll to make sure all content is loaded
            try:
                await self.page.evaluate("""
                    () => {
                        return new Promise((resolve) => {
                            let totalHeight = 0;
                            let distance = 100;
                            let timer = setInterval(() => {
                                let scrollHeight = document.body.scrollHeight;
                                window.scrollBy(0, distance);
                                totalHeight += distance;
                                
                                if(totalHeight >= scrollHeight){
                                    clearInterval(timer);
                                    window.scrollTo(0, 0);
                                    setTimeout(resolve, 500);
                                }
                            }, 100);
                        })
                    }
                """)
            except Exception:
                # If scrolling fails, just continue
                pass
            
            # Take the screenshot with better settings
            screenshot_bytes = await self.page.screenshot(
                full_page=True, 
                type='png',
                timeout=20000,  # 20 seconds timeout
                clip=None,  # Capture full page
                omit_background=False  # Include background
            )
            
            import base64
            return base64.b64encode(screenshot_bytes).decode('utf-8')
            
        except Exception as e:
            raise RuntimeError(f"Screenshot failed: {str(e)}")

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
