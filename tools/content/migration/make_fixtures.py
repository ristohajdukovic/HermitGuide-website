#!/usr/bin/env python3
"""Write the isolated Task 03 fixture dataset (fictional places, tours and stories) to fixtures/content/."""
import json, shutil
from pathlib import Path

R = Path('/home/claude/hermitguide-website')
F = R / 'fixtures/content'
shutil.rmtree(F, ignore_errors=True)
F.mkdir(parents=True)


def wj(path, data):
    p = F / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def L(en, de=None):
    return {'en': en, 'de': de if de is not None else en}


FX = {'fixture': True}
wj('site.json', {
    '_doc': 'FIXTURE DATASET: fictional, for structural tests only. Never copy records from here into the real catalogue.',
    'dataset': 'fixture',
    'routes': {'tour': {'path': '/tours/{slug}/', 'script': 'tour-{slug}', 'canvas_prefix': 'PM-Tour-', 'template': 'tour.dc.html'},
               'destination': {'path': '/cities/{slug}/', 'script': 'city-{slug}', 'canvas_prefix': 'PM-City-', 'template': 'destination.dc.html'}},
    'duration_buckets': [{'id': 'd1', 'label': 'filter.duration.under_1h', 'max': 59},
                         {'id': 'd2', 'label': 'filter.duration.1_2h', 'min': 60, 'max': 120},
                         {'id': 'd3', 'label': 'filter.duration.over_2h', 'min': 121}],
    'price_filters': [{'id': 'free'}, {'id': 'u10', 'label': 'filter.price.under', 'currency': 'EUR', 'below_minor': 1000}]})
wj('countries.json', [
    {**FX, 'id': 'northmark', 'code': 'NM', 'name': L('Northmark', 'Nordmark')},
    {**FX, 'id': 'vellen', 'code': 'VL', 'name': L('Vellen Lake Republic', 'Republik Vellensee')},
    {**FX, 'id': 'asterra', 'code': 'AS', 'name': L('Asterra')}])
wj('themes.json', [
    {**FX, 'id': 'history', 'name': L('History', 'Geschichte')}, {**FX, 'id': 'food', 'name': L('Food & drink', 'Essen & Trinken')},
    {**FX, 'id': 'nature', 'name': L('Nature', 'Natur')}, {**FX, 'id': 'music', 'name': L('Music', 'Musik')},
    {**FX, 'id': 'art', 'name': L('Art', 'Kunst')}, {**FX, 'id': 'nightlife', 'name': L('Nightlife', 'Nachtleben')}])

CARD = ['vienna', 'prague', 'bratislava', 'budapest', 'ljubljana', 'zagreb', 'krakow']
STAMP = ['imperial-vienna', 'smells-of-vienna', 'dark-history-of-vienna', 'coffee-houses-of-vienna', 'gardens-and-parks-of-vienna', 'music-of-vienna']
DESTS = [  # id, name en, name de, country, code, card art, has page copy
    ('port-aster', 'Port Aster', 'Port Aster', 'northmark', 'PAS', 0),
    ('elmbridge', 'Elmbridge', 'Ulmenbrück', 'northmark', 'ELM', 1),
    ('oldmere', 'Oldmere', 'Altmeer', 'northmark', 'OLD', 2),
    ('vellenstadt', 'Vellenstadt', 'Vellenstadt', 'vellen', 'VEL', 3),
    ('saint-aubrelle', 'Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans', 'Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans', 'vellen', 'SAB', 4),
    ('kiyora', 'Kiyora', 'Kiyora', 'asterra', 'KIY', 5)]
for i, (did, en, de, country, code, art) in enumerate(DESTS):
    rec = {**FX, 'id': did, 'slug': did, 'code': code, 'country': country, 'publication': 'published', 'order': (i + 1) * 10,
           'name': L(en, de), 'card_art': f'cards/{CARD[art]}.svg',
           'search_keywords': L(f'{did.replace("-", " ")} {en.lower()} fixture', f'{did.replace("-", " ")} {de.lower()} fixture')}
    if did != 'oldmere':
        rec['local_name'] = de if did == 'elmbridge' else en
        rec['stamp'] = {'art': f'cards/{CARD[art]}.svg', 'issued': 2027}
        rec['page'] = {
            'hero_title': L(f'{en}, story by story.', f'{de}, Geschichte für Geschichte.'),
            'hero_lead': L(f'Fictional demonstration destination {en}. Every word on this page is test data.',
                           f'Fiktives Demonstrationsziel {de}. Jedes Wort auf dieser Seite ist Testinhalt.'),
            'tours_heading': L('Pick your walk.', 'Such dir deinen Spaziergang aus.')}
    wj(f'destinations/{did}.json', rec)

# stops: two shared landmarks in Port Aster ------------------------------------------------------------------------------
def stops(did, names, extra=None):
    out = []
    for i, n in enumerate(names):
        s = {**FX, 'id': f'{did}-{n.lower().replace(" ", "-").replace(".", "").replace("’", "")}', 'destination': did,
             'name': L(n), 'coordinates': {'status': 'unknown'}}
        if i == 0:
            s.update({'street': L(f'{n} Square', f'{n}-Platz')})
        out.append(s)
    wj(f'stops/{did}.json', out)
    return [s['id'] for s in out]


ST = {d[0]: stops(d[0], [f'{d[1][:14].strip("-")} Stop {k}' for k in 'ABCDEFGHIJ']) for d in DESTS}
ST['port-aster'] = stops('port-aster', ['Harbour Gate', 'Lighthouse Steps', 'Rope Walk', 'Customs House', 'Fish Market', 'Old Mint',
                                        'Clock Tower', 'Lantern Lane', 'Sailmakers Yard', 'North Pier'])

# stories: one told on two tours -----------------------------------------------------------------------------------------------
stories = [
    {**FX, 'id': 'the-lighthouse-keepers-ledger', 'destination': 'port-aster', 'publication': 'published', 'availability': 'available',
     'title': L('The lighthouse keeper’s ledger', 'Das Logbuch des Leuchtturmwärters'),
     'excerpt': L('A fictional keeper wrote down every ship for forty years. This is test text for the fixture catalogue.',
                  'Ein erfundener Wärter notierte vierzig Jahre lang jedes Schiff. Dies ist Testtext für den Fixture-Katalog.')},
    {**FX, 'id': 'salt-and-silver', 'destination': 'port-aster', 'publication': 'published', 'availability': 'available', 'title': L('Salt and silver', 'Salz und Silber')},
    {**FX, 'id': 'the-mint-that-melted', 'destination': 'port-aster', 'publication': 'published', 'availability': 'available', 'title': L('The mint that melted', 'Die Münze, die schmolz')},
    {**FX, 'id': 'a-bridge-of-elms', 'destination': 'elmbridge', 'publication': 'published', 'availability': 'available', 'title': L('A bridge of elms', 'Eine Brücke aus Ulmen')},
    {**FX, 'id': 'snow-on-the-river', 'destination': 'vellenstadt', 'publication': 'published', 'availability': 'available', 'title': L('Snow on the river', 'Schnee auf dem Fluss')},
    {**FX, 'id': 'the-cormorant-census', 'destination': 'saint-aubrelle', 'publication': 'published', 'availability': 'available', 'title': L('The cormorant census', 'Die Kormoranzählung')},
    {**FX, 'id': 'tea-at-the-third-bell', 'destination': 'kiyora', 'publication': 'published', 'availability': 'available', 'title': L('Tea at the third bell', 'Tee zur dritten Glocke')},
    {**FX, 'id': 'a-story-still-in-draft', 'destination': 'kiyora', 'publication': 'draft', 'availability': 'available', 'title': L('A story still in draft', 'Eine Geschichte im Entwurf')},
    {**FX, 'id': 'the-flooded-cellar', 'destination': 'oldmere', 'publication': 'published', 'availability': 'coming_soon', 'title': L('The flooded cellar', 'Der geflutete Keller')}]
wj('stories/fixture.json', stories)

DEMO = {'sentences': {'en': ['This is a fictional demonstration stop.', 'Nothing here describes a real place.'],
                      'de': ['Dies ist eine fiktive Demonstrationsstation.', 'Nichts hier beschreibt einen echten Ort.']}}
MODES3 = [{'id': 'short', 'minutes': 75}, {'id': 'balanced', 'minutes': 105}, {'id': 'full', 'minutes': 140}]


def route(did, n, stories=(), circular=False, detours=()):
    ids = ST[did][:n]
    entries = []
    for i, sid in enumerate(ids):
        entries.append({'stop': sid})
        for (after, story) in stories:
            if after == i and i < n - 1:
                entries.append({'story': story})
        for (after, title) in detours:
            if after == i and i < n - 1:
                entries.append({'detour': {'title': L(title, title + ' (DE)')}})
    if circular:
        entries.append({'stop': ids[0]})
    return {'type': 'circular' if circular else 'point_to_point', 'entries': entries}


def tour(tid, did, order, title, themes, av='available', price=None, cur='EUR', ref=None, promo=None, devices=2, preview=2,
         langs=('en',), lang_status='confirmed', modes=MODES3, metres=4200, n=6, stories=(), circular=False, detours=None,
         subtitle=None, description=None, demo=True, art=None, pub='published', features=('stops-stories', 'pace', 'detours', 'offline'), code=None):
    t = {**FX, 'id': tid, 'slug': tid, 'code': code or ''.join(w[0] for w in tid.split('-')[:3]).upper().ljust(2, 'X')[:3],
         'order': order, 'publication': pub, 'availability': av, 'destination': did, 'themes': list(themes),
         'title': L(title, title + ' (DE)' if not title.endswith(')') else title),
         'summary': L(f'Fictional demonstration tour in {dict((d[0], d[1]) for d in DESTS)[did]}.',
                      f'Fiktive Demonstrationstour in {dict((d[0], d[2]) for d in DESTS)[did]}.')}
    if art is not False:
        t['art'] = f'stamps/{STAMP[order // 10 % 6]}.svg' if art is None else art
    if subtitle:
        t['subtitle'] = L(subtitle, subtitle + ' (DE)')
    if description:
        t['description'] = L(description, description + ' (DE)')
    if av == 'coming_soon':
        lang_status = 'unannounced' if lang_status == 'confirmed' else lang_status
        t.update({'commercial': {'price_status': 'unannounced'}, 'preview': {'status': 'unknown'},
                  'narration': {'status': lang_status, **({'languages': list(langs)} if lang_status == 'planned' else {})},
                  'durations': {'status': 'unknown'}, 'distance': {'status': 'unknown'}, 'detours': {'status': 'unknown'}})
        return t
    com = {'price_status': 'announced', 'currency': cur, 'purchase_unit': 'tour', 'price': {'amount_minor': price},
           'entitlement': {'devices': devices}}
    if ref:
        com['reference_price'] = {'amount_minor': ref, 'kind': 'regular'}
    if promo:
        com['promotion'] = promo
    t.update({'issued': 2027, 'commercial': com,
              'preview': {'status': 'confirmed', 'stops': preview} if preview else {'status': 'none'},
              'narration': {'status': 'confirmed', 'languages': list(langs)},
              'durations': {'status': 'provisional', 'modes': modes} if modes else {'status': 'unknown'},
              'distance': {'status': 'provisional', 'metres': metres} if metres else {'status': 'unknown'},
              'detours': detours or {'status': 'unknown'},
              'features': list(features), 'route': route(did, n, stories, circular, (detours or {}).get('_entries', ())),
              'practical': {'start': L('Starts at the first fictional stop.', 'Start an der ersten fiktiven Station.'),
                            'end': L('Ends at the last fictional stop.', 'Ende an der letzten fiktiven Station.')}})
    t['detours'].pop('_entries', None)
    t['seo_description'] = L('Fictional demonstration tour: {tour.stops} stops.', 'Fiktive Demonstrationstour: {tour.stops} Stationen.')
    if demo:
        t['demo'] = DEMO
    return t


LONG = 'The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster'
T = [
    # Port Aster: 6 tours, shared landmarks and a shared story, EUR, discount, long title, circular route, confirmed detours
    tour('harbour-lights', 'port-aster', 10, 'Harbour Lights', ['history', 'nature'], price=899, ref=1199, promo={'label': 'launch', 'start': '2027-01-01', 'end': None},
         langs=('en', 'de'), n=8, stories=((0, 'the-lighthouse-keepers-ledger'), (2, 'salt-and-silver')), subtitle='Ships, Salt and Signal Fires',
         description='A fictional walk from the Harbour Gate to the North Pier.',
         detours={'status': 'confirmed', 'items': [{'title': 'Lantern Lane cellars'}, {'title': 'Sailmakers loft'}],
                  '_entries': ((1, 'Lantern Lane cellars'), (4, 'Sailmakers loft'))}),
    tour('merchants-and-mints', 'port-aster', 20, 'Merchants and Mints', ['history'], price=799, langs=('en',), n=6, circular=True,
         stories=((0, 'the-lighthouse-keepers-ledger'), (3, 'the-mint-that-melted')), devices=3, detours={'status': 'confirmed', 'items': []}),
    tour('port-aster-after-dark', 'port-aster', 30, 'Port Aster After Dark', ['nightlife', 'history'], price=1299, langs=('en', 'fr', 'it'),
         modes=[{'id': 'short', 'minutes': 45}, {'id': 'full', 'minutes': 95}], n=5, preview=None),
    tour('long-title-walk', 'port-aster', 40, LONG, ['history', 'food'], price=650, n=4, demo=False, metres=None, code='LTW'),
    tour('fish-market-flavours', 'port-aster', 50, 'Fish Market Flavours', ['food'], av='coming_soon'),
    tour('pier-sketches', 'port-aster', 60, 'Pier Sketches', ['art'], av='coming_soon', lang_status='planned', langs=('en', 'de')),
    # Elmbridge: 4 tours, one temporarily unavailable, one draft, one archived
    tour('elm-avenue', 'elmbridge', 70, 'Elm Avenue', ['nature'], price=500, devices=1, preview=1, langs=('de',),
         modes=[{'id': 'balanced', 'minutes': 50}], n=5, stories=((1, 'a-bridge-of-elms'),)),
    tour('bridges-of-elmbridge', 'elmbridge', 80, 'Bridges of Elmbridge', ['history', 'art'], av='temporarily_unavailable', price=990, n=6),
    tour('elmbridge-unreleased-draft', 'elmbridge', 90, 'Unreleased Draft Tour', ['history'], price=700, pub='draft', n=4),
    tour('elmbridge-retired-walk', 'elmbridge', 100, 'Retired Walk', ['history'], price=700, pub='archived', n=4),
    # Oldmere: only coming-soon tours (no page, listed as coming soon)
    tour('oldmere-cellars', 'oldmere', 110, 'Oldmere Cellars', ['history'], av='coming_soon'),
    tour('oldmere-gardens', 'oldmere', 120, 'Oldmere Gardens', ['nature'], av='coming_soon'),
    tour('oldmere-songs', 'oldmere', 130, 'Oldmere Songs', ['music'], av='coming_soon', lang_status='unknown'),
    # Vellenstadt: CHF and CZK, short and very long modes
    tour('river-snow', 'vellenstadt', 140, 'River Snow', ['nature'], cur='CHF', price=1490, ref=1990, langs=('de', 'fr'), n=7,
         stories=((2, 'snow-on-the-river'),), modes=[{'id': 'short', 'minutes': 120}, {'id': 'balanced', 'minutes': 180}, {'id': 'full', 'minutes': 240}]),
    tour('vellen-music-halls', 'vellenstadt', 150, 'Vellen Music Halls', ['music'], cur='CZK', price=29000, langs=('en', 'de'), n=6),
    tour('old-town-vellen', 'vellenstadt', 160, 'Old Town Vellen', ['history'], cur='EUR', price=999, n=6, art=False),
    tour('vellen-coming', 'vellenstadt', 170, 'Vellen Lakeshore', ['nature'], av='coming_soon'),
    # Saint-Aubrelle: long destination name
    tour('cormorant-coast', 'saint-aubrelle', 180, 'Cormorant Coast', ['nature'], price=1100, langs=('en', 'fr'), n=6, stories=((0, 'the-cormorant-census'),)),
    tour('aubrelle-markets', 'saint-aubrelle', 190, 'Aubrelle Markets', ['food'], price=450, n=4),
    tour('aubrelle-coming', 'saint-aubrelle', 200, 'Aubrelle Bell Towers', ['history'], av='coming_soon'),
    # Kiyora: zero-decimal currency
    tour('kiyora-temple-steps', 'kiyora', 210, 'Kiyora Temple Steps', ['history'], cur='JPY', price=1200, langs=('en',), n=6,
         stories=((1, 'tea-at-the-third-bell'),)),
    tour('kiyora-night-market', 'kiyora', 220, 'Kiyora Night Market', ['food', 'nightlife'], cur='JPY', price=980, n=5),
    tour('kiyora-gardens', 'kiyora', 230, 'Kiyora Gardens', ['nature'], cur='JPY', price=1500, n=5, preview=3),
    tour('kiyora-coming', 'kiyora', 240, 'Kiyora Harbour Lights', ['history'], av='coming_soon'),
]
assert len(T) == 24, len(T)
for t in T:
    wj(f'tours/{t["id"]}.json', t)

# destination page selections and FAQs ------------------------------------------------------------------------------------------
faqs = [
    {**FX, 'id': 'fixture-what-is-this', 'scope': {'type': 'global'}, 'q': L('What is this catalogue?', 'Was ist dieser Katalog?'),
     'a': L('A fictional demonstration catalogue for testing the content architecture.', 'Ein fiktiver Demonstrationskatalog zum Testen der Inhaltsarchitektur.')},
    {**FX, 'id': 'fixture-free-preview', 'scope': {'type': 'global'}, 'q': L('Can I try a tour for free?', 'Kann ich eine Tour gratis testen?'),
     'a': L('Yes. {all.preview} on every tour.', 'Ja. {all.preview} bei jeder Tour.')},
    {**FX, 'id': 'fixture-port-aster-start', 'scope': {'type': 'destination', 'id': 'port-aster'}, 'q': L('Where do walks in Port Aster start?', 'Wo starten Spaziergänge in Port Aster?'),
     'a': L('{tour:harbour-lights.title} starts at {tour:harbour-lights.start_stop}.', '{tour:harbour-lights.title} startet bei {tour:harbour-lights.start_stop}.')},
    {**FX, 'id': 'fixture-harbour-price', 'scope': {'type': 'tour', 'id': 'harbour-lights'}, 'q': L('What does it cost?', 'Was kostet sie?'),
     'a': L('{tour:harbour-lights.price}, {tour:harbour-lights.devices_included}.', '{tour:harbour-lights.price}, {tour:harbour-lights.devices_included}.')},
    {**FX, 'id': 'fixture-kiyora-price', 'scope': {'type': 'tour', 'id': 'kiyora-temple-steps'}, 'q': L('What does it cost?', 'Was kostet sie?'),
     'a': L('{tour:kiyora-temple-steps.price}.', '{tour:kiyora-temple-steps.price}.')}]
wj('faqs/fixture.json', faqs)
pa = json.loads((F / 'destinations/port-aster.json').read_text())
pa['page'].update({'stories_heading': L('The Port Aster nobody tells you about.', 'Das Port Aster, von dem niemand erzählt.'),
                   'stories': ['the-lighthouse-keepers-ledger', 'salt-and-silver', 'the-mint-that-melted'],
                   'plan_tour': 'harbour-lights', 'faqs': ['fixture-port-aster-start']})
wj('destinations/port-aster.json', pa)
wj('placements.json', {
    '_doc': 'FIXTURE placements.',
    'home.featured': {'kind': 'tour', 'ids': ['harbour-lights']},
    'tours.featured': {'kind': 'tour', 'ids': ['harbour-lights', 'kiyora-temple-steps']},
    'demo': {'kind': 'tour', 'id': 'harbour-lights'},
    'board.live': {'kind': 'destination', 'ids': ['port-aster']},
    'home.stories': {'kind': 'story', 'ids': ['the-lighthouse-keepers-ledger', 'snow-on-the-river', 'tea-at-the-third-bell']},
    'stories.index': {'kind': 'story', 'ids': ['the-lighthouse-keepers-ledger', 'a-bridge-of-elms', 'the-cormorant-census', 'the-flooded-cellar']},
    'stories.hero': {'kind': 'story', 'id': 'the-lighthouse-keepers-ledger'},
    'stories.from': {'kind': 'tour', 'id': 'harbour-lights'},
    'press.first_tour': {'kind': 'tour', 'id': 'harbour-lights'},
    'footer.tours': {'kind': 'tour', 'ids': ['harbour-lights']},
    'home.faq': {'kind': 'faq', 'ids': ['fixture-what-is-this', 'fixture-free-preview']},
    **{f'help.{g}': {'kind': 'faq', 'ids': ['fixture-what-is-this'] if g != 'price' else ['fixture-free-preview']}
       for g in ('vienna', 'audio', 'tours', 'price', 'app', 'walk')}})
print('fixture records:', len(T), 'tours')
