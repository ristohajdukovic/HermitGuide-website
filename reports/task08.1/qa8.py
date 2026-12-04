"""Task 08 browser QA (Chromium): directory search, availability choices, URL state, grouping, cards, destination
pages, filtered catalogue links, language switch, nested Pages paths, no-JS, keyboard. Writes qa8.json.
Usage: python3 qa8.py [BASE_PREFIX]  (default /preview; '' for the promoted site)"""
import asyncio, json, re, sys
from playwright.async_api import async_playwright

PX = sys.argv[1] if len(sys.argv) > 1 else '/preview'
S = 'http://localhost:8772'
G = 'http://localhost:8773/HermitGuide-website'
FX = '/preview/fixtures'
R = []


def ok(name, cond, detail=''):
    R.append([name, bool(cond), str(detail)[:240]])
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:240]), flush=True)


VIS = '''() => [...document.querySelectorAll('#dc-root .dir-grid > li:not(.is-off)')].filter((l) => l.offsetParent).map((l) => l.id)'''
CTOUR = '''() => [...document.querySelectorAll('#dc-root li.lc-li:not(.is-off)')].filter((l) => l.offsetParent).length'''


async def go(pg, url, wait=400):
    await pg.goto(url); await pg.wait_for_timeout(wait)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1440, 'height': 900})
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)

        # ------------------------------------------------------------ directory, real data
        await go(pg, S + PX + '/cities/')
        ok('directory: 7 destinations, Vienna first', (await pg.evaluate(VIS))[:1] == ['vienna'] and len(await pg.evaluate(VIS)) == 7)
        ok('directory: count says "7 destinations"', (await pg.locator('#dc-root .cx-count').inner_text()).strip() == '7 destinations')
        for term, want in (('Wien', ['vienna']), ('vienna', ['vienna']), ('  VIENNA ', ['vienna']), ('Osterreich', ['vienna']), ('Österreich', ['vienna']),
                           ('krakow', ['krakow']), ('Krakau', ['krakow']), ('Polen', ['krakow']), ('praha', ['prague'])):
            await pg.fill('#dc-root #dq', term); await pg.wait_for_timeout(150)
            got = await pg.evaluate(VIS)
            ok(f'search "{term}" → {want}', got == want, got)
        ok('search state in the URL (replaceState)', 'q=praha' in pg.url, pg.url)
        await pg.fill('#dc-root #dq', 'atlantis'); await pg.wait_for_timeout(150)
        ok('no match: message names the term and offers recovery', 'atlantis' in await pg.locator('#dc-root .cx-empty-t').inner_text()
           and await pg.locator('#dc-root .cx-empty button').count() == 1 and await pg.locator('#dc-root .cx-empty a[href$="/tours/"]').count() == 1)
        await pg.click('#dc-root .dir-clear'); await pg.wait_for_timeout(150)
        ok('clear button resets the search and refocuses the field', len(await pg.evaluate(VIS)) == 7 and await pg.evaluate("document.activeElement.id") == 'dq' and 'q=' not in pg.url)
        await pg.fill('#dc-root #dq', 'zagreb'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150)
        ok('Escape clears the search', len(await pg.evaluate(VIS)) == 7)
        h0 = await pg.evaluate('history.length')
        await pg.click('#dc-root .dir-av:has-text("Available now")'); await pg.wait_for_timeout(200)
        ok('Available now: Vienna only, ?availability=available, one history entry', await pg.evaluate(VIS) == ['vienna'] and pg.url.endswith('?availability=available')
           and await pg.evaluate('history.length') == h0 + 1, pg.url)
        ok('pressed state on the choice', await pg.locator('#dc-root .dir-av[aria-pressed=true]').inner_text() == 'Available now')
        await pg.click('#dc-root .dir-av:has-text("Coming soon")'); await pg.wait_for_timeout(200)
        ok('Coming soon: the six announced destinations', len(await pg.evaluate(VIS)) == 6 and 'vienna' not in await pg.evaluate(VIS))
        await pg.go_back(); await pg.wait_for_timeout(250)
        ok('Back restores Available now', await pg.evaluate(VIS) == ['vienna'])
        await go(pg, S + PX + '/cities/?q=wien&availability=coming-soon&font=one&utm=x')
        ok('direct link with search + availability: combined (none), other parameters kept', await pg.evaluate(VIS) == [] and 'font=one' in pg.url and 'utm=x' in pg.url)
        await go(pg, S + PX + '/cities/?availability=toString&q=%21%21')
        ok('invalid availability and punctuation-only term are dropped from the address', pg.url.endswith('/cities/') and len(await pg.evaluate(VIS)) == 7, pg.url)
        await go(pg, S + PX + '/cities/?availability=available')
        await pg.click('#dc-root a[hreflang="de"] >> nth=0'); await pg.wait_for_load_state(); await pg.wait_for_timeout(350)
        ok('language switch keeps the directory state', '/de/cities/?availability=available' in pg.url and await pg.evaluate(VIS) == ['vienna'], pg.url)
        ok('German labels', (await pg.locator('#dc-root .cx-count').inner_text()).strip() == '1 Reiseziel' and await pg.locator('#dc-root .dir-av:has-text("Jetzt verfügbar")').count() == 1)
        await go(pg, S + PX + '/de/cities/')
        await pg.fill('#dc-root #dq', 'Vienna'); await pg.wait_for_timeout(150)
        ok('German page finds the English name', await pg.evaluate(VIS) == ['vienna'])
        ok('no board on the directory; homepage board unchanged', await pg.locator('#dc-root .depb').count() == 0)
        await go(pg, S + PX + '/')
        ok('homepage still has its board', await pg.locator('#dc-root .depb').count() == 1)

        # ------------------------------------------------------------ directory, fixtures (groups, states)
        await go(pg, S + FX + '/cities/')
        heads = await pg.locator('#dc-root .dir-ch > span:first-child').all_inner_texts()
        ok('fixtures: country headings in order', [x.lower() for x in heads] == ['northmark', 'vellen lake republic', 'asterra'], heads)
        await pg.fill('#dc-root #dq', 'northmark'); await pg.wait_for_timeout(150)
        vis = await pg.evaluate(VIS)
        hid = await pg.evaluate("() => [...document.querySelectorAll('#dc-root .dir-group')].map((g) => g.hidden)")
        ok('search by country: its destinations, other groups hidden', set(vis) == {'port-aster', 'elmbridge', 'oldmere', 'lantern-bay'} and hid == [False, True, True], (vis, hid))
        await pg.fill('#dc-root #dq', 'saint aubrelle'); await pg.wait_for_timeout(150)
        ok('multi-word search on a long name', await pg.evaluate(VIS) == ['saint-aubrelle'])
        await pg.fill('#dc-root #dq', ''); await pg.wait_for_timeout(100)
        await pg.click('#dc-root .dir-av:has-text("Coming soon")'); await pg.wait_for_timeout(200)
        ok('fixtures Coming soon: upcoming-only destination', await pg.evaluate(VIS) == ['oldmere'])
        # card links reach pages
        await go(pg, S + FX + '/cities/')
        hrefs = await pg.locator('#dc-root .dir-grid a').evaluate_all('(a) => a.map((x) => x.href)')
        bad = [h for h in hrefs if (await ctx.request.get(h)).status != 200]
        ok('every directory card link resolves', hrefs and not bad, bad)

        # ------------------------------------------------------------ destination pages and filtered links
        await go(pg, S + PX + '/cities/vienna/')
        hero = await pg.locator('#dc-root .hero-ctas a').evaluate_all('(a) => a.map((x) => [x.textContent, x.getAttribute("href")])')
        ok('Vienna hero (08.1): "Explore tours" → #tours, "Discover Vienna" → #local', hero == [['Explore tours', '#tours'], ['Discover Vienna', '#local']], hero)
        await pg.click('#dc-root .hero-ctas a:has-text("Explore tours")'); await pg.wait_for_timeout(500)
        ok('hero action scrolls to the local tours', await pg.evaluate("Math.abs(document.getElementById('tours').getBoundingClientRect().top) < 120"))
        await pg.click('#dc-root .hero-ctas a:has-text("Discover Vienna")'); await pg.wait_for_timeout(500)
        ok('secondary action scrolls to the local information', await pg.evaluate("Math.abs(document.getElementById('local').getBoundingClientRect().top) < 120"))
        txt = await pg.locator('#dc-root main').inner_text()
        ok('Vienna page: no tour start point, no unconditional guide-question claim', 'Starts outside' not in txt and 'ask your guide anything' not in txt and 'a guide you can ask' not in txt)
        await pg.click('#dc-root .dt-practical'); await pg.wait_for_load_state(); await pg.wait_for_timeout(500)
        ok('practical pointer opens the tour route', pg.url.endswith(PX + '/tours/imperial-vienna/#route') and await pg.evaluate("Math.abs(document.getElementById('route').getBoundingClientRect().top) < 140"), pg.url)
        await go(pg, S + PX + '/cities/vienna/')
        await pg.click('#dc-root .dt-foot a:has-text("Browse all tours in Vienna")'); await pg.wait_for_load_state(); await pg.wait_for_timeout(450)
        ok('"Browse all tours in Vienna" (with the tours) → /tours/?city=vienna with 6 tours', pg.url.endswith(PX + '/tours/?city=vienna') and await pg.evaluate(CTOUR) == 6, pg.url)
        await go(pg, S + PX + '/de/cities/vienna/')
        de_txt = await pg.locator('#dc-root main').inner_text()
        ok('Vienna DE: hero "Touren entdecken" / "Wien entdecken", no "frag deinen Guide alles"', 'Touren entdecken' in de_txt and 'Wien entdecken' in de_txt and 'frag deinen Guide alles' not in de_txt)
        await go(pg, S + FX + '/cities/port-aster/')
        th = await pg.locator('#dc-root .dest-themes a').evaluate_all('(a) => a.map((x) => [x.getAttribute("href"), +x.querySelector(".cx-theme-n").textContent])')
        good = True
        for h, n in th:
            await go(pg, S + h, 450)
            tot = int(re.match(r'(\d+)', (await pg.locator('#dc-root .cx-count').inner_text()).strip()).group(1))
            if tot != n: good = False; print('  mismatch', h, n, tot)
        ok(f'Port Aster theme links: catalogue total = theme count ({len(th)} themes)', th and good, th)
        await go(pg, S + FX + '/cities/port-aster/')
        await pg.click('#dc-root a[hreflang="de"] >> nth=0'); await pg.wait_for_load_state(); await pg.wait_for_timeout(300)
        ok('destination page language switch', pg.url.endswith(FX + '/de/cities/port-aster/') and 'Touren entdecken' in await pg.locator('#dc-root .hero-ctas').inner_text(), pg.url)
        await go(pg, S + FX + '/cities/oldmere/')
        txt = await pg.locator('#dc-root main').inner_text()
        ok('upcoming-only page: no price or purchase wording', '€' not in txt and 'Explore this walk' not in txt and 'Oldmere is on the way.' in txt)
        await go(pg, S + FX + '/cities/lantern-bay/')
        ok('editorial page: no tours section, discovery action', await pg.locator('#dc-root #tours').count() == 0 and await pg.locator('#dc-root #next-step a[href$="/cities/"]').count() == 1)
        # keyboard: Tab from the search reaches the availability choices and a card
        await go(pg, S + PX + '/cities/')
        await pg.focus('#dc-root #dq')
        seen = []
        for _ in range(8):
            await pg.keyboard.press('Tab')
            seen.append(await pg.evaluate("() => (document.activeElement.className || '') + '|' + (document.activeElement.textContent || '').trim().slice(0, 20)"))
        ok('keyboard: search → availability choices → cards', any('dir-av' in x for x in seen) and any('dc-card' in x for x in seen), seen)
        await pg.keyboard.press('Enter') if False else None

        # ------------------------------------------------------------ 08.1: availability semantics, reset, messages
        await go(pg, S + PX + '/cities/?availability=unavailable')
        opts = await pg.locator('#dc-root .dir-av').all_inner_texts()
        ok('hidden choice named in the URL: applied, shown pressed, with All to go back', opts == ['All destinations', 'Available now', 'Coming soon', 'Temporarily unavailable']
           and await pg.locator('#dc-root .dir-av[aria-pressed=true]').inner_text() == 'Temporarily unavailable' and await pg.evaluate(VIS) == [], opts)
        ok('...empty state names the availability choice; count 0', 'only temporarily unavailable' in await pg.locator('#dc-root .cx-empty-t').inner_text()
           and (await pg.locator('#dc-root .cx-count').inner_text()).strip() == '0 destinations')
        ok('...reset action visible', await pg.locator('#dc-root .dir-reset').count() == 1)
        await pg.click('#dc-root .dir-reset'); await pg.wait_for_timeout(200)
        ok('reset clears search and availability', len(await pg.evaluate(VIS)) == 7 and pg.url.endswith('/cities/') and await pg.locator('#dc-root .dir-reset').count() == 0)
        await go(pg, S + PX + '/cities/?q=prague&availability=available')
        ok('search + availability with no match: combined message', 'with this availability' in await pg.locator('#dc-root .cx-empty-t').inner_text())
        await go(pg, S + PX + '/cities/?q=atlantis')
        ok('search alone with no match: search message', (await pg.locator('#dc-root .cx-empty-t').inner_text()).strip() == 'No destination matches “atlantis”.')
        await go(pg, S + PX + '/cities/?q=%20%20wien%20%20&font=one')
        ok('leading/trailing spaces trimmed; font=one kept', await pg.evaluate(VIS) == ['vienna'] and 'font=one' in pg.url and await pg.evaluate("document.documentElement.classList.contains('one-font')"))
        await pg.click('#dc-root a[hreflang="de"] >> nth=0'); await pg.wait_for_load_state(); await pg.wait_for_timeout(350)
        ok('language switch keeps the search', 'q=wien' in pg.url and '/de/cities/' in pg.url and await pg.evaluate(VIS) == ['vienna'], pg.url)
        await pg.reload(); await pg.wait_for_timeout(350)
        ok('reload keeps the search', await pg.evaluate(VIS) == ['vienna'] and await pg.input_value('#dc-root #dq') == 'wien')
        await go(pg, S + FX + '/cities/')
        await pg.click('#dc-root .dir-av:has-text("Temporarily unavailable")'); await pg.wait_for_timeout(200)
        ok('fixtures: Temporarily unavailable shows Greywater only; empty country groups hidden', await pg.evaluate(VIS) == ['greywater']
           and await pg.evaluate("[...document.querySelectorAll('#dc-root .dir-group')].filter((g) => !g.hidden).length") == 1)
        await pg.click('#dc-root .dir-av:has-text("Coming soon")'); await pg.wait_for_timeout(200)
        ok('fixtures: editorial Lantern Bay is not "coming soon"', 'lantern-bay' not in await pg.evaluate(VIS))
        await pg.go_back(); await pg.wait_for_timeout(250)
        ok('Back returns to Temporarily unavailable', await pg.evaluate(VIS) == ['greywater'])
        await pg.go_forward(); await pg.wait_for_timeout(250)
        ok('Forward returns to Coming soon', await pg.evaluate(VIS) == ['oldmere'])
        # ------------------------------------------------------------ 08.1: missing artwork (variant)
        await go(pg, 'http://localhost:8774/art/cities/')
        fb = await pg.evaluate("() => ['kiyora', 'greywater'].map((s) => { const li = document.getElementById(s); return !!li.querySelector('svg[data-art=fallback]') && li.querySelector('.stamp-art').getBoundingClientRect().height > 40; })")
        broken = await pg.evaluate("() => [...document.images].filter((i) => i.complete && i.naturalWidth === 0).length")
        ok('missing artwork: fallback on Kiyora (in preparation) and Greywater (absent) cards; no broken images', fb == [True, True] and broken == 0, (fb, broken))
        await pg.screenshot(path='/home/claude/t8/art_cities.png', full_page=True)
        await go(pg, 'http://localhost:8774/art/cities/kiyora/')
        ok('missing artwork: destination hero uses the fallback', await pg.locator('#dc-root .city-visual svg[data-art="fallback"]').count() == 1)
        await pg.screenshot(path='/home/claude/t8/art_kiyora.png')
        # ------------------------------------------------------------ nested GitHub Pages path
        gpx = G + PX
        await go(pg, gpx + '/cities/?q=wien')
        ok('Pages path: search from the URL', await pg.evaluate(VIS) == ['vienna'])
        h = await pg.locator('#dc-root #vienna a').get_attribute('href')
        ok('Pages path: card link keeps the prefix', h.startswith('/HermitGuide-website' + PX + '/cities/vienna/'), h)
        await go(pg, gpx + '/cities/vienna/')
        h = await pg.locator('#dc-root .dt-foot a:has-text("Browse all tours")').get_attribute('href')
        ok('Pages path: filtered catalogue link keeps the prefix', h == '/HermitGuide-website' + PX + '/tours/?city=vienna', h)
        ok('no console errors', not errs, errs[:3])

        # ------------------------------------------------------------ no JavaScript
        nj = await b.new_context(java_script_enabled=False)
        np_ = await nj.new_page()
        await np_.goto(S + PX + '/cities/')
        ok('no JS: all destination cards and links present', await np_.locator('#dc-root .dir-grid > li').count() == 7 and await np_.locator('#dc-root a[href$="/cities/vienna/"]').count() >= 1)
        await np_.goto(S + PX + '/cities/vienna/')
        ok('no JS: destination page links work', await np_.locator('#dc-root a[href$="/tours/imperial-vienna/"]').count() >= 1 and await np_.locator('#dc-root a[href$="/tours/?city=vienna"]').count() >= 1)
        json.dump(R, open('/home/claude/t8/qa8' + ('-promoted' if PX == '' else '') + '.json', 'w'), indent=1)
        print(f'{sum(r[1] for r in R)}/{len(R)} passed')
        await b.close()

asyncio.run(main())
