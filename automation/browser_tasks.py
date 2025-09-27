from playwright.async_api import async_playwright

async def get_title(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto(url)
        title = await page.title()
        await browser.close()
        return title
