# Hermit Guide website: content architecture

How product facts are stored and changed. Visual design is in [DESIGN.md](DESIGN.md). This architecture was introduced in
Task 03, refined in Task 03.1 and promoted. Rollback reference for the site before it: commit `6834b00`.

## 1. The one rule

**Write every product fact once, in a record under `src/content/`.** That covers names, prices, durations, distances, stops,
routes, languages, availability, counts, stories and FAQs. The following are all generated from those records:

- pages, cards, search, filters and counts;
- titles and metadata;
- German pages;
- the Claude Design canvas.

Never edit a generated page to change a fact.

| To change… | Edit | Never edit |
|---|---|---|
| a price, duration, language, stop, story, route, availability | `src/content/tours/<id>.json`, `stops/…`, `stories/…` | `src/canvas/*.dc.html`, `src/canvas/de/`, `site/` |
| which tours or stories a page features | `src/content/placements.json` | the page |
| wording produced by a component ("Duration", "First {n} stops free") | `src/content/ui.json` | `src/i18n/de.json` |
| static page copy that is not a product fact (headlines, legal text) | `src/templates/pages/<Page>.dc.html` and its German line in `src/i18n/de.json` (after Task 11: `content/copy/<page>.json`, section 21) | — |
| layout or styling | `src/templates/…`, `src/css/site.css` (DESIGN.md) | — |

## 2. Directory structure

```
src/content/                      ← AUTHORITATIVE: edit these
  site.json                       routes, filter buckets, editorial-claim rules, dataset marker
  locales.json                    locale order, number/list/duration/plural formats, number words
  currencies.json                 ISO 4217 code → symbol, minor digits, pattern (per locale if needed)
  languages.json                  narration-language vocabulary (id → name in each UI language)
  countries.json  themes.json  features.json
  destinations/<id>.json          one per destination, incl. its page copy
  tours/<id>.json                 one per tour
  stops/<destination>.json        landmarks of a destination, shared by its tours
  stories/<destination>.json      the single collection of stories
  faqs/<file>.json                FAQ records (global, destination or tour scope)
  placements.json                 editorial selections by id
  pages.json                      static pages only (tour and destination pages are derived); label = breadcrumb name
  navigation.json                 header, menu, breadcrumb sections, footer groups, social links (Task 04, §15)
  ui.json                         stable translation keys for everything the renderers write
  media/{stamps,cards,icons,nav}/ SVG art referenced by records; nav/ = logo, QR code, store badges, menu postmark
src/templates/                    ← LAYOUT: change only for design work
  pages/PM-*.dc.html · destination.dc.html · tour.dc.html
src/i18n/de.json                  German for static template text only (no product facts)
src/i18n/same-in-german.json      static words spelled the same in German (for the untranslated-text report)
fixtures/content/                 fictional test catalogue, never real content
tools/content/                    model.py (load, validate, derive) · fmt.py (formats) · render.py (components)
                                  generate.py (CLI) · i18n_report.py · tests/
GENERATED, never edit: src/canvas/PM-*.dc.html · src/canvas/de/ · src/canvas/pages.json · site/ · reports/content-verification.md
```

## 3. Entities and relationships

```
country 1─* destination 1─* tour *─* theme
              ├─* stop ─────────┐
              └─* story ────────┼── tour.route: core entries (stop | story | navigation)
                                └──            + branches (detour | alternative) leaving and rejoining core stops
faq ─ scope: global | destination | tour          placements ─ reference any record by id
```

The build derives the following. Nobody maintains them by hand:

- a destination's tours;
- a story's tours, branches and anchors;
- a country's destinations;
- core and optional stop counts;
- unique stories versus story occurrences;
- filter options and counts;
- the search index;
- site-wide claim states.

### 3.1 Identifiers

| Field | Rule |
|---|---|
| `id` | lowercase `a-z0-9`, single hyphens, unique per kind, **never changes**; used by placements, routes, FAQs and redirects |
| `slug` | same pattern, unique per URL namespace (`/tours/`, `/cities/`); changes only together with a redirect |
| route entry `id`, branch `id` | unique within the tour and stable, e.g. `stop-01`, `story-01-02`, `lantern-cellars` |
| `app_product_id` | optional `{"status": …, "value": "…"}`: the app catalogue's id, independent of the website `id`; never invented |
| display names | localized; change freely, because the id and URL stay |

### 3.2 Verification states

Any fact that may not be final carries a `status`:

| State | Meaning | Shown on the site? |
|---|---|---|
| `confirmed` | approved product information | yes |
| `provisional` | current website value awaiting product approval | yes, and listed in the verification report |
| `proposed` | value from the app handoff, not approved | **no**; it appears only in the report |
| `planned` | announced intention, e.g. planned narration languages | no; never matches a filter |
| `unannounced` / `unknown` | not established | no |

A field can hold a shown value and a proposed one at the same time, e.g.
`"distance": {"status": "provisional", "metres": 6100, "proposed": {"metres": 5800}}`. The site keeps showing 6.1 km, while
the report lists 5.8 km. Proposed handoff values never replace website facts automatically.

`verify_notes` (field → note) only explains a state. The values in the report are always formatted from the record itself
(`npm run content:report` → `reports/content-verification.md`).

### 3.3 Records and fields

`R` = required, `O` = optional, `D` = derived (never write it).

**Country** (`countries.json`): `id`, `code` (ISO 3166-1 alpha-2) and `name` are required.

**Theme** (`themes.json`): `id` and `name` are required. Themes are ordered as in the file.

**Destination** (`destinations/<id>.json`)

| Field | | Notes |
|---|---|---|
| `id`, `slug`, `country`, `code` (2–4 letters), `publication`, `name`, `card_art`, `search_keywords` | R | |
| `order`, `local_name` | O | |
| `page` (`hero_title`, `hero_lead`, `tours_heading`) + `stamp` (`art`, `issued`) | O | **Present → the destination has its own page, independent of its tours (§6)** |
| `page.stories_heading` + `page.stories`, `page.local`, `page.plan_tour`, `page.faqs` | O | optional sections; each is left out when absent |
| tours, counts, status, card variant | D | |

**Tour** (`tours/<id>.json`)

| Field | | Notes |
|---|---|---|
| `id`, `slug`, `code`, `publication`, `availability`, `destination`, `themes[]`, `title`, `summary` | R | the title may be translated or identical in every language |
| `subtitle`, `description`, `order`, `issued`, `search_keywords`, `art` | O | without `art`, the destination's `card_art` is used |
| `commercial` | R | §4 |
| `preview` | R | `{"status":"provisional","stops":2}` · `{"status":"none"}` · `{"status":"unknown"}` |
| `narration` | R | `{"status":"provisional","languages":["en","de"]}`; `planned` with languages; `unannounced`/`unknown` without |
| `qa` | R if purchasable | conversational questions to the guide: `{"status":"provisional","available":true}` |
| `durations` | R | §5 |
| `distance` | R | `{"status":…,"metres":6100}` or `{"status":"unknown"}` |
| `detours` | R | `{"status":"unknown"}`, or `confirmed`/`provisional` when the route's detour branches are established |
| `features[]` | O | `{"id":"pace","status":"provisional"}` with ids from `features.json` (`stops-stories`, `pace`, `detours`, `offline`). A feature whose requirement is unmet (e.g. `detours` while detours are unknown) is not shown |
| `route` | R if purchasable | §5 |
| `practical.end_note`, `practical.tickets` | O | short editorial additions. The start and end points are derived (§7) |
| `seo_description`, `demo.sentences` (narration transcript), `samples[]` | O | samples reference route entry ids (§7) |
| `redirect_to` | O | only on an archived tour: `{"kind":"tour"\|"destination","id":…}` pointing to a genuinely relevant page |
| `verify_notes` | O | explanations shown in the report |

**Stop** (`stops/<destination>.json`)

- Required: `id`, `destination`, `name`, `coordinates` (`{"lat","lng"}` or `{"status":"unknown"}`, never invented).
- Optional:
  - `local_name`;
  - `street`;
  - `name_in_sentence` ("the Secession" / "die Secession");
  - `location` ("outside the Vienna State Opera" / "vor der Wiener Staatsoper", the grammatical phrase for start and end sentences);
  - `access` (a transport hint);
  - `art`.
- A stop has **no role**. Its role belongs to each tour's route entry.

**Story** (`stories/<destination>.json`): `id`, `destination`, `publication` and `title` are required; `availability`
(`available`/`coming_soon`) and `excerpt` are optional. One story may appear in several tours and branches. Its link goes to the
first core-route anchor (`#story-05-06`).

**FAQ** (`faqs/*.json`): `id`, `scope` (global/destination/tour), `q` and `a` are required; `on_tour_page: false` is optional.
Answers may contain tokens (§8). `{ui:<key>}` inserts a claim-aware UI text (§9).

**Placement** (`placements.json`): two forms.

- A list, `{"kind","ids"}`: unpublished records are skipped with a warning.
- A single required pick, `{"kind","id"}` (e.g. `demo`): pointing it at an unpublished record is an error.

## 4. Prices, currencies, entitlements, previews

```json
"commercial": {
  "status": "provisional", "price_status": "announced", "currency": "EUR", "purchase_unit": "tour",
  "price": {"amount_minor": 699},
  "reference_price": {"amount_minor": 999, "kind": "regular", "display": false},
  "promotion": {"label": "launch", "start": null, "end": null, "display": false},
  "entitlement": {"devices": 2}
}
```

**Amounts and validation**

- Amounts are **integers in minor units**. `699` = 6.99; JPY has no minor digits, so `1200` = ¥1,200.
- The validator rejects:
  - decimal strings;
  - floats;
  - unsupported currencies;
  - a reference price that is not above the price;
  - `0` without `"free":true`.

**Reference price and promotion**

- `reference_price.kind` is `regular`, or `previous`. Use `previous` only for an established earlier selling price.
- `"display": false` keeps the data but hides the struck-through reference and the promotion label. This is the current
  decision for Imperial Vienna. The discount rendering still exists and returns with `display: true`.
- Promotion dates are ISO dates or `null`. There are no countdowns and no invented deadlines.

**Missing prices:** `price_status: "unannounced"` is the only way to omit a price. A purchasable tour without a price fails
validation; it never silently becomes free.

**Currency formatting:** `currencies.json` defines the format per currency and locale. A non-breaking space is used wherever
the symbol stands apart from the amount:

| | English | German |
|---|---|---|
| EUR | €6.99 | 6,99 € |
| JPY | ¥1,200 | 1.200 ¥ |
| CZK | 290.00 Kč | 290,00 Kč |
| CHF | CHF 14.90 | 14,90 CHF |

**Entitlement and preview:** `entitlement.devices` is the number of phones one purchase covers (1, 2, 3 …). `preview.stops` is
the number of free stops, or `none`. Both are set per tour and are never assumed site-wide (§9).

## 5. Routes and durations

```json
"route": {
  "type": "point_to_point",            // or "circular": the last core entry repeats the first stop
  "status": "provisional",
  "entries": [                         // the core route in walking order
    {"id": "stop-01", "stop": "graz-hauptplatz", "role": "core"},
    {"id": "story-01-02", "story": "the-clock-tower-bargain"},   // a walking story on this segment
    {"id": "stop-02", "stop": "graz-uhrturm", "role": "core"},
    {"id": "micro-01", "stop": "graz-sporgasse-sign", "role": "micro"},
    {"id": "stop-03", "stop": "graz-dom", "role": "flexible"}
  ],
  "branches": [
    {"id": "schlossberg", "kind": "detour", "leaves": "stop-02", "rejoins": "stop-02",
     "title": {"en": "Up the Schlossberg", "de": "Auf den Schlossberg"},
     "entries": [{"id": "schlossberg-s1", "stop": "graz-schlossberg", "role": "flexible"},
                 {"id": "schlossberg-w1", "story": "the-clock-tower-bargain"}],
     "extra_metres": {"status": "provisional", "value": 600},
     "extra_minutes": {"status": "unknown"}}
  ]
}
```

**Route entries**

- Each tour assigns a role to every stop it uses:
  - `core`: mandatory;
  - `flexible`: may be left out of shorter modes;
  - `micro`: a brief point, not numbered and not counted as a stop.
- Every entry and branch has a stable `id`.
- A core-route story must sit between two stops. It belongs to that segment.
- `navigation` entries are app execution data: they are kept but never rendered.

**Branches**

- `detour` is an optional side trip; `alternative` is another way between two core stops.
- `leaves` and `rejoins` must be core stop entries, with `rejoins` at or after `leaves`.
- The same story may appear in several branches.
- Extra distance and time carry verification states.

**Derived counts:** numbered stops are core + flexible ("12 stops"). The build also derives separate counts for:

- core, flexible, micro and optional (branch) stops;
- unique stories (shown: "8 stories between") versus story occurrences;
- detours and alternatives.

**What the route list shows:** the core route. A confirmed detour appears at its departure point. Micro-stops, alternatives
and navigation are not drawn, because the route interface was not redesigned.

```json
"durations": {"status": "provisional", "modes": [
  {"id": "short",    "experience_minutes": 90,  "audio": {"status": "unknown"}},
  {"id": "balanced", "experience_minutes": 120, "audio": {"status": "proposed", "minutes": 52}},
  {"id": "full",     "experience_minutes": 150, "audio": {"status": "confirmed", "minutes": 61}}]}
```

**Durations**

- `experience_minutes` is the estimated time on the walk, shown as "1 h 30".
- `audio.minutes` is the measured narration length for that mode. It is never shown as walking time.
- Modes are `short`, `balanced` and `full`: any subset, in increasing order.
- The duration filter uses the balanced mode, or the middle mode if there is no balanced one.
- A filter bucket is active when any mode falls into it. Matching on any mode is planned for Task 07.

## 6. Publication, availability, destination pages

| `publication` | Public output |
|---|---|
| `draft` | nothing |
| `published` | according to availability |
| `archived` | nothing. The URL returns 404, unless `redirect_to` names a genuinely relevant page; in that case the build writes that 301 for every language |

| Tour `availability` | Catalogue card | Tour page | Search | Counts / filters | Sitemap |
|---|---|---|---|---|---|
| `available` | linked, with price | yes, with buy action | yes | "available now" | yes |
| `coming_soon` | "Coming soon", not linked | no | no (until Task 07) | "coming soon" | no |
| `temporarily_unavailable` | linked, "Temporarily unavailable" badge | yes, **no active purchase action** | yes | neither | yes |

**Destination pages do not depend on tours.** A published destination with `page` copy has its own page:

| Destination has | Its page shows | City card |
|---|---|---|
| available tours | tour cards (as before) | linked, "1 tour · 5 coming" |
| only upcoming tours | the upcoming tours as catalogue stamp cards; lead "Two tours on the way." | linked, "2 coming" |
| only temporarily unavailable tours | their tour cards, no purchase action | linked |
| no tours (editorial destination) | no tours section; a link to all tours | linked, "0 tours" |
| no `page` copy | — (directory entry only) | "Coming soon" card; search links to `/cities/#slug` |

Archiving a destination's last tour does not remove the destination's page.

## 7. Derived references (no second copy)

| Text | Comes from |
|---|---|
| "Starts outside the Vienna State Opera, on Opernring, by U-Bahn Karlsplatz (U1, U2, U4). Ends at Heldenplatz." (tour page, Help, Vienna plan) | first and last core stops (`location`, `access`) + `ui.json` `route.start_end*` |
| "Heldenplatz, a short walk back to the Opera." | last stop name + `practical.end_note` |
| "…the State Opera and the Secession…" (Vienna FAQ) | the first `preview.stops` core stops (`name_in_sentence`) |
| How it works samples (names and aria labels) | `samples[]` → route entry ids → stop and story records |
| route anchors, story links, phone-preview stop | route entries |

The deliberate editorial exceptions are listed in §11.

## 8. Text, tokens, translations

**Locales and strings**

- `locales.json` sets the locale order (`en`, `de`).
- Every localized field of a published record needs a text for every locale. A missing translation is a build error.
- The site language is independent of the narration languages.
- `ui.json` keys hold every string a component produces. Count texts have one form per plural category.

**Tokens** work in `ui.json` and in record text:

- Fields of the bound tour, a named tour or the destination: `{tour.title}`, `{tour:imperial-vienna.price}`, `{destination.name}`.
- Claim-aware UI text inserted into a record: `{ui:faq.try_free}`.
- Filters: `|word`, `|Word`, `|upper`, `|pad`.
- Tour fields available as tokens: `title subtitle summary description full_title stops stories stops_label duration_range
  duration_modes distance price reference_price preview preview_stops preview_stop_names devices devices_included languages
  languages_and destination country themes start end tickets start_stop end_stop url`.

**Directives:** in templates, `[[hg:NAME …]]` must fill a whole text node or attribute. The build rejects a directive inside a
sentence, because that would mix languages on German pages.

**Large counts and plural rules**

- Number words (`|word`) exist for 0–20. Above that the digit is printed (21, 100, 500), so no count can fail.
- `locales.json` → `plural_rule` names a rule in `tools/content/fmt.py` `PLURAL_RULES`. `one_other` covers English and
  German. `one_few_other` is included as a worked example (Montenegrin/Croatian/Serbian type).
- A future locale with other categories (`zero`, `two`, `few`, `many`) adds its rule function there and supplies those forms
  in `ui.json`. Missing forms fall back to `other`.
- Counts of 0, 1, 2, 20, 21, 100 and 500 are tested in `tests/test_counts.py`.

**Untranslated static text:** `npm run i18n:report` lists static template strings that German pages would show in English,
except words in `same-in-german.json`. It is a report, not a gate; the full localization pass is Task 11.

**Approved German terms**

- "Kostenlose Vorschau" (feature label).
- "Kostenlos testen" (action, `tour.cta.try_free`; defined, not used by any current page).
- "Erste Station kostenlos" (one free stop).
- "App herunterladen".
- "Vorübergehend nicht verfügbar".

The approved plural "Erste 2 Stationen gratis" is unchanged.

## 9. Site-wide claims in a mixed catalogue

Marketing pages make statements about all tours: Home "2 phones included", How "First 2 stops free", and claims on About, Get
the app, Terms, Help and Press. Each of these sentences is a `ui.json` entry marked with a claim: `preview`, `devices`, `qa` or
`preview_qa`. The entry has one text per catalogue state:

| State | When | Example (devices) |
|---|---|---|
| `uniform` | every available tour has it, with one value | "Every tour: 2 phones included." |
| `all` | every available tour has it, with different values | "Every tour: at least 2 phones included." |
| `some` | only some available tours | "Selected tours include a second phone for a companion." |
| `none` | no available tour has it, or there are no available tours | "Each tour page shows what a purchase includes." |

- The build picks the state from the records. Adding a tour with one phone, three free stops, no preview or no Q&A never
  requires rewriting these pages, and no sentence claims more than is true.
- Validation still requires every claim entry to define all four states in every locale.
- `site.json` → `editorial_claims` lists free-form copy that describes Q&A as part of every walk (Home, How, Help, About,
  Stories). When Q&A stops being universal, the build warns so that an editor can review that copy; it does not block
  publication.

## 10. How to…

Edit the JSON, run `npm run content:validate`, then `npm run build`, and check the result locally.

1. **Add a country:** append `{"id":"czechia","code":"CZ","name":{"en":"Czechia","de":"Tschechien"}}` to `countries.json`.
2. **Add a destination:** create `destinations/<id>.json`. Without `page` it is only a directory entry; with `page` copy it
   gets `/cities/<slug>/`, tours or not.
3. **Add a theme:** append it to `themes.json`. It becomes a filter option once a tour uses it.
4. **Add a tour:** create `tours/<id>.json` (example in §12). The build generates its page, card, search entry, filter row,
   counts, sitemap entry and German page.
5. **Add stops and stories:** append them to `stops/<destination>.json` and `stories/<destination>.json`. Then reference them
   in `route.entries` or in a branch, with new entry ids.
6. **Add a detour:** add a `branches[]` item of kind `detour` with `leaves` and `rejoins`, and set `detours.status`. Add
   `{"id":"detours",…}` to `features` to list it under Included.
7. **Change a price:** edit `commercial.price.amount_minor`. Use `reference_price.display` and `promotion.display` to show or
   hide a discount.
8. **Update availability:** edit `availability`. Going from coming soon to available also needs price, preview, narration,
   Q&A, durations and route.
9. **Add narration languages:** add the language to `languages.json` if it is new, then to `narration.languages`. Use
   `planned` for announced languages and `unannounced` when nothing is known. Never use a placeholder language.
10. **Record an app-handoff value:** put it under `proposed`, or give the state `proposed` (audio lengths, extra minutes, app
    id). It appears in the report and never on the site.
11. **Publish a completed tour:** set `published` and `available`, with every fact at least provisional. Then run
    `npm run content:report` and settle the list with the product owner.
12. **Unpublish or archive:** set `publication: "archived"`.
    - The tour leaves every list, count, filter, featured selection and the sitemap.
    - Its URL returns 404.
    - Optionally add `redirect_to` pointing to a genuinely relevant page. Never redirect to an unrelated product.
    - The destination page stays.
13. **Change editorial placements:** edit the ids in `placements.json`.
14. **Update a translation:**
    - record text → its `de` value;
    - component text → `ui.json`;
    - static template text → `src/i18n/de.json`.
    - Then run `npm run i18n:report`.
15. **Run validation:** `npm run content:validate`. Each error names the record kind, id, file, field, expected format and
    reason.
16. **Build a review version:** put the changed `content/` and/or `templates/` under `next/`, with the same layout as `src/`.
    `npm run build` then builds them into `/preview/` (noindex) next to the unchanged site. Delete `next/` afterwards.
17. **Change the navigation:** edit `navigation.json` (items, footer groups, social links) and the `nav.*` / `footer.*`
    labels in `ui.json` (§15). Never edit a header or footer in a template.
18. **Sync the canvas:** `npm run build` regenerates `src/canvas/PM-*.dc.html`. Publish those files to the Claude Design canvas,
    then run `npm run canvas:check -- --canvas <folder with the canvas pages>`.

## 11. Remaining editorial exceptions

These texts mention products or places but stay editorial. Check them by hand when the catalogue changes:

| Where | Text | Why not derived |
|---|---|---|
| tour `summary`, `description`, `seo_description` | "from the State Opera to Heldenplatz" | German case agreement ("von der Staatsoper zum Heldenplatz") |
| Help and Vienna FAQ | "A walk from the (State) Opera to the Hofburg…" | names an area, not a stop |
| `demo.sentences` | narration transcript | recorded audio |
| `build.py` TITLES (Home and Help meta) | "Start in Vienna" | SEO copy |
| Cities lead, Help group heading "Walking tours in Vienna" | Vienna as the first city | editorial |
| Press | "from Vienna", company location | company fact |
| Q&A marketing copy (Home, How, Help, About, Stories) | "ask your guide" | free-form; covered by the `editorial_claims` warning |

## 12. Complete example: a tour with a core route, a detour, stories and durations

Graz is an illustration, not a planned product. Each object goes into its own file, and the `//` comments are not valid JSON.

```json
// src/content/destinations/graz.json
{"id": "graz", "slug": "graz", "code": "GRZ", "country": "austria", "publication": "published", "order": 80,
 "name": {"en": "Graz", "de": "Graz"}, "local_name": "Graz", "card_art": "cards/graz.svg",
 "stamp": {"art": "cards/graz.svg", "issued": 2027},
 "search_keywords": {"en": "graz austria", "de": "graz österreich"},
 "page": {"hero_title": {"en": "Graz, story by story.", "de": "Graz, Geschichte für Geschichte."},
          "hero_lead": {"en": "…", "de": "…"},
          "tours_heading": {"en": "Pick your walk.", "de": "Such dir deinen Spaziergang aus."}}}
// src/content/stops/graz.json
[
  {"id": "graz-hauptplatz", "destination": "graz", "name": {"en": "Hauptplatz", "de": "Hauptplatz"},
   "location": {"en": "on Hauptplatz", "de": "am Hauptplatz"}, "access": {"en": "by the tram stop", "de": "bei der Straßenbahn"},
   "street": {"en": "Hauptplatz", "de": "Hauptplatz"}, "coordinates": {"status": "unknown"}},
  {"id": "graz-uhrturm", "destination": "graz", "name": {"en": "Clock Tower", "de": "Uhrturm"}, "coordinates": {"status": "unknown"}},
  {"id": "graz-schlossberg", "destination": "graz", "name": {"en": "Schlossberg", "de": "Schlossberg"}, "coordinates": {"status": "unknown"}},
  {"id": "graz-dom", "destination": "graz", "name": {"en": "Cathedral", "de": "Dom"}, "coordinates": {"status": "unknown"}}
]
// src/content/stories/graz.json
[{"id": "the-clock-tower-bargain", "destination": "graz", "publication": "published", "availability": "available",
  "title": {"en": "The clock tower bargain", "de": "Der Handel um den Uhrturm"}}]
// src/content/tours/graz-old-town.json
{
  "id": "graz-old-town", "slug": "graz-old-town", "code": "GO", "order": 80,
  "publication": "published", "availability": "available", "destination": "graz", "themes": ["history"], "issued": 2027,
  "title": {"en": "Graz Old Town", "de": "Grazer Altstadt"},
  "summary": {"en": "Squares, steps and a tower that was never sold.", "de": "Plätze, Stiegen und ein Turm, der nie verkauft wurde."},
  "commercial": {"status": "provisional", "price_status": "announced", "currency": "EUR", "purchase_unit": "tour",
                 "price": {"amount_minor": 699}, "entitlement": {"devices": 1}},
  "preview": {"status": "provisional", "stops": 1},
  "narration": {"status": "provisional", "languages": ["en", "de"]},
  "qa": {"status": "provisional", "available": false},
  "app_product_id": {"status": "unknown"},
  "durations": {"status": "provisional", "modes": [
    {"id": "short", "experience_minutes": 50, "audio": {"status": "unknown"}},
    {"id": "balanced", "experience_minutes": 75, "audio": {"status": "proposed", "minutes": 31}}]},
  "distance": {"status": "provisional", "metres": 2400},
  "detours": {"status": "provisional"},
  "features": [{"id": "stops-stories", "status": "provisional"}, {"id": "pace", "status": "provisional"},
               {"id": "detours", "status": "provisional"}, {"id": "offline", "status": "provisional"}],
  "route": {"type": "point_to_point", "status": "provisional",
    "entries": [{"id": "stop-01", "stop": "graz-hauptplatz", "role": "core"},
                {"id": "story-01-02", "story": "the-clock-tower-bargain"},
                {"id": "stop-02", "stop": "graz-uhrturm", "role": "core"},
                {"id": "stop-03", "stop": "graz-dom", "role": "flexible"}],
    "branches": [{"id": "schlossberg", "kind": "detour", "leaves": "stop-02", "rejoins": "stop-02",
                  "title": {"en": "Up the Schlossberg", "de": "Auf den Schlossberg"},
                  "entries": [{"id": "schlossberg-s1", "stop": "graz-schlossberg", "role": "flexible"},
                              {"id": "schlossberg-w1", "story": "the-clock-tower-bargain"}],
                  "extra_metres": {"status": "provisional", "value": 600}, "extra_minutes": {"status": "unknown"}}]},
  "practical": {"tickets": {"en": "None needed.", "de": "Keine nötig."}},
  "seo_description": {"en": "Self-guided audio walking tour of Graz: {tour.stops} stops, {tour.duration_range}.",
                      "de": "Selbstgeführter Audio-Stadtspaziergang durch Graz: {tour.stops} Stationen, {tour.duration_range}."},
  "verify_notes": {"commercial": "Illustration price.", "route": "Illustration route."}
}
```

With the art file `cards/graz.svg` in place (the tour has no `art`, so it uses the destination card), these records produce the following. This was checked by
rendering the example during Task 03.1 with existing art substituted:

- "3 stops, 1 story between" and "50 min – 1 h 15";
- "First stop free" / "Erste Station kostenlos" and "1 phone included";
- a "1 detour" item in the Included list;
- "Starts on Hauptplatz, by the tram stop. Ends at Cathedral.";
- all prices, counts and filter rows.

The proposed 31-minute audio length stays off the site.

## 13. Validation, build, fixtures

`tools/content/model.py` validates before anything is written. Errors stop the build, and nothing is written. It checks:

- ids, slugs and every reference, including branch `leaves`/`rejoins`, entry ids and stop destinations;
- route order and roles;
- durations and audio lengths, distances, and extra metres and minutes;
- currencies and minor-unit prices; that the reference price is above the price; promotion dates;
- publication, availability and verification states;
- that a purchasable tour has a price, narration, preview, Q&A and route;
- translations and media;
- that the real catalogue contains no fixture records;
- that no placement shows a draft;
- that each claim text covers all four states;
- that every redirect points to an existing page;
- in `generate.py`: unique generated paths and scripts, and no directive inside a sentence.

| Command | Does |
|---|---|
| `npm run content:validate` | validate the real catalogue |
| `npm run content:report` | regenerate `reports/content-verification.md` |
| `npm run i18n:report` | untranslated static template text |
| `npm run test:content` | validation, invalid records, workflow, mutation, catalogue states, counts, determinism, isolation |
| `npm run build` | generate pages → `tools/build.py` → prerender → showcase → optional `/preview/` (from `next/`) → `/preview/fixtures/` |
| `npm run canvas:check -- --canvas DIR` | compare a canvas folder with the generated pages |

**Fixtures** (`fixtures/content/`): fictional records marked `"fixture": true`. They share the real UI strings and formats, but
not the real records. They are built only into `/preview/fixtures/`, with:

- noindex;
- a demonstration banner;
- their own search index;
- a `fixture-sitemap.xml`.

The real build rejects any fixture record.

## 14. Future app integration (boundaries)

The app is not integrated. The app repository is out of scope and was not inspected, so no compatibility is claimed.

| Likely shared with an app catalogue | Website-only |
|---|---|
| tour, destination and country ids; `app_product_id`; title; availability; price, currency, reference price, promotion dates; narration languages; duration modes with experience and audio minutes; distance; device entitlement; preview; Q&A availability; features; route entries, roles and branches with ids; stop names and coordinates; story titles | summaries, descriptions, SEO text, page copy, placements, FAQs, stamp art, search keywords, phone-preview transcript, samples |

Navigation entries and playback data belong to the app and are never rendered. A future sync can write the shared fields
into these records (same ids, `proposed` until approved) without changing any template.

## 15. Navigation configuration (Task 04)

`content/navigation.json` drives the header, mobile menu, breadcrumbs and footer of every page (design rules: DESIGN.md §16).
Validation checks that every `page` exists in `pages.json`, every `label` exists in `ui.json` in every locale, a page kind
belongs to one section only, and a featured placement exists.

| Key | Meaning |
|---|---|
| `home` | logo target and the first breadcrumb (`page`, `label`) |
| `primary[]` | header and menu items in order: `id`, `page`, `label`, optional `kinds` (page kinds that belong to the item: `tour`, `destination`, `story`) |
| `cta` | the header and menu call to action (Get the app) |
| `social[]` | `name` (brand name, not translated) and `href`; used in the menu and footer |
| `footer.groups[]` | `id`, `label`, `links[]` of `{page, label[, anchor]}` or `{language: true}` (the switcher) |
| `footer.featured` | `null`, or `{placement, group}`: appends the placement's tours that have a page to that group (0 adds nothing) |
| `footer.legal[]` | legal row links |

**Adding a section** (for example story pages): add the item to `primary` with its `kinds`, add the label to `ui.json`
(EN and DE), and the page to `pages.json`. Active states, breadcrumbs and BreadcrumbList metadata follow automatically.
**New tours and destinations** need nothing here: their breadcrumbs and active state come from their kind.

**Website languages** (`locales.json`, Task 04.1): `order` (switcher order), `default` (the language at `/`) and, per
locale, `name` (English name), `native_name` (shown in the switchers), `code` (short header label), `prefix` (`""` for the
default, `/de` …), `og_locale`, `speech` (voice of the phone preview), then the number and plural formats. The renderer,
`tools/build.py`, `tools/build_preview.py` and `tools/pages_variant.py` read this file; validation checks the fields and
unique prefixes. A new language = this file + a text for it in every localized field and `ui.json` key (+ optionally
`i18n/<id>.json` for static template text). `tools/content/tests/test_locales.py` proves it with a hypothetical locale.

## 16. Homepage (Task 05)

The homepage has no product facts of its own. What it shows comes from:

| Part | Source |
|---|---|
| Featured tours | `placements.json` → `home.featured` (order = order shown; only tours on sale with a page; at most `site.json` → `homepage.featured_max`, default 6) |
| Departure board | `placements.json` → `board.live` (available destinations with a page, in order). `site.json` → `homepage.board`: `live_max` (desktop, 4), `live_max_mobile` (phones ≤720px, 2), `long_name` (names longer than this many characters show as one line of board type instead of tiles, 16), `soon_max` (upcoming names before “+N more”, 6). An **All destinations** link (count of every available destination) appears whenever available destinations are not shown; upcoming destinations share one “coming soon” link to the city list (its label names them all); no board when nothing is available or upcoming |
| Stories | `home.stories` (any destination) |
| FAQ | `home.faq` → records in `faqs/help.json` (the same records appear on the Help page) |
| Explore by interest | theme records + tours on sale; shown only when `homepage.interest.min_themes` themes qualify; `tours_per_theme` links each |
| Phone demo, “Try the audio demo” | `demo` placement (required); the Q&A line follows the demo tour's `qa` (confirmed / provisional / unknown) |
| Search (Home, Tours) | `search.*` labels in `ui.json`; index from the records (`[[hg:js:search_index]]`) |
| Conditional sentences | `ui.json` claim keys (`home.bring`, `faq.try_free`, `faq.companion`): every form is conditional, because provisional product data is not verified product data |

**Adding a tour** needs no homepage change: add it to `home.featured` to feature it; its themes count toward Explore by interest automatically.


## 17. Catalogue: search, filters, sorting, URLs (Tasks 07 and 07.1)

**One engine:** `components/catalogue/catalogue.js` (`HG_CAT`) computes results, facet counts, sorting, chips, conflicts and the URL; `components/catalogue/text.js` (`HG_TEXT`) normalises every search (catalogue and suggestions). `tours-page.js` only holds the page's interaction. No other file matches, counts or sorts tours.

### 17.1 Data the page carries (`[[hg:js:catalogue]]` → `HG_CATDATA`)

| Field | From | Notes |
|---|---|---|
| tours | published tours of published destinations (`listed_tours`): available, coming soon, temporarily unavailable | drafts and archived never; order = record `order`, then id (= Recommended) |
| `country`, `city` | destination `country` id, destination `slug` | URL values |
| `themes` | tour `themes` | a tour with several themes is still one result |
| `modes` | `durations.modes` → `[mode id, experience_minutes]` | only when durations are confirmed or provisional; otherwise `[]` |
| `langs` | `narration.languages` | only when narration is confirmed or provisional; planned or unknown → `[]` (never matches) |
| `price` | `commercial` | `announced` (currency + minor units), `free` (`commercial.free: true`), `unannounced` |
| `preview` | `preview.stops > 0` (shown) | a paid tour with a free preview is not a free tour |
| `text` (search) | title, subtitle, summary, description, keywords in the page language; destination, local name, country and theme names in **every** website language | normalised in the browser |
| option lists | countries, destinations, themes, buckets, languages that listed tours have | labels in the page language; ids identical in every language |
| `cur` | currencies of announced prices, with their bands | from `site.json` → `catalogue.price_bands` |

### 17.2 Search

`HG_CAT.cleanQ` (used when typing is submitted, when a URL is read and when one is written): runs of spaces → one space, trimmed, at most **120 characters**, and a term without letters or digits (`!?`) is no term; the field has `maxlength=120`. So a long term gives the same results before and after a reload.
`HG_TEXT.norm`: Unicode NFD, accents removed, `ß`→`ss`, `ł`→`l`, `ø`→`o`, `đ`→`d`, `æ`→`ae`, `œ`→`oe`, lower case, punctuation and runs of spaces → one space. Every word of the term must occur in the tour's text (word order free, substrings allowed). Suggestions (Home, Tours) use the same function; they list tours with a page, coming-soon tours (they link to `/tours/?q=<title>#tour-<slug>`, never to a page that does not exist) and destinations, at most 8, plus “Show tours matching …”. Submitting (Enter, the search button, that link) filters the catalogue on Tours and opens `/tours/?q=…` elsewhere; without JavaScript the field is a GET form to `/tours/`.

### 17.3 Filter rules

| Family | URL | Values | Match |
|---|---|---|---|
| Country | `country` | country ids | destination's country |
| City | `city` | destination slugs | destination |
| Theme | `theme` | theme ids | any of the tour's themes |
| Duration | `duration` | `under-60` (≤59 min), `60-120` (60–120 inclusive), `over-120` (≥121) | **any** experience mode in the range; unknown durations never match |
| Narration language | `language` | language ids (`languages.json`) | any announced narration language; independent of the website language |
| Price | `price` | `free`, `preview`, `unannounced`, ranges of the currency in scope (`eur-lt10`, `eur-10-20`, `eur-gte20`, `jpy-lt1000`, …) | see 17.3a |
| Availability | `availability` | `available`, `coming-soon`, `unavailable` | none selected = all three |

Several values in one family: **OR**. Different families: **AND**. A submitted search term: **AND**. A tour is counted and shown once whatever matches.
**Facet counts** are contextual: an option's count = tours that match every *other* family, the search term and that option (the same `matches` function as the results). Unselected options with 0 are shown disabled; selected options always stay visible. A family is hidden when it cannot change the results (one option that every tour has), unless it holds a selection.
**Currency:** see 17.3a.

### 17.3a Currency and price contract (Task 07.1)

| Case | Behaviour |
|---|---|
| One currency in the catalogue | It is the scope automatically: its ranges show and price sorting works; no currency control; `?currency=` for it is implied (not repeated in the URL) |
| Several currencies, none chosen | All tours; no ranges; price sorting disabled (the options say “choose a currency under Price first”) |
| A currency chosen (`currency=CHF`) | **Restriction:** paid tours with an announced price in another currency are left out; free tours and tours whose price is not announced stay (they have no price to compare). Ranges of that currency appear; price sorting works |
| Switching currency | Ranges of the old currency are removed (never carried into another currency) |
| Clearing it (chip, “All currencies”, Clear) | Every currency again; its ranges are removed with it |
| A link with a range but no currency (`?price=eur-lt10`) | The range's currency is meant (`currency=EUR`) |
| A link mixing currencies (`?currency=CHF&price=eur-lt10`) | The other currency's range is reported and dropped |
| Free (`commercial.free: true`) | Its own option; counts as 0 in price sorting; never a range |
| Free preview | A paid tour with an announced price and a preview: its own option, not “free” |
| Not announced | Its own option; last in price sorting; never in a range |
| Currency without configured ranges | Listed, choosable and sortable; it simply offers no ranges |

Ranges come from `site.json` → `catalogue.price_bands` (ascending thresholds in minor units): EUR 10/20, CHF 10/20, CZK 200/500, JPY 1,000/2,000. Labels are exact and do not overlap: “Under €10”, “€10.00 – €19.99”, “€20 and more” (German “Unter 10 €”, “10,00 € – 19,99 €”); a range no tour falls into is not offered. Raw amounts of different currencies are never compared; there is no conversion and no exchange rate.
**Conflicts:** a selected city outside every selected country gives a notice with “Remove <city>” and “Remove <country>”; nothing is dropped silently.

### 17.4 Sorting (`sort`)

| Value | Order | Unknown values |
|---|---|---|
| `rec` (default) | editorial: `order`, then id | — |
| `price-asc` / `price-desc` | free = 0; announced prices in the currency scope | other currencies and unannounced after, in editorial order; disabled (with the reason in the option) without a scope |
| `short` | shortest experience mode, ascending | no durations last |
| `long` | longest experience mode, descending | no durations last |

Ties keep the editorial order. There is no “Newest”: records carry no reliable publication date. Sorting applies inside each availability section; cards are moved in the document so reading and Tab order follow the screen.

### 17.5 Availability sections

Available (first) → Temporarily unavailable (page kept, price for reference, no purchase) → Coming soon (no link, no price, no invented duration or language; reachable by search). Each section shows its own count. “No tour is available now with these choices; N coming soon” appears when only upcoming tours match. An empty catalogue shows a link to the cities instead of filters.

### 17.6 URL contract

`/tours/?q=…&country=…&city=…&theme=…&duration=…&language=…&price=…&currency=…&availability=…&sort=…`

- Values are ids (never translated names), several comma-separated (`?theme=history,food`) or repeated (`?theme=history&theme=food`); duplicates and empty values dropped, order kept.
- Validation uses `Map`/`Set` lookups built from the data, so inherited names (`constructor`, `__proto__`, `toString`, `hasOwnProperty`) are unknown values. Unknown values are reported (shown as text, at most 40 characters each) and removed with `replaceState`, keeping valid selections and other parameters.
- Defaults are omitted (`sort=rec`, no currency with one currency). Other parameters (`font=one`, tracking) are kept.
- Unknown values (`city=atlantis`, `duration=over-2h`, `sort=newest`, `currency=XYZ`) are reported in a notice and removed.
- Each committed action (option on desktop, Apply in the sheet, search submit, chip, sort, shortcut) adds **one** history entry; typing does not. Back/Forward re-read the URL. “Show more” extents are stored per section in `history.state.cxLim` (`av`, `paused`, `soon`), so returning from a tour page or reloading shows the same list; a directly opened URL starts from the first page of each section.
- `#tour-<slug>` (the target of an upcoming-tour suggestion) raises that section's extent until the card is shown, scrolls it below the sticky header and focuses it; it also works when only the hash changes.
- Language links keep the query, so a filtered view survives a language change. Canonical and sitemap keep the bare `/tours/`.
- Examples: `/tours/?city=vienna`, `/tours/?theme=history`, `/tours/?city=vienna&language=en`, `/tours/?currency=EUR&sort=price-asc`.

### 17.7 Pagination

`site.json` → `catalogue.page_size` (available, 12), `paused_page_size` (temporarily unavailable, 6) and `soon_page_size` (coming soon, 6). Each section has its own “Show N more” button (no infinite scroll); focus moves to the first new card (coming-soon cards are focusable groups with a name). Cards are generated once and only change class and order; small catalogues never show the button.

### 17.8 Homepage and other links

Explore by interest (shown only when `homepage.interest.min_themes` themes have tours on sale) ends each theme with “All <theme> tours” → `/tours/?theme=<id>`. Destination pages keep their “See all tours” link to the whole catalogue (Task 08 redesigns them).

## 18. Destinations: directory and destination pages (Tasks 08 and 08.1)

Renderers: `tools/content/render.py` (“destinations v2”); browser script `components/destinations/directory.js` (`HG_DIR`, uses `HG_TEXT`). Settings: `site.json → destination`.

### 18.1 Publication, announcement and tour availability (three separate things)

| Concept | Where it comes from | Meaning |
|---|---|---|
| Publication | destination `publication` | published destinations are listed; drafts and archived never |
| Page | destination `page` content | a published destination with `page` content has its own page, with or without tours |
| Announcement | derived: published, **no** page and **no** listed tours | the place is published only to announce it |
| Tour availability | its listed tours (published tours of the destination) | available · coming soon · temporarily unavailable |

Derived state (one per destination, never typed):

| State | Rule | Card | Directory choice |
|---|---|---|---|
| available | ≥1 tour available now (also with upcoming or paused tours) | “N tours available” + other lines | Available now |
| soon | no tour available, ≥1 coming soon | badge Coming soon, “N tours coming soon” | Coming soon |
| paused | only temporarily unavailable tours | badge, “N tours temporarily unavailable” | Temporarily unavailable |
| editorial | page, no listed tours | “No tours yet” (never “coming soon”) | All only |
| announced | no page, no listed tours | badge Coming soon, no link | Coming soon |

Counts come from the tour records and are never merged (“5 tours” is never written for five announced tours). A card links to the destination page when there is one; otherwise, if it has listed tours, to `/tours/?city={slug}`; otherwise it has no link. Archiving a destination's last tour turns its page editorial.

### 18.2 Directory

- **Order:** record `order`, then the localized name (accent- and case-insensitive), then id.
- **Grouping:** by country only with several countries and at least one with several destinations; countries follow their first destination; a heading is hidden when search or availability leaves it empty.
- **Choices:** All · Available now · Coming soon · Temporarily unavailable. They appear only when the directory holds at least two of the three kinds; each only when destinations of its kind exist. A choice named in the address (`?availability=unavailable`) is applied and shown pressed even when it would be hidden, so the state is always visible and reversible.
- **Search** (`HG_TEXT`): names in every website language, local name, country names in every language, country and destination codes, `search_keywords` (aliases such as “praha”). All words must match; accents, case and surrounding spaces are ignored; at most 120 characters.
- **Reset:** “Clear search and filters” whenever a term or a choice is active. Empty results say which one produced nothing: the search, the availability choice, or both together.
- **URL:** `/cities/?q=…&availability=available|coming-soon|unavailable`; typing uses `replaceState`, a choice adds one history entry; Back/Forward/reload re-read it; unknown values are dropped; other parameters (`font=one`) and the query survive a language switch.

### 18.3 Destination page sections (one template: `templates/destination.dc.html`)

| # | Section | Shown when | Source |
|---|---|---|---|
| 1 | Hero | always | `page.hero_title`, `page.hero_lead`; status line (country · counts); actions (18.4) |
| 2 | Tours in X | listed tours | Available now → Temporarily unavailable → Coming soon; one available tour: tour card; several: catalogue grid; at most `tours_max` (6) per group, a longer group links to `/tours/?city={slug}&availability={group}`; below the groups “Browse all tours in X” (`/tours/?city={slug}`) and, when `page.plan_tour` names one of its tours, “See the route and practical information for {tour}.” (`…/tours/{slug}/#route`) |
| 3 | Explore by interest | ≥ `themes_min_tours` (3) tours available now and ≥2 themes | themes of its listed tours; count = tours with that theme = the filtered catalogue total; `/tours/?city={slug}&theme={id}` |
| 4 | Stories | stories exist | `page.stories` (editorial selection) or else its published stories (≤ `stories_max`) |
| 5 | Local information | `page.local` | editorial (see 18.7) |
| 6 | Plan your visit | `page.plan` rows `{label, text}` | destination-wide information only; none exists, so hidden |
| 7 | FAQ | `page.faqs` | destination questions; tour facts only through record tokens (`{tour:id.field}`) |
| 8 | Related destinations | any | 18.5 |
| 9 | Final action | always | by state; available: “Browse all tours in X” + “Get the app” page; no store-badge band |

### 18.4 Hero actions

| State | Primary | Secondary (only when its target has content) |
|---|---|---|
| available | Explore tours → `#tours` | Discover X → `#local`, else `#stories` |
| soon | See upcoming tours → `#tours` | Discover X |
| paused | See the tours → `#tours` (outline) | Discover X |
| editorial | Discover X, or Browse all destinations when there is nothing to discover | — |

No purchase wording for upcoming or paused tours. The catalogue link sits with the tour listing, not in the hero.

### 18.5 Related destinations

`page.related` (explicit ids, in order) first, then destinations in the same country, then destinations with tours available now, each in directory order; never the current one, never twice, published only, at most `related_max` (3); hidden when empty. No proximity is claimed.

### 18.6 Destination-level vs tour-level content

| Belongs to the destination page | Belongs to the tour page (records: the tour) |
|---|---|
| hero copy without product promises; local information; destination FAQ; destination-wide planning (`page.plan`) | start and end points, route and access, duration modes, ticket requirements, included features (questions, companion listening, offline use), free preview stops |

Destination copy does not promise features that depend on the tour (questions to the guide, companion listening, offline use, free preview, starting anywhere, “best” tour). FAQ answers may name a tour as an example, through record tokens.

### 18.7 Optional artwork

`card_art` and `stamp.art` may be a media path, absent/`null`, or `{"status": "none"}` (intentionally none) / `{"status": "in_preparation"}`. The stamp falls back to the card art; both fall back to the generic artwork `media/fallback/destination.svg` (120×100, decorative, no landmark, no text), on directory and related cards, the destination hero and tours without their own art. A path that does not exist, or any other value, is a validation error naming the field.

### 18.8 Editorial verification

`content/editorial/verification.json` lists claims in destination copy without a recorded source: destination, record, field, exact claim, kind (figure, quotation, superlative, practical, historical), status (`unverified` · `verified` · `corrected` · `suppressed`), source, required review. Each claim must occur verbatim in its field (checked by `test_task08.py`), and the register is printed by `npm run content:report`. Research belongs to Task 10.

### 18.9 Adding a destination

Add the destination record (and country if new); give it `page` content for a page; artwork is optional. Cards, counts, grouping, ordering, search, filtered links, themes, related destinations and metadata follow automatically. No page-specific CSS, script or template.

## 19. Tour pages (Tasks 09 and 09.1)

Every new field is optional: a tour that validated before Task 09 still validates and renders. Rendering: `tools/content/tour_page.py`.

### 19.1 New optional tour fields

| Field | Shape | Rendering |
|---|---|---|
| `durations.experience_minutes` | whole minutes | one estimate for the whole experience; lets modes omit their own `experience_minutes` |
| `durations.modes[].label`, `.description` | localized | a mode id other than short / balanced / full needs a `label`; description shown under the name |
| `durations.modes[].audio.seconds` | whole seconds | measured narration length (alternative to `minutes`), shown as `54 min 08 s` |
| `route.micro_in_count` | true / false (default) | true: brief stops are numbered and included in the advertised stop count |
| `route.summary` | `{status, core_stops, micro_stops, optional_stops, total_stops, segments, stories_unique, recordings_unique, story_occurrences}` | declared counts (see 19.5); must agree with a complete entries list; `total_stops = core_stops + optional_stops (+ brief stops not counted)`; occurrences ≥ unique stories / recordings |
| `route.geometry` | `{status, core: [[lat,lng]…], branches: {branch-id: [[lat,lng]…]}}` | the walked path on the map; never drawn without it |
| `route.branches[].summary` | localized | "what you discover" on the optional-route card |
| detour `leaves` / `rejoins` | may both be omitted | card says "Not specified yet"; no pointer in the itinerary |
| `highlights` | `[{title, text}]` localized; tokens allowed | Highlights section; absent → section hidden (never generated) |
| `related` | tour ids | editorial related tours, shown first if on sale |
| `audio_sample` | `{status, kind: recorded \| representative \| test, src: "audio/x.mp3", duration_seconds?, language, title?, transcript?}` | sample player; replaces the device-voice demo; file in `content/media/audio/`, copied to `/assets/audio/`. `test` is rejected in production content. No duration / transcript shown unless given |
| `practical.setting`, `.terrain`, `.steps`, `.accessibility`, `.preparation`, `.connectivity` | localized | Practical rows; accessibility shows "no verified information" when absent |

Stop `coordinates` may carry `status: confirmed | provisional`. The map needs coordinates on every numbered stop.

### 19.2 Settings and shared records

`site.tour_page`: `related_max` (3), `itinerary_compact_after` (8), `faq_max` (6), `faq_order`. `features.json`: `gps` (no requirement) and `qa` (`requires: qa`: shown only when `qa.status` is confirmed and `available` is true).

### 19.3 Rules

| Item | Rule |
|---|---|
| Purchase action | only `availability: available` with an announced price (or `free`); label uses `preview.stops`; links to the get-app page with `?tour=<slug>` |
| Paused / coming soon / unpriced | no purchase action, no phone bar; paused tours keep their price, muted |
| Companion | from `commercial.entitlement.devices` only |
| Free preview vs free tour | preview: "the first n stops are free; you pay only to continue"; free tour: `commercial.free` with price 0 |
| Modes | estimated time ≠ narration length ≠ distance; no claim that modes change the route |
| Stop counts | numbered = core + flexible; brief stops and optional-route stops are never added |
| Detours | only with `detours.status` confirmed or provisional; extra minutes are route time only |
| Features | configured per tour, status shown, requirement holds; ticket facts (phones, preview) not repeated |
| Practical | authored values only; unknown accessibility stays unknown |
| FAQ | candidates generated from the record: buy (price + what it includes + phones), try, tickets, detours, time, start, end, languages, data. A page shows those no other section answers (start / end → practical; time, languages → hero; data → offline feature), in `faq_order`, at most `faq_max`; then the tour's authored FAQs with `on_tour_page` not false. Imperial Vienna: buy, try, tickets + the evening question |
| Accessibility | never asserted without a field; Help: "Accessibility information varies by tour… Where step-free access has not been verified, we cannot guarantee it." Outdoor stops do not establish suitability after dark |
| Wording | route heading from story positions; no "stories at every stop", no flexible = shorter route, no offline maps, no start-anywhere |
| Related | editorial → same destination → shared theme → other tours on sale; never itself, paused, coming soon, draft or archived; at most `related_max`; hidden when none |
| Get-app context | `?tour=` names a tour on sale (validated against the generated list); anything else shows nothing |

Imperial Vienna: three authored FAQs have `on_tour_page: false` (`_task09` explains why). Task 09.1 replaced the unsupported step-free answers (Help and the tour record) with the general accessibility answer, and the evening answers no longer promise suitability after dark.

### 19.5 Count definitions

| Name | Meaning | Imperial Vienna | Handoff demo |
|---|---|---|---|
| core-route entries | stop entries on the core route (core, flexible, micro) | 12 | 9 |
| advertised stops | core + flexible (+ micro when `micro_in_count`) | 12 | 9 |
| brief stops included | micro stops inside the advertised count | 0 | 1 (Demel) |
| brief stops excluded | micro stops on the route, not counted | 0 | 0 |
| optional stops | distinct stops on shown detours / alternative ways; never in the advertised count | 0 | 3 |
| possible stops | advertised + excluded brief + optional; shown only when declared | – | 12 |
| unique editorial stories | distinct story records | 8 | unknown |
| unique recordings | distinct audio files (declared) | unknown | 25 |
| occurrences | placements along the routes (a repeat counts again) | 8 | 27 |

Recordings are never shown as "stories". Flexible stops are part of the advertised count and are not also counted as optional.

### 19.4 Proposed handoff demonstration

`fixtures/handoff/` is a separate dataset (`site.dataset: "handoff"`, every record `demonstration: true`, `proposed_handoff: true`), built to `/preview/handoff/` (tour page only, `site.demonstration.only_kind: "tour"`). Only there may `proposed` values be shown, each marked "Proposed". A `proposed_handoff` record in production content fails validation. Values come only from the Task 09 brief §14 and the stop order in the Task 09.1 brief §7 (from the earlier handoff summary; the original handoff was not available to reconcile). Unknown values stay unknown (price, preview, companion, story titles, number of distinct editorial stories, branch points, geometry, German text, audio files).

## 20. Stories, informational pages and verified copy (Tasks 10 and 10.1)

### 20.1 Story publication states (`content/stories/*.json`)

| `visibility` | Public | Page | Rules |
|---|---|---|---|
| `editorial` | Card + page | `/stories/{slug}/` when `article.status` is `approved` and the story is available | `slug`; `article.kind` history / legend / mixed; approved: ≥3 paragraphs and ≥250 words in every language shown (`site.json` `story_page`), ≥1 source; `published` / `reviewed` only as real ISO dates |
| `excerpt` (default) | Title (+ optional short excerpt) on cards and tour routes | none | — |
| `private` | Only its title inside its tour route | never | no `excerpt`, `article` or `audio_sample`; never in placements |

- Narration text never lives in website content: `narration`, `script`, `narration_text`, `full_text` are refused.
- `locales: ["en"]` limits a story to some languages (cards and page in those only; the language switch on its page goes to the Stories index). Such a story cannot be on a tour route.
- `audio_sample` on a story: `recorded` (from the story), `representative` (labelled “not from this story”), `test` (fixtures only).
- Article structured data is emitted only when `article.author` and `article.published` are on the record; nothing is invented. Story pages are in the sitemap only when they exist in production (none today: every Vienna story is an excerpt).
- No production story qualifies for a page today; the fixture catalogue has three fictional ones (`/preview/fixtures/stories/…`, noindex).

### 20.2 Stories index
All public stories of published destinations in the page language: `stories.index` placement pinned first, then the rest, coming soon last. Filter by place only with stories from ≥2 places and ≥ `stories_index.filter_min` (8). Card actions exist only when their target exists.

### 20.3 Claims
- A claim with exactly one tour on sale uses the `single` form when the string has one (`{all.tour}` = that tour). With several, “every tour on sale today”.
- How it works “Depends on the tour” is computed from the tours on sale (preview, companion, lengths, questions, detours, offline).
- Vienna FAQ “Which tour can I walk today?” = `{destination:vienna.walk_today}` (0, 1, several on sale; coming soon; paused).
- Website-wide register: `content/editorial/claims-register.json` (claim, pages, evidence, state, scope, correction). Destination copy: `content/editorial/verification.json` with `original`, `outcome` (Verified | Verified with qualification | Incorrect | Outdated | Unsupported | Unresolved), sources with URL, publication date where shown, access date and how each was inspected. Update both with every copy change.

### 20.4 Help categories
Placements `help.start`, `help.choosing`, `help.listening`, `help.modes`, `help.companion`, `help.pricing`, `help.offline`, `help.access`, `help.technical`, in page order; answers scoped to a tour or destination are tagged and linked. Refund, purchase restoration and support procedures are not written until the product owner supplies them.

### 20.5 Left for Task 11 (localization)
Template text is still translated through `i18n/de.json` (0 missing strings for the Task 10 pages); the new pages follow the existing mechanism. Task 11 moves template text to keys (section 21).

### 20.6 Task 10.1 rules

**Private stories**
- A private story is never public. Its title appears inside its tour route only when the record says `label_public: true`, which makes the title an explicitly permitted public label. Otherwise the route shows “A story on the way”.
- A private story may not carry `excerpt`, `article`, `audio_sample`, `slug` or `art`. It is never in placements, cards, search, the sitemap, social metadata or structured data. `test_task10_1.py` scans every HTML, JS, JSON and XML file of the built fixture site to confirm this.

**Article length**
- `site.json` `story_page` sets an editorial guideline: `min_paragraphs` 3 and `min_words` 250, in every language the story is shown in.
- A shorter approved article is published only with `article.length_exception`, which records who approved it and why.
- Below `floor_words` (60) nothing is published. Empty articles and padding are refused.
- None of the 9 Vienna stories may become an article without explicit editorial approval.

**Claim states**
- Each claim records `confirmed`: true only when every tour that has the feature has it with status `confirmed`.
- Strings may add `single_provisional` (one tour on sale) and `provisional` (several) forms. These are used whenever the records are not confirmed, so a single-tour catalogue never turns provisional facts into confirmed availability.
- How it works per-tour list: “On …” for confirmed, “Planned for … · not yet confirmed” for provisional, “Not confirmed …” for unknown or proposed.

**Story counts**
- Listenable: an available story told on a tour you can walk today.
- Upcoming: a coming-soon story, or a story told only on coming-soon tours (`_upcoming`, never linked).
- Other: everything else.
- A story never links to a coming-soon or paused tour (cards, Home and destination story cards, story pages).

**App behaviour**
- Copy describes the intended concept: a GPS audio walking tour whose stories belong to places.
- There are no assurances about trigger mechanics, replay, pause and resume, story length, offline audio or download requirements. Those questions are in `content/editorial/launch-readiness.json`.

**Verification register**
- `evidence_level` is `full` (at least one source fetched and read in full), `snippet-only` or `none`.
- `inspected` says, per source, whether it was a full page or a search-result snippet; a refused fetch is always recorded as a snippet.
- Any claim kept as Verified or Verified with qualification rests on at least one fully inspected source.

**Changing practical details**
- A tip may carry `source: {url, checked, label}`. The page shows “Checked <date>” and links to the official page. Recheck the date with every content review.

**Launch readiness**
- `content/editorial/launch-readiness.json` covers product verification, commercial and operational, and brand and editorial items. Every item is open.
- It records what the website shows today and whether the item blocks website promotion (none does).
- It is never a launch approval.

## 21. Terminology, translation keys and languages (Task 11)

Task 11 is under review in `next/` (served at `/preview/`). Until it is promoted, the live site still uses the earlier mechanism described in sections 1 and 2 (`src/i18n/de.json`). After promotion, the rules below replace those lines.

### 21.1 Where text lives

| Text | File | Notes |
|---|---|---|
| Product facts: prices, durations, counts, stops, features and their verification state | `content/tours/…`, `stops/…`, `stories/…`, `destinations/…` | Never repeated in a text file |
| Shared interface strings and dynamic sentence patterns | `content/ui.json` | Count texts, claim forms, labels used by components |
| Page-specific editorial copy | `content/copy/<page>.json` | `page.<page>.…` keys. Metadata is under `page.<page>.meta.…` and accessible names under `page.<page>.a11y.…` |
| Text shared by several templates | `content/copy/common.json` | `common.…` keys, plus FAQ numbering, store badges and postmark words |
| Text scripts create in the browser | `content/copy/runtime.json` | `runtime.…` keys, read with `HG_RT.t(key, values)` |
| Text the build adds | `content/copy/system.json` | 404 page, store link not yet available, form not connected |
| Terminology | `content/glossary.json` | The authority for product terms (21.3) |
| Text the same in every language | `content/l10n.json` | Names, legal citations and language names written in their own language |

Every key holds one text per website language (`{"en": "…", "de": "…"}`), and each language is edited independently. Templates refer to keys:
- `[[hg:t:KEY]]` for text.
- `[[hg:a:KEY]]` for an attribute value.

Keys are semantic and stable (`page.home.featured_tours`, `cat.results`), never the English sentence. Changing English wording or punctuation does not touch the German. Record ids, slugs, schema values and URL parameters keep their names when display terms change.

### 21.2 Placeholders and plurals

- **Placeholders:**
  - `{name}`, `{n}`, `{tour.title}`, `{ui:key}` for record and catalogue values.
  - `{{binding}}` for a value the page script fills.
  - `[n]`, `[q]`, `[label]` in catalogue and directory browser texts.
  - Every language must use the same placeholders as English. Validation names the file, key and language when they differ.
- **Count texts** (any text containing `{n}` or `[n]`) are objects of plural forms. They must give every form the language's `plural_rule` needs: English and German need `one` and `other`. `zero` is optional in any language ("No results").
- **A text that switches between none and some** without showing the number needs only `other`, with an optional `zero`.
- **Plural rules** are in `tools/content/fmt.py` (`PLURAL_RULES`), with a JavaScript twin for the browser (`PLURAL_RULES_JS`). Available rules:
  - `one_other`
  - `one_few_other`
  - `one_few_many_other`
  - `zero_one_two_few_many_other`
- **Grammar:** write each sentence whole in each language. Do not build a sentence from translated fragments when case or word order depends on the number. German example: "Inklusive 1 kurzem Zwischenstopp" / "Inklusive 3 kurzen Zwischenstopps".

### 21.3 Terminology

`content/glossary.json` lists every product concept with its English and German term, a note on how it differs from neighbouring concepts, and an `avoid` list of variants. `tests/test_task11.py` fails if an avoided variant appears on any generated page. Key distinctions:
- **Estimated duration** (the whole walk, an estimate) vs **listening time** (measured audio).
- **Narration mode** (the same route told at different lengths) vs a different route.
- **Stop** vs **brief stop** vs **optional detour**.
- **Free preview** (the first stops of a paid tour) vs a completely free tour.
- **Listen together** (a set number of phones, stated exactly) vs any group size.
- **Website language** vs **narration language**.

**Spelling:**
- English is British (en-GB).
- German is Austrian standard with informal *du*: "Jänner", "Handy", „…“ quotes.

**German voice:**
- Write it as German, not as a translation.
- Use a natural verb over a literal one: "eine Tour machen", not "eine Tour gehen".
- Say "derzeit verfügbar", not "die es heute gibt".
- Write "Station", "Abstecher" and "Erzählvariante", never English product words.

### 21.4 Formats (`content/locales.json`)

| Locale field | Used for | EN | DE |
|---|---|---|---|
| `decimal`, `group` | numbers, large counts | 6.1 · 1,000 | 6,1 · 1.000 |
| `units` | distance, estimated duration, listening time | 6.1 km · 1 h 30 min · 45–60 min · 54 min 8 s | 6,1 km · 1 Std. 30 Min. · 45–60 Min. · 54 Min. 8 Sek. |
| `months`, `date_pattern` | dates | 5 December 2026 | 5. Dezember 2026 (Jänner) |
| `currencies.json` | prices | €6.99 | 6,99 € |

- A no-break space joins a number and its unit, and keeps an hour-and-minutes duration together.
- A range writes the unit once: "1 h 30 – 2 h 30 min".
- Stored minutes, seconds, prices and filter boundaries never change.
- EUR, CHF, CZK and JPY keep their own patterns and are never converted or compared.

### 21.5 Missing translations

There is no silent English on a translated page:
- **Validation** fails when any key lacks a configured language, when placeholders differ, or when a count text lacks a plural form. It names the file, the key and the language.
- **The generator** compares every translated page with the English page and stops when it finds identical text that no record, key or `content/l10n.json` entry declares identical. In practice that is English produced by code or a template literal. It names the page and the text, and generates nothing.
- **The build** stops when a build-time text (`copy/system.json`) lacks the page's language.
- **The browser** logs `[HG_RT] missing text …` if a script asks for a runtime key that does not exist. Validation prevents that from reaching a build.

### 21.6 Language-specific content

- A story with `locales` (Task 10) has pages only in those languages. Other languages get no page and no link: no sitemap entry, no hreflang and no language-switch target.
- The language switch on such a page leads to the stories index in the other language. That is the same section, not an unrelated page.
- A new website language never adds narration languages: the narration-language filter reads the tours' `narration.languages`.

### 21.7 Interface language and narration language

The language switch changes the website interface and keeps the page's query string and hash.
- **Narration languages** are tour facts, named in the interface language ("English, German" / "Englisch, Deutsch").
- **Device voice:** the audio demo speaks with the device voice of the page language (`speech`: en-GB, de-AT), reading sentences in that language.
- **Native names:** a destination's native name (Wien) is shown as itself in every language.

### 21.8 Adding a website language

1. **Configure the locale.** Add it to `content/locales.json`:
   - `order`, `name` and `native_name`
   - `code`, `prefix`, `og_locale`, `speech`
   - `decimal` and `group`
   - `list_and`, `number_words`, `months` and `date_pattern`
   - `units` (copy the English patterns and translate the unit words)
   - `plural_rule` (pick from `PLURAL_RULES`)
2. **Interface text.** Give every key in `content/ui.json` and `content/copy/*.json` a text in the new language, including every plural form its rule needs.
3. **Editorial content.** Translate every localized field of the records: destinations, tours, stops, stories, FAQs, countries, themes and narration-language names. A story you do not translate gets `locales` without the new language.
4. **Metadata.** Translate the page keys under `page.<page>.meta.…`, plus `seo.*` in `ui.json`.
5. **Validate.** Run `python3 tools/content/generate.py validate --content next/content`. It reports missing texts, placeholders and plural forms by file, key and language.
6. **Language-only stories.** Check that each untranslated story has `locales` without the new language, so it gets no page there.
7. **Build and review in isolation.**
   - Run `npm run build`.
   - The language appears under its prefix in `/preview/`, with language switches, hreflang, sitemap, breadcrumbs and JSON-LD all from `locales.json`.
   - Read every page in the browser at 320–2560 px.
8. **Test.** Run `npm run test:content` (including `test_task11.py` and `test_locales.py`) and the browser suites.
9. **Publish only after approval.** A language is published only after product-owner approval.

No rendering code changes. `tools/content/l10n_pseudo.py` builds a pseudo language for tests: three plural categories, different number and date formats and word order, and text about 50 % longer. It is never published.
