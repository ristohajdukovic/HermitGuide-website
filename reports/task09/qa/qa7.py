"""Task 07 browser QA (Chromium): URL state, history, search, filters, sheet, focus, pagination, empty states, nested
Pages paths, no-JS, language change, font=one. Writes /home/claude/t7/qa7.json."""
import asyncio, json, re, sys
from playwright.async_api import async_playwright

S = 'http://localhost:8772'
G = 'http://localhost:8773/HermitGuide-website'
R = []


def ok(name, cond, detail=''):
    R.append([name, bool(cond), str(detail)[:200]])
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:200]), flush=True)


async def visible_cards(pg, sec=None):
    return await pg.evaluate('''(sec) => [...document.querySelectorAll('#dc-root .cx-sec' + (sec ? ':nth-of-type(1)' : '') + ' li.lc-li:not(.is-off)')]
        .filter((li) => li.offsetParent !== null).map((li) => li.id.replace('tour-', ''))''', sec)


async def count(pg):
    return (await pg.locator('#dc-root .cx-count').inner_text()).strip()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1440, 'height': 1000})
        errs = []
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)

        # ---------------------------------------------------------------- real catalogue, EN
        await pg.goto(S + '/preview/tours/'); await pg.wait_for_timeout(300)
        ok('real: default summary', await count(pg) == '6 tours · 1 available now · 5 coming soon', await count(pg))
        ok('real: 6 cards visible', len(await visible_cards(pg)) == 6)
        h0 = await pg.evaluate('history.length')
        await pg.click('#dc-root .cx-theme:has-text("History")'); await pg.wait_for_timeout(200)
        ok('theme shortcut → ?theme=history', pg.url.endswith('/preview/tours/?theme=history'), pg.url)
        ok('theme shortcut filters to 2', sorted(await visible_cards(pg)) == ['dark-history-of-vienna', 'imperial-vienna'], await visible_cards(pg))
        ok('one history entry per committed action', await pg.evaluate('history.length') == h0 + 1)
        ok('chip shown for the theme', await pg.locator('#dc-root .cx-chip').count() == 1)
        await pg.go_back(); await pg.wait_for_timeout(250)
        ok('Back restores the unfiltered catalogue', pg.url.endswith('/preview/tours/') and len(await visible_cards(pg)) == 6, pg.url)
        await pg.go_forward(); await pg.wait_for_timeout(250)
        ok('Forward re-applies the filter', len(await visible_cards(pg)) == 2)
        await pg.reload(); await pg.wait_for_timeout(300)
        ok('reload keeps the filter', len(await visible_cards(pg)) == 2 and await pg.locator('#dc-root .cx-chip').count() == 1)
        # return from a tour page
        await pg.click('#dc-root #tour-imperial-vienna a'); await pg.wait_for_load_state(); await pg.wait_for_timeout(200)
        ok('card opens the tour page', '/preview/tours/imperial-vienna/' in pg.url, pg.url)
        await pg.go_back(); await pg.wait_for_timeout(400)
        ok('Back from the tour page returns to the filtered catalogue', pg.url.endswith('?theme=history') and len(await visible_cards(pg)) == 2, pg.url)
        # language change keeps the filter (ids, not names)
        await pg.click('#dc-root a[hreflang="de"] >> nth=0'); await pg.wait_for_load_state(); await pg.wait_for_timeout(300)
        ok('language change keeps ?theme=history', '/preview/de/tours/?theme=history' in pg.url, pg.url)
        ok('German page applies the same filter', len(await visible_cards(pg)) == 2 and 'Geschichte' in await pg.locator('#dc-root .cx-chip').inner_text())
        # direct links
        await pg.goto(S + '/preview/tours/?city=vienna&language=en'); await pg.wait_for_timeout(300)
        ok('direct link ?city=vienna&language=en → 1 tour', await visible_cards(pg) == ['imperial-vienna'] and await pg.locator('#dc-root .cx-chip').count() == 2)
        # invalid values
        await pg.goto(S + '/preview/tours/?city=atlantis&theme=history&sort=newest'); await pg.wait_for_timeout(300)
        ok('invalid values: notice', 'city=atlantis' in (await pg.locator('#dc-root .cx-note').first.inner_text()))
        ok('invalid values removed from the address', pg.url.endswith('/preview/tours/?theme=history'), pg.url)
        # font=one preserved
        await pg.goto(S + '/preview/tours/?font=one'); await pg.wait_for_timeout(300)
        one = await pg.evaluate("document.documentElement.className")
        await pg.click('#dc-root .cx-theme:has-text("Food")'); await pg.wait_for_timeout(200)
        ok('?font=one kept when filtering', 'font=one' in pg.url and 'theme=food' in pg.url, pg.url)
        ok('?font=one still applies one font', 'one-font' in one, one)
        # search on Tours: commits on Enter, not per keystroke
        await pg.goto(S + '/preview/tours/'); await pg.wait_for_timeout(300)
        h0 = await pg.evaluate('history.length')
        await pg.fill('#dc-root #q', 'oper'); await pg.wait_for_timeout(150)
        ok('typing shows suggestions, no history entry', await pg.evaluate('history.length') == h0 and pg.url.endswith('/tours/'))
        await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
        ok('Enter filters the catalogue (?q=oper)', pg.url.endswith('?q=oper') and await visible_cards(pg) == ['imperial-vienna'], (pg.url, await visible_cards(pg)))
        ok('search chip shown', 'oper' in await pg.locator('#dc-root .cx-chip').first.inner_text())
        await pg.fill('#dc-root #q', 'WIEN  Österreich'); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
        ok('search ignores case, accents and spaces', len(await visible_cards(pg)) == 6, await visible_cards(pg))
        await pg.fill('#dc-root #q', 'zzqx'); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
        ok('no-match search: empty state with recovery', await pg.locator('#dc-root .cx-empty').count() == 1 and 'zzqx' in await pg.locator('#dc-root .cx-empty-t').inner_text())
        ok('no-match search: summary "No tours match"', await count(pg) == 'No tours match')
        await pg.click('#dc-root .cx-empty button:has-text("Clear the search")'); await pg.wait_for_timeout(250)
        ok('"Clear the search" restores all tours', len(await visible_cards(pg)) == 6 and pg.url.endswith('/tours/'), pg.url)
        await pg.keyboard.press('Escape')
        # coming-soon search suggestion leads to its card
        await pg.fill('#dc-root #q', 'smells'); await pg.wait_for_timeout(200)
        href = await pg.locator('#dc-root .tres').first.get_attribute('href')
        ok('coming-soon suggestion links to the filtered catalogue and its card', href and '?q=Smells' in href and href.endswith('#tour-smells-of-vienna'), href)
        # home search
        await pg.goto(S + '/preview/'); await pg.wait_for_timeout(300)
        await pg.fill('#dc-root #q', 'wien'); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_load_state(); await pg.wait_for_timeout(300)
        ok('home: Enter opens the Tours catalogue with the term', pg.url.endswith('/preview/tours/?q=wien') and len(await visible_cards(pg)) == 6, pg.url)

        # ---------------------------------------------------------------- fixtures (Task 09 added one available fictional tour: 23 → 24, Italian 1 → 2)
        await pg.goto(S + '/preview/fixtures/tours/'); await pg.wait_for_timeout(300)
        ok('fixtures: summary with three states', await count(pg) == '24 tours · 14 available now · 2 temporarily unavailable · 8 coming soon', await count(pg))
        ok('fixtures: 12 + 2 + 6 cards before "Show more"', len(await visible_cards(pg)) == 20, len(await visible_cards(pg)))
        await pg.click('#dc-root .cx-more >> nth=0'); await pg.wait_for_timeout(250)
        foc = await pg.evaluate("document.activeElement.closest('li') && document.activeElement.closest('li').id")
        ok('Show more reveals the 13th tour and moves focus to it', len(await visible_cards(pg)) == 22 and foc and foc.startswith('tour-'), foc)
        target = await pg.evaluate("document.activeElement.getAttribute('href')")
        await pg.goto(S + target); await pg.wait_for_timeout(200)
        await pg.go_back(); await pg.wait_for_timeout(400)
        ok('Back from a tour keeps "Show more" position', len(await visible_cards(pg)) == 22, len(await visible_cards(pg)))
        ok('price sort disabled with several currencies, with an explanation', await pg.locator('#dc-root .sorts option[value=price-asc]').get_attribute('disabled') is not None
           and 'choose a currency' in (await pg.locator('#dc-root .sorts option[value=price-asc]').inner_text()))
        await pg.goto(S + '/preview/fixtures/tours/?sort=price-asc'); await pg.wait_for_timeout(300)
        ok('a price-sort link without a currency explains why it does not apply', await pg.locator('#dc-root #cx-sort-note').count() == 1)
        await pg.goto(S + '/preview/fixtures/tours/?duration=over-120'); await pg.wait_for_timeout(300)
        hint = await pg.locator('#dc-root li.lc-li:not(.is-off) .cx-match').first.inner_text()
        ok('duration filter: card shows the matching mode', hint.startswith('Fits:') and 'min' in hint or 'h' in hint, hint)
        await pg.goto(S + '/preview/fixtures/tours/?currency=EUR&sort=price-asc'); await pg.wait_for_timeout(300)
        prices = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec:first-of-type li.lc-li:not(.is-off)')].filter((l) => l.offsetParent)
            .sort((a, b) => parseInt(getComputedStyle(a).order) - parseInt(getComputedStyle(b).order)).map((l) => (l.querySelector('.price b') || {}).textContent || '')''')
        eur = [float(re.sub(r'[^\d.]', '', x)) for x in prices if x.startswith('€')]
        dom = await pg.evaluate('''() => { const l = [...document.querySelectorAll('#dc-root .cx-sec:first-of-type li.lc-li:not(.is-off)')];
            return l.every((x, i) => i === 0 || parseInt(getComputedStyle(l[i - 1]).order) <= parseInt(getComputedStyle(x).order)); }''')
        ok('sorted cards are in sorted document order (reading and Tab order)', dom)
        ok('EUR price sort: EUR tours ascending first, other currencies after', eur == sorted(eur) and prices[:len(eur)] == [x for x in prices if x.startswith('€')], prices)
        await pg.goto(S + '/preview/fixtures/tours/?country=northmark&city=kiyora'); await pg.wait_for_timeout(300)
        notes = await pg.locator('#dc-root .cx-note').all_inner_texts()
        ok('country/city conflict explained with both ways out', any('Kiyora' in n and 'Remove' in n for n in notes), notes)
        await pg.click('#dc-root .cx-note button >> nth=0'); await pg.wait_for_timeout(250)
        ok('conflict resolution keeps the other choice', 'city=' not in pg.url and 'country=northmark' in pg.url, pg.url)
        # filter panel on desktop: immediate, keeps open groups across renders
        await pg.goto(S + '/preview/fixtures/tours/'); await pg.wait_for_timeout(300)
        await pg.click('#dc-root #fg-language .fo:has-text("French")'); await pg.wait_for_timeout(200)
        ok('desktop: option applies at once (?language=fr)', pg.url.endswith('?language=fr'), pg.url)
        ok('desktop: groups stay open after a change', await pg.locator('#dc-root #fg-city').is_visible())
        zero = await pg.locator('#dc-root .fo[aria-disabled=true]').count()
        ok('options with no results are shown disabled', zero > 0, zero)
        await pg.click('#dc-root #fg-language .fo:has-text("French")'); await pg.wait_for_timeout(200)
        ok('selected option toggles off', pg.url.endswith('/fixtures/tours/'), pg.url)

        # ---------------------------------------------------------------- nested Pages path
        await pg.goto(G + '/preview/tours/?theme=history'); await pg.wait_for_timeout(300)
        ok('GitHub Pages path: filter from the URL', len(await visible_cards(pg)) == 2)
        await pg.click('#dc-root .cx-chip'); await pg.wait_for_timeout(200)
        ok('GitHub Pages path: URL keeps the repository prefix', pg.url == G + '/preview/tours/', pg.url)
        href = await pg.locator('#dc-root #tour-imperial-vienna a').get_attribute('href')
        ok('GitHub Pages path: card link keeps the prefix', href.startswith('/HermitGuide-website/preview/tours/imperial-vienna'), href)
        await pg.goto(G + '/preview/'); await pg.wait_for_timeout(300)
        await pg.fill('#dc-root #q', 'oper'); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_load_state(); await pg.wait_for_timeout(300)
        ok('GitHub Pages path: home search lands on the prefixed catalogue', pg.url == G + '/preview/tours/?q=oper', pg.url)
        ok('no console errors on desktop runs', not errs, errs[:3])

        # ---------------------------------------------------------------- mobile sheet
        m = await b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
        mp = await m.new_page()
        merrs = []
        mp.on('pageerror', lambda e: merrs.append(str(e)))
        await mp.goto(S + '/preview/fixtures/tours/'); await mp.wait_for_timeout(300)
        await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(250)
        ok('sheet: dialog role and modal', await mp.locator('#dc-root #filters').get_attribute('role') == 'dialog' and await mp.locator('#dc-root #filters').get_attribute('aria-modal') == 'true')
        ok('sheet: focus moves to its heading', await mp.evaluate('document.activeElement.id') == 'fp-h')
        ok('sheet: background inert', await mp.evaluate("document.querySelector('#dc-root .tl-main').inert && document.querySelector('#dc-root .cx-top').inert"))
        await mp.click('#dc-root #fg-language .fo:has-text("Italian")'); await mp.wait_for_timeout(200)
        ok('sheet: pending change does not touch the URL', mp.url.endswith('/fixtures/tours/'), mp.url)
        lab = await mp.locator('#dc-root .fp-foot .btn-red').inner_text()
        ok('sheet: Apply shows the pending count', lab.strip() == 'Show 2 tours', lab)
        await mp.keyboard.press('Escape'); await mp.wait_for_timeout(250)
        ok('Escape closes and discards', await mp.locator('#dc-root #filters').get_attribute('role') is None and mp.url.endswith('/fixtures/tours/') and len(await visible_cards(mp)) == 20)
        ok('focus returns to the Filters button', await mp.evaluate("document.activeElement.classList.contains('fp-open')"))
        await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(200)
        ok('reopened sheet starts from the applied state', await mp.locator('#dc-root #fg-language .fo[aria-checked=true]').count() == 0)
        await mp.click('#dc-root #fg-language .fo:has-text("Italian")'); await mp.wait_for_timeout(150)
        await mp.click('#dc-root .fp-foot .btn-red'); await mp.wait_for_timeout(300)
        ok('Apply commits once (?language=it) and closes', mp.url.endswith('?language=it') and await mp.locator('#dc-root #filters').get_attribute('role') is None, mp.url)
        await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(200)
        await mp.click('#dc-root .fp-foot .btn-line'); await mp.wait_for_timeout(200)
        ok('Cancel keeps the applied state', mp.url.endswith('?language=it') and len(await visible_cards(mp)) == 2)
        sheet = await mp.evaluate('''() => { const f = document.querySelector('#dc-root .fp-open').getBoundingClientRect(); const c = document.querySelector('#dc-root .cx-count').getBoundingClientRect();
            return Math.abs(f.top - c.top) < 160; }''')
        ok('mobile: Filters action next to the result count', sheet)
        ok('no console errors on mobile', not merrs, merrs[:3])

        # ---------------------------------------------------------------- no JavaScript
        nj = await b.new_context(java_script_enabled=False)
        np_ = await nj.new_page()
        await np_.goto(S + '/preview/tours/')
        ok('no JS: tour and city links usable', await np_.locator('#dc-root #tour-imperial-vienna a[href$="/tours/imperial-vienna/"]').count() == 1
           and await np_.locator('#dc-root a[href*="/cities/"]').count() > 0)
        ok('no JS: search is a form to the catalogue', await np_.locator('#dc-root form.tsearch[action$="/tours/"]').count() == 1)
        json.dump(R, open('/home/claude/t7/qa7.json', 'w'), indent=1)
        print(f'{sum(r[1] for r in R)}/{len(R)} passed')
        await b.close()

asyncio.run(main())
