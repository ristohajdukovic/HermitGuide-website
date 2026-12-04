# Task 08.1: Destination directory and city-page final refinement

**Status: promoted.** The reviewed Task 08 / 08.1 implementation lives in `src/`; `next/` is retired; the default site is rebuilt; the canvas pages and stylesheet are republished and verified against what the canvas serves. Rollback: `e89e9ab`.
Imperial Vienna unchanged: 90 / 120 / 150 min, €6.99 (EN) / 6,99 € (DE), no struck price or launch discount; tour feature, route, price and narration records untouched.

## 1. Hero and action hierarchy

| State | Primary | Secondary (only when its target has content) | Catalogue link |
|---|---|---|---|
| available | Explore tours → `#tours` | Discover X → `#local`, else `#stories` | “Browse all tours in X” (`/tours/?city=x`) in the tours section and the final action |
| soon | See upcoming tours → `#tours` | Discover X | tours section |
| paused | See the tours → `#tours` (outline) | Discover X | tours section |
| editorial | Discover X, or Browse all destinations | — | none (no tours) |

Vienna: “Explore tours” + “Discover Vienna” (EN), “Touren entdecken” + “Wien entdecken” (DE). Group overflow links keep the destination and the group's availability (`?city=x&availability=available|coming-soon|unavailable`). No purchase wording for upcoming or paused tours.

## 2. Destination vs tour content

| Before (Task 08 preview) | Now |
|---|---|
| “Before you walk Imperial Vienna”: start, end, duration modes, tickets on the Vienna page | Section removed. One pointer below the tours: “See the route and practical information for Imperial Vienna.” → `/tours/imperial-vienna/#route` (from `page.plan_tour`). The facts stay in the tour record and on the tour page |
| — | “Plan your visit” only from destination-wide `page.plan` rows; none exist, so hidden (nothing invented) |

Works with 0, 1 or 20 tours: at most one pointer, never one section per tour. Test: none of the tour's start, end, duration-mode or ticket strings appear on the Vienna page; the start point and durations still appear on the tour page.

## 3. Claims and FAQ (Vienna; EN and DE)

| Where | Before | Now |
|---|---|---|
| Hero lead (record) | … where they happened, **ask your guide anything**, and walk at your own pace. | … where they happened and walk at your own pace. / … dort, wo sie passiert sind, und geh in deinem eigenen Tempo. |
| Meta description (all available destinations) | … **a guide you can ask** … | Self-guided GPS audio walking tours in X: stories where they happened, at your own pace. |
| Final lead | … **start where you like**. | Pick a tour and download it in the app before you go. |
| FAQ 1 | Is there a **free audio guide** for Vienna? Yes. Imperial Vienna: First 2 stops free, … **with a few questions to the guide**. | Can I try a Vienna tour before buying it? Yes. {tour title}: {preview}, {preview stop names}. You unlock the rest of the tour by buying it in the app. |
| FAQ 2 | What's the **best** self-guided walk for a first visit? … covers the cathedral, the court and the coffee houses … | Which Vienna tour can I walk today? {tour title}, with {stops} stops: {tour summary} Tours marked “Coming soon” on this page are not available yet. |
| FAQ 3 | Not for the stories and the map … **Live questions need a connection.** | Download the tour on wifi before you go. What works without a connection depends on the tour: its page lists what it includes. |
| FAQ 4 | … **Hermit Guide also answers your questions.** | … Each tour page shows what else it includes, such as questions to the guide where a tour offers them. |

Every tour fact in the answers is a record token (`{tour:imperial-vienna.…}`); German texts changed the same way. Test: none of 12 EN/DE claim phrases (guide questions, free guide, best, start anywhere) remain on the Vienna pages, metadata included.

## 4. Artwork fallback and validation

| Case | Result |
|---|---|
| Complete artwork | own card art, no fallback |
| Card art missing | generic fallback on the card and on tours without their own art; hero keeps its stamp |
| Stamp art missing | hero uses the card art |
| No stamp record | hero renders, no empty “Issued” line |
| `{"status": "in_preparation"}` / `{"status": "none"}` for both | fallback on card, hero and related cards; no broken image (browser: 0 broken images) |
| Invalid path (`cards/missing-kiyora.svg`) | validation **error** naming `card_art` |
| Unknown state (`{"status": "maybe"}`) | validation **error** naming `stamp.art` |

Fallback `media/fallback/destination.svg`: 120×100 like every illustration; sun, postmark waves, hills in brand green and navy, dashed footpath, red flag; no landmark, no text, `aria-hidden`. It is inlined like the other illustrations, so no canvas upload is needed; no page-specific CSS. Screens: `screens/after/art_*`.

## 5. Availability states

| State | Rule | Directory choice |
|---|---|---|
| available | ≥1 tour available (also with upcoming / paused) | Available now |
| soon | none available, ≥1 coming soon | Coming soon |
| paused | only temporarily unavailable tours | Temporarily unavailable (new) |
| editorial | page, no listed tours | All only (never “coming soon”) |
| announced | published, no page, no tours | Coming soon |

Publication, page and announcement are separate (CONTENT.md §18.1). Choices appear only when at least two kinds exist (real site: All · Available now · Coming soon; fixtures: all four). A choice named in the URL but normally hidden (real `?availability=unavailable`) is applied and shown pressed, with “0 destinations”, a message naming the choice and the reset action.

## 6. Search and reset

Browser-verified: Wien / Vienna / VIENNA / “  wien  ” / Österreich / Osterreich → Vienna; Krakau / krakow / Polen → Kraków; praha (alias) → Prague; “saint aubrelle” → the long-named fixture; country “northmark” → its four destinations with the other groups hidden. “Clear search and filters” appears whenever a term or choice is active. Empty messages: “No destination matches “atlantis”.” · “No destination has only temporarily unavailable tours.” · “No destination matches “prague” with this availability.” Language switch, reload, Back/Forward, direct URLs and `font=one` keep the state.

## 7. Related destinations

Explicit `page.related` first (in order), then the same country, then destinations with tours available now; directory order within each; deduplicated; never the current one; published only; max 3; hidden when empty. Test: `["kiyora", "kiyora", "port-aster", "not-a-place", "oldmere"]` on Port Aster → Kiyora, Oldmere, Elmbridge; identical on regeneration. Vienna shows none (no other Austrian or available destination).

## 8. Editorial verification register

`src/content/editorial/verification.json` (14 claims, all **unverified**, no recorded source); printed in `reports/content-verification.md` (`npm run content:report`); every claim is checked to occur verbatim in its field.

| Field | Claim | Kind |
|---|---|---|
| tips[0] | reaches the city in about 36 hours, without a single pump | figure |
| tips[0] | around 1,800 drinking fountains are free to use | figure |
| tips[1] | No other city has more vineyards within its limits | superlative |
| tips[1] | about 700 hectares | figure |
| tips[1] | A branch hung above a wine tavern’s door means it is open | practical |
| tips[2] | … stay all afternoon on one cup. The water comes free. | practical |
| tips[2] | UNESCO calls it a place where “only the coffee is found on the bill” | quotation |
| tips[3] | first made so carriage drivers’ coffee stayed warm on the coach box | historical |
| tips[4] | Every Saturday from 6:30 | practical |
| tips[4] | around 400 sellers | figure |
| tips[5] | Tram 71 once carried coffins to the Central Cemetery | historical |
| tips[5] | Beethoven and Schubert were moved there in 1888 | historical |
| local.heading | Six things most visitors miss. | superlative |
| stories_heading | The Vienna most visitors walk past. | superlative |

No project evidence shows any of them to be wrong, so none was changed or suppressed.

## 9. Visual evidence

`reports/task08.1/screens/before/` (Task 08 preview) and `after/` (promoted): directory EN/DE, Vienna EN/DE, fixture directory, missing-artwork variant (directory, Kiyora hero) at 1440, 768 and 390 px.

## 10. Regression results (all run here; Chromium only)

| Suite | Reviewed preview | Promoted site |
|---|---|---|
| `test_task08.py` (incl. artwork, engine-checked theme and group counts, related, register) | 75/75 | 75/75 |
| Content suites (`run_all.py`) | 15/15 | 15/15 |
| Site smoke (`npm test`) | — | 0 failures |
| Destination browser QA | 64/64 | 64/64 |
| Catalogue browser QA (Task 07) | 61/61 | 61/61 |
| Homepage walk, board, audio player (Task 06 QA) | — | 358/358 |
| Layout 320–2560 px, 844×390, EN/DE, default/one-font (8 pages) | 80/80 | 80/80 |
| Breakpoint boundaries 480/481 … 1180/1181 | 96/96 | — |
| Contrast | 235 samples, 0 below AA | 235, 0 below AA |
| Promoted vs reviewed build | — | 93/93 files identical apart from paths and `noindex` |

Theme counts: every Port Aster theme count equals the catalogue engine's result for `?city=port-aster&theme=…`; group counts equal `?city=…&availability=…`; the city link equals the sum of the groups (fixtures and the 22-tour variant).

**Tests changed for the new markup (Task 08 and this task), coverage kept:**

| Test | Originally protected | Assertion now | Still verifies |
|---|---|---|---|
| workflow: destination card added with generated count | a new destination's card shows its generated count | `2 tours available` in the Task 08 card line (old form kept for the old card) | counts generated from records |
| workflow: destination page lists its tours | both new tours appear on the new page | two catalogue cards (several tours use the grid) + “Two tours today.” | every tour listed, lead count |
| states C: Vienna counts only upcoming tours, keeps the paused tour | paused tour still shown, lead counts upcoming only | `dt-paused` group present + “Five tours on the way.” | paused tours remain visible |
| states E: paused-only destination | page exists, paused card without purchase action | `dt-paused` group and no red Get-the-app button in `main` | no purchase action |
| states E: editorial destination | page without tours section, a way onwards | no `#tours`, “Browse all destinations” action | tourless pages stay published |
| states E: without page content it stays a directory entry | card anchor `id="lantern-bay"` and search link | unchanged assertion; Task 08 cards keep the slug as id | search links to the card |
| isolation: real catalogue counts unchanged by fixtures | real Cities counts not affected by fixtures | `1 tour available` + `5 tours coming soon` and no fixture names (old form kept) | fixture isolation |

## 11. Files

| Area | Files |
|---|---|
| Promoted to `src/` | `templates/destination.dc.html`, `templates/pages/PM-Cities.dc.html` (all 16 templates now link stylesheet upload `82b1bbab…`), `components/destinations/directory.js`, `css/site.css`, `content/` (`ui.json`, `site.json → destination`, `destinations/vienna.json` hero lead, `faqs/vienna.json`, `media/fallback/destination.svg`, `editorial/verification.json`) |
| Tools | `tools/content/render.py` (destinations v2, artwork fallback, actions, related), `tools/content/model.py` (optional artwork states), `tools/content/generate.py` (register in the content report), `tools/build_showcase.py`, `tools/canvas_assets.py`, `tools/canvas-assets.json` |
| Tests | `test_task08.py` (new), `test_workflow.py`, `test_catalogue_states.py`, `test_isolation.py`, `run_all.py` |
| Docs | `CONTENT.md` §18 (availability semantics, optional artwork, counts, related, content responsibilities, editorial verification), `DESIGN.md` §20, `reports/content-verification.md` |
| Retired | `next/` |

## 12. Canvas

| Check | Result |
|---|---|
| Version | `1796405915-b637` (was `1796400168-b063`); 16 generated pages republished |
| Stylesheet | `src/css/site.css` uploaded as `/_blob/82b1bbab806f35bbbdf08b49f22f2403` (sha256 `800375ea…`), linked by all 32 pages |
| Page hashes | `list_files` = local `src/canvas`: 16/16; `canvas:check` 0 drifted, 0 missing, 0 extra |
| `canvas:assets --served reports/task08.1/canvas-served.json` | 3 uploads served = uploaded = repository; inline scripts current: `directory.js` (2 pages), `text.js` (6), `catalogue.js` (2), `tours-page.js` (2), `hermit-walk.js` (2), `demo-player.js` (6); 0 problems |
| Fallback artwork | inlined in pages (no upload); not used by the real catalogue today |

## 13. Promotion

| | |
|---|---|
| Preview commit | `ce9ff9a` |
| Promotion commit | `f31324e`; GitHub Pages run 47391922215 succeeded |
| Published | https://ristohajdukovic.github.io/HermitGuide-website/cities/ · `/de/cities/` · `/cities/vienna/` · `/de/cities/vienna/` |
| Rollback | `e89e9ab` (Task 07.1); previous stylesheet upload `/_blob/5a6d20d3…` remains on the canvas |

## 14. Limitations and decisions

1. Chromium only: no Safari/iOS, Firefox, real devices or screen readers.
2. The 14 register claims need editorial verification before commercial publication (Task 10).
3. Vienna FAQ 2 states which tour can be walked today; it stays true only while Imperial Vienna is the available tour (the title and facts update from the records, the sentence does not).
4. “Plan your visit” stays hidden until destination-wide planning content exists.

## Deployed check (Chrome, `f31324e`)

| Page | Result |
|---|---|
| `/cities/` | “Destinations — …”, new lead, 7 cards, no board, choices All · Available now · Coming soon |
| `/de/cities/` | “Reiseziele — …”, “7 Reiseziele”, German lead |
| `/cities/vienna/` | hero “Explore tours” (#tours) + “Discover Vienna” (#local); tours footer “Browse all tours in Vienna” + practical pointer; sections tours, stories, local, faq, next-step; no guide-question, free-guide or start-point text; FAQ 1 “Can I try a Vienna tour before buying it?”; new meta description |
| `/de/cities/vienna/` | “Touren entdecken” + “Wien entdecken”; no unconditional claims; FAQ 1 “Kann ich eine Wiener Tour vor dem Kauf ausprobieren?” |
| `/tours/imperial-vienna/` | €6.99, no struck price, `#route` present |
