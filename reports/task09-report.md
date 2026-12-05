# Task 09: individual tour pages: report

**Status:** in review in `next/` and at `/preview/`. Nothing is promoted. The default website, `src/` and the approved canvas (`1796405915-b637`) are unchanged.
**Baseline / rollback:** `f31324e` (approved site); this work starts from `f1f714d`.
**Browser coverage:** Chromium only (Playwright). Safari/iOS, Firefox and real devices were not tested.

## A. Initial audit (current page, `f31324e`)

Screenshots: `reports/task09/screens/before/` (folds) and `compare/` (full pages, before | after).

| Area | Finding on the approved page |
|---|---|
| First screen | Title, one-line summary, facts, price and a red "First 2 stops free" button. Description and subtitle in the record are not used. |
| Purchase unit | "€6.99 · 2 phones included". It doesn't say the price is for the whole tour, or that the preview is part of the same purchase. |
| Free preview | It appears only as a button label. The button opens the download page, so it promises a free experience that the link doesn't give. |
| Final action | Generic "Download the Hermit Guide app" band, with no tour, price or preview. |
| Durations | "Duration 1 h 30 – 2 h 30". Modes appear only inside the "Your pace" feature text. Estimated time and narration length are not distinguished. |
| Route | Start, access and end in one sentence above the list. No practical section. Tickets are answered only in an FAQ. |
| Itinerary | Story titles only, with no excerpt. Brief (micro) stops are not shown at all. Flexible stops are not marked. |
| Detours (fixtures) | Rendered as walking stories (`rt-story`, sr "Detour:"), so they look identical to stories. Alternative ways are not shown. |
| Features | "Everything for the walk". The pace text repeats the durations. |
| Audio demo | The phone sits in the hero. On phones it comes after the purchase action and takes about 750 px. The "Device voice" label is small. |
| FAQ | 4 authored questions. "Is there a step-free route? Yes. Turn it on in the app…" makes an accessibility assurance that no tour or route field supports. "Can two of us walk it together?" repeats the price line. |
| Scalability | No custom mode names, no declared counts and no map path. A tour without `seo_description` or `issued` could not be rendered (found with the handoff record). |
| Length | 4,075 px desktop / 6,126 px phone (EN). |

## B. New hierarchy

| # | Section | Rationale |
|---|---|---|
| 1 | Breadcrumb + "Explore Vienna" | unchanged shared component |
| 2 | Hero: theme kicker, title, subtitle, description, 4 facts · purchase ticket + tour stamp | what it is, why this tour, what one purchase covers, one action |
| 3 | Highlights (only from authored `highlights`) | Imperial Vienna has none, so the section is hidden; nothing is generated |
| 4 | Listen: device-voice demo or recorded sample | moved out of the hero; labelled by kind |
| 5–7 | **The route**: route facts, **modes** (table), map, itinerary | modes merged here (deviation): a separate section repeated the hero time range |
| 8 | Optional routes | only for detours with a confirmed or provisional status, and for alternative ways |
| 9 | In the app for this tour | configured features only |
| 10 | Before you go (practical) | start, getting there, finish, tickets, accessibility… |
| 11 | Questions about this tour | generated from the record, plus authored extras, plus a Help link |
| 12 | Related tours | hidden when none |
| 13 | Final action | names the tour, price and preview |

Page length (EN): desktop 4,075 → 6,377 px; tablet 5,398 → 7,936 px; phone 6,126 → 9,018 px. The added length is the practical section, the modes table, eight generated FAQs (collapsed) and the listen section, which is no longer beside the hero. Sections without content are not rendered (the handoff page is 5,324 px).

## C. Purchase component and actions

| State | Ticket | Red action | Secondary | Bar |
|---|---|---|---|---|
| Imperial Vienna | "Price for the whole tour", **€6.99** / **6,99 €**. "Covers 2 phones: listen together, each on your own". "The first 2 stops are free; you pay only to continue" | **Try 2 stops free in the app** → `/get-app/?tour=imperial-vienna` | Listen to a sample | yes |
| no preview | price, phones | Get the app | sample / See the route | yes |
| one phone, 1 free stop | "Covers one phone" | Try stop 1 free in the app | | yes |
| free tour (mutation) | "Free tour", "The whole tour is free." | Get the app | | yes |
| temporarily unavailable | "Temporarily unavailable", price muted, "can't be bought or started" | none | See tours in X | no |
| price not announced (handoff) | "Not announced yet" | none | See the route | no |

- No struck €9.99 and no launch label on Imperial Vienna (record `display: false`). A fixture whose record allows them still shows them.
- Each action button says "in the app", because nothing plays on the website.
- The get-app page shows "You are getting the app for Imperial Vienna. Back to Imperial Vienna" only for a `?tour=` value in the generated list of tours on sale. Hostile or unknown values show nothing (tested).
- No deep link, checkout or app-store change. The download flow is unchanged.

## D. Desktop and phone conversion

| Item | Decision |
|---|---|
| Desktop sticky panel | **Not used.** The route, itinerary and optional-route grids need the full width. A sticky side column would narrow them or leave a tall empty column. The header keeps "Get the app". The final action repeats the purchase. |
| Phone bar (≤980 px) | Price, one line and one red action. Appears after the ticket has scrolled above the viewport. Hidden before the final action, over the footer and while the menu is open. When hidden it is `visibility:hidden`, `inert` and `aria-hidden`. Uses `env(safe-area-inset-bottom)`. `scroll-padding-bottom` keeps focused items clear. No slide with reduced motion. Not rendered for paused or unpriced tours. |
| Checked | 390×844 EN/DE; landscape 844×390, 667×375, 568×320 (≤25% of the height); 980 vs 981 px; keyboard focus ring; a focused FAQ item is not hidden under the bar; German label fits at 390 px; the sub-line hides ≤380 px. |

## E. Audio preview and modes

| Kind | Label on the page |
|---|---|
| Device voice (Imperial Vienna) | "Device-voice demonstration · not the recorded narration" plus a lead saying so. The phone, sentence progress, controls, status and fallback are unchanged (`demo-player.js`). |
| Recorded sample (`audio_sample`, kind `recorded`) | "Recorded narration from this tour": play/pause (the label names the next action), progress bar, real duration from the file, polite status, error message, optional transcript |
| Representative recording | "Representative recording, not from this tour" |
| Real preview | "The real free preview is in the app: the first 2 stops of this tour." |

- No audio file exists for any real tour, so recorded playback is tested with a 6-second **test tone** in the fictional fixture. It is labelled as not narration.
- The app audio package was not imported.

Modes table: name (+ description), estimated time, narration length (only when measured). Notes:
- "Estimates for the whole walk. Your own pace changes them."
- "Narration length is measured audio, not walking time."

Nothing says a mode changes the route. Imperial Vienna shows Short 1 h 30 / Balanced 2 h / Full 2 h 30 with no narration column, because its audio length is unknown. A single mode without a description shows no table.

## F. Route, itinerary, optional routes

| Component | Behaviour |
|---|---|
| Route facts | Pills: point to point / circular, "6.1 km core route", unique walking stories, brief stops, optional stops, detours. |
| Map | Only when every numbered stop has coordinates. Inline SVG drawn to scale. Draws a walked path only from `route.geometry`; without it, dotted joins with the caption "they are not the walking path". No tiles and no paid dependency. Imperial Vienna and the handoff have no coordinates, so there is no map. |
| Itinerary | Numbered core stops; flexible stops (dashed card + tag); brief stops (compact, unnumbered); stories between stops, with excerpts from story records; a pointer where a detour leaves. Navigation entries are hidden. >8 stops: two columns. >14: story notes collapse behind "Show the story notes", while stop names always stay visible. Existing `#stop-NN` / `#story-NN-NN` anchors are kept, so story links from other pages still land. |
| Optional routes | Cards: kind, title, summary, "+350 m walking", "about +n on foot" (route time only), leaves after / rejoins at (by number), stops, and stories (a repeat is marked "also on the main route"). "Optional routes are not counted in the N stops." |

## G. Features and practical information

**Features:** configured per tour, with the status shown and the requirement holding. New icons for GPS and Q&A.

| Tour | Features shown |
|---|---|
| Imperial Vienna | 12 stops / 8 stories, pace, offline. No Q&A (provisional), no detours (unknown). |
| Fixture "Long Shore Walk" | adds "Starts where you are" (GPS) and "Ask your guide" (Q&A confirmed and available) |

Phones and the free preview are stated in the ticket, not here.

**Practical:** start location, getting there, finish (+ authored end note), tickets, setting, surface, steps, preparation, internet (derived from the offline feature).
- Accessibility always shows a row: "We don't have verified accessibility information for this route yet."
- No hours, ticket prices or access conditions were added.

## H. FAQs and related tours

**FAQs** (Imperial Vienna, generated in order):
1. Where does the tour start? / Where does it finish?
2. How much time? (per mode)
3. What does one purchase include? ("The whole tour for €6.99: 12 stops and 8 walking stories. One purchase covers 2 phones.")
4. Can I try it first?
5. Languages
6. Can I choose how long it takes?
7. Tickets

Then the authored question "Can I walk it in the evening?", and a link to the Help centre. Answers come from the same fields as the ticket, so they can't contradict it.

Three authored FAQs are kept off the tour page in `next/` (`on_tour_page: false`, reason in `_task09`):

| Authored FAQ | Why it is off the tour page |
|---|---|
| two of us | covered by the generated purchase answer |
| tickets | covered by the generated tickets answer |
| step-free | unsupported accessibility claim; decision M2 |

The Help centre is unchanged.

**Related tours:**
- Order: editorial `related` → same destination → shared theme → other tours on sale.
- Never the tour itself, paused, coming soon, draft or archived. At most 3, in a fixed order.
- Imperial Vienna: no other tour on sale, so the section is hidden. The final action still offers "Explore other tours".

## I. Demonstrations

| Dataset | URL | What it tests |
|---|---|---|
| Real (next/) | `/preview/tours/imperial-vienna/`, `/preview/de/tours/imperial-vienna/` | approved provisional values, unchanged |
| Proposed handoff | `/preview/handoff/tours/vienna-imperial-city-90/` (+ `/de/`) | §14 values only. Each value has a "Proposed" marker, plus a page note. |
| Fictional (24 tours) | `/preview/fixtures/tours/…` | see the table below |

Handoff page details:
- Title "Habsburg Vienna, the Family Business"; 90 min estimate; 2.0 km core route.
- "9 core stops" plus 1 brief stop; "7 more stops … names not listed yet" for the stops not named in the handoff.
- 25 unique stories (27 occurrences are never shown).
- 3 detours: +241 m / +4 min, +426 m / +6 min, +626 m / +10 min, each labelled "on foot".
- Narration lengths 48 min 53 s / 54 min 08 s / 58 min; English only; Q&A not advertised.
- No price, no action, no bar. Branch points: "Not specified yet".
- Separate dataset `fixtures/handoff/`. Every record is `demonstration` + `proposed_handoff`; such a record in production content fails validation. It renders only the tour page.
- German text was not supplied, so the English text is shown on the DE page too.

| Fictional configuration (brief §20) | Fixture |
|---|---|
| short, 5 stops · one mode · no companion (1 phone) · 1 free stop | elm-avenue |
| ~30 stops · circular · custom mode names · recorded sample + transcript · 4 languages · CHF · 4 phones · Q&A confirmed · GPS · highlights · story told twice · editorial related · no tour artwork | **long-shore-walk** (new) |
| multiple detours + alternative branch · map with geometry · shared stories · flexible + micro stops · visible reference price | harbour-lights (coordinates/geometry added) |
| no preview · several languages | port-aster-after-dark |
| no audio sample · long EN/DE titles | long-title-walk |
| temporarily unavailable · Q&A unknown | greywater-mills |
| Q&A unavailable · circular | merchants-and-mints |
| JPY / CZK / EUR | kiyora-* / old-town-vellen |
| no related tours · free tour · no artwork · detour without branch points · Q&A states | mutations in `test_task09.py` |

## J. Screenshots

`reports/task09/screens/`:
- `compare/`: full pages, before | after, for Imperial Vienna EN/DE and Harbour Lights at desktop 1440, tablet 834 and phone 390.
- `before/`, `after/`: first screens. `after/` also has full pages of the 30-stop, paused and handoff tours.

## K. Files and architecture

| Path | Change |
|---|---|
| `tools/content/tour_page.py` (new) | all tour-page parts and conditions (`[[hg:tp:*]]`, `[[hg:if:tp_*]]`) |
| `tools/content/render.py` | mixes in `TourPage`; `shown()` follows the dataset's shown states; tour-level duration fallback; custom mode names in the catalogue; `js:tour_context` |
| `tools/content/model.py` | optional fields (§19.1 CONTENT); handoff dataset rules; `proposed` displayable only in the handoff dataset |
| `tools/content/generate.py` | `demonstration.only_kind`; `canvas:check` default canvas path (the npm script crashed before) |
| `tools/build.py`, `build_preview.py` | copies audio samples; builds `/preview/handoff/` (tour page only, other links point to the preview); skips 404 pages in a tour-only build |
| `tools/build_showcase.py`, `canvas_assets.py` | tolerant selectors; `HG_TP` component marker |
| `next/templates/tour.dc.html` | new template (all text from `ui.json`) |
| `next/templates/pages/PM-GetApp.dc.html` | tour context line |
| `next/components/tour/tour-page.js` | bar, sample player, notes toggle |
| `next/content/` | `ui.json` (+184 EN/DE strings), `features.json` (gps, qa + icons), `site.json` (`tour_page`), `faqs/imperial-vienna.json` (3× `on_tour_page: false`) |
| `next/css/site.css` | Task 09 block (`.tp-*`, `.it-*`), no tour-specific selectors |
| `fixtures/content/`, `fixtures/handoff/` | new fixture tour, stops, stories, test tone; handoff dataset |
| `DESIGN.md` §21, `CONTENT.md` §19 | components and content rules |
| `reports/task09/` | screenshots, QA scripts and outputs |

No new required fields: every Task 09 field is optional, and the production catalogue validates with 0 errors and 0 warnings.

**Canvas preparation:** `canvas_assets.py check --review` lists `site.css` as PENDING upload at promotion and `tour-page.js` as inline in 2 pages. The approved canvas check passes (3 uploads, 0 problems; 16 pages, 0 drift).

## L. Tests executed

| Suite | Result |
|---|---|
| Content suites (`run_all.py`, includes the new `test_task09.py` with 80 checks) | 16/16 |
| `npm test` (default site) | 0 failures |
| Tour-page browser QA `qa9.py` (bar, sample, demo, itinerary, FAQ keyboard, touch targets, 8 pages × 20 widths incl. breakpoint edges, one-font, language switch, get-app context, console) | 55/55 local; 55/55 under `/HermitGuide-website/` |
| Contrast, tour-page components (550 samples, 7 pages) | 0 below threshold |
| Catalogue QA `qa7` / `qa71` | 61/61, 80/80 |
| Destination QA `qa8` | 64/64 |
| Layout `widths8` / breakpoints `widths8bp` | 80/80, 96/96 |
| Destination contrast `contrast8` | 237 samples, 0 failures |
| Homepage, walk, board, demo `qa6` (preview) | 358/358 (log in `reports/task09/qa/qa6-preview.log`; the JSON result file was not written because I passed a folder as its path) |
| Default site unchanged | `npm run build`: no file outside `site/preview/` changed; `src/` unchanged; canvas check 0 drift |

Tests changed with intent kept:

| Test | Old assertion | Now |
|---|---|---|
| catalogue_states A | "1 phone included" | also accepts "Covers one phone" |
| catalogue_states C | `aria-disabled` "Temporarily unavailable" span | also accepts the ticket kicker and requires no purchase action (`data-tp-cta`) |
| catalogue_states E | `aria-disabled` on the Greywater tour | same as C |
| workflow: availability | `aria-disabled` span | same as C |
| workflow: related | "no related-tours component exists" | the paused tour is not offered as related |
| task08: Vienna facts | start sentence on the tour page | the start location and access from the same stop record |
| qa7 / qa71 (browser) | fixture counts 23 / 13 / Italian 1 | 24 / 14 / 2 (one fictional tour added) |

Not tested:
- Screen readers.
- Real phones with notches (safe area checked only as a CSS rule).
- Audio on real devices.
- Full WCAG conformance.
- Conversion effect (no visitor data).

## M. Limitations and decisions for the product owner

| # | Item |
|---|---|
| M1 | Promote the new tour page (and the get-app context line)? |
| M2 | The "step-free route" FAQ (approved site, and still in the Help centre) has no supporting field. Kept off the tour page in review. Confirm the feature or retire the answer. |
| M3 | Imperial Vienna has no `highlights`, so no highlights section. Supply verified highlights if wanted. |
| M4 | No recorded narration file exists; the listen section stays a device-voice demo. The phone caption (approved copy) still says the app plays recorded narration. |
| M5 | No coordinates or geometry for Vienna, so there is no map. |
| M6 | Page length grew by about 50%. Alternatives: drop the generated FAQs that repeat the ticket, or collapse practical information on phones. |
| M7 | The handoff demo shows English text on the DE page (no German supplied). |
| M8 | Chromium only. |
| M9 | Promotion needs a `site.css` upload to the canvas (blob update) and the canvas republish. |

## N. URLs and confirmations

| What | URL |
|---|---|
| Tour page, EN | https://ristohajdukovic.github.io/HermitGuide-website/preview/tours/imperial-vienna/ |
| Tour page, DE | https://ristohajdukovic.github.io/HermitGuide-website/preview/de/tours/imperial-vienna/ |
| Handoff demo | https://ristohajdukovic.github.io/HermitGuide-website/preview/handoff/tours/vienna-imperial-city-90/ |
| Fixtures | https://ristohajdukovic.github.io/HermitGuide-website/preview/fixtures/tours/long-shore-walk/ · …/harbour-lights/ · …/greywater-mills/ |
| Get-app context | https://ristohajdukovic.github.io/HermitGuide-website/preview/get-app/?tour=imperial-vienna |

- **Rollback:** `f31324e`. Promotion has not happened, so there is nothing to roll back on the default site.
- The default website and the canvas are unchanged: the build diff is limited to `site/preview/`, and canvas `1796405915-b637` was not republished.

### Deployed check (GitHub Pages, Chrome, after commit `b42b3a5`)

| Check | Result |
|---|---|
| Preview EN price, struck price | €6.99, none |
| Preview DE price | 6,99 € |
| Red action | `/HermitGuide-website/preview/get-app/?tour=imperial-vienna`, "Try 2 stops free in the app" |
| FAQ order | start, end, time, buy, try, languages, pace, tickets |
| Stops, detour section, Proposed markers | 12, none, none |
| Handoff page | title present, 42 Proposed markers, no purchase action |
| Fixture audio file under the nested path | 200 audio/wav |
| Default `/tours/imperial-vienna/` | unchanged (old markup, "First 2 stops free") |
