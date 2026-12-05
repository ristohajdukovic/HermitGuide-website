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
# Task 11: glossary terms ("Estimated duration", "Listening time", "audio sample") and locale units (no-break space
# between number and unit, "1 h 30 min", "54 min 8 s"). Each check below keeps its purpose; where it compares exact
# text, the Task 11 wording is expected for Task 11 sources and the earlier wording otherwise.
T11 = (CONTENT / 'copy').is_dir()
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX, HAND = ROOT / 'fixtures/content', ROOT / 'fixtures/handoff'
CSS = ROOT / ('next/css/site.css' if (ROOT / 'next/css/site.css').exists() else 'src/css/site.css')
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
check('real: hero facts (estimated time, stops, distance, narration)', all(x in B for x in (('<dt>Estimated duration</dt><dd>1\u00a0h\u00a030 – 2\u00a0h\u00a030\u00a0min</dd>' if T11 else '<dt>Estimated time</dt><dd>1 h 30 – 2 h 30</dd>'), '<dt>Stops</dt><dd>12</dd>', ('<dt>Distance</dt><dd>6.1\u00a0km</dd>' if T11 else '<dt>Distance</dt><dd>6.1 km</dd>'), '<dt>Narration</dt><dd>English, German</dd>')))
check('real: modes table shows estimates only (audio length unknown: no narration column)', 'class="tp-modes"' in B and all(f'<b>{m}</b>' in B for m in ('Short', 'Balanced', 'Full'))
      and (('Listening time' not in B and '>1\u00a0h\u00a030\u00a0min<' in B and '>2\u00a0h\u00a030\u00a0min<' in B) if T11 else ('Narration length' not in B and '>1 h 30<' in B and '>2 h 30<' in B)))
check('real: no "Proposed" marker or proposed value on the real site', 'tp-prop' not in ''.join(P.values()) and 'tp-demo-note' not in ''.join(P.values()))
check('real: 12 numbered stops with stable anchors', all(f'id="stop-{i:02d}"' in B for i in range(1, 13)) and 'id="stop-13"' not in B)
anchors = set(re.findall(r'href="PM-Tour-Imperial-Vienna\.dc\.html#(story-\d\d-\d\d)"', ''.join(P.values())))
check('real: every story link elsewhere on the site still lands on the tour page', anchors and all(f'id="{a}"' in B for a in anchors), sorted(anchors))
check('real: walking story excerpt from the story record (no invented text)', 'In 1781 Mozart left the service' in B)
check('real: unconfirmed detours stay hidden (no optional-routes section, no detour count)', 'id="detours"' not in B and 'detour' not in sec(IV, 'route').lower())
check('real (09.1): route facts do not repeat the hero distance or the stop count', '6.1 km' not in sec(IV, 'route') and re.findall(r'<ul class="tp-meta">(.*?)</ul>', B)[0].count('<li>') == 2)
IT = re.search(r'<ol class="[^"]*" id="itinerary">.*?</ol>', B, re.S).group(0)
check('real (09.1): 12-stop itinerary opens as an overview: stops 1–3, a summary row, stop 12; whole list in the page', IT.count(' it-rep"') == 4 and IT.count('class="rt-stop') == 12 and 'id="stop-12"' in B and 'class="rt-stop it-stop it-rep" id="stop-12"' in B
      and '8 more stops and 8 walking stories' in B and 'id="it-toggle"' in B and 'Show complete itinerary (12 stops)' in IV and '"compact": true' in IV)
check('real (09.1): German overview and button', '8 weitere Stationen und 8 Geschichten unterwegs' in Bd and 'Vollständige Route zeigen (12 Stationen)' in IVd)
check('real (09.1): route heading from story positions (8 of 11 gaps: "most")', '12 stops. A story between most of them.' in B)
_cap10 = ("This demonstration uses your device's voice to illustrate the listening experience. It is not the finished narration.",
          'This demonstration uses your device&#x27;s voice to illustrate the listening experience. It is not the finished narration.')
check('real (09.1): device-voice demonstration worded as an illustration, not narration (EN, DE)',
      ("An illustration of how the audio tour works, using your device's voice. This is not the finished narration." in B or any(c in B for c in _cap10))   # Task 10 §6 shared caption
      and ('Das ist nicht die fertige Erzählung.' in Bd or 'Sie ist nicht die fertige Erzählung.' in Bd) and 'How the audio tour works' in B)
BAN = ['Stories at every stop', 'may be left out of shorter modes', 'Prepared side trips', 'map play without data', 'Starts where you are', 'Geschichten an jeder Station',
       'in kürzeren Modi entfallen', 'Vorbereitete Abstecher', 'Karte laufen ohne', 'Startet dort, wo du bist']
check('real (09.1): no unsupported generic route or feature claims on tour pages (EN, DE)', not [x for n, h in P.items() if 'PM-Tour-' in n for x in BAN if x in body(h)])
check('real (09.1): Help answers step-free generally, without the old assurance (EN, DE)', 'Accessibility information varies by tour.' in P['PM-FAQ'] and 'avoids steps' not in ''.join(P.values())
      and 'Die Angaben zur Barrierefreiheit unterscheiden sich von Tour zu Tour.' in P['de/PM-FAQ'] and 'meidet der Weg' not in ''.join(P.values()))
check('real (09.1): tour, Help and destination pages agree on accessibility (no step-free claim anywhere)', not [n for n, h in P.items() if re.search(r'step-free route\?</span>.{0,200}Yes', h, re.S)]
      and 'step-free' not in body(P['PM-City-Vienna']).lower() and "We don't have verified accessibility information" in B)
check('real (09.1): no evening assurance left on Help or the destination page', 'so the walk also works in the evening' not in ''.join(P.values()) and 'funktioniert der Spaziergang auch am Abend' not in ''.join(P.values()))
check('real: conversational questions not advertised (Q&A provisional)', 'Ask your guide' not in B and 'feature-qa' not in B)
check('real: features list only what no other section shows (offline); stops, stories and pace are not repeated', 'Listen offline' in sec(IV, 'included') and 'stories between' not in sec(IV, 'included')
      and 'Your pace' not in sec(IV, 'included') and sec(IV, 'included').count('<li>') == 1)
check('real: accessibility unknown stays unknown', "We don't have verified accessibility information" in B and 'step-free' not in B.lower())
check('real: practical start, access, finish and tickets from the records; no derived internet row', all(x in B for x in ('Outside the Vienna State Opera', 'On Opernring, by U-Bahn Karlsplatz', 'Heldenplatz, a short walk back to the Opera.', 'None needed. The walk stays outside.'))
      and '>Internet<' not in sec(IV, 'practical'))
check('real (09.1): generated questions only where nothing else on the page answers them: purchase, try, tickets; then the evening question',
      faq_ids(IV) == ['buy', 'try', 'tickets'] and 'Can I walk it in the evening?' in B and 4 <= sec(IV, 'faq').count('<details') <= 6, faq_ids(IV))
check('real (09.1): no FAQ repeats the hero languages, the practical start and finish, or the mode table', all(x not in sec(IV, 'faq') for x in ('Which narration languages', 'Where does the tour start', 'Where does it finish', 'How much time should I allow')))
check('real (09.1): evening answer no longer promises suitability after dark (EN, DE)', "We haven't checked the route after dark" in B and 'Abends haben wir die Route nicht geprüft' in Bd)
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
check('real: tour page template is shared (no tour-specific CSS selectors)', not re.search(r'imperial|harbour|long-shore|vienna-imperial', CSS.read_text().split('Task 09')[-1]))

# ================================================================================================ fixtures
fcat, F = gen(FIX, CONTENT)
HL, LS = body(F['PM-Tour-Harbour-Lights']), body(F['PM-Tour-Long-Shore-Walk'])
LSd = body(F['de/PM-Tour-Long-Shore-Walk'])
check('fixtures: harbour-lights map drawn from coordinates and route geometry', 'class="tp-map"' in HL and HL.count('class="tp-map-br"') == 3 and 'tp-map-core' in HL and 'no street map' in HL)
check('fixtures: harbour-lights optional routes: 2 detours + 1 alternative, each a card', HL.count('class="tp-br tp-br-detour"') == 2 and HL.count('class="tp-br tp-br-alternative"') == 1)
check('fixtures: detours not added to the stop count (7 stops; 2 optional-route stops shown apart; flexible stop not double-counted)', '>2 optional stops<' in HL and 'not counted in the 7 stops' in HL
      and '<dt>Stops</dt><dd>7</dd>' in HL)
check('fixtures (09.1): brief stop not counted is labelled so', 'plus 1 brief stop, not counted' in HL and 'Brief stop, not counted' in HL)
check('fixtures (09.1): story coverage wording follows the data (2 of 6 gaps: "along the way")', '7 stops, with walking stories along the way.' in HL)
check('fixtures: route meta counts unique stories, not occurrences', '>2 walking stories<' in HL)
check('fixtures: branch points by stop number and name', 'Leaves and returns at</dt><dd>02 Lighthouse Steps' in HL and 'Leaves after</dt><dd>05 Fish Market' in HL and 'Rejoins at</dt><dd>06 Clock Tower' in HL)
check('fixtures: a repeated story is marked as also on the main route', "The lighthouse keeper’s ledger (also on the main route)" in HL or "The lighthouse keeper's ledger (also on the main route)" in HL)
check('fixtures: proposed extra time hidden on the fictional site, provisional distance shown', (('+350\u00a0m walking' in HL and '12\u00a0min' not in HL) if T11 else ('+350 m walking' in HL and '12 min' not in HL)))
check('fixtures: micro-stop compact and unnumbered, flexible stop tagged', 'class="it-micro"' in HL and 'Old Mint' in HL and 'it-flex">Flexible<' in HL)
check('fixtures: detour pointers in the itinerary link to their cards', 'href="#branch-lantern-cellars"' in HL and 'id="branch-lantern-cellars"' in HL)
check('fixtures: visible reference price and promotion where the record displays them', '<s><span class="sr">Regular price: </span>€11.99</s>' in HL and 'tp-promo' in HL)
check('fixtures: 30 numbered stops, circular lead', all(f'id="stop-{i:02d}"' in LS for i in range(1, 31)) and 'id="stop-31"' not in LS and 'Starts and ends at Shore Gate.' in LS)
check('fixtures: 30-stop itinerary: two columns when open, overview (1–3, 30) when collapsed', 'class="it it-long"' in LS and 'id="it-toggle"' in LS and re.search(r'<ol class="[^"]*" id="itinerary">.*?</ol>', LS, re.S).group(0).count(' it-rep"') == 4
      and '"compact": true' in F['PM-Tour-Long-Shore-Walk'] and '26 more stops' in LS)
check('fixtures: 5-stop itinerary shown whole, no overview button', 'id="it-toggle"' not in body(F['PM-Tour-Elm-Avenue']) and '"compact": false' in F['PM-Tour-Elm-Avenue'])
check('fixtures: story told twice counted once (7 walking stories)', '>7 walking stories<' in LS)
check('fixtures: custom mode names, descriptions and measured length in EN and DE', all(x in LS for x in ('<b>Quick look</b>', '<b>Deep dive</b>', *(('1\u00a0h 2\u00a0min 5\u00a0s', 'Listening time is measured audio') if T11 else ('1 h 02 min 05 s', 'Narration length is measured audio')))) and '<b>Kurzer Blick</b>' in LSd)
check('fixtures: CHF price in both languages, 4 phones, 3 free stops', 'CHF 14.90' in LS and '14,90 CHF' in LSd and 'Covers 4 phones' in LS and 'Try 3 stops free in the app' in LS)
check('fixtures: Q&A confirmed and available: feature shown; GPS worded without "start anywhere"', 'Ask your guide' in LS and 'GPS-triggered stories' in LS and "A stop's story starts when you reach the stop." in LS)
check('fixtures: highlights from the record', 'id="highlights"' in LS and 'Fictional highlight: 30 stops, back to where you started.' in LS)
check('fixtures (09.1): technical test audio presented as such, never as narration', 'src="/assets/audio/long-shore-sample.wav"' in LS and 'data-dur="6"' in LS and 'class="tp-tr"' in LS
      and 'Technical test audio · not narration' in LS and 'Audio player test' in LS and 'Recorded narration' not in LS and 'Hear a sample' not in LS)
check('fixtures: recorded sample replaces the device-voice phone', 'class="tp-listen-media"' not in LS and 'class="tp-listen-media"' in HL)
check('fixtures: device-voice demo labelled as not the narration', 'Device-voice demonstration · not the finished narration' in HL)
rel = re.findall(r'href="(PM-Tour-[\w-]+)\.dc\.html"', sec(F['PM-Tour-Long-Shore-Walk'], 'related'))
check('fixtures: editorial related tour first, then same destination, at most 3, never itself', rel[:1] == ['PM-Tour-Merchants-And-Mints'] and len(rel) == 3 and 'PM-Tour-Long-Shore-Walk' not in rel
      and 'PM-Tour-Harbour-Lights' in rel, rel)
paused = {t['slug'] for t in fcat.tours if t['availability'] != 'available' or t['publication'] != 'published'}
allrel = [x for n, h in F.items() if n.startswith('PM-Tour-') for x in re.findall(r'href="PM-Tour-([\w-]+)\.dc\.html"', sec(h, 'related'))]
check('fixtures: related tours never paused, coming soon, draft or archived', allrel and not ({x.lower() for x in allrel} & {p.replace('-', '-') for p in paused}), set(allrel) & paused)
GM = body(F['PM-Tour-Greywater-Mills'])
check('fixtures: paused tour: no purchase action, no bar, price shown inactive, other tours offered', 'data-tp-cta="' not in GM and 'id="tp-bar"' not in GM and 'tp-price is-off' in GM
      and 'Greywater Mills is paused for now' in GM and 'href="PM-Tours.dc.html?city=greywater"' in GM)
EA = body(F['PM-Tour-Elm-Avenue'])
check('fixtures: one mode only: no mode table; time from the record', 'class="tp-modes"' not in EA and ('Estimated duration' in EA if T11 else 'Estimated time' in EA))
check('fixtures: one phone, one free stop', 'Covers one phone' in EA and 'Try stop 1 free in the app' in EA)
PA = body(F['PM-Tour-Port-Aster-After-Dark'])
check('fixtures: no free preview: "Get the app", FAQ says no preview, no "free" stop tag', 'data-tp-cta="hero">Get the app</a>' in PA and 'No. This tour has no free preview.' in PA and 'rt-free' not in PA)
check('fixtures (09.1): generated questions stay within 6 on every tour page', all(len(faq_ids(h)) <= 6 for n, h in F.items() if 'PM-Tour-' in n))
check('fixtures: several narration languages', 'English, French, Italian' in PA)
LT = body(F['PM-Tour-Long-Title-Walk'])
check('fixtures: no audio sample: no listen section, secondary action to the route', 'id="listen"' not in LT and 'href="#route">See the route</a>' in LT)
check('fixtures: long titles wrap (no truncation markup)', 'text-overflow' not in CSS.read_text().split('Task 09')[-1])
KG = body(F['PM-Tour-Kiyora-Gardens'])
check('fixtures: JPY price without minor digits', re.search(r'<p class="tp-price"><b>¥[\d,]+</b>', KG))
MM = body(F['PM-Tour-Merchants-And-Mints'])
check('fixtures: Q&A not available: no Q&A feature; start and finish answered by the practical section, not the FAQ', 'Ask your guide' not in MM and 'data-faq="start"' not in MM
      and 'Back where you started' in MM)
check('fixtures (09.1): detour question only where detours exist, answer from the record', 'data-faq="detours"' in HL and 'They are not counted in the 7 stops.' in HL and 'data-faq="detours"' not in B)
check('fixtures: every tour page comes from the one template', all('id="next-step"' in h for n, h in F.items() if n.startswith(('PM-Tour-', 'de/PM-Tour-'))))
check('fixtures: no unresolved tokens or "None" in tour pages', not any(re.search(r'(?<!\{)\{[a-z][\w.]*\}(?!\})|>None<|\bNone\b(?! needed)', body(h)) for n, h in F.items() if 'PM-Tour-' in n))

# ================================================================================================ handoff demonstration
hcat, H = gen(HAND, CONTENT)
HV = body(H['PM-Tour-Vienna-Imperial-City-90'])
check('handoff: only the tour page is rendered (two languages)', sorted(H) == ['PM-Tour-Vienna-Imperial-City-90', 'de/PM-Tour-Vienna-Imperial-City-90'], sorted(H))
check('handoff: demonstration note and proposed markers', 'tp-demo-note' in HV and HV.count('class="tp-prop"') >= 12)
check('handoff: proposed title, no price, no purchase action, no bar', 'Habsburg Vienna, the Family Business' in HV and 'Not announced yet' in HV and 'data-tp-cta="' not in HV and 'id="tp-bar"' not in HV)
check('handoff: 90-minute estimate and measured core-route audio per mode', (('Estimated duration of the whole experience: 1\u00a0h\u00a030\u00a0min.' in HV and all(x in HV for x in ('48\u00a0min 53\u00a0s', '54\u00a0min 8\u00a0s', '58\u00a0min'))) if T11 else ('Estimated time for the whole experience: 1 h 30.' in HV and all(x in HV for x in ('48 min 53 s', '54 min 08 s', '58 min')))))
check('handoff (09.1): 9 core-route stops including 1 brief stop, never "plus" a brief stop', '<dt>Stops</dt><dd>9' in HV and 'Includes 1 brief stop' in HV and 'plus 1 brief stop' not in HV)
check('handoff (09.1): 3 optional stops, 12 possible stops in total', '>3 optional stops<' in HV and '12 possible stops in total' in HV)
check('handoff (09.1): 25 unique recordings heard at 27 points; never "25 walking stories"', '25 walking-story recordings, heard at 27 points on the route' in HV and 'walking stories' not in HV)
check('handoff (09.1): story placement unknown → neutral heading', 'Explore the route' in HV and 'A story between' not in HV)
names = ['Vienna State Opera', 'Albertina', 'Imperial Crypt at Neuer Markt', "St. Stephen's Cathedral", 'Plague Column on the Graben', 'Demel on the Kohlmarkt', 'Michaelerplatz', 'In der Burg', 'Heldenplatz']
pos = [HV.find(f'<span class="it-name">{x}</span>') for x in names]
check('handoff (09.1): the proposed route order, nine numbered entries, Demel a counted brief stop', all(x > 0 for x in pos) and pos == sorted(pos) and 'id="stop-09"' in HV
      and re.search(r'class="rt-stop it-stop is-micro[^"]*" id="stop-06"><span class="rt-n">06</span><span class="it-name">Demel on the Kohlmarkt', HV), pos)
check('handoff: three optional detours with route distance and route time only', all(x in HV for x in ('Augustinian Church', "Mozart's Apartment", 'Empress Elisabeth Monument',
      *(('+241\u00a0m walking', 'about +4\u00a0min on foot', '+426\u00a0m walking', 'about +6\u00a0min on foot', '+626\u00a0m walking', 'about +10\u00a0min on foot') if T11 else ('+241 m walking', 'about +4 min on foot', '+426 m walking', 'about +6 min on foot', '+626 m walking', 'about +10 min on foot')))) and HV.count('Not specified yet') == 3)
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

# ---- Task 09.1: count semantics, audio kinds, isolation ---------------------------------------------------------------
def errs_after(fn, src=HAND):
    tmp = Path(tempfile.mkdtemp()); c = tmp / 'c'; shutil.copytree(src, c); fn(c)
    cat_, _ = generate.load(c, base=CONTENT)
    e = [f'{i.field}' for i in cat_.errors()]
    shutil.rmtree(tmp)
    return e


def summary_mismatch(c):
    t = rd(c, 'tours/vienna-imperial-city-90.json'); t['route']['summary']['core_stops'] = 8; wr(c, 'tours/vienna-imperial-city-90.json', t)


def micro_twice(c):
    t = rd(c, 'tours/vienna-imperial-city-90.json'); t['route']['summary']['micro_stops'] = 2; wr(c, 'tours/vienna-imperial-city-90.json', t)


def total_wrong(c):
    t = rd(c, 'tours/vienna-imperial-city-90.json'); t['route']['summary']['total_stops'] = 13; wr(c, 'tours/vienna-imperial-city-90.json', t)


def recordings_gt(c):
    t = rd(c, 'tours/vienna-imperial-city-90.json'); t['route']['summary']['recordings_unique'] = 30; wr(c, 'tours/vienna-imperial-city-90.json', t)


check('counts (09.1): declared core stops below the listed stops is rejected', 'route.summary.core_stops' in errs_after(summary_mismatch))
check('counts (09.1): declared brief stops that disagree with the list are rejected', 'route.summary.micro_stops' in errs_after(micro_twice))
check('counts (09.1): total = core + optional (+ uncounted brief stops), otherwise rejected', 'route.summary.total_stops' in errs_after(total_wrong))
check('counts (09.1): occurrences below unique recordings are rejected', 'route.summary.story_occurrences' in errs_after(recordings_gt))


def micro_counted(c):
    t = rd(c, 'tours/harbour-lights.json'); t['route']['micro_in_count'] = True; wr(c, 'tours/harbour-lights.json', t)


_, M = mutate(micro_counted)
MH = body(M['PM-Tour-Harbour-Lights'])
check('counts (09.1): the same tour with its brief stop counted: 8 stops, numbered brief stop, "Includes 1 brief stop"', '<dt>Stops</dt><dd>8</dd>' in MH and 'Includes 1 brief stop' in MH
      and 'brief stop, not counted' not in MH and re.search(r'is-micro[^"]*" id="stop-\d\d"><span class="rt-n">\d\d</span><span class="it-name">Old Mint', MH))


def test_audio_in_production(c):
    t = rd(c, 'tours/imperial-vienna.json')
    t['audio_sample'] = {'status': 'provisional', 'kind': 'test', 'src': 'fallback/destination.svg', 'language': 'en'}
    wr(c, 'tours/imperial-vienna.json', t)


check('isolation (09.1): technical test audio is rejected in production content', 'audio_sample.kind' in errs_after(test_audio_in_production, CONTENT))


def recorded(c):
    t = rd(c, 'tours/long-shore-walk.json'); t['audio_sample']['kind'] = 'recorded'; t['audio_sample'].pop('duration_seconds'); t['audio_sample'].pop('transcript')
    wr(c, 'tours/long-shore-walk.json', t)


_, M = mutate(recorded)
ML = body(M['PM-Tour-Long-Shore-Walk'])
check('audio (09.1): recorded kind labelled from the record; no duration or transcript claimed without media data', (('Recorded narration from this tour' in ML and 'Listen to an audio sample' in ML) if T11 else ('Recorded narration from this tour' in ML and 'Hear a sample' in ML))
      and 'data-dur="0"' in ML and 'class="tp-tr"' not in ML)


def representative(c):
    t = rd(c, 'tours/long-shore-walk.json'); t['audio_sample']['kind'] = 'representative'; wr(c, 'tours/long-shore-walk.json', t)


_, M = mutate(representative)
check('audio (09.1): representative recording says it is not from this tour', 'Representative recording, not from this tour' in body(M['PM-Tour-Long-Shore-Walk']))

SITE = ROOT / 'site'
if (SITE / 'sitemap.xml').exists():
    sm = (SITE / 'sitemap.xml').read_text()
    check('isolation (09.1): production sitemap has no preview, fixture or handoff URL', '/preview/' not in sm and 'vienna-imperial-city-90' not in sm and 'long-shore' not in sm)
    prod = [f for f in SITE.rglob('*.html') if '/preview/' not in str(f)]
    blob = ''.join(f.read_text(errors='ignore') for f in prod)
    check('isolation (09.1): no proposed or fictional tour, test audio or demo coordinates in the default site (pages, search, placements)',
          not any(x in blob for x in ('Habsburg Vienna', 'vienna-imperial-city-90', 'Long Shore', 'long-shore-sample', 'Harbour Lights', '-48.49')) and not (SITE / 'assets/audio').exists())
    pv = [f for f in (SITE / 'preview').rglob('index.html')]
    check('isolation (09.1): every preview page (real, fixtures, handoff) is noindex', pv and all('noindex' in f.read_text(errors='ignore') for f in pv), len(pv))
    dest = (SITE / 'cities/vienna/index.html').read_text() if (SITE / 'cities/vienna/index.html').exists() else ''
    check('isolation (09.1): Vienna destination counts unaffected by the handoff tour', 'Habsburg' not in dest)

# ================================================================================================ report
w = max(len(n) for n, _, _ in res)
for n, ok, d in res:
    print(('PASS  ' if ok else 'FAIL  ') + n.ljust(w) + ('' if ok else '  ' + d))
f = sum(1 for _, ok, _ in res if not ok)
print(f'{len(res)} checks, {len(res) - f} passed, {f} failed')
sys.exit(1 if f else 0)
