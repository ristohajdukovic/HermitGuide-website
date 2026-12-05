"""Task 09 fixture additions (fictional; fixture: true). Run once from the repo root."""
import json, math, struct, wave
from pathlib import Path
F = Path('fixtures/content')
rd = lambda p: json.loads((F / p).read_text(encoding='utf-8'))
def wr(p, v):
    (F / p).write_text(json.dumps(v, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
L = lambda en, de=None: {'en': en, 'de': de or en + ' (DE)'}

# ---- 1. Harbour Lights: fictional coordinates and route geometry (map test), practical details --------------------
COORD = {  # an invented harbour in open ocean (no real place), lat/lng
 'port-aster-harbour-gate': (-48.5000, -38.2000), 'port-aster-lighthouse-steps': (-48.4985, -38.1972),
 'port-aster-rope-walk': (-48.4968, -38.1950), 'port-aster-customs-house': (-48.4960, -38.1918),
 'port-aster-fish-market': (-48.4975, -38.1892), 'port-aster-old-mint': (-48.4986, -38.1880),
 'port-aster-clock-tower': (-48.4996, -38.1866), 'port-aster-lantern-lane': (-48.5012, -38.1850),
 'port-aster-net-lofts': (-48.4972, -38.1990), 'port-aster-signal-hill': (-48.4948, -38.1930)}
stops = rd('stops/port-aster.json')
for s in stops:
    if s['id'] in COORD:
        s['coordinates'] = {'status': 'provisional', 'lat': COORD[s['id']][0], 'lng': COORD[s['id']][1]}
# ---- 2. thirty-stop circular fixture: new fictional stops ------------------------------------------------------------
NAMES = ['Shore Gate', 'Tide Clock', 'Kelp Steps', 'Ferry Ramp', 'Gull Rock', 'Net Menders Row', 'Tar House', 'Sand Chapel',
         'Driftwood Hall', 'Salt Pans', 'Weigh Bridge', 'Oyster Beds', 'Rope Store', 'Pilot House', 'Shell Garden', 'Old Breakwater',
         'Mussel Quay', 'Storm Bell', 'Lamp Room', 'Boat Shed', 'Sail Loft Lane', 'Herring Yard', 'Signal Post', 'Watch Tower',
         'Dune Path', 'Coastguard Hut', 'Smoke House', 'Anchor Square', 'Long Pier', 'Harbour Steps', 'Low Tide Marker', 'Crab Ladder']
LONG = []
for i, n in enumerate(NAMES):
    sid = 'ls-' + n.lower().replace(' ', '-')
    if not any(s['id'] == sid for s in stops):
        stops.append({'fixture': True, 'id': sid, 'destination': 'port-aster', 'name': L(n, n + ' (DE)'), 'coordinates': {'status': 'unknown'}})
    LONG.append(sid)
st0 = next(s for s in stops if s['id'] == LONG[0])
st0['location'] = L('at the fictional Shore Gate', 'am fiktiven Shore Gate')
st0['access'] = L('next to the fictional tram stop', 'neben der fiktiven Tramhaltestelle')
wr('stops/port-aster.json', stops)
stories = rd('stories/fixture.json')
NEW = [('the-long-shore-ledger', 'The long shore ledger', 'A fictional excerpt: a ledger of tides kept by nobody in particular.'),
       ('nets-and-knots', 'Nets and knots', 'A fictional excerpt about knots that were never tied.'),
       ('the-bell-in-the-storm', 'The bell in the storm', 'A fictional excerpt about a bell that rang on its own.'),
       ('oysters-for-the-mayor', 'Oysters for the mayor', 'A fictional excerpt: the mayor never ate them.'),
       ('the-lamp-that-moved', 'The lamp that moved', 'A fictional excerpt about a lamp that changed corners.'),
       ('herring-season', 'Herring season', 'A fictional excerpt about a season that came late.')]
for sid, t, ex in NEW:
    if not any(s['id'] == sid for s in stories):
        stories.append({'fixture': True, 'id': sid, 'destination': 'port-aster', 'publication': 'published', 'availability': 'available',
                        'title': L(t), 'excerpt': L(ex, ex.replace('A fictional excerpt', 'Ein fiktiver Auszug') + ' (DE)')})
wr('stories/fixture.json', stories)
# route: 30 numbered stops (4 flexible), 2 micro, stories on 12 segments (one story told twice), circular
ents, story_cycle, k = [], [x[0] for x in NEW] + ['salt-and-silver'], 0
numbered = LONG[:30]
for i, sid in enumerate(numbered):
    role = 'flexible' if i in (7, 13, 19, 25) else 'core'
    ents.append({'id': f'ls{i + 1:02d}', 'stop': sid, 'role': role})
    if i == 10:
        ents.append({'id': 'lsm1', 'stop': LONG[30], 'role': 'micro'})
    if i == 21:
        ents.append({'id': 'lsm2', 'stop': LONG[31], 'role': 'micro'})
    if i % 3 == 0 and i < 29:
        ents.append({'id': f'lsw{i + 1:02d}', 'story': story_cycle[k % len(story_cycle)]}); k += 1
    if i == 16:
        ents.append({'id': 'lsw-repeat', 'story': 'the-long-shore-ledger'})   # the same story told twice on the core route
ents.append({'id': 'ls-end', 'stop': LONG[0], 'role': 'core'})               # circular: back to the first stop
long_tour = {
 'fixture': True, 'id': 'long-shore-walk', 'slug': 'long-shore-walk', 'code': 'LSW', 'order': 15, 'publication': 'published',
 'availability': 'available', 'destination': 'port-aster', 'themes': ['nature'], 'issued': 2027,
 'title': L('The Long Shore Walk', 'Der lange Uferweg (DE)'), 'summary': L('Fictional thirty-stop circular walk in Port Aster.', 'Fiktiver Rundweg mit dreißig Stationen in Port Aster.'),
 'description': L('A fictional loop along the whole shore, built to test a long itinerary, custom modes and a recorded sample.',
                  'Eine fiktive Runde am ganzen Ufer, gebaut zum Testen einer langen Route, eigener Modi und einer Hörprobe.'),
 'commercial': {'status': 'provisional', 'price_status': 'announced', 'currency': 'CHF', 'purchase_unit': 'tour', 'price': {'amount_minor': 1490}, 'entitlement': {'devices': 4}},
 'preview': {'status': 'confirmed', 'stops': 3},
 'narration': {'status': 'provisional', 'languages': ['en', 'de', 'fr', 'it']},
 'qa': {'status': 'confirmed', 'available': True},
 'durations': {'status': 'provisional', 'modes': [
     {'id': 'quick-look', 'label': L('Quick look', 'Kurzer Blick'), 'description': L('Fictional: the stops only, no walking stories.', 'Fiktiv: nur die Stationen, ohne Geschichten unterwegs.'),
      'experience_minutes': 150, 'audio': {'status': 'provisional', 'seconds': 3725}},
     {'id': 'deep-dive', 'label': L('Deep dive', 'Ausführlich'), 'description': L('Fictional: every stop and every story.', 'Fiktiv: jede Station und jede Geschichte.'),
      'experience_minutes': 240, 'audio': {'status': 'unknown'}}]},
 'distance': {'status': 'provisional', 'metres': 11800},
 'detours': {'status': 'unknown'},
 'features': [{'id': 'stops-stories', 'status': 'provisional'}, {'id': 'pace', 'status': 'provisional'}, {'id': 'offline', 'status': 'provisional'},
              {'id': 'gps', 'status': 'provisional'}, {'id': 'qa', 'status': 'confirmed'}],
 'route': {'type': 'circular', 'status': 'provisional', 'entries': ents, 'branches': []},
 'practical': {'tickets': L('None needed for this fictional walk.', 'Für diesen fiktiven Weg sind keine nötig.'),
               'setting': L('Outdoors, along a fictional shore.', 'Draußen, an einem fiktiven Ufer.'),
               'terrain': L('Fictional: boardwalk, sand and cobbles.', 'Fiktiv: Holzsteg, Sand und Kopfsteinpflaster.'),
               'steps': L('Fictional: two short flights of steps.', 'Fiktiv: zwei kurze Treppen.'),
               'accessibility': L('Fictional statement for testing: not suitable for wheelchairs.', 'Fiktive Testangabe: nicht für Rollstühle geeignet.'),
               'preparation': L('Fictional: bring water; there is little shade.', 'Fiktiv: Wasser mitnehmen; es gibt wenig Schatten.')},
 'highlights': [{'title': L('Thirty stops, one loop', 'Dreißig Stationen, eine Runde'), 'text': L('Fictional highlight: {tour.stops} stops, back to where you started.', 'Fiktives Highlight: {tour.stops} Stationen, zurück zum Start.')},
                {'title': L('A story told twice', 'Eine Geschichte, zweimal erzählt'), 'text': L('Fictional highlight: one story returns later on the route.', 'Fiktives Highlight: eine Geschichte kehrt später auf der Route zurück.')},
                {'title': L('Two ways to listen', 'Zwei Arten zu hören'), 'text': L('Fictional highlight: a quick look or a deep dive.', 'Fiktives Highlight: kurzer Blick oder ausführlich.')}],
 'audio_sample': {'status': 'provisional', 'kind': 'recorded', 'src': 'audio/long-shore-sample.wav', 'duration_seconds': 6, 'language': 'en',
                  'title': L('Test signal (fictional sample)', 'Testsignal (fiktive Hörprobe)'),
                  'transcript': L('Fictional transcript: this file is a six-second test tone, not narration.', 'Fiktives Transkript: Diese Datei ist ein sechs Sekunden langer Testton, keine Erzählung.')},
 'related': ['merchants-and-mints'],
 'seo_description': L('Fictional thirty-stop demonstration tour.', 'Fiktive Demonstrationstour mit dreißig Stationen.'),
 'verify_notes': {'all': 'Fictional Task 09 fixture: long circular itinerary, custom modes, recorded sample, Q&A confirmed.'}}
wr('tours/long-shore-walk.json', long_tour)
# audio: a 6-second test tone (not narration), 8 kHz 8-bit mono
(F / 'media/audio').mkdir(parents=True, exist_ok=True)
with wave.open(str(F / 'media/audio/long-shore-sample.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(1); w.setframerate(8000)
    w.writeframes(bytes(int(128 + 40 * math.sin(2 * math.pi * 440 * i / 8000) * min(1, i / 800, (48000 - i) / 800)) for i in range(48000)))
# ---- 3. Harbour Lights: geometry + practical + highlights ----------------------------------------------------------------
hl = rd('tours/harbour-lights.json')
P = lambda sid: list(COORD[sid])
core = [P('port-aster-harbour-gate'), [-48.4993, -38.1990], P('port-aster-lighthouse-steps'), [-48.4975, -38.1965], P('port-aster-rope-walk'),
        P('port-aster-customs-house'), [-48.4966, -38.1905], P('port-aster-fish-market'), P('port-aster-old-mint'), P('port-aster-clock-tower'),
        [-48.5004, -38.1860], P('port-aster-lantern-lane')]
hl['route']['geometry'] = {'status': 'provisional', 'core': core, 'branches': {
    'lantern-cellars': [P('port-aster-lighthouse-steps'), [-48.4978, -38.1985], P('port-aster-net-lofts'), [-48.4982, -38.1978], P('port-aster-lighthouse-steps')],
    'sail-loft': [P('port-aster-fish-market'), [-48.4970, -38.1872], P('port-aster-clock-tower')],
    'signal-hill': [P('port-aster-rope-walk'), P('port-aster-signal-hill'), P('port-aster-fish-market')]}}
hl['route']['branches'][0]['summary'] = L('Fictional: a loop down to the net lofts and back.', 'Fiktiv: eine Runde zu den Netzböden und zurück.')
hl['practical']['setting'] = L('Outdoors (fictional).', 'Draußen (fiktiv).')
hl['practical']['steps'] = L('Fictional: the Lighthouse Steps have 40 steps.', 'Fiktiv: Die Leuchtturmtreppe hat 40 Stufen.')
wr('tours/harbour-lights.json', hl)
print('ok', len(ents), 'entries')
