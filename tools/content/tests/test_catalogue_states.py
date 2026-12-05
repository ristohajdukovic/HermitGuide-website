#!/usr/bin/env python3
"""Task 03.1: site-wide copy and destination pages stay true for any catalogue.

  python3 tools/content/tests/test_catalogue_states.py

A. Mixed catalogue (real records + added tours): one- and two-person purchases, 0/1/2/3 free stops, tours with and
   without Q&A and detours. The site-wide sentences switch to their "some" wording; each tour page shows its own facts.
B. Every tour has a companion phone, with different counts: the "all" wording ("at least 2 phones").
C. No available tour (Imperial Vienna temporarily unavailable): "none" wording, no "explore now" board, no buy button.
D. Everything coming soon: the build still succeeds; the phone preview is left out; nothing false is rendered.
E. Destination pages (fixture data): available, upcoming only, paused only, editorial without tours, archiving the last
   tour keeps the page, a destination without page content stays a directory entry.
"""
import copy, json, re, shutil, sys, tempfile
import catalogue_engine
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate                         # noqa: E402
from model import Catalog               # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX = ROOT / 'fixtures/content'
UI = json.loads((CONTENT / 'ui.json').read_text(encoding='utf-8'))
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))


def build(content, base=None):
    out = Path(tempfile.mkdtemp())
    cat = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
    assert cat, 'generation failed'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8')
             for p in (out / 'canvas').rglob('*.dc.html')}
    shutil.rmtree(out)
    return cat[0], pages


def text(key, state, loc='en', **fill):
    s = UI[key][loc][state]
    for k, v in fill.items():
        s = s.replace('{' + k + '}', v)
    return s


def no_leftovers(pages):
    bad = [(n, m) for n, h in pages.items() for m in re.findall(r'(?<!\{)\{(?:all|tour|ui|destination)[^}]*\}(?!\})|\bNone\b(?! needed)', h)]
    return not bad, str(bad[:3])


def tour_like(base, tid, **changes):
    t = copy.deepcopy(base)
    t.update({'id': tid, 'slug': tid, 'code': ''.join(w[0] for w in tid.split('-')).upper()[:3], 'order': 900})
    t['title'] = {'en': tid.replace('-', ' ').title(), 'de': tid.replace('-', ' ').title()}
    for k, v in changes.items():
        cur = t
        *path, last = k.split('.')
        for pth in path:
            cur = cur[pth]
        cur[last] = v
    return t


def scenario(name, mutate):
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(CONTENT, tmp / 'c')
    mutate(tmp / 'c')
    cat = Catalog(tmp / 'c')
    errors = [str(i) for i in cat.errors()]
    pages = build(tmp / 'c')[1] if not errors else {}
    shutil.rmtree(tmp)
    return cat, errors, pages


iv = json.loads((CONTENT / 'tours/imperial-vienna.json').read_text(encoding='utf-8'))


def add(c, t):
    (c / f'tours/{t["id"]}.json').write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')


# ------------------------------------------------------------------------------------------------- A. mixed catalogue
def mixed(c):
    add(c, tour_like(iv, 'solo-walk', **{'commercial.entitlement': {'devices': 1}, 'preview': {'status': 'provisional', 'stops': 1},
                                         'qa': {'status': 'provisional', 'available': False}}))
    t = tour_like(iv, 'no-preview-walk', **{'preview': {'status': 'provisional', 'stops': 0}, 'detours': {'status': 'provisional'}})
    t['route']['branches'] = [{'id': 'side', 'kind': 'detour', 'leaves': 'stop-03', 'rejoins': 'stop-04', 'title': {'en': 'A side trip', 'de': 'Ein Abstecher'},
                               'extra_metres': {'status': 'provisional', 'value': 300}, 'extra_minutes': {'status': 'unknown'},
                               'entries': [{'id': 'side-w', 'story': 'back-inside-the-old-walls'}]}]
    add(c, t)
    add(c, tour_like(iv, 'group-walk', **{'commercial.entitlement': {'devices': 3}, 'preview': {'status': 'provisional', 'stops': 3}}))


cat, errors, P = scenario('mixed', mixed)
check('A mixed: builds without errors', not errors, '; '.join(errors[:2]))
check('A mixed: claim states', {k: cat.claims[k]['state'] for k in ('preview', 'devices', 'qa')} == {'preview': 'some', 'devices': 'some', 'qa': 'some'},
      str({k: v['state'] for k, v in cat.claims.items()}))
check('A mixed: Q&A copy flagged for editorial review (warning, not an error)', any(i.kind == 'site claim' and i.level == 'warning' for i in cat.issues))
PAIRS = (('PM-Home', 'home.bring'), ('PM-About', 'claim.every_tour_devices'), ('PM-How', 'how.step1'), ('PM-How', 'how.bring'),
         ('PM-GetApp', 'getapp.lead'), ('PM-Terms', 'terms.preview'), ('PM-Terms', 'terms.devices'),
         ('PM-GetApp', 'claim.every_tour_devices'), ('PM-How', 'how.j.try'), ('PM-GetApp', 'how.j.try'))
# Task 10 moved some claim sentences between pages: check each sentence on the pages whose template uses it
_used = lambda page, key: f'[[hg:t:{key}' in (TEMPLATES / 'pages' / f'{page}.dc.html').read_text(encoding='utf-8')
for page, key in [(pg, k) for pg, k in PAIRS if _used(pg, k)]:
    for loc in ('en', 'de'):
        name = page if loc == 'en' else f'de/{page}'
        check(f'A mixed: {page} "{key}" uses the truthful "some" text ({loc})', text(key, 'some', loc) in P[name])
check('A mixed: Help answers switch too', text('faq.try_free', 'some') in P['PM-FAQ'] and text('faq.companion', 'some') in P['PM-FAQ'])
check('A mixed: no universal "on every tour" preview claim left', 'stops free on every tour' not in ''.join(P.values()))
check('A mixed: no unresolved tokens or "None"', *no_leftovers(P))
check('A mixed: 1-person tour shows its own entitlement and preview', ('1 phone included' in P['PM-Tour-Solo-Walk'] or 'Covers one phone' in P['PM-Tour-Solo-Walk']) and 'First stop free' in P['PM-Tour-Solo-Walk']
      and 'Erste Station kostenlos' in P['de/PM-Tour-Solo-Walk'])
check('A mixed: tour without preview: no "Before you buy" row, CTA "Get the app" / "App herunterladen"',
      'Before you buy' not in P['PM-Tour-No-Preview-Walk'] and '>Get the app</a></div>' in P['PM-Tour-No-Preview-Walk']
      and '>App herunterladen</a></div>' in P['de/PM-Tour-No-Preview-Walk'])
# Task 09.1: the tour page presents detours in its optional-routes section (no longer repeated as a feature card)
check('A mixed: tour with a detour lists it; others do not', ('<h3>1 detour</h3>' in P['PM-Tour-No-Preview-Walk'] or (P['PM-Tour-No-Preview-Walk'].count('class="tp-br tp-br-detour"') == 1 and '1 optional detour' in P['PM-Tour-No-Preview-Walk']))
      and 'detour</h3>' not in P['PM-Tour-Solo-Walk'] and 'tp-br-detour' not in P['PM-Tour-Solo-Walk'])
if catalogue_engine.has_engine(P['PM-Tours']):   # Task 07: the price family offers "free preview" as its own option
    check('A mixed: catalogue price filter offers the free preview (paid tours with a preview)',
          catalogue_engine.options(P['PM-Tours']).get(UI['filter.price.preview']['en'], (0, 0))[0] > 0
          and UI['filter.price.preview']['de'] in catalogue_engine.options(P['de/PM-Tours']))
else:
    check('A mixed: catalogue price filter label becomes generic', '<span class="fo-l">Free preview</span>' in P['PM-Tours']
          and '<span class="fo-l">Kostenlose Vorschau</span>' in P['de/PM-Tours'])

# ------------------------------------------------------------------------------------------------- B. all have companion
cat, errors, P = scenario('all', lambda c: add(c, tour_like(iv, 'group-walk', **{'commercial.entitlement': {'devices': 3}})))
check('B all: devices state "all", preview stays "uniform"', cat.claims['devices']['state'] == 'all' and cat.claims['preview']['state'] == 'uniform')
_pg = 'PM-About' if '[[hg:t:claim.every_tour_devices' in (TEMPLATES / 'pages/PM-About.dc.html').read_text(encoding='utf-8') else 'PM-GetApp'
# Task 10.1: the records in this scenario are provisional, so the "all" sentences use their provisional forms and never
# assert "every tour" (with confirmed records they would read "Every tour on sale today: at least 2 phones included.")
_prov = cat.claims['devices'].get('confirmed') is False
if _pg == 'PM-GetApp' and _prov:
    _en, _de = 'On tours that include a second phone, a companion listens on their own.', 'Bei Touren mit zweitem Handy hört deine Begleitung auf dem eigenen mit.'
else:
    _en = 'Every tour on sale today: at least 2 phones included.' if _pg == 'PM-GetApp' else 'Every tour: at least 2 phones included.'
    _de = 'Jede Tour, die es heute gibt: mindestens 2 Handys inklusive.' if _pg == 'PM-GetApp' else 'Jede Tour: mindestens 2 Handys inklusive.'
check('B all: "at least 2 phones" wording (provisional records: conditional wording)', _en in P[_pg] and _de in P['de/' + _pg])
check('B all: preview claim: "First 2 stops free on every tour" only with confirmed records',
      ('First 2 stops free on every tour' in P['PM-GetApp']) == bool(cat.claims['preview'].get('confirmed')) or '[[hg:t:getapp.lead' not in (TEMPLATES / 'pages/PM-GetApp.dc.html').read_text(encoding='utf-8'))

# ------------------------------------------------------------------------------------------------- C. nothing available now
def paused(c):
    t = json.loads((c / 'tours/imperial-vienna.json').read_text())
    t['availability'] = 'temporarily_unavailable'
    add(c, t)


cat, errors, P = scenario('paused', paused)
check('C none available: builds without errors', not errors, '; '.join(errors[:2]))
check('C none available: every claim "none"', all(cat.claims[k]['state'] == 'none' for k in ('preview', 'devices', 'qa')))
check('C none available: "none" texts', text('getapp.lead', 'none') in P['PM-GetApp'] and text('home.bring', 'none') in P['PM-Home'])
check('C none available: no "explore now" board entry', 'depb-e live' not in P['PM-Home'] and 'depb-e live' not in P['PM-Cities'])
# Task 11: "destinations" (glossary); still checks the zero-destination form of the empty-search text
check('C none available: search says no city is available yet', ('No tour for “{{q}}” yet. More destinations are coming soon.' if (CONTENT / 'copy').is_dir() else 'No tour for “{{q}}” yet. More cities are coming soon.') in P['PM-Tours'])
# Task 09: the tour page states the availability in its purchase ticket and has no purchase action (no data-tp-cta link)
check('C none available: tour page has no purchase action', ('aria-disabled="true">Temporarily unavailable</span>' in P['PM-Tour-Imperial-Vienna']
       or 'class="mono tp-buy-k">Temporarily unavailable</h2>' in P['PM-Tour-Imperial-Vienna'])
      and 'href="PM-GetApp.dc.html">First 2 stops free' not in P['PM-Tour-Imperial-Vienna'] and 'data-tp-cta="' not in P['PM-Tour-Imperial-Vienna'])
V8 = 'class="dt"' in P['PM-City-Vienna']      # Task 08 destination template: availability sections
check('C none available: Vienna page counts only upcoming tours, keeps the paused tour card', 'Five tours on the way.' in P['PM-City-Vienna']
      and ('class="dt-sec dt-paused"' in P['PM-City-Vienna'] if V8 else 'class="tourcard"' in P['PM-City-Vienna']))
check('C none available: Help "Which cities" and Press handle zero', 'More cities are being prepared.' not in P['PM-FAQ'] and 'Prague' in P['PM-FAQ']
      and text('faq.cities_soon', 'other').split('{')[0] in P['PM-FAQ'])
check('C none available: no unresolved tokens', *no_leftovers(P))

# ------------------------------------------------------------------------------------------------- D. everything coming soon
def all_soon(c):
    t = json.loads((c / 'tours/imperial-vienna.json').read_text())
    t['availability'] = 'coming_soon'
    add(c, t)


cat, errors, P = scenario('soon', all_soon)
check('D all coming soon: builds without errors', not errors, '; '.join(errors[:2]))
check('D all coming soon: phone preview left out (warning explains)', 'class="phone hero-ph"' not in P['PM-Home'] and 'class="phone hero-ph"' not in P['PM-How']
      and any(i.kind == 'placement' and i.level == 'warning' for i in cat.issues))
check('D all coming soon: no tour pages, Vienna page kept', not any(n.startswith('PM-Tour-') for n in P) and 'PM-City-Vienna' in P)
check('D all coming soon: Vienna page shows the six upcoming tours', P['PM-City-Vienna'].count('lc-soon-card') == 6 and 'Six tours on the way.' in P['PM-City-Vienna'])
check('D all coming soon: no unresolved tokens', *no_leftovers(P))

# ------------------------------------------------------------------------------------------------- E. destination pages
tmp = Path(tempfile.mkdtemp())
shutil.copytree(FIX, tmp / 'f')
cat, P = build(tmp / 'f', CONTENT)
check('E available destination has a page', 'PM-City-Port-Aster' in P)
check('E upcoming-only destination has a page with its upcoming tours', 'PM-City-Oldmere' in P and P['PM-City-Oldmere'].count('lc-soon-card') == 3
      and 'Three tours on the way.' in P['PM-City-Oldmere'])
check('E paused-only destination has a page, tour card without purchase action', 'PM-City-Greywater' in P
      and ('class="dt-sec dt-paused"' in P['PM-City-Greywater'] and 'btn btn-red" href="PM-GetApp' not in P['PM-City-Greywater'] if 'class="dt"' in P['PM-City-Greywater'] else 'class="tourcard"' in P['PM-City-Greywater'])
      and 'Its tour is temporarily unavailable.' in P['PM-City-Greywater']
      and ('aria-disabled="true"' in P['PM-Tour-Greywater-Mills'] or ('tp-buy-k">Temporarily unavailable<' in P['PM-Tour-Greywater-Mills'] and 'data-tp-cta="' not in P['PM-Tour-Greywater-Mills'])))
lb = P.get('PM-City-Lantern-Bay', '')
check('E editorial destination without tours has a page, no tours section, CTA to all tours',
      lb and 'id="tours"' not in lb and ('href="PM-Cities.dc.html">Browse all destinations</a>' in lb if 'dest-final' in lb else 'href="PM-Tours.dc.html">See all tours</a></div>' in lb))
check('E its city card links to the page', 'href="PM-City-Lantern-Bay.dc.html"' in P['PM-Cities'])
g = json.loads((tmp / 'f/tours/greywater-mills.json').read_text())
g['publication'] = 'archived'
(tmp / 'f/tours/greywater-mills.json').write_text(json.dumps(g))
cat, P = build(tmp / 'f', CONTENT)
check('E archiving the last tour keeps the destination page', 'PM-City-Greywater' in P and 'PM-Tour-Greywater-Mills' not in P and 'id="tours"' not in P['PM-City-Greywater'])
d = json.loads((tmp / 'f/destinations/lantern-bay.json').read_text())
d.pop('page')
(tmp / 'f/destinations/lantern-bay.json').write_text(json.dumps(d))
cat, P = build(tmp / 'f', CONTENT)
check('E without page content it stays a directory entry', 'PM-City-Lantern-Bay' not in P and 'id="lantern-bay"' in P['PM-Cities']
      and '"href": "PM-Cities.dc.html#lantern-bay"' in P['PM-Home'])
shutil.rmtree(tmp)

w = max(len(n) for n, _, _ in res)
for n, ok, dd in res:
    print(f'{"PASS" if ok else "FAIL"}  {n.ljust(w)}  {dd if not ok else ""}')
bad = sum(not ok for _, ok, _ in res)
print(f'{len(res)} checks, {len(res) - bad} passed, {bad} failed')
sys.exit(1 if bad else 0)
