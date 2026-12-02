#!/usr/bin/env python3
"""Build the review preview of the next design iteration into site/preview/ (noindex, not in the sitemap or navigation).

Sources: src/ overlaid with next/ (only the files that change: canvas pages, stylesheet, translations, components).
The default site in site/ is built from src/ alone and is never touched by this script, apart from adding site/preview/.
The component showcase (next/showcase/index.html) is published at /preview/design-system/.

Usage (after tools/build.py and tools/prerender.py):  python3 tools/build_preview.py"""
import os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = '/preview'
TMP_SRC, TMP_OUT = Path('/tmp/hg-preview-src'), Path('/tmp/hg-preview-site')
ROOTS = r'(?:tours|cities|de|help|stories|assets|how-it-works|about|press|partners|contact|privacy|terms|imprint|get-app|design-system)\b'

def main():
    if not (ROOT / 'next').exists():
        print('no review preview: next/ does not exist (nothing to build)'); return
    for d in (TMP_SRC, TMP_OUT):
        shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(ROOT / 'src', TMP_SRC)
    shutil.copytree(ROOT / 'next', TMP_SRC, dirs_exist_ok=True)
    env = dict(os.environ, HG_SRC=str(TMP_SRC), HG_OUT=str(TMP_OUT))
    subprocess.run([sys.executable, str(ROOT / 'tools/build.py')], env=env, check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/prerender.py')], env=env, check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/build_showcase.py'), str(TMP_OUT)], check=True)
    for f in ('sitemap.xml', 'robots.txt', '_headers', '_redirects'):
        (TMP_OUT / f).unlink(missing_ok=True)
    for f in TMP_OUT.rglob('*'):
        if f.suffix == '.html':
            s = f.read_text(encoding='utf-8')
            s = re.sub(r'\b(href|src|action)="/(?!/)', rf'\1="{BASE}/', s)
            if 'name="robots"' not in s:
                s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
            f.write_text(s, encoding='utf-8')
        elif f.suffix == '.css':
            s = f.read_text(encoding='utf-8')
            f.write_text(re.sub(r'url\(/(?!/)', f'url({BASE}/', s), encoding='utf-8')
        elif f.suffix == '.js' and 'pages' in f.parts:
            s = f.read_text(encoding='utf-8')
            f.write_text(re.sub(r"""(['"])/(?=""" + ROOTS + ')', rf'\1{BASE}/', s), encoding='utf-8')
    dest = ROOT / 'site' / BASE.strip('/')
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(TMP_OUT, dest)
    print('preview built:', dest)

if __name__ == '__main__':
    main()
