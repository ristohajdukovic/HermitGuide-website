# Hermit Guide website: content architecture

This file explains where product facts live and how to change them. Visual design is in [DESIGN.md](DESIGN.md).

> **Review status (Task 03).** The new architecture is in review. Until it is approved and promoted, its sources live in
> `next/content` and `next/templates` and are built only into the review preview at `/preview/`. After promotion the same folders
> move to `src/content` and `src/templates`. Paths below are written relative to that source folder (`content/…`).

## 1. The one rule

**Every product fact is written once, in a record under `content/`.** That covers names, prices, durations, distances, stops,
languages, availability, counts, routes, stories and FAQs. Pages, cards, search, filters, counts, metadata and the German
pages are generated from those records. Never edit a generated page to change a fact.

| You want to change… | Edit | Never edit |
|---|---|---|
| a price, duration, language, stop, story, availability | `content/tours/<id>.json`, `content/stops/…`, `content/stories/…` | `src/canvas/*.dc.html`, `site/`, `canvas/de/` |
| which tours or stories a page features | `content/placements.json` | the page |
| a label produced by a component ("Duration", "First {n} stops free") | `content/ui.json` | `src/i18n/de.json` |
| static page copy that is not a product fact (headlines, legal text) | `templates/pages/<Page>.dc.html` (+ its German line in `i18n/de.json`) | — |
| layout or styling | `templates/…` and `src/css/site.css`, following DESIGN.md | — |

## 2. Directory structure

```
content/                         ← AUTHORITATIVE, edit these
  site.json                      routes, filter buckets, dataset marker
  locales.json                   locale order + number, list, duration formats, number words
  currencies.json                ISO 4217 code → symbol, minor digits, pattern
  languages.json                 narration-language vocabulary (id → name per UI language)
  countries.json  themes.json  features.json
  destinations/<id>.json         one file per destination (incl. its page copy)
  tours/<id>.json                one file per tour
  stops/<destination>.json       landmarks of a destination (shared by its tours)
  stories/<destination>.json     the one collection of stories
  faqs/<file>.json               FAQ records (global, destination or tour scope)
  placements.json                editorial selections by id (homepage feature, story picks, demo tour…)
  pages.json                     the static pages (tour and destination pages are NOT listed: they are derived)
  ui.json                        stable translation keys for everything the renderers write
  media/stamps|cards|icons/      SVG art referenced by records
templates/                       ← LAYOUT, edit only for design work
  pages/PM-*.dc.html             one template per static page
  destination.dc.html            every destination page
  tour.dc.html                   every tour page
fixtures/content/                ← fictional test catalogue (never real content)
tools/content/                   ← build code: model.py (load, validate, derive), fmt.py (formats), render.py (components),
                                    generate.py (CLI), tests/
GENERATED (never edit): src/canvas/*.dc.html after promotion · canvas/<locale>/ · canvas/pages.json · site/ · site/preview/
```

`src/i18n/de.json` remains the translation map for **static template text only**. It no longer holds any product fact:
244 entries that duplicated record data or were unused were removed in `next/i18n/de.json`.

## 3. Entities and relationships

```
country 1─* destination 1─* tour *─* theme
                 │            │
                 └─* stop ─*──┤ route entries (ordered): stop | story | detour | navigation
                 └─* story ─*─┘
faq ── scope: global | destination | tour          placements ── reference any record by id
```

Inverse relations (a destination's tours, a story's tours and route positions, a country's destinations), counts, the
theme and language filter options and the search index are **derived at build time**; nobody maintains them.

### 3.1 Identifiers and slugs

| Field | Rule | Changes when… |
|---|---|---|
| `id` | lowercase `a-z0-9` with single hyphens, unique per kind, **never changes** | never; it is the key used by placements, routes, FAQs and (later) the app |
| `slug` | same pattern, unique per URL namespace (`/tours/`, `/cities/`) | only with a deliberate URL change (then add a redirect, §7.10) |
| display names | localized fields (`title`, `name`) | freely: the id and URL stay stable |

Current ids: tour `imperial-vienna`; destinations `vienna`, `prague`, `bratislava`, `budapest`, `ljubljana`, `zagreb`, `krakow`.
Page file names are derived from the slug (`imperial-vienna` → `PM-Tour-Imperial-Vienna`), URLs from `site.json` routes.

### 3.2 Records and fields

`R` = required, `O` = optional, `D` = derived by the build (do not write), `V` = must be verified against the app or the
commercial offer before launch (see `npm run content:report`). Localized = `{"en": "…", "de": "…"}`.

**Country** (`countries.json`): `id` R · `code` R (ISO 3166 alpha-2) · `name` R localized · destinations D.

**Theme** (`themes.json`): `id` R · `name` R localized · tour counts D · order = file order.

**Destination** (`destinations/<id>.json`)

| Field | | Notes |
|---|---|---|
| `id`, `slug`, `country`, `code` (2–4 letters, search badge), `publication`, `name`, `card_art`, `search_keywords` | R | |
| `order` | O | sort position (default 1000, then id) |
| `local_name` | O | stamp label (Vienna → "Wien") |
| `stamp.art`, `stamp.issued` | R if `page` | hero stamp |
| `page.hero_title`, `page.hero_lead`, `page.tours_heading` | R if `page` | localized |
| `page.stories_heading` + `page.stories` (story ids) | O | stories section; omitted if absent |
| `page.local` (`kicker`, `heading`, `lead`, `tips[]` with `icon`, `title`, `text`) | O | "know it like a local" |
| `page.plan_tour` | O | tour whose start/end/time/tickets fill "Good to know" |
| `page.faqs` (faq ids) | O | FAQ section; omitted if absent |
| tours, counts, availability status, page existence | D | a page exists when the destination has `page` copy and at least one tour with a page |

**Tour** (`tours/<id>.json`)

| Field | | Notes |
|---|---|---|
| `id`, `slug`, `code`, `publication`, `availability`, `destination`, `themes[]`, `title`, `summary` | R | `title` may be translated (Kaiserliches Wien) or kept identical in both languages |
| `subtitle`, `description` | O | detail page / featured card show "title: subtitle"; cards fall back to `summary` |
| `order`, `issued` (stamp year), `search_keywords` | O | keywords default to title, destination and themes |
| `art` | O | stamp SVG; falls back to the destination's `card_art` |
| `commercial` | R | see §4 · V |
| `preview` | R | `{"status":"confirmed","stops":2}` · `{"status":"none"}` · `{"status":"unknown"}` · V |
| `narration` | R | `{"status":"confirmed","languages":["en","de"]}` · `planned` (with languages) · `unannounced` · `unknown` · V |
| `durations` | R | `{"status":"provisional|confirmed","modes":[{"id":"short","minutes":90},…]}` or `{"status":"unknown"}` · V |
| `distance` | R | `{"status":"provisional|confirmed","metres":6100}` or `{"status":"unknown"}` · V |
| `detours` | R | `{"status":"unknown"}` or `{"status":"confirmed","items":[…]}` (empty list = zero) · V |
| `features[]` | O | ids from `features.json`: `stops-stories`, `pace`, `detours`, `offline` |
| `route` | R when purchasable | `{"type":"point_to_point|circular","status":"provisional","entries":[…]}` · V |
| `practical.start`, `practical.end`, `practical.tickets` | O | localized sentences (start/end mention stop names: keep them consistent with the route) |
| `seo_description` | O | localized, may use tokens (§5) |
| `demo.sentences` | O | localized narration transcript for the phone preview; no phone preview without it |
| `verify[]` | O | `{field, value, note}` items listed by `npm run content:report` |
| stop and story counts, duration range, filter rows, search entry, page, metadata | D | |

**Stop** (`stops/<destination>.json`): `id` R · `destination` R · `name` R localized · `coordinates` R as `{"lat":…, "lng":…}` or
`{"status":"unknown"}` (never invented) · `local_name`, `street`, `name_in_sentence`, `art` O. One stop can be used by several
tours; its tour positions are derived from the routes.

**Route entry**: exactly one of `{"stop": id}`, `{"story": id}` (must sit between two stops), `{"detour": {"title": localized}}`
(only when detours are confirmed), `{"navigation": …}` (app execution data: kept, never rendered). A route starts and ends
with a stop; a circular route repeats its first stop at the end.

**Story** (`stories/<destination>.json`): `id`, `destination`, `publication`, `title` R · `availability` (`available` |
`coming_soon`) O · `excerpt` O. Its tours and route anchors (`#story-05-06`) are derived; a story without a tour has no link.

**FAQ** (`faqs/*.json`): `id`, `scope` (`{"type":"global"}` | `{"type":"destination","id":…}` | `{"type":"tour","id":…}`), `q`, `a`
R · `on_tour_page: false` O. Tour pages show their tour's FAQs; destination pages show `page.faqs`; Help and Home show the
lists in `placements.json`. Answers may contain tokens (§5).

**Feature** (`features.json`): `id`, `icon`, optional `requires` (`durations` | `confirmed_detours`). The text comes from `ui.json`.

**Placement** (`placements.json`): `{"kind": "tour", "ids": […]}` (a list; unpublished records are skipped with a warning) or
`{"kind": …, "id": …}` (a single required pick, e.g. `demo`; an unpublished target is an error).

## 4. Prices, currencies, promotions, companions, previews

```json
"commercial": {
  "price_status": "announced",
  "currency": "EUR",
  "purchase_unit": "tour",
  "price": {"amount_minor": 699},
  "reference_price": {"amount_minor": 999, "kind": "regular"},
  "promotion": {"label": "launch", "start": null, "end": null},
  "entitlement": {"devices": 2}
}
```

* Amounts are **integers in minor units** of the currency (`699` = €6.99; JPY has 0 minor digits, so `1200` = ¥1,200).
  `currencies.json` holds symbol, minor digits and pattern; supported: EUR, CZK, CHF, JPY.
* `reference_price.kind`: `regular` = a reference/regular amount; `previous` **only** for an established earlier selling price.
  Screen readers hear "Regular price" or "Previous price" accordingly.
* `promotion.start/end`: ISO dates or `null`. No end date means none is shown. There are no countdowns or deadline claims.
* `price_status: "unannounced"` is the only way to omit a price (coming-soon tours). A published, purchasable tour without a
  price fails validation; `0` fails unless `"free": true`.
* Formatting is locale-aware: €6.99 / €6,99, ¥1,200 / ¥1.200, 290.00 Kč / 290,00 Kč. The `€6,99` German form keeps the current
  site style (Austrian standard would be `€ 6,99`; changing it is a product decision).
* `entitlement.devices` = phones one purchase covers; `preview` = free stops before purchase. Both are per tour.
  Site-wide copy such as "First 2 stops free on every tour" is rendered from them and **the build fails if not every
  available tour shares the value** (reword the sentence in `ui.json` first).

## 5. Text, tokens and translations

* **Locales**: `locales.json` → `order` (`en`, `de`). Every localized field of a published record needs every locale; a
  missing translation is a build error (no page may mix languages). Proper names identical in both languages are written twice.
* **UI language ≠ narration language.** The site language is the page locale; narration languages are ids in the tour record
  (`languages.json` names them per UI language: "German" on English pages, "Deutsch" on German pages).
* **`ui.json`** holds every string a renderer produces, under stable keys (`fact.duration`, `status.coming_soon`,
  `preview.first_stops`, `count.stops`…). Counts use `{"one": …, "other": …}`.
* **Tokens** in `ui.json` strings and in record text: `{tour.title}` (the bound or page tour), `{tour:imperial-vienna.price}`
  (explicit record), `{destination.name}`, `{all.preview}` (site-wide claim), filters `|word`, `|Word`, `|upper`, `|pad`.
  Tour fields: `title subtitle summary description full_title stops stories stops_label duration_range duration_modes distance
  price reference_price preview preview_stops devices devices_included languages languages_and destination country themes
  start end tickets start_stop end_stop url`. Use tokens wherever a sentence states a product fact.
* **Templates** call renderers with `[[hg:NAME key=value]]`. A directive must fill a whole text node or attribute; the build
  rejects a directive placed inside a sentence (that would mix languages).
* **German static text**: the template stays English; `i18n/de.json` maps each static English string to German at build time.

## 6. Publication and availability

| `publication` | Meaning | Public output |
|---|---|---|
| `draft` | being prepared | nothing (pages, cards, search, counts, sitemap all exclude it; placements pointing at it warn or fail) |
| `published` | announced on the site | according to availability |
| `archived` | withdrawn | nothing; its URL is no longer built (404). No automatic redirect, see §7.10 |

| `availability` (published tours) | Catalogue card | Tour page | Search | Counts / filters | Sitemap |
|---|---|---|---|---|---|
| `available` | linked card with price | yes, with buy button | yes | "available now" | yes |
| `coming_soon` | "Coming soon" card, not linked | no | no | "coming soon" | no |
| `temporarily_unavailable` | linked card with "Temporarily unavailable" badge | yes, button disabled | yes | neither | yes |

Destinations derive their status: available if at least one tour is available, otherwise coming soon (listed on Cities and
the board, filter option disabled, search links to `/cities/#slug`).

## 7. How to…

All edits are JSON; run `npm run content:validate` after each, then `npm run build` and check `/preview/`.

1. **Add a country**: append `{"id":"czechia","code":"CZ","name":{"en":"Czechia","de":"Tschechien"}}` to `countries.json`.
2. **Add a destination**: create `destinations/<id>.json` (example in §8). Without `page` it is listed as coming soon; add
   `page` copy and at least one tour with a page to generate `/cities/<slug>/`. Cities card, board, search, filter options and
   counts update automatically.
3. **Add a theme**: append to `themes.json`; it appears as a filter option once a tour uses it.
4. **Add a tour**: create `tours/<id>.json` (example in §8). Its page, catalogue card, search entry, filter row, counts,
   sitemap entry and German page are generated. No template, CSS, script or page list needs editing.
5. **Add stops and stories**: append to `stops/<destination>.json` and `stories/<destination>.json`, then reference them in
   the tour's `route.entries`. A story used by two tours links to the first tour in catalogue order.
6. **Change a price**: edit `commercial.price.amount_minor` (and `reference_price` / `promotion` if needed).
7. **Update availability**: edit `availability`. Coming soon → available also needs price, preview, narration, durations, route.
8. **Add narration languages**: add the language to `languages.json` if new, then to `narration.languages` with `"status":"confirmed"`.
   Use `planned` for announced-but-unrecorded languages and `unannounced` when nothing is known (never a placeholder).
9. **Publish a completed tour**: `publication: "published"`, `availability: "available"`, all required facts confirmed or
   provisional with `verify` notes; run `npm run content:report` and clear the verification list with the product owner.
10. **Unpublish or archive**: `publication: "archived"` (or back to `draft`). The tour disappears from every list, search,
    count, filter, featured selection and the sitemap; its URL returns 404. If a related page should receive visitors, add an
    explicit redirect to `_redirects` (via `tools/build.py`) to *that* page only; never redirect to an unrelated product.
11. **Change editorial placements**: edit ids in `placements.json` (homepage feature, story picks, footer link, demo tour).
12. **Update a translation**: product text → the record's `de` value; component wording → `ui.json`; static page text → `i18n/de.json`.
13. **Run validation**: `npm run content:validate` (errors name the file, record id, field, expected format and reason).
14. **Build a review version**: `npm run build`; open `/preview/` (real data) and `/preview/fixtures/` (fictional data).
15. **List facts awaiting verification**: `npm run content:report`.

## 8. Complete example: a destination with its tour

```json
// content/destinations/graz.json
{
  "id": "graz", "slug": "graz", "code": "GRZ", "country": "austria", "publication": "published", "order": 80,
  "name": {"en": "Graz", "de": "Graz"}, "local_name": "Graz", "card_art": "cards/graz.svg",
  "stamp": {"art": "cards/graz.svg", "issued": 2027},
  "search_keywords": {"en": "graz austria city", "de": "graz österreich stadt"},
  "page": {
    "hero_title": {"en": "Graz, story by story.", "de": "Graz, Geschichte für Geschichte."},
    "hero_lead": {"en": "…", "de": "…"},
    "tours_heading": {"en": "Pick your walk.", "de": "Such dir deinen Spaziergang aus."},
    "stories_heading": {"en": "…", "de": "…"}, "stories": ["the-clock-tower-bargain"],
    "plan_tour": "graz-old-town", "faqs": []
  }
}
// content/stops/graz.json
[
  {"id": "graz-hauptplatz", "destination": "graz", "name": {"en": "Hauptplatz", "de": "Hauptplatz"},
   "street": {"en": "Hauptplatz", "de": "Hauptplatz"}, "coordinates": {"status": "unknown"}},
  {"id": "graz-uhrturm", "destination": "graz", "name": {"en": "Clock Tower", "de": "Uhrturm"}, "coordinates": {"status": "unknown"}}
]
// content/stories/graz.json
[{"id": "the-clock-tower-bargain", "destination": "graz", "publication": "published", "availability": "available",
  "title": {"en": "The clock tower bargain", "de": "Der Handel um den Uhrturm"}}]
// content/tours/graz-old-town.json
{
  "id": "graz-old-town", "slug": "graz-old-town", "code": "GO", "order": 80, "publication": "published",
  "availability": "available", "destination": "graz", "themes": ["history"], "issued": 2027,
  "title": {"en": "Graz Old Town", "de": "Grazer Altstadt"},
  "summary": {"en": "…", "de": "…"}, "art": "stamps/graz-old-town.svg",
  "commercial": {"price_status": "announced", "currency": "EUR", "purchase_unit": "tour",
                 "price": {"amount_minor": 699}, "entitlement": {"devices": 2}},
  "preview": {"status": "confirmed", "stops": 2},
  "narration": {"status": "confirmed", "languages": ["en", "de"]},
  "durations": {"status": "provisional", "modes": [{"id": "short", "minutes": 60}, {"id": "balanced", "minutes": 90}]},
  "distance": {"status": "unknown"},
  "detours": {"status": "unknown"},
  "features": ["stops-stories", "pace", "offline"],
  "route": {"type": "point_to_point", "status": "provisional",
            "entries": [{"stop": "graz-hauptplatz"}, {"story": "the-clock-tower-bargain"}, {"stop": "graz-uhrturm"}]},
  "practical": {"start": {"en": "Starts on Hauptplatz. Ends at the Clock Tower.", "de": "Start am Hauptplatz, Ende am Uhrturm."},
                "end": {"en": "Clock Tower.", "de": "Uhrturm."}},
  "seo_description": {"en": "Self-guided audio walking tour of Graz: {tour.stops} stops, {tour.duration_range}.",
                      "de": "Selbstgeführter Audio-Stadtspaziergang durch Graz: {tour.stops} Stationen, {tour.duration_range}."},
  "verify": [{"field": "commercial.price", "value": "€6.99", "note": "not confirmed"}]
}
```

(Graz is an illustration only, not a planned product. Comments are not valid JSON: write each record to its own file.)

## 9. Validation

`tools/content/model.py` checks, before anything is generated: unique ids; valid, unique slugs; existing references
(country, destination, themes, stops, stories, features, FAQ scopes, placements); stops belonging to the tour's destination;
route order (stop first and last, stories between stops, detours only when confirmed, circular vs point-to-point); positive
whole minutes in increasing order; positive whole metres; supported currencies; integer minor-unit prices; reference above
price; promotion dates; publication and availability states; price, narration, preview and entitlement present for
purchasable tours; translations for every locale; media files present; no fixture records in the real catalogue (and only
fixture records in the fixture set); no draft placed on a page; site-wide claims true for every available tour; and in
`generate.py`: unique generated paths and scripts, and directives that never share a sentence with template text.
Errors stop the build and write nothing. Each error names the record kind, id, file, field, expected format and reason, e.g.

```
[ERROR] tour "elm-avenue" (tours/elm-avenue.json) field `commercial.price.amount_minor`: expected a non-negative integer in
minor units of EUR (e.g. 699 for 6.99); got '5.00'
```

Unknown is never the same as missing, empty, false or zero: `{"status":"unknown"}` is explicit and valid; an absent field is
an error; `"items": []` means zero confirmed detours; `price_status: "unannounced"` is not free.

Provisional values (the current website figures) are valid for the review build and are listed by `npm run content:report`
for final verification. They are not treated as confirmed product information.

## 10. Build, preview, fixtures

| Command | Does |
|---|---|
| `npm run content:validate` | validate the real catalogue |
| `npm run content:report` | list fields that need product or app verification |
| `npm run test:content` | validation, invalid-record, workflow, mutation, determinism and isolation tests |
| `npm run build` | production site (unchanged until promotion) + `/preview/` (content-driven) + `/preview/fixtures/` |
| `python3 tools/content/generate.py check --content … --templates … --canvas src/canvas` | canvas sync check |

Pipeline: `content/` + `templates/` → `tools/content/generate.py` → `canvas/<Page>.dc.html` (English, also the Claude Design
canvas) + `canvas/de/<Page>.dc.html` + `canvas/pages.json` → `tools/build.py` (unchanged pipeline: German static text, links,
scripts, metadata, sitemap) → `tools/prerender.py`.

**Fixtures** (`fixtures/content/`): fictional countries, destinations, tours and stories marked `"fixture": true`. They share
the real UI strings and formats (`--base`) but never the real records. They are built only into `/preview/fixtures/` with
noindex, a "Demonstration data" banner, their own search index and a `fixture-sitemap.xml`, and the real build rejects any
fixture record.

**Canvas.** The Claude Design canvas shows the generated English pages. After a content change, regenerate and publish the
generated `PM-*.dc.html` files to the canvas; never edit product facts in the canvas. `generate.py check` reports drift.
The canvas-only wrappers (`PM-Home-Mobile`, `PM-Home-Tablet`) are views, not content.

## 11. Future app integration (boundaries)

Not integrated. The app schema was not inspected, so no compatibility is claimed; ids are website ids pending app verification.

| Likely shared with an app catalogue or backend | Website-only (editorial) |
|---|---|
| tour id, destination id, country id; tour title; availability; price, currency, reference price, promotion dates; narration languages; duration modes; distance; companion entitlement; free preview; features; route entries with stop and story ids; stop names and coordinates; story titles | summaries and descriptions, SEO text, page copy (hero, local tips, plan), homepage and story placements, FAQs, stamp art, search keywords, the phone-preview transcript |

Navigation entries and app playback data belong to the app and are never rendered. A later sync can write the shared fields
into these JSON records (same ids) without changing templates.
