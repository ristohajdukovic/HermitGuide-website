#!/usr/bin/env python3
"""Targeted visual regression for the pages the computed-style diff skips (catalogue and tour pages, whose DOM changed on purpose).

  python3 tools/design-system/task03/visual_targets.py BASE_BEFORE BASE_AFTER OUT_DIR

For each page × language × width × font setting it compares, before vs after: main content alignment, card grid
geometry, heading hierarchy, product metadata, route rendering, filter controls and CTA alignment; and saves both
screenshots. Prints one line per difference and a summary.
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

A, B, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
PAGES = sys.argv[4].split(',') if len(sys.argv) > 4 else ['/tours/', '/tours/imperial-vienna/']
WIDTHS = [1440, 768, 390]
PROBE = r"""() => {
  const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top + scrollY), Math.round(r.width), Math.round(r.height)]; };
  const all = (s) => [...document.querySelectorAll(s)].filter(e => e.getBoundingClientRect().width > 0);
  const main = document.querySelector('main');
  return {
    alignment: all('main .wrap').slice(0, 6).map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; }),
    headings: all('main h1, main h2, main h3').map(h => h.tagName + ' ' + h.textContent.trim().replace(/\s+/g, ' ').slice(0, 40)),
    grid: all('.tl-grid > li:not(.is-off), .tour-grid > article, .inc > li').map(R),
    metadata: all('.tc-facts').map(d => [...d.querySelectorAll('div')].map(x => x.textContent.trim().replace(/\s+/g, ' '))),
    route: all('.rt li').map(li => li.className + ':' + li.textContent.trim().replace(/\s+/g, ' ').slice(0, 30)),
    route_geo: all('.rt-col').map(R),
    filters: all('#filters .fo').map(e => e.textContent.trim().replace(/\s+/g, ' ')),
    filter_geo: all('#filters .fo').slice(0, 30).map(R),
    cta: all('.hero-buy, .hero-buy .btn, .tc-foot .btn, .lc-foot').slice(0, 12).map(R),
    price: all('.price').map(p => p.textContent.trim().replace(/\s+/g, ' ')),
  };
}"""
diffs, checks = [], 0
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for lang in ('', '/de'):
        for path in PAGES:
            for font in ('', '?font=one'):
                for w in WIDTHS:
                    pg.set_viewport_size({'width': w, 'height': 900})
                    res = {}
                    for tag, base in (('before', A), ('after', B)):
                        pg.goto(f'{base}{lang}{path}{font}', wait_until='networkidle')
                        pg.evaluate("document.querySelectorAll('#filters details').forEach(d => d.open = true)")
                        pg.wait_for_timeout(250)
                        res[tag] = pg.evaluate(PROBE)
                        name = f'{(lang + path).strip("/").replace("/", "_") or "home"}{"_one" if font else ""}_{w}_{tag}.png'
                        pg.screenshot(path=str(OUT / name), full_page=True)
                    for k in res['before']:
                        checks += 1
                        if res['before'][k] != res['after'][k]:
                            diffs.append((f'{lang}{path}{font}@{w}', k, res['before'][k], res['after'][k]))
    b.close()
for where, k, x, y in diffs:
    print(f'DIFF {where} {k}:\n   before {json.dumps(x, ensure_ascii=False)[:300]}\n   after  {json.dumps(y, ensure_ascii=False)[:300]}')
print(f'{checks} comparisons ({len(PAGES)} pages × 2 languages × 2 font settings × {len(WIDTHS)} widths × 10 aspects), {len(diffs)} differences')
