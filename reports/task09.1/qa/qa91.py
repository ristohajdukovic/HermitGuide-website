"""Task 09/09.1 browser QA (Chromium only). Usage: python3 qa9.py BASE [PREFIX]
BASE = http://localhost:8772, PREFIX = /preview (or /HermitGuide-website/preview on 8773)."""
import asyncio, json, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1]; PX = sys.argv[2] if len(sys.argv) > 2 else '/preview'
IV, IVD = PX + '/tours/imperial-vienna/', PX + '/de/tours/imperial-vienna/'
PV = PX if PX.endswith('/preview') else PX + '/preview'
FX = PV + '/fixtures/tours/'
res = []
def check(n, ok, d=''):
    res.append((n, bool(ok), str(d)[:160]))

BAR = "(() => { const b = document.getElementById('tp-bar'); if (!b) return null; const cs = getComputedStyle(b); return {on: b.classList.contains('is-on'), vis: cs.visibility, disp: cs.display, inert: b.inert, hidden: b.getAttribute('aria-hidden'), h: b.getBoundingClientRect().height, top: b.getBoundingClientRect().top, pb: parseFloat(cs.paddingBottom)}; })()"

async def scroll_to(pg, js):
    await pg.evaluate(js); await pg.wait_for_timeout(450)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errors = []
        async def page(w, h, **kw):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, **kw)
            pg = await ctx.new_page()
            pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errors.append(str(e)))
            return pg
        # ---------------------------------------------------------------- phone conversion bar
        for url, lang in ((IV, 'en'), (IVD, 'de')):
            pg = await page(390, 844)
            await pg.goto(BASE + url); await pg.wait_for_timeout(500)
            s0 = await pg.evaluate(BAR)
            check(f'bar {lang}: hidden, inert and aria-hidden at the top (purchase ticket in view)', s0 and not s0['on'] and s0['vis'] == 'hidden' and s0['inert'] and s0['hidden'] == 'true', s0)
            await scroll_to(pg, "window.scrollTo(0, document.getElementById('buy').getBoundingClientRect().bottom + scrollY - 200)")
            s1 = await pg.evaluate(BAR)
            check(f'bar {lang}: still hidden while part of the ticket is visible', s1 and not s1['on'], s1)
            await scroll_to(pg, "window.scrollTo(0, document.getElementById('buy').getBoundingClientRect().bottom + scrollY + 40)")
            s2 = await pg.evaluate(BAR)
            check(f'bar {lang}: shown once the ticket has left the viewport', s2 and s2['on'] and s2['vis'] == 'visible' and not s2['inert'] and s2['hidden'] == 'false', s2)
            check(f'bar {lang}: compact (≤ 90 px) and at the bottom edge', s2['h'] <= 90 and abs(s2['top'] + s2['h'] - 844) < 2, s2)
            check(f'bar {lang}: safe-area padding rule present', s2['pb'] >= 10 and 'safe-area-inset-bottom' in await pg.evaluate("[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).map(r=>r.cssText).join(' ')"))
            ov = await pg.evaluate("(() => { const b = document.querySelector('#tp-bar .btn'), r = b.getBoundingClientRect(); return {w: b.scrollWidth, cw: b.clientWidth, right: r.right, vw: innerWidth}; })()")
            check(f'bar {lang}: label fits (no overflow at 390 px)', ov['w'] <= ov['cw'] + 1 and ov['right'] <= ov['vw'], ov)
            await scroll_to(pg, "document.getElementById('next-step').scrollIntoView({block: 'center'})")
            s3 = await pg.evaluate(BAR)
            check(f'bar {lang}: hidden at the final action (no duplicate)', s3 and not s3['on'], s3)
            await scroll_to(pg, "window.scrollTo(0, document.documentElement.scrollHeight)")
            s4 = await pg.evaluate(BAR)
            check(f'bar {lang}: hidden over the footer (bottom of the page not obscured)', s4 and not s4['on'], s4)
            await scroll_to(pg, "window.scrollTo(0, document.getElementById('route').offsetTop)")
            mb = pg.locator('.pm-menu-btn, button[aria-controls="pm-menu"], header button[aria-expanded]').first
            if await mb.count():
                await mb.click(); await pg.wait_for_timeout(450)
                s5 = await pg.evaluate(BAR)
                check(f'bar {lang}: hidden while the menu is open', s5 and (not s5['on'] or s5['vis'] == 'hidden'), s5)
                await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
            await pg.context.close()
        # bar keyboard focus and scroll padding
        pg = await page(390, 844)
        await pg.goto(BASE + IV); await pg.wait_for_timeout(400)
        await scroll_to(pg, "window.scrollTo(0, document.getElementById('route').offsetTop + 300)")
        await pg.focus('#tp-bar .btn')
        foc = await pg.evaluate("(() => { const a = document.activeElement, cs = getComputedStyle(a); return {bar: !!a.closest('#tp-bar'), ow: cs.outlineWidth, os: cs.outlineStyle, bs: cs.boxShadow}; })()")
        check('bar: action reachable by keyboard with a visible focus ring', foc['bar'] and (foc['os'] != 'none' and foc['ow'] != '0px' or foc['bs'] != 'none'), foc)
        sp = await pg.evaluate("getComputedStyle(document.documentElement).scrollPaddingBottom")
        check('bar: scroll padding keeps focused content above the bar', sp not in ('auto', '0px'), sp)
        # focused link behind the bar is scrolled clear
        await pg.evaluate("document.querySelector('#faq summary').scrollIntoView({block:'end'})")
        await pg.wait_for_timeout(300)
        await pg.focus('#faq details:nth-of-type(3) summary'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(() => { const s = document.activeElement.getBoundingClientRect(), b = document.getElementById('tp-bar'); return {bottom: s.bottom, barTop: b.classList.contains('is-on') ? b.getBoundingClientRect().top : 99999}; })()")
        check('bar: a focused element is not hidden under the bar', r['bottom'] <= r['barTop'] + 1, r)
        await pg.evaluate("window.scrollTo(0, document.getElementById('route').offsetTop + 300)"); await pg.wait_for_timeout(500)
        await pg.focus('#tp-bar .btn')
        await pg.evaluate("document.getElementById('next-step').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(600)
        ho = await pg.evaluate("[document.activeElement.closest('#tp-bar') ? 'bar' : (document.activeElement.closest('#next-step') ? 'final' : document.activeElement.tagName), document.getElementById('tp-bar').classList.contains('is-on')]")
        check('bar: when it hides with focus inside, focus moves to the visible final action', ho == ['final', False], ho)
        await pg.context.close()
        for url, pre in ((IV, PX + '/get-app/'), (IVD, PX + '/de/get-app/')):
            pg = await page(390, 844)
            await pg.goto(BASE + url); await pg.wait_for_timeout(400)
            hrefs = await pg.evaluate("[...document.querySelectorAll('[data-tp-cta]')].map(a => [a.dataset.tpCta, a.getAttribute('href')])")
            check(f'same tour id on every purchase action ({url.split("/")[-3] or "en"}): ticket, bar, final', sorted(h[0] for h in hrefs) == ['bar', 'final', 'hero'] and all(h[1] == pre + '?tour=imperial-vienna' for h in hrefs), hrefs)
            await pg.context.close()
        # landscape and short screens
        for w, h in ((844, 390), (667, 375), (568, 320)):
            pg = await page(w, h)
            await pg.goto(BASE + IV); await pg.wait_for_timeout(400)
            await scroll_to(pg, "window.scrollTo(0, document.getElementById('buy').getBoundingClientRect().bottom + scrollY + 40)")
            s = await pg.evaluate(BAR)
            check(f'bar landscape {w}×{h}: shown, ≤ 25% of the height', s and s['on'] and s['h'] <= h * 0.25, s)
            await pg.context.close()
        # desktop: no bar; tablet edge
        for w, exp in ((981, 'none'), (980, 'block'), (1440, 'none')):
            pg = await page(w, 900)
            await pg.goto(BASE + IV); await pg.wait_for_timeout(300)
            d = await pg.evaluate("getComputedStyle(document.getElementById('tp-bar')).display")
            check(f'bar at {w}px: display {exp}', d == exp, d)
            await pg.context.close()
        # reduced motion
        pg = await page(390, 844, reduced_motion='reduce')
        await pg.goto(BASE + IV); await pg.wait_for_timeout(300)
        tr = await pg.evaluate("getComputedStyle(document.getElementById('tp-bar')).transitionDuration")
        check('bar: no slide animation with reduced motion', set(tr.replace(' ', '').split(',')) <= {'0s'}, tr)
        await pg.context.close()
        # unavailable tour and unpriced demo: no bar
        for url, name in ((FX + 'greywater-mills/', 'paused fixture'), (PV + '/handoff/tours/vienna-imperial-city-90/', 'handoff (price not announced)')):
            pg = await page(390, 844)
            await pg.goto(BASE + url); await pg.wait_for_timeout(300)
            n = await pg.evaluate("[document.getElementById('tp-bar'), document.querySelectorAll('[data-tp-cta]').length]")
            check(f'{name}: no bar and no purchase action', n[0] is None and n[1] == 0, n)
            await pg.context.close()
        # ---------------------------------------------------------------- recorded sample
        pg = await page(1280, 900)
        await pg.goto(BASE + FX + 'long-shore-walk/'); await pg.wait_for_timeout(500)
        btn = pg.locator('.tp-play')
        l0 = await btn.get_attribute('aria-label')
        await btn.click(); await pg.wait_for_timeout(1800)
        st = await pg.evaluate("[document.querySelector('.tp-player [role=status]').textContent, document.querySelector('.tp-play').getAttribute('aria-label'), document.querySelector('.tp-pl-bar').getAttribute('aria-valuenow'), document.querySelector('.tp-pl-time').textContent, !document.getElementById('tp-audio').paused]")
        check('sample: plays, status "Playing", button names the next action, progress moves', st[0] == 'Playing' and st[1].startswith('Pause sample') and int(st[2]) > 0 and st[4] and l0.startswith('Play sample'), st)
        check('sample: time shows the real file length (0:06)', st[3].endswith('/ 0:06'), st[3])
        await btn.click(); await pg.wait_for_timeout(300)
        st = await pg.evaluate("[document.querySelector('.tp-player [role=status]').textContent, document.querySelector('.tp-play').getAttribute('aria-label')]")
        check('sample: pause, status "Paused", button says continue', st[0] == 'Paused' and st[1].startswith('Continue sample'), st)
        await pg.keyboard.press('Tab'); await pg.focus('.tp-play'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(5500)
        st = await pg.evaluate("[document.querySelector('.tp-player [role=status]').textContent, document.querySelector('.tp-pl-bar').getAttribute('aria-valuenow')]")
        check('sample: keyboard play to the end, status "Finished", progress reset', st[0] == 'Finished' and st[1] == '0', st)
        await pg.click('.tp-tr summary'); await pg.wait_for_timeout(200)
        check('sample: transcript opens', await pg.evaluate("document.querySelector('.tp-tr').open"))
        await pg.context.close()
        pg = await page(1280, 900)
        await pg.route('**/long-shore-sample.wav', lambda r: r.fulfill(status=404, body=''))
        await pg.goto(BASE + FX + 'long-shore-walk/'); await pg.wait_for_timeout(500)
        await pg.click('.tp-play'); await pg.wait_for_timeout(1200)
        st = await pg.evaluate("document.querySelector('.tp-player [role=status]').textContent")
        check('sample: missing file → accessible error message', st == 'The sample could not be played.', st)
        await pg.context.close()
        errors_before = len(errors)
        # ---------------------------------------------------------------- device-voice demo still works
        pg = await page(1280, 900)
        await pg.goto(BASE + IV); await pg.wait_for_timeout(500)
        cap0 = await pg.evaluate("document.querySelector('#listen .phone').innerText.slice(0,400)")
        play = pg.locator('#listen .np-ctrl .pl').first
        ok = await play.count()
        if ok:
            await play.click(); await pg.wait_for_timeout(1500)
        cap1 = await pg.evaluate("document.querySelector('#listen .phone').innerText.slice(0,400)")
        check('device-voice demo: phone present, labelled, play control responds', ok and 'Device-voice demonstration' in await pg.inner_text('#listen') and cap0 != cap1, (ok, cap1[:80]))
        await pg.context.close()
        # ---------------------------------------------------------------- itinerary overview (09.1)
        VIS = "[...document.querySelectorAll('#itinerary > li')].filter(e => getComputedStyle(e).display !== 'none').map(e => e.id || e.className)"
        BTN = "(() => { const b = document.getElementById('it-toggle'); return b ? [b.hidden, b.getAttribute('aria-expanded'), b.textContent.trim()] : null; })()"
        pg = await page(1280, 900)
        await pg.goto(BASE + IV); await pg.wait_for_timeout(500)
        v, bt = await pg.evaluate(VIS), await pg.evaluate(BTN)
        check('itinerary 12 stops: overview shows stops 1–3, the summary row and stop 12; button collapsed', v == ['stop-01', 'stop-02', 'stop-03', 'it-more', 'stop-12'] and bt == [False, 'false', 'Show complete itinerary (12 stops)'], (v, bt))
        await pg.focus('#it-toggle'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        v, bt = await pg.evaluate(VIS), await pg.evaluate(BTN)
        foc = await pg.evaluate("document.activeElement.id")
        check('itinerary: keyboard expands the whole list (12 stops, 8 stories, excerpt), focus stays on the button', len([x for x in v if x.startswith('stop-')]) == 12 and len([x for x in v if x.startswith('story-')]) == 8
              and 'it-more' not in v and bt[1] == 'true' and bt[2] == 'Show the short overview' and foc == 'it-toggle' and await pg.is_visible('.it-ex'), (len(v), bt, foc))
        await pg.click('#faq .faq-all'); await pg.wait_for_timeout(500)
        await pg.go_back(); await pg.wait_for_timeout(700)
        bt = await pg.evaluate(BTN)
        check('itinerary: Back from another page restores the expanded list', bt and bt[1] == 'true', bt)
        await pg.click('#it-toggle'); await pg.wait_for_timeout(300)
        bt = await pg.evaluate(BTN); vis = await pg.evaluate("(() => { const r = document.getElementById('it-toggle').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()")
        check('itinerary: collapsing keeps the button in view', bt[1] == 'false' and vis, (bt, vis))
        await pg.evaluate("location.hash = '#stop-07'"); await pg.wait_for_timeout(500)
        r = await pg.evaluate("(() => { const e = document.getElementById('stop-07'); const r = e.getBoundingClientRect(); return [getComputedStyle(e).display, r.top > 0 && r.bottom < innerHeight]; })()")
        check('itinerary: a same-page link to a hidden stop opens the list and shows it', r[0] != 'none' and r[1], r)
        await pg.context.close()
        for anchor in ('#stop-09', '#story-05-06'):
            pg = await page(390, 844)
            await pg.goto(BASE + IV + anchor); await pg.wait_for_timeout(900)
            r = await pg.evaluate(f"(() => {{ const e = document.querySelector('{anchor}'); const r = e.getBoundingClientRect(); return [getComputedStyle(e).display, r.top > 0 && r.top < innerHeight, document.getElementById('it-toggle').getAttribute('aria-expanded')]; }})()")
            check(f'itinerary: opening a URL with {anchor} reveals that entry (list expanded)', r[0] != 'none' and r[1] and r[2] == 'true', r)
            await pg.context.close()
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, java_script_enabled=False)
        pg = await ctx.new_page()
        await pg.goto(BASE + IV); await pg.wait_for_timeout(300)
        html = await pg.content()
        import re as _re
        stops_nojs = len(_re.findall(r'class="rt-stop it-stop[^"]*" id="stop-\d\d"', html.split('id="itinerary"')[1].split('</ol>')[0]))
        vis_more = await pg.locator('.it-more').first.is_visible()
        btn_vis = await pg.locator('#it-toggle').first.is_visible()
        vis_stop12 = await pg.locator('#stop-12').first.is_visible() and await pg.locator('#stop-07').first.is_visible()
        check('itinerary without JavaScript: whole list visible, no summary row, no button', stops_nojs == 12 and not vis_more and not btn_vis and vis_stop12, (stops_nojs, vis_more, btn_vis))
        await ctx.close()
        for url, exp in ((FX + 'elm-avenue/', None), (FX + 'long-shore-walk/', ['stop-01', 'stop-02', 'stop-03', 'it-more', 'stop-30'])):
            pg = await page(1280, 900)
            await pg.goto(BASE + url); await pg.wait_for_timeout(500)
            v, bt = await pg.evaluate(VIS), await pg.evaluate(BTN)
            if exp is None:
                check('itinerary 5 stops: whole list, no button', bt is None and len([x for x in v if x.startswith('stop-')]) == 5, (v, bt))
            else:
                check('itinerary 30 stops: overview 1–3 + summary + 30; expands to 30 stops in two columns', v == exp, v)
                await pg.click('#it-toggle'); await pg.wait_for_timeout(300)
                v = await pg.evaluate(VIS); cols = await pg.evaluate("getComputedStyle(document.getElementById('itinerary')).columnCount")
                check('itinerary 30 stops expanded: all stops, brief stops, stories; two columns on desktop', len([x for x in v if x.startswith('stop-')]) == 30 and v.count('it-micro') == 2 and cols == '2', (len(v), cols))
            await pg.context.close()
        pg = await page(1280, 900)
        await pg.goto(BASE + IV); await pg.wait_for_timeout(400)
        await pg.focus('#faq details:nth-of-type(2) summary'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200)
        o = await pg.evaluate("document.querySelector('#faq details:nth-of-type(2)').open")
        check('FAQ: keyboard opens an answer (details/summary)', o)
        await pg.goto(BASE + FX + 'harbour-lights/#branch-lantern-cellars'); await pg.wait_for_timeout(500)
        t = await pg.evaluate("document.getElementById('branch-lantern-cellars').getBoundingClientRect().top")
        check('detour pointer lands below the sticky header', 60 <= t <= 200, t)
        await pg.context.close()
        # ---------------------------------------------------------------- touch targets (phone)
        for url in (IV, FX + 'harbour-lights/', FX + 'long-shore-walk/'):
            pg = await page(390, 844)
            await pg.goto(BASE + url); await pg.wait_for_timeout(400)
            small = await pg.evaluate("""[...document.querySelectorAll('.tp-hero a, .tp-hero button, #listen button, #route a, #route button, #detours a, #faq summary, #faq a, #related a, #next-step a, #tp-bar a, .tp-tr summary')]
              .filter(e => e.offsetParent !== null && !e.closest('.crumbs, .phone')).map(e => [e.textContent.trim().slice(0, 30), Math.round(e.getBoundingClientRect().width), Math.round(e.getBoundingClientRect().height)])
              .filter(([t, w, h]) => h < 44 || w < 44)""")
            check(f'touch targets ≥ 44×44 ({url.split("/")[-2]})', not small, small[:4])
            await pg.context.close()
        # ---------------------------------------------------------------- widths and breakpoints
        urls = [IV, IVD, FX + 'harbour-lights/', PV + '/fixtures/de/tours/long-shore-walk/', FX + 'long-title-walk/', PV + '/fixtures/de/tours/long-title-walk/',
                FX + 'greywater-mills/', PV + '/handoff/tours/vienna-imperial-city-90/']
        widths = [320, 360, 390, 559, 560, 561, 719, 720, 721, 768, 979, 980, 981, 1024, 1179, 1180, 1181, 1440, 1920, 2560]
        ctx = await b.new_context(viewport={'width': 320, 'height': 800})
        pg = await ctx.new_page()
        bad = []
        for u in urls:
            await pg.goto(BASE + u); await pg.wait_for_timeout(250)
            for w in widths:
                await pg.set_viewport_size({'width': w, 'height': 800}); await pg.wait_for_timeout(60)
                o = await pg.evaluate("""(() => { const vw = document.documentElement.clientWidth; const off = [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > vw + 1 || r.left < -1) && !e.closest('.ticker, .sr, [aria-hidden=true]') && getComputedStyle(e).position !== 'fixed'; }).slice(0, 2).map(e => e.className || e.tagName);
                  return {sw: document.documentElement.scrollWidth, vw, off}; })()""")
                if o['sw'] > o['vw'] or o['off']:
                    bad.append((u.split('/')[-2], w, o['off']))
        check(f'no horizontal overflow: {len(urls)} pages × {len(widths)} widths (320–2560, breakpoint edges)', not bad, bad[:6])
        # one-font and language switch
        await pg.set_viewport_size({'width': 1280, 'height': 900})
        await pg.goto(BASE + IV + '?font=one'); await pg.wait_for_timeout(400)
        of = await pg.evaluate("[document.documentElement.className + ' ' + document.querySelector('.pm').className, getComputedStyle(document.querySelector('.it-story .hand')).fontFamily, getComputedStyle(document.querySelector('.tp-kicker')).fontFamily]")
        await pg.goto(BASE + IV + '?font=original'); await pg.wait_for_timeout(300)
        df = await pg.evaluate("[getComputedStyle(document.querySelector('.it-story .hand')).fontFamily, getComputedStyle(document.querySelector('.tp-kicker')).fontFamily]")
        check('one-font configuration applies on the tour page (hand and mono fonts replaced; default restored)', 'one-font' in of[0] and of[1] != df[0] and of[2] != df[1], (of, df))
        de = await pg.evaluate("[...document.querySelectorAll('a[hreflang=de], a[lang=de]')].map(a => a.getAttribute('href'))")
        check('language switch points to the German tour page', any(h and h.rstrip('/').endswith('/de/tours/imperial-vienna') for h in de), de)
        # get-app context
        await pg.goto(BASE + PX + '/get-app/?tour=imperial-vienna'); await pg.wait_for_timeout(400)
        g = await pg.evaluate("[document.querySelector('.ga-ctx') && document.querySelector('.ga-ctx').innerText, document.querySelector('.ga-ctx a') && document.querySelector('.ga-ctx a').getAttribute('href')]")
        check('get-app: names the tour and links back to it', g[0] and 'Imperial Vienna' in g[0] and g[1] and g[1].endswith('/tours/imperial-vienna/'), g)
        for q in ('?tour=%3Cimg%20src=x%20onerror=alert(1)%3E', '?tour=harbour-lights', '?tour=constructor', '?tour=__proto__', '?tour=vienna-imperial-city-90', '?tour=music-of-vienna'):
            await pg.goto(BASE + PX + '/get-app/' + q); await pg.wait_for_timeout(300)
            n = await pg.evaluate("document.querySelectorAll('.ga-ctx').length")
            check(f'get-app: unknown or hostile tour id ignored ({q[:22]})', n == 0, n)
        await pg.goto(BASE + PV + '/fixtures/get-app/?tour=greywater-mills'); await pg.wait_for_timeout(300)
        check('get-app (fixtures): a paused tour id names nothing', await pg.evaluate("document.querySelectorAll('.ga-ctx').length") == 0)
        await pg.goto(BASE + PV + '/fixtures/get-app/?tour=harbour-lights'); await pg.wait_for_timeout(300)
        g = await pg.evaluate("document.querySelector('.ga-ctx') && document.querySelector('.ga-ctx a').getAttribute('href')")
        check('get-app (fixtures): a tour on sale in that catalogue links back to it', g and g.endswith('/fixtures/tours/harbour-lights/'), g)
        await pg.goto(BASE + PX + '/get-app/?tour=imperial-vienna&font=one'); await pg.wait_for_timeout(300)
        de = pg.locator('[data-ls] a[hreflang=de]').first
        await de.hover(); await de.click(); await pg.wait_for_timeout(500)
        g = await pg.evaluate("[location.pathname + location.search, document.querySelector('.ga-ctx') && document.querySelector('.ga-ctx').innerText, document.documentElement.classList.contains('one-font')]")
        check('get-app: language switch keeps ?tour (and font=one); German context shown', g[0].startswith(PX + '/de/get-app/') and 'tour=imperial-vienna' in g[0] and g[1] and 'Kaiserliches Wien' in g[1] and g[2], g)
        await pg.goto(BASE + PX + '/get-app/?font=original'); await pg.wait_for_timeout(200)
        await pg.goto(BASE + PX + '/de/get-app/?tour=imperial-vienna'); await pg.wait_for_timeout(300)
        g = await pg.evaluate("document.querySelector('.ga-ctx') && document.querySelector('.ga-ctx').innerText")
        check('get-app (DE): context in German', g and 'Du holst dir die App für Kaiserliches Wien' in g, g)
        await ctx.close()
        check('no console errors on the checked pages (apart from the deliberately missing audio)', not [e for e in errors if 'long-shore-sample' not in e and '404' not in e], errors[:3])
        await b.close()
    w = max(len(n) for n, _, _ in res)
    for n, ok, d in res:
        print(('PASS  ' if ok else 'FAIL  ') + n.ljust(w) + ('' if ok else '  ' + d))
    f = sum(1 for _, ok, _ in res if not ok)
    print(f'{len(res)} checks, {len(res) - f} passed, {f} failed')
asyncio.run(main())
