#!/usr/bin/env python3
"""Task 08: destination directory and destination pages.

Generates the real catalogue, the fixture catalogue and isolated variants of the fixtures, and checks the directory
(states, counts, links, grouping, ordering, availability choices, search data, metadata) and the destination pages
(conditional sections, actions, filtered catalogue links, themes, stories, related destinations, scoped tour facts,
metadata). Scalability: 1, 6 and 20 destinations, one destination with 20 tours, long names, missing optional content,
archiving the final tour of a destination.

  python3 tools/content/tests/test_task08.py
"""
import copy, json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
# Task 11: glossary wording ("Audio-Spaziergänge", "zur Tour", "1 h 30 min"); every check keeps its purpose, only the
# expected words follow the content's own wording (T11) or the earlier wording (sources before Task 11).
T11 = (CONTENT / 'copy').is_dir()
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX = ROOT / 'fixtures/content'
UI = json.loads((CONTENT / 'ui.json').read_text(encoding='utf-8'))
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), str(detail)[:200]))


def gen(content, base=None):
    out = Path(tempfile.mkdtemp())
    r = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
    assert r, 'generation failed'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')}
    shutil.rmtree(out)
    return r[0], pages


def data(html):
    return json.loads(re.search(r'const HG_DESTDATA = (.*?);\n', html, re.S).group(1))


def body(html):
    return re.search(r'<x-dc>(.*)</x-dc>', html, re.S).group(1)


def card(html, slug):
    m = re.search(r'<li class="\{\{d\d+\}\}" id="%s">(.*?)</li>' % re.escape(slug), body(html), re.S)
    return m.group(1) if m else None


def sections(html):
    return re.findall(r'<section id="([\w-]+)"', body(html))


def mutate(fn):
    tmp = Path(tempfile.mkdtemp())
    c = tmp / 'content'
    shutil.copytree(FIX, c)
    fn(c)
    try:
        return gen(c, CONTENT)
    finally:
        shutil.rmtree(tmp)


def rd(c, rel):
    return json.loads((c / rel).read_text(encoding='utf-8'))


def wr(c, rel, d):
    (c / rel).parent.mkdir(parents=True, exist_ok=True)
    (c / rel).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')


# ------------------------------------------------------------------------------------------------ real catalogue
cat, P = gen(CONTENT)
C, Cde = P['PM-Cities'], P['de/PM-Cities']
d = data(C)
check('real: Vienna available, the other six announced (no page, no tours)', {x['id']: x['state'] for x in d['dests']} ==
      {'vienna': 'available', 'prague': 'announced', 'bratislava': 'announced', 'budapest': 'announced', 'ljubljana': 'announced', 'zagreb': 'announced', 'krakow': 'announced'},
      {x['id']: x['state'] for x in d['dests']})
check('real: seven countries with one destination each: no country headings', d['groups'] == 0 and 'dir-group' not in body(C))
check('real: availability choices shown: All, Available now, Coming soon (no paused destinations, so no Temporarily unavailable)', [o['id'] for o in d['avail'] if o['show']] == ['', 'available', 'coming-soon'] and [o['id'] for o in d['avail']] == ['', 'available', 'coming-soon', 'unavailable'])
check('real: editorial order (record order, then name)', [x['id'] for x in d['dests']] == ['vienna', 'prague', 'bratislava', 'budapest', 'ljubljana', 'zagreb', 'krakow'])
v = card(C, 'vienna')
check('real: Vienna card: country, name, "1 tour available", "5 tours coming soon", link to its page',
      'Austria' in v and '>Vienna</h3>' in v and '1 tour available' in v and '5 tours coming soon' in v and 'href="PM-City-Vienna.dc.html"' in v, v[-400:])
p = card(C, 'prague')
check('real: announced card: badge, no link, no tour count', p and 'href=' not in p and 'Coming soon' in p and 'tour' not in re.sub(r'<svg.*?</svg>', '', p, flags=re.S).lower(), p and p[-300:])
check('real: no "N tours" wording for announced tours on any card', not re.search(r'>\d+ tours?<', body(C)))
check('real: search data finds Wien and Vienna, Österreich and Austria', all(w in next(x for x in d['dests'] if x['id'] == 'vienna')['text'] for w in ('Wien', 'Vienna', 'Österreich', 'Austria')))
check('real: Kraków searchable with its German name and country', all(w in next(x for x in data(Cde)['dests'] if x['id'] == 'krakow')['text'] for w in ('Kraków', 'Krakau', 'Polen', 'Poland')))
check('real: directory metadata lists no cities', 'Prague' not in C.split('<body>')[0] and 'Prag' not in Cde.split('<body>')[0]
      and '<title>Destinations — Hermit Guide audio walking tours</title>' in C and ('<title>Reiseziele — Hermit Guide Audio-Spaziergänge</title>' if T11 else '<title>Reiseziele — Hermit Guide Audio-Stadtspaziergänge</title>') in Cde)
check('real: destination-independent introduction (EN, DE)', UI['dir.lead']['en'] in C and UI['dir.lead']['de'] in Cde and 'Central Europe' not in C and 'Vienna is our first city' not in C)
check('real: directory has no departure board (homepage keeps it)', 'depb-grid' not in body(C) and 'depb-grid' in body(P['PM-Home']))
check('real: one card per published destination', len(re.findall(r'<li class="\{\{d\d+\}\}"', body(C))) == 7)
V, Vde = P['PM-City-Vienna'], P['de/PM-City-Vienna']
hero = re.search(r'<div class="hero-ctas">(.*?)</div>', V).group(1)
hero_de = re.search(r'<div class="hero-ctas">(.*?)</div>', Vde).group(1)
check('real Vienna (08.1): hero = "Explore tours" (#tours) + "Discover Vienna" (#local); no catalogue link in the hero',
      hero == '<a class="btn btn-red" href="#tours">Explore tours</a><a class="btn btn-line" href="#local">Discover Vienna</a>'
      and hero_de == '<a class="btn btn-red" href="#tours">Touren entdecken</a><a class="btn btn-line" href="#local">Wien entdecken</a>', (hero, hero_de))
foot = re.search(r'<div class="dt-foot">(.*?)</div>', V).group(1)
check('real Vienna (08.1): "Browse all tours in Vienna" (?city=vienna) and the practical pointer sit with the tours',
      'href="PM-Tours.dc.html?city=vienna">Browse all tours in Vienna</a>' in foot
      and 'href="PM-Tour-Imperial-Vienna.dc.html#route">See the route and practical information for Imperial Vienna.</a>' in foot
      and ('href="PM-Tour-Imperial-Vienna.dc.html#route">Route und praktische Infos zur Tour ' if T11 else 'href="PM-Tour-Imperial-Vienna.dc.html#route">Route und praktische Infos zu ') in Vde, foot)
check('real Vienna: status line from records', 'Austria · 1 tour available · 5 tours coming soon' in V and 'Österreich · 1 Tour verfügbar · 5 Touren folgen demnächst' in Vde)
check('real Vienna: available tour (stronger card) and five coming-soon cards without links or prices',
      V.count('class="tourcard"') == 1 and re.search(r'dt-soon">.*?</div>', V, re.S) and len(re.findall(r'lc-soon-card', re.search(r'class="dt-sec dt-soon">(.*?)</ul>', V, re.S).group(1))) == 5
      and 'class="price"' not in re.search(r'class="dt-sec dt-soon">(.*?)</ul>', V, re.S).group(1))
check('real Vienna: no interest section (one tour available)', 'id="interests"' not in V)
check('real Vienna: editorial stories kept (6)', len(re.findall(r'class="stamp pmc', re.search(r'<section id="stories".*?</section>', V, re.S).group(0))) == 6)
IV = cat.get('tour', 'imperial-vienna')
from render import Renderer
import fmt as _fmt
rr = Renderer(cat, _fmt.Formatter(cat.locales['locales'], cat.currencies, cat.languages), 'en', {})
tour_facts = [rr.tour_view(IV, 'start'), rr.tour_view(IV, 'end'), rr.tour_view(IV, 'duration_modes')] + ([rr.L(IV['practical']['tickets'])] if (IV.get('practical') or {}).get('tickets') else [])
check('real Vienna (08.1): no tour start, end, duration modes or ticket facts on the destination page; no plan section',
      not any(x and x in body(V) for x in tour_facts) and 'id="plan-tour"' not in V and 'id="plan"' not in V, [x for x in tour_facts if x in body(V)])
# Task 09: the tour page words the start point in its own components (practical information, FAQ), from the same stop record
_st = cat.get('stop', IV['_stops'][0])
check('real Vienna (08.1): those facts remain on the tour page (start point, durations)', (tour_facts[0] in body(P['PM-Tour-Imperial-Vienna'])
      or (rr.L(_st['location']).lower() in body(P['PM-Tour-Imperial-Vienna']).lower() and rr.L(_st['access']).lower() in body(P['PM-Tour-Imperial-Vienna']).lower())) and ('1\u00a0h\u00a030' if T11 else '1 h 30') in body(P['PM-Tour-Imperial-Vienna']))
check('real Vienna: FAQ, final action to the filtered catalogue, no duplicate download band',
      'id="faq"' in V and 'id="get-app"' not in V and 'class="ft3-dl"' in V and V.count('href="PM-Tours.dc.html?city=vienna"') == 2)
claims = ['ask your guide anything', 'a guide you can ask', 'free audio guide', 'best self-guided', 'start where you like', 'questions to the guide.',
          'frag deinen Guide alles', 'den du fragen kannst', 'kostenlosen Audioguide', 'der beste', 'starte, wo du willst', 'Hermit Guide beantwortet außerdem']
check('real Vienna (08.1): no unconditional guide-question, free-guide, best-tour or start-anywhere claims (EN, DE, incl. metadata)',
      not [c for c in claims if c in V or c in Vde], [c for c in claims if c in V or c in Vde])
faq = re.search(r'<div class="faq">(.*?)</div>\n</div>', V, re.S).group(1)
check('real Vienna (08.1): FAQ answers derive tour facts from records (title, preview, stops)',
      'Can I try a Vienna tour before buying it?' in faq and 'Yes. Imperial Vienna: First 2 stops free' in faq and ('Imperial Vienna, with 12 stops' in faq or 'Today you can walk Imperial Vienna:' in faq)   # Task 10 §14: data-driven "walk today" answer
      and 'questions to the guide where a tour offers them' in faq, faq[:300])
check('real Vienna: no related destinations (no other destination with tours or in Austria)', 'id="related"' not in V)
check('real Vienna: metadata from records', '<title>Vienna audio walking tours — Hermit Guide</title>' in V and ('<title>Audio-Spaziergänge in Wien — Hermit Guide</title>' if T11 else '<title>Audio-Stadtspaziergänge in Wien — Hermit Guide</title>') in Vde)
check('real Vienna: section order', [s for s in sections(V)] == ['tours', 'stories', 'local', 'faq', 'next-step'], sections(V))
check('real: Imperial Vienna facts unchanged on the tour page', '€6.99' in P['PM-Tour-Imperial-Vienna'] and '9.99' not in body(P['PM-Tour-Imperial-Vienna'])
      and '6,99 €' in P['de/PM-Tour-Imperial-Vienna'])

# ------------------------------------------------------------------------------------------------ fixture catalogue
fcat, F = gen(FIX, CONTENT)
FC = F['PM-Cities']
fd = data(FC)
states = {x['id']: x['state'] for x in fd['dests']}
check('fixtures: states derived from records', states == {'port-aster': 'available', 'elmbridge': 'available', 'oldmere': 'soon', 'lantern-bay': 'editorial',
      'vellenstadt': 'available', 'saint-aubrelle': 'available', 'greywater': 'paused', 'kiyora': 'available'}, states)
check('fixtures: grouped by country (3 groups) in the order of their first destination', fd['groups'] == 3
      and re.findall(r'<h2 id="dir-c-(\w+)"', FC) == ['northmark', 'vellen', 'asterra'], re.findall(r'<h2 id="dir-c-(\w+)"', FC))
check('fixtures: paused-only card: badge and count, link to its page', 'Temporarily unavailable' in card(FC, 'greywater') and '1 tour temporarily unavailable' in card(FC, 'greywater')
      and 'href="PM-City-Greywater.dc.html"' in card(FC, 'greywater'))
check('fixtures: editorial card: "No tours yet", link to its page', 'No tours yet' in card(FC, 'lantern-bay') and 'href="PM-City-Lantern-Bay.dc.html"' in card(FC, 'lantern-bay'))
check('fixtures: upcoming-only card: "3 tours coming soon", badge, never "available"', '3 tours coming soon' in card(FC, 'oldmere') and 'available' not in card(FC, 'oldmere').lower())
check('fixtures: long name kept whole', 'Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans</h3>' in card(FC, 'saint-aubrelle'))
check('fixtures: every card link resolves to a generated page', all(h.replace('.dc.html', '') in F for h in re.findall(r'href="(PM-City-[\w-]+\.dc\.html)"', body(FC))))
PA = F['PM-City-Port-Aster']
th = re.findall(r'href="PM-Tours\.dc\.html\?city=port-aster&(?:amp;)?theme=([\w-]+)"[^>]*><span class="cx-theme-l">[^<]+</span><span class="cx-theme-n">(\d+)</span>', PA)
pa_tours = [t for t in fcat.listed_tours if t['destination'] == 'port-aster']
want = [(x['id'], str(len({t['id'] for t in pa_tours if x['id'] in t['themes']}))) for x in fcat.themes if any(x['id'] in t['themes'] for t in pa_tours)]
check('fixtures Port Aster: theme links combine city and theme, counts per unique tour', dict(th) == dict(want) and len(th) >= 2, (th, want))
check('fixtures Port Aster: a multi-theme tour counts once per theme, never twice in one', all(int(n) <= len(pa_tours) for _, n in th) and sum(int(n) for _, n in th) > len(pa_tours))
check('fixtures Port Aster: several available tours use the card grid', 'class="dt-sec dt-available"><h3' in PA and 'class="tourcard"' not in PA)
rel = re.search(r'<section id="related".*?</section>', PA, re.S).group(0)
check('fixtures Port Aster: related = same country first, max 3, never itself', re.findall(r'id="([\w-]+)">', rel) == [] and 'Port Aster</h3>' not in rel
      and len(re.findall(r'<li class="lc-li">', rel)) == 3 and all(n in rel for n in ('Elmbridge', 'Oldmere', 'Lantern Bay')), re.findall(r'<h3 class="lc-t">([^<]+)', rel))
OM = F['PM-City-Oldmere']
check('fixtures Oldmere (upcoming only): no purchase action, upcoming CTA, final "is on the way"',
      'See upcoming tours' in OM and 'Explore this walk' not in OM and 'class="price"' not in OM and 'Oldmere is on the way.' in OM and 'dt-available' not in OM)
check('fixtures Oldmere: metadata says coming soon', '<title>Oldmere, coming soon — Hermit Guide</title>' in OM)
GW = F['PM-City-Greywater']
check('fixtures Greywater (paused only): paused section, no available section, final "paused"', 'dt-paused' in GW and 'dt-available' not in GW and 'Tours in Greywater are paused for now.' in GW
      and 'href="PM-GetApp.dc.html">Get the app' not in GW.split('<main')[1].split('</main>')[0])
LB = F['PM-City-Lantern-Bay']
check('fixtures Lantern Bay (editorial): no tours, themes, plan; no catalogue link; destinations action', 'id="tours"' not in LB and 'id="interests"' not in LB and 'id="plan-tour"' not in LB
      and '?city=' not in body(LB) and 'No tours in Lantern Bay yet.' in LB and 'href="PM-Cities.dc.html">Browse all destinations</a>' in LB)
check('fixtures: no empty headings or placeholder sections on any destination page',
      all(not re.search(r'<h2[^>]*>\s*</h2>', body(h)) and '[[hg:' not in h and 'None' not in body(h) for n, h in F.items() if n.split('/')[-1].startswith('PM-City-')))

# ------------------------------------------------------------------------------------------------ variants
def one_destination(c):
    st = json.loads((c / 'stories/fixture.json').read_text())
    wr(c, 'stories/fixture.json', [x for x in st if x['destination'] == 'port-aster'])
    for f in (c / 'destinations').glob('*.json'):
        x = json.loads(f.read_text())
        if x['id'] != 'port-aster':
            x['publication'] = 'draft'; wr(c, f.relative_to(c), x)
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text())
        if t['destination'] != 'port-aster':
            f.unlink()
    pl = rd(c, 'placements.json')
    pl['board.live']['ids'] = ['port-aster']
    for k, val in pl.items():
        if isinstance(val, dict) and val.get('kind') == 'tour':
            keep = [i for i in val.get('ids', [val.get('id')]) if (c / f'tours/{i}.json').exists()] or ['harbour-lights']
            val.update({'ids': keep} if 'ids' in val else {'id': keep[0]})
        if isinstance(val, dict) and val.get('kind') == 'story':
            keep = [i for i in val.get('ids', [val.get('id')]) if rd_story(c, i)] or ['the-lighthouse-keepers-ledger']
            val.update({'ids': keep} if 'ids' in val else {'id': keep[0]})
    wr(c, 'placements.json', pl)
    faqs = rd(c, 'faqs/fixture.json')
    wr(c, 'faqs/fixture.json', [q for q in faqs if q['scope'].get('type') != 'tour' or (c / f'tours/{q["scope"]["id"]}.json').exists()])


def rd_story(c, sid):
    return any(x['id'] == sid for x in json.loads((c / 'stories/fixture.json').read_text()))


try:
    _, O = mutate(one_destination)
    od = data(O['PM-Cities'])
    check('1 destination: one card, no grouping, no availability choices shown', len(od['dests']) == 1 and od['groups'] == 0 and not any(o['show'] for o in od['avail']))
except AssertionError as e:
    check('1 destination: generation', False, e)


def twenty(c):
    base = rd(c, 'destinations/kiyora.json')
    stops = json.loads((c / 'stops/kiyora.json').read_text())
    tour = rd(c, 'tours/kiyora-gardens.json')
    countries = rd(c, 'countries.json')
    for k in range(3):
        countries.append({**{x: y for x, y in countries[0].items() if x not in ('id', 'code', 'name')}, 'id': f'land-{k}', 'code': f'L{k}', 'name': {'en': f'Land {k}', 'de': f'Land {k} (DE)'}})
    wr(c, 'countries.json', countries)
    L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for i in range(12):
        did = f'town-{i:02d}'
        txt = json.dumps(base, ensure_ascii=False).replace('kiyora', did).replace('Kiyora', f'Town {i:02d}')
        x = json.loads(txt)
        x.update({'code': 'T' + L[i], 'order': 500 + i, 'country': f'land-{i % 3}', 'name': {'en': f'Town {i:02d}', 'de': f'Stadt {i:02d}'}, 'local_name': f'Town {i:02d}'})
        if i % 2:
            x.pop('page', None)
        wr(c, f'destinations/{did}.json', x)
        wr(c, f'stops/{did}.json', json.loads(json.dumps(stops, ensure_ascii=False).replace('kiyora', did).replace('Kiyora', f'Town {i:02d}')))
        if i % 3 != 2:
            t = json.loads(json.dumps(tour, ensure_ascii=False).replace('kiyora', did).replace('Kiyora', f'Town {i:02d}'))
            t.update({'id': f'{did}-walk', 'slug': f'{did}-walk', 'code': 'W' + L[i], 'order': 3000 + i, 'availability': 'available' if i % 3 == 0 else 'coming_soon'})
            wr(c, f'tours/{did}-walk.json', t)


try:
    _, T = mutate(twenty)
    td = data(T['PM-Cities'])
    groups = re.findall(r'<h2 id="dir-c-([\w-]+)"', T['PM-Cities'])
    check('20 destinations: 20 cards, 6 country groups', len(td['dests']) == 20 and td['groups'] == 6 and len(groups) == 6, (len(td['dests']), groups))
    check('20 destinations: editorial order kept inside groups', [x['id'] for x in td['dests'] if x['country'] == 'land-0'] == ['town-00', 'town-03', 'town-06', 'town-09'])
    t1 = card(T['PM-Cities'], 'town-01')
    check('20 destinations: no page but upcoming tours: card opens the filtered catalogue', 'href="PM-Tours.dc.html?city=town-01"' in t1 and 'Browse tours in Town 01' in t1, t1[-300:])
    t5 = card(T['PM-Cities'], 'town-05')
    check('20 destinations: no page, no tours: no link', 'href=' not in t5)
    check('20 destinations: German group headings and card names', 'Land 0 (DE)' in T['de/PM-Cities'] and '>Stadt 00</h3>' in T['de/PM-Cities'])
except AssertionError as e:
    check('20 destinations: generation', False, e)


def many_tours(c):
    tour = rd(c, 'tours/harbour-lights.json')
    themes = ['history', 'food', 'art', 'nightlife', 'nature']
    for i in range(16):
        t = copy.deepcopy(tour)
        t.update({'id': f'pa-walk-{i}', 'slug': f'pa-walk-{i}', 'code': 'P' + 'ABCDEFGHIJKLMNOP'[i], 'order': 4000 + i, 'themes': [themes[i % 5]] + ([themes[(i + 1) % 5]] if i % 4 == 0 else [])})
        t['title'] = {k: f'{v} {i}' for k, v in t['title'].items()}
        wr(c, f'tours/pa-walk-{i}.json', t)


try:
    mcat, M = mutate(many_tours)
    pa = [t for t in mcat.listed_tours if t['destination'] == 'port-aster']
    MP = M['PM-City-Port-Aster']
    shown = len(re.findall(r'class="stamp lc cx-card', re.search(r'class="dt-sec dt-available">(.*?)</ul>', MP, re.S).group(1)))
    n_av = len([t for t in pa if t['availability'] == 'available'])
    check(f'{len(pa)} tours in one destination: at most 6 cards per group, accurate group count, group link keeps city + availability',
          shown == 6 and f'<span class="cx-sec-n">{n_av}</span>' in MP and f'Show all {n_av} available tours in Port Aster' in MP
          and 'href="PM-Tours.dc.html?city=port-aster&availability=available"' in MP and 'href="PM-Tours.dc.html?city=port-aster">Browse all tours in Port Aster' in MP, (shown, n_av, len(pa)))
    check(f'{len(pa)} tours: hero status counts every tour', f'{n_av} tours available' in MP)
    th = re.findall(r'theme=([\w-]+)"[^>]*><span class="cx-theme-l">[^<]+</span><span class="cx-theme-n">(\d+)</span>', MP)
    check(f'{len(pa)} tours: theme counts = tours with that theme', all(int(n) == len([t for t in pa if tid in t['themes']]) for tid, n in th) and len(th) >= 5, th)
except AssertionError as e:
    check('many tours: generation', False, e)


GWb = body(F['PM-City-Greywater'])
check('no optional content (Greywater): no stories, FAQ, local, plan or theme sections; no empty headings',
      all(f'id="{x}"' not in GWb for x in ('stories', 'faq', 'local', 'plan-tour', 'plan', 'interests')) and not re.search(r'<h2[^>]*>\s*</h2>', GWb), sections(F['PM-City-Greywater']))
VS = F['PM-City-Vellenstadt']
check('no editorial selection (Vellenstadt): stories derived from its records, neutral heading', 'Stories from Vellenstadt.' in VS and 'Snow on the river' in VS.replace('Snow On The River', 'Snow on the river') or 'snow-on-the-river' in VS,
      re.findall(r'<h2 id="stories-h"[^>]*>([^<]+)', VS))


def archive_last(c):
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text())
        if t['destination'] == 'kiyora':
            t['publication'] = 'archived'; t.pop('redirect_to', None); wr(c, f.relative_to(c), t)
    one_destination_placements(c, lambda t: t['destination'] != 'kiyora')


def one_destination_placements(c, keep):
    ok = {json.loads(f.read_text())['id'] for f in (c / 'tours').glob('*.json') if keep(json.loads(f.read_text()))}
    pl = rd(c, 'placements.json')
    for k, val in pl.items():
        if isinstance(val, dict) and val.get('kind') == 'tour':
            ids = [i for i in val.get('ids', [val.get('id')]) if i in ok] or ['harbour-lights']
            val.update({'ids': ids} if 'ids' in val else {'id': ids[0]})
    wr(c, 'placements.json', pl)
    faqs = rd(c, 'faqs/fixture.json')
    wr(c, 'faqs/fixture.json', [q for q in faqs if q['scope'].get('type') != 'tour' or q['scope']['id'] in ok])


try:
    acat, A = mutate(archive_last)
    check('archiving the last Kiyora tour: the page stays, now editorial ("No tours yet")', 'PM-City-Kiyora' in A and 'No tours yet' in card(A['PM-Cities'], 'kiyora')
          and 'id="tours"' not in A['PM-City-Kiyora'] and '?city=kiyora' not in body(A['PM-City-Kiyora']))
    check('…and the catalogue no longer lists it', 'kiyora' not in json.dumps([t['city'] for t in json.loads(re.search(r'const HG_CATDATA = (.*?);\n', A['PM-Tours'], re.S).group(1))['tours']]))
except AssertionError as e:
    check('archive last tour: generation', False, e)

# ------------------------------------------------------------------------------------------------ Task 08.1 additions
import catalogue_engine as ce  # noqa: E402


def art_variant(fn):
    try:
        return mutate(fn)
    except AssertionError:
        return None, None


def no_card(c):
    x = rd(c, 'destinations/kiyora.json'); x.pop('card_art'); wr(c, 'destinations/kiyora.json', x)
    t = rd(c, 'tours/kiyora-gardens.json'); t.pop('art', None); wr(c, 'tours/kiyora-gardens.json', t)   # a tour without its own art


def no_stamp(c):
    x = rd(c, 'destinations/kiyora.json'); x['stamp'].pop('art'); wr(c, 'destinations/kiyora.json', x)


def no_stamp_at_all(c):
    x = rd(c, 'destinations/kiyora.json'); x.pop('stamp'); wr(c, 'destinations/kiyora.json', x)


def none_at_all(c):
    x = rd(c, 'destinations/kiyora.json'); x['card_art'] = {'status': 'in_preparation'}; x['stamp']['art'] = {'status': 'none'}; wr(c, 'destinations/kiyora.json', x)


FB = 'data-art="fallback"'
own_card = re.search(r'<svg[^>]*>', open(FIX / 'media' / rd(FIX, 'destinations/kiyora.json')['card_art']).read() if (FIX / 'media' / rd(FIX, 'destinations/kiyora.json')['card_art']).exists()
                     else open(CONTENT / 'media' / rd(FIX, 'destinations/kiyora.json')['card_art']).read()).group(0)
check('artwork complete: Kiyora card shows its own art, no fallback', FB not in card(FC, 'kiyora') and own_card in card(FC, 'kiyora'))
_, A1 = art_variant(no_card)
check('artwork: missing card art → generic fallback on the card, on tours without their own art; the hero keeps its stamp',
      A1 and FB in card(A1['PM-Cities'], 'kiyora') and FB in A1['PM-Tours'] and FB not in re.search(r'<div class="city-visual">.*?</div></div></div>', A1['PM-City-Kiyora'], re.S).group(0))
_, A2 = art_variant(no_stamp)
check('artwork: missing stamp art → the hero uses the card art', A2 and own_card in re.search(r'<div class="city-visual">.*?</div></div></div>', A2['PM-City-Kiyora'], re.S).group(0))
_, A3 = art_variant(no_stamp_at_all)
check('artwork: no stamp record at all → hero renders, no empty "Issued" line', A3 and 'PM-City-Kiyora' in A3 and 'Issued' not in re.search(r'<div class="city-visual">.*?</div></div></div>', A3['PM-City-Kiyora'], re.S).group(0))
_, A4 = art_variant(none_at_all)
check('artwork: none / in preparation → fallback on card, hero and related cards; no broken image',
      A4 and FB in card(A4['PM-Cities'], 'kiyora') and FB in re.search(r'<div class="city-visual">.*?</div></div></div>', A4['PM-City-Kiyora'], re.S).group(0)
      and '<img' not in card(A4['PM-Cities'], 'kiyora'))
fb = (CONTENT / 'media/fallback/destination.svg').read_text()
check('fallback artwork: same 120×100 frame as the illustrations, decorative (aria-hidden), no text', 'viewBox="0 0 120 100"' in fb and 'aria-hidden="true"' in fb and '<text' not in fb)


def bad_path(c):
    x = rd(c, 'destinations/kiyora.json'); x['card_art'] = 'cards/missing-kiyora.svg'; wr(c, 'destinations/kiyora.json', x)


def bad_state(c):
    x = rd(c, 'destinations/kiyora.json'); x['stamp']['art'] = {'status': 'maybe'}; wr(c, 'destinations/kiyora.json', x)


for name, fn, field in (('invalid path', bad_path, 'card_art'), ('unknown state', bad_state, 'stamp.art')):
    tmp = Path(tempfile.mkdtemp()); c = tmp / 'content'; shutil.copytree(FIX, c); fn(c)
    vcat, _ = generate.load(c, CONTENT)
    errs = [i for i in vcat.errors() if i.id == 'kiyora' and i.field == field]
    check(f'artwork validation: {name} in {field} is an error naming the field', errs, [str(i) for i in vcat.errors()][:2])
    shutil.rmtree(tmp)

# theme and group counts against the catalogue engine (the one implementation of catalogue matching)
for label, pages in (('fixtures', F), ('20 tours', M if 'M' in globals() else None)):
    if not pages:
        continue
    cat_html = pages['PM-Tours']
    dp = pages['PM-City-Port-Aster']
    links = re.findall(r'href="PM-Tours\.dc\.html(\?city=port-aster[^"]*)"[^>]*>(?:<span class="cx-theme-l">[^<]+</span><span class="cx-theme-n">(\d+)</span>|([^<]+))', dp)
    script = 'const t = (q) => HG_CAT.results(HG_CAT.parse(q).state).total; console.log(JSON.stringify(%s.map((q) => t(q))));' % json.dumps([q.replace('&amp;', '&') for q, _, _ in links])
    totals = ce.run(cat_html, script)
    themes_ok = all(int(n) == tot for (q, n, _), tot in zip(links, totals) if n)
    groups = [(q, tot) for (q, n, _), tot in zip(links, totals) if 'availability=' in q]
    sec = {k: int(v) for k, v in re.findall(r'class="dt-sec dt-(\w+)"><h3 class="cx-sec-h"><span>[^<]+</span><span class="cx-sec-n">(\d+)</span>', dp)}
    amap = {'available': 'available', 'unavailable': 'paused', 'coming-soon': 'soon'}
    groups_ok = all(tot == sec[amap[re.search(r'availability=([\w-]+)', q).group(1)]] for q, tot in groups)
    whole = [tot for (q, n, _), tot in zip(links, totals) if q == '?city=port-aster']
    check(f'{label}: every theme count = filtered catalogue total (engine)', themes_ok and any(n for _, n, _ in links), list(zip([q for q, _, _ in links], totals)))
    check(f'{label}: group links keep city + availability; totals = group counts; city link = all listed tours', groups_ok and whole and whole[0] == sum(sec.values()), (groups, sec, whole))

# related destinations: explicit first, no duplicates, no self, published only, deterministic
def related_cfg(c):
    x = rd(c, 'destinations/port-aster.json')
    x['page']['related'] = ['kiyora', 'kiyora', 'port-aster', 'not-a-place', 'oldmere']
    wr(c, 'destinations/port-aster.json', x)
    y = rd(c, 'destinations/oldmere.json'); y['publication'] = 'published'; wr(c, 'destinations/oldmere.json', y)


try:
    _, RL = mutate(related_cfg)
    rel = re.findall(r'<h3 class="lc-t">([^<]+)</h3>', re.search(r'<section id="related".*?</section>', RL['PM-City-Port-Aster'], re.S).group(0))
    check('related: explicit first (Kiyora, Oldmere), then same country; no duplicates, no self, max 3', rel == ['Kiyora', 'Oldmere', 'Elmbridge'], rel)
    _, RL2 = mutate(related_cfg)
    rel2 = re.findall(r'<h3 class="lc-t">([^<]+)</h3>', re.search(r'<section id="related".*?</section>', RL2['PM-City-Port-Aster'], re.S).group(0))
    check('related: deterministic (two generations identical)', rel == rel2)
except AssertionError as e:
    check('related: generation', False, e)

# availability semantics in the generated directory data
fav = {o['id']: o['show'] for o in fd['avail']}
check('fixtures: all four availability choices shown (available, upcoming, paused destinations exist)', fav == {'': True, 'available': True, 'coming-soon': True, 'unavailable': True}, fav)
check('editorial destination is not "coming soon"; paused stays listed', states['lantern-bay'] == 'editorial' and states['greywater'] == 'paused')

# editorial verification register: every claim occurs verbatim in its record field
reg = json.loads((CONTENT / 'editorial/verification.json').read_text(encoding='utf-8'))


def field_text(rec, path):
    v = rec
    for part in re.findall(r'[^.\[\]]+', path):
        v = v[int(part)] if part.isdigit() else v[part]
    return v['en'] if isinstance(v, dict) else v


bad = [e['claim'] for e in reg['entries'] if e['claim'] not in field_text(json.loads((CONTENT / e['record']).read_text(encoding='utf-8')), e['field'])]
check(f'editorial register: {len(reg["entries"])} claims, each found verbatim in its field', not bad and len(reg['entries']) >= 10, bad)
check('editorial register: status values valid, sources recorded or empty', all(e['status'] in ('unverified', 'verified', 'corrected', 'suppressed') for e in reg['entries']))

w = max(len(n) for n, _, _ in res)
for n, ok, dd in res:
    print(f'{"PASS" if ok else "FAIL"}  {n.ljust(w)}  {dd if not ok else ""}')
failed = sum(not ok for _, ok, _ in res)
print(f'{len(res)} checks, {len(res) - failed} passed, {failed} failed')
sys.exit(1 if failed else 0)
