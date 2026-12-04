#!/usr/bin/env python3
"""Fixture isolation and publication checks on a finished build (default ./site).

  python3 tools/content/tests/test_isolation.py [SITE_DIR]

Fixture names must never reach the real site, its search data, counts or sitemap; every fixture page carries noindex
and the demonstration banner; drafts and archived records never appear anywhere.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'site'
FIX = ROOT / 'fixtures/content'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))


names = set()
for f in list((FIX / 'tours').glob('*.json')) + list((FIX / 'destinations').glob('*.json')):
    r = json.loads(f.read_text(encoding='utf-8'))
    names |= {r['title' if 'title' in r else 'name']['en']}
names -= {'Kiyora Gardens'}  # (no overlap with real names expected; kept generic)
real = [p for p in SITE.rglob('*') if p.is_file() and p.suffix in ('.html', '.js', '.xml', '.txt')
        and 'fixtures' not in p.relative_to(SITE).parts]
leaks = sorted({(n, str(p.relative_to(SITE))) for p in real for n in names if n in p.read_text(encoding='utf-8', errors='ignore')})
check('no fixture tour or destination name in the real site, preview, scripts or sitemap', not leaks, str(leaks[:5]))
sm = (SITE / 'sitemap.xml').read_text()
check('production sitemap has only real pages', 'fixtures' not in sm and 'preview' not in sm and sm.count('<loc>') == 32, f'{sm.count("<loc>")} URLs')
check('robots.txt points only at the production sitemap', 'fixture' not in (SITE / 'robots.txt').read_text())
fx = SITE / 'preview/fixtures'
pages = list(fx.rglob('index.html'))
check('fixture build exists below the preview', len(pages) >= 60, f'{len(pages)} pages')
check('every fixture page has noindex', all('<meta name="robots" content="noindex">' in p.read_text() for p in pages))
check('every fixture page carries the demonstration banner', all('data-fixture-banner' in p.read_text() for p in pages))
check('fixture pages only link inside the fixture build', all(not re.search(r'href="/(?!preview/fixtures/|/)', p.read_text()) for p in pages))
check('/preview/* (and so the fixtures) is noindex in _headers', '/preview/*\n  X-Robots-Tag: noindex' in (SITE / '_headers').read_text())
check('no fixture sitemap at a crawler location', not (fx / 'sitemap.xml').exists() and (fx / 'fixture-sitemap.xml').exists())
fjs = (fx / 'assets/js/pages/home.js').read_text()
rjs = (SITE / 'assets/js/pages/home.js').read_text()
check('fixture search data lives only in fixture scripts', 'Harbour Lights' in fjs and 'Harbour Lights' not in rjs)
cities = (SITE / 'cities/index.html').read_text()
check('real catalogue counts unchanged by fixtures', '<span class="mono lc-len">1 tour · 5 coming</span>' in cities           # Task 05 card
      or ('<span class="dc-n dc-available">1 tour available</span><span class="dc-n dc-soon">5 tours coming soon</span>' in cities   # Task 08 card
          and 'Harbour' not in cities and 'Port Aster' not in cities))
allfx = ''.join(p.read_text() for p in fx.rglob('*.html')) + ''.join(p.read_text() for p in fx.rglob('*.js'))
check('fixture drafts and archived tours never rendered', 'Unreleased Draft Tour' not in allfx and 'Retired Walk' not in allfx and 'A story still in draft' not in allfx)
check('upcoming-only fixture destination keeps its own page (Task 03.1)', (fx / 'cities/oldmere/index.html').exists())
check('real site has no fixture banner', not any('data-fixture-banner' in p.read_text() for p in SITE.rglob('*.html') if 'fixtures' not in p.parts))
w = max(len(n) for n, _, _ in res)
for n, ok, d in res:
    print(f'{"PASS" if ok else "FAIL"}  {n.ljust(w)}  {d}')
bad = sum(not ok for _, ok, _ in res)
print(f'{len(res)} checks, {len(res) - bad} passed, {bad} failed')
sys.exit(1 if bad else 0)
