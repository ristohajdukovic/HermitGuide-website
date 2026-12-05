#!/usr/bin/env python3
"""Task 04.1: website languages come from one file (content/locales.json), and a new language needs no change to the
navigation renderer or the build.

  python3 tools/content/tests/test_locales.py

An isolated, hypothetical third locale "xx" ("Hypothetical" / native "Hypothetica", code XX, prefix /xx) is added to a
temporary copy of the content: every localized text is cloned from English (no translation is made, nothing is
published, the repository is not touched). The copy is generated and built with the real tools; the checks read the
result: three-way language switchers in the header, menu and footer, /xx/ pages, alternates, sitemap, scripts.
"""
import copy, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate                         # noqa: E402

NEXT = ROOT / 'next'
CONTENT = (NEXT if (NEXT / 'content').exists() else ROOT / 'src') / 'content'
res = []
XX = {'name': 'Hypothetical', 'native_name': 'Hypothetica', 'code': 'XX', 'prefix': '/xx', 'og_locale': 'xx_XX', 'speech': 'xx'}


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))


def mark(v):
    """Task 11: the clone is marked ⟦…⟧ so it is not the English text: the generator now refuses a translated page that
    shows default-language text (no silent English fallback), and that is the point of the gate."""
    if isinstance(v, str):
        return '⟦' + v + '⟧' if v.strip() else v
    if isinstance(v, dict):
        return {k: mark(x) for k, x in v.items()}
    if isinstance(v, list):
        return [mark(x) for x in v]
    return v


def clone_xx(obj):
    """Every localized value {en, de, ...} gets an "xx" copy of its English text."""
    if isinstance(obj, dict):
        for v in obj.values():
            clone_xx(v)
        if 'en' in obj and 'de' in obj and 'xx' not in obj:
            obj['xx'] = mark(copy.deepcopy(obj['en']))
    elif isinstance(obj, list):
        for v in obj:
            clone_xx(v)


tmp = Path(tempfile.mkdtemp())
try:
    src = tmp / 'src'
    shutil.copytree(ROOT / 'src', src)
    if NEXT.exists():
        shutil.copytree(NEXT, src, dirs_exist_ok=True)
    c = src / 'content'
    for f in c.rglob('*.json'):
        data = json.loads(f.read_text(encoding='utf-8'))
        if f.name == 'locales.json':
            data['order'].append('xx')
            data['locales']['xx'] = {**copy.deepcopy(data['locales']['en']), **XX}
        elif f.name == 'languages.json':         # narration languages: only their names are localized
            for v in data.values():
                clone_xx(v)
        else:
            clone_xx(data)
        f.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')

    cat = generate.generate(c, src / 'templates', src, quiet=True)
    check('xx: content with a third locale validates and generates', bool(cat))
    canvas = src / 'canvas'
    check('xx: canvas pages generated for xx', (canvas / 'xx/PM-Home.dc.html').exists() and (canvas / 'de/PM-Home.dc.html').exists())
    home = (canvas / 'xx/PM-Home.dc.html').read_text(encoding='utf-8')
    sws = re.findall(r'<div class="lang-sw[^"]*" role="group" aria-label="[^"]*" data-ls="(\w+)">(.*?)</div>', home)
    check('xx: header, menu and footer switchers list three languages in locales.json order',
          [k for k, _ in sws] == ['hdr', 'menu', 'ft'] and all(re.findall(r'hreflang="(\w+)"', h) == ['en', 'de', 'xx'] for _, h in sws), str(sws)[:300])
    check('xx: the xx page marks xx as current', all('hreflang="xx" aria-label="Hypothetica" aria-current="true">XX<' in h or 'hreflang="xx" aria-current="true">Hypothetica<' in h for _, h in sws))

    out = tmp / 'site'
    env = dict(os.environ, HG_SRC=str(src), HG_OUT=str(out))
    r = subprocess.run([sys.executable, str(ROOT / 'tools/build.py')], env=env, capture_output=True, text=True)
    check('xx: tools/build.py builds the three-language site', r.returncode == 0, (r.stderr or r.stdout)[-300:])
    if r.returncode == 0:
        page = (out / 'xx/tours/imperial-vienna/index.html').read_text(encoding='utf-8')
        de = (out / 'de/tours/imperial-vienna/index.html').read_text(encoding='utf-8')
        check('xx: /xx/ pages exist with lang="xx" and og:locale from locales.json', '<html lang="xx">' in page and 'content="xx_XX"' in page)
        hdr = re.search(r'data-ls="hdr">(.*?)</div>', page).group(1)
        check('xx: header links to the same page in every language', re.findall(r'href="([^"]+)"', hdr) == ['/tours/imperial-vienna/', '/de/tours/imperial-vienna/', '/xx/tours/imperial-vienna/'], hdr)
        check('xx: German page also offers xx', '/xx/tours/imperial-vienna/' in re.search(r'data-ls="ft">(.*?)</div>', de).group(1))
        check('xx: hreflang alternates include xx', 'hreflang="xx" href="' in page and 'hreflang="x-default"' in page)
        check('xx: sitemap lists xx pages', '/xx/tours/imperial-vienna/</loc>' in (out / 'sitemap.xml').read_text())
        check('xx: page script per language', (out / 'assets/js/pages/tour-imperial-vienna.xx.js').exists())
        check('xx: xx 404 links each language home', re.findall(r'data-ls="hdr">(.*?)</div>', (out / 'xx/404.html').read_text())[0].count('href="/') == 3
              and 'href="/xx/"' in (out / 'xx/404.html').read_text())
        check('xx: German output unchanged in kind (Touren, App herunterladen)', '>Touren<' in de and 'App herunterladen' in de)
finally:
    shutil.rmtree(tmp)

# no language lists in the shared navigation code: names, codes and prefixes come from locales.json only
for f in ('tools/content/render.py', 'tools/build.py'):
    code = (ROOT / f).read_text(encoding='utf-8')
    check(f'{f}: no hard-coded language names or prefixes', not re.search(r"""['"](Deutsch|English|/de)['"]|LANG_NAMES|\{'en': ''""", code))

ok = sum(1 for _, o, _ in res if o)
for name, o, d in res:
    if not o:
        print('FAIL', name, d)
print(f'{ok}/{len(res)} locale checks passed')
sys.exit(0 if ok == len(res) else 1)
