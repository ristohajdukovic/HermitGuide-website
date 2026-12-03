# Task 03 — Implementation report: content, data architecture and reusable templates

Review state: commit `0411518` on `main` (preview only). Rollback reference: `6834b00` (approved Task 02.1).
Every result below comes from a test that was actually run. "Local" means the build served from this machine;
"published" means the GitHub Pages preview.

## A. Existing architecture audit

The baseline is `task03-audit.md`, which was approved.

| Problem | Before |
|---|---|
| No content source | Every fact was typed into 16 canvas pages, as markup or as script constants. |
| Duplicated search index | `HG_INDEX` existed in **16 identical copies**, one in every page script. |
| Duplicated filter data | `TOUR_F`, `F_GROUPS`, `TOUR_META`, `TH_KEYS` and 14 hand-written option bindings sat on the Tours page. `TOUR_META` and `TH_KEYS` were unused. |
| Hard-coded counts | The "1 tour · 5 coming" card and the "One tour today, five more…" sentence were typed in. So were the filter counts (`fo-n`, `fo-s`), the "Six of the stories…" line and the coming-soon list on the board. |
| Facts inside translations | `de.json` repeated facts: `€6,99`, `6,1 km`, `12 Stationen`, durations, the tour name in sentences, and FAQ answers containing prices. |
| Contradictions | C1–C9 in the audit. |

How the approved decisions were applied:

| Decision | Applied as |
|---|---|
| **C1** | `title` and `subtitle` are separate fields. Cards show the title; the featured card and detail page show "title: subtitle". The SEO title is built from the `title` field. The tour ID `imperial-vienna` is stable. |
| **C2** | `route.type` is `point_to_point`, from the State Opera to Heldenplatz, with `route.status: provisional` and a verification entry. "A loop from…" now reads "A walk from…" (DE: "Eine Runde" → "Ein Spaziergang"), on 2 FAQ answers. The 6.1 km and the duration values are unchanged and marked provisional. Circular routes are supported and tested. |
| **C3** | Short 90 / Balanced 120 / Full 150 min are stored as separate modes. The filter still matches on the balanced mode. A bucket is enabled when any mode falls in it, which reproduces the old Over 2 hours button. |
| **C4** | Narration language status is one of `confirmed`, `planned`, `unannounced` or `unknown`. The 5 coming-soon tours are `unannounced`, so the **English filter count changes from 1 available + 5 coming soon to 1**. Planned or unknown languages never match a language filter. |
| **C5** | `detours: {"status":"unknown"}`. The **"3 detours" item is suppressed**. Zero detours (`items: []`), confirmed detours and unknown detours are all modelled and tested. |
| **C6** | There is one story collection with stable IDs. Links are derived from real route anchors. Editorial selections per page are preserved. "The bakers who heard the tunnels" stays an upcoming story with no tour. |
| **C7** | Titles are per locale (Imperial Vienna / Kaiserliches Wien). A record may keep the same title in both languages. Slugs are unchanged. |
| **C8** | Amounts are integer minor units plus a currency. `reference_price.kind` is `regular` or `previous`; 9.99 is stored as `regular`. Promotion start and end are optional, with no dates set. Device entitlement and preview are set per tour. Values are unchanged and marked provisional. |
| **C9** | Language names come from language IDs and are formatted for each locale ("English, German" / "Englisch, Deutsch"). The site language is independent of the narration languages. |

## B. New architecture

```
next/content/            authoritative records (→ src/content on promotion)
  site.json locales.json currencies.json languages.json ui.json pages.json placements.json
  countries.json themes.json features.json
  destinations/*.json tours/*.json stops/*.json stories/*.json faqs/*.json media/{stamps,cards,icons}/*.svg
next/templates/          14 static page templates + destination.dc.html + tour.dc.html
next/i18n/de.json        static-text map without facts (845 → 601 html keys, 44 → 12 script keys)
fixtures/content/        fictional dataset (every record has "fixture": true)
tools/content/           model.py (load, validate, derive) · fmt.py (formatting) · render.py (components) · generate.py (CLI)
tools/content/tests/     test_validation · test_workflow · test_mutation · test_isolation · catalogue_ui · run_all
reports/content-verification.md   generated list of fields awaiting verification
```

**Entity relationships**

```
country 1─* destination 1─* tour *─* theme          faq ─ scope: global | destination | tour
               ├─* stop ──*┐   │                    placements ─ ids of tours, stories, faqs, destinations
               └─* story ─*┴─ route entries (stop | story | detour | navigation, ordered)
```

**From content to page:** records + templates → `generate.py` (validates; errors stop the build and write nothing) → `canvas/PM-*.dc.html` (EN, also the canvas source) + `canvas/de/*` + `canvas/pages.json` (page registry) → the existing `tools/build.py` (static German text, links, scripts, metadata, sitemap) → `prerender.py`.

| Entry point | Command |
|---|---|
| Validate | `npm run content:validate` |
| Verification list | `npm run content:report` |
| Tests | `npm run test:content` |
| Build (production + `/preview/` + `/preview/fixtures/`) | `npm run build` |
| Canvas drift check | `generate.py check --canvas DIR` |

**Why this fits.** The project already uses a Python static build over canvas pages. The new layer only adds JSON and about 1,300 lines of standard-library Python (no new dependencies). `build.py`, the runtime, the CSS and the deployment are untouched apart from two backward-compatible hooks: they read the page registry and a per-locale source page when those exist. Production output is byte-identical without them.

**Why it scales without a framework, database or CMS.** Pages, counts, search and filters are derived from the records: 24 fixture tours needed no code. Validation guards publication. The JSON records can later be written by a CMS or synced from an app (same IDs) without changing the templates. The 500-tour performance test is Task 14.

## C. Content model

| Entity | Required | Optional | Relationships (D = derived) |
|---|---|---|---|
| Country | id, code, name | — | destinations (D) |
| Destination | id, slug, code, country, publication, name, card_art, search_keywords; if it has a page: stamp, page.hero_title/hero_lead/tours_heading | order, local_name, page.stories(+heading), page.local, page.plan_tour, page.faqs | country; tours, counts, status, page (D) |
| Theme | id, name | — | tours (D) |
| Tour | id, slug, code, publication, availability, destination, themes, title, summary, commercial, preview, narration, durations, distance, detours; route when purchasable | subtitle, description, art (falls back to the destination art), order, issued, features, practical, seo_description, demo, search_keywords, verify | destination, themes, features, route → stops/stories; search entry, filter row, counts (D) |
| Duration modes | id ∈ short/balanced/full, minutes > 0, ascending | — | range, filter bucket (D) |
| Stop | id, destination, name, coordinates (values or `{"status":"unknown"}`) | local_name, street, name_in_sentence, art | used by many tours; positions (D) |
| Route entry | exactly one of stop, story, detour, navigation | — | stories sit between stops; detours only when confirmed; navigation is app data and never rendered |
| Story | id, destination, publication, title | availability, excerpt | tours and anchors (D); no tour means no link |
| Feature | id, icon | requires (durations / confirmed_detours) | text in ui.json |
| FAQ | id, scope, q, a | on_tour_page | scope → destination/tour; lists via placements / page.faqs |
| Localization | every localized field in every locale; ui.json keys with one/other plural forms | — | static text through i18n/de.json |
| Placement | kind + ids (list) or id (single, required) | — | an unpublished target is skipped (warning) in a list and is an error in a single placement |

**Publication** (`draft` / `published` / `archived`) and **availability** (`available` / `coming_soon` / `temporarily_unavailable`) are separate. Where each appears is in CONTENT.md §6. In short: draft and archived appear nowhere. Coming soon gets a card but no page and no search entry. Temporarily unavailable keeps its page and card, with a badge and a disabled button.

**Unknown and provisional values.**
- Every fact that might be unknown carries an explicit `status`. A missing field is an error.
- `items: []` means zero confirmed detours. `unannounced` does not mean free. Unknown coordinates are never invented.
- Provisional values render normally and are listed in `reports/content-verification.md`: 16 rows, 11 for Imperial Vienna.

**Prices.**
- Stored as `amount_minor` (integer) plus an ISO currency. `currencies.json` holds the symbol, minor digits and pattern.
- Supported: EUR, CZK, CHF and JPY (zero-decimal).
- Formatted per locale: €6.99 / €6,99; ¥1,200 / ¥1.200; 290.00 Kč / 290,00 Kč.

## D. Migration results

**Migrated:**
- 7 countries, 7 destinations (Vienna plus 6 announced), 4 themes.
- 6 tours (Imperial Vienna plus 5 coming soon), 12 stops, 9 stories (8 on the route plus 1 upcoming).
- 31 FAQs (some shared between Help, Home and the Vienna and tour pages), 95 UI keys, 17 placements.
- 29 media files, extracted byte for byte from the canvas.

**URLs preserved:** all 32 pages keep their URLs. `/tours/imperial-vienna/`, `/cities/vienna/`, `/tours/`, `/cities/` and the `/de/` versions return 200 locally and on the published preview.

| Removed duplication | Now |
|---|---|
| 16 HG_INDEX copies | generated per page from the records (same values; order follows the destinations) |
| TOUR_F / F_GROUPS / TOUR_META / TH_KEYS + 14 bindings | `[[hg:js:filters]]` plus a generic binding loop; the two dead constants are retired |
| every hand-written filter count (`fo-n`, `fo-s`) | derived |
| Destination counts and "One tour today…" / "Six of the stories…" | derived (number words for EN/DE) |
| Facts in de.json | 244 html and 32 script entries removed; **no entry contains a product fact** |
| 3 tour cards, 6 catalogue cards, 7 city cards, 13 story cards, the route, facts, prices, FAQ lists, board, phone preview, footer link | shared renderers |
| Tour and destination titles and meta | from the records (SEO title derived from `title`) |
| Site-wide "First 2 stops free on every tour" / "2 phones included" (Home, How, About, Get app, Terms, Help, Press) | tokens that are validated to be true for every available tour |

**Still manual (editorial text that names facts):**
- `practical.start` repeats the start and end stop names.
- The Vienna FAQ "…the State Opera and the Secession…" names the preview stops.
- The How page sample list names 3 stops.
- `build.py` TITLES (Home and Help meta mention Vienna).
- "Vienna is our first city", the Press "Vienna, Austria" location, and the Help group headings.
- The narration transcript (`demo.sentences`) contains the tour name as recorded.

**Unresolved conflicts:** none in the data. The open product questions are in J.

**Facts requiring final verification:** see `reports/content-verification.md`. It covers price, reference price, promotion, entitlement, preview, durations, distance, route, detours, languages and coordinates, plus the 5 coming-soon tours. None of these are treated as confirmed.

## E. Templates and components

Renderers in `render.py`, each one implementation for any number of records:

| Renderer | Component (Task 02 classes) | Used on |
|---|---|---|
| `tour_card` (variants plain / home / destination) | `.tourcard`, `.tc-facts`, `.price` | Home, Tours (2 in fixtures), every destination page |
| `lc_card` (available / coming soon / temporarily unavailable) | `.stamp.lc`, `.lc-soon-card`, `.soonb` | catalogue |
| `city_card` | `.stamp.lc`, `.cc-go` | Cities |
| `story_card` (linked / unlinked / coming soon) | `.stamp.pmc`, `.pmc-later`, `.pmc-soon` | Home, Stories, destination pages |
| `facts`, `price`, `tour_cta` | `.tc-facts`, `.price`, `.btn` | cards and tour hero |
| durations, languages | formatter | facts, Included list, plan, FAQs, Press, search |
| `route` (columns, gaps, free, stories, detours) | `.rt` | tour pages |
| `faq` (numbering continues across groups) | `details` | Help, Home, destination, tour |
| `board`, `filter_options`, `search_index`, `phone`, `included`, `plan`, `local_tips`, `footer_tours` | existing classes | — |

New pages come from `destination.dc.html` and `tour.dc.html`. Optional sections (stories, local tips, plan, FAQs, phone preview) render only when the record has the data. Pages register themselves from their slug. No HTML is copied.

**Canvas sync.** The English generated pages are the canvas source. After approval, regenerate and publish the 16 generated `PM-*.dc.html` files to the canvas. `generate.py check` reports drift (today: 16 of 16 differ from the approved canvas, as expected until promotion). The canvas was **not** changed: version `1796253812-724c`.

## F. Content workflow demonstration

`tools/content/tests/test_workflow.py` runs on a copy of the fixtures, with the real build. **Result: 37 of 37 checks pass.**

- **Added** (data only): `destinations/hoshimura.json`, `stops/hoshimura.json` (5 stops), `stories/hoshimura.json` (2 stories), `tours/hoshimura-rooftops.json` and `tours/hoshimura-guilds.json`, plus a new theme "Architecture / Architektur" in `themes.json`.
- **Updated automatically:**
  - destination and tour pages, EN and DE;
  - the page registry;
  - the Cities card ("2 tours");
  - country, city and theme filter options and counts (Asterra 3 → 5);
  - catalogue rows;
  - search on every page (EN and DE);
  - story links to route anchors;
  - metadata (EN and DE);
  - internal links (all resolve);
  - sitemap.
- **Untouched:** CSS, templates and page code (verified unchanged).
- **Changed** on one tour (price, availability, languages, title): the old title and price disappear everywhere and the new values appear in the catalogue, search, filter data, tour page and German formatting (¥1.100). The tour page shows "Temporarily unavailable". The available and German counts update. The ID, page name and URL stay the same.
- **Archived** one tour: it is removed from the page registry, catalogue, filter data, search, destination count, the featured selection, the story link and the sitemap. Its URL is not redirected (404).
- **Mutations on a copy of the real catalogue** (`test_mutation.py`): 12 of 12 pass. Examples: price €6.99 → €7.49 changes 22× on 16 pages and €6,99 changes 22× on 16 DE pages; "First 2 stops free" changes 17× on 9 pages. The same holds for distance, durations, entitlement, both titles, destination, country and theme names, and languages.
- **Still needs manual steps:** a homepage feature or story pick (add the ID to `placements.json`), the editorial texts listed in D, and a slug change (needs a redirect).

## G. Fixture test

Review URL: `/preview/fixtures/` (published: `https://ristohajdukovic.github.io/HermitGuide-website/preview/fixtures/`).

| Count | Value |
|---|---|
| Countries / destinations / themes | 3 / 6 / 6 |
| Tours | 24: 13 available, 8 coming soon, 1 temporarily unavailable, 1 draft, 1 archived |
| Stops / stories / route entries | 60 / 9 / 98 |
| Generated pages | 33 per locale: 14 static, 14 tour, 5 destination. 66 pages plus 2 × 404 |
| Locale variants | 2 |

**Scenarios covered:**
- several tours in one destination (6 in Port Aster);
- multi-theme tours;
- EUR, CHF, CZK and JPY;
- discounted and standard prices;
- 1, 2 or 3 duration modes, and unknown durations;
- en, de, fr and it narration, plus planned, unannounced and unknown;
- missing subtitle, description, distance, art or demo;
- a long destination name and a long tour title;
- a destination with no available tours (Oldmere: no page, listed as coming soon);
- shared landmarks (Harbour Gate, Elmbridge stops);
- one story on two tours (`the-lighthouse-keepers-ledger`, linked from both routes; it falls back to the second tour when the first is archived);
- device entitlement of 1, 2 or 3;
- no free preview;
- circular and point-to-point routes;
- 0 and 2 confirmed detours.

**Isolation** (`test_isolation.py`, 14 of 14 pass):
- no fixture name appears in the real site, preview, scripts or sitemap;
- the production sitemap has 32 URLs;
- every fixture page has noindex and the demonstration banner;
- fixture links stay inside `/preview/fixtures/`;
- `/preview/*` is noindex in the `_headers` file;
- the fixture sitemap is `fixture-sitemap.xml`;
- search data exists only in the fixture scripts;
- real counts are unchanged;
- drafts and archived records are never rendered.

The real build also rejects any record marked as a fixture.

## H. Quality assurance

| Suite | Tool | What | Checks | Pass | Fail | Limits |
|---|---|---|---|---|---|---|
| Production unchanged | full build of `6834b00` vs now | whole `site/` except `/preview/` | all files | identical | 0 | — |
| Output diff (local) | `sitediff.py`, `jsdiff.js` | 32 pages EN/DE, HTML and evaluated script data | 32 pages, 32 scripts | 20 pages identical | 12 pages with **only** the intended differences below | — |
| Validation of real and fixture data | `generate.py validate` | full model | 2 datasets | 2 (0 errors; the fixtures give 2 expected claim warnings) | 0 | — |
| Invalid records | `test_validation.py` | duplicates, slugs, references, translations, prices, currencies, promotions, media, states, routes, detours, durations, distance, unknown vs missing, placeholders, coordinates, fixture leakage, site claims, URL conflicts, drafts | 33 | 33 | 0 | each case also confirms nothing is written |
| Workflow | `test_workflow.py` | see F | 37 | 37 | 0 | runs on fixtures |
| Mutations | `test_mutation.py` | 12 fields on the real data | 12 | 12 | 0 | the narration transcript is excluded by design |
| Determinism | `run_all.py`, plus a second full preview build | generator twice; preview build twice | 17 files; whole `/preview/` | identical | 0 | — |
| Catalogue behaviour | `catalogue_ui.py` approved vs preview | 14 options × 2 languages, 3 sorts, 8 searches | 50 comparisons | 46 identical | 4 intended (C4/C9) | — |
| Computed style and geometry | `diff.py` at 1440/768/390, EN and DE | every element | all pages | only intended changes plus animation-timing noise (`.pm-i`, `.walk-step` opacity) | 0 unexpected | the tours and tour pages are skipped by the tool because their DOM size changed (intended); covered by screenshots, sweep and smoke tests |
| Smoke | `tools/test_site.py` root and `/preview` | pages, links, search, board, language switch, get-app, 404 | 244 root + 244 preview + 362 fixture | all | 0 | — |
| Layout sweep | `qa2.py`, 15 viewports incl. 719/720/721, 959/960, menu and filter states | preview | 776 valid (75 requests were malformed `/de/de/` URLs, excluded) | 776 | 0 | — |
| Layout sweep (fixtures) | `qa2.py`, 8 viewports | 13 fixture pages EN/DE | 376 | 376 | 0 | found a 5 px banner overflow, fixed before the run |
| Label wrapping | `wrapcheck3.py`, 24 widths | approved vs preview | 3,168 labels | 3,168 | 0 worse | — |
| Accessibility | `a11y.py` | contrast, focus, targets, reduced motion | 212 contrast, 1,380 focus stops | all | 0 | same result as Task 02.1 |
| Fonts and paths | `fontcfg3.py` | default and `?font=one`, root and Pages subfolder | 40 preview + 40 fixtures | 80 | 0 | — |
| Showcase | Playwright | `/design-system/` and `/preview/design-system/` | 2 | 21 sections, 49 examples, no errors | 0 | — |
| Published preview | WebFetch on GitHub Pages | fixture Kiyora page, preview tour page, default tour page | 3 | yes | 0 | Cloudflare deployment not checked separately |

**Intentional visible differences** (all in the preview only):

1. C2: "A loop" → "A walk" / "Eine Runde" → "Ein Spaziergang". On Help and the Vienna FAQ.
2. C5: the "3 detours" item is removed from the Included list (4 → 3 items, EN and DE).
3. C8: the screen-reader label "Previous price:" → "Regular price:" (DE "Bisheriger Preis:" → "Regulärer Preis:"). 5 instances per language on Home, Tours, the tour page and Vienna. The visual strikethrough is unchanged (see J).
4. C4: the English filter no longer shows "5 coming soon" and matches 1 tour.
5. C9: the EN filter label "Deutsch" → "German".
6. C6: two Stories cards ("Pastry from Bohemian kitchens", "A centre of Jewish learning") now link to their route anchors. This also removes a stray `</a>` markup defect.
7. Search result order: Bratislava now comes before Budapest, matching the Cities page and the board.
8. The board's English flip animation uses different intermediate letters. They are seeded like the German board and visible only while flipping.
9. Catalogue order uses an inline `order` instead of the `.o0`–`.o5` classes. The computed order is the same, and it now works for any number of tours. The `.o0–.o5` rules are now unused; CSS is unchanged.

**Unexpected differences:** none.

## I. Files

- **Created:**
  - `next/content/**` (records, 29 SVG files);
  - `next/templates/**` (16);
  - `next/i18n/de.json`;
  - `fixtures/content/**`;
  - `tools/content/{fmt,model,render,generate}.py`;
  - `tools/content/tests/{test_validation,test_workflow,test_mutation,test_isolation,catalogue_ui,run_all}.py`;
  - `tools/content/migration/*` (audit only);
  - `tools/design-system/task03/*`;
  - `CONTENT.md`, `reports/content-verification.md`, this report;
  - `site/preview/**` (built output).
- **Modified:**
  - `tools/build.py` (page registry and per-locale source, both no-ops when absent);
  - `tools/build_preview.py` (generation and fixture build);
  - `DESIGN.md` §10 (no copying of Vienna pages; links to CONTENT.md);
  - `README.md` (Content section, rollback);
  - `package.json` (`content:validate`, `content:report`, `test:content`).
- **Retired** (in the preview): `TOUR_META`, `TH_KEYS`, the 16 `HG_INDEX` copies, the per-option bindings, and 276 `de.json` entries.
- **Editable sources:** `content/**`, `templates/**`, `i18n/de.json` (static text only).
- **Generated** (never edit): `canvas/*.dc.html` after promotion, `canvas/de/`, `canvas/pages.json`, `site/**`, `reports/content-verification.md`.

## J. Limitations and decisions

**Product decisions needed:**
1. **Struck-through €9.99.** The decision says it is a regular or reference price, not a previous selling price. A struck-through comparison price next to "launch price" is still usually read as a reduction, and EU/Austrian price-indication rules restrict reduction claims. I am not a lawyer; please have this checked. The options are:
   - keep it (current);
   - show "Regular price €9.99" without strikethrough;
   - hide the reference price until launch.
2. **German price format.** The site shows €6,99. Austrian convention is € 6,99. It is kept as it is unless you decide otherwise.
3. **Approval of new UI copy (EN/DE).**
   - Used on the real site: "Regular price: / Regulärer Preis:".
   - Used only by fixture states: "Temporarily unavailable / Vorübergehend nicht verfügbar", "Free preview / Gratis-Vorschau", "First stop free / Erste Station gratis", the route heading variants, "Detour: / Abstecher:", "[varies by tour] / [je nach Tour]", and "Get the app" on a tour without a preview.
4. **Policies to confirm:**
   - temporarily unavailable keeps its page and card;
   - an archived URL returns 404 with no automatic redirect;
   - coming-soon tours stay out of search (unchanged behaviour).

**Remaining provisional information:** every row in `content-verification.md`.

**Remaining manual duplication:** the editorial texts listed in D.

**Localization limitations:**
- Static template text still uses the exact-string `de.json` map, and there is no automatic check for a missing static translation. Records and `ui.json` strings are validated.
- Plurals are one/other only, and number words cover 0–20.
- The German fixture texts are placeholders.

**App integration:** not built. I did not inspect the app repository (`lekiq/HermitTour`) because I had no answer on access, so no compatibility is claimed. The IDs are website IDs pending verification. The expected shared and website-only fields are listed in CONTENT.md §11.

**Deferred work (not defects):**
- the "Under €10" filter is EUR-only, and other filters stay as they are (Task 07);
- there is no related-tours component on the site, so there is nothing to generate yet;
- the 500-tour stress test (Task 14);
- the Stories page editorial architecture (Task 10).

**Implementation defects found:** none open. Fixed during the task:
- the count of temporarily unavailable tours (fixtures);
- the overflow of the fixture banner;
- a stray `</a>` on the Stories page (an existing defect).

**Could not verify:** the Cloudflare Workers deployment separately (the GitHub Pages preview was verified), and the app schema.

## K. Review and rollback

| Item | Value |
|---|---|
| New architecture preview | `/preview/` · https://ristohajdukovic.github.io/HermitGuide-website/preview/ |
| Fixture environment | `/preview/fixtures/` · https://ristohajdukovic.github.io/HermitGuide-website/preview/fixtures/ |
| Component showcase | `/design-system/` and `/preview/design-system/` |
| Commits | `0411518` (Task 03 review state), plus this report's commit |
| Rollback reference | `6834b00` |
| Default website | unchanged: byte-identical to the approved build; published `/tours/imperial-vienna/` still shows "3 detours" and "Previous price" |
| Claude Design canvas | unchanged (version `1796253812-724c`) |
| Promotion | not done; waiting for approval |
