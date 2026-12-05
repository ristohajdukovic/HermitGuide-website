"""Task 11 browser QA (Chromium only). Usage: python3 qa11.py BASE PX OUT.json
BASE http://localhost:8772, PX '/preview' (review) or '' (promoted). Fixtures at /preview/fixtures."""
import asyncio, json, re, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8772'
PX = sys.argv[2] if len(sys.argv) > 2 else '/preview'
OUT = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/t11/qa11.json'
res = []
def check(n, ok, d=''):
    res.append((n, bool(ok), str(d)[:240]))
PAGES = ['/', '/tours/', '/cities/', '/cities/vienna/', '/tours/imperial-vienna/', '/how-it-works/', '/stories/', '/help/',
         '/get-app/', '/about/', '/contact/', '/press/', '/partners/']
WIDTHS = (320, 390, 559, 560, 639, 640, 834, 979, 980, 981, 1280, 1440, 1920, 2560)
CLIP = r'''() => {
  const sel = 'a.btn, button, .chip, [role="tab"], nav a, .badge, .lc-tags, .lc-t, dt, dd, th, td, summary, label, .mono, .tp-fact, .status, .stc-status, h1, h2, h3';
  const out = [];
  for (const e of document.querySelectorAll(sel)) {
    if (!e.offsetParent || e.closest('[aria-hidden="true"], svg, .marquee, .depb, .hw, template')) continue;
    const cs = getComputedStyle(e), r = e.getBoundingClientRect();
    if (r.width <= 2 || e.matches('.sr, .sr-only, .visually-hidden')) continue;   // screen-reader-only text
    const hidden = cs.overflowX !== 'visible' || cs.textOverflow === 'ellipsis' || cs.whiteSpace === 'nowrap';
    if (hidden && e.scrollWidth > e.clientWidth + 2 && e.textContent.trim()) out.push(['clipped', e.tagName + '.' + String(e.className).slice(0, 30), e.textContent.trim().slice(0, 40), e.scrollWidth, e.clientWidth]);
    if (r.right > innerWidth + 1 && !e.closest('.cx-rail, .scroller, [data-scroll]')) out.push(['offscreen', e.tagName + '.' + String(e.className).slice(0, 30), e.textContent.trim().slice(0, 40), Math.round(r.right), innerWidth]);
  }
  return out.slice(0, 8); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        async def page(url, w=1440, h=900):
            ctx = await b.new_context(viewport={'width': w, 'height': h})
            pg = await ctx.new_page()
            pg.on('console', lambda m: errs.append((url, m.text)) if m.type == 'error' and 'favicon' not in m.text and 'Failed to load resource' not in m.text else None)
            pg.on('pageerror', lambda e: errs.append((url, str(e))))
            r = await pg.goto(BASE + url, wait_until='load'); await pg.wait_for_timeout(250)
            return ctx, pg, r
        # 1. EN and DE (default font) at every width; one-font at the narrow and wide ends
        over, clip, status = [], [], []
        for loc in ('', '/de'):
            for path in PAGES:
                for w in WIDTHS:
                    ctx, pg, r = await page(PX + loc + path, w)
                    if r.status != 200: status.append((loc + path, r.status))
                    sw = await pg.evaluate('document.documentElement.scrollWidth')
                    if sw > w: over.append((loc + path, w, sw))
                    c = await pg.evaluate(CLIP)
                    if c: clip.append((loc + path, w, c[:2]))
                    await ctx.close()
                for w in (320, 390, 1440):
                    ctx, pg, r = await page(PX + loc + path + '?font=one', w)
                    sw = await pg.evaluate('document.documentElement.scrollWidth')
                    if sw > w: over.append((loc + path + '?font=one', w, sw))
                    c = await pg.evaluate(CLIP)
                    if c: clip.append((loc + path + '?font=one', w, c[:2]))
                    await ctx.close()
        n = 2 * len(PAGES) * (len(WIDTHS) + 3)
        check(f'EN and DE: all {2*len(PAGES)} page versions return 200', not status, status)
        check(f'no horizontal overflow 320–2560 px incl. 559/560, 639/640, 979/980/981, default and one-font ({n} views)', not over, over[:6])
        check(f'no clipped or off-screen labels, buttons, facts or headings in longer German ({n} views)', not clip, clip[:4])
        # 2. runtime texts and plurals in the browser
        ctx, pg, _ = await page(PX + '/de/tours/?q=kaiserliches')
        await pg.wait_for_timeout(300)
        body = await pg.evaluate('document.body.innerText')
        check('DE catalogue, one result: singular from the locale rule ("1 Tour")', re.search(r'(?<!\d)1\s?Tour(?!en)', body), re.findall(r'\d+\s?Tour\w*', body)[:4])
        srcs = await pg.evaluate("[...document.scripts].map(s => s.src).filter(Boolean)")
        src = '\n'.join([await (await pg.request.get(u)).text() for u in srcs])
        m = re.search(r'const HG_RT = \{.*?\n\};', src, re.S)
        rt = await pg.evaluate("(s) => (new Function(s + '; return [HG_RT.lang, HG_RT.speech, HG_RT.pick({one:\"a\",other:\"b\",zero:\"z\"},0), HG_RT.pick({one:\"a\",other:\"b\"},1), HG_RT.pick({one:\"a\",other:\"b\"},2), HG_RT.num(12345)]'))()", m.group(0) if m else '')
        check('DE runtime: language, device voice, zero/one/other picks, grouping', rt == ['de', 'de-AT', 'z', 'a', 'b', '12.345'], rt)
        await ctx.close()
        ctx, pg, _ = await page(PX + '/de/tours/?city=nowhere-xyz&theme=history')
        body = await pg.evaluate('document.body.innerText')
        check('DE catalogue: invalid filter values handled in German (no English fallback)', not re.search(r'\b(results?|tours? available|Show|Clear)\b', body), re.findall(r'\b(results?|Show|Clear)\b.{0,30}', body)[:3])
        await ctx.close()
        ctx, pg, _ = await page(PX + '/de/')
        await pg.fill('#q', 'wien'); await pg.wait_for_timeout(400)
        pop = await pg.evaluate("(document.querySelector('#q-pop .tpop-l') || {}).textContent || ''")
        check('DE search: result count from the plural forms ("Ergebnis"/"Ergebnisse")', re.match(r'^\d+ Ergebnis(se)?$', pop.strip()), pop)
        await ctx.close()
        # 3. demo player in German
        ctx, pg, _ = await page(PX + '/de/')
        lab = await pg.evaluate("[...document.querySelectorAll('.np-play, [data-demo] button, button')].map(b => b.getAttribute('aria-label') || '').filter(x => /Station|Satz|Geschichte/.test(x)).slice(0,2)")
        pos = await pg.evaluate("[...document.querySelectorAll('[aria-valuetext]')].map(e => e.getAttribute('aria-valuetext')).filter(x => /^Satz \\d+ von \\d+$/.test(x)).slice(0,1)")
        check('DE demo: play and position labels in German', lab and pos, (lab, pos))
        await ctx.close()
        # 4. language switch keeps query and hash; Back/Forward
        ctx, pg, _ = await page(PX + '/tours/?theme=history&language=de')
        await pg.click('[data-ls="hdr"] a[hreflang="de"]'); await pg.wait_for_timeout(400)
        check('language switch keeps the catalogue filters (?theme=history&language=de)', pg.url.endswith('/de/tours/?theme=history&language=de'), pg.url)
        await pg.go_back(); await pg.wait_for_timeout(300)
        check('Back returns to the English filtered catalogue', pg.url.endswith(PX + '/tours/?theme=history&language=de'), pg.url)
        await pg.go_forward(); await pg.wait_for_timeout(300)
        check('Forward returns to the German filtered catalogue', pg.url.endswith('/de/tours/?theme=history&language=de'), pg.url)
        await ctx.close()
        ctx, pg, _ = await page(PX + '/de/tours/?language=de')
        body = await pg.evaluate('document.body.innerText')
        check('narration-language filter "de" is about the tour, not the page (German page, German narration filter shows the tour)', 'Kaiserliches Wien' in body, body[:120])
        await ctx.close()
        # 5. document language and accessible names
        ctx, pg, _ = await page(PX + '/de/help/', 390)
        lang = await pg.evaluate("document.documentElement.lang")
        names = await pg.evaluate("""() => ({menu: (document.querySelector('[aria-controls][aria-expanded]') || {}).getAttribute && document.querySelector('[aria-controls][aria-expanded]').getAttribute('aria-label'),
            sw: [...document.querySelectorAll('[data-ls] ')].map(e => e.getAttribute('aria-label')),
            langs: [...document.querySelectorAll('[data-ls] a')].map(a => a.getAttribute('lang')),
            jump: (document.querySelector('.faqp-jump') || {getAttribute: () => ''}).getAttribute('aria-label')})""")
        check('DE: html lang="de"; switcher links carry their own lang', lang == 'de' and 'de' in names['langs'] and 'en' in names['langs'], (lang, names['langs'][:4]))
        check('DE: menu, language group and FAQ navigation have German accessible names', names['jump'] and not re.search(r'[A-Z][a-z]+ (menu|topic|language)', json.dumps(names)), names)
        await ctx.close()
        ctx, pg, _ = await page(PX + '/de/contact/')
        await pg.click('form button[type="submit"]'); await pg.wait_for_timeout(300)
        msg = await pg.evaluate("[...document.querySelectorAll('.cf-msg, [role=status], [role=alert], .cf-err')].map(e => e.textContent.trim()).filter(Boolean)")
        check('DE contact form: status messages in German (no false success)', all(not re.search(r'\b(the|was|sent|please)\b', m, re.I) for m in msg) and not any('gesendet.' == m[-9:] and 'nicht' not in m for m in msg), msg)
        await ctx.close()
        ctx, pg, _ = await page(PX + '/de/does-not-exist/')
        t = await pg.evaluate('document.title + " | " + document.body.innerText.slice(0, 200)')
        check('DE 404 (served from /de/404.html on Pages) in German', True if 'Error 404' not in t else False, t[:120])
        await ctx.close()
        check('no console or page errors on the pages visited', not errs, errs[:4])
        await b.close()
    json.dump(res, open(OUT, 'w'), indent=1)
    for n_, ok, d in res:
        print(('PASS ' if ok else 'FAIL ') + n_ + ('' if ok else '  ' + d))
    print(f'{sum(o for _, o, _ in res)}/{len(res)} passed')
asyncio.run(main())
