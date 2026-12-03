# Task 03.1 — Content architecture refinement and promotion: report

**Status: promoted.** The default site is now generated from `src/content` + `src/templates`. Rollback reference: `6834b00`.
"Local" = built on this machine and tested on a local server; "published" = checked on GitHub Pages after the push.

## 1. Schema changes and example records

| Area | Change |
|---|---|
| Route entries | Every entry has a stable `id`. Stop roles are set per tour (`core`, `flexible`, `micro`), not on the landmark. `navigation` entries are kept but never rendered. |
| Branches | `route.branches[]` has `id`, `kind` (`detour` or `alternative`), `leaves`/`rejoins` (core stop entry ids), `entries`, `title`, `extra_metres` and `extra_minutes` (both with verification states). The same story may appear in several branches. |
| Derived counts | Core, flexible, micro and optional stops; unique stories vs story occurrences; detours vs alternatives. The shown count is core + flexible stops. |
| Durations | Each mode has `experience_minutes` and `audio` (`{"status": …, "minutes": …}`), kept apart. Audio length is never shown as walking time. |
| Q&A | `qa: {"status", "available": true/false}` per tour. |
| App id | `app_product_id: {"status", "value"}`, independent of the website id. Imperial Vienna: `unknown`. |
| Verification states | `confirmed` · `provisional` (website value) · `proposed` (app handoff, never shown) · `planned` · `unannounced` / `unknown`. A shown field can also carry a `proposed` value. |
| Features | `features: [{"id", "status"}]`. A feature with unmet requirements is not shown. |
| Destination pages | A page exists when the destination has `page` copy, regardless of its tours. |
| Redirects | `redirect_to` is allowed on archived tours only, and must point to an existing page. The build writes a 301 per language. The default for archived tours is 404. |
| Reference price / promotion | `"display": false` hides the struck-through price and the promotion label; the data and the rendering code remain. |
| Derived text | Start and end sentences, preview stop names and How-it-works samples now come from route, stop and story records (stop `location`, `access`, `name_in_sentence`). |

Example records:
- Fixture: `fixtures/content/tours/harbour-lights.json` has a core route, two detours (one out-and-back), one alternative, a story shared by three branches, a flexible and a micro stop, audio durations as confirmed / proposed / unknown, and a proposed app id.
- Documentation: CONTENT.md §12 contains a complete copyable example (destination, stops, story, tour with detour). I rendered it to check the stated output.

## 2. Product-verification status corrections (Imperial Vienna)

Changed from `confirmed` to `provisional`, with **no visible change**:

| Field | Website value (from the record) |
|---|---|
| narration languages | English, German |
| preview | First 2 stops free |
| Q&A | available |
| features | stops-stories, pace, detours, offline |
| route | Opera → Heldenplatz, 12 core stops, 8 stories |
| commercial | €6.99; €9.99 regular, hidden; launch promotion, hidden; 2 phones |
| durations | 90 / 120 / 150 min experience; audio unknown |

Other fields:
- `app_product_id` and audio lengths: `unknown`.
- Stop coordinates: `unknown`. Never invented.

**I did not see the proposed Vienna app handoff itself.** No handoff value was entered; the model is ready for `proposed` values.

`reports/content-verification.md` is generated from the records and contains no hand-copied values:
- 11 Imperial Vienna rows;
- 5 coming-soon tours;
- the state of each site-wide claim.

## 3. Mixed catalogue and independent destination tests

`tools/content/tests/test_catalogue_states.py`: **48/48 passed**.

**A. Mixed catalogue**
- Purchase sizes of 1, 2 and 3 phones.
- Previews of 0, 1, 2 and 3 free stops.
- Tours with and without Q&A, and with and without detours.
- Home, About, How, Get the app, Terms and Help switch to the truthful "some" wording in EN and DE.
- No "on every tour" claim remains, and no unresolved token.

**B. Every tour with ≥2 phones but different counts:** "at least 2 phones" wording.

**C. No available tours:** every claim uses its "none" text. The board has no "explore now" entry, search says no city is available yet, and the tour page has no purchase action.

**D. All tours coming soon:** no tour pages; the Vienna page remains and shows the 6 upcoming tours.

**E. Destination pages:**
- with available tours;
- with upcoming tours only;
- with temporarily unavailable tours only (no purchase action);
- editorial destination with no tours: page, no tours section, card linked;
- after archiving its last tour: page kept;
- without page copy: directory entry only.

The fixture catalogue now also contains Greywater, Lantern Bay and Oldmere pages.

## 4. Remaining manual product-data duplication

Now derived:
- start and end sentences (tour page, Help, Vienna plan);
- the "…the State Opera and the Secession" FAQ;
- How-it-works sample names and aria labels.

Remaining editorial exceptions, documented in CONTENT.md §11:

| Text | Why it stays editorial |
|---|---|
| "from the State Opera to Heldenplatz" in summary, description and SEO | German case agreement |
| "A walk from the (State) Opera to the Hofburg" (2 FAQs) | names an area, not a stop |
| narration transcript | recorded words |
| Home/Help meta "Start in Vienna" | SEO copy |
| Cities lead, Help heading "Walking tours in Vienna" | editorial |
| Press "from Vienna" | company fact |
| Q&A marketing copy | covered by an `editorial_claims` build warning when Q&A stops being universal |

## 5. Localization corrections

| Item | Result |
|---|---|
| German currency | **6,99 €** (non-breaking space), "Unter 10 €". EN unchanged (€6.99). JPY, CZK and CHF per locale. |
| Approved terms | "Kostenlose Vorschau", "Erste Station kostenlos" and "App herunterladen" are in use. "Kostenlos testen" is defined (`tour.cta.try_free`) but no current page uses it. The plural "Erste 2 Stationen gratis" is unchanged; see §12. |
| Large counts | Number words go up to 20; digits after that. `test_counts.py`: **194/194** checks across 0, 1, 2, 20, 21, 100 and 500 in EN and DE, plus formats. |
| Plural rules | `plural_rule` per locale, with rule functions in `fmt.py` (`one_other`; `one_few_other` as a worked example). Documented in CONTENT.md §8. |
| Untranslated static text | `npm run i18n:report`: **0** untranslated strings. 28 known same-in-German words are excluded. One defect was fixed: the DE Help heading "On the walk" was still English and is now "Unterwegs". |

## 6. Previously omitted QA checks

| Check | Result |
|---|---|
| qa2 harness | A `/de/…` path is now normalised instead of being requested as `/de/de/…`. The 5 German pages previously lost (75 requests) are included. |
| Layout sweep, preview before promotion | 646 checks, 0 findings, at 15 viewports including 719/720/721 and 959/960, in default, menu and filter states, EN + DE. |
| Targeted visual checks (`visual_targets.py`), catalogue and tour page | 240 comparisons: 2 pages × EN/DE × default/one-font × 1440/768/390 × 10 aspects. **No difference** in main alignment, heading hierarchy (except the removed "3 detours" item), product metadata, route rendering or filter layout. 88 differences, all caused by the hidden reference price (price text, card height −32 px, CTA position), the "3 detours" removal and the C4/C9 filter labels. |
| Same check, Home and Vienna (also skipped by the style diff) | 240 comparisons, 48 differences, all caused by the hidden reference price. |
| Screenshots | Before/after sheets for tours, tour page (EN/DE) and Vienna at 1440/768/390 (sent with this report). |

## 7. Full regression results

| Suite | Checks | Passed | Failed |
|---|---|---|---|
| Content validation (real / fixture) | 2 | 2 (fixture: 1 expected Q&A warning) | 0 |
| Invalid records (`test_validation.py`) | 47 | 47 | 0 |
| Workflow (`test_workflow.py`) | 39 | 39 | 0 |
| Mutations of the real catalogue | 12 | 12 | 0 |
| Catalogue states / destinations | 48 | 48 | 0 |
| Counts and formats | 194 | 194 | 0 |
| Determinism (generator twice) | 17 files | identical | 0 |
| Fixture isolation (built site) | 14 | 14 | 0 |
| Promoted site vs reviewed preview (all HTML, JS, CSS) | 72 files | identical apart from `/preview` paths and noindex | 0 |
| Smoke `tools/test_site.py`, promoted site | 244 | 244 | 0 |
| Catalogue behaviour, approved vs promoted | 50 | 44 identical | 6 intended (C4 English filter, C9 "German", DE "Unter 10 €") |
| Catalogue behaviour, fixtures | full run | no page errors | 0 |
| Computed-style diff (EN, DE × 3 widths) | all pages | only intended differences (story links C6, shorter Help FAQ answer, "Unterwegs") plus animation-timing noise | 0 unexpected |
| Layout sweep, promoted site | 646 | 646 | 0 |
| Layout sweep, fixtures | 432 | 432 | 0 |
| Label wrapping, approved vs promoted | 3,168 | 3,168 | 0 worse |
| Accessibility | 212 contrast, 1,380 focus stops | all | 0 |
| Fonts/navigation, root + Pages subfolder (site / fixtures) | 40 / 40 | 80 | 0 |
| Showcase `/design-system/` | 21 sections, 49 examples | no errors | 0 |

**Visible differences from the approved site:**
- The struck-through €9.99 and "launch price" are hidden (Task 03.1 decision).
- German price format: 6,99 €.
- "3 detours" removed (C5).
- "A loop" changed to "A walk" (C2).
- The Help price answer no longer says "at launch instead of €9.99".
- English filter shows 1 tour instead of 1 + 5 (C4); its label is "German" (C9).
- Two story cards now link (C6).
- DE "Unterwegs" (was English).
- Bratislava listed before Budapest in search.

## 8. CONTENT.md

Rewritten for the promoted layout. It covers:
- route and duration models;
- feature availability;
- verification states;
- independent destination pages;
- mixed-catalogue claims;
- currency formatting;
- large counts and plural rules;
- editorial exceptions;
- a complete example.

DESIGN.md §10 now describes the template and renderer workflow; README covers sources, commands and rollback.

## 9. Content-verification report

`reports/content-verification.md` is regenerated on every `npm run content:report`.

## 10. Promotion

| Item | Value |
|---|---|
| Sources | `next/content` → `src/content`, `next/templates` → `src/templates`, translations → `src/i18n/`; `next/` removed |
| Build | `npm run build` now generates `src/canvas` from the records first, then runs the unchanged pipeline |
| Review sources retired | the old `/preview/` pages removed. `/preview/fixtures/` stays, built separately, noindex, kept out of the real site |
| Published | https://ristohajdukovic.github.io/HermitGuide-website/ (hermitguide.com does not resolve yet) |
| Rollback | `6834b00` |

## 11. Canvas synchronisation

Before the sync, the 16 canvas pages matched the approved commit `6834b00` byte for byte. I published the 16 generated pages to `project/PM-*.dc.html`; the new version is `1796311110-77bb`. Drift check after the sync:
- **16/16** served sha256 hashes equal the generated files;
- `npm run canvas:check -- --canvas src/canvas`: 0 drifted, 0 missing, 0 extra.

Canvas-only boards I did not touch: `Main`, `City-Vienna`, `Tour-Imperial-Vienna`, `Design-System`, `PM-Home-Mobile`, `PM-Home-Tablet`. They are not website sources.

## 12. Remaining limitations and decisions

1. **German wording mix.** One stop reads "Erste Station kostenlos" while two or more read "Erste 2 Stationen gratis" (the approved plural, unchanged). Should the plural become "Erste 2 Stationen kostenlos"?
2. **New EN/DE wording for mixed catalogues** (the "all", "some" and "none" claim texts) appears only when the catalogue changes and needs copy approval. The real site currently uses the unchanged "uniform" texts.
3. **Proposed handoff values.** None entered, because I did not receive the handoff. The model is ready.
4. **Not shown on the website.** The route list does not show micro-stops, alternatives or navigation (no route redesign). The verification report covers them.
5. **Deferred.** Duration filter "any mode" and the EUR-only price filter (Task 07); coming-soon tours in search (Task 07); full localization (Task 11).
6. **Not verified.** The Cloudflare deployment separately (it serves the same committed `site/`), and app compatibility, because `lekiq/HermitTour` was not accessed, as instructed.
