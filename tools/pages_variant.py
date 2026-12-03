#!/usr/bin/env python3
"""Make a copy of ./site that works from a sub-folder (GitHub Pages project site),
e.g. https://ristohajdukovic.github.io/HermitGuide-website/ . Used by .github/workflows/pages.yml.

Usage: python3 tools/pages_variant.py /HermitGuide-website _gh
The copy is a review preview: every page gets noindex, so it never competes with hermitguide.com."""
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_LOC = json.loads((ROOT / 'src/content/locales.json').read_text(encoding='utf-8'))
LOCALE_ROOTS = ''.join('|' + re.escape(c['prefix'].strip('/')) for c in _LOC['locales'].values() if c.get('prefix'))   # e.g. de
base = '/' + sys.argv[1].strip('/') if len(sys.argv) > 1 and sys.argv[1].strip('/') else ''
out = ROOT / (sys.argv[2] if len(sys.argv) > 2 else '_gh')
if out.exists():
    shutil.rmtree(out)
shutil.copytree(ROOT / 'site', out, ignore=shutil.ignore_patterns('_headers', '_redirects'))

for f in out.rglob('*'):
    if f.suffix == '.html':
        s = f.read_text(encoding='utf-8')
        s = re.sub(r'\b(href|src|action)="/(?!/)', rf'\1="{base}/', s)
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1) if 'name="robots"' not in s else s
        f.write_text(s, encoding='utf-8')
    elif f.suffix == '.css':
        s = f.read_text(encoding='utf-8')
        f.write_text(re.sub(r'url\(/(?!/)', f'url({base}/', s), encoding='utf-8')
    elif f.suffix == '.js' and 'pages' in f.parts:   # links written by page scripts (search results, city board)
        s = f.read_text(encoding='utf-8')
        f.write_text(re.sub(r"""(['"])/(?=(?:preview/)?(?:tours|cities""" + LOCALE_ROOTS + r"""|help|stories|assets|how-it-works|about|press|partners|contact|privacy|terms|imprint|get-app|design-system|preview)\b)""", rf'\1{base}/', s), encoding='utf-8')
    elif f.suffix == '.js' and f.parent.name == 'pages':
        s = f.read_text(encoding='utf-8')
        f.write_text(re.sub(r"'(/(?:[a-z][^'\s]*)?)'", lambda m: f"'{base}{m.group(1)}'", s), encoding='utf-8')
# GitHub Pages has no _redirects: make /app a tiny redirect page
(out / 'app').mkdir(exist_ok=True)
(out / 'app/index.html').write_text(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
                                    f'<meta http-equiv="refresh" content="0; url={base}/#get-app"><a href="{base}/#get-app">Hermit Guide app</a>\n')
print(f'GitHub Pages copy in {out} (base path: {base or "/"})')
