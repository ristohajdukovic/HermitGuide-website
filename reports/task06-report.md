# Task 06: Hermit walk and interactive experiences

**Status:** implemented in the review environment `/preview/` only.
**Not changed:** the default website (`site/` outside `/preview/` is byte-identical to baseline `3803622`), `src/` and the Claude Design canvas.
**Waiting for:** product-owner review before promotion.

| | |
|---|---|
| Preview | https://ristohajdukovic.github.io/HermitGuide-website/preview/ (EN), `/preview/de/` (DE), `/preview/fixtures/` (fictional catalogue, four live destinations on the board) |
| Rollback reference | `3803622` (Task 05.1, current default) |
| Evidence | `reports/task06/`: sheets, before/after recordings, `audit_before.json` / `audit_after.json`, QA scripts |

## A. Baseline audit (commit 3803622, measured in Chromium)

| Area | Measured | Problem |
|---|---|---|
| Walk height | 1440×900: 3,450 px. 768×1024: 3,117. 390×844: 2,181. 360×640: 1,825. 844×390: 1,653. DE 390×844: 2,208 | Long on tablets and phones |
| Scroll per stage, 390×844 | step 1: 900 px, steps 2 and 3: 340 each, step 4: to the end | Near-empty screens between steps (`min-height:40svh`) |
| Scroll per stage, 1440×900 | 860 / 660 / 640 / to the end | |
| Sticky behaviour | Desktop: art pinned at 93 px. ≤980: a 46svh band pinned at 69 px, steps scroll under it | On phones the pinned art covers the active step's heading as it activates (`reduced_390_0.png` in the audit) |
| Idle in view (3 s, nothing moving) | 181 animation frames, 195 style+layout passes, 0.85 s main-thread task time | Continuous rAF loop for idle nods, waving, passers-by, water |
| Out of view | 0 frames | IntersectionObserver worked |
| Scroll-through, 1440×900 | 627 layouts, 0.79 s script; frames p95 33.4 ms, max 66.7 ms, 9 frames over 33 ms | Several layout reads per frame |
| Board | 48 flap animations running forever (6 s cycle, 4 s delay), also off-screen; still running after 30 s | Repeating motion |
| DOM | 716 light-DOM nodes; 1,841 in the walk's shadow root | |
| Walk SVG | 161,745 B | |
| Readability | Walkers ~45 px tall in a 640×780 stage; story labels 10–15 px inside the art. Reduced motion showed the whole town at fit scale (Hermit ~12 px on a phone) | |
| Accuracy | “+1” ticket over the companion reads as a companion entitlement | Forbidden by §8 |
| Phone | Caption was `aria-live=polite`, replaced every sentence while the device voice read it: double speech for screen-reader users. No `pagehide`: Chrome can keep speaking after navigation or a language switch. How it works and tour pages had separate copies of the demo; their play button showed “Pause” with no voice available | |
| Rapid scroll, reload inside, CLS | Settled correctly; correct stage after reload; CLS 0 | No defect |
| Reusable | The articulated Hermit and companion, palette, outline style, gestures, painter's depth order, shadow-root mounting, the step markup and copy | |

## B. Creative direction and storyboard

- **Setting:** a side-view, city-independent old-town street, 3400×600. It has row houses with shutters, awnings and picture signs (no words), a clock tower, a café, a park with a bandstand behind a hedge and a garden gate, and a domed building at the end.
- **Characters:** the same Hermit and companion, now in `tools/hermit_figures.py` (the town art regenerates byte-identical from it).
- **Not in the art:** prices, durations, seat counts, city names. The only texts are 01–04, SHORT/BALANCED/FULL (translated from the page) and “?”.

| Moment | What happens in the picture |
|---|---|
| Start | The Hermit puts his headphones on at plaque 01 |
| 01 Bring someone along | The companion waits by the fountain and waves while he walks up. A card shows two phones playing one story; she walks beside him with her own headphones |
| 02 Set your pace | They stop at the café: the first half of the step is a stop, coffee cup in hand. A card shows pause and three narration lengths (Balanced selected) |
| 03 Take a detour | At the gate a detour sign appears. The planned line runs straight on and stays faint as the road not taken. They loop through the park past the bandstand, slightly smaller up the path |
| 04 Ask the city | At the domed building the Hermit looks up and points. A “?” appears, then an answer card (waveform and lines) |

The copy is unchanged (benefit first, availability line second). See `reports/task06/walk_*.jpg`, `after_*.mp4`.

## C. Desktop behaviour and technique

- **Technique:** inline SVG in a shadow root, with articulated figures driven by attribute transforms. The camera is a composited `translate3d`, and pops are CSS opacity/transform transitions. Vanilla JS, no library. The page runtime cannot reset the art.
- **Trade-off:** drawing the figures per frame needs JS while walking. In exchange there are no image sequences, and walking speed always matches scrolling.
- **Scrolling:** native only. No wheel or touch listeners, no `scrollTo`, no snapping, no locking. Step n runs from checkpoint n to n+1, and a step starts when its upper third reaches mid-window. Forward and reverse are symmetric, and the scene always settles on the scroll position.
- **Layout (≥981):** steps on the left, art pinned on the right as before. Steps are `min-height:58svh` (was 72), list padding 26svh (was 38). The street fills the stage height, so the walkers are ~96 px at 1440×900. The camera follows with a small look-ahead.
- **Progress line:** inside the stage, `aria-hidden` and decorative. It shows 01–04 plus an end marker, with the walked part red and the active stop filled. The steps themselves carry `aria-current="step"`.
- **Cost:** layout is read only on load, resize, size changes (ResizeObserver) and entering the view; each frame reads `scrollY` only. Frames run only while something moves. Passers-by and looping water are gone; headphone waves pulse only while walking. A MutationObserver restores step states after the page runtime re-renders.

## D. Phones and tablets

| Width | Treatment |
|---|---|
| ≤980 | A compact street band pinned under the header, `clamp(200px, 34svh, 300px)`, full bleed. Zoom keeps the walkers ≥ ~50 px. Steps have no minimum height; the number sits beside the title. Below 360 px the number stacks above the title (no extra title wraps). The reading line stays on screen, so a step activates only when its heading is visible |
| ≤980 wide, ≤560 tall, landscape | Two columns: steps left, art pinned right at window height (no band over the text) |
| Scroll per stage, 390×844 | 240 / 240 / 180 px, then step 4 to the end (was 900 / 340 / 340) |

All four concepts, availability lines, typography (no size reductions) and accessibility are kept.

## E. Heights (px, walk section / whole homepage)

| Viewport | Before | After | Walk change |
|---|---|---|---|
| EN 1440×900 | 3,450 / 9,195 | 2,838 / 8,583 | −18% |
| EN 1440×700 | 2,798 / 8,470 | 2,322 / 7,994 | −17% |
| EN 1180×800 | 3,120 / 9,068 | 2,576 / 8,524 | −17% |
| EN 980×800 | 2,570 / 10,114 | 1,516 / 9,060 | −41% |
| EN 768×1024 | 3,117 / 10,671 | 1,564 / 9,118 | −50% |
| EN 430×932 | 2,354 / 10,449 | 1,553 / 9,647 | −34% |
| **EN 390×844** | **2,181 / 10,658** | **1,554 / 10,032** | **−29%** |
| EN 360×640 | 1,825 / 10,495 | 1,548 / 10,218 | −15% |
| EN 844×390 | 1,653 / 9,220 | 1,521 / 9,088 | −8% |
| **DE 390×844** | **2,208 / 11,207** | **1,608 / 10,607** | **−27%** |
| DE 1440×900 | 3,480 / 9,516 | 2,868 / 8,904 | −18% |

- The 25% mobile target is met at 390–980 px.
- At 360×640 and 844×390 the walk was already short; the remaining height is the heading and the steps' own text.

## F. Departure board

| Change | Detail |
|---|---|
| Motion | Each tile turns once, when a quarter of the board is in view: 80 ms per flap, 45 ms stagger. Settled within ~1.2 s. Nothing repeats. Before the flip, without JS and with reduced motion, the final name is shown. Links work during the flip |
| Inventory | `board.live` placements, up to `homepage.board.live_max` (default 4), stacked. Upcoming destinations go in one “coming soon” link to the city list. Nothing to show → no board section |
| Names | Tiles per word; wrap between words and after hyphens; smaller tiles for names over 14 characters; accented capitals |
| Accessibility | Accessible names stay on the links; tiles `aria-hidden` |
| Rotation | None; the fixture environment shows four live destinations stacked instead (§M) |

| Test (`tools/content/tests/test_task06.py`, browser `qa6.py`) | Result |
|---|---|
| No destinations | No board section |
| Upcoming only | The coming-soon link alone |
| One live (real catalogue, Vienna) | 1 link, visually unchanged (`board_*.jpg`) |
| Several live (fixtures) | 4 links in placement order |
| Long name with accents (Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans) | 8 word groups, every tile on screen 320–2560 px, È |
| German names | Ulmenbrück, Ü |
| Mixture | Upcoming cities only in the coming-soon link |
| Upcoming placed on the board | Never shown live |
| Cap | 5 placed → 4 shown |
| Phone below the fold | No flip before it is seen |
| Reduced motion | No flip |

## G. Phone demo

- **Shared player:** Home, How it works and tour pages now use one player, `components/demo-player/demo-player.js` (`HG_DEMO`). The hero phone and “Try the audio demo” are unchanged.
- **One voice at a time:** starting a demo stops any other, and an `<audio>`/`<video>` starting pauses it.
- **Leaving the page:** `pagehide` stops the voice, including on a language switch.
- **Previous/next:** jump while playing; only move the place while paused.
- **No working voice:** a message plus How it works (on How it works: “The steps on this page show what the app does”). Pages no longer show “Pause” when nothing plays.
- **Screen readers:**
  - The phone is a named group (“Audio demo”) and the status bar is `aria-hidden`.
  - The caption is no longer a live region; a polite status line announces playing, paused, finished and failure.
- **Q&A:** follows the tour's `qa` status as before, unchanged.

| Test (`qa6.py` E, EN and DE, 1440 and 390) | Result |
|---|---|
| No speech on load | pass |
| Play starts once; label and status | pass |
| Next while playing: old utterance cancelled, one in flight | pass |
| 16 rapid previous/next presses: ≤1 utterance in flight | pass |
| Pause: status “Demo paused.” | pass |
| Previous while paused moves without speaking | pass |
| End: status “Demo finished.”, play offered again | pass |
| Another `<audio>` starts → demo pauses | pass |
| Keyboard: Enter plays, Space pauses | pass |
| Hit areas (incl. 4 px margin) | 48 px |
| Language switch stops the voice | pass |
| No speech synthesis (Home EN/DE, tour, How) | message and status |

Speech was stubbed or unavailable in the test browser (0 voices). Voice quality is not verified.

## H. Accessibility and reduced motion

- **Reduced motion:** no walk cycle, camera glide or animated pops. Each step shows its moment as a still, and switching the preference while the page is open is followed. No running animations anywhere on the page; the board shows final names.
- **No JavaScript:** the four steps and availability lines at full opacity, no progress line, board links with names.
- **Scrolling never moves focus.** The walk's only focusable element is How it works.
- **Contrast:** 212 samples, 0 failing (36 not measurable, as before).
- **Focus:** 1,380 focus stops, 0 without a ring.
- **Wrapping:** 1,824 labels, 0 wrap worse than the default site.

Not a WCAG compliance claim.

## I. Performance (Chromium, localhost; not field data)

| Measure | Before | After |
|---|---|---|
| Idle in view, 3 s | 181 frames, 195 layouts, 0.85 s task | 0 frames, 0 layouts, 0.001 s (390: 1 frame) |
| Scroll-through 1440×900 | 627 layouts, script 0.79 s, task 2.73 s; p95 33.4 ms, max 66.7, 9 frames >33 ms | 382 layouts, script 0.29 s, task 1.59 s; p95 16.8 ms, max 16.8, 0 >33 ms |
| Scroll-through 390×844 | 482 layouts, script 0.57 s; p95 16.8, 1 >33 ms | 288 layouts, script 0.23 s; p95 16.7, 0 >33 ms |
| Running animations after settle | 48 (board, forever) | 0 |
| Walk SVG | 161,745 B | 121,484 B |
| Walk shadow DOM nodes | 1,841 | 1,609 |
| Homepage transfer (15 requests both) | 575,324 B | 548,868 B |
| home.js | 34,229 B | 41,680 B (walk + player inlined, comments kept) |
| site.css | 93,643 B | 98,106 B |
| Other page scripts (dead code removed) | 7,122 B each | 1,827 B each (−74%); How and tour 8.1–8.2 KB |
| Layout shift (CLS) | 0 | 0 |

## J. Files and architecture

| Area | Files |
|---|---|
| New preview sources (`next/`) | `components/hermit-walk/{hermit-walk.svg, hermit-walk.js, README.md}`, `components/demo-player/demo-player.js`, `css/site.css` (Task 06 block appended), `i18n/de.json` (+2 html, +5 js strings), `templates/**` (16 templates) |
| Templates: Home | Walk markup, progress line, board v2, phone |
| Templates: How, tour | Shared player |
| Templates: the rest | Unused search index and handlers removed from 14 templates (all but Home and Tours), unused demo code from the 13 without a phone: confirmed unbound in their markup; smoke and navigation suites pass |
| Tools (shared; default output verified unchanged) | `tools/hermit_street_art.py` (new), `tools/hermit_figures.py` (extracted), `tools/hermit_walk_art.py` (imports figures; output byte-identical) |
| Tools: renderer and generator | `tools/content/render.py`: `[[hg:js:component]]`, `[[hg:board v=2]]`, `board` condition. `tools/content/generate.py`: components path |
| Canvas assets | `tools/canvas_assets.py` + `tools/canvas-assets.json` (`npm run canvas:assets`), §15 |
| Tests | `tools/content/tests/test_task06.py` (37 checks, in `run_all`). `test_workflow.py` reads the search index from Tours. `tools/test_site.py` accepts the no-voice fallback |
| Content | `fixtures/content/placements.json`: four live board destinations (fixtures only) |
| Docs | `DESIGN.md` §18, `CONTENT.md` (board source) |

**Canvas assets (§15):** `tools/canvas-assets.json` records each upload the canvas pages use, with the sha256 the canvas reports.

| Check | Result |
|---|---|
| `canvas_assets.py check` on the approved canvas | 3 uploads, 0 problems |
| Simulated promotion without re-uploading | site.css and the walk SVG reported STALE, exit 1 |

Preview asset versions:

| File | Bytes | sha256 (first 16) |
|---|---|---|
| assets/css/site.css | 98,106 | 66d62609325d2fe2 |
| assets/img/hermit-walk.svg | 121,484 | 3718b746d3943caa |
| assets/js/pages/home.js | 41,680 | 0be4a7f1a565847f |
| assets/js/pages/home.de.js | 41,985 | 664aeb6390ab264c |

Regenerate with `canvas_assets.py table --root site/preview`.

## K. Regression results (actually run)

All suites below ran on the preview after the last layout fix. Content tests, both smoke runs, homepage QA, `qa6` (local, Pages copy, one-font) and fixture layout ran again after the final prerender fix.

| Suite | Result |
|---|---|
| Content tests `run_all` | 13/13 suites (incl. Task 06, 37/37) |
| Smoke, default site | 0 failures |
| Smoke, preview | 744 pass, 0 failures |
| Task 06 browser QA (`qa6.py`, EN+DE, 19 viewports incl. 1440×700, 844×390, 667×375) | 354/354 local; 354/354 Pages copy (`/HermitGuide-website/preview/`), on the final build |
| Task 06 QA in one-font configuration | 117/117 |
| Homepage QA (search, demo, first screen, overflow) | 74/74 preview, 74/74 Pages copy |
| Navigation | 349/349, 70/70 |
| Catalogue filtering, root vs preview | 0 differences |
| Layout, 9 pages × 18 viewports × default/menu | 348 checks, 0 findings |
| Layout, fixtures | 38 checks, 0 findings; 24 on the final build, 0 findings |
| Fonts (preview, Pages, fixtures) | 40/40, 40/40 |
| Wrapping | 0 worse |
| Accessibility | 0 contrast failures, 0 focus-ring failures |
| Pricing (built preview HTML: Home, Tours, Imperial Vienna, Vienna, EN+DE) | €6.99 / 6,99 €; no 9.99, no struck price |
| Canvas drift (`canvas:check`) | 0; canvas not published |

Fixed during QA:
- Board columns overlapping at ≤1180 px.
- Phone reading line falling below the window.
- Walk titles wrapping at 320–340 px.
- Runtime state leaking into the prerendered HTML: the board's trigger class and the progress value. The flag now sits on `<html>`, and two consecutive builds are byte-identical.

## L. Screenshots and recordings

| Viewport | Sheet |
|---|---|
| 1440×900, 1440×700, 1180×800 | `walk_1440x900.jpg`, `walk_1440x700.jpg`, `walk_1180x800.jpg` |
| 768×1024 | `walk_768x1024.jpg` |
| 390×844, 360×640 | `walk_390x844.jpg`, `walk_360x640.jpg` |
| 844×390 | `walk_844x390.jpg` |
| German | `walk_de.jpg` |
| Board | `board_1440.jpg`, `board_390.jpg` |
| Reduced motion | `reduced_motion.jpg` |
| Recordings | `before_desktop.mp4`, `after_desktop.mp4`, `before_mobile.mp4`, `after_mobile.mp4` |

## M. Decisions for the product owner

1. Replace the isometric town with the side-view street, keeping the town generator for future destination art.
2. The narration-length card names three lengths (SHORT / BALANCED / FULL). The existing art already did, but the product data does not confirm three named lengths.
3. Board: no rotation. Up to four live destinations stacked (`live_max`); more are curated via placements.
4. Phones: pinned compact band (34svh) instead of a natural-flow layout.
5. The shared player changes How it works and tour pages: there is now a fallback message instead of a silent “Pause”.
6. Removing the unused search code (14 templates) and demo code (13 templates).
7. On promotion, upload the new SVG and stylesheet to the canvas and record them in `canvas-assets.json` before `canvas_assets.py check`.

## N. Limitations, URL, rollback

- **Browsers:** Chromium only (WebKit failed to install earlier; Firefox not installed). There is no Safari/iOS evidence for sticky, `svh` or speech behaviour.
- **Speech:** stubbed or unavailable; no voice quality evidence.
- **Back/forward cache:** not used by headless Chromium. Browser-back was tested as a fresh load.
- **Touch and zoom:** emulated.
- **Timings:** localhost, not Core Web Vitals; no conversion claims.
- **Not changed:** the How it works and tour phones still show only the confirmed Q&A line.
- **Preview:** https://ristohajdukovic.github.io/HermitGuide-website/preview/
- **Rollback:** `3803622`. Default website and canvas unchanged: `site/` outside `/preview/` identical, `canvas:check` 0 drift, nothing published to the canvas.
