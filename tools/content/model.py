"""Load, validate and derive the Hermit Guide content catalogue.

One content directory (src/content, next/content or fixtures/content) holds every authoritative record.
`load(path)` returns a Catalog; `Catalog.issues` lists validation problems (errors block the build).
"""
import json, re
from datetime import date
from pathlib import Path

PUBLICATION = ('draft', 'published', 'archived')
AVAILABILITY = ('available', 'coming_soon', 'temporarily_unavailable')
KNOWLEDGE = ('confirmed', 'planned', 'unannounced', 'unknown')   # for facts that may not be established yet
MODES = ('short', 'balanced', 'full')
ROUTE_TYPES = ('point_to_point', 'circular')
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
ID = SLUG
REF_KINDS = {'regular', 'previous'}


class Issue:
    def __init__(self, level, kind, rid, file, field, expected, reason):
        self.level, self.kind, self.id, self.file, self.field, self.expected, self.reason = level, kind, rid, file, field, expected, reason

    def __str__(self):
        return (f'[{self.level.upper()}] {self.kind} "{self.id}" ({self.file}) field `{self.field}`: '
                f'expected {self.expected}; {self.reason}')

    def as_dict(self):
        return dict(level=self.level, kind=self.kind, id=self.id, file=self.file, field=self.field,
                    expected=self.expected, reason=self.reason)


class Record(dict):
    """A content record with its source file and kind attached."""
    kind = ''
    file = ''


def _read(p):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        raise SystemExit(f'[ERROR] {p}: invalid JSON ({e})')


def _records(base, sub, kind, many=True):
    """Records of one kind: either content/<sub>.json (a list) or content/<sub>/*.json (one object or a list per file)."""
    out = []
    folder, single = base / sub, base / f'{sub}.json'
    files = sorted(folder.glob('*.json')) if folder.is_dir() else ([single] if single.exists() else [])
    for f in files:
        data = _read(f)
        for item in (data if isinstance(data, list) else [data]):
            r = Record(item)
            r.kind, r.file = kind, f.relative_to(base).as_posix()
            out.append(r)
    return out


CONFIG = ('locales', 'currencies', 'languages', 'ui', 'pages', 'features')   # site configuration a fixture set may inherit


class Catalog:
    def __init__(self, root, base=None):
        """root: the content directory. base: optional directory whose configuration files and media are used when
        root does not have its own (the fixture dataset shares the site's UI strings, formats and page list)."""
        self.root = Path(root)
        self.base = Path(base) if base else None
        self.issues = []
        r = self.root
        cfg = lambda name: _read(r / f'{name}.json') if (r / f'{name}.json').exists() or not self.base else _read(self.base / f'{name}.json')
        self.site = _read(r / 'site.json')
        self.locales = cfg('locales')
        self.currencies = cfg('currencies')
        self.languages = cfg('languages')
        self.ui = cfg('ui')
        self.placements = _read(r / 'placements.json')
        self.pages = cfg('pages')
        self.countries = _records(r, 'countries', 'country', True)
        self.themes = _records(r, 'themes', 'theme', True)
        self.features = _records(r if (r / 'features.json').exists() or not self.base else self.base, 'features', 'feature', True)
        self.destinations = _records(r, 'destinations', 'destination', False)
        self.tours = _records(r, 'tours', 'tour', False)
        self.stops = _records(r, 'stops', 'stop', True)
        self.stories = _records(r, 'stories', 'story', True)
        self.faqs = _records(r, 'faqs', 'faq', True)
        self.locs = self.locales['order']
        self.dataset = self.site.get('dataset', 'production')
        self.by = {}
        for coll in (self.countries, self.themes, self.features, self.destinations, self.tours, self.stops, self.stories, self.faqs):
            for rec in coll:
                self.by.setdefault(rec.kind, {})
        self.validate()
        self.derive()

    # ------------------------------------------------------------------------------------------------- helpers
    def err(self, rec, field, expected, reason, level='error'):
        self.issues.append(Issue(level, rec.kind if isinstance(rec, Record) else rec[0],
                                 rec.get('id', '?') if isinstance(rec, Record) else rec[1],
                                 rec.file if isinstance(rec, Record) else rec[2], field, expected, reason))

    def warn(self, rec, field, expected, reason):
        self.err(rec, field, expected, reason, level='warning')

    def get(self, kind, rid):
        return self.by.get(kind, {}).get(rid)

    def is_public(self, rec):
        return rec.get('publication') == 'published'

    def localized(self, rec, field, value, required=True):
        if value is None:
            if required:
                self.err(rec, field, f'an object with a text for each locale ({", ".join(self.locs)})', 'the field is missing')
            return
        if not isinstance(value, dict):
            self.err(rec, field, 'an object {locale: text}', f'got {type(value).__name__}')
            return
        missing = [l for l in self.locs if not (isinstance(value.get(l), (str, list)) and value.get(l))]
        if missing and (required or value):
            self.err(rec, field, f'a translation for every locale ({", ".join(self.locs)})',
                     f'missing or empty translation: {", ".join(missing)} (no page may mix languages)')

    # ---------------------------------------------------------------------------------------------- validation
    def validate(self):
        collections = [self.countries, self.themes, self.features, self.destinations, self.tours, self.stops, self.stories, self.faqs]
        for coll in collections:
            for rec in coll:
                rid = rec.get('id')
                if not isinstance(rid, str) or not ID.match(rid):
                    self.err(rec, 'id', 'a stable lowercase id (a-z, 0-9, single hyphens)', f'got {rid!r}')
                    continue
                if rid in self.by[rec.kind]:
                    self.err(rec, 'id', f'an id that is unique among {rec.kind} records',
                             f'"{rid}" is also used in {self.by[rec.kind][rid].file}')
                    continue
                self.by[rec.kind][rid] = rec
                fx = rec.get('fixture') is True
                if rec.kind == 'feature':       # the feature vocabulary is configuration, shared by every dataset
                    continue
                if self.dataset == 'production' and fx:
                    self.err(rec, 'fixture', 'no fixture records in the production content directory',
                             'fixture and demonstration records must stay in fixtures/content (they would enter the public catalogue)')
                if self.dataset == 'fixture' and not fx:
                    self.err(rec, 'fixture', 'true on every record of the fixture dataset',
                             'a fixture dataset may only hold explicitly marked demonstration records')
                if rec.get('demonstration') and self.dataset == 'production' and rec.get('publication') == 'published':
                    self.err(rec, 'demonstration', 'demonstration content to stay unpublished', 'it is marked as demonstration content')
                if 'publication' in rec and rec['publication'] not in PUBLICATION:
                    self.err(rec, 'publication', ' | '.join(PUBLICATION), f'got {rec["publication"]!r}')
        for c in self.countries:
            self.localized(c, 'name', c.get('name'))
        for t in self.themes:
            self.localized(t, 'name', t.get('name'))
        self._slugs()
        for d in self.destinations:
            self._destination(d)
        for s in self.stops:
            self._stop(s)
        for s in self.stories:
            self._story(s)
        for t in self.tours:
            self._tour(t)
        for f in self.faqs:
            self._faq(f)
        self._placements()

    def _slugs(self):
        for kind, coll in (('tour', self.tours), ('destination', self.destinations)):
            seen = {}
            for rec in coll:
                slug = rec.get('slug')
                if not isinstance(slug, str) or not SLUG.match(slug):
                    self.err(rec, 'slug', 'a URL slug (a-z, 0-9, single hyphens)', f'got {slug!r}')
                    continue
                if slug in seen:
                    self.err(rec, 'slug', f'a slug unique among {kind}s (it becomes the URL)', f'"{slug}" is also used by {seen[slug]}')
                seen[slug] = rec['id']

    def media_path(self, ref):
        for d in (self.root, self.base):
            if d and isinstance(ref, str) and (d / 'media' / ref).is_file():
                return d / 'media' / ref
        return None

    def _media(self, rec, field, ref, required=True):
        if ref is None:
            if required:
                self.err(rec, field, 'a media reference (path below content/media/)', 'the field is missing')
            return
        if self.media_path(ref) is None:
            self.err(rec, field, 'an existing file below content/media/', f'{ref!r} was not found')

    def _ref(self, rec, field, kind, rid, public_needed=True):
        target = self.get(kind, rid)
        if target is None:
            self.err(rec, field, f'the id of an existing {kind} record', f'no {kind} with id {rid!r}')
            return None
        if public_needed and self.is_public(rec) and target.get('publication', 'published') != 'published':
            self.err(rec, field, f'a published {kind}', f'{kind} {rid!r} is {target.get("publication")} (draft content must not leak)')
        return target

    def _destination(self, d):
        self.localized(d, 'name', d.get('name'))
        if d.get('publication') not in PUBLICATION:
            self.err(d, 'publication', ' | '.join(PUBLICATION), f'got {d.get("publication")!r}')
        self._ref(d, 'country', 'country', d.get('country'))
        if not re.match(r'^[A-Z]{2,4}$', str(d.get('code', ''))):
            self.err(d, 'code', 'a 2–4 letter badge code for search results (e.g. VIE)', f'got {d.get("code")!r}')
        if self.is_public(d):
            self._media(d, 'card_art', d.get('card_art'))
            if d.get('page'):
                self._media(d, 'stamp.art', (d.get('stamp') or {}).get('art'))
                for key in ('hero_title', 'hero_lead', 'tours_heading'):
                    self.localized(d, f'page.{key}', d['page'].get(key))
            self.localized(d, 'search_keywords', d.get('search_keywords'))

    def _stop(self, s):
        self.localized(s, 'name', s.get('name'))
        self._ref(s, 'destination', 'destination', s.get('destination'), public_needed=False)
        coords = s.get('coordinates')
        if coords is None:
            self.err(s, 'coordinates', '{"lat": number, "lng": number} or {"status": "unknown"}',
                     'missing; unknown coordinates must be stated explicitly, never invented')
        elif coords.get('status') not in (None, 'unknown') or (coords.get('status') is None and not
                                                               all(isinstance(coords.get(k), (int, float)) for k in ('lat', 'lng'))):
            self.err(s, 'coordinates', '{"lat": number, "lng": number} or {"status": "unknown"}', f'got {coords!r}')
        if s.get('art'):
            self._media(s, 'art', s['art'])

    def _story(self, s):
        self.localized(s, 'title', s.get('title'))
        if s.get('publication') not in PUBLICATION:
            self.err(s, 'publication', ' | '.join(PUBLICATION), f'got {s.get("publication")!r}')
        if s.get('availability', 'available') not in ('available', 'coming_soon'):
            self.err(s, 'availability', 'available | coming_soon', f'got {s.get("availability")!r}')
        self._ref(s, 'destination', 'destination', s.get('destination'))
        if s.get('excerpt') is not None:
            self.localized(s, 'excerpt', s.get('excerpt'))

    def _known(self, t, field, value, allowed=KNOWLEDGE):
        if not isinstance(value, dict) or value.get('status') not in allowed:
            self.err(t, f'{field}.status', ' | '.join(allowed) + ' (unknown is never the same as empty, false or zero)',
                     f'got {value!r}' if value is not None else 'the field is missing')
            return None
        return value['status']

    def _tour(self, t):
        pub, av = t.get('publication'), t.get('availability')
        if pub not in PUBLICATION:
            self.err(t, 'publication', ' | '.join(PUBLICATION), f'got {pub!r}')
        if av not in AVAILABILITY:
            self.err(t, 'availability', ' | '.join(AVAILABILITY), f'got {av!r}')
        d = self._ref(t, 'destination', 'destination', t.get('destination'))
        themes = t.get('themes')
        if not themes or not isinstance(themes, list):
            self.err(t, 'themes', 'a non-empty list of theme ids', f'got {themes!r}')
        else:
            for i, th in enumerate(themes):
                self._ref(t, f'themes[{i}]', 'theme', th)
        for key in ('title', 'summary'):
            self.localized(t, key, t.get(key))
        for key in ('subtitle', 'description'):
            if t.get(key) is not None:
                self.localized(t, key, t.get(key))
        if not re.match(r'^[A-Z]{2,4}$', str(t.get('code', ''))):
            self.err(t, 'code', 'a 2–4 letter badge code for search results (e.g. IV)', f'got {t.get("code")!r}')
        self.localized(t, 'search_keywords', t.get('search_keywords'), required=False)
        if t.get('art') is not None:          # optional: a tour without its own stamp uses its destination's card art
            self._media(t, 'art', t.get('art'))
        sellable = pub == 'published' and av in ('available', 'temporarily_unavailable')
        # commercial ----------------------------------------------------------------------------------------------
        com = t.get('commercial')
        if not isinstance(com, dict):
            self.err(t, 'commercial', 'an object with price_status and, once announced, currency and price', 'missing')
        else:
            ps = com.get('price_status')
            if ps not in ('announced', 'unannounced'):
                self.err(t, 'commercial.price_status', 'announced | unannounced (an unannounced price is not a free tour)', f'got {ps!r}')
            if sellable and ps != 'announced':
                self.err(t, 'commercial.price_status', 'announced for a published, purchasable tour',
                         'a missing price must not silently become a free tour')
            if ps == 'announced':
                cur = com.get('currency')
                if cur not in self.currencies:
                    self.err(t, 'commercial.currency', f'a supported ISO 4217 code ({", ".join(self.currencies)})', f'got {cur!r}')
                price = (com.get('price') or {}).get('amount_minor')
                if not isinstance(price, int) or isinstance(price, bool) or price < 0:
                    self.err(t, 'commercial.price.amount_minor', f'a non-negative integer in minor units of {cur} (e.g. 699 for 6.99)', f'got {price!r}')
                elif price == 0 and not com.get('free'):
                    self.err(t, 'commercial.price.amount_minor', 'a price above 0, or "free": true for a deliberately free tour',
                             'a zero price without "free": true is treated as a data error')
                ref = com.get('reference_price')
                if ref is not None:
                    rv = ref.get('amount_minor')
                    if not isinstance(rv, int) or isinstance(rv, bool) or rv < 0:
                        self.err(t, 'commercial.reference_price.amount_minor', f'an integer in minor units of {cur}', f'got {rv!r}')
                    elif isinstance(price, int) and rv <= price:
                        self.err(t, 'commercial.reference_price.amount_minor', 'a reference price higher than the current price',
                                 f'{rv} is not above the current price {price}')
                    if ref.get('kind') not in REF_KINDS:
                        self.err(t, 'commercial.reference_price.kind', 'regular | previous (previous only for an established earlier selling price)',
                                 f'got {ref.get("kind")!r}')
                promo = com.get('promotion')
                if promo is not None:
                    dates = {}
                    for k in ('start', 'end'):
                        v = promo.get(k)
                        if v is not None:
                            try:
                                dates[k] = date.fromisoformat(v)
                            except (TypeError, ValueError):
                                self.err(t, f'commercial.promotion.{k}', 'an ISO date (YYYY-MM-DD) or null when not set', f'got {v!r}')
                    if len(dates) == 2 and dates['start'] > dates['end']:
                        self.err(t, 'commercial.promotion', 'start on or before end', f'{promo["start"]} is after {promo["end"]}')
                    if promo.get('label') and promo['label'] not in self.ui.get('price.promotion', {}):
                        self.err(t, 'commercial.promotion.label', f'one of {sorted(self.ui.get("price.promotion", {}))}', f'got {promo["label"]!r}')
            ent = com.get('entitlement')
            if sellable:
                if not isinstance(ent, dict) or not isinstance(ent.get('devices'), int) or ent['devices'] < 1:
                    self.err(t, 'commercial.entitlement.devices', 'the number of phones one purchase covers (integer ≥ 1)', f'got {ent!r}')
            if com.get('purchase_unit', 'tour') != 'tour':
                self.err(t, 'commercial.purchase_unit', '"tour" (one purchase of one tour)', f'got {com.get("purchase_unit")!r}')
        # facts that may be unknown -----------------------------------------------------------------------------
        pv = t.get('preview')
        st = self._known(t, 'preview', pv, ('confirmed', 'none', 'unknown'))
        if st == 'confirmed' and (not isinstance(pv.get('stops'), int) or pv['stops'] < 1):
            self.err(t, 'preview.stops', 'the number of free stops (integer ≥ 1)', f'got {pv.get("stops")!r}')
        nar = t.get('narration')
        st = self._known(t, 'narration', nar)
        if st in ('confirmed', 'planned'):
            langs = nar.get('languages')
            if not langs or any(l not in self.languages for l in langs):
                self.err(t, 'narration.languages', f'a non-empty list of language ids ({", ".join(self.languages)})', f'got {langs!r}')
        elif st in ('unannounced', 'unknown') and nar.get('languages'):
            self.err(t, 'narration.languages', 'no languages while the status is ' + st, 'a placeholder language would match the language filter')
        if sellable and st != 'confirmed':
            self.err(t, 'narration.status', 'confirmed for a purchasable tour', f'got {st!r}')
        du = t.get('durations')
        st = self._known(t, 'durations', du, ('confirmed', 'provisional', 'unknown'))
        if st in ('confirmed', 'provisional'):
            modes = du.get('modes') or []
            ids = [m.get('id') for m in modes]
            if not modes or any(i not in MODES for i in ids) or len(set(ids)) != len(ids):
                self.err(t, 'durations.modes', f'one entry per mode, ids from {MODES}', f'got {ids!r}')
            mins = [m.get('minutes') for m in modes]
            if any(not isinstance(m, int) or m <= 0 for m in mins):
                self.err(t, 'durations.modes[].minutes', 'positive whole minutes', f'got {mins!r}')
            elif mins != sorted(mins):
                self.err(t, 'durations.modes', 'modes in increasing duration (short ≤ balanced ≤ full)', f'got {mins!r}')
        dist = t.get('distance')
        st = self._known(t, 'distance', dist, ('confirmed', 'provisional', 'unknown'))
        if st in ('confirmed', 'provisional') and (not isinstance(dist.get('metres'), int) or dist['metres'] <= 0):
            self.err(t, 'distance.metres', 'a positive whole number of metres', f'got {dist.get("metres")!r}')
        de = t.get('detours')
        st = self._known(t, 'detours', de, ('confirmed', 'unknown'))
        if st == 'confirmed' and not isinstance(de.get('items'), list):
            self.err(t, 'detours.items', 'a list (empty list = zero confirmed detours)', f'got {de.get("items")!r}')
        for i, f in enumerate(t.get('features', [])):
            self._ref(t, f'features[{i}]', 'feature', f)
        # route ------------------------------------------------------------------------------------------------
        route = t.get('route')
        if route is None:
            if sellable:
                self.err(t, 'route', 'a route with entries for a purchasable tour', 'missing')
            return
        if route.get('type') not in ROUTE_TYPES:
            self.err(t, 'route.type', ' | '.join(ROUTE_TYPES), f'got {route.get("type")!r}')
        entries = route.get('entries') or []
        stops = []
        prev = None
        for i, e in enumerate(entries):
            kinds = [k for k in ('stop', 'story', 'detour', 'navigation') if k in e]
            if len(kinds) != 1:
                self.err(t, f'route.entries[{i}]', 'exactly one of stop | story | detour | navigation', f'got {sorted(e)}')
                continue
            k = kinds[0]
            if k == 'stop':
                s = self._ref(t, f'route.entries[{i}].stop', 'stop', e['stop'], public_needed=False)
                if s and d and s.get('destination') != d.get('id'):
                    self.err(t, f'route.entries[{i}].stop', f'a stop in {d.get("id")}', f'stop {e["stop"]!r} belongs to {s.get("destination")!r}')
                stops.append(e['stop'])
            elif k == 'story':
                self._ref(t, f'route.entries[{i}].story', 'story', e['story'])
                if prev != 'stop':
                    self.err(t, f'route.entries[{i}]', 'a story placed between two stops', 'it does not follow a stop')
            elif k == 'detour':
                if (t.get('detours') or {}).get('status') != 'confirmed':
                    self.err(t, f'route.entries[{i}]', 'detour entries only when detours.status is confirmed', 'detour data is not established')
            prev = k
        if entries:
            if 'stop' not in entries[0] or 'stop' not in entries[-1]:
                self.err(t, 'route.entries', 'a route that starts and ends with a stop', 'first or last entry is not a stop')
            body = stops[:-1] if route.get('type') == 'circular' and len(stops) > 1 and stops[0] == stops[-1] else stops
            if len(set(body)) != len(body):
                self.err(t, 'route.entries', 'each stop once (a circular route may repeat the first stop at the end)', 'a stop repeats')
            if route.get('type') == 'point_to_point' and len(stops) > 1 and stops[0] == stops[-1]:
                self.err(t, 'route.type', 'circular when the route returns to its first stop', 'point_to_point route ends where it starts')
            pvs = (t.get('preview') or {}).get('stops')
            if isinstance(pvs, int) and pvs > len(body):
                self.err(t, 'preview.stops', f'at most the {len(body)} stops of the route', f'got {pvs}')
        elif sellable:
            self.err(t, 'route.entries', 'at least one stop', 'the route is empty')
        if t.get('practical'):
            for k, v in t['practical'].items():
                self.localized(t, f'practical.{k}', v)

    def _faq(self, f):
        self.localized(f, 'q', f.get('q'))
        self.localized(f, 'a', f.get('a'))
        sc = f.get('scope') or {}
        if sc.get('type') not in ('global', 'destination', 'tour'):
            self.err(f, 'scope.type', 'global | destination | tour', f'got {sc.get("type")!r}')
        elif sc['type'] != 'global':
            self._ref(f, 'scope.id', sc['type'], sc.get('id'))

    def _placements(self):
        ctx = ('placement', 'placements', 'placements.json')
        for key, spec in self.placements.items():
            if key.startswith('_'):
                continue
            kind = spec.get('kind')
            ids = spec.get('ids') if 'ids' in spec else [spec.get('id')]
            for i, rid in enumerate(ids):
                target = self.get(kind, rid)
                if target is None:
                    self.err(ctx, f'{key}.ids[{i}]', f'the id of an existing {kind}', f'no {kind} with id {rid!r}')
                elif target.get('publication', 'published') != 'published':
                    # a list placement simply skips the record; a single required placement (e.g. the demo tour) must be re-pointed
                    single = 'id' in spec
                    self.err(ctx, f'{key}.ids[{i}]' if not single else f'{key}.id', f'a published {kind}',
                             f'{rid!r} is {target.get("publication")}; ' + ('choose another record for this placement' if single
                                                                         else 'it is left out of this selection'),
                             level='error' if single else 'warning')

    # ----------------------------------------------------------------------------------------------- derivation
    def derive(self):
        if self.errors():
            return
        order = lambda r: (r.get('order', 1000), r['id'])
        self.destinations.sort(key=order)
        self.tours.sort(key=order)
        pub = [t for t in self.tours if t['publication'] == 'published']
        self.listed_tours = pub
        for t in self.tours:
            t['_dest'] = self.get('destination', t['destination'])
            t['_page'] = t['publication'] == 'published' and t['availability'] in ('available', 'temporarily_unavailable') \
                and t['_dest']['publication'] == 'published'
            entries = (t.get('route') or {}).get('entries') or []
            stops, pos, stories = [], 0, []
            for e in entries:
                if 'stop' in e:
                    pos += 1
                    stops.append(e['stop'])
                elif 'story' in e:
                    stories.append((e['story'], pos, pos + 1))
            if (t.get('route') or {}).get('type') == 'circular' and len(stops) > 1 and stops[0] == stops[-1]:
                stops = stops[:-1]
            t['_stops'], t['_stories'] = stops, stories
        for d in self.destinations:
            ts = [t for t in pub if t['destination'] == d['id']]
            d['_tours'] = ts
            d['_available'] = [t for t in ts if t['availability'] == 'available']
            d['_soon'] = [t for t in ts if t['availability'] == 'coming_soon']
            d['_page'] = d['publication'] == 'published' and any(t['_page'] for t in ts) and bool(d.get('page'))
            d['_status'] = 'available' if d['_available'] else 'coming_soon'
        for s in self.stories:
            s['_tours'] = [(t, a, b) for t in pub if t['_page'] for (sid, a, b) in t['_stories'] if sid == s['id']]
        for c in self.countries:
            c['_destinations'] = [d for d in self.destinations if d['country'] == c['id'] and d['publication'] == 'published']
        self._claims()

    def _claims(self):
        """Site-wide sentences such as "First 2 stops free on every tour" must hold for every purchasable tour."""
        sell = [t for t in self.listed_tours if t['availability'] == 'available']
        self.claims = {}
        for name, get in (('preview_stops', lambda t: (t['preview'] or {}).get('stops') if t['preview'].get('status') == 'confirmed' else None),
                          ('devices', lambda t: t['commercial'].get('entitlement', {}).get('devices'))):
            vals = {get(t) for t in sell}
            if len(vals) == 1 and None not in vals:
                self.claims[name] = vals.pop()
            else:
                self.claims[name] = None
                detail = ', '.join(f'{t["id"]}={get(t)}' for t in sell)
                self.issues.append(Issue('error' if self.dataset == 'production' else 'warning', 'site claim', name,
                                         'templates', f'all-tours.{name}',
                                         'one value shared by every available tour (site-wide copy states it for "every tour")',
                                         f'values differ: {detail}; reword the site-wide copy before publishing'))

    def errors(self):
        return [i for i in self.issues if i.level == 'error']
