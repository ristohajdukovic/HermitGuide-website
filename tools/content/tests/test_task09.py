#!/usr/bin/env python3
"""Task 09: the individual tour page.

Generates the real catalogue, the fixture catalogue, the proposed-handoff demonstration and isolated mutations of the
fixtures, and checks the purchase ticket and actions, the phone bar, modes and audio lengths, route overview, map,
itinerary, optional routes, features, practical information, generated FAQs, related tours, the final action, the
get-app context and the isolation of demonstration data. All tour pages come from one template (tour.dc.html).

  python3 tools/content/tests/test_task09.py
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate  # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX, HAND = ROOT / 'fixtures/content', ROOT / 'fixtures/handoff'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), str(detail)[:200]))


def gen(content, base=None):
    out = Path(tempfile.mkdtemp())
    r = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
    assert r, f'generation failed for {content}'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')}
    shutil.rmtree(out)
    return r[0], pages


def body(html):
    return re.search(r'<x-dc>(.*)</x-dc>', html, re.S).group(1)


def sec(html, sid):
    m = re.search(r'<section id="%s".*?</section>' % sid, body(html), re.S)
    return m.group(0) if m else ''


def faq_ids(html):
    return re.findall(r'data-faq="([\w-]+)"', html)


def mutate(fn, src=FIX):
    tmp = Path(tempfile.mkdtemp())
    c = tmp / 'content'
    shutil.copytree(src, c)
    fn(c)
    try:
        return gen(c, CONTENT)
    finally:
        shutil.rmtree(tmp)


def rd(c, rel):
    return json.loads((c / rel).read_text(encoding='utf-8'))


def wr(c, rel, v):
    (c / rel).write_text(json.dumps(v, ensure_ascii=False), encoding='utf-8')


# ================================================================================================ real catalogue
cat, P = gen(CONTENT)
IV, IVd = P['PM-Tour-Imperial-Vienna'], P['de/PM-Tour-Imperial-Vienna']
B, Bd = body(IV), body(IVd)
check('real: Imperial Vienna price €6.99 (EN) and 6,99 € (DE) in the purchase ticket', '<p class="tp-price"><b>€6.99</b>' in B and '<p class="tp-price"><b>6,99 €</b>' in Bd)
check('real: no struck reference price, no €9.99, no launch label anywhere on the tour page', '<s>' not in B and '9.99' not in IV and '9,99' not in IVd and 'tp-promo' not in B)
check('real: primary action uses the preview count and keeps the tour id', 'href="PM-GetApp.dc.html?tour=imperial-vienna" data-tp-cta="hero">Try 2 stops free in the app</a>' in B
      and 'data-tp-cta="hero">2 Stationen kostenlos in der App testen</a>' in Bd)
check('real: the ticket separates the free preview from the price (not a free tour)', 'The first 2 stops are free; you pay only to continue' in B and 'tp.price.free' not in B and '>Free<' not in sec(IV, 'next-step'))
check('real: companion entitlement from the record (2 phones)', 'Covers 2 phones' in B and 'Gilt für 2 Handys' in Bd)
check('real: secondary action to the device-voice sample', 'href="#listen">Listen to a sample</a>' in B and 'id="listen"' in B)
check('real: phone bar present with price and one action', 'id="tp-bar"' in B and B.count('data-tp-cta="bar"') == 1 and 'inert="{{barOff}}"' in B)
check('real: hero facts (estimated time, stops, distance, narration)', all(x in B for x in ('<dt>Estimated time</dt><dd>1 h 30 – 2 h 30</dd>', '<dt>Stops</dt><dd>12</dd>', '<dt>Distance</dt><dd>6.1 km</dd>', '<dt>Narration</dt><dd>English, German</dd>')))
check('real: modes table shows estimates only (audio length unknown: no narration column)', 'class="tp-modes"' in B and all(f'<b>{m}</b>' in B for m in ('Short', 'Balanced', 'Full'))
      and 'Narration length' not in B and '>1 h 30<' in B and '>2 h 30<' in B)
check('real: no "Proposed" marker or proposed value on the real site', 'tp-prop' not in ''.join(P.values()) and 'tp-demo-note' not in ''.join(P.values()))
check('real: 12 numbered stops with stable anchors', all(f'id="stop-{i:02d}"' in B for i in range(1, 13)) and 'id="stop-13"' not in B)
anchors = set(re.findall(r'href="PM-Tour-Imperial-Vienna\.dc\.html#(story-\d\d-\d\d)"', ''.join(P.values())))
check('real: every story link elsewhere on the site still lands on the tour page', anchors and all(f'id="{a}"' in B for a in anchors), sorted(anchors))
check('real: walking story excerpt from the story record (no invented text)', 'In 1781 Mozart left the service' in B)
check('real: unconfirmed detours stay hidden (no optional-routes section, no detour count)', 'id="detours"' not in B and 'detours' not in sec(IV, 'route').lower().replace('optional detour', ''))
check('real: conversational questions not advertised (Q&A provisional)', 'Ask your guide' not in B and 'feature-qa' not in B)
check('real: features are the configured ones (stops and stories, pace, offline)', 'Works offline' in B and '12 stops, 8 stories between' in B and 'Starts where you are' not in B)
check('real: accessibility unknown stays unknown', "We don't have verified accessibility information" in B and 'step-free' not in B.lower())
check('real: practical start, access, finish and tickets from the records', all(x in B for x in ('Outside the Vienna State Opera', 'On Opernring, by U-Bahn Karlsplatz', 'Heldenplatz, a short walk back to the Opera.', 'None needed. The walk stays outside.')))
check('real: generated purchase FAQs in order, then the authored evening question', faq_ids(IV) == ['start', 'end', 'time', 'buy', 'try', 'languages', 'pace', 'tickets'] and 'Can I walk it in the evening?' in B, faq_ids(IV))
check('real: FAQ answers agree with the ticket (price, phones, preview)', 'The whole tour for €6.99: 12 stops and 8 walking stories. One purchase covers 2 phones.' in B
      and 'Yes. The first 2 stops are free in the app; you pay only to continue.' in B)
check('real: authored FAQs covered by generated ones are not repeated', 'Can two of us walk it together?' not in B and 'Do I need tickets for the buildings?' not in B)
check('real: no related tours (no other tour on sale) and no invented ones', 'id="related"' not in B)
check('real: final action names the tour, price and preview; secondary to other tours', 'Ready to walk Imperial Vienna?' in B and 'try the first 2 stops free. The whole tour is €6.99.' in B
      and 'data-tp-cta="final"' in B and 'href="PM-Tours.dc.html">Explore other tours' in B)
check('real: footer download block kept (the page has no get-app band of its own)', 'class="ft3-dl"' in B and 'id="get-app"' not in B)
check('real: meta description from the record', '<meta name="description" content="Self-guided audio walking tour of imperial Vienna: 12 stops' in IV)
check('real: German page has no English template text in the new sections', all(x not in Bd for x in ('Estimated time', 'Choose your mode', 'Before you go', 'Questions about this tour', 'Ready to walk')))
ga = re.search(r'const TOUR_CTX = (.*?);\n', P['PM-GetApp']).group(1)
check('real: get-app page context only for tours on sale', json.loads(ga)['tours'] .keys() == {'imperial-vienna'} and 'tourCtx' in P['PM-GetApp'])
check('real: tour page template is shared (no tour-specific CSS selectors)', not re.search(r'imperial|harbour|long-shore|vienna-imperial', (ROOT / 'next/css/site.css').read_text().split('Task 09')[-1]))

# ================================================================================================ fixtures
fcat, F = gen(FIX, CONTENT)
HL, LS = body(F['PM-Tour-Harbour-Lights']), body(F['PM-Tour-Long-Shore-Walk'])
LSd = body(F['de/PM-Tour-Long-Shore-Walk'])
check('fixtures: harbour-lights map drawn from coordinates and route geometry', 'class="tp-map"' in HL and HL.count('class="tp-map-br"') == 3 and 'tp-map-core' in HL and 'no street map' in HL)
check('fixtures: harbour-lights optional routes: 2 detours + 1 alternative, each a card', HL.count('class="tp-br tp-br-detour"') == 2 and HL.count('class="tp-br tp-br-alternative"') == 1)
check('fixtures: detours not added to the stop count (7 stops; 3 optional stops shown apart)', '7 stops. A story between most of them.' in HL and '>3 optional stops<' in HL and 'not counted in the 7 stops' in HL)
check('fixtures: route meta counts unique stories, not occurrences', '>2 walking stories<' in HL)
check('fixtures: branch points by stop number and name', 'Leaves and returns at</dt><dd>02 Lighthouse Steps' in HL and 'Leaves after</dt><dd>05 Fish Market' in HL and 'Rejoins at</dt><dd>06 Clock Tower' in HL)
check('fixtures: a repeated story is marked as also on the main route', "The lighthouse keeper’s ledger (also on the main route)" in HL or "The lighthouse keeper's ledger (also on the main route)" in HL)
check('fixtures: proposed extra time hidden on the fictional site, provisional distance shown', '+350 m walking' in HL and '12 min' not in HL)
check('fixtures: micro-stop compact and unnumbered, flexible stop tagged', 'class="it-micro"' in HL and 'Old Mint' in HL and 'it-flex">Flexible<' in HL)
check('fixtures: detour pointers in the itinerary link to their cards', 'href="#branch-lantern-cellars"' in HL and 'id="branch-lantern-cellars"' in HL)
check('fixtures: visible reference price and promotion where the record displays them', '<s><span class="sr">Regular price: </span>€11.99</s>' in HL and 'tp-promo' in HL)
check('fixtures: 30 numbered stops, circular lead', all(f'id="stop-{i:02d}"' in LS for i in range(1, 31)) and 'id="stop-31"' not in LS and 'Starts and ends at Shore Gate.' in LS)
check('fixtures: 30-stop itinerary in two columns, story notes collapsible', 'class="it it-long"' in LS and 'class="btn btn-line it-toggle"' in LS and '"compact": true' in F['PM-Tour-Long-Shore-Walk'])
check('fixtures: story told twice counted once (7 walking stories)', '>7 walking stories<' in LS)
check('fixtures: custom mode names, descriptions and measured length in EN and DE', all(x in LS for x in ('<b>Quick look</b>', '<b>Deep dive</b>', '1 h 02 min 05 s', 'Narration length is measured audio')) and '<b>Kurzer Blick</b>' in LSd)
check('fixtures: CHF price in both languages, 4 phones, 3 free stops', 'CHF 14.90' in LS and '14,90 CHF' in LSd and 'Covers 4 phones' in LS and 'Try 3 stops free in the app' in LS)
check('fixtures: Q&A confirmed and available: feature shown; GPS feature shown', 'Ask your guide' in LS and 'Starts where you are' in LS)
check('fixtures: highlights from the record', 'id="highlights"' in LS and 'Fictional highlight: 30 stops, back to where you started.' in LS)
check('fixtures: recorded sample player (file, duration, transcript, kind)', 'src="/assets/audio/long-shore-sample.wav"' in LS and 'data-dur="6"' in LS and 'class="tp-tr"' in LS
      and 'Recorded narration from this tour' in LS and 'role="progressbar"' in LS and 'id="tp-audio"' in LS)
check('fixtures: recorded sample replaces the device-voice phone', 'class="tp-listen-media"' not in LS and 'class="tp-listen-media"' in HL)
check('fixtures: device-voice demo labelled as not the narration', 'Device-voice demonstration · not the recorded narration' in HL)
rel = re.findall(r'href="(PM-Tour-[\w-]+)\.dc\.html"', sec(F['PM-Tour-Long-Shore-Walk'], 'related'))
check('fixtures: editorial related tour first, then same destination, at most 3, never itself', rel[:1] == ['PM-Tour-Merchants-And-Mints'] and len(rel) == 3 and 'PM-Tour-Long-Shore-Walk' not in rel
      and 'PM-Tour-Harbour-Lights' in rel, rel)
paused = {t['slug'] for t in fcat.tours if t['availability'] != 'available' or t['publication'] != 'published'}
allrel = [x for n, h in F.items() if n.startswith('PM-Tour-') for x in re.findall(r'href="PM-Tour-([\w-]+)\.dc\.html"', sec(h, 'related'))]
check('fixtures: related tours never paused, coming soon, draft or archived', allrel and not ({x.lower() for x in allrel} & {p.replace('-', '-') for p in paused}), set(allrel) & paused)
GM = body(F['PM-Tour-Greywater-Mills'])
check('fixtures: paused tour: no purchase action, no bar, price shown inactive, other tours offered', 'data-tp-cta' not in GM and 'id="tp-bar"' not in GM and 'tp-price is-off' in GM
      and 'Greywater Mills is paused for now' in GM and 'href="PM-Tours.dc.html?city=greywater"' in GM)
EA = body(F['PM-Tour-Elm-Avenue'])
check('fixtures: one mode only: no mode table; time from the record', 'class="tp-modes"' not in EA and 'Estimated time' in EA)
check('fixtures: one phone, one free stop', 'Covers one phone' in EA and 'Try stop 1 free in the app' in EA)
PA = body(F['PM-Tour-Port-Aster-After-Dark'])
check('fixtures: no free preview: "Get the app", FAQ says no preview, no "free" stop tag', 'data-tp-cta="hero">Get the app</a>' in PA and 'No. This tour has no free preview.' in PA and 'rt-free' not in PA)
check('fixtures: several narration languages', 'English, French, Italian' in PA)
LT = body(F['PM-Tour-Long-Title-Walk'])
check('fixtures: no audio sample: no listen section, secondary action to the route', 'id="listen"' not in LT and 'href="#route">See the route</a>' in LT)
check('fixtures: long titles wrap (no truncation markup)', 'text-overflow' not in (ROOT / 'next/css/site.css').read_text().split('Task 09')[-1])
KG = body(F['PM-Tour-Kiyora-Gardens'])
check('fixtures: JPY price without minor digits', re.search(r'<p class="tp-price"><b>¥[\d,]+</b>', KG))
MM = body(F['PM-Tour-Merchants-And-Mints'])
check('fixtures: Q&A not available: no Q&A feature; circular start and finish FAQ', 'Ask your guide' not in MM and 'data-faq="start"' in MM and 'data-faq="end"' not in MM and 'Where does the tour start and finish?' in MM)
check('fixtures: every tour page comes from the one template', all('id="next-step"' in h for n, h in F.items() if n.startswith(('PM-Tour-', 'de/PM-Tour-'))))
check('fixtures: no unresolved tokens or "None" in tour pages', not any(re.search(r'(?<!\{)\{[a-z][\w.]*\}(?!\})|>None<|\bNone\b(?! needed)', body(h)) for n, h in F.items() if 'PM-Tour-' in n))

# ================================================================================================ handoff demonstration
hcat, H = gen(HAND, CONTENT)
HV = body(H['PM-Tour-Vienna-Imperial-City-90'])
check('handoff: only the tour page is rendered (two languages)', sorted(H) == ['PM-Tour-Vienna-Imperial-City-90', 'de/PM-Tour-Vienna-Imperial-City-90'], sorted(H))
check('handoff: demonstration note and proposed markers', 'tp-demo-note' in HV and HV.count('class="tp-prop"') >= 12)
check('handoff: proposed title, no price, no purchase action, no bar', 'Habsburg Vienna, the Family Business' in HV and 'Not announced yet' in HV and 'data-tp-cta' not in HV and 'id="tp-bar"' not in HV)
check('handoff: 90-minute estimate and measured core-route audio per mode', 'Estimated time for the whole experience: 1 h 30.' in HV and all(x in HV for x in ('48 min 53 s', '54 min 08 s', '58 min')))
check('handoff: 2.0 km core route, 9 core stops incl. 1 brief stop, 3 optional stops', '2.0 km core route' in HV and '9 core stops.' in HV and 'plus 1 brief stop' in HV and '>3 optional stops<' in HV)
txt = re.sub(r'<svg.*?</svg>', '', HV, flags=re.S)
check('handoff: 25 unique stories, never the 27 occurrences', '25 walking stories' in HV and not re.search(r'\b27\b', re.sub(r'<[^>]+>', ' ', txt)))
check('handoff: stop names not supplied stay unlisted', '7 more stops on the core route; names not listed yet' in HV)
check('handoff: three optional detours with route distance and route time only', all(x in HV for x in ('Augustinian Church', "Mozart's Apartment", 'Empress Elisabeth Monument',
      '+241 m walking', 'about +4 min on foot', '+426 m walking', 'about +6 min on foot', '+626 m walking', 'about +10 min on foot')) and HV.count('Not specified yet') == 3)
check('handoff: Q&A disabled: not advertised; English narration only', 'Ask your guide' not in HV and '<dt>Narration</dt><dd>English<' in HV)
check('handoff: no map (no verified coordinates or geometry)', 'tp-map' not in HV)
real_ids = {t['id'] for t in cat.tours}
check('handoff: not in the real catalogue', 'vienna-imperial-city-90' not in real_ids and not any('Habsburg Vienna' in h for h in P.values()))


def leak(c):
    t = rd(HAND, 'tours/vienna-imperial-city-90.json')
    wr(c, 'tours/vienna-imperial-city-90.json', t)


tmp = Path(tempfile.mkdtemp()); shutil.copytree(CONTENT, tmp / 'c'); leak(tmp / 'c')
lc, _ = generate.load(tmp / 'c')
check('isolation: a handoff record copied into production content fails validation', any(i.field in ('proposed_handoff', 'demonstration') for i in lc.errors()), [str(i) for i in lc.errors()][:2])
shutil.rmtree(tmp)

# ================================================================================================ mutations
def qa_confirmed(c):
    t = rd(c, 'tours/harbour-lights.json'); t['qa'] = {'status': 'confirmed', 'available': True}
    t['features'].append({'id': 'qa', 'status': 'confirmed'}); wr(c, 'tours/harbour-lights.json', t)


def qa_unknown(c):
    t = rd(c, 'tours/harbour-lights.json'); t['qa'] = {'status': 'unknown'}
    t['features'].append({'id': 'qa', 'status': 'confirmed'}); wr(c, 'tours/harbour-lights.json', t)


_, M = mutate(qa_confirmed)
check('mutation: Q&A confirmed → "Ask your guide" feature', 'Ask your guide' in body(M['PM-Tour-Harbour-Lights']))
_, M = mutate(qa_unknown)
check('mutation: Q&A unknown → feature listed in the record is still hidden', 'Ask your guide' not in body(M['PM-Tour-Harbour-Lights']))


def free_tour(c):
    t = rd(c, 'tours/old-town-vellen.json'); t['commercial'].update({'free': True, 'price': {'amount_minor': 0}})
    t['commercial'].pop('reference_price', None); t['commercial'].pop('promotion', None); wr(c, 'tours/old-town-vellen.json', t)


_, M = mutate(free_tour)
OV = body(M['PM-Tour-Old-Town-Vellen'])
check('mutation: a deliberately free tour says so, and no "pay to continue" preview line', 'The whole tour is free.' in OV and 'price-free' in OV and 'you pay only to continue' not in OV)


def one_tour(c):
    """Every other tour on sale is paused: they keep their pages but are never related tours."""
    for f in (c / 'tours').glob('*.json'):
        t = rd(c, f'tours/{f.name}')
        if t['id'] != 'harbour-lights' and t['availability'] == 'available':
            t['availability'] = 'temporarily_unavailable'
            wr(c, f'tours/{f.name}', t)


_, M = mutate(one_tour)
check('mutation: the only tour on sale: no related section, contextual links remain', 'id="related"' not in body(M['PM-Tour-Harbour-Lights'])
      and 'href="PM-Tours.dc.html">Explore other tours' in body(M['PM-Tour-Harbour-Lights']))


def no_art(c):
    t = rd(c, 'tours/old-town-vellen.json'); t.pop('art', None); wr(c, 'tours/old-town-vellen.json', t)
    d = rd(c, 'destinations/vellenstadt.json'); d['card_art'] = {'status': 'in_preparation'}; d.get('stamp', {}).pop('art', None)
    wr(c, 'destinations/vellenstadt.json', d)


_, M = mutate(no_art)
fallback = (CONTENT / 'media/fallback/destination.svg').read_text().strip()[:120]
check('mutation: no tour or destination artwork → the generic artwork in the hero stamp', fallback in body(M['PM-Tour-Old-Town-Vellen']))


def unknown_branch(c):
    t = rd(c, 'tours/harbour-lights.json')
    t['route']['branches'][1].pop('leaves'); t['route']['branches'][1].pop('rejoins'); wr(c, 'tours/harbour-lights.json', t)


_, M = mutate(unknown_branch)
check('mutation: a detour without branch points: card says so, no itinerary pointer', 'Not specified yet' in body(M['PM-Tour-Harbour-Lights'])
      and 'href="#branch-sail-loft"' not in body(M['PM-Tour-Harbour-Lights']))


def proposed_on_fixture(c):
    t = rd(c, 'tours/harbour-lights.json'); t['distance'] = {'status': 'proposed', 'metres': 9999}; wr(c, 'tours/harbour-lights.json', t)


try:
    _, M = mutate(proposed_on_fixture)
    check('mutation: a proposed value is never shown outside the handoff demonstration', '10.0 km' not in body(M['PM-Tour-Harbour-Lights']) and 'tp-prop' not in body(M['PM-Tour-Harbour-Lights']))
except AssertionError:
    check('mutation: a proposed value is never shown outside the handoff demonstration (rejected by validation)', True)

# ================================================================================================ report
w = max(len(n) for n, _, _ in res)
for n, ok, d in res:
    print(('PASS  ' if ok else 'FAIL  ') + n.ljust(w) + ('' if ok else '  ' + d))
f = sum(1 for _, ok, _ in res if not ok)
print(f'{len(res)} checks, {len(res) - f} passed, {f} failed')
sys.exit(1 if f else 0)
