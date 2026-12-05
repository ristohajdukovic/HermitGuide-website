"""Task 07.1 browser QA (Chromium): malformed URLs and markup safety, currency journeys, deep links to upcoming tours,
Show more in all three sections, customer journeys 1–10, mobile sheet safety, homepage interest links.
Writes /home/claude/t7/qa71.json."""
import asyncio, json, re
from urllib.parse import quote
from playwright.async_api import async_playwright

S = 'http://localhost:8772'
G = 'http://localhost:8773/HermitGuide-website'
V = 'http://localhost:8774/c80'
R = []


def ok(name, cond, detail=''):
    R.append([name, bool(cond), str(detail)[:240]])
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:240]), flush=True)


VIS = '''() => [...document.querySelectorAll('#dc-root li.lc-li:not(.is-off)')].filter((l) => l.offsetParent).map((l) => l.id.replace('tour-', ''))'''
TOTAL = '''() => { const t = document.querySelector('#dc-root .cx-count').textContent; const m = t.match(/^(\\d+)/); return m ? +m[1] : 0; }'''


async def vis(pg):
    return await pg.evaluate(VIS)


async def total(pg):
    return await pg.evaluate(TOTAL)


async def go(pg, url, wait=350):
    await pg.goto(url); await pg.wait_for_timeout(wait)
    await pg.evaluate("() => document.querySelectorAll('#dc-root .fg-t[aria-expanded=false]').forEach((b) => b.click())")
    await pg.wait_for_timeout(120)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1440, 'height': 900})
        pg = await ctx.new_page()
        errs, dialogs = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('dialog', lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))

        # ------------------------------------------------------------ 1. malformed URLs, markup safety
        await go(pg, S + '/preview/tours/?city=constructor&theme=__proto__,history&language=toString&sort=hasOwnProperty&currency=__proto__&utm_source=x&font=one')
        note = await pg.locator('#dc-root .cx-note').first.inner_text()
        ok('inherited names reported as unknown', all(x in note for x in ('city=constructor', 'theme=__proto__', 'language=toString', 'sort=hasOwnProperty')), note)
        ok('valid selection kept, invalid removed, unrelated parameters kept', pg.url.endswith('/preview/tours/?utm_source=x&font=one&theme=history'), pg.url)
        ok('results follow only the valid selection', sorted(await vis(pg)) == ['dark-history-of-vienna', 'imperial-vienna'])
        x = '<img src=x onerror="alert(1)"><b>bold</b>'
        await go(pg, S + '/preview/tours/?q=' + quote(x) + '&city=' + quote('<script>alert(2)</script>'))
        chip = await pg.locator('#dc-root .cx-chip').first.inner_text()
        inj = await pg.evaluate("() => document.querySelectorAll('#dc-root img[src=x], #dc-root .cx-chip b, #dc-root .cx-empty b, #dc-root .cx-note script').length")
        ok('visitor search text is shown as text, never markup', '<img' in chip and inj == 0 and not dialogs, (chip, inj, dialogs))
        note = await pg.locator('#dc-root .cx-note').first.inner_text()
        ok('invalid values shown as text in the notice', '<script>' in note and not dialogs, note)
        ok('no-results state shows the term as text', '<img' in (await pg.locator('#dc-root .cx-empty-t').inner_text()))
        await go(pg, S + '/preview/tours/?q=' + quote('  imperial   ' + 'vienna ' * 40))
        u1, v1 = pg.url, await vis(pg)
        await pg.reload(); await pg.wait_for_timeout(350)
        ok('long term: same results and same URL after reload', pg.url == u1 and await vis(pg) == v1 and len(re.search(r'q=([^&]*)', pg.url).group(1)) <= 360, (len(u1), v1))
        await pg.fill('#dc-root #q', 'z' * 200)
        ok('search field accepts at most 120 characters', len(await pg.input_value('#dc-root #q')) == 120)
        await go(pg, S + '/preview/tours/?q=%21%3F%21&city=&theme=,,')
        ok('punctuation-only term and empty values: plain catalogue, clean URL, no notice', pg.url.endswith('/preview/tours/') and len(await vis(pg)) == 6 and await pg.locator('#dc-root .cx-note').count() == 0, pg.url)
        await go(pg, S + '/preview/tours/?theme=history&theme=food&theme=history')
        ok('repeated parameters merge into one list', pg.url.endswith('?theme=history,food') and len(await vis(pg)) == 4, pg.url)

        # ------------------------------------------------------------ 2. currency (fixtures: EUR, CHF, CZK, JPY)
        await go(pg, S + '/preview/fixtures/tours/')
        all_n = await total(pg)
        await pg.click('#dc-root #fg-price .fo-radio:has-text("CHF")'); await pg.wait_for_timeout(250)
        prices = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root li.lc-li:not(.is-off) .price b')].map((b) => b.textContent)''')
        ok('choosing CHF leaves out paid tours in other currencies', prices and all(x.startswith('CHF') for x in prices) and 'currency=CHF' in pg.url, prices)
        secs = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec:not([hidden])')].map((s) => [+s.querySelector('.cx-sec-n').textContent, s.querySelectorAll('li.lc-li:not(.is-off)').length])''')
        ok('CHF: summary = sum of section counts; each section shows up to its page size', await total(pg) == sum(a for a, _ in secs) and all(v == min(a, 12 if i == 0 else 6) for i, (a, v) in enumerate(secs)), secs)
        await pg.click('#dc-root #fg-price .fo:has-text("CHF\u00a010.00 – CHF\u00a019.99")'); await pg.wait_for_timeout(250)
        ok('CHF range selected with a precise label', 'price=chf-10-20' in pg.url and await pg.locator('#dc-root .cx-chip:has-text("CHF\u00a010.00 – CHF\u00a019.99")').count() == 1, pg.url)
        await pg.click('#dc-root #fg-price .fo-radio:has-text("EUR")'); await pg.wait_for_timeout(250)
        ok('switching to EUR removes the CHF range', 'currency=EUR' in pg.url and 'chf-' not in pg.url, pg.url)
        ok('EUR ranges offered with exact bounds (€20 and more has no tour, so not offered)', await pg.locator('#dc-root #fg-price .fo-list .fo-l').all_inner_texts() == ['Free preview included', 'Price not announced yet', 'Under €10', '€10.00 – €19.99'],
           await pg.locator('#dc-root #fg-price .fo-list .fo-l').all_inner_texts())
        await pg.click('#dc-root .cx-chip:has-text("EUR")'); await pg.wait_for_timeout(250)
        ok('removing the currency chip restores every currency', await total(pg) == all_n and 'currency' not in pg.url)
        await go(pg, S + '/preview/fixtures/de/tours/?currency=JPY')
        ok('German: currency and ranges in German format', await pg.locator('#dc-root #fg-price .fo-l:has-text("Unter 1.000")').count() == 1,
           await pg.locator('#dc-root #fg-price .fo-l').all_inner_texts())

        # ------------------------------------------------------------ 3. deep links to upcoming tours
        await go(pg, S + '/preview/fixtures/tours/')
        soon_ids = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec-soon li.lc-li')].map((l) => l.id.replace('tour-', ''))''')
        last = soon_ids[-1]
        ok('fixture has an upcoming tour beyond the first six', len(soon_ids) > 6 and last not in await vis(pg), soon_ids)
        await go(pg, S + '/preview/fixtures/tours/#tour-' + last, 900)
        geo = await pg.evaluate(f'''() => {{ const li = document.getElementById('tour-{last}'); const r = li.getBoundingClientRect(); const h = document.querySelector('#dc-root .hdr').getBoundingClientRect();
            return [li.classList.contains('is-off'), r.top >= h.bottom - 1, r.top < innerHeight, document.activeElement === li.querySelector('.lc'), location.hash]; }}''')
        ok('upcoming card beyond the first six revealed, below the sticky header, focused, hash kept', geo == [False, True, True, True, '#tour-' + last], geo)
        await go(pg, S + '/preview/fixtures/')
        await pg.fill('#dc-root #q', 'pier sketch'); await pg.wait_for_timeout(250)
        href = await pg.locator('#dc-root .tres').first.get_attribute('href')
        ok('Home: upcoming suggestion links to the catalogue, not a page', '/preview/fixtures/tours/?q=' in href and '#tour-pier-sketches' in href, href)
        await pg.locator('#dc-root .tres').first.click(); await pg.wait_for_load_state(); await pg.wait_for_timeout(900)
        ok('…and lands on its visible card', 'pier-sketches' in await vis(pg) and await pg.evaluate("document.activeElement.closest('li') && document.activeElement.closest('li').id") == 'tour-pier-sketches', pg.url)
        hrefs = await pg.evaluate('''async () => { const i = document.querySelector('#dc-root #q'); return 1; }''')
        idx = await pg.evaluate('''() => [...document.querySelectorAll('script')].map((s) => s.src).filter(Boolean)''')
        for term, want in (('kiyora', 'Kiyora'), ('Saint Aubrelle', 'Aubrelle'), ('saint-aubrelle-sur-la-grande', 'Aubrelle')):
            await pg.fill('#dc-root #q', term); await pg.wait_for_timeout(200)
            titles = await pg.locator('#dc-root .tres-t').all_inner_texts()
            ok(f'suggestions for "{term}"', any(want in t for t in titles), titles)
        await go(pg, S + '/preview/tours/')
        for term in ('Wien', 'VIENNA', 'osterreich', 'Österreich', 'imperial oper', 'Habsburg'):
            await pg.fill('#dc-root #q', term); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
            n = len(await vis(pg))
            ok(f'Tours search "{term}" finds results', n >= 1, n)
        await pg.fill('#dc-root #q', ''); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
        ok('empty submit returns to the whole catalogue', pg.url.endswith('/preview/tours/') and len(await vis(pg)) == 6, pg.url)
        # every suggestion link goes to a page that exists
        await go(pg, S + '/preview/fixtures/tours/')
        await pg.fill('#dc-root #q', 'e'); await pg.wait_for_timeout(250)
        links = await pg.locator('#dc-root .tres').evaluate_all('(a) => a.map((x) => x.href)')
        bad = []
        for h in links:
            r = await ctx.request.get(h.split('#')[0])
            if r.status != 200: bad.append(h)
        ok('suggestion links all resolve (no nonexistent detail pages)', links and not bad, bad)

        # ------------------------------------------------------------ 4. Show more in all three sections (80 tours)
        await go(pg, V + '/tours/')
        s0 = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec')].map((s) => [s.querySelectorAll('li.lc-li:not(.is-off)').length, !!s.querySelector('.cx-more')])''')
        ok('80 tours: each section shows its first page and its own Show more', s0 == [[12, True], [6, True], [6, True]], s0)
        for i in range(3):
            await pg.locator('#dc-root .cx-sec').nth(i).locator('.cx-more').click(); await pg.wait_for_timeout(250)
            foc = await pg.evaluate('''(i) => { const a = document.activeElement, s = document.querySelectorAll('#dc-root .cx-sec')[i]; const li = a && a.closest('li');
                return !!(li && s.contains(li) && !li.classList.contains('is-off') && a.getBoundingClientRect().height > 0); }''', i)
            ok(f'Show more in section {i + 1} moves focus to a visible new card', foc)
        s1 = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec')].map((s) => s.querySelectorAll('li.lc-li:not(.is-off)').length)''')
        ok('sections grow independently (24 / 12 / 12)', s1 == [24, 12, 12], s1)
        soonfocus = await pg.evaluate("() => document.activeElement.classList.contains('lc-soon-card') && document.activeElement.getAttribute('role') === 'group' && !!document.activeElement.getAttribute('aria-label')")
        ok('revealed coming-soon card is focusable and named', soonfocus)
        href = await pg.locator('#dc-root .cx-sec').nth(0).locator('li.lc-li:not(.is-off) a').nth(20).get_attribute('href')
        await go(pg, 'http://localhost:8774' + href, 200)
        await pg.go_back(); await pg.wait_for_timeout(500)
        s2 = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec')].map((s) => s.querySelectorAll('li.lc-li:not(.is-off)').length)''')
        ok('Back from a tour restores all three extents', s2 == [24, 12, 12], s2)
        await pg.reload(); await pg.wait_for_timeout(400)
        s3 = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec')].map((s) => s.querySelectorAll('li.lc-li:not(.is-off)').length)''')
        ok('reload keeps the extents of this history entry', s3 == [24, 12, 12], s3)
        await go(pg, V + '/tours/?availability=unavailable')
        ok('directly opened URL starts from the first page', len(await vis(pg)) == 6 and await total(pg) == 20, (len(await vis(pg)), await total(pg)))
        await go(pg, V + '/tours/?sort=long')
        dom = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec')].every((s) => { const l = [...s.querySelectorAll('li.lc-li:not(.is-off)')];
            return l.every((x, i) => i === 0 || +getComputedStyle(l[i - 1]).order <= +getComputedStyle(x).order); })''')
        ok('sorted: document order = visual order in every section', dom)

        # ------------------------------------------------------------ 5. customer journeys
        # J1 Vienna + history + English + over two hours (real catalogue)
        await go(pg, S + '/preview/tours/?city=vienna')
        await pg.click('#dc-root .cx-theme:has-text("History")'); await pg.wait_for_timeout(200)
        await pg.click('#dc-root #fg-language .fo:has-text("English")'); await pg.wait_for_timeout(200)
        await pg.click('#dc-root #fg-duration .fo:has-text("Over 2 hours")'); await pg.wait_for_timeout(250)
        hint = await pg.locator('#dc-root #tour-imperial-vienna .cx-match').inner_text()
        ok('J1 Vienna + history + English + over 2 h → Imperial Vienna, "Fits: Full 2 h 30"', await vis(pg) == ['imperial-vienna'] and await total(pg) == 1 and hint in ('Fits: Full 2 h 30', 'Fits: Full 2\u00a0h\u00a030\u00a0min')   # Task 11: locale units (same mode, same time)
           and pg.url.endswith('?city=vienna&theme=history&duration=over-120&language=en'), (await vis(pg), hint, pg.url))
        # J2 German site + English narration
        await go(pg, S + '/preview/de/tours/')
        await pg.click('#dc-root #fg-language .fo:has-text("Englisch")'); await pg.wait_for_timeout(250)
        chip = await pg.locator('#dc-root .cx-chip').inner_text()
        ok('J2 German site, English narration → ?language=en, German chip', pg.url.endswith('/preview/de/tours/?language=en') and await vis(pg) == ['imperial-vienna'] and 'englisch' in chip.lower() and 'sprache' in chip.lower(), (pg.url, chip))
        # J3 several themes, a tour in more than one of them
        await go(pg, S + '/preview/fixtures/tours/?theme=history,nightlife')
        ids = await vis(pg)
        ok('J3 history OR nightlife: each tour once, count = cards', len(ids) == len(set(ids)) and await total(pg) == len(ids) and 'port-aster-after-dark' in ids, (await total(pg), ids))
        # J4 conflict
        await go(pg, S + '/preview/fixtures/tours/?country=vellen&city=kiyora')
        ok('J4 conflicting country and city explained', await pg.locator('#dc-root .cx-note:has-text("Kiyora")').count() == 1 and await total(pg) == 0)
        # J5 remove one filter, keep the others
        await go(pg, S + '/preview/fixtures/tours/?theme=history&language=en&duration=60-120')
        await pg.click('#dc-root .cx-chip:has-text("English")'); await pg.wait_for_timeout(250)
        ok('J5 removing one chip keeps the others', pg.url.endswith('?theme=history&duration=60-120') and await pg.locator('#dc-root .cx-chip').count() == 2, pg.url)
        # J6 currency, change, ranges (also section 2)
        await go(pg, S + '/preview/fixtures/tours/')
        await pg.click('#dc-root #fg-price .fo-radio:has-text("JPY")'); await pg.wait_for_timeout(200)
        await pg.click('#dc-root #fg-price .fo:has-text("Under ¥1,000")'); await pg.wait_for_timeout(200)
        a = (pg.url, await vis(pg))
        await pg.click('#dc-root #fg-price .fo-radio:has-text("CZK")'); await pg.wait_for_timeout(200)
        ok('J6 JPY + under ¥1,000 → ¥980 tour; switching to CZK drops the yen range', a[1] == ['kiyora-night-market'] and 'currency=CZK' in pg.url and 'jpy' not in pg.url, (a, pg.url))
        secs = await pg.evaluate('''() => [...document.querySelectorAll('#dc-root .cx-sec:not([hidden])')].map((s) => +s.querySelector('.cx-sec-n').textContent)''')
        ok('J6 counts: summary = sum of the sections after each step', await total(pg) == sum(secs), secs)
        # J7 price sort without a currency
        await go(pg, S + '/preview/fixtures/tours/?sort=price-desc')
        ok('J7 price sort without a currency: note, editorial order, option explains', await pg.locator('#dc-root #cx-sort-note').count() == 1
           and 'choose a currency' in await pg.locator('#dc-root .sorts option[value=price-asc]').inner_text())
        # J8 upcoming tour search (section 3); J9 no results (Task 07 QA); J10 Show more + Back (section 4)
        await go(pg, S + '/preview/fixtures/tours/')
        await pg.fill('#dc-root #q', 'oldmere songs'); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
        ok('J8 searching an upcoming tour shows it under Coming soon', await vis(pg) == ['oldmere-songs'] and await pg.locator('#dc-root .cx-sec-soon:not([hidden])').count() == 1)
        await pg.fill('#dc-root #q', 'qqqzzz'); await pg.press('#dc-root #q', 'Enter'); await pg.wait_for_timeout(250)
        ok('J9 no results: message and "Clear the search"', await pg.locator('#dc-root .cx-empty button:has-text("Clear the search")').count() == 1 and await total(pg) == 0)
        # option names carry their counts; OR hint
        name = await pg.locator('#dc-root #fg-theme .fo').first.get_attribute('aria-label')
        ok('filter options are named with their counts ("History, N tours")', re.match(r'^History, \d+ tours?$', name or ''), name)
        ok('panel explains OR within a group', 'any of them' in await pg.locator('#dc-root .cx-or').inner_text())
        ok('no console errors or dialogs on desktop', not errs and not dialogs, (errs[:3], dialogs))

        # ------------------------------------------------------------ 6. mobile sheet
        for vw, vh in ((390, 844), (320, 480), (844, 390)):
            m = await b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
            mp = await m.new_page()
            await go(mp, S + '/preview/fixtures/tours/?theme=history')
            await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(250)
            inside = []
            for _ in range(60):
                await mp.keyboard.press('Tab')
                inside.append(await mp.evaluate("() => { const a = document.activeElement; return !a || a === document.body || !!a.closest('#filters'); }"))
            ok(f'{vw}×{vh}: Tab stays inside the sheet (60 presses)', all(inside))
            hit = await mp.evaluate('''() => { const e = document.elementFromPoint(innerWidth / 2, innerHeight / 2); return !!(e && e.closest('#filters')); }''')
            ok(f'{vw}×{vh}: pointer hits the sheet, not the page behind', hit)
            sc = await mp.evaluate("() => { const f = document.querySelector('#filters'); return [f.scrollHeight > f.clientHeight, getComputedStyle(f).overflowY]; }")
            ok(f'{vw}×{vh}: long filter list scrolls', sc[0] and sc[1] in ('auto', 'scroll'), sc)
            await mp.evaluate("() => { document.querySelector('#filters').scrollTop = 99999; }"); await mp.wait_for_timeout(100)
            ap = await mp.evaluate("() => { const r = document.querySelector('#dc-root .fp-foot .btn-red').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight + 1 && r.height >= 44; }")
            ok(f'{vw}×{vh}: Apply reachable', ap)
            await m.close()
        m = await b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True)
        mp = await m.new_page()
        await go(mp, S + '/preview/fixtures/tours/')
        await go(mp, S + '/preview/fixtures/tours/?theme=art')
        await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(200)
        await mp.click('#dc-root #fg-language .fo:not([aria-disabled=true])'); await mp.wait_for_timeout(150)
        await mp.go_back(); await mp.wait_for_timeout(400)
        st = await mp.evaluate("() => [document.documentElement.classList.contains('cx-lock'), document.querySelector('#dc-root #filters').getAttribute('role'), !!document.querySelector('#dc-root .tl-main').inert]")
        ok('Back while the sheet is open: page not locked, sheet closed, background live', st == [False, None, False], st)
        await go(mp, S + '/preview/fixtures/tours/')
        await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(200)
        await mp.set_viewport_size({'width': 1200, 'height': 844}); await mp.wait_for_timeout(300)
        st = await mp.evaluate("() => [document.documentElement.classList.contains('cx-lock'), document.querySelector('#dc-root #filters').getAttribute('role'), !!document.querySelector('#dc-root .tl-main').inert]")
        ok('widening past 980 px closes the sheet safely', st == [False, None, False], st)
        await mp.set_viewport_size({'width': 390, 'height': 844}); await mp.wait_for_timeout(200)
        await go(mp, S + '/preview/fixtures/tours/?language=it&theme=art')
        ok('zero-result link: empty state with "Clear the filters"', await mp.locator('#dc-root .cx-empty button:has-text("Clear the filters")').count() == 1)
        await mp.click('#dc-root .fp-open'); await mp.wait_for_timeout(200)
        lab = await mp.locator('#dc-root .fp-foot .btn-red').inner_text()
        sel = await mp.locator('#dc-root #filters .fo[role=checkbox][aria-checked=true]').count()
        ok('zero-result pending choices stay visible and say so', lab.strip() == 'No tours match' and sel == 2, (lab, sel))
        await mp.click('#dc-root .fp-head .linkbtn'); await mp.wait_for_timeout(200)
        ok('"Clear all" in the sheet clears pending choices (URL unchanged until Apply)', (await mp.locator('#dc-root .fp-foot .btn-red').inner_text()).strip() == 'Show 24 tours' and mp.url.endswith('?theme=art&language=it'), mp.url)
        await mp.click('#dc-root .fp-close'); await mp.wait_for_timeout(250)
        ok('Close (×) discards and returns focus to Filters', await mp.evaluate("document.activeElement.classList.contains('fp-open')") and mp.url.endswith('?theme=art&language=it') and await mp.locator('#dc-root .cx-chip').count() == 2)
        await m.close()

        # ------------------------------------------------------------ 7. homepage interest links
        await go(pg, S + '/preview/')
        ok('real Home: no interest section (one theme on sale), no fictional links', await pg.locator('#dc-root .int-all').count() == 0 and 'Harbour' not in await pg.content())
        for base_, de in ((S + '/preview/fixtures', False), (S + '/preview/fixtures/de', True)):
            await go(pg, base_ + '/?font=one')
            links = await pg.locator('#dc-root .int-all').evaluate_all('(a) => a.map((x) => [x.getAttribute("href"), x.closest(".int-card").querySelector(".int-n").textContent])')
            ok(f'interest links use theme ids ({"DE" if de else "EN"})', links and all(re.search(r'/tours/\?theme=[a-z-]+$', h) for h, _ in links) and all(('/de/tours/' in h) == de for h, _ in links), links)
            h, n = links[0]
            await pg.click(f'#dc-root .int-all[href="{h}"]'); await pg.wait_for_load_state(); await pg.wait_for_timeout(350)
            want = int(re.search(r'\d+', n).group(0))
            avail = await pg.evaluate('''() => document.querySelectorAll('#dc-root .cx-sec:first-of-type li.lc-li:not(.is-off)').length''')
            ok(f'interest link opens the filtered catalogue with the tours on sale it counts ({"DE" if de else "EN"})', avail == want and await pg.evaluate("document.documentElement.classList.contains('one-font')"), (h, n, avail))
        await go(pg, G + '/preview/fixtures/')
        h = await pg.locator('#dc-root .int-all').first.get_attribute('href')
        ok('GitHub Pages path: interest links keep the prefix', h.startswith('/HermitGuide-website/preview/fixtures/tours/?theme='), h)

        # ------------------------------------------------------------ no JavaScript
        nj = await b.new_context(java_script_enabled=False)
        np_ = await nj.new_page()
        await np_.goto(S + '/preview/tours/')
        ok('no JS: tour links and the search form work', await np_.locator('#dc-root a[href$="/tours/imperial-vienna/"]').count() >= 1 and await np_.locator('#dc-root form.tsearch').count() == 1)
        json.dump(R, open('/home/claude/t7/qa71.json', 'w'), indent=1)
        print(f'{sum(r[1] for r in R)}/{len(R)} passed')
        await b.close()

asyncio.run(main())
