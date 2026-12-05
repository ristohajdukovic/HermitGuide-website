#!/usr/bin/env python3
"""Section 19 proof: add, change and unpublish catalogue content with data records only, then check every output.

  python3 tools/content/tests/test_workflow.py [--keep DIR]

Works on a temporary copy of the fixture dataset; it never touches the real content. With --keep, the added records and
the three builds (before / after adding / after changes) are left in DIR for inspection.
"""
import json, re, shutil, subprocess, sys, tempfile
import catalogue_engine
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate  # noqa: E402

PROD = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX = ROOT / 'fixtures/content'
# Task 11: glossary wording ("available now" for the destination lead, "Audio-Spaziergang" for the German category).
# The checks below still assert the same behaviour (the count sentence names two tours; the German title comes from
# the record and the category term); only the expected words follow the content's wording.
T11 = (PROD / 'copy').is_dir()
results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))


def L(en, de):
    return {'en': en, 'de': de}


def build(content, work):
    """Generate the canvas pages and run the real site build (tools/build.py) on them; return the site directory."""
    src = work / 'src'
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(ROOT / 'src', src)
    if (ROOT / 'next').exists():                     # the review overlay, exactly as tools/build_preview.py applies it
        shutil.copytree(ROOT / 'next', src, dirs_exist_ok=True)
    ok = generate.generate(content, TEMPLATES, src, quiet=True, base=PROD)
    assert ok, 'generation failed'
    site = work / 'site'
    subprocess.run([sys.executable, str(ROOT / 'tools/build.py')], env={'HG_SRC': str(src), 'HG_OUT': str(site), 'PATH': '/usr/bin:/bin'},
                   check=True, capture_output=True)
    return src, site


def page(src, name, loc='en'):
    p = src / 'canvas' / (f'{name}.dc.html' if loc == 'en' else f'{loc}/{name}.dc.html')
    return p.read_text(encoding='utf-8') if p.exists() else None


def index(src, name, const, loc='en'):
    s = page(src, name, loc)
    if const == 'TOUR_F' and catalogue_engine.has_engine(s):   # Task 07: the catalogue rows are HG_CATDATA
        return [{**t, 'name': t['title'], 'la': t['langs'], 'live': t['av'] == 'available'} for t in catalogue_engine.data(s)['tours']]
    m = re.search(r'const %s = (.*?);\n' % const, s, re.S)
    return json.loads(m.group(1))


def opt(src, label, loc='en'):
    """count shown on a filter option of the catalogue (available, coming soon)"""
    s = page(src, 'PM-Tours', loc)
    if catalogue_engine.has_engine(s):      # Task 07: counts come from the catalogue engine, not the markup
        return catalogue_engine.options(s).get(label)
    m = re.search(r'<span class="fo-l">%s</span><span class="fo-n">(\d+)</span>(?:<span class="fo-s"><b>(\d+)</b>)?' % re.escape(label), s)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


def main():
    keep = Path(sys.argv[sys.argv.index('--keep') + 1]) if '--keep' in sys.argv else None
    tmp = Path(tempfile.mkdtemp())
    content = tmp / 'content'
    shutil.copytree(FIX, content)
    css_before = (ROOT / 'src/css/site.css').read_bytes()
    tpl_before = {p: p.read_bytes() for p in TEMPLATES.rglob('*') if p.is_file()}
    src0, site0 = build(content, tmp / 'b0')

    # ------------------------------------------------------------------- 1. a new destination, two tours, a new theme
    FX = {'fixture': True}
    added = {
        'themes.json': None,
        'destinations/hoshimura.json': {**FX, 'id': 'hoshimura', 'slug': 'hoshimura', 'code': 'HOS', 'country': 'asterra', 'publication': 'published',
                                        'order': 70, 'name': L('Hoshimura', 'Hoshimura'), 'local_name': 'Hoshimura', 'card_art': 'cards/ljubljana.svg',
                                        'stamp': {'art': 'cards/ljubljana.svg', 'issued': 2027}, 'search_keywords': L('hoshimura asterra fixture', 'hoshimura asterra fixture'),
                                        'page': {'hero_title': L('Hoshimura, story by story.', 'Hoshimura, Geschichte für Geschichte.'),
                                                 'hero_lead': L('A fictional town added by the workflow test.', 'Eine fiktive Stadt, angelegt vom Workflow-Test.'),
                                                 'tours_heading': L('Pick your walk.', 'Such dir deinen Spaziergang aus.'),
                                                 'stories_heading': L('Hoshimura between the stops.', 'Hoshimura zwischen den Stationen.'),
                                                 'stories': ['the-roof-of-ten-thousand-tiles', 'a-well-with-two-names']}},
        'stops/hoshimura.json': [{**FX, 'id': f'hoshimura-{k}', 'destination': 'hoshimura', 'name': L(n, d), 'coordinates': {'status': 'unknown'},
                                  **({'street': L('Station Road', 'Bahnhofstraße')} if k == 'station' else {})}
                                 for k, n, d in (('station', 'Hoshimura Station', 'Bahnhof Hoshimura'), ('well', 'Twin Well', 'Zwillingsbrunnen'),
                                                 ('roofs', 'Tile Roofs', 'Ziegeldächer'), ('gate', 'East Gate', 'Osttor'), ('hall', 'Guild Hall', 'Gildenhalle'))],
        'stories/hoshimura.json': [{**FX, 'id': 'the-roof-of-ten-thousand-tiles', 'destination': 'hoshimura', 'publication': 'published', 'availability': 'available',
                                    'title': L('The roof of ten thousand tiles', 'Das Dach der zehntausend Ziegel')},
                                   {**FX, 'id': 'a-well-with-two-names', 'destination': 'hoshimura', 'publication': 'published', 'availability': 'available',
                                    'title': L('A well with two names', 'Ein Brunnen mit zwei Namen')}],
    }
    base_tour = json.loads((content / 'tours/kiyora-gardens.json').read_text(encoding='utf-8'))
    for tid, title, de_title, themes, price, langs in (('hoshimura-rooftops', 'Hoshimura Rooftops', 'Dächer von Hoshimura', ['architecture'], 1800, ['en', 'de']),
                                                       ('hoshimura-guilds', 'Guilds of Hoshimura', 'Gilden von Hoshimura', ['architecture', 'history'], 1400, ['en'])):
        t = json.loads(json.dumps(base_tour))
        t.update({'id': tid, 'slug': tid, 'code': 'HR' if 'roof' in tid else 'HG', 'order': 300 if 'roof' in tid else 310, 'destination': 'hoshimura',
                  'themes': themes, 'title': L(title, de_title), 'summary': L(f'A fictional walk: {title}.', f'Ein fiktiver Spaziergang: {de_title}.'),
                  'narration': {'status': 'confirmed', 'languages': langs}})
        t['commercial']['price']['amount_minor'] = price
        t['route'] = {'type': 'point_to_point', 'status': 'provisional', 'branches': [],
                      'entries': [{'id': 's01', 'stop': 'hoshimura-station'}, {'id': 'w01', 'story': 'a-well-with-two-names'},
                                  {'id': 's02', 'stop': 'hoshimura-well'}, {'id': 's03', 'stop': 'hoshimura-roofs'},
                                  {'id': 'w02', 'story': 'the-roof-of-ten-thousand-tiles'}, {'id': 's04', 'stop': 'hoshimura-gate'},
                                  {'id': 's05', 'stop': 'hoshimura-hall'}]}
        t.pop('art', None)
        t.pop('samples', None)
        added[f'tours/{tid}.json'] = t
    themes = json.loads((content / 'themes.json').read_text(encoding='utf-8'))
    themes.append({**FX, 'id': 'architecture', 'name': L('Architecture', 'Architektur')})
    added['themes.json'] = themes
    for path, data in added.items():
        (content / path).parent.mkdir(parents=True, exist_ok=True)
        (content / path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    src1, site1 = build(content, tmp / 'b1')

    reg1 = json.loads((src1 / 'canvas/pages.json').read_text())['pages']
    check('destination page generated (EN, DE)', page(src1, 'PM-City-Hoshimura') and page(src1, 'PM-City-Hoshimura', 'de'))
    check('tour pages generated (EN, DE)', all(page(src1, n) and page(src1, n, 'de') for n in ('PM-Tour-Hoshimura-Rooftops', 'PM-Tour-Hoshimura-Guilds')))
    check('pages registered once, automatically', reg1['PM-Tour-Hoshimura-Rooftops']['path'] == '/tours/hoshimura-rooftops/' and reg1['PM-City-Hoshimura']['path'] == '/cities/hoshimura/')
    cities = page(src1, 'PM-Cities')
    if 'dir-grid' in cities:     # Task 08 directory card: one line per count
        check('destination card added with generated count', re.search(r'<h3 class="lc-t">Hoshimura</h3><div class="dc-lines"><span class="dc-n dc-available">2 tours available</span>', cities))
    else:
        check('destination card added with generated count', re.search(r'<h3 class="lc-t">Hoshimura</h3><div class="lc-foot"><span class="mono lc-len">2 tours</span>', cities))
    check('country count updated (Asterra 3 → 5 available)', opt(src0, 'Asterra')[0] == 3 and opt(src1, 'Asterra')[0] == 5, f'{opt(src0, "Asterra")} → {opt(src1, "Asterra")}')
    check('new theme filter option and count', opt(src0, 'Architecture') is None and opt(src1, 'Architecture') == (2, 0), str(opt(src1, 'Architecture')))
    check('new theme in German', opt(src1, 'Architektur', 'de') == (2, 0))
    check('new city filter option', opt(src1, 'Hoshimura') == (2, 0))
    tf = index(src1, 'PM-Tours', 'TOUR_F')
    check('catalogue entries and filter rows', {'Hoshimura Rooftops', 'Guilds of Hoshimura'} <= {r['name'] for r in tf})
    hi = index(src1, 'PM-Tours', 'HG_INDEX')
    check('search finds both tours and the city on every page', {'Hoshimura Rooftops', 'Guilds of Hoshimura', 'Hoshimura'} <= {r['title'] for r in hi})
    hi_de = index(src1, 'PM-Tours', 'HG_INDEX', 'de')
    check('German search entries', any(r['title'] == 'Dächer von Hoshimura' and 'Stadt' not in r['sub'] for r in hi_de))
    dest = page(src1, 'PM-City-Hoshimura')
    if 'class="dt"' in dest:     # Task 08: several available tours use the catalogue card grid
        check('destination page lists its tours', dest.count('class="stamp lc cx-card"') == 2 and ('Two tours available now.' if T11 else 'Two tours today.') in dest)
    else:
        check('destination page lists its tours', dest.count('class="tourcard"') == 2 and ('Two tours available now.' if T11 else 'Two tours today.') in dest)
    check('stories link to the tour route anchors', 'PM-Tour-Hoshimura-Rooftops.dc.html#story-01-02' in dest and 'PM-Tour-Hoshimura-Rooftops.dc.html#story-03-04' in dest)
    tour = page(src1, 'PM-Tour-Hoshimura-Rooftops')
    check('metadata from the record (EN)', '<title>Hoshimura Rooftops audio walking tour — Hermit Guide</title>' in tour)
    check('metadata from the record (DE)', f'<title>Dächer von Hoshimura {"Audio-Spaziergang" if T11 else "Audio-Stadtspaziergang"} — Hermit Guide</title>' in page(src1, 'PM-Tour-Hoshimura-Rooftops', 'de'))
    names = set(reg1)
    links = set(re.findall(r'(PM-[A-Za-z0-9-]+)\.dc\.html', ''.join(p.read_text() for p in (src1 / 'canvas').rglob('*.dc.html'))))
    check('every internal link resolves to a registered page', links <= names, str(sorted(links - names)))
    sm1 = (site1 / 'sitemap.xml').read_text()
    check('sitemap of the test build updated', all(u in sm1 for u in ('/tours/hoshimura-rooftops/', '/de/tours/hoshimura-guilds/', '/cities/hoshimura/')))
    check('built pages exist (EN, DE)', all((site1 / p / 'index.html').exists() for p in ('tours/hoshimura-rooftops', 'de/cities/hoshimura')))
    check('no new CSS, templates or page code needed', css_before == (ROOT / 'src/css/site.css').read_bytes()
          and all(p.read_bytes() == b for p, b in tpl_before.items()))

    # ------------------------------------------------------------------- 2. change price, availability, languages, title
    p = content / 'tours/kiyora-night-market.json'
    t = json.loads(p.read_text(encoding='utf-8'))
    t['commercial']['price']['amount_minor'] = 1100
    t['availability'] = 'temporarily_unavailable'
    t['narration']['languages'] = ['en', 'de']
    t['title'] = L('Kiyora Lantern Market', 'Laternenmarkt von Kiyora')
    p.write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')
    src2, site2 = build(content, tmp / 'b2')
    allhtml = lambda src: ''.join(x.read_text() for x in (src / 'canvas').rglob('*.dc.html'))
    a2 = allhtml(src2)
    check('old title gone everywhere (EN, DE, scripts)', 'Kiyora Night Market' not in a2 and 'Kiyora Night Market (DE)' not in a2)
    check('new title in catalogue, search, tour page, filters', a2.count('Kiyora Lantern Market') >= 4 and any(r['name'] == 'Kiyora Lantern Market' for r in index(src2, 'PM-Tours', 'TOUR_F')))
    check('old price gone, new price everywhere', '¥980' not in a2 and '¥1,100' in page(src2, 'PM-Tour-Kiyora-Night-Market') and '¥1,100' in page(src2, 'PM-Tours'))
    check('German price format (amount before symbol)', '1.100\u00a0¥' in page(src2, 'PM-Tour-Kiyora-Night-Market', 'de'))
    tp2 = page(src2, 'PM-Tour-Kiyora-Night-Market')      # Task 09: the purchase ticket states it, without a purchase action
    check('availability shown on the tour page', 'aria-disabled="true">Temporarily unavailable</span>' in tp2
          or ('tp-buy-k">Temporarily unavailable</h2>' in tp2 and 'data-tp-cta="' not in tp2))
    check('availability counts updated', opt(src1, 'Available now')[0] - 1 == opt(src2, 'Available now')[0])
    de_rows = lambda src: sum('de' in r['la'] for r in index(src, 'PM-Tours', 'TOUR_F'))
    check('German narration filter matches one more tour', de_rows(src2) == de_rows(src1) + 1, f'{de_rows(src1)} → {de_rows(src2)}')
    row = [r for r in index(src2, 'PM-Tours', 'TOUR_F') if r['name'] == 'Kiyora Lantern Market'][0]
    check('filter data from the same record (languages, not available now)', row['la'] == ['en', 'de'] and 'now' not in row['av'] and not row['live'])
    reg2 = json.loads((src2 / 'canvas/pages.json').read_text())['pages']
    check('ID, page name and URL stable after the title change', reg2['PM-Tour-Kiyora-Night-Market']['path'] == '/tours/kiyora-night-market/')

    # ------------------------------------------------------------------- 3. unpublish (archive) a tour
    p = content / 'tours/kiyora-temple-steps.json'
    t = json.loads(p.read_text(encoding='utf-8'))
    t['publication'] = 'archived'
    p.write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')
    src3, site3 = build(content, tmp / 'b3')
    a3 = allhtml(src3)
    check('archived: no page, not in the registry', 'PM-Tour-Kiyora-Temple-Steps' not in json.loads((src3 / 'canvas/pages.json').read_text())['pages'])
    check('archived: not in catalogue or filter data', 'Kiyora Temple Steps' not in a3)
    check('archived: not in search', all(r['title'] != 'Kiyora Temple Steps' for r in index(src3, 'PM-Home', 'HG_INDEX')))
    check('archived: destination count updated', opt(src3, 'Kiyora')[0] == opt(src2, 'Kiyora')[0] - 1, f'{opt(src2, "Kiyora")} → {opt(src3, "Kiyora")}')
    if catalogue_engine.has_engine(page(src3, 'PM-Tours')):   # Task 07: Tours has no featured block; the catalogue rows shrink
        check('archived: removed from the catalogue rows', len(index(src3, 'PM-Tours', 'TOUR_F')) == len(index(src2, 'PM-Tours', 'TOUR_F')) - 1)
    else:
        check('archived: removed from the featured selection', page(src3, 'PM-Tours').count('class="tourcard"') == page(src2, 'PM-Tours').count('class="tourcard"') - 1)
    check('archived: story no longer links to it', 'PM-Tour-Kiyora-Temple-Steps' not in page(src3, 'PM-Home'))
    sm3 = (site3 / 'sitemap.xml').read_text()
    check('archived: removed from the sitemap', '/tours/kiyora-temple-steps/' not in sm3 and '/tours/kiyora-temple-steps/' in (site2 / 'sitemap.xml').read_text())
    check('archived: old URL is not redirected anywhere (404 by default)', not (site3 / 'tours/kiyora-temple-steps').exists()
          and 'kiyora-temple-steps' not in (site3 / '_redirects').read_text())
    check('archived with redirect_to: explicit redirect to its replacement (EN, DE)',
          '/tours/elmbridge-retired-walk/ /tours/elm-avenue/ 301' in (site3 / '_redirects').read_text()
          and '/de/tours/elmbridge-retired-walk/ /de/tours/elm-avenue/ 301' in (site3 / '_redirects').read_text())
    check('destination page kept after its only available tour is archived', page(src3, 'PM-City-Kiyora') is not None)
    if 'tp:related' in TEMPLATES.joinpath('tour.dc.html').read_text():    # Task 09: related tours follow the records
        rel = [p for p in (page(src2, n) for n in ('PM-Tour-Kiyora-Gardens', 'PM-Tour-Kiyora-Temple-Steps')) if p]
        check('related content: the paused tour is no longer offered as a related tour', rel and all('Kiyora Lantern Market' not in (re.search(r'id="related".*?</section>', x, re.S) or [''])[0] for x in rel))
    else:
        check('related content: no related-tours component exists yet (nothing to update)', 'related' not in TEMPLATES.joinpath('tour.dc.html').read_text())

    if keep:
        shutil.rmtree(keep, ignore_errors=True)
        shutil.copytree(tmp, keep)
    shutil.rmtree(tmp)
    w = max(len(n) for n, _, _ in results)
    for n, ok, d in results:
        print(f'{"PASS" if ok else "FAIL"}  {n.ljust(w)}  {d}')
    bad = sum(1 for _, ok, _ in results if not ok)
    print(f'{len(results)} checks, {len(results) - bad} passed, {bad} failed')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
