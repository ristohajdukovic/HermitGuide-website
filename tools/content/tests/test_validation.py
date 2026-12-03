#!/usr/bin/env python3
"""Invalid-content tests: every broken record must be rejected with a clear error and must block the build.

  python3 tools/content/tests/test_validation.py        (runs against next/content, or src/content after promotion)
"""
import copy, json, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
from model import Catalog          # noqa: E402
import generate                    # noqa: E402

PROD = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
FIX = ROOT / 'fixtures/content'
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')


class Base(unittest.TestCase):
    src = FIX
    base = PROD

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / 'content'
        shutil.copytree(self.src, self.dir)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def rec(self, path):
        return json.loads((self.dir / path).read_text(encoding='utf-8'))

    def put(self, path, data):
        (self.dir / path).parent.mkdir(parents=True, exist_ok=True)
        (self.dir / path).write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')

    def check(self, kind, rid, field, words=()):
        cat = Catalog(self.dir, self.base if self.src == FIX else None)
        hits = [i for i in cat.errors() if i.kind == kind and i.id == rid and i.field.startswith(field)]
        self.assertTrue(hits, f'no error for {kind} {rid} {field}; got: ' + '; '.join(map(str, cat.errors())))
        msg = str(hits[0])
        for w in words:
            self.assertIn(w, msg)
        # every message names the record, its id, the field, the expectation and the reason
        for part in (kind, rid, field, 'expected', ';'):
            self.assertIn(part, msg)
        # and the build refuses to write anything
        out = self.tmp / 'out'
        self.assertIsNone(generate.generate(self.dir, TEMPLATES, out, quiet=True, base=self.base if self.src == FIX else None))
        self.assertFalse((out / 'canvas').exists())
        return msg


class InvalidRecords(Base):
    def test_duplicate_id(self):
        t = self.rec('tours/harbour-lights.json')
        t['slug'] = 'harbour-lights-copy'
        self.put('tours/zz-duplicate.json', t)
        self.check('tour', 'harbour-lights', 'id', ['unique'])

    def test_duplicate_slug(self):
        t = self.rec('tours/elm-avenue.json')
        t['slug'] = 'harbour-lights'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'harbour-lights', 'slug', ['elm-avenue'])   # reported on the second record that claims the slug

    def test_invalid_slug(self):
        t = self.rec('tours/elm-avenue.json')
        t['slug'] = 'Elm Avenue!'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'slug')

    def test_missing_destination_reference(self):
        t = self.rec('tours/elm-avenue.json')
        t['destination'] = 'atlantis'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'destination', ['atlantis'])

    def test_invalid_country_reference(self):
        d = self.rec('destinations/kiyora.json')
        d['country'] = 'narnia'
        self.put('destinations/kiyora.json', d)
        self.check('destination', 'kiyora', 'country', ['narnia'])

    def test_invalid_theme_reference(self):
        t = self.rec('tours/elm-avenue.json')
        t['themes'] = ['nature', 'astrology']
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'themes[1]', ['astrology'])

    def test_missing_translation(self):
        t = self.rec('tours/elm-avenue.json')
        del t['title']['de']
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'title', ['de', 'mix languages'])

    def test_price_as_decimal_string(self):
        t = self.rec('tours/elm-avenue.json')
        t['commercial']['price']['amount_minor'] = '5.00'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'commercial.price.amount_minor', ['minor units'])

    def test_price_as_float(self):
        t = self.rec('tours/elm-avenue.json')
        t['commercial']['price']['amount_minor'] = 5.0
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'commercial.price.amount_minor')

    def test_reference_price_not_above_price(self):
        t = self.rec('tours/harbour-lights.json')
        t['commercial']['reference_price']['amount_minor'] = 899
        self.put('tours/harbour-lights.json', t)
        self.check('tour', 'harbour-lights', 'commercial.reference_price.amount_minor', ['higher'])

    def test_reference_price_kind(self):
        t = self.rec('tours/harbour-lights.json')
        t['commercial']['reference_price']['kind'] = 'was'
        self.put('tours/harbour-lights.json', t)
        self.check('tour', 'harbour-lights', 'commercial.reference_price.kind', ['previous only'])

    def test_zero_price_is_not_free_by_accident(self):
        t = self.rec('tours/elm-avenue.json')
        t['commercial']['price']['amount_minor'] = 0
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'commercial.price.amount_minor', ['free'])

    def test_purchasable_tour_without_price(self):
        t = self.rec('tours/elm-avenue.json')
        t['commercial'] = {'price_status': 'unannounced', 'entitlement': {'devices': 1}}
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'commercial.price_status', ['must not silently become a free tour'])

    def test_invalid_currency(self):
        t = self.rec('tours/elm-avenue.json')
        t['commercial']['currency'] = 'EURO'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'commercial.currency', ['ISO 4217'])

    def test_promotion_dates(self):
        t = self.rec('tours/harbour-lights.json')
        t['commercial']['promotion'] = {'label': 'launch', 'start': '2027-05-01', 'end': '2027-04-01'}
        self.put('tours/harbour-lights.json', t)
        self.check('tour', 'harbour-lights', 'commercial.promotion', ['start on or before end'])

    def test_missing_media(self):
        t = self.rec('tours/elm-avenue.json')
        t['art'] = 'stamps/does-not-exist.svg'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'art', ['not found'])

    def test_invalid_publication_state(self):
        t = self.rec('tours/elm-avenue.json')
        t['publication'] = 'live'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'publication')

    def test_invalid_availability_state(self):
        t = self.rec('tours/elm-avenue.json')
        t['availability'] = 'soon'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'availability')

    def test_route_starts_with_story(self):
        t = self.rec('tours/elm-avenue.json')
        t['route']['entries'].insert(0, {'story': 'a-bridge-of-elms'})
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'route.entries', ['between two stops'])

    def test_route_stop_from_other_destination(self):
        t = self.rec('tours/elm-avenue.json')
        t['route']['entries'][2] = {'stop': 'port-aster-harbour-gate'}
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'route.entries[2].stop', ['belongs to'])

    def test_route_missing_story(self):
        t = self.rec('tours/elm-avenue.json')
        t['route']['entries'].insert(1, {'story': 'no-such-story'})
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'route.entries[1].story', ['no-such-story'])

    def test_circular_marked_point_to_point(self):
        t = self.rec('tours/merchants-and-mints.json')
        t['route']['type'] = 'point_to_point'
        self.put('tours/merchants-and-mints.json', t)
        self.check('tour', 'merchants-and-mints', 'route.type', ['circular'])

    def test_detour_entries_need_confirmed_detours(self):
        t = self.rec('tours/elm-avenue.json')
        t['route']['entries'].insert(1, {'detour': {'title': {'en': 'x', 'de': 'x'}}})
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'route.entries[1]', ['detours.status'])

    def test_duration_values(self):
        t = self.rec('tours/elm-avenue.json')
        t['durations']['modes'] = [{'id': 'short', 'minutes': -5}]
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'durations.modes', ['positive'])

    def test_distance_values(self):
        t = self.rec('tours/elm-avenue.json')
        t['distance'] = {'status': 'provisional', 'metres': '4 km'}
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'distance.metres')

    def test_unknown_is_not_missing(self):
        t = self.rec('tours/elm-avenue.json')
        del t['detours']
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'detours.status', ['unknown is never the same as empty'])

    def test_placeholder_language_rejected(self):
        t = self.rec('tours/oldmere-cellars.json')
        t['narration'] = {'status': 'unannounced', 'languages': ['en']}
        self.put('tours/oldmere-cellars.json', t)
        self.check('tour', 'oldmere-cellars', 'narration.languages', ['placeholder language'])

    def test_missing_coordinates_not_invented(self):
        s = self.rec('stops/kiyora.json')
        del s[0]['coordinates']
        self.put('stops/kiyora.json', s)
        self.check('stop', s[0]['id'], 'coordinates', ['never invented'])

    def test_unmarked_record_in_fixture_set(self):
        t = self.rec('tours/elm-avenue.json')
        del t['fixture']
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'fixture')


class ProductionSafety(Base):
    src = PROD
    base = None

    def test_fixture_record_cannot_be_published(self):
        t = json.loads((FIX / 'tours/elm-avenue.json').read_text(encoding='utf-8'))
        t['destination'] = 'vienna'
        t['route'] = {'type': 'point_to_point', 'entries': [{'stop': 'vienna-state-opera'}, {'stop': 'secession'}]}
        t['art'] = 'stamps/imperial-vienna.svg'
        self.put('tours/elm-avenue.json', t)
        self.check('tour', 'elm-avenue', 'fixture', ['fixtures/content'])

    def test_site_wide_claim_must_hold(self):
        t = self.rec('tours/imperial-vienna.json')
        t2 = copy.deepcopy(t)
        t2.update({'id': 'second-tour', 'slug': 'second-tour', 'code': 'ST'})
        t2['commercial']['entitlement']['devices'] = 3
        self.put('tours/second-tour.json', t2)
        self.check('site claim', 'devices', 'all-tours.devices', ['every available tour'])

    def test_conflicting_generated_url(self):
        p = self.rec('pages.json')
        p['static'].append({'name': 'PM-Clash', 'template': 'pages/PM-About.dc.html', 'path': '/tours/imperial-vienna/', 'script': 'clash'})
        self.put('pages.json', p)
        cat = Catalog(self.dir)
        _, problems = generate.registry(cat)
        self.assertTrue(any('/tours/imperial-vienna/' in x and 'conflicts' in x for x in problems), problems)

    def test_draft_never_rendered(self):
        t = self.rec('tours/smells-of-vienna.json')
        t['publication'] = 'draft'
        self.put('tours/smells-of-vienna.json', t)
        out = self.tmp / 'out'
        self.assertTrue(generate.generate(self.dir, TEMPLATES, out, quiet=True))
        html = ''.join(p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html'))
        self.assertNotIn('Smells of Vienna', html)
        self.assertNotIn('Düfte Wiens', html)


if __name__ == '__main__':
    unittest.main(verbosity=2)
