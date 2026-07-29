import asyncio
from playwright.async_api import async_playwright

def load_js(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

async def a(context):
    js = load_js("js/a.js")
    await context.add_init_script(js)

async def b(context):
    js = load_js("js/b.js")
    await context.add_init_script(js)

async def c(context):
    js = load_js("js/c.js")
    await context.add_init_script(js)

async def main():
    async with async_playwright() as p:

        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        await a(context)
        await b(context)
        await c(context)

        await page.goto("https://example.com")

        await asyncio.Event().wait()

asyncio.run(main())