"""Task 09: the proposed Vienna app-handoff demonstration dataset (fixtures/handoff). Only values supplied in the Task 09
brief (§14); everything else is unknown. Every record: demonstration: true, proposed_handoff: true."""
import json
from pathlib import Path
H, SRC = Path('fixtures/handoff'), Path('src/content')
def wr(p, v):
    (H / p).parent.mkdir(parents=True, exist_ok=True)
    (H / p).write_text(json.dumps(v, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
M = {'demonstration': True, 'proposed_handoff': True}
same = lambda en: {'en': en, 'de': en}          # German not supplied in the handoff: the English text is shown in both
site = json.loads(Path('fixtures/content/site.json').read_text(encoding='utf-8'))
site['_doc'] = ('PROPOSED APP-HANDOFF DEMONSTRATION (Task 09): one tour built only from the values listed in the Task 09 brief §14, '
                'to test the tour-page template. Not approved, not the Imperial Vienna product, never part of the public catalogue. '
                'Built to /preview/handoff/ (tour page only).')
site['dataset'] = 'handoff'
site['demonstration'] = {'show_proposed': True, 'only_kind': 'tour', 'source': 'Task 09 brief §14 (draft app specification supplied by the product owner)'}
site.pop('editorial_claims', None)
wr('site.json', site)
wr('placements.json', {'_doc': 'Handoff demonstration: only the tour page is rendered; no placements.', 'footer.tours': {'kind': 'tour', 'ids': []}})
countries = [dict(c, **M) for c in json.loads((SRC / 'countries.json').read_text()) if c['id'] == 'austria']
themes = [dict(t, **M) for t in json.loads((SRC / 'themes.json').read_text()) if t['id'] == 'history']
wr('countries.json', countries); wr('themes.json', themes)
v = json.loads((SRC / 'destinations/vienna.json').read_text())
wr('destinations/vienna.json', dict(M, id='vienna', slug='vienna', code='VIE', country='austria', publication='published', order=10,
                                     name=v['name'], card_art=v.get('card_art'), search_keywords=v['search_keywords']))
src_stops = {s['id']: s for s in json.loads((SRC / 'stops/vienna.json').read_text())}
keep = lambda s: {k: s[k] for k in ('id', 'destination', 'name', 'coordinates', 'name_in_sentence') if k in s}
stops = [dict(keep(src_stops['vienna-state-opera']), **M), dict(keep(src_stops['heldenplatz']), **M)]
DET = [('augustinian-church', 'Augustinian Church', 241, 4), ('mozarts-apartment', "Mozart's Apartment", 426, 6),
       ('empress-elisabeth-monument', 'Empress Elisabeth Monument', 626, 10)]
for sid, name, _, _ in DET:
    stops.append(dict(M, id='hv-' + sid, destination='vienna', name=same(name), coordinates={'status': 'unknown'}))
# Task 09.1 §7: core-route order from the earlier handoff summary (names only; not a finalized specification)
CORE = [('vienna-state-opera', None, 'core'), ('hv-albertina', 'Albertina', 'core'), ('hv-imperial-crypt', 'Imperial Crypt at Neuer Markt', 'core'),
        ('hv-st-stephens', "St. Stephen's Cathedral", 'core'), ('hv-plague-column', 'Plague Column on the Graben', 'core'),
        ('hv-demel', 'Demel on the Kohlmarkt', 'micro'), ('hv-michaelerplatz', 'Michaelerplatz', 'core'), ('hv-in-der-burg', 'In der Burg', 'core'),
        ('heldenplatz', None, 'core')]
for sid, name, _ in CORE:
    if name:
        stops.append(dict(M, id=sid, destination='vienna', name=same(name), coordinates={'status': 'unknown'}))
wr('stops/vienna.json', stops)
wr('stories/handoff.json', [])
P = lambda **kw: dict(status='proposed', **kw)
tour = dict(M, **{
 'id': 'vienna-imperial-city-90', 'slug': 'vienna-imperial-city-90', 'code': 'HV', 'order': 10,
 'publication': 'published', 'availability': 'available', 'destination': 'vienna', 'themes': ['history'],
 'title': same('Habsburg Vienna, the Family Business'),
 'summary': {'en': 'Proposed app configuration: State Opera to Heldenplatz.', 'de': 'Vorgeschlagene App-Konfiguration: Staatsoper bis Heldenplatz.'},
 'app_product_id': P(value='vienna-imperial-city-90'),
 'commercial': {'status': 'unknown', 'price_status': 'unannounced'},
 'preview': {'status': 'unknown'},
 'narration': P(languages=['en']),
 'qa': P(available=False),
 'durations': P(experience_minutes=90, modes=[
     {'id': 'short', 'audio': P(seconds=48 * 60 + 53)},
     {'id': 'balanced', 'audio': P(seconds=54 * 60 + 8)},
     {'id': 'full', 'audio': P(seconds=58 * 60)}]),
 'distance': P(metres=2016),
 'detours': P(),
 'features': [{'id': 'pace', 'status': 'proposed'}, {'id': 'detours', 'status': 'proposed'}],
 'route': {'type': 'point_to_point', 'status': 'proposed',
           'entries': [{'id': f'c{i + 1:02d}', 'stop': sid, 'role': role} for i, (sid, _, role) in enumerate(CORE)],
           'micro_in_count': True,      # "nine core-route stops, including one micro-stop"
           'summary': P(core_stops=9, micro_stops=1, optional_stops=3, total_stops=12, segments=14, recordings_unique=25, story_occurrences=27),
           'branches': [{'id': sid, 'kind': 'detour', 'title': same(name), 'entries': [{'id': sid + '-stop', 'stop': 'hv-' + sid, 'role': 'flexible'}],
                         'extra_metres': P(value=m), 'extra_minutes': P(value=mi)} for sid, name, m, mi in DET]},
 'verify_notes': {'all': 'Proposed handoff values only (Task 09 §14; stop order from the earlier handoff summary, Task 09.1 §7). Unknown: price, preview, companion, '
                         'story titles, number of distinct editorial stories, branch points, route geometry, German text, audio files. Route-time estimates of detours '
                         'are not total detour durations.'}})
wr('tours/vienna-imperial-city-90.json', tour)
print('handoff dataset written')
