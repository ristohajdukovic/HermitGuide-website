"""Load, validate and derive the Hermit Guide content catalogue.

One content directory (src/content, next/content or fixtures/content) holds every authoritative record.
`load(path)` returns a Catalog; `Catalog.issues` lists validation problems (errors block the build).
"""
import json, re
from datetime import date
from pathlib import Path

PUBLICATION = ('draft', 'published', 'archived')
AVAILABILITY = ('available', 'coming_soon', 'temporarily_unavailable')
# verification state of a fact: confirmed product information, a provisional website value, a value proposed by the
# app handoff (never shown), a planned value (never shown as a fact), or nothing known yet
STATES = ('confirmed', 'provisional', 'proposed', 'planned', 'unannounced', 'unknown')
SHOWN = ('confirmed', 'provisional')                      # states the website may display
ROLES = ('core', 'flexible', 'micro')                     # stop role within one tour
CLAIM_FORMS = ('uniform', 'all', 'some', 'none')
# Task 10: optional form when exactly one tour is available: the copy names that tour instead of saying "every tour"
CLAIM_SINGLE = 'single'
# Task 10: what of a story may be public. editorial: a reviewed article with its own page; excerpt: the title (and a short
# excerpt) on cards and tour pages; private: the narration stays in the app, nothing but the title inside its tour's route
STORY_VISIBILITY = ('editorial', 'excerpt', 'private')
STORY_FORBIDDEN = ('narration', 'script', 'narration_text', 'full_text')    # app narration never lives in website content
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
        # Task 11: page copy of the static templates (content/copy/*.json), same format as ui.json, merged into one key space
        copy_dir = r / 'copy' if (r / 'copy').is_dir() or not self.base else self.base / 'copy'
        self.ui_files = {k: 'ui.json' for k in self.ui}
        self._copy_dupes = []
        for f in sorted(copy_dir.glob('*.json')) if copy_dir.is_dir() else []:
            for k, v in _read(f).items():
                if k.startswith('_'):
                    continue
                if k in self.ui:
                    self._copy_dupes.append((k, f.name, self.ui_files[k]))
                self.ui[k] = v
                self.ui_files[k] = f'copy/{f.name}'
        self.placements = _read(r / 'placements.json')
        self.pages = cfg('pages')
        # Task 04: shared navigation (header, menu, breadcrumbs, footer). Optional: older content sets have none.
        nav = [d / 'navigation.json' for d in (r, self.base) if d and (d / 'navigation.json').exists()]
        self.navigation = _read(nav[0]) if nav else None
        self.countries = _records(r, 'countries', 'country', True)
        self.themes = _records(r, 'themes', 'theme', True)
        self.features = _records(r if (r / 'features.json').exists() or not self.base else self.base, 'features', 'feature', True)
        self.destinations = _records(r, 'destinations', 'destination', False)
        self.tours = _records(r, 'tours', 'tour', False)
        self.stops = _records(r, 'stops', 'stop', True)
        self.stories = _records(r, 'stories', 'story', True)
        self.faqs = _records(r, 'faqs', 'faq', True)
        self.locs = self.locales['order']
        self.default_loc = self.locales.get('default', self.locs[0])   # the language at the site root (no URL prefix)
        self.dataset = self.site.get('dataset', 'production')
        # Task 09: only the handoff demonstration dataset may display proposed values (marked as proposed on the page)
        self.demo_proposed = self.dataset == 'handoff' and bool((self.site.get('demonstration') or {}).get('show_proposed'))
        self.shown_states = SHOWN + (('proposed',) if self.demo_proposed else ())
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
                if self.dataset == 'handoff' and rec.get('demonstration') is not True:     # Task 09: proposed app-handoff demo
                    self.err(rec, 'demonstration', 'true on every record of the handoff demonstration dataset',
                             'proposed handoff values may only live in explicitly marked demonstration records')
                if self.dataset == 'production' and rec.get('proposed_handoff'):
                    self.err(rec, 'proposed_handoff', 'no proposed handoff records in the production content directory',
                             'proposed app-handoff demonstrations stay in fixtures/handoff')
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
        editorial = [r for r in self.stories if r.get('visibility') == 'editorial']
        for kind, coll in (('tour', self.tours), ('destination', self.destinations), ('story', editorial)):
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

    ART_STATES = ('none', 'in_preparation')     # Task 08.1: artwork intentionally absent, or being prepared

    def _art(self, rec, field, ref):
        """Destination artwork is optional (Task 08.1): absent, null, or {"status": "none" | "in_preparation"} uses the
        generic fallback; a path must exist (an invalid path is still an error); anything else is an error."""
        if ref is None:
            return
        if isinstance(ref, dict):
            if ref.get('status') not in self.ART_STATES:
                self.err(rec, field, 'a media path, or {"status": "none"} / {"status": "in_preparation"}', f'got {ref!r}')
            return
        self._media(rec, field, ref)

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
            self._art(d, 'card_art', d.get('card_art'))
            if d.get('page'):          # a page needs its own editorial content; tours are optional (Task 03.1)
                self._art(d, 'stamp.art', (d.get('stamp') or {}).get('art'))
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
        elif coords.get('status') not in (None, 'unknown', 'confirmed', 'provisional') or (coords.get('status') != 'unknown' and not
                                                               all(isinstance(coords.get(k), (int, float)) for k in ('lat', 'lng'))):
            self.err(s, 'coordinates', '{"lat": number, "lng": number[, "status": confirmed | provisional]} or {"status": "unknown"}', f'got {coords!r}')
        for key in ('location', 'access', 'name_in_sentence', 'street'):
            if s.get(key) is not None:
                self.localized(s, key, s.get(key))
        if s.get('art'):
            self._media(s, 'art', s['art'])

    def _story(self, s):
        self._localized_in(s, 'title', s.get('title'), s.get('locales') or self.locs)
        if s.get('publication') not in PUBLICATION:
            self.err(s, 'publication', ' | '.join(PUBLICATION), f'got {s.get("publication")!r}')
        if s.get('availability', 'available') not in ('available', 'coming_soon'):
            self.err(s, 'availability', 'available | coming_soon', f'got {s.get("availability")!r}')
        self._ref(s, 'destination', 'destination', s.get('destination'))
        vis = s.get('visibility', 'excerpt')
        if vis not in STORY_VISIBILITY:
            self.err(s, 'visibility', ' | '.join(STORY_VISIBILITY), f'got {vis!r}')
        for k in STORY_FORBIDDEN:
            if k in s:
                self.err(s, k, 'no narration text in website content', 'app narration scripts stay in the app (Task 10 §5)')
        only = s.get('locales')
        if only is not None and (not isinstance(only, list) or not only or any(l not in self.locs for l in only)):
            self.err(s, 'locales', f'a non-empty list of website locales ({", ".join(self.locs)})', f'got {only!r}')
        shown_locs = only or self.locs
        if 'label_public' in s and (vis != 'private' or not isinstance(s['label_public'], bool)):
            self.err(s, 'label_public', 'true or false, on a private story only', 'it says whether a private story\'s title may appear as a label in its tour route')
        if vis == 'private':
            for k in ('excerpt', 'article', 'audio_sample', 'slug', 'art'):
                if s.get(k) is not None:
                    self.err(s, k, 'nothing public on a private story (only its title, inside its tour route)',
                             'private narration must never reach the website')
            return
        if s.get('excerpt') is not None:
            self._localized_in(s, 'excerpt', s['excerpt'], shown_locs)
        if s.get('art'):
            self._media(s, 'art', s['art'])
        smp = s.get('audio_sample')
        if smp is not None:
            st = self._state(s, 'audio_sample', smp)
            if smp.get('kind') not in ('recorded', 'representative', 'test'):
                self.err(s, 'audio_sample.kind', 'recorded | representative | test (fixtures only)', f'got {smp.get("kind")!r}')
            if smp.get('kind') == 'test' and self.dataset == 'production':
                self.err(s, 'audio_sample.kind', 'no technical test audio in production content', 'test audio stays in fixtures')
            if st in SHOWN:
                self._media(s, 'audio_sample.src', smp.get('src'))
                if smp.get('language') not in self.languages:
                    self.err(s, 'audio_sample.language', f'a language id ({", ".join(self.languages)})', f'got {smp.get("language")!r}')
        art = s.get('article')
        if vis == 'editorial':
            if not isinstance(s.get('slug'), str) or not SLUG.match(s['slug']):
                self.err(s, 'slug', 'a URL slug for the story page', f'got {s.get("slug")!r}')
            if not isinstance(art, dict) or art.get('status') not in ('draft', 'approved'):
                self.err(s, 'article.status', 'draft | approved (an editorial story is an article under review or approved)',
                         f'got {art!r}' if not isinstance(art, dict) else f'got {art.get("status")!r}')
                return
            if art.get('kind') not in ('history', 'legend', 'mixed'):
                self.err(s, 'article.kind', 'history | legend | mixed (readers always know which is which)', f'got {art.get("kind")!r}')
            if art['status'] == 'approved':
                # Task 10.1: the length is an editorial guideline (site.json story_page), not a hard rule. A shorter article
                # is published only when its approval says so (article.length_exception: who approved it and why); below
                # floor_words nothing is published: no empty articles, no padding
                rule = (self.site.get('story_page') or {})
                need_p, need_w, floor = rule.get('min_paragraphs', 3), rule.get('min_words', 250), rule.get('floor_words', 60)
                exc = art.get('length_exception')
                if exc is not None and not (isinstance(exc, str) and exc.strip()):
                    self.err(s, 'article.length_exception', 'who approved the shorter article and why', f'got {exc!r}')
                for loc in shown_locs:
                    body = (art.get('body') or {}).get(loc)
                    if not isinstance(body, list) or not body or not all(isinstance(x, str) and x.strip() for x in body):
                        self.err(s, f'article.body.{loc}', 'a list of non-empty paragraphs', f'got {body!r:.60}')
                        continue
                    words = sum(len(x.split()) for x in body)
                    if words < floor:
                        self.err(s, f'article.body.{loc}', f'at least {floor} words (site.json story_page.floor_words)',
                                 f'{words} words: too little to publish as an article, even with an approved exception')
                    elif (len(body) < need_p or words < need_w) and not (isinstance(exc, str) and exc.strip()):
                        self.err(s, f'article.body.{loc}', f'the editorial guideline of {need_p} paragraphs and {need_w} words, '
                                 'or article.length_exception recording an approved shorter article',
                                 f'{len(body)} paragraphs, {words} words')
                if not art.get('sources'):
                    self.err(s, 'article.sources', 'at least one source the editors checked', 'an approved article names its sources')
                for i, src in enumerate(art.get('sources') or []):
                    if not isinstance(src, dict) or not src.get('title'):
                        self.err(s, f'article.sources[{i}]', '{"title": "...", "url": "https://..."}', f'got {src!r}')
                for k in ('published', 'reviewed'):
                    if art.get(k) is not None:
                        try:
                            date.fromisoformat(art[k])
                        except (TypeError, ValueError):
                            self.err(s, f'article.{k}', 'an ISO date (YYYY-MM-DD), never invented', f'got {art[k]!r}')
        elif art is not None:
            self.err(s, 'article', 'an article only on an editorial story', f'visibility is {vis}')

    def _localized_in(self, rec, field, value, locs):
        """A localized field that must have text in the given locales (a locale-only story needs only its own)."""
        if not isinstance(value, dict) or any(not isinstance(value.get(l), str) or not value[l].strip() for l in locs):
            self.err(rec, field, f'text in {", ".join(locs)}', f'got {value!r:.80}')

    def _state(self, t, field, value, allowed=STATES):
        """A fact object carries its verification state; unknown is explicit, never the same as missing, empty, false or zero."""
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
        for key in ('subtitle', 'description', 'seo_description'):
            if t.get(key) is not None:
                self.localized(t, key, t.get(key))
        if not re.match(r'^[A-Z]{2,4}$', str(t.get('code', ''))):
            self.err(t, 'code', 'a 2–4 letter badge code for search results (e.g. IV)', f'got {t.get("code")!r}')
        self.localized(t, 'search_keywords', t.get('search_keywords'), required=False)
        if t.get('art') is not None:          # optional: a tour without its own stamp uses its destination's card art
            self._media(t, 'art', t.get('art'))
        sellable = pub == 'published' and av in ('available', 'temporarily_unavailable')
        SH = self.shown_states
        need = lambda field, st: sellable and not self.demo_proposed and st not in SH and self.err(
            t, f'{field}.status', 'confirmed or provisional for a published, purchasable tour',
            f'got {st!r}; proposed, planned and unknown values are never shown as facts')
        # commercial ---------------------------------------------------------------------------------------------
        com = t.get('commercial')
        if not isinstance(com, dict):
            self.err(t, 'commercial', 'an object with status, price_status and, once announced, currency and price', 'missing')
        else:
            st = self._state(t, 'commercial', com)
            ps = com.get('price_status')
            if ps not in ('announced', 'unannounced'):
                self.err(t, 'commercial.price_status', 'announced | unannounced (an unannounced price is not a free tour)', f'got {ps!r}')
            if sellable and ps != 'announced' and not self.demo_proposed:
                self.err(t, 'commercial.price_status', 'announced for a published, purchasable tour',
                         'a missing price must not silently become a free tour')
            if ps == 'announced':
                need('commercial', st)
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
            if sellable and not self.demo_proposed and (not isinstance(ent, dict) or not isinstance(ent.get('devices'), int) or ent['devices'] < 1):
                self.err(t, 'commercial.entitlement.devices', 'the number of phones one purchase covers (integer ≥ 1)', f'got {ent!r}')
            if com.get('purchase_unit', 'tour') != 'tour':
                self.err(t, 'commercial.purchase_unit', '"tour" (one purchase of one tour)', f'got {com.get("purchase_unit")!r}')
        # facts that may be unknown, planned, proposed, provisional or confirmed --------------------------------------------
        pv = t.get('preview')
        st = self._state(t, 'preview', pv)
        if st in SHOWN + ('proposed',) and (not isinstance(pv.get('stops'), int) or pv['stops'] < 0):
            self.err(t, 'preview.stops', 'the number of free stops (integer; 0 = no free preview)', f'got {pv.get("stops")!r}')
        need('preview', st)
        nar = t.get('narration')
        st = self._state(t, 'narration', nar)
        if st in SHOWN + ('planned', 'proposed'):
            langs = nar.get('languages')
            if not langs or any(l not in self.languages for l in langs):
                self.err(t, 'narration.languages', f'a non-empty list of language ids ({", ".join(self.languages)})', f'got {langs!r}')
        elif st in ('unannounced', 'unknown') and nar.get('languages'):
            self.err(t, 'narration.languages', 'no languages while the status is ' + st, 'a placeholder language would match the language filter')
        need('narration', st)
        qa = t.get('qa')
        st = self._state(t, 'qa', qa)
        if st in SHOWN + ('proposed', 'planned') and not isinstance(qa.get('available'), bool):
            self.err(t, 'qa.available', 'true or false (conversational questions in the app for this tour)', f'got {qa.get("available")!r}')
        aid = t.get('app_product_id')
        if aid is not None:
            st = self._state(t, 'app_product_id', aid)
            if st != 'unknown' and not (isinstance(aid.get('value'), str) and aid['value']):
                self.err(t, 'app_product_id.value', 'the app catalogue identifier (independent of the website id)', f'got {aid.get("value")!r}')
        du = t.get('durations')
        st = self._state(t, 'durations', du)
        if st in SHOWN + ('proposed',):
            modes = du.get('modes') or []
            ids = [m.get('id') for m in modes]
            # Task 09: other mode names are allowed when the mode carries its own localized label
            bad = [i for i, m in zip(ids, modes) if i not in MODES and not (isinstance(i, str) and ID.match(i) and m.get('label'))]
            if not modes or bad or len(set(ids)) != len(ids):
                self.err(t, 'durations.modes', f'one entry per mode, ids from {MODES} or another id with a "label"', f'got {ids!r}')
            for i, m in enumerate(modes):
                if m.get('label') is not None:
                    self.localized(t, f'durations.modes[{i}].label', m['label'])
                if m.get('description') is not None:
                    self.localized(t, f'durations.modes[{i}].description', m['description'])
            total = du.get('experience_minutes')      # Task 09: one estimate for the whole experience (modes without their own)
            if total is not None and (not isinstance(total, int) or isinstance(total, bool) or total <= 0):
                self.err(t, 'durations.experience_minutes', 'positive whole minutes (estimated time for the whole experience)', f'got {total!r}')
            mins = [m.get('experience_minutes') for m in modes]
            own = [m for m in mins if m is not None]
            if any(not isinstance(m, int) or isinstance(m, bool) or m <= 0 for m in own) or (len(own) != len(mins) and total is None):
                self.err(t, 'durations.modes[].experience_minutes', 'positive whole minutes (estimated time on the walk), or a tour-level '
                         'durations.experience_minutes for modes without their own', f'got {mins!r}')
            elif own != sorted(own):
                self.err(t, 'durations.modes', 'modes in increasing duration (short ≤ balanced ≤ full)', f'got {mins!r}')
            for i, m in enumerate(modes):
                au = m.get('audio')
                ast = self._state(t, f'durations.modes[{i}].audio', au)
                if ast not in (None, 'unknown', 'unannounced', 'planned'):
                    okm = isinstance(au.get('minutes'), int) and au['minutes'] > 0
                    oks = isinstance(au.get('seconds'), int) and au['seconds'] > 0      # Task 09: measured length in seconds
                    if not (okm or oks):
                        self.err(t, f'durations.modes[{i}].audio.minutes', 'measured narration length: whole minutes or "seconds"', f'got {au!r}')
        dist = t.get('distance')
        st = self._state(t, 'distance', dist)
        if st in SHOWN + ('proposed',) and (not isinstance(dist.get('metres'), int) or dist['metres'] <= 0):
            self.err(t, 'distance.metres', 'a positive whole number of metres', f'got {dist.get("metres")!r}')
        self._state(t, 'detours', t.get('detours'))
        for i, f in enumerate(t.get('features', [])):
            if not isinstance(f, dict):
                self.err(t, f'features[{i}]', '{"id": feature id, "status": confirmed | provisional | …}', f'got {f!r}')
                continue
            self._ref(t, f'features[{i}].id', 'feature', f.get('id'))
            self._state(t, f'features[{i}]', f)
        # route ----------------------------------------------------------------------------------------------------
        route = t.get('route')
        if route is None:
            if sellable:
                self.err(t, 'route', 'a route with entries for a purchasable tour', 'missing')
            self._samples(t, {})
            return
        st = self._state(t, 'route', route)
        need('route', st)
        if route.get('type') not in ROUTE_TYPES:
            self.err(t, 'route.type', ' | '.join(ROUTE_TYPES), f'got {route.get("type")!r}')
        ids = {}

        def entries(lst, where, core):
            stops, prev = [], None
            for i, e in enumerate(lst):
                f = f'{where}[{i}]'
                kinds = [k for k in ('stop', 'story', 'navigation') if k in e]
                if len(kinds) != 1:
                    self.err(t, f, 'exactly one of stop | story | navigation (detours are branches)', f'got {sorted(e)}')
                    continue
                eid = e.get('id')
                if not isinstance(eid, str) or not ID.match(eid):
                    self.err(t, f'{f}.id', 'a stable entry id, unique within the tour (e.g. "r01", "r01-story")', f'got {eid!r}')
                elif eid in ids:
                    self.err(t, f'{f}.id', 'an entry id unique within the tour (core route and branches)', f'"{eid}" is also used at {ids[eid]}')
                else:
                    ids[eid] = f
                k = kinds[0]
                if k == 'stop':
                    s = self._ref(t, f'{f}.stop', 'stop', e['stop'], public_needed=False)
                    if s and d and s.get('destination') != d.get('id'):
                        self.err(t, f'{f}.stop', f'a stop in {d.get("id")}', f'stop {e["stop"]!r} belongs to {s.get("destination")!r}')
                    if e.get('role', 'core') not in ROLES:
                        self.err(t, f'{f}.role', ' | '.join(ROLES) + ' (the role belongs to this tour, not to the landmark)', f'got {e.get("role")!r}')
                    stops.append(e)
                elif k == 'story':
                    self._ref(t, f'{f}.story', 'story', e['story'])
                    if core and prev != 'stop':
                        self.err(t, f, 'a walking story placed between two stops', 'it does not follow a stop')
                prev = k
            return stops

        core = route.get('entries') or []
        stops = entries(core, 'route.entries', True)
        if core:
            if 'stop' not in core[0] or 'stop' not in core[-1]:
                self.err(t, 'route.entries', 'a route that starts and ends with a stop', 'first or last entry is not a stop')
            sids = [e['stop'] for e in stops]
            body = sids[:-1] if route.get('type') == 'circular' and len(sids) > 1 and sids[0] == sids[-1] else sids
            if len(set(body)) != len(body):
                self.err(t, 'route.entries', 'each stop once (a circular route may repeat the first stop at the end)', 'a stop repeats')
            if route.get('type') == 'point_to_point' and len(sids) > 1 and sids[0] == sids[-1]:
                self.err(t, 'route.type', 'circular when the route returns to its first stop', 'point_to_point route ends where it starts')
            numbered = [e for e in stops if e.get('role', 'core') != 'micro']
            pvs = (t.get('preview') or {}).get('stops')
            if isinstance(pvs, int) and pvs > len(numbered):
                self.err(t, 'preview.stops', f'at most the {len(numbered)} numbered stops of the route', f'got {pvs}')
        elif sellable:
            self.err(t, 'route.entries', 'at least one stop', 'the route is empty')
        order = {e.get('id'): i for i, e in enumerate(core)}
        detours = 0
        for b, br in enumerate(route.get('branches') or []):
            f = f'route.branches[{b}]'
            bid = br.get('id')
            if not isinstance(bid, str) or not ID.match(bid) or bid in ids:
                self.err(t, f'{f}.id', 'a stable branch id, unique within the tour', f'got {bid!r}')
            else:
                ids[bid] = f
            if br.get('kind') not in ('detour', 'alternative'):
                self.err(t, f'{f}.kind', 'detour (optional side trip) | alternative (another way between two points)', f'got {br.get("kind")!r}')
            open_ends = br.get('kind') == 'detour' and br.get('leaves') is None and br.get('rejoins') is None
            for end in ('leaves', 'rejoins'):           # Task 09: a detour may leave both points unspecified (not yet known)
                ref = br.get(end)
                if not open_ends and (ref not in order or 'stop' not in core[order[ref]]):
                    self.err(t, f'{f}.{end}', 'the id of a stop entry on the core route (a detour may omit both)', f'got {ref!r}')
            if br.get('summary') is not None:
                self.localized(t, f'{f}.summary', br['summary'])
            if br.get('leaves') in order and br.get('rejoins') in order and order[br['rejoins']] < order[br['leaves']]:
                self.err(t, f'{f}.rejoins', 'a point at or after the departure point', f'{br["rejoins"]} comes before {br["leaves"]}')
            if not br.get('entries'):
                self.err(t, f'{f}.entries', 'at least one stop or story on the branch', 'empty')
            entries(br.get('entries') or [], f'{f}.entries', False)
            for k in ('extra_metres', 'extra_minutes'):
                v = br.get(k)
                if v is not None and not (isinstance(v, dict) and v.get('status') in STATES and (v.get('status') not in SHOWN + ('proposed',)
                                                                                                 or (isinstance(v.get('value'), int) and v['value'] >= 0))):
                    self.err(t, f'{f}.{k}', '{"status": …, "value": whole number ≥ 0} or {"status": "unknown"}', f'got {v!r}')
            if br.get('kind') == 'detour':
                detours += 1
                self.localized(t, f'{f}.title', br.get('title'))
        self._route_extras(t, route, ids)
        dst = (t.get('detours') or {}).get('status')
        if detours and dst not in SHOWN + ('proposed',):
            self.err(t, 'detours.status', 'confirmed or provisional when the route has detour branches', f'got {dst!r} with {detours} detour branch(es)')
        if t.get('practical'):
            for k, v in t['practical'].items():
                if k == 'start':
                    self.err(t, 'practical.start', 'no start sentence: it is derived from the route (stop location and access)',
                             'remove it, and give the first stop "location" and "access" phrases instead')
                else:
                    self.localized(t, f'practical.{k}', v)
        self._samples(t, ids)
        self._tour_page_fields(t)
        if t.get('redirect_to') is not None:
            if pub != 'archived':
                self.err(t, 'redirect_to', 'only on an archived tour', f'the tour is {pub}')

    SUMMARY_KEYS = ('core_stops', 'micro_stops', 'optional_stops', 'total_stops', 'segments', 'stories_unique', 'recordings_unique', 'story_occurrences')

    def _route_extras(self, t, route, ids):
        """Task 09: optional declared route counts (route.summary) and route geometry (route.geometry)."""
        sm = route.get('summary')
        if sm is not None:
            if self._state(t, 'route.summary', sm):
                for k, v in sm.items():
                    if k == 'status':
                        continue
                    if k not in self.SUMMARY_KEYS:
                        self.err(t, f'route.summary.{k}', ' | '.join(self.SUMMARY_KEYS), f'unknown key {k!r}')
                    elif not isinstance(v, int) or isinstance(v, bool) or v < 0:
                        self.err(t, f'route.summary.{k}', 'a whole number ≥ 0', f'got {v!r}')
                for k in ('stories_unique', 'recordings_unique'):
                    if isinstance(sm.get(k), int) and isinstance(sm.get('story_occurrences'), int) and sm['story_occurrences'] < sm[k]:
                        self.err(t, 'route.summary.story_occurrences', f'at least {k}', f'{sm["story_occurrences"]} < {sm[k]}')
                # Task 09.1: declared counts must agree with a complete list of entries (never two different "9 stops")
                ents = route.get('entries') or []
                if route.get('type') == 'circular' and len(ents) > 1 and ents[-1].get('stop') and ents[-1].get('stop') == ents[0].get('stop'):
                    ents = ents[:-1]
                stops_e = [e for e in ents if 'stop' in e]
                micro_e = [e for e in stops_e if e.get('role') == 'micro']
                adv = len(stops_e) - (0 if route.get('micro_in_count') else len(micro_e))
                if isinstance(sm.get('core_stops'), int) and sm['core_stops'] < adv:
                    self.err(t, 'route.summary.core_stops', f'at least the {adv} stops listed in route.entries', f'got {sm["core_stops"]}')
                if isinstance(sm.get('core_stops'), int) and sm['core_stops'] == adv and isinstance(sm.get('micro_stops'), int) and sm['micro_stops'] != len(micro_e):
                    self.err(t, 'route.summary.micro_stops', f'{len(micro_e)} (the brief stops listed in route.entries)', f'got {sm["micro_stops"]}')
                if isinstance(sm.get('total_stops'), int) and isinstance(sm.get('core_stops'), int) and isinstance(sm.get('optional_stops'), int) \
                        and sm['total_stops'] != sm['core_stops'] + sm['optional_stops'] + (0 if route.get('micro_in_count') else sm.get('micro_stops', 0)):
                    self.err(t, 'route.summary.total_stops', 'core_stops + optional_stops (+ brief stops not counted in core_stops)', f'got {sm["total_stops"]}')
        if route.get('micro_in_count') not in (None, True, False):
            self.err(t, 'route.micro_in_count', 'true (brief stops are numbered and counted as stops) or false (default)', f'got {route["micro_in_count"]!r}')
        geo = route.get('geometry')
        if geo is not None:
            st = self._state(t, 'route.geometry', geo)
            pt = lambda p: isinstance(p, list) and len(p) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in p)
            if st in SHOWN + ('proposed',):
                if not (isinstance(geo.get('core'), list) and len(geo['core']) >= 2 and all(pt(p) for p in geo['core'])):
                    self.err(t, 'route.geometry.core', 'a list of [lat, lng] points along the walked path (at least 2)', f'got {geo.get("core")!r}')
                for bid, line in (geo.get('branches') or {}).items():
                    if bid not in ids:
                        self.err(t, f'route.geometry.branches.{bid}', 'the id of a branch of this tour', 'no such branch')
                    elif not (isinstance(line, list) and len(line) >= 2 and all(pt(p) for p in line)):
                        self.err(t, f'route.geometry.branches.{bid}', 'a list of [lat, lng] points (at least 2)', f'got {line!r}')

    def _tour_page_fields(self, t):
        """Task 09: optional tour-page content. None of these is required; a simple tour needs none of them."""
        for i, h in enumerate(t.get('highlights') or []):
            self.localized(t, f'highlights[{i}].title', h.get('title'))
            self.localized(t, f'highlights[{i}].text', h.get('text'))
        for i, rid in enumerate(t.get('related') or []):
            r = self._ref(t, f'related[{i}]', 'tour', rid)
            if r is not None and rid == t.get('id'):
                self.err(t, f'related[{i}]', 'another tour', 'a tour cannot be related to itself')
        smp = t.get('audio_sample')
        if smp is not None:
            st = self._state(t, 'audio_sample', smp)
            if smp.get('kind') not in ('recorded', 'representative', 'test'):
                self.err(t, 'audio_sample.kind', 'recorded (from this tour) | representative (recorded, not from this tour) | test (fixtures only)', f'got {smp.get("kind")!r}')
            if smp.get('kind') == 'test' and self.dataset == 'production':
                self.err(t, 'audio_sample.kind', 'no technical test audio in production content', 'test audio stays in fixtures')
            if st in SHOWN + ('proposed',):
                self._media(t, 'audio_sample.src', smp.get('src'))
                d = smp.get('duration_seconds')
                if d is not None and (not isinstance(d, int) or isinstance(d, bool) or d <= 0):
                    self.err(t, 'audio_sample.duration_seconds', 'whole seconds > 0 (the measured file length)', f'got {d!r}')
                if smp.get('language') not in self.languages:
                    self.err(t, 'audio_sample.language', f'a language id ({", ".join(self.languages)})', f'got {smp.get("language")!r}')
                for k in ('title', 'transcript'):
                    if smp.get(k) is not None:
                        self.localized(t, f'audio_sample.{k}', smp[k])

    def _samples(self, t, ids):
        for i, s in enumerate(t.get('samples') or []):
            if s.get('kind') not in ('stop', 'story', 'question'):
                self.err(t, f'samples[{i}].kind', 'stop | story | question', f'got {s.get("kind")!r}')
            elif s['kind'] == 'question':
                self.localized(t, f'samples[{i}].text', s.get('text'))
            elif s.get('entry') not in ids:
                self.err(t, f'samples[{i}].entry', 'the id of a route entry of this tour', f'got {s.get("entry")!r}')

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
                elif kind == 'story' and target.get('visibility') == 'private':
                    self.err(ctx, f'{key}.ids[{i}]' if 'ids' in spec else f'{key}.id', 'a public story (editorial or excerpt)',
                             f'{rid!r} is private narration and never appears on the website')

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
            route = t.get('route') or {}
            core = route.get('entries') or []
            if route.get('type') == 'circular' and len(core) > 1 and core[-1].get('stop') and core[-1].get('stop') == core[0].get('stop'):
                core = core[:-1]
            numbered, pos, stories, micro = [], 0, [], []
            for e in core:
                if 'stop' in e:
                    if e.get('role', 'core') == 'micro':
                        micro.append(e['stop'])
                        if not route.get('micro_in_count'):    # Task 09.1: a tour may count its brief stops as stops
                            continue
                    pos += 1
                    numbered.append(e)
                elif 'story' in e:
                    stories.append((e['story'], pos, pos + 1))
            branches = route.get('branches') or []
            branch_stops = [e['stop'] for b in branches for e in b.get('entries', []) if 'stop' in e]
            all_stories = [e['story'] for e in core if 'story' in e] + [e['story'] for b in branches for e in b.get('entries', []) if 'story' in e]
            t['_stops'] = [e['stop'] for e in numbered]          # numbered stops of the core route (core + flexible)
            t['_entries'] = {e['id']: e for e in core + [x for b in branches for x in b.get('entries', [])] if 'id' in e}
            t['_numbers'] = {e['id']: i + 1 for i, e in enumerate(numbered)}
            t['_stories'] = stories                               # walking stories on the core route with their positions
            t['_counts'] = {
                'stops': len(numbered),
                'core_stops': sum(1 for e in numbered if e.get('role', 'core') == 'core'),
                'flexible_stops': sum(1 for e in numbered if e.get('role') == 'flexible'),
                'micro_stops': len(micro),
                'micro_counted': sum(1 for e in numbered if e.get('role') == 'micro'),
                'branch_stops': len(set(branch_stops)),
                'optional_stops': sum(1 for e in numbered if e.get('role') == 'flexible') + len(set(branch_stops)),
                'stories_unique': len(set(all_stories)),
                'story_occurrences': len(all_stories),
                'detours': sum(1 for b in branches if b.get('kind') == 'detour'),
                'alternatives': sum(1 for b in branches if b.get('kind') == 'alternative')}
        for d in self.destinations:
            ts = [t for t in pub if t['destination'] == d['id']]
            d['_tours'] = ts
            d['_available'] = [t for t in ts if t['availability'] == 'available']
            d['_soon'] = [t for t in ts if t['availability'] == 'coming_soon']
            d['_paused'] = [t for t in ts if t['availability'] == 'temporarily_unavailable']
            # Task 03.1: a published destination with its own page content has a page, with or without tours
            d['_page'] = d['publication'] == 'published' and bool(d.get('page'))
            d['_status'] = 'available' if d['_available'] else 'coming_soon'
        for s in self.stories:
            s['_tours'] = [(t, a, b) for t in pub if t['_page'] for (sid, a, b) in t['_stories'] if sid == s['id']]
            # Task 10.1: published coming-soon tours that will tell it (never linked; only for honest counts and labels)
            s['_upcoming'] = [t for t in self.tours if t.get('publication') == 'published' and t.get('availability') == 'coming_soon'
                              and any(e.get('story') == s['id'] for e in ((t.get('route') or {}).get('entries') or []))]
            vis = s.get('visibility', 'excerpt')
            # Task 10: public = may appear on cards; a page only for an approved editorial article that can be read today
            s['_public'] = s.get('publication') == 'published' and vis in ('editorial', 'excerpt')
            s['_page'] = (s['_public'] and vis == 'editorial' and (s.get('article') or {}).get('status') == 'approved'
                          and s.get('availability', 'available') == 'available')
            if s.get('locales') and set(s['locales']) != set(self.locs) and any(
                    e.get('story') == s['id'] for t in self.tours for e in (t.get('route') or {}).get('entries', [])):
                self.err(s, 'locales', 'a story on a tour route in every website language', 'tour pages exist in every language')
        for c in self.countries:
            c['_destinations'] = [d for d in self.destinations if d['country'] == c['id'] and d['publication'] == 'published']
        self._claims()
        self._placement_targets()
        self._locales()
        self._navigation()

    def _claims(self):
        """Site-wide copy adapts to the catalogue: for each claim, every available tour has it with one value (uniform),
        every tour has it with different values (all), some tours have it (some) or none does (none)."""
        sell = [t for t in self.listed_tours if t['availability'] == 'available']
        shown = lambda v: isinstance(v, dict) and v.get('status') in SHOWN
        rules = {
            'preview': (lambda t: shown(t['preview']) and t['preview'].get('stops', 0) > 0, lambda t: t['preview'].get('stops')),
            'devices': (lambda t: t['commercial'].get('entitlement', {}).get('devices', 1) >= 2, lambda t: t['commercial']['entitlement']['devices']),
            'qa': (lambda t: shown(t.get('qa')) and t['qa'].get('available') is True, lambda t: True),
        }
        rules['preview_qa'] = (lambda t: rules['preview'][0](t) and rules['qa'][0](t), rules['preview'][1])
        # Task 10.1: the record state behind each claim; only "confirmed" lets copy speak of it as settled
        status_of = {'preview': lambda t: t['preview'].get('status'), 'devices': lambda t: t['commercial'].get('status'),
                     'qa': lambda t: (t.get('qa') or {}).get('status'),
                     'preview_qa': lambda t: 'confirmed' if t['preview'].get('status') == (t.get('qa') or {}).get('status') == 'confirmed' else 'provisional'}
        self.claims = {}
        for name, (has, value) in rules.items():
            having = [t for t in sell if has(t)]
            vals = {value(t) for t in having}
            if not having:
                state = 'none'
            elif len(having) < len(sell):
                state = 'some'
            else:
                state = 'uniform' if len(vals) == 1 else 'all'
            self.claims[name] = {'state': state, 'value': vals.pop() if len(vals) == 1 else None,
                                 'min': min((value(t) for t in having), default=None),
                                 # Task 10: one tour available: copy with a "single" form names it, never "every tour"
                                 'single': having[0] if state == 'uniform' and len(sell) == 1 else None,
                                 # Task 10.1: a single-tour catalogue never turns provisional facts into confirmed ones
                                 'confirmed': bool(having) and all(status_of[name](t) == 'confirmed' for t in having)}
        self.single_tour = sell[0] if len(sell) == 1 else None
        for key, val in self.ui.items():
            if isinstance(val, dict) and val.get('claim'):
                for loc in self.locs:
                    forms = val.get(loc)
                    missing = [f for f in CLAIM_FORMS if not isinstance(forms, dict) or f not in forms]
                    if missing:
                        self.issues.append(Issue('error', 'ui string', key, 'ui.json', f'{key}.{loc}',
                                                 f'one text per catalogue state ({", ".join(CLAIM_FORMS)})',
                                                 f'missing {", ".join(missing)}: site-wide copy must stay true for any catalogue'))
        for rule in self.site.get('editorial_claims', []):
            st = self.claims.get(rule['claim'], {}).get('state')
            if st not in ('uniform', 'all'):
                # a warning, not an error: a tour without Q&A must not block publication, but the copy needs an editorial look
                self.issues.append(Issue('warning', 'site claim', rule['claim'], 'site.json',
                                         'editorial_claims', f'"{rule["claim"]}" available on every available tour',
                                         f'catalogue state is {st}; review the editorial copy on {", ".join(rule["pages"])}: {rule["note"]}'))

    def _locales(self):
        """Website languages (locales.json): one place for ids, names, switcher codes, URL prefixes, order and default."""
        L, where = self.locales, 'locales.json'
        if self.default_loc not in self.locs:
            self.issues.append(Issue('error', 'locale', self.default_loc, where, 'default', 'a locale listed in "order"', f'order is {self.locs}'))
        site = [k for k in ('name', 'native_name', 'code', 'prefix') if any(k in L['locales'].get(l, {}) for l in self.locs)]
        if not site:
            return                                          # an older locale file without website-language settings
        prefixes = {}
        for loc in self.locs:
            cfg = L['locales'].get(loc, {})
            for k in ('name', 'native_name', 'code', 'prefix'):
                if not isinstance(cfg.get(k), str):
                    self.issues.append(Issue('error', 'locale', loc, where, f'locales.{loc}.{k}', 'a string', f'got {cfg.get(k)!r}'))
            pre = cfg.get('prefix')
            if isinstance(pre, str):
                want = '' if loc == self.default_loc else None
                if (want is not None and pre != want) or (want is None and not re.fullmatch(r'/[a-z][a-z0-9-]*', pre)):
                    self.issues.append(Issue('error', 'locale', loc, where, f'locales.{loc}.prefix',
                                             '"" for the default locale, "/<segment>" for the others', f'got {pre!r}'))
                if pre in prefixes:
                    self.issues.append(Issue('error', 'locale', loc, where, f'locales.{loc}.prefix', 'a unique URL prefix', f'also used by {prefixes[pre]}'))
                prefixes[pre] = loc

    def _navigation(self):
        """Navigation entries must name pages that exist and labels that exist in every locale."""
        nav = self.navigation
        if not nav:
            return
        static = {p['name'] for p in self.pages['static']}
        entries = [('home', nav['home']), ('cta', nav['cta'])] + [(f'primary.{e["id"]}', e) for e in nav['primary']]
        for g in nav['footer']['groups']:
            entries.append((f'footer.{g["id"]}', {'label': g['label']}))
            entries += [(f'footer.{g["id"]}', e) for e in g['links'] if not e.get('language')]
        entries += [('footer.legal', e) for e in nav['footer']['legal']]
        entries += [(f'pages.{p["name"]}', {'label': p['label']}) for p in self.pages['static'] if 'label' in p]
        for where, e in entries:
            if 'page' in e and e['page'] not in static:
                self.issues.append(Issue('error', 'navigation', where, 'navigation.json', 'page', 'a static page from pages.json', f'got {e["page"]!r}'))
            lab = self.ui.get(e.get('label'))
            if not lab or any(loc not in lab for loc in self.locs):
                self.issues.append(Issue('error', 'navigation', where, 'navigation.json', 'label', 'a ui.json key with text in every locale', f'got {e.get("label")!r}'))
        kinds = [k for e in nav['primary'] for k in e.get('kinds', [])]
        if len(kinds) != len(set(kinds)):
            self.issues.append(Issue('error', 'navigation', 'primary', 'navigation.json', 'kinds', 'each page kind under one section', f'got {kinds}'))
        feat = nav['footer'].get('featured')
        if feat and feat.get('placement') not in self.placements:
            self.issues.append(Issue('error', 'navigation', 'footer.featured', 'navigation.json', 'placement', 'a placement from placements.json', f'got {feat.get("placement")!r}'))

    def _placement_targets(self):
        """Required single placements must point at a record that can fill them; redirects at a page that exists."""
        for t in self.tours:
            r = t.get('redirect_to')
            if r is None:
                continue
            target = self.get(r.get('kind'), r.get('id')) if r.get('kind') in ('tour', 'destination') else None
            if target is None or not target.get('_page'):
                self.issues.append(Issue('error', 'tour', t['id'], t.file, 'redirect_to',
                                         'a published tour or destination with a page (a genuinely relevant replacement)',
                                         f'got {r!r}'))
        for key, need in (('demo', 'a tour with a page, a route and a narration sample'),):
            spec = self.placements.get(key)
            if not spec:
                continue
            t = self.get(spec['kind'], spec['id'])
            if t is None or t.get('publication') != 'published':
                continue
            if not t.get('_page'):          # e.g. every tour is coming soon: the phone preview is left out, nothing invented
                self.issues.append(Issue('warning', 'placement', key, 'placements.json', f'{key}.id', need,
                                         f'{spec["id"]!r} has no page right now; the phone preview on Home and How it works is hidden'))
            elif not (t['_stops'] and (t.get('demo') or {}).get('sentences')):
                self.issues.append(Issue('error', 'placement', key, 'placements.json', f'{key}.id', need, f'{spec["id"]!r} cannot fill it'))

    def errors(self):
        return [i for i in self.issues if i.level == 'error']
