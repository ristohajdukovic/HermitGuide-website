import asyncio, json, sys
from playwright.async_api import async_playwright
PX = sys.argv[1] if len(sys.argv) > 1 else '/preview'
JS = r'''() => {
 const parse = (c) => { const m = c.match(/[\d.]+/g).map(Number); return m.length > 3 ? m : m.concat([1]); };
 const lum = (c) => { const a = c.slice(0,3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126*a[0] + 0.7152*a[1] + 0.0722*a[2]; };
 const bg = (e) => { while (e) { const c = parse(getComputedStyle(e).backgroundColor); if (c[3] > 0.5) return c; e = e.parentElement; } return [255,255,255,1]; };
 const sel = '.tp-kicker, .tp-sub, .tp-desc, .tp-facts dt, .tp-facts dd, .tp-buy-k, .tp-price b, .tp-price s, .tp-promo, .tp-state, .tp-terms span, .tp-acts .btn, .tp-prop, .tp-kind, .tp-note, .tp-pl-k, .tp-pl-t, .tp-pl-time, .tp-modes th, .tp-modes td, .tp-md, .tp-meta li, .tp-map figcaption span, .tp-map-key li, .it-legend li, .it-name, .it-tag, .rt-free, .it-story .hand, .it-ex, .it-branch a, .it-gap, .it-toggle, .tp-br h3, .tp-br p, .tp-br-k, .tp-br-x li, .tp-br-dl dt, .tp-br-dl dd, .tp-know dt, .tp-know dd, .tp-hl h3, .tp-hl p, .tp-final h2, .tp-final .lead, .tp-final .btn, .tp-bar-p b, .tp-bar-p span, .tp-bar .btn, .tp-demo-note .ph, .ga-ctx, .ga-ctx a';
 return [...document.querySelectorAll(sel)].filter((e) => (e.offsetParent || getComputedStyle(e).position === 'fixed' || e.closest('.tp-bar')) && getComputedStyle(e).visibility !== 'hidden' && (e.textContent.trim() || e.placeholder)).map((e) => {
   const f = parse(getComputedStyle(e).color), b = bg(e); const L1 = lum(f), L2 = lum(b);
   const r = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05); const fs = parseFloat(getComputedStyle(e).fontSize), fw = +getComputedStyle(e).fontWeight;
   return { c: String(e.className), t: e.textContent.trim().slice(0, 30), r: Math.round(r*100)/100, need: (fs >= 24 || (fs >= 18.66 && fw >= 700)) ? 3 : 4.5 }; }); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); out = []
        for url, w in [(PX + '/tours/imperial-vienna/', 1440), (PX + '/de/tours/imperial-vienna/', 390), ('/preview/fixtures/tours/harbour-lights/', 1440), ('/preview/fixtures/tours/long-shore-walk/', 1440),
                       ('/preview/fixtures/tours/greywater-mills/', 390), ('/preview/handoff/tours/vienna-imperial-city-90/', 1440), (PX + '/get-app/?tour=imperial-vienna', 1440)]:
            pg = await b.new_page(viewport={'width': w, 'height': 900}); await pg.goto('http://localhost:8772' + url); await pg.wait_for_timeout(350)
            await pg.evaluate("document.querySelectorAll('.it-toggle').forEach(b => b.click())"); await pg.wait_for_timeout(150)
            if w == 390 and 'imperial' in url:
                await pg.evaluate("window.scrollTo(0, document.getElementById('route').offsetTop + 200)"); await pg.wait_for_timeout(500)
            out += await pg.evaluate(JS); await pg.close()
        bad = [x for x in out if x['r'] < x['need']]
        print(len(out), 'samples;', len(bad), 'below threshold'); [print(x) for x in bad[:10]]
        json.dump(out, open('/home/claude/t9/contrast9' + ('-promoted' if PX == '' else '') + '.json', 'w'))
        await b.close()
asyncio.run(main())
