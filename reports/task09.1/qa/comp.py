"""Component before/after screenshots and page heights. before = Task 09 review (port 8775), after = Task 09.1 (8772)."""
import asyncio, json
from playwright.async_api import async_playwright
OUT = '/home/claude/t91/shots'
SRC = {'before': 'http://localhost:8775', 'after': 'http://localhost:8772'}
HIDE = "header, .pm-head, .hd, [data-hg-header]{position:static!important} #tp-bar{display:none!important}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        heights = {}
        for tag, base in SRC.items():
            for vp, w, h in (('desktop', 1440, 900), ('tablet', 834, 1112), ('mobile', 390, 844)):
                ctx = await b.new_context(viewport={'width': w, 'height': h}); pg = await ctx.new_page()
                for path in ('/preview/tours/imperial-vienna/', '/preview/de/tours/imperial-vienna/', '/preview/fixtures/tours/harbour-lights/',
                             '/preview/fixtures/tours/long-shore-walk/', '/preview/handoff/tours/vienna-imperial-city-90/'):
                    await pg.goto(base + path); await pg.wait_for_timeout(500)
                    heights[f'{tag}|{vp}|{path}'] = await pg.evaluate('document.documentElement.scrollHeight')
                if vp == 'tablet':
                    await ctx.close(); continue
                await pg.goto(base + '/preview/tours/imperial-vienna/'); await pg.wait_for_timeout(600)
                await pg.add_style_tag(content=HIDE); await pg.wait_for_timeout(200)
                for name, sel in (('hero', '.tp-hero'), ('ticket', '#buy'), ('route', '#route')):
                    await pg.locator(sel).first.screenshot(path=f'{OUT}/{tag}_{vp}_{name}.png')
                if tag == 'after':
                    await pg.evaluate("document.getElementById('it-toggle').click()"); await pg.wait_for_timeout(400)
                    await pg.locator('#route').first.screenshot(path=f'{OUT}/{tag}_{vp}_route-expanded.png')
                if vp == 'mobile':
                    pg2 = await ctx.new_page()
                    await pg2.goto(base + '/preview/tours/imperial-vienna/'); await pg2.wait_for_timeout(500)
                    await pg2.evaluate("window.scrollTo(0, document.getElementById('route').offsetTop + 250)"); await pg2.wait_for_timeout(700)
                    await pg2.screenshot(path=f'{OUT}/{tag}_mobile_bar.png')
                    await pg2.goto(base + '/preview/de/tours/imperial-vienna/'); await pg2.wait_for_timeout(500)
                    await pg2.evaluate("window.scrollTo(0, document.getElementById('route').offsetTop + 250)"); await pg2.wait_for_timeout(700)
                    await pg2.screenshot(path=f'{OUT}/{tag}_mobile_bar_de.png')
                await ctx.close()
        # 30-stop overview and expanded (after only)
        ctx = await b.new_context(viewport={'width': 1440, 'height': 900}); pg = await ctx.new_page()
        await pg.goto(SRC['after'] + '/preview/fixtures/tours/long-shore-walk/'); await pg.wait_for_timeout(600); await pg.add_style_tag(content=HIDE)
        await pg.locator('#route').screenshot(path=f'{OUT}/after_desktop_30stops-overview.png')
        await pg.evaluate("document.getElementById('it-toggle').click()"); await pg.wait_for_timeout(400)
        await pg.locator('#route').screenshot(path=f'{OUT}/after_desktop_30stops-expanded.png')
        await pg.goto(SRC['after'] + '/preview/fixtures/tours/elm-avenue/'); await pg.wait_for_timeout(600); await pg.add_style_tag(content=HIDE)
        await pg.locator('#route').screenshot(path=f'{OUT}/after_desktop_5stops.png')
        await pg.goto(SRC['after'] + '/preview/handoff/tours/vienna-imperial-city-90/'); await pg.wait_for_timeout(600); await pg.add_style_tag(content=HIDE)
        await pg.locator('#route').screenshot(path=f'{OUT}/after_desktop_handoff-route.png')
        await ctx.close(); await b.close()
        json.dump(heights, open(f'{OUT}/heights.json', 'w'), indent=1)
        for k, v in heights.items(): print(k, v)
asyncio.run(main())
