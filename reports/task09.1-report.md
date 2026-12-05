# Task 09.1: tour page final refinement: report

**Status:** promoted. The reviewed implementation now lives in `src/`; `next/` is retired. The default site is rebuilt. The canvas stylesheet and its 16 generated pages are republished and verified against what the canvas serves.
**Rollback:** `f31324e` (also `51a39d8` = Task 09 review, `5ca2dfd` = Task 09.1 review).
**Browser coverage:** Chromium only (Playwright). Safari/iOS, Firefox, real devices and screen readers were not tested.

## 1. Final section hierarchy

| # | Section | Purpose (no other section repeats it) | Shown when |
|---|---|---|---|
| 1 | Breadcrumb + "Explore Vienna" | way back | always |
| 2 | Hero: kicker, title, subtitle, description, 4 facts · purchase ticket | at a glance (time, stops, distance, languages) · price, what one purchase covers, preview, action | always |
| 3 | Highlights | authored highlights only | record has `highlights` (Imperial Vienna: hidden) |
| 4 | How the audio tour works | device-voice illustration, or a sample labelled by kind | demo or sample exists |
| 5–7 | The route: heading, start/finish, route facts, modes table, map, itinerary | shape of the walk | route known |
| 8 | Optional routes | detours / alternative ways | confirmed or provisional detours (Imperial Vienna: hidden) |
| 9 | In the app for this tour | capabilities no other section states | e.g. "Listen offline" |
| 10 | Before you go | start, getting there, finish, tickets, accessibility | route known |
| 11 | Questions about this tour | purchase uncertainties not answered elsewhere, plus authored questions | any apply |
| 12 | Related tours | other tours on sale | any (Imperial Vienna: hidden) |
| 13 | Final action | the action again | always |

Removed repetition:
- Route facts no longer repeat the hero distance or the heading's stop count.
- Feature cards no longer repeat stops/stories (shown in the route), pace (modes) or detours (optional routes).
- The practical section has no derived "Internet" row (the offline feature says it).
- The FAQ no longer repeats start and finish, languages, time or the mode table.
- The "Stops in walking order" note is gone (the legend covers it).

## 2. Page heights (same viewports as Task 09)

Full-page `scrollHeight`, in px. Source: `reports/task09.1/heights.json`.

| Page | Viewport | Approved (f31324e) | Task 09 | Task 09.1 | Change vs Task 09 |
|---|---|---|---|---|---|
| Imperial Vienna EN | desktop 1440 | 4,075 | 6,377 | **5,642** | −11.5% |
| | tablet 834 | 5,398 | 7,936 | **6,386** | −19.5% |
| | phone 390 | 6,126 | 9,018 | **7,058** | **−21.7%** |
| Imperial Vienna DE | phone 390 | 6,293 | 9,207 | 7,235 | −21.4% |
| Harbour Lights (fixture) | phone 390 | 5,535 | 12,802 | 11,633 | −9.1% |
| 30-stop fixture | phone 390 | – | 13,192 | 9,788 | −25.8% |
| Handoff demo | phone 390 | – | 7,485 | 6,610 | −11.7% |

No typography was shrunk and no purchase conditions were hidden.

- **Imperial Vienna:** the largest saving is the itinerary overview (12 stops → stops 1–3, a summary row, stop 12). Next are features (3 cards → 1) and the FAQ (8 + 1 → 3 + 1).
- **Harbour Lights:** its 7 stops stay fully visible, so it shrinks less.

## 3. Final FAQ selection

Generation is unchanged: every candidate is still built from the record (`tp_faq_candidates`). The page shows those that no other section answers, in `site.tour_page.faq_order`, at most `faq_max` (6).

| Candidate | Shown when | Imperial Vienna |
|---|---|---|
| buy (price, what it includes, phones, in one answer) | tour can be bought | ✓ "The whole tour for €6.99: 12 stops and 8 walking stories. One purchase covers 2 phones." |
| try | preview status shown, not free | ✓ |
| tickets | `practical.tickets` | ✓ |
| detours | detours shown | – (Harbour Lights ✓) |
| time | no hero time (never today) | – |
| start / end | no practical section (never today) | – |
| languages | not shown in the hero | – |
| data | offline feature not shown | – |

Questions per tour:

| Tour | Questions |
|---|---|
| Imperial Vienna | 4: 3 generated + "Can I walk it in the evening?" |
| Harbour Lights | 4 |
| Elm Avenue, Merchants & Mints | 2 |
| Paused tour | section hidden |

## 4. Accessibility claims

| Where | Before | Now (EN / DE) |
|---|---|---|
| Help, "Is the route step-free?" | "Turn on the step-free option in the app…" | **"Are the routes step-free?"** "Accessibility information varies by tour. Check the practical information on the individual tour page. Where step-free access has not been verified, we cannot guarantee it." / "Die Angaben zur Barrierefreiheit unterscheiden sich von Tour zu Tour. Sieh dir die praktischen Informationen auf der jeweiligen Tourseite an. Wo ein stufenloser Zugang nicht geprüft ist, können wir ihn nicht garantieren." |
| Tour record FAQ (not on the page) | "Yes. Turn it on in the app…" | same general answer |
| Evening (tour page, Help) | "Yes. All twelve stops are outdoors…" | "All twelve stops are outdoors, in public squares and streets. We haven't checked the route after dark, so we can't promise how lighting, crowds or access differ in the evening." (DE equivalent) |
| Help, "best time" (Vienna destination page) | "…so the walk also works in the evening." | "…The stops are outdoors, but we haven't checked the route after dark." |
| Tour page, practical section | – | unchanged: "We don't have verified accessibility information for this route yet." |

Nothing says that Imperial Vienna is inaccessible, and nothing is marked as confirmed. Tests check that no page states a step-free route, and that the Help, tour and destination pages agree.

## 5. Compact and expanded itinerary

Screens in `reports/task09.1/screens/`:
- `before_*_route` / `after_*_route`: 12 stops, overview
- `after_*_route-expanded`
- `after_desktop_30stops-overview` / `-expanded`
- `after_desktop_5stops`
- `after_desktop_handoff-route`
- `cmp_mobile_route` (before | after)

| Tour | Initial view |
|---|---|
| 5 stops | whole list, no button |
| 12 stops | 01–03, "8 more stops and 8 walking stories", 12, "Show complete itinerary (12 stops)" |
| 30 stops | 01–03, "26 more stops, 7 walking stories and 2 brief stops", 30 |

Behaviour:
- The start/finish line, the stop count (heading and hero) and route facts (optional stops, detours) stay visible in both states.
- One `<ol>` in the DOM.
- `aria-expanded` and `aria-controls` on the button.
- The expanded state survives Back (`history.state`).
- `#stop-NN` / `#story-NN-NN` in the URL, or a same-page link to one, opens the list and scrolls to the entry.
- Without JavaScript, the whole list shows and there is no button. The overview CSS applies only under `html.tp-js`, which the script sets. All existing anchors are kept.

## 6. Count definitions and results

Definitions are in CONTENT.md §19.5: advertised stops, brief stops included / excluded (`route.micro_in_count`), optional stops, possible stops, unique editorial stories, unique recordings and occurrences.

| Check (all executed) | Result |
|---|---|
| Handoff | "9" stops, "Includes 1 brief stop" (Demel numbered 06), "3 optional stops", "12 possible stops in total", "25 walking-story recordings, heard at 27 points on the route", never "walking stories", heading "Explore the route" |
| Handoff stop order | State Opera, Albertina, Imperial Crypt at Neuer Markt, St. Stephen's Cathedral, Plague Column on the Graben, Demel on the Kohlmarkt (brief), Michaelerplatz, In der Burg, Heldenplatz. Taken from the 09.1 brief; the original handoff was not available to reconcile. |
| Harbour Lights | 7 stops (flexible stop no longer also counted as optional); "plus 1 brief stop, not counted"; 2 optional stops; 2 walking stories (one is told twice) |
| Same tour with `micro_in_count` | 8 stops, numbered brief stop, "Includes 1 brief stop" |
| Validation | declared core stops below the list rejected; brief-stop mismatch rejected; `total ≠ core + optional (+ uncounted brief)` rejected; occurrences < recordings rejected |
| Heading from story positions | Imperial Vienna 8/11 gaps → "most"; Harbour Lights 2/6 → "along the way" |

## 7. Audio presentation

| Kind | Heading · pill · lead |
|---|---|
| Device voice (Imperial Vienna) | "How the audio tour works" · "Device-voice demonstration · not the finished narration" · "An illustration of how the audio tour works, using your device's voice. This is not the finished narration." |
| Recorded (mutation test) | "Hear a sample" · "Recorded narration from this tour". No duration or transcript shown when the record has none; elapsed time only. |
| Representative (mutation test) | "Representative recording, not from this tour" |
| Test (30-stop fixture) | "Audio player test" · "Technical test audio · not narration". `kind: test` is rejected in production content. |
| In-app preview | "The real free preview is in the app: the first 2 stops of this tour." |

The shared demo player, its sentence progress and its fallback are unchanged. No recordings were imported or made.

## 8. Phone conversion bar (Chromium, executed)

| Check | Result |
|---|---|
| Hidden (inert, aria-hidden) while the ticket is visible; shown after it leaves | ✓ EN/DE |
| Price and action same as the ticket (same render functions; no separate data) | ✓ |
| Hidden at the final action, over the footer, while the menu is open | ✓ |
| Focus inside the bar when it hides → moves to the visible final action | ✓ |
| Focused content never under the bar (scroll padding) | ✓ |
| Safe-area padding rule; ≤ 90 px; landscape 844×390, 667×375, 568×320 ≤ 25% of the height | ✓ |
| German label fits at 390 px; sub-line hidden ≤ 380 px | ✓ |
| Display none at 981 px, shown at 980 px | ✓ |
| Reduced motion: no transition | ✓ |
| Paused and unpriced tours: no bar, no action | ✓ |

Screens: `cmp_mobile_bar.jpg`, `after_mobile_bar_de.jpg`.

## 9. Get-app context (executed)

| Check | Result |
|---|---|
| Ticket, bar and final action carry the same `?tour=imperial-vienna` | EN `/get-app/…`, DE `/de/get-app/…` |
| Get-app page names the tour and links back | EN and DE |
| Language switch keeps `?tour` | ✓ |
| `font=one` kept (session switch) | ✓ |
| Hostile, unknown, coming-soon, handoff or paused ids | nothing shown, no link |
| Fixture catalogue: a tour on sale links back inside `/preview/fixtures/` | ✓ |

## 10. Handoff and fixtures

- Imperial Vienna's record and its provisional values are unchanged: €6.99 / 6,99 €, no struck price.
- The handoff is a separate dataset (`demonstration`, `proposed_handoff`), rendering only its tour page, with every proposed value marked.

| Isolation check (built site) | Result |
|---|---|
| Production sitemap has no preview, fixture or handoff URL | ✓ |
| Default site has no handoff or fictional tour, test audio or demo coordinates (pages, search data, placements) | ✓ |
| Every `/preview/` page is noindex | ✓ |
| Vienna destination counts unaffected | ✓ |
| Handoff record or test audio in production content | validation error |

Fixture configurations from Task 09 still pass, plus the 09.1 mutations: `micro_in_count`, audio kinds, and the summary errors listed in §6.

## 11. Regression results (executed)

| Suite | Preview (before promotion) | Promoted site |
|---|---|---|
| Content suites `run_all.py` (16; Task 09 suite now 110 checks) | 16/16 | 16/16 |
| `npm test` | – | 0 failures |
| Tour page `qa91.py` (bar, itinerary 5/12/30, anchors, Back, no-JS, audio, FAQ keyboard, touch targets, 8 pages × 20 widths 320–2560 incl. breakpoint edges, landscape, reduced motion, one-font, language switch, get-app, console) | 71/71; 71/71 nested `/HermitGuide-website/preview` | 71/71; 71/71 nested `/HermitGuide-website` |
| Contrast, tour components | 535 samples expanded, 462 overview: 0 failures | 462: 0 failures |
| Catalogue `qa71` / `qa7` | 80/80, 61/61 | 80/80, 61/61 |
| Destinations `qa8` · widths `widths8` · breakpoints `widths8bp` · contrast | 64/64 · 80 · 96 · 237 samples, 0 bad | 64/64 · 80 · 237 samples, 0 bad |
| Homepage, walk, board, demo `qa6` | 217 passed, 0 failed before an interruption (I rebuilt the site under it) | **358/358** (`qa/qa6-promoted.json`) |
| Promoted build = reviewed preview | – | 94/94 files equal after normalizing `/preview/` and noindex |

Legacy tests adjusted, with intent kept:

| Test | Change |
|---|---|
| catalogue_states C, E · workflow (paused) | look for `data-tp-cta="` in markup, because the component script now names the selector |
| catalogue_states A ("detour lists it") | detours now appear as an optional-route card, not a feature card |
| task08 (start point on the tour page) | case-insensitive (the practical section capitalizes) |
| qa7 / qa71 | fixture counts 23 → 24 (Task 09 fixture) |

## 12. Files and documentation

| Path | Change |
|---|---|
| `src/content/` (from next/) | `ui.json` (+191 tour-page strings), `features.json` (gps, qa + icons), `site.json` (`tour_page`), `faqs/help.json`, `faqs/imperial-vienna.json` |
| `src/templates/tour.dc.html`, `pages/PM-GetApp.dc.html` | new tour template; get-app context; all templates link the new stylesheet blob |
| `src/css/site.css` | Task 09/09.1 blocks |
| `src/components/tour/tour-page.js` | bar, sample player, itinerary overview |
| `tools/content/tour_page.py`, `model.py`, `render.py`, `generate.py` | counts, FAQ policy, wording, audio kinds, validation |
| `tools/canvas-assets.json`, `canvas_assets.py` | new stylesheet upload; `HG_TP` marker |
| `fixtures/content`, `fixtures/handoff` | test audio `kind: test`; handoff stop order, `micro_in_count`, recordings |
| `tools/content/tests/*` | test_task09 (110), 3 legacy checks adjusted |
| `DESIGN.md` §21, `CONTENT.md` §19 (incl. §19.5 count definitions) | finalized rules |
| `next/` | retired |

## 13. Canvas

| Check | Result |
|---|---|
| Version | `1796461281-6e93` (was `1796405915-b637`), 16 generated pages republished |
| Stylesheet | `src/css/site.css` uploaded as `/_blob/5c520c4306000617c2b80eaa0c7f3d60` (sha256 `2b86434f…`), linked by all 32 pages (EN + DE) |
| Page hashes | served = local `src/canvas`: 16/16 |
| `canvas:check` | 16 pages, 0 drifted, 0 missing, 0 extra |
| `canvas:assets --served reports/task09.1/canvas-served.json` | 3 uploads served = uploaded = repository; inline `tour-page.js` (2 pages) and the other components current; 0 problems |
| Previous stylesheet | `/_blob/82b1bbab…` stays on the canvas for rollback |

## 14. Promotion

| | |
|---|---|
| Review commit | `5ca2dfd` |
| Promotion commit | `6388930`; GitHub Pages run 47502883395 succeeded |
| Published | https://ristohajdukovic.github.io/HermitGuide-website/tours/imperial-vienna/ · `/de/tours/imperial-vienna/` · `/get-app/?tour=imperial-vienna` · `/de/get-app/?tour=imperial-vienna` |
| Rollback | `f31324e` |

## 15. Remaining limitations

| # | Item |
|---|---|
| L1 | Chromium only; no screen-reader, Safari/iOS, Firefox or real-device testing; no full WCAG claim; no conversion data. |
| L2 | Imperial Vienna has no highlights, recordings or coordinates, so those sections stay hidden. The phone demo's own caption (shared, approved copy) still says the app plays recorded narration. |
| L3 | The handoff stop names come from the 09.1 brief's summary of the earlier handoff, which I couldn't reconcile with the original. German handoff text was not supplied. |
| L4 | Desktop height fell 11.5% (the two-column itinerary already used less height); the phone target was met. |
| L5 | The editorial register's 14 unverified Vienna claims (Task 08.1) are unchanged. |

## Deployed check (GitHub Pages, Chrome, after `6388930`)

| Check | Result |
|---|---|
| `/tours/imperial-vienna/` price · struck price | €6.99 · none |
| DE price | 6,99 € |
| Actions (ticket, final, bar) | all `/HermitGuide-website/get-app/?tour=imperial-vienna`; DE `/HermitGuide-website/de/get-app/?tour=imperial-vienna` |
| FAQ | What does one purchase include? / Can I try it first? / Do I need entrance tickets? / Can I walk it in the evening? (new answer, EN and DE) |
| Itinerary on load | stop-01, stop-02, stop-03, summary row, stop-12 · "Show complete itinerary (12 stops)" |
| Listen | "How the audio tour works" · "Device-voice demonstration · not the finished narration" |
| Features | Listen offline only |
| Help EN/DE | general accessibility answer; no step-free assurance; evening answer corrected |
| Get-app EN/DE | "You are getting the app for Imperial Vienna. / Back to Imperial Vienna" → `/tours/imperial-vienna/`; "Du holst dir die App für Kaiserliches Wien." → `/de/tours/imperial-vienna/` |
| Sitemap | no preview, handoff or fixture URL |
