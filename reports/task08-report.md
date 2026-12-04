# Task 08: Destination directory and scalable destination pages (review preview)

**Where:** `/preview/cities/`, `/preview/cities/vienna/` (EN, DE); fictional: `/preview/fixtures/cities/…`.
**Not changed:** the default website (`site/` outside `/preview/` byte-identical to a build of `e89e9ab`), `src/`, the canvas (version `1796400168-b063`). Tour pages, prices, routes, durations, features and narration languages unchanged.

## A. Audit (baseline `e89e9ab`; screenshots `reports/task08/before/`, data `audit-baseline.json`)

| # | Finding | Confirmed on the rendered pages |
|---|---|---|
| 1 | Vienna-specific directory lead | “Vienna is our first city. More of Central Europe is on the way.” |
| 2 | City list in directory metadata | description names Prague, Bratislava, Budapest, Ljubljana, Zagreb, Kraków; the **fixture** directory showed the same real-city description; title “Cities —” |
| 3 | No directory search, no country grouping | 8 fixture destinations in 3 countries in one undivided grid |
| 4 | Board duplicates the cards | “VIENNA · EXPLORE NOW · coming soon: Prague … Kraków” directly above the same 7 cards |
| 5 | Ambiguous counts | “0 TOURS” on Lantern Bay (editorial) and Greywater (paused tour); “1 TOUR · 5 COMING” |
| 6 | Ambiguous “See all tours” | hero “See all tours” → `#tours`; a second “See all tours” → the whole catalogue, not Vienna |
| 7 | Upcoming tours missing from the city page | “One tour today, five more on the way.” but the five were not shown |
| 8 | Tour facts as destination facts | “Plan your walk · Good to know”: Imperial Vienna's start, end, durations and tickets with no tour named |
| 9 | No related destinations; store-badge band with placeholder links (`#app-store`) | yes |
| 10 | Metadata | every destination page claims “audio walking tours in X”, also upcoming-only and tourless ones |

## B. Directory

Hero → search → “All destinations” + live count + availability choices → country groups (when useful) → cards. Search filters the directory itself (names in every language, local names, countries, codes, `search_keywords` aliases; accent/case/space-insensitive; `HG_TEXT`). URL `?q=` (replaceState) and `?availability=available|coming-soon` (history entry); other parameters kept; clear button, Escape, empty state with recovery; works without JavaScript as plain links. Board **removed from the directory** (finding 4: it only repeated the cards; the directory's job is finding a place); homepage board unchanged. Rules: CONTENT.md §18.1–18.2.

## C. Destination page

One template, sections in this order, each only with content: hero → tours (available / temporarily unavailable / coming soon) → explore by interest → stories → local information → plan your visit (destination-wide; none yet) / plan your walk (named tour) → FAQ → related destinations → final action. Rules: CONTENT.md §18.3.

| Page | Sections rendered |
|---|---|
| Vienna (real) | tours (1 + 5 upcoming), stories (editorial 6), local, plan-tour (Imperial Vienna), FAQ, final |
| Port Aster (fixture, 4 + 2) | tours, interests (5 themes), stories, plan-tour, FAQ, related (3), final |
| Oldmere (upcoming only) | tours (coming soon), stories, related, final “Oldmere is on the way.” |
| Greywater (paused only) | tours (temporarily unavailable), related, final |
| Lantern Bay (editorial) | related, final “No tours in Lantern Bay yet.” |

## D. Copy (EN / DE)

| Place | EN | DE |
|---|---|---|
| Directory lead | Discover destinations through their stories, streets and hidden details. | Entdecke Reiseziele über ihre Geschichten, Straßen und verborgenen Details. |
| Directory title | Destinations — Hermit Guide audio walking tours | Reiseziele — Hermit Guide Audio-Stadtspaziergänge |
| Directory description | Find self-guided audio walking tours by destination: places to explore now and destinations on the way. | Finde selbstgeführte Audio-Stadtspaziergänge nach Reiseziel: … |
| Search | Search destinations · Destination or country | Reiseziele durchsuchen · Reiseziel oder Land |
| Choices | All destinations · Available now · Coming soon | Alle Reiseziele · Jetzt verfügbar · Demnächst |
| Card counts | 1 tour available · 5 tours coming soon · 1 tour temporarily unavailable · No tours yet | 1 Tour verfügbar · 5 Touren folgen demnächst · … · Noch keine Touren |
| Hero actions | Explore tours in Vienna · Browse all tours in Vienna | Touren in Wien entdecken · Alle Touren in Wien ansehen |
| Plan section | Before you walk Imperial Vienna — These details apply to this tour only. | Vor deinem Spaziergang: Imperial Vienna — Diese Angaben gelten nur für diese Tour. |
| Final | Ready to walk Vienna? · X is on the way. · Tours in X are paused for now. · No tours in X yet. | Bereit für Wien? · X ist in Vorbereitung. · … |

“Destinations / Reiseziele” in all functional directory labels (title, list heading, filter, breadcrumbs).

## E. Links

| Link | Target | Verified |
|---|---|---|
| Browse all tours in Vienna | `/tours/?city=vienna` (6 tours) | browser |
| Port Aster themes (5) | `/tours/?city=port-aster&theme={id}` | catalogue total = theme count for all 5 |
| More than 6 tours in a section | “Browse all N tours in X” → `/tours/?city={slug}` | 20-tour variant |
| Card without a page, with tours | `/tours/?city={slug}` | 20-destination variant |
| Related | same country first, then destinations with tours available now; max 3; never itself | Port Aster: Elmbridge, Oldmere, Lantern Bay |

Built with the Task 07 URL contract (stable ids) and the localized route builder; Pages prefix kept.

## F. Destination vs tour content

| Content | Decision |
|---|---|
| Imperial Vienna start, end, durations, tickets (`plan_tour`) | Kept, but scoped: heading “Before you walk Imperial Vienna”, “These details apply to this tour only.”, link to the tour; the start point appears once on the page |
| Destination-wide “Good to know” | New optional `page.plan` rows; Vienna has none, so hidden (nothing invented) |
| Vienna local tips (fountains, wine, coffee house, Einspänner, Naschmarkt, tram 71) | Destination-wide; unchanged |
| Vienna FAQ 1 “Is there a free audio guide for Vienna?” and 2 “best self-guided walk for a first visit” | Unchanged; answers name Imperial Vienna and derive its preview and stop count from the records. **Needs product-owner review**: they answer destination questions with one tour |
| Vienna FAQ 3–4 (mobile data, audio vs guided tour) | Product-general; unchanged |
| Tips with figures (1,800 fountains, 700 ha, 400 sellers, Saturday 6:30, tram 71) | Not re-verified (no research in this task); flag for editorial check |

## G. Fixtures and scalability (`test_task08.py`, isolated copies of the fixtures)

| Case | Result |
|---|---|
| 1 destination | one card, no grouping, no availability choices |
| 8 mixed (fixtures) | all five states derived correctly; 3 country groups |
| 20 destinations, 6 countries | 20 cards, 6 groups, editorial order inside groups; German headings and names |
| One destination with 20 tours, 5 themes | 6 cards per section, accurate section counts, “Browse all 20 tours”; theme counts = tours with that theme |
| One available tour | stronger tour card (Vienna) |
| Upcoming only / paused only / editorial | Oldmere / Greywater / Lantern Bay as in C; no purchase actions |
| No optional stories, FAQ, local, plan | sections absent, no empty headings |
| Long names | “Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans” whole |
| Archiving a destination's last tour | page stays, state editorial, “No tours yet”, no catalogue links, catalogue no longer lists it |
| Missing card or stamp artwork | not testable: the content model requires both (a card without art is supported by the renderer) |

Adding destinations and tours needed record changes only. Fixtures stay under `/preview/fixtures/` (isolation suite 14/14).

## H. Screenshots

`reports/task08/before/` and `after/`: directory EN/DE, Vienna EN/DE, fixture directory, Kiyora, Oldmere, Lantern Bay at 1440, 768 and 390 px (full pages, scaled).

## I. Tests (all run here; Chromium only)

| Suite | Result |
|---|---|
| `test_task08.py` | 54/54 |
| Content suites (`run_all.py`, now incl. Task 08) | 15/15 (workflow 39/39, states 48/48 after adapting 6 markup checks to the new template) |
| Site smoke (`npm test`, default site) | 0 failures |
| Destination browser QA (`qa8.json`) | 44/44 |
| Catalogue browser QA (Task 07) | 61/61 |
| Layout 320–2560 px, 844×390, EN/DE, default and one-font (8 pages × 10 sizes) | 80/80, no overflow, targets ≥44px |
| Contrast (`contrast8.json`) | 235 samples, 0 below AA |
| Default site rebuilt with the changed tools vs `e89e9ab` build | identical |

Not run: Safari/iOS, Firefox, real devices, screen readers.

## J. Files

`next/` (content copy with `ui.json` strings and `site.json → destination`, templates `PM-Cities` and `destination`, `css/site.css`, `components/destinations/directory.js`), `tools/content/render.py` (destinations v2; Task 07 card gains an unbound variant), `tools/build_showcase.py`, `tools/canvas_assets.py` (directory script marker), tests (`test_task08.py`; workflow and states adapted), `CONTENT.md` §18, `DESIGN.md` §20, this report.

## K. Limitations and decisions for approval

1. Remove the directory board (recommended, see B)?
2. Interest section threshold: 3 tours available now and 2 themes (Vienna does not qualify today).
3. Automatic related rule (same country, then destinations with tours available now); no geographic proximity claimed.
4. Vienna FAQ 1–2 and the local-tip figures need editorial review (F).
5. Destination pages no longer carry the store-badge band; the footer's download block remains.
6. Chromium only; card/stamp artwork cannot be missing under the current content model.

## L. Review

| | |
|---|---|
| Preview | https://ristohajdukovic.github.io/HermitGuide-website/preview/cities/ |
| Commit | `2efd123`; GitHub Pages run 47380856557 succeeded |
| Rollback | `e89e9ab` (approved Task 07.1) |
| Default website and canvas | unchanged |
| Review asset versions | `reports/task08/canvas-assets-review.txt`: stylesheet PENDING upload at promotion (review copy `b62ab922…`, uploaded `e74401ee…`); inline scripts current incl. `directory.js` (2 pages) |

## Deployed preview check (Chrome, `2efd123`)

| Page | Result |
|---|---|
| `/preview/cities/` | title “Destinations — …”, new lead, 7 cards, no board; search “Wien” → Vienna |
| `/preview/de/cities/` | “Reiseziele — Hermit Guide Audio-Stadtspaziergänge”, “7 Reiseziele” |
| `/preview/cities/vienna/` | “Austria · 1 tour available · 5 tours coming soon”; “Explore tours in Vienna” (#tours), “Browse all tours in Vienna” (`/HermitGuide-website/preview/tours/?city=vienna`); sections tours, stories, local, plan-tour, faq, next-step |
| `/cities/` (default) | unchanged (board, Task 05 cards) |
