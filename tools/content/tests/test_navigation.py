#!/usr/bin/env python3
"""Task 04: the shared header, menu, breadcrumbs and footer work for any catalogue, from configuration alone.

  python3 tools/content/tests/test_navigation.py

A. Real catalogue: every page has the shared header and footer; aria-current="page" only on links to the page itself;
   tour and destination pages mark their section visually; breadcrumbs Home → section → page; German labels.
B. Fixture catalogue (8 destinations, archived and draft tours): new records get breadcrumbs and active states
   automatically; the menu does not grow with the number of destinations; archived tours have no page and no link.
C. Catalogues with no available tour and with upcoming tours only: navigation is unchanged (no empty links).
D. Featured footer items from configuration: 0, 1 and many.
E. Templates that do not use the navigation directives, with no navigation.json, still render (navigation is optional).
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate                         # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX = ROOT / 'fixtures/content'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))


def build(content, base=None, templates=TEMPLATES):
    out = Path(tempfile.mkdtemp())
    cat = generate.generate(content, templates, out, quiet=True, base=base)
    assert cat, 'generation failed'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8')
             for p in (out / 'canvas').rglob('*.dc.html')}
    reg = json.loads((out / 'canvas/pages.json').read_text(encoding='utf-8'))
    shutil.rmtree(out)
    return cat[0], pages, reg


def scenario(mutate, content=CONTENT, base=None, nav=None, templates=TEMPLATES):
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(content, tmp / 'c')
    mutate(tmp / 'c')
    if nav is not None:
        (tmp / 'c/navigation.json').write_text(json.dumps(nav, ensure_ascii=False), encoding='utf-8')
    try:
        return build(tmp / 'c', base, templates)
    finally:
        shutil.rmtree(tmp)


def header_nav(h):
    return re.search(r'<nav class="nav"[^>]*>(.*?)</nav>', h).group(1)


def crumbs(h):
    m = re.search(r'<nav class="crumbs[^>]*data-hg-crumbs><ol>(.*?)</ol></nav>', h)
    return re.findall(r'<li>(?:<a href="([^"]*)">|<span aria-current="page">)(.*?)</(?:a|span)></li>', m.group(1)) if m else None


def currents(h):
    """Links with aria-current="page" (the menu is inside sc-if, rendered in the canvas too)."""
    return re.findall(r'<a href="([^"]*)"[^>]*aria-current="page"', h) + re.findall(r'<a [^>]*href="([^"]*)"[^>]*aria-current="page"', h)


def common(tag, P, reg):
    nav = json.loads((CONTENT / 'navigation.json').read_text(encoding='utf-8'))
    for name, h in P.items():
        page = name.split('/')[-1]
        loc = 'de' if name.startswith('de/') else 'en'
        kind = reg['pages'][page]['kind']
        check(f'{tag} {name}: one header, one footer, skip link, menu script', h.count('data-hg-nav') == 2 and 'class="skip" href="#top"' in h
              and 'HG_NAV.init(this)' in h and '...HG_NAV.vals(this)' in h and 'const HG_NAV' in h)
        cur = set(currents(h))
        check(f'{tag} {name}: aria-current="page" only on links to this page', cur <= {f'{page}.dc.html'}, str(cur))
        hn = header_nav(h)
        check(f'{tag} {name}: five primary items, no per-destination items', hn.count('<a ') == len(nav['primary']) == 5 and 'PM-City-' not in hn)
        if kind in ('tour', 'destination'):
            sec = 'PM-Tours' if kind == 'tour' else 'PM-Cities'
            check(f'{tag} {name}: section {sec} marked visually, not as current', f'<a href="{sec}.dc.html" class="is-section">' in hn and 'aria-current' not in hn)
            c = crumbs(h)
            check(f'{tag} {name}: breadcrumb Home → section → page', c and len(c) == 3 and c[0][0] == 'PM-Home.dc.html' and c[1][0] == f'{sec}.dc.html' and c[2][0] == '',
                  str(c))
            label = {'tour': {'en': 'Tours', 'de': 'Touren'}, 'destination': {'en': 'Destinations', 'de': 'Reiseziele'}}[kind][loc]
            check(f'{tag} {name}: localized section label', c and c[1][1] == label, str(c and c[1]))
        check(f'{tag} {name}: no unresolved directives', '[[hg:' not in h)


# ---------------------------------------------------------------------------------------------------- A. real catalogue
cat, P, reg = build(CONTENT)
common('A', P, reg)
check('A: German labels in the header', all(x in header_nav(P['de/PM-Home']) for x in ('Touren', 'Reiseziele', 'So funktioniert’s', 'Geschichten', 'Hilfe'))
      and 'App herunterladen' in P['de/PM-Home'])
check('A: English labels in the header', all(x in header_nav(P['PM-Home']) for x in ('Tours', 'Destinations', 'How it works', 'Stories', 'Help')))
check('A: static page breadcrumb Home → page', crumbs(P['PM-Contact']) == [('PM-Home.dc.html', 'Home'), ('', 'Contact')], str(crumbs(P['PM-Contact'])))
check('A: Home and Help have no breadcrumb', crumbs(P['PM-Home']) is None and crumbs(P['PM-FAQ']) is None)
check('A: tour links to its destination', 'class="crumbs-ctx mono" href="PM-City-Vienna.dc.html">Explore Vienna' in P['PM-Tour-Imperial-Vienna']
      and '>Wien entdecken<' in P['de/PM-Tour-Imperial-Vienna'])
check('A: footer download block only where no get-app band', all(('class="ft3-dl"' in h) != ('id="get-app"' in h) for h in P.values()))
check('A: no "made in Vienna" in the footer', not any(re.search(r'made in Vienna|gemacht in Wien', h[h.find('<footer'):]) for h in P.values()))
check('A: kostenlos wording', 'Die ersten 2 Stationen kostenlos' in P['de/PM-Tour-Imperial-Vienna'] and 'gratis' not in P['de/PM-GetApp'].lower())

# ----------------------------------------------------------------------------------------------------- B. fixtures
cat, P, reg = build(FIX, base=CONTENT)
common('B', P, reg)
n_dest = sum(1 for p in reg['pages'].values() if p['kind'] == 'destination')
check(f'B: {n_dest} destination pages, menu still five items', n_dest >= 5 and all(h.count('class="ml"') + h.count('class="ml is-section"') == 5
                                                                                     for h in P.values()))
check('B: archived tour has no page and no link', 'PM-Tour-Elmbridge-Retired-Walk' not in reg['pages']
      and not any('PM-Tour-Elmbridge-Retired-Walk' in h for h in P.values()))
long_t = P.get('PM-Tour-Long-Title-Walk', '')
check('B: long tour title is the last breadcrumb', long_t and len(crumbs(long_t)[2][1]) > 40, str(crumbs(long_t)))


# ----------------------------------------------------------------------------------------- C. availability scenarios
def all_paused(c):
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text(encoding='utf-8'))
        if t.get('publication') == 'published' and t.get('availability') == 'available':
            t['availability'] = 'temporarily_unavailable'
            f.write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')


def upcoming_only(c):
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text(encoding='utf-8'))
        if t.get('publication') == 'published':
            t['availability'] = 'coming_soon'
        t.pop('redirect_to', None)      # an archived tour cannot redirect to a tour that no longer has a page
        f.write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')


for tag, fn in (('C no available tour', all_paused), ('C upcoming tours only', upcoming_only)):
    try:
        cat, P, reg = scenario(fn, FIX, CONTENT)
        common(tag, P, reg)
        check(f'{tag}: header identical to the full catalogue', header_nav(P['PM-Tours']).count('<a ') == 5)
    except (AssertionError, SystemExit) as e:
        check(f'{tag}: builds', False, str(e)[:200])

# ------------------------------------------------------------------------------------------------ D. featured items
nav = json.loads((CONTENT / 'navigation.json').read_text(encoding='utf-8'))


def featured(ids):
    def m(c):
        pl = json.loads((c / 'placements.json').read_text(encoding='utf-8'))
        pl['footer.tours'] = {'kind': 'tour', 'ids': ids}
        (c / 'placements.json').write_text(json.dumps(pl, ensure_ascii=False), encoding='utf-8')
    return m


cfg = json.loads(json.dumps(nav))
cfg['footer']['featured'] = {'placement': 'footer.tours', 'group': 'explore'}
for ids in ([], ['harbour-lights'], ['harbour-lights', 'kiyora-gardens', 'river-snow', 'aubrelle-coming']):
    cat, P, reg = scenario(featured(ids), FIX, CONTENT, nav=cfg)
    ft = P['PM-Home'][P['PM-Home'].find('<footer'):]
    explore = re.search(r'<h2 class="ft4-gh">Explore</h2><ul class="ft4-links">(.*?)</ul>', ft).group(1)
    with_page = [i for i in ids if any(f'PM-Tour-{"-".join(w.capitalize() for w in i.split("-"))}' == n for n in reg['pages'])]
    check(f'D featured {len(ids)}: footer lists the {len(with_page)} featured tour(s) with a page after the 3 fixed links',
          explore.count('<li>') == 3 + len(with_page), explore[:200])

# ------------------------------------------------------------------------- E. backward compatible (no directives used)
legacy = Path(tempfile.mkdtemp())
shutil.copytree(TEMPLATES, legacy / 't')
for f in (legacy / 't').rglob('*.dc.html'):                 # a template set written before the shared navigation
    t = f.read_text(encoding='utf-8')
    t = (t.replace('[[hg:header]]', '<header class="hdr"><a href="PM-Home.dc.html">Home</a></header>').replace('[[hg:crumbs]]', '')
          .replace('[[hg:footer]]', '<footer id="site-footer"></footer>').replace('[[hg:js:nav]]\n', '')
          .replace('    HG_NAV.init(this);\n', '').replace('      ...HG_NAV.vals(this),\n', ''))
    f.write_text(t, encoding='utf-8')
cat, P, reg = scenario(lambda c: (c / 'navigation.json').unlink(), templates=legacy / 't')
shutil.rmtree(legacy)
check('E: templates without the navigation directives, content without navigation.json: renders, no shared markers',
      P and not any('data-hg-nav' in h or 'data-hg-crumbs' in h or '[[hg:' in h for h in P.values()))

ok = sum(1 for _, o, _ in res if o)
for name, o, d in res:
    if not o:
        print('FAIL', name, d)
print(f'{ok}/{len(res)} navigation checks passed')
sys.exit(0 if ok == len(res) else 1)
