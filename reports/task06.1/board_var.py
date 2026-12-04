"""Departure board across inventories (variants v0/v2/v5/v20 + real + fixtures), EN/DE, widths 320–1440, reduced motion,
JavaScript off. Writes screenshots and a JSON of findings."""
import json, sys
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]
SITES = {'v0': 'http://localhost:8774/v0', 'real (1)': 'http://localhost:8772/preview', 'v2': 'http://localhost:8774/v2',
         'fixtures (4)': 'http://localhost:8772/preview/fixtures', 'v5': 'http://localhost:8774/v5', 'v20': 'http://localhost:8774/v20'}
res = []
def check(n, ok, d=''):
    res.append({'name': n, 'ok': bool(ok), 'detail': d if not ok else ''}); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f'  {str(d)[:260]}'), flush=True)
INFO = """() => { const b = document.querySelector('.depb'); if (!b) return null;
  const vis = (e) => { const r = e.getBoundingClientRect(); return getComputedStyle(e).display !== 'none' && r.height > 0; };
  const lives = [...b.querySelectorAll('a.depb-e.live')].filter(vis).map(a => ({ label: a.getAttribute('aria-label'), href: a.getAttribute('href'), h: Math.round(a.getBoundingClientRect().height), long: a.classList.contains('depb-long'),
       rows: a.classList.contains('depb-long') ? null : new Set([...a.querySelectorAll('.depb-name .sf')].map(t => Math.round(t.getBoundingClientRect().top))).size,
       txt: (a.querySelector('.depb-name-txt') || {}).textContent || null }));
  const all = [...b.querySelectorAll('a.depb-all')].filter(vis).map(a => ({ label: a.getAttribute('aria-label'), href: a.getAttribute('href'), h: Math.round(a.getBoundingClientRect().height) }));
  const soon = [...b.querySelectorAll('a.depb-e.next')].map(a => ({ label: a.getAttribute('aria-label'), text: a.innerText.replace(/\\s+/g, ' '), h: Math.round(a.getBoundingClientRect().height) }));
  const over = [...b.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || r.left < -1); }).length;
  return { lives, all, soon, boardH: Math.round(b.getBoundingClientRect().height), over, sw: document.documentElement.scrollWidth <= innerWidth }; }"""
with sync_playwright() as p:
    br = p.chromium.launch()
    for name, base in SITES.items():
        for lang in ('', '/de'):
            for w, h in ((1440, 900), (1180, 800), (768, 1024), (390, 844), (320, 640)):
                pg = br.new_page(viewport={'width': w, 'height': h}); pg.goto(base + lang + '/', wait_until='networkidle')
                if pg.query_selector('.depb'):
                    pg.evaluate("document.querySelector('.depb').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(1600)
                i = pg.evaluate(INFO)
                tag = f'{name}{lang} {w}'
                if w in (1440, 390) and i:
                    pg.locator('.depb').screenshot(path=f'{OUT}/board_{name.split()[0]}{lang.replace("/", "_")}_{w}.png')
                if name == 'v0':
                    check(f'{tag}: no live entries, no All destinations link; the coming-soon link remains', i and not i['lives'] and not i['all'] and i['soon'], i)
                    pg.close(); continue
                n_avail = {'real (1)': 1, 'v2': 2, 'fixtures (4)': 5, 'v5': 5, 'v20': 20}[name]
                cap = 4 if w > 720 else 2
                want = min(cap, n_avail if name != 'fixtures (4)' else 4)
                check(f'{tag}: {want} live entries shown (desktop ≤4, phone ≤2)', len(i['lives']) == want, [x['label'] for x in i['lives']])
                need_all = n_avail > len(i['lives'])
                check(f'{tag}: All destinations link {"shown" if need_all else "not needed"}', bool(i['all']) == need_all and all(a['href'].rstrip('/').endswith('cities') and a['h'] >= 44 for a in i['all']), i['all'])
                check(f'{tag}: no tile name over 3 rows; long names in one compact line; links ≥44 px', all((x['long'] or (x['rows'] or 0) <= 3) and x['h'] >= 44 for x in i['lives']), [(x['label'][:30], x['rows'], x['long']) for x in i['lives']])
                check(f'{tag}: no horizontal overflow', i['sw'] and i['over'] == 0, i['over'])
                if name == 'v20':
                    check(f'{tag}: upcoming list capped with "+N more", full list in the link label', ('more' in i['soon'][0]['text'].lower() or 'weitere' in i['soon'][0]['text'].lower()) and i['soon'][0]['label'].count(',') >= 9, i['soon'][0])
                pg.close()
    # reduced motion and JS off on the largest variant
    for base, name in (('http://localhost:8774/v20', 'v20'), ('http://localhost:8772/preview/fixtures', 'fixtures')):
        ctx = br.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce'); pg = ctx.new_page(); pg.goto(base + '/', wait_until='networkidle')
        pg.evaluate("document.querySelector('.depb').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(800)
        check(f'{name} reduced motion: no flap animation', pg.evaluate("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf')).length") == 0)
        ctx.close()
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, java_script_enabled=False); pg = ctx.new_page(); pg.goto(base + '/', wait_until='load')
        i = pg.evaluate(INFO)
        check(f'{name} JS off (390): two live links, All destinations, coming soon, readable names', len(i['lives']) == 2 and i['all'] and i['soon'] and all(x['label'] for x in i['lives']), i)
        ctx.close()
    br.close()
json.dump(res, open(f'{OUT}/board_var.json', 'w'), indent=1)
print(sum(r['ok'] for r in res), '/', len(res))
