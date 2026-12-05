#!/usr/bin/env python3
"""Build the review preview of the next design iteration into site/preview/ (noindex, not in the sitemap or navigation).

Sources: src/ overlaid with next/ (only the files that change: canvas pages, stylesheet, translations, components).
The default site in site/ is built from src/ alone and is never touched by this script, apart from adding site/preview/.
The component showcase (next/showcase/index.html) is published at /preview/design-system/.
Task 03: when next/content exists, the canvas pages are rendered from the content records first; the fixture dataset
(fixtures/content, fictional) is built the same way into site/preview/fixtures/ with a demonstration banner.

Usage (after tools/build.py and tools/prerender.py):  python3 tools/build_preview.py"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = '/preview'
TMP_SRC, TMP_OUT = Path('/tmp/hg-preview-src'), Path('/tmp/hg-preview-site')
_LOC = json.loads(((ROOT / 'next' / 'content' / 'locales.json') if (ROOT / 'next' / 'content' / 'locales.json').exists()
                   else (ROOT / 'src' / 'content' / 'locales.json')).read_text(encoding='utf-8'))
PREFIXES = {c['prefix'].strip('/'): l for l, c in _LOC['locales'].items() if c.get('prefix')}   # 'de' -> 'de'
ROOTS = r'(?:tours|cities' + ''.join('|' + re.escape(x) for x in PREFIXES) + r'|help|stories|assets|how-it-works|about|press|partners|contact|privacy|terms|imprint|get-app|design-system)\b'

FIXTURES = ROOT / 'fixtures' / 'content'
HANDOFF = ROOT / 'fixtures' / 'handoff'     # Task 09: proposed app-handoff demonstration (tour page only)
BANNER = {'en': 'Demonstration data · fictional catalogue for structural tests · not part of the Hermit Guide website',
          'de': 'Demonstrationsdaten · fiktiver Katalog für Strukturtests · nicht Teil der Hermit-Guide-Website'}


def build_variant(base, tmp_src, tmp_out, content=None):
    """Build src/ overlaid with next/ into tmp_out, with every path below `base`. content: another content directory
    (the fixture dataset) used instead of next/content, which then only supplies the shared configuration."""
    for d in (tmp_src, tmp_out):
        shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(ROOT / 'src', tmp_src)
    if (ROOT / 'next').exists():
        shutil.copytree(ROOT / 'next', tmp_src, dirs_exist_ok=True)
    if (tmp_src / 'content').exists():   # Task 03: canvas pages are rendered from the content records and templates
        if content and (Path(content) / 'media/audio').is_dir():     # Task 09: a dataset's own audio samples
            shutil.copytree(Path(content) / 'media/audio', tmp_src / 'content/media/audio', dirs_exist_ok=True)
        cmd = [sys.executable, str(ROOT / 'tools/content/generate.py'), 'generate', '--templates', str(tmp_src / 'templates'), '--out', str(tmp_src)]
        if content:
            cmd += ['--content', str(content), '--base', str(tmp_src / 'content')]
        else:
            cmd += ['--content', str(tmp_src / 'content')]
        subprocess.run(cmd, check=True)
    env = dict(os.environ, HG_SRC=str(tmp_src), HG_OUT=str(tmp_out))
    subprocess.run([sys.executable, str(ROOT / 'tools/build.py')], env=env, check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/prerender.py')], env=env, check=True)
    if not content:
        subprocess.run([sys.executable, str(ROOT / 'tools/build_showcase.py'), str(tmp_out)], check=True)
    if content:   # keep the fixture sitemap as evidence, with the review paths, under a name no crawler looks for
        sm = (tmp_out / 'sitemap.xml').read_text(encoding='utf-8')
        sm = re.sub(r'<loc>https?://[^/<]+', f'<loc>{base}', sm)
        (tmp_out / 'fixture-sitemap.xml').write_text(sm, encoding='utf-8')
    for f in ('sitemap.xml', 'robots.txt', '_headers', '_redirects'):
        (tmp_out / f).unlink(missing_ok=True)
    for f in tmp_out.rglob('*'):
        if f.suffix == '.html':
            s = f.read_text(encoding='utf-8')
            s = re.sub(r'\b(href|src|action)="/(?!/)', rf'\1="{base}/', s)
            if 'name="robots"' not in s:
                s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
            if content:
                first = f.relative_to(tmp_out).parts[0]
                lang = PREFIXES.get(first, _LOC.get('default', 'en'))
                if Path(content) != HANDOFF:      # the handoff page carries its own demonstration note (content/ui.json)
                    s = s.replace('<body>', f'<body>\n<div class="wrap" data-fixture-banner style="padding-top:10px"><span class="ph">{BANNER.get(lang, BANNER["en"])}</span></div>', 1)
                if Path(content) == HANDOFF:      # only the tour page exists here: other site links go to the reviewed preview
                    s = re.sub(rf'\b(href)="{re.escape(base)}/(?!assets/|tours/vienna-imperial-city-90/|de/tours/vienna-imperial-city-90/)', r'\1="/preview/', s)
            f.write_text(s, encoding='utf-8')
        elif f.suffix == '.css':
            s = f.read_text(encoding='utf-8')
            f.write_text(re.sub(r'url\(/(?!/)', f'url({base}/', s), encoding='utf-8')
        elif f.suffix == '.js' and 'pages' in f.parts:
            s = f.read_text(encoding='utf-8')
            f.write_text(re.sub(r"""(['"])/(?=""" + ROOTS + ')', rf'\1{base}/', s), encoding='utf-8')


def main():
    dest = ROOT / 'site' / BASE.strip('/')
    shutil.rmtree(dest, ignore_errors=True)
    if (ROOT / 'next').exists():   # a review of changed sources (same layout as src/) at /preview/
        build_variant(BASE, TMP_SRC, TMP_OUT)
        shutil.copytree(TMP_OUT, dest)
        print('preview built:', dest)
    else:
        print('no review preview: next/ does not exist')
    content = ROOT / ('next' if (ROOT / 'next' / 'content').exists() else 'src') / 'content'
    if FIXTURES.exists() and content.exists():   # the fictional catalogue, always built separately below /preview/
        build_variant(BASE + '/fixtures', Path('/tmp/hg-fixture-src'), Path('/tmp/hg-fixture-site'), FIXTURES)
        shutil.copytree(Path('/tmp/hg-fixture-site'), dest / 'fixtures')
        print('fixture catalogue built:', dest / 'fixtures')
    if HANDOFF.exists() and content.exists():
        build_variant(BASE + '/handoff', Path('/tmp/hg-handoff-src'), Path('/tmp/hg-handoff-site'), HANDOFF)
        shutil.copytree(Path('/tmp/hg-handoff-site'), dest / 'handoff')
        print('handoff demonstration built:', dest / 'handoff')


if __name__ == '__main__':
    main()
