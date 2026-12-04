# Task 06.1: Animation final refinement and promotion

**Status: promoted.** The Task 06 preview, with the refinements below, now lives in `src/`. `next/` is retired and the default site is rebuilt. The canvas pages and canvas assets (stylesheet, street illustration) are synchronised and verified against what the canvas serves.

| | |
|---|---|
| Published URL | https://ristohajdukovic.github.io/HermitGuide-website/ (EN), `/de/` (DE) |
| Rollback reference | `3803622` (Task 05.1 default) |
| Evidence | `reports/task06.1/` (sheets, recordings, measurements, scripts, served canvas state) |

## 1. Character scale and camera framing

Changes:
- Walkers drawn about 9% larger: 1.22 / 1.16, up from 1.12 / 1.06.
- Desktop crops up to 100 px of empty sky (art `data-sky`), so the street fills the stage from the roofs down.
- Small stages zoom in more: 0.76 on phones (was 0.66), 0.9 on tablets (was 0.8).
- The camera keeps any story card that is showing in the picture together with the walkers (halfway between them, walkers held in the middle 70%).
- Identity, proportions, walking mechanics and the route are unchanged.

| Viewport | Hermit height, Task 06 | Task 06.1 | Share of stage |
|---|---|---|---|
| 1440×900 | 99 px | **129 px** | 12.6% → 16.5% |
| 1440×700 | 73 | 96 | 12.6% → 16.5% |
| 1180×800 | 86 | 112 | 12.6% → 16.5% |
| 768×1024 | 60 | 74 | 20.1% → 24.7% |
| 390×844 | 50 | 63 | 17.4% → 21.8% |
| 360×640 | 50 | 63 | 22.9% → 28.7% |
| 844×390 | 50 | 63 | 16.8% → 21.1% |

Evidence:
- `cafe_1440x900.jpg`, `cafe_390x844.jpg`, `cafe_768x1024.jpg`: the same café moment, Task 06 vs 06.1.
- `walk_*.jpg`: one frame per step.

## 2. Text, scene and progress synchronisation

**How it was measured** (`prom.py`, every 10 px of scroll): the "together" interval is the scroll distance in which three things hold at once:
- the step is active and marked on the progress line;
- its heading and availability line are fully readable, not under the header or the pinned art;
- its story card is shown.

**Changes:**
- **Step 1:** the "listening along" card shows from the start of step 1 until the café.
- **Step 2:** the café stop with the narration-length card is unchanged (first half of the step).
- **Step 3:** the detour sign shows from the gate until the walkers are back on the street.
- **Step 4:** the question bubble shows through the whole step. The answer appears earlier, and the walk reaches the domed building inside the step's own reading room, then holds:
  - desktop: 38% of the window (22% on short screens);
  - phones: max(130 px, 17%).
- **Desktop spacing:** step spacing reduced from 58svh to 50svh, list padding from 26svh to 24svh (smaller gaps between explanations).

| "Together" interval (px of scroll) | Step 1 | Step 2 | Step 3 | Step 4 |
|---|---|---|---|---|
| 1440×900, Task 06 → 06.1 | 160 → **630** | 320 → 280 | 110 → **270** | **0 → 220** |
| 1440×700 | 120 → 470 | 250 → 220 | 80 → 220 | 0 → 150 |
| 1180×800 | 140 → 550 | 300 → 250 | 100 → 240 | 0 → 180 |
| 768×1024 | 50 → 210 | 240 → 240 | 40 → 110 | 100 → 230 |
| 390×844 | 60 → 220 | 160 → 170 | 40 → 110 | 50 → 160 |
| 360×640 | 120 → 210 | 120 → 130 | 40 → 120 | 10 → 110 |
| 844×390 | 20 → 160 | 110 → 110 | 60 → 110 | 0 → 70 |

- **Step 4 no longer finishes before it can be read:** before, its together interval was 0 on desktop.
- **Text coverage and scrolling:**
  - Active headings are never under the header or the pinned art: `qa6` A2, 19 viewports, EN/DE, default and one-font.
  - Scrolling stays native, forward and reverse: no locking, snapping or forced pauses.
- **Accuracy (product claims):**
  - Step 2's availability line now reads "Narration lengths vary by tour: supported tours range from the essentials to the complete experience." (DE: "Die Erzähllängen sind je nach Tour verschieden: …").
  - The section lead now says "follow the Hermit down an example street" instead of "walk a tour", so the street is not presented as a tour route.
  - The art still shows SHORT / BALANCED / FULL as illustrative modes, with no durations, prices, seat counts or city names.
  - No product records were changed.

## 3. Heights (walk section / whole homepage, px)

| Viewport | Task 05.1 (before Task 06) | Task 06 preview | Task 06.1 (promoted) |
|---|---|---|---|
| EN 1440×900 | 3,450 / 9,195 | 2,838 / 8,583 | **2,562 / 8,307** |
| EN 1440×700 | 2,798 / 8,470 | 2,322 / 7,994 | 2,114 / 7,786 |
| EN 1180×800 | 3,120 / 9,068 | 2,576 / 8,524 | 2,334 / 8,282 |
| EN 980×800 | 2,570 / 10,114 | 1,516 / 9,060 | 1,546 / 9,090 |
| EN 768×1024 | 3,117 / 10,671 | 1,564 / 9,118 | 1,593 / 9,147 |
| EN 430×932 | 2,354 / 10,449 | 1,553 / 9,647 | 1,553 / 9,647 |
| **EN 390×844** | 2,181 / 10,658 | 1,554 / 10,032 | **1,582 / 10,059 (−27%)** |
| EN 360×640 | 1,825 / 10,495 | 1,548 / 10,218 | 1,569 / 10,239 |
| EN 844×390 | 1,653 / 9,220 | 1,521 / 9,088 | 1,550 / 9,117 |
| DE 1440×900 | 3,480 / 9,516 | 2,868 / 8,904 | 2,562 / 8,598 |
| **DE 390×844** | 2,208 / 11,207 | 1,608 / 10,607 | **1,629 / 10,628 (−26%)** |
| DE 360×640 | 1,869 / 11,088 | 1,595 / 10,814 | 1,622 / 10,841 |

Phones are 20–30 px longer than in Task 06 (one more line of lead copy), and the mobile reduction against Task 05.1 stays above 25%.

## 4. Departure board scalability

| Rule | Behaviour |
|---|---|
| Single destination (real catalogue) | Unchanged look; one-time flip; accessible link |
| Desktop / phones | Up to 4 entries from 721 px (`live_max`); 2 on phones (`live_max_mobile`, `.depb-wide` hides the rest) |
| All destinations | Shown whenever an available destination is not on the board at that width. Count comes from the catalogue ("20 available"); links to the city list. Phones-only variant when only phones hide entries. Hidden destinations stay reachable everywhere else |
| Long names (>16 characters, `long_name`) | One line of board type (sans bold, tracked capitals) instead of tiles. Full name, never truncated; no five-row flap stacks |
| Upcoming | At most `soon_max` (6) names, then "+N more"; the link label names every city; link to the city list |
| Settings | `site.json` → `homepage.board` (documented in CONTENT.md) |

Variants built from the fixture catalogue: 0, 2, 5 and 20 available destinations (20 includes 13 upcoming). The real catalogue covers 1 and the fixture catalogue covers 4.

| Test | Result |
|---|---|
| `board_var.py`: 6 inventories × EN/DE × 1440, 1180, 768, 390, 320 px | **224/224** |
| What it checks | Entry counts; All destinations shown exactly when needed (≥44 px, to the city list); no tile name over 3 rows; long names compact; no overflow; "+N more" with full label; reduced motion (no flap); JavaScript off (two entries, All destinations, coming soon) |
| `test_task06.py` board checks | Phone cap markup, All destinations with catalogue count, compact long name, soon cap, upcoming never live, cap 4 |

Evidence: `boards_1440.jpg`, `boards_390.jpg`.

## 5. Audio player

| Point | Result |
|---|---|
| Pause and resume | The device voice cannot reliably resume mid-sentence, so pause returns to the start of the sentence and says so. Button: "Continue from the start of sentence n" (DE "Ab dem Anfang von Satz n weiterhören"). Status: "Demo paused. Play continues from the start of this sentence." |
| Play and restart | Play at the start or after the end reads "Play the story of stop 1, …" and starts at sentence 1 |
| Previous / next | Accurate labels ("Previous sentence", "Next sentence"); jump while playing, move the place while paused |
| Progress | The bar follows the voice's word boundaries (0 when the voice reports none). The text under it is "Sentence n of N" and "Device voice", replacing the estimated clock "0:12 / 0:38" |
| Overlap | Starting another demo or an `<audio>`/`<video>` stops the voice; rapid previous/next never leaves more than one utterance in flight |
| Navigation and language switch | `pagehide` stops the voice (tested on the language switch) |
| Errors | A voice error or missing speech synthesis ends in the fallback message (plus How it works where useful), never a "playing" state |
| Disclaimer | Hero note linked by `aria-describedby`; "Device voice" shown under the bar |

`qa6` E checks: EN/DE × 1440/390 pass, as do Home, tour and How it works without speech synthesis. Voice quality is still not verified: the test browser has no voices, and speech was stubbed.

## 6. Contrast and accessibility

**Composited contrast in the walk and phone** (`contrast6.py`): measured from screenshots of each text box, i.e. after opacity, overlays and the art underneath. Covers every step state, EN/DE, default and one-font, 1440 and 390, and the progress labels over the art: **362 samples, 0 below threshold.**

| Element | Lowest measured |
|---|---|
| Inactive headings / descriptions / availability | 7.99 / 5.66 / 5.45 |
| Done headings / availability | 10.36 / 6.83 |
| Active step number (cream on red) | 4.82 |
| Progress labels: active / done / to do | 5.24 / 6.79 / 14.2 |
| Phone: demo note / caption / "Sentence n of N" | 5.81 / 12.6 / 6.55 |
| Phone fallback: message / How it works link | 12.6 / 6.06 |

Other results:
- **The 36 unmeasured samples** in the general audit are outside the walk: footer links, tour facts, stamps, filters and other selectors absent at that width. None is in the walk or the phone.
- **General audit:** 212 contrast samples, 0 failing; 1,380 focus stops, 0 without a ring.
- **Reduced motion:** each step shows its still (`qa6` B7, B8, both languages, desktop and phone); no running animations.
- **No JavaScript:** four steps with availability lines at full opacity; board links with names.
- **Focus:** scrolling never moves it (`qa6` B5).

Not a WCAG compliance claim.

## 7. Regression results (actually run)

| Suite | Final preview (before promotion) | Promoted default site |
|---|---|---|
| Content tests `run_all` (incl. `test_task06`, 46 checks) | 13/13 | 13/13 |
| Smoke | 744 pass, 0 failures | 274 checks, 0 failures |
| Homepage QA (hero, search, demo, first screen, overflow) | 74/74; Pages copy 74/74 | 74/74; Pages copy 74/74 |
| Task 06 browser QA (`qa6`, 19 viewports EN/DE: forward/reverse, rapid, reload inside, back, resize/orientation, reduced motion, no-JS, board, phone) | 358/358; Pages copy 358/358 | 358/358; Pages copy (`/HermitGuide-website/`) 358/358 |
| `qa6` one-font | 121/121 | — |
| Board variants | 224/224 | — |
| Navigation / navigation 2 | 349/349, 70/70 | 349/349, 70/70 |
| Catalogue filtering | 0 differences (default vs preview) | 0 differences, 0 page errors |
| Fonts (preview, Pages, fixtures) | 40/40, 40/40 | 40/40 (default + Pages) |
| Layout (9 pages × 18 viewports × default/menu; fixtures) | 348, 0 findings; 38, 0 findings | — |
| Wrapping | 0 worse | — |
| Accessibility | 0 contrast, 0 focus failures | — |
| Composited contrast | 362 samples, 0 below | — |
| Promoted vs reviewed preview | — | 94/94 files identical apart from paths (the 404 pages differ only in the position of their noindex tag) |
| Pricing | €6.99 / 6,99 €, no 9.99 or struck price (built HTML) | unchanged |

Performance (localhost Chromium, not field data):

| Measure | Task 05.1 | Task 06 preview | Task 06.1 |
|---|---|---|---|
| Idle in view, 3 s (desktop) | 181 frames, 195 layouts | 0, 0 | 0, 0 |
| Idle in view, 3 s (390 px) | — | 1 frame | 1 frame |
| Scroll-through 1440×900: layouts / script / frames >33 ms | 627 / 0.79 s / 9 | 382 / 0.29 s / 0 | 350 / 0.29 s / 0 |
| Scroll-through 390×844: layouts / frames >33 ms | 482 / 1 | 288 / 0 | 267 / 0 |
| Running animations after settle | 48 | 0 | 0 |
| CLS | 0 | 0 | 0 |
| Homepage transfer (15 requests) | 575,324 B | 548,868 B | 552,013 B |

No idle loops, unnecessary layout reads or layout instability were reintroduced.

## 8. Screenshots and recordings

| File | Content |
|---|---|
| `walk_1440x900.jpg`, `walk_1440x700.jpg`, `walk_1180x800.jpg`, `walk_768x1024.jpg`, `walk_390x844.jpg`, `walk_360x640.jpg`, `walk_844x390.jpg` | Task 06 preview vs Task 06.1, one frame per step |
| `walk_de.jpg` | German |
| `cafe_*.jpg` | Character scale at the café |
| `boards_1440.jpg`, `boards_390.jpg` | 0 / 1 / 2 / 4 / 5 / 20 destinations |
| `after_desktop.mp4`, `after_mobile.mp4` | Motion on the promoted site (Task 06 recordings in `reports/task06/`) |

## 9. Files modified

| Area | Files |
|---|---|
| Promoted to `src/` | `components/hermit-walk/{hermit-walk.js, hermit-walk.svg, README.md}`, `components/demo-player/demo-player.js` (new), `css/site.css`, `i18n/de.json`, `content/ui.json` (board strings), `content/site.json` (`homepage.board`), `templates/**` (16) |
| Kept | The town illustration: `src/components/hermit-walk/town/hermit-walk-town.svg`, regenerated byte-identical by `tools/hermit_walk_art.py`, which now writes there. The component showcase, the fixture catalogue (four live board destinations) and `font=one` are unchanged |
| Retired | `next/`; the `/preview/` default pages (`/preview/fixtures/` remains) |
| Tools | `tools/hermit_street_art.py` (anchors `data-x`, `data-sky`, story timing, walker scale; writes to `src/`) |
| Tools (continued) | `tools/content/render.py` (board: phone cap, All destinations, long names, upcoming cap) |
| Tools (continued) | `tools/build.py` (street upload id) |
| Tools (continued) | `tools/canvas_assets.py` (served versions, inlined component code), `tools/canvas-assets.json` |
| Tests | `tools/content/tests/test_task06.py` (46 checks) |
| Docs | `DESIGN.md` §18, `CONTENT.md` (board settings), this report |

## 10. Canvas pages and assets

| Check | Result |
|---|---|
| Canvas | "Hermit Guide — Combined website", version `1796390913-da22` (was `1796341686-b615`); all 16 generated pages republished |
| Page hashes | `list_files` sha256 = local `src/canvas`: 16/16. `canvas:check`: 0 drifted, 0 missing, 0 extra |
| Stylesheet | `src/css/site.css` uploaded as `/_blob/44a27bdb2c677f8bddf8dbd5115fc30e` (sha256 `bd111442…`), linked by all 32 pages |
| Street illustration | `/_blob/7b4611e2b95730090f251eb7a48a4f15` (source sha256 `ffa119b8…`), linked by both Home pages |
| Logo | Unchanged (`/_blob/772d5b…`) |
| Manifest | `tools/canvas-assets.json` updated |
| Inlined scripts | The canvas pages carry the current `hermit-walk.js` (2 pages) and `demo-player.js` (6 pages) |
| `npm run canvas:assets -- --served reports/task06.1/canvas-served.json` | 3 uploads: served = uploaded = repository; 0 problems |
| Stale detection (simulated in a scratch copy) | All four caught, exit 1: (1) stylesheet edited after upload → STALE; (2) page still on the previous street upload → UNKNOWN; (3) canvas serving different bytes → SERVED differs; (4) page script with an older walk component → STALE inline |

## 11. Promotion

| | |
|---|---|
| Commit | `4c99ff5`, GitHub Pages run succeeded |
| Deployed check (cache-busted) | EN: street alt text, “Narration lengths vary by tour…”, “…down an example street”, “Sentence 1 of 5 · Device voice”, €6.99, no 9.99, navigation Tours · Destinations · How it works · Stories · Help. DE: “Die Erzähllängen sind je nach Tour verschieden…”, “…durch eine Beispielstraße”, “Satz 1 von 5 · Gerätestimme”, 6,99 €, no 9,99, navigation Touren · Reiseziele · So funktioniert’s · Geschichten · Hilfe |
| URL | https://ristohajdukovic.github.io/HermitGuide-website/ |
| Rollback | `3803622`: `git revert` the Task 06 and 06.1 commits, or restore `site/` and the canvas pages from `3803622`. The canvas uploads from Task 05.1 still exist: `/_blob/2d6760…` (stylesheet) and `/_blob/5020b5…` (town) |

## 12. Remaining limitations

| Limitation | Effect |
|---|---|
| Chromium only (WebKit failed to install; Firefox not installed) | No Safari/iOS or Firefox evidence for sticky, `svh`, the flip or speech |
| Speech stubbed; the test browser has no voices | Actual voice quality and real device voices not verified |
| Back/forward cache not used by headless Chromium; touch and zoom emulated | Browser-back tested as a fresh load |
| Story cards are visible on screen at the moments measured; the camera frames them with the walkers | On the narrowest stages a card can sit near the stage edge |
| Very small and landscape screens | Smaller height reductions, as accepted |
| Board | No rotation, by decision; more than four live destinations are curated through `board.live` |
| Localhost timings | Not Core Web Vitals; no conversion claims |
