#!/usr/bin/env python3
"""Smoke-test the built site: JS errors, broken internal links, overflow, and the interactive parts."""
import asyncio, threading, functools, http.server, os, re, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright
SITE = Path(__file__).resolve().parent.parent / 'site'; PORT = 8766
PREFIX = os.environ.get('HG_TEST_PREFIX', '')   # '/preview' tests the review preview
B = f'http://127.0.0.1:{PORT}' + PREFIX
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve():
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(SITE))).serve_forever()
fails = []
def check(cond, msg):
    print(('PASS ' if cond else 'FAIL ') + msg)
    if not cond: fails.append(msg)
async def main():
    threading.Thread(target=serve, daemon=True).start()
    exe = os.environ.get('CHROME')
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        root = SITE / PREFIX.strip('/') if PREFIX else SITE
        pages = ['/' + str(f.relative_to(root)).replace('index.html', '') for f in sorted(root.rglob('index.html'))
                 if not str(f.relative_to(root)).startswith(('preview/', 'design-system/'))]   # the preview and the showcase are tested separately
        links = set()
        for u in pages:
            for w in (1440, 390, 320):
                pg = await b.new_page(viewport={'width': w, 'height': 900}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
                await pg.goto(B + u); await pg.wait_for_function('window.__dcReady === true')
                sw = await pg.evaluate('document.documentElement.scrollWidth')
                check(not errs and sw <= w, f'{u} @{w}: errors={errs[:2]} scrollWidth={sw}')
                if w == 1440:
                    for h in await pg.evaluate("[...document.querySelectorAll('#dc-root a[href]')].map(a=>a.getAttribute('href'))"):
                        links.add(urljoin(B + u, h))
                await pg.close()
        # internal links resolve
        ctx = await b.new_context()
        for l in sorted(links):
            pu = urlparse(l)
            if pu.netloc != f'127.0.0.1:{PORT}': continue
            r = await ctx.request.get(l.split('#')[0])
            check(r.status == 200, f'link {pu.path}{"#"+pu.fragment if pu.fragment else ""} -> {r.status}')
        # interactions: home
        pg = await b.new_page(viewport={'width': 1440, 'height': 900}); await pg.goto(B + '/'); await pg.wait_for_function('window.__dcReady === true')
        await pg.click('#q'); await pg.keyboard.type('prague', delay=30); await pg.wait_for_timeout(150)
        pop = await pg.evaluate("document.querySelector('#q-pop')?.innerText||''")
        check('Prague' in pop and (await pg.input_value('#q')) == 'prague', f'home search typing keeps text and shows Prague ({pop[:40]!r})')
        steps = await pg.evaluate("[...document.querySelectorAll('#ask .walk-step h3')].map(e=>e.textContent)")
        check(steps == ['Bring someone along', 'Set your pace', 'Take a detour', 'Ask the city'], f'walk section: four steps in story order ({steps})')
        await pg.evaluate("document.getElementById('ask').scrollIntoView(); scrollBy(0, 900)"); await pg.wait_for_timeout(1500)
        live = await pg.evaluate("(()=>{const h=document.getElementById('walk-art');const c=h&&h.__hw;return !!(c&&c.ready&&h.shadowRoot.querySelector('.hw-companion'))})()")
        check(live, 'walk section: animated art with the Hermit and the companion')
        await pg.evaluate("document.getElementById('tours').scrollIntoView()"); await pg.wait_for_timeout(200)
        bx = await (await pg.query_selector('.tourcard .tc-stamp')).bounding_box()
        await pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2); await pg.wait_for_timeout(700)
        check(pg.url.endswith('/tours/imperial-vienna/'), f'featured tour card: clicking the stamp opens the tour ({pg.url})')
        # mobile menu
        mp = await b.new_page(viewport={'width': 390, 'height': 800}); await mp.goto(B + '/'); await mp.wait_for_function('window.__dcReady === true')
        await mp.click('.menu-btn'); await mp.wait_for_timeout(100)
        check(await mp.is_visible('#mnav a:has-text("How it works")'), 'mobile menu opens with How it works')
        await mp.click('.menu-btn'); await mp.wait_for_timeout(100)
        check(not await mp.is_visible('#mnav'), 'mobile menu closes')
        # tours filters + sort + mobile sheet
        tp = await b.new_page(viewport={'width': 1440, 'height': 900}); await tp.goto(B + '/tours/'); await tp.wait_for_function('window.__dcReady === true')
        await tp.click('.fo:has-text("History")'); await tp.wait_for_timeout(100)
        cnt = await tp.evaluate("(document.querySelector('.cx-count') || document.querySelector('.tl-bar'))?.innerText||''")
        check('1 available now' in cnt and '1 coming soon' in cnt, f'tours filter History -> {cnt.strip()[:50]!r}')
        await tp.click('.fo:has-text("History")'); await tp.wait_for_timeout(100)
        cnt0 = await tp.evaluate("(document.querySelector('.cx-count') || document.querySelector('.all-count'))?.innerText||''")
        check('1 available now' in cnt0 and '5 coming soon' in cnt0, f'tours count without filters -> {cnt0.strip()!r}')
        await tp.select_option('select', index=1); await tp.wait_for_timeout(100)
        first = await tp.evaluate("[...document.querySelectorAll('.lc-li:not(.is-off)')].sort((a,b)=>getComputedStyle(a).order-getComputedStyle(b).order).map(e=>e.innerText.split('\\n').find(x=>x.length>6))[0]")
        check(bool(first), f'sort A-Z first visible card: {first!r}')
        mt = await b.new_page(viewport={'width': 390, 'height': 800}); await mt.goto(B + '/tours/'); await mt.wait_for_function('window.__dcReady === true')
        vis0 = await mt.evaluate("getComputedStyle(document.getElementById('filters')).display")
        await mt.click('button:has-text("Filters")'); await mt.wait_for_timeout(150)
        cls = await mt.evaluate("document.getElementById('filters').className")
        check('is-open' in cls, f'mobile filter sheet opens (class {cls!r}, closed display {vis0})')
        # contact form keeps typed text across a re-render, and explains when not connected
        cp = await b.new_page(viewport={'width': 390, 'height': 800}); await cp.goto(B + '/contact/'); await cp.wait_for_function('window.__dcReady === true')
        await cp.fill('#cn-name', 'Anna'); await cp.fill('#cn-mail', 'anna@example.com'); await cp.fill('#cn-msg', 'Hello')
        await cp.click('.menu-btn'); await cp.click('.menu-btn'); await cp.wait_for_timeout(100)
        check((await cp.input_value('#cn-name')) == 'Anna' and (await cp.input_value('#cn-msg')) == 'Hello', 'contact form keeps typed text after re-render')
        await cp.click('form[data-form] button[type=submit]'); await cp.wait_for_timeout(100)
        msg = await cp.evaluate("document.querySelector('.cf-msg')?.innerText||''")
        check('not connected' in msg, f'form without endpoint shows notice: {msg[:50]!r}')
        # player
        hp = await b.new_page(viewport={'width': 1440, 'height': 900}); await hp.goto(B + '/how-it-works/'); await hp.wait_for_function('window.__dcReady === true')
        lab0 = await hp.evaluate("document.querySelector('[aria-label*=\"Play\" i],[aria-label*=\"Pause\" i]')?.getAttribute('aria-label')")
        await hp.click('[aria-label*="Play" i]'); await hp.wait_for_timeout(200)
        lab1 = await hp.evaluate("document.querySelector('[aria-label*=\"Play\" i],[aria-label*=\"Pause\" i]')?.getAttribute('aria-label')")
        # Task 06: a browser without a working voice (this test browser has none) ends with the fallback message instead
        # of pretending to play
        cap = await hp.evaluate("document.querySelector('.np-cap')?.textContent||''")
        check(lab0 != lab1 or ('cannot read the demo aloud' in cap and lab1 == lab0), f'phone player toggles, or falls back without a voice ({lab0!r} -> {lab1!r}, {cap[:40]!r})')
        dt = await b.new_page(viewport={'width': 1440, 'height': 900}); await dt.goto(B + '/de/tours/'); await dt.wait_for_function('window.__dcReady === true')
        dc = await dt.evaluate("(document.querySelector('.cx-count') || document.querySelector('.all-count'))?.innerText||''")
        check('1 jetzt verfügbar' in dc and '5 demnächst' in dc, f'German tours count -> {dc.strip()!r}')
        # German version: search, pace, language switch
        dp = await b.new_page(viewport={'width': 1440, 'height': 900}); await dp.goto(B + '/de/'); await dp.wait_for_function('window.__dcReady === true')
        check((await dp.evaluate('document.documentElement.lang')) == 'de', 'German page has lang=de')
        await dp.click('#q'); await dp.keyboard.type('prag', delay=30); await dp.wait_for_timeout(150)
        pop = await dp.evaluate("document.querySelector('#q-pop')?.innerText||''")
        check('Prag' in pop and 'Ergebnis' in pop.title(), f'German search finds Prag ({pop[:40]!r})')
        dsteps = await dp.evaluate("[...document.querySelectorAll('#ask .walk-step h3')].map(e=>e.textContent)")
        check(dsteps[0] == 'Nimm jemanden mit' and dsteps[-1] == 'Frag die Stadt', f'German walk steps ({dsteps})')
        await dp.evaluate("document.getElementById('ask').scrollIntoView()"); await dp.wait_for_timeout(1200)
        lab = await dp.evaluate("(()=>{const sr=document.getElementById('walk-art').shadowRoot;return sr?[...sr.querySelectorAll('[data-label]')].map(t=>t.textContent):[]})()")
        check(lab == ['KURZ', 'AUSGEWOGEN', 'VOLL'], f'German labels inside the art ({lab})')
        sw_en = await dp.evaluate("document.querySelector('.lang-sw[data-ls=hdr] a[lang=en]')?.getAttribute('href')")
        cur = await dp.evaluate("document.querySelector('.lang-sw[data-ls=hdr] [aria-current=true]')?.textContent")
        check(sw_en == PREFIX + '/' and cur == 'DE', f'DE home: switcher marks DE, EN links to / ({cur!r}, {sw_en!r})')
        board = await dp.evaluate("[...document.querySelectorAll('.depb .sf-xl > .h.t:first-child b, .depb .sf-m b')].map(b=>b.textContent).join('')")
        soon = await dp.evaluate("document.querySelector('.depb .depb-c')?.textContent || ''")
        check('WIEN' in board and 'ENTDECKEN' in board and 'VIENNA' not in board and 'Prag' in soon and 'Krakau' in soon, f'German departure board ({board[:40]!r} / {soon!r})')
        ep = await b.new_page(viewport={'width': 1440, 'height': 900}); await ep.goto(B + '/tours/'); await ep.wait_for_function('window.__dcReady === true')
        sw_de = await ep.evaluate("document.querySelector('.lang-sw[data-ls=hdr] a[lang=de]')?.getAttribute('href')")
        check(sw_de == PREFIX + '/de/tours/', f'EN tours language switch points to /de/tours/ ({sw_de!r})')
        r = await ctx.request.get(B + '/de/404.html'); check(r.status == 200, 'German 404 page exists')
        # Get the app page: device-aware store cards
        for ua, want, label in [('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148', 'iPhone', 'iPhone'),
                                ('Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36', 'Android', 'Android')]:
            mc = await b.new_context(user_agent=ua, viewport={'width': 390, 'height': 800}, is_mobile=True, has_touch=True)
            gp = await mc.new_page(); await gp.goto(B + '/get-app/'); await gp.wait_for_function('window.__dcReady === true')
            you = await gp.evaluate("document.querySelector('.ga-card.is-you h2')?.textContent||''")
            qr = await gp.evaluate("getComputedStyle(document.querySelector('.ga-qrcard')).display")
            check(want in you and qr == 'none', f'get-app on {label}: highlights {you!r}, QR card hidden ({qr})')
            await mc.close()
        gp = await b.new_page(viewport={'width': 1440, 'height': 900}); await gp.goto(B + '/get-app/'); await gp.wait_for_function('window.__dcReady === true')
        qr = await gp.evaluate("getComputedStyle(document.querySelector('.ga-qrcard')).display")
        n_you = await gp.evaluate("document.querySelectorAll('.ga-card.is-you').length")
        check(qr != 'none' and n_you == 0, 'get-app on desktop: QR card shown, no card highlighted')
        hdr = await gp.evaluate("document.querySelector('.hdr .btn-red')?.getAttribute('href')")
        check(hdr == PREFIX + '/get-app/', f'header Get the app -> {hdr!r}')
        soc = await gp.evaluate("[...document.querySelectorAll('.ft3-soc')].map(a=>a.textContent+' '+a.getAttribute('href'))")
        check(len(soc) == 3 and soc[0].startswith('Facebook') and 'YouTube' not in ' '.join(soc), f'socials: {soc}')
        # 404
        r = await ctx.request.get(B + '/404.html'); check(r.status == 200, '404 page exists')
        await b.close()
    print(f'\n{len(fails)} failures'); sys.exit(1 if fails else 0)
asyncio.run(main())
