"""Full-page screenshots of tour pages. Usage: python3 shots.py OUTDIR PREFIX [pages...]"""
import asyncio, sys
from playwright.async_api import async_playwright
OUT, PX = sys.argv[1], sys.argv[2]
PAGES = sys.argv[3:] or ['/tours/imperial-vienna/', '/de/tours/imperial-vienna/', '/preview/fixtures/tours/harbour-lights/', '/preview/fixtures/tours/greywater-mills/']
W = [('desktop', 1440, 900), ('tablet', 834, 1112), ('mobile', 390, 844)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, w, h in W:
            ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
            pg = await ctx.new_page()
            for path in PAGES:
                url = 'http://localhost:8772' + (path if path.startswith('/preview') else PX + path)
                await pg.goto(url); await pg.wait_for_timeout(500)
                slug = path.strip('/').replace('/', '_').replace('preview_fixtures_', 'fx_')
                await pg.screenshot(path=f'{OUT}/{slug}_{name}.png', full_page=True)
                await pg.screenshot(path=f'{OUT}/{slug}_{name}_fold.png')
                print(name, path, await pg.evaluate('document.documentElement.scrollHeight'))
            await ctx.close()
        await b.close()
asyncio.run(main())
