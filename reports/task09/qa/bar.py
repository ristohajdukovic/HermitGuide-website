import asyncio, sys
from playwright.async_api import async_playwright
URL = sys.argv[1]; OUT = sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)).new_page()
        await pg.goto(URL); await pg.wait_for_timeout(500)
        H = await pg.evaluate('document.documentElement.scrollHeight')
        for y in (0, 900, 2500, H - 1600, H):
            await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(500)
            on = await pg.evaluate("document.getElementById('tp-bar') && document.getElementById('tp-bar').className")
            await pg.screenshot(path=f'{OUT}_{y}.png'); print(y, on)
        await b.close()
asyncio.run(main())
