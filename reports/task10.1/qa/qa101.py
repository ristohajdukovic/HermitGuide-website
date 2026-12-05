"""Task 10.1 browser QA (extends Task 10) (Chromium only). Usage: python3 qa10.py BASE PX OUT.json
PX '' = promoted site, '/preview' = review preview. Fixtures always at /preview/fixtures."""
import asyncio, json, re, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8772'
PX = sys.argv[2] if len(sys.argv) > 2 else '/preview'
OUT = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/t10/qa10.json'
FX = '/preview/fixtures'
res = []
def check(n, ok, d=''):
    res.append((n, bool(ok), str(d)[:220]))
PAGES = ['/stories/', '/how-it-works/', '/about/', '/help/', '/get-app/', '/partners/', '/press/', '/contact/', '/cities/vienna/']
CONTRAST = r'''() => {
 const parse = (c) => { const m = c.match(/[\d.]+/g).map(Number); return m.length > 3 ? m : m.concat([1]); };
 const lum = (c) => { const a = c.slice(0,3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126*a[0] + 0.7152*a[1] + 0.0722*a[2]; };
 const bg = (e) => { while (e) { const c = parse(getComputedStyle(e).backgroundColor); if (c[3] > 0.5) return c; e = e.parentElement; } return [255,255,255,1]; };
 const sel = 'main h1, main h2, main h3, main p, main li, main a, main button, main summary, main dt, main dd, main span.mono, main label';
 return [...document.querySelectorAll(sel)].filter((e) => e.offsetParent && getComputedStyle(e).visibility !== 'hidden' && e.childElementCount === 0 && e.textContent.trim()
   && !e.closest('svg, .phone, [aria-hidden="true"], .sbadge')).map((e) => {
   const f = parse(getComputedStyle(e).color), b = bg(e); if (f[3] < 0.5) return null; const L1 = lum(f), L2 = lum(b);
   const r = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05); const fs = parseFloat(getComputedStyle(e).fontSize), fw = +getComputedStyle(e).fontWeight;
   return { c: String(e.className), t: e.textContent.trim().slice(0, 40), r: Math.round(r*100)/100, need: (fs >= 24 || (fs >= 18.66 && fw >= 700)) ? 3 : 4.5 }; }).filter(Boolean); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        async def page(url, w=1440, js=True, h=900):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, java_script_enabled=js)
            pg = await ctx.new_page()
            pg.on('console', lambda m: errs.append((url, m.text)) if m.type == 'error' and 'favicon' not in m.text and '.wav' not in m.text and 'Failed to load resource' not in m.text else None)
            pg.on('pageerror', lambda e: errs.append((url, str(e))))
            r = await pg.goto(BASE + url, wait_until='load'); await pg.wait_for_timeout(300)
            return ctx, pg, r
        # 1. every in-scope page: status, overflow at 320/390/834/1440, EN and DE
        over, status = [], []
        for loc in ('', '/de'):
            for path in PAGES:
                for w in (320, 390, 559, 560, 639, 640, 834, 979, 980, 981, 1280, 1440, 1920, 2560):
                    ctx, pg, r = await page(PX + loc + path, w)
                    if r.status != 200: status.append((loc + path, r.status))
                    sw = await pg.evaluate('document.documentElement.scrollWidth')
                    if sw > w: over.append((loc + path, w, sw))
                    await ctx.close()
        check('all 18 page versions return 200', not status, status)
        check('no horizontal overflow from 320 to 2560 px incl. breakpoint boundaries 559/560, 639/640, 979/980/981 (EN, DE: 252 views)', not over, over)
        # story pages and fixture index widths
        for path in ('/stories/', '/de/stories/', '/stories/the-lighthouse-keepers-ledger/', '/stories/the-weavers-strike/', '/de/stories/nets-and-knots/'):
            for w in (320, 390, 1440):
                ctx, pg, r = await page(FX + path, w)
                sw = await pg.evaluate('document.documentElement.scrollWidth')
                check(f'fixtures {path} at {w}px: 200 and no overflow', r.status == 200 and sw <= w, (r.status, sw))
                await ctx.close()
        # 2. contrast on every new or changed page
        samples = []
        for path in PAGES + ['/stories/', '/stories/the-lighthouse-keepers-ledger/']:
            for w in (1440, 390):
                url = (FX if 'lighthouse' in path or (path == '/stories/' and len(samples) > 0 and w == 390) else PX) + path
                ctx, pg, r = await page(url, w)
                samples += [dict(x, url=url) for x in await pg.evaluate(CONTRAST)]
                await ctx.close()
        bad = [x for x in samples if x['r'] < x['need']]
        check(f'contrast: {len(samples)} text samples on new and changed pages meet WCAG AA', not bad, bad[:6])
        # 3. stories filter (fixtures): works with JS, hidden without
        ctx, pg, r = await page(FX + '/stories/', 1440)
        vis = lambda: pg.evaluate("[...document.querySelectorAll('.st-list > li')].filter(e => e.offsetParent).length")
        n_all = await vis()
        await pg.click('.chip[data-f="port-aster"]'); await pg.wait_for_timeout(250)
        n_pa = await vis()
        pressed = await pg.get_attribute('.chip[data-f="port-aster"]', 'aria-pressed')
        status_t = await pg.inner_text('.st-count')
        check('filter: choosing a place shows only its stories, marks the chip pressed and announces the count', n_all == 39 and n_pa == 13 and pressed == 'true' and '13 stories from port aster' in status_t.lower(), (n_all, n_pa, pressed, status_t))
        await pg.keyboard.press('Tab')
        await pg.focus('.chip[data-f="all"]'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(250)
        check('filter: keyboard (Enter on "All") restores every story', await vis() == 39)
        # listen sample: details opens a native player; play icon only where audio exists
        await pg.click('#stc-an-excerpt-with-sample ~ .stc-acts summary') if await pg.query_selector('#stc-an-excerpt-with-sample ~ .stc-acts summary') else None
        await pg.wait_for_timeout(150)
        opened = await pg.evaluate("(() => { const d = document.querySelector('[aria-labelledby=\"stc-an-excerpt-with-sample\"] details.stc-listen'); return d && d.open && !!d.querySelector('audio').offsetParent; })()")
        check('listen: the sample opens a native audio player in the card', opened)
        icons = await pg.evaluate("document.querySelectorAll('.stc-play').length")
        check('listen: a play icon only on cards with audio (3 in the fixtures)', icons == 3, icons)
        await ctx.close()
        ctx, pg, r = await page(FX + '/stories/', 1440, js=False)
        nojs = await pg.evaluate("[[...document.querySelectorAll('.st-list > li')].filter(e => e.offsetParent).length, !!(document.querySelector('.st-filter') && document.querySelector('.st-filter').offsetParent)]")
        check('no JavaScript: all 39 stories listed and the (non-working) filter hidden', nojs == [39, False], nojs)
        await ctx.close()
        # 4. story page anchors exist on the tour pages they point to
        ctx, pg, r = await page(FX + '/stories/the-lighthouse-keepers-ledger/', 1440)
        links = await pg.evaluate("[...document.querySelectorAll('.st-where a')].map(a => a.getAttribute('href'))")
        await ctx.close()
        okl = []
        for h in links:
            path, frag = h.split('#')
            ctx, pg, r = await page(path, 1440)
            okl.append(r.status == 200 and await pg.evaluate(f"!!document.getElementById('{frag}')"))
            await ctx.close()
        check('story page: every "where you hear it" link reaches an existing story anchor', links and all(okl), list(zip(links, okl)))
        ctx, pg, r = await page(PX + '/stories/', 1440)
        links = await pg.evaluate("[...document.querySelectorAll('.stc-tour')].map(a => a.getAttribute('href'))")
        await ctx.close()
        okl = []
        for h in links[:8]:
            path, frag = h.split('#')
            ctx, pg, r = await page(path, 1440)
            okl.append(r.status == 200 and await pg.evaluate(f"!!document.getElementById('{frag}')"))
            await ctx.close()
        check('stories (real): every tour link reaches an existing anchor on the Imperial Vienna page', len(links) == 8 and all(okl), list(zip(links, okl)))
        # 5. Help jump links and tag links
        ctx, pg, r = await page(PX + '/help/', 1440)
        jumps = await pg.evaluate("[...document.querySelectorAll('.faqp-jump a')].map(a => !!document.querySelector(a.getAttribute('href')))")
        tags = await pg.evaluate("[...document.querySelectorAll('.faq-scope a')].map(a => a.getAttribute('href'))")
        await ctx.close()
        check('help: nine jump links, each reaching its category', len(jumps) == 9 and all(jumps), jumps)
        st = []
        for h in set(tags):
            ctx, pg, r = await page(h, 1440); st.append(r.status); await ctx.close()
        check('help: every tour/city tag link resolves', tags and all(s == 200 for s in st), list(zip(tags, st)))
        # 6. Get the app journeys and pending stores
        ctx, pg, r = await page(PX + '/get-app/', 1440)
        gen = await pg.evaluate("[!!document.querySelector('[data-ga-journey=generic]'), !!document.querySelector('[data-ga-journey=tour]'), document.querySelectorAll('.ga-grid .sbadge.is-pending').length, document.querySelectorAll('.ga-grid a.sbadge').length]")
        await ctx.close()
        check('get app (no tour): generic journey only; both stores shown as not yet linked', gen == [True, False, 2, 0], gen)
        ctx, pg, r = await page(PX + '/get-app/?tour=imperial-vienna', 1440)
        t = await pg.evaluate("[!!document.querySelector('[data-ga-journey=generic]'), (document.querySelector('[data-ga-journey=tour]')||{}).innerText || '']")
        await ctx.close()
        check('get app (?tour=imperial-vienna): tour journey names the tour, its languages and preview, with a back link', not t[0] and 'Imperial Vienna' in t[1] and 'Narration in' in t[1] and 'First 2 stops free' in t[1] and 'Back to' in t[1], t)
        ctx, pg, r = await page(PX + '/de/get-app/?tour=imperial-vienna&font=one', 1440)
        t = await pg.evaluate("[(document.querySelector('[data-ga-journey=tour]')||{}).innerText || '', document.documentElement.className]")
        await pg.click('header a[hreflang=en]') if await pg.query_selector('header a[hreflang=en]') else await pg.click('a[hreflang=en]')
        await pg.wait_for_timeout(400); t.append(pg.url)
        await ctx.close()
        check('get app (DE, font=one): German tour journey, one-font class, language switch keeps ?tour', 'Kaiserliches Wien' in t[0] and 'one-font' in t[1] and 'tour=imperial-vienna' in (t[2] or ''), t)
        # 7. caption on every phone demo (EN, DE)
        for path, cap in (('/', "This demonstration uses your device's voice"), ('/how-it-works/', "This demonstration uses your device's voice"), ('/tours/imperial-vienna/', "This demonstration uses your device's voice"),
                          ('/de/', 'Diese Demonstration nutzt die Stimme deines Geräts'), ('/de/how-it-works/', 'Diese Demonstration nutzt die Stimme deines Geräts')):
            ctx, pg, r = await page(PX + path, 1440)
            txt = await pg.inner_text('main')
            idle = await pg.evaluate("(document.querySelector('.np-cap, .phone [class*=cap]') || {}).textContent || ''")
            await ctx.close()
            check(f'caption on {path}: exact demonstration caption, no "recorded narration"', cap in txt and 'recorded narration' not in txt, idle)
        # 8. Vienna data-driven FAQ (EN)
        ctx, pg, r = await page(PX + '/cities/vienna/', 1440)
        txt = await pg.evaluate("(document.getElementById('faq') || {}).textContent || ''")
        await ctx.close()
        check('Vienna: "walk today" answer from the catalogue', 'Today you can walk Imperial Vienna' in txt, txt[:200])
        # 9. no visible placeholders on the reworked pages
        ph = []
        for path in PAGES:
            ctx, pg, r = await page(PX + path, 1440)
            n = await pg.evaluate("[...document.querySelectorAll('main .ph')].filter(e => e.offsetParent).map(e => e.textContent)")
            if n: ph.append((path, n))
            await ctx.close()
        check('no visible placeholder on the nine pages', not ph, ph)

        # ---------------- Task 10.1 additions
        # keyboard: chips, listen summaries and links get a visible focus ring
        ctx, pg, r = await page(FX + '/stories/', 1440)
        focus = []
        for sel in ('.chip[data-f="all"]', '.stc-listen summary', '.stc-tour', '.btn-line'):
            el = await pg.query_selector(sel)
            if not el:
                focus.append((sel, 'missing')); continue
            await el.focus()
            st = await el.evaluate("e => { const c = getComputedStyle(e); return [c.outlineStyle, c.outlineWidth, document.activeElement === e]; }")
            focus.append((sel, st))
        await ctx.close()
        check('keyboard: chips, listen controls and links are focusable with a visible outline', all(isinstance(x[1], list) and x[1][2] and x[1][0] != 'none' and x[1][1] != '0px' for x in focus), focus)
        # reduced motion: pages render fully, no console errors
        rm_bad = []
        for path in ('/', '/how-it-works/', '/stories/', '/help/'):
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
            pg = await ctx.new_page(); await pg.goto(BASE + PX + path); await pg.wait_for_timeout(400)
            n = await pg.evaluate("[...document.querySelectorAll('main h2, main h3')].filter(e => e.offsetParent && parseFloat(getComputedStyle(e).opacity) > 0.5).length")
            if n < 3: rm_bad.append((path, n))
            await ctx.close()
        check('reduced motion: headings visible on Home, How it works, Stories, Help', not rm_bad, rm_bad)
        # one-font on the reworked pages
        of = []
        for path in ('/how-it-works/?font=one', '/stories/?font=one', '/de/help/?font=one'):
            ctx, pg, r = await page(PX + path, 1440)
            of.append((path, await pg.evaluate("document.documentElement.classList.contains('one-font')"),
                       await pg.evaluate("getComputedStyle(document.querySelector('.mono, .hand') || document.body).fontFamily")))
            await ctx.close()
        check('one-font configuration applies on the reworked pages', all(x[1] for x in of) and not any('Caveat' in x[2] or 'Courier' in x[2] for x in of), of)
        # forms: submitting an unconnected form never reports success
        for path, form in (('/contact/', 'form[data-form]'), ('/partners/', 'form[data-form]'), ('/de/contact/', 'form[data-form]')):
            ctx, pg, r = await page(PX + path, 1440)
            f = await pg.query_selector(form)
            if not f:
                check(f'form {path}: present', False); await ctx.close(); continue
            await pg.evaluate("""(f) => { f.querySelectorAll('input[required], textarea[required]').forEach(e => { e.value = e.type === 'email' ? 'qa@example.org' : 'QA test'; }); }""", f)
            await pg.evaluate("(f) => f.requestSubmit()", f); await pg.wait_for_timeout(300)
            msg = await pg.evaluate("(f) => { const m = f.querySelector('.cf-msg'); return m && !m.hidden ? m.textContent : ''; }", f)
            await ctx.close()
            ok = ('nothing was sent' in msg or 'nichts gesendet' in msg) and not re.search(r'thank|received|danke|erhalten|sent successfully', msg, re.I)
            check(f'form {path}: no success message; says nothing was sent', ok, msg)
        # search: private narration never findable
        ctx, pg, r = await page(FX + '/', 1440)
        found = await pg.evaluate("typeof HG_INDEX !== 'undefined' ? JSON.stringify(HG_INDEX).indexOf('Private narration') : -2")
        await ctx.close()
        check('private exposure: not in the search index', found in (-1, -2), found)
        # Vienna market tip: date and official link
        ctx, pg, r = await page(PX + '/cities/vienna/', 1440)
        tip = await pg.evaluate("(document.querySelector('.tip-src') || {}).textContent || ''")
        href = await pg.evaluate("(document.querySelector('.tip-src a') || {}).href || ''")
        await ctx.close()
        check('Vienna: market tip shows the check date and links to the City of Vienna page', 'Checked 5 December 2026' in tip and 'wien.gv.at' in href, (tip, href))
        # nested GitHub Pages path (/HermitGuide-website/preview/...)
        nested = []
        for path in ('/stories/', '/how-it-works/', '/help/', '/get-app/?tour=imperial-vienna', '/de/press/'):
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}); pg = await ctx.new_page()
            r = await pg.goto('http://localhost:8773/HermitGuide-website/preview' + path); await pg.wait_for_timeout(300)
            bad_links = await pg.evaluate("[...document.querySelectorAll('main a[href^=\"/\"]')].map(a => a.getAttribute('href')).filter(h => !h.startsWith('/HermitGuide-website/'))")
            nested.append((path, r.status, bad_links[:3]))
            await ctx.close()
        check('nested Pages path: pages load and every root-relative link keeps the /HermitGuide-website base', all(s == 200 and not bl for _, s, bl in nested), nested)
        check('no console errors on the checked pages', not errs, errs[:5])
        await b.close()
    w = max(len(n) for n, _, _ in res)
    for n, ok, d in res:
        print(('PASS  ' if ok else 'FAIL  ') + n.ljust(w) + ('' if ok else '  ' + d))
    f = sum(1 for _, ok, _ in res if not ok)
    print(f'{len(res)} checks, {len(res) - f} passed, {f} failed')
    json.dump([{'check': n, 'pass': ok, 'detail': d} for n, ok, d in res], open(OUT, 'w'), indent=1)
asyncio.run(main())
