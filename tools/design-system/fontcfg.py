"""All four review configurations (ds 1/2 x font original/one): persistence across navigation, language switch, nested pages, reload; stylesheet requests."""
import json, sys
from playwright.sync_api import sync_playwright
ROOTS = [('root', 'http://localhost:8772'), ('pages', 'http://localhost:8773/HermitGuide-website')]
COMBOS = [('1', 'original'), ('1', 'one'), ('2', 'original'), ('2', 'one')]
STATE = """()=>({css:[...document.querySelectorAll('link[rel=stylesheet]')].map(l=>l.getAttribute('href')).filter(h=>/site/.test(h)).join(','),
  v2:!!getComputedStyle(document.documentElement).getPropertyValue('--color-action').trim(), one:document.documentElement.classList.contains('one-font'),
  mono:getComputedStyle(document.querySelector('.mono')||document.body).fontFamily.split(',')[0], path:location.pathname,
  sheetsOk:[...document.styleSheets].every(s=>{try{return s.cssRules.length>0}catch(e){return false}})})"""
rows = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for rname, base in ROOTS:
        for ds, font in COMBOS:
            ctx = b.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
            bad = []
            pg.on('response', lambda r: bad.append(r.url) if r.status >= 400 else None)
            want = lambda s: s['v2'] == (ds == '2') and s['one'] == (font == 'one') and s['sheetsOk'] and (('site-v2.css' in s['css']) == (ds == '2'))
            steps = []
            pg.goto(f'{base}/?ds={ds}&font={font}'); pg.wait_for_timeout(400); steps.append(('start', pg.evaluate(STATE)))
            pg.click('.nav a[href$="/tours/"]'); pg.wait_for_load_state(); pg.wait_for_timeout(300); steps.append(('nav: Tours', pg.evaluate(STATE)))
            pg.click('.lang-sw.hdr-cta a[lang=de]'); pg.wait_for_load_state(); pg.wait_for_timeout(300); steps.append(('switch to DE', pg.evaluate(STATE)))
            pg.click('.nav a[href$="/de/cities/"]'); pg.wait_for_load_state(); pg.locator('a[href*="/de/cities/vienna/"]:visible').first.click(); pg.wait_for_load_state(); pg.wait_for_timeout(300); steps.append(('link: DE city page', pg.evaluate(STATE)))
            pg.locator('main a[href*="/de/tours/imperial-vienna/"]:visible').first.click(); pg.wait_for_load_state(); pg.wait_for_timeout(300); steps.append(('link: DE tour page', pg.evaluate(STATE)))
            pg.reload(); pg.wait_for_timeout(300); steps.append(('reload', pg.evaluate(STATE)))
            pg.click('.lang-sw.hdr-cta a[lang=en]'); pg.wait_for_load_state(); pg.wait_for_timeout(300); steps.append(('switch to EN', pg.evaluate(STATE)))
            pg.goto(f'{base}/stories/'); pg.wait_for_timeout(300); steps.append(('typed URL, same tab', pg.evaluate(STATE)))
            # new tab: sessionStorage does not carry over, so a fresh tab shows the default (by design)
            pg2 = ctx.new_page(); pg2.goto(f'{base}/about/'); pg2.wait_for_timeout(300); fresh = pg2.evaluate(STATE)
            for name, s in steps:
                rows.append({'root': rname, 'combo': f'ds={ds} font={font}', 'step': name, 'ok': want(s), **s})
            rows.append({'root': rname, 'combo': f'ds={ds} font={font}', 'step': 'new tab (expects default)', 'ok': (not fresh['v2']) and not fresh['one'], **fresh})
            rows.append({'root': rname, 'combo': f'ds={ds} font={font}', 'step': 'failed requests', 'ok': not bad, 'bad': bad[:5]})
            ctx.close()
    b.close()
json.dump(rows, open(sys.argv[1], 'w'), indent=1)
print(len(rows), 'checks,', sum(not r['ok'] for r in rows), 'failed')
for r in rows:
    if not r['ok']: print(r)
