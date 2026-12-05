# Task 10: informational pages, stories and verified copy: report

Baseline `ee3f7e8`. All Task 10 work is in `next/` and served at `/preview/`. The default site, the 16 canvas pages and `src/` are unchanged: the default build is byte-identical to the baseline (`diff -rq` over every file except `preview/`), `canvas:check` shows 0 drift and the canvas artifact was not republished. Nothing was promoted. Testing was Chromium only.

## A. Scope and what changed

| Area | Result |
|---|---|
| Stories index | All public stories, honest actions per card, place filter only when useful |
| Story page | Generic `/stories/{slug}/` template; publication states editorial / excerpt / private; no production story qualifies yet, so the demo pages are fixture-only |
| How it works | Six-step journey; platform capabilities separated from a per-tour list built from the records; shared caption |
| About | Purpose and philosophy built from the proposed directions; placeholders and per-tour promises removed |
| Help | Nine categories, duplicates consolidated, tour and city answers tagged and linked, assurances corrected |
| Get the app | Generic and tour journeys separated; honest QR text and store state |
| Partners, Press, Contact | Audiences and four-step workflow; real downloads only; four inquiry types |
| Vienna | 14 claims verified (16 register entries); data-driven “which tour today” answer |
| Registers | `editorial/verification.json` extended; new `editorial/claims-register.json` (30 entries) |
| Tests | `test_task10.py` 112/112; all 17 suites pass; browser QA 38/38 new, 573 regression checks |

## B. Audit and page-purpose matrix

The baseline screenshots are in `task10/screens/before/` (9 pages × EN/DE × 1440/834/390).

| Page | Problems found (baseline) | Purpose | Primary action |
|---|---|---|---|
| Stories | 4 hand-picked cards with no actions; “Now playing” card with no audio; “Most audio tours”; “every tour we publish” | Discover stories | Read / Listen / Discover the tour / Coming soon |
| How it works | “2 phones included with every tour”, “join anywhere”, “map … no data”, “Short, Balanced or Full” as a platform feature, “ask by voice or text”; restore-purchase placeholder in FAQ; WhatsApp hours | Explain the journey | See all tours |
| About | Founder, team and “Why Hermit” placeholders; “Every tour: 2 phones”; “Buy once … keep it” | Purpose and philosophy | Tours / How it works |
| Help | 6 mixed groups; duplicate questions; “available for iPhone and Android”; “buy it once and keep it”; tickets answer true for one tour only; support placeholders | Find an answer | Topic links / contact form |
| Get the app | “Scan … to download” (QR opens the same page); badges linking back to the page; “Try any tour” | Install | Store (when linked) |
| Partners | Schools and travel-writer offers; “walk from your door”; `[partners email]` | Partner inquiry | Form |
| Press | `[Year]`, `[Name, role]`, `[tour price]`; “As featured in” logos; “Download ↓” links to `#kit` | Press resources | Downloads |
| Contact | Address and email placeholders; WhatsApp hours | Route questions | Form |
| Vienna | 14 unverified register claims; hand-written “which tour today” | Destination | Tours |

## C. Stories index (§4)

- Lists every public story of published destinations in the page language: `stories.index` placement pinned first, then the rest, “coming soon” last. Production: 9 Vienna stories (was 4).
- Each card action exists only when its target exists:

  | Action | Condition |
  |---|---|
  | Read the story | the story has a page |
  | Listen to a sample | it has shown audio (play icon only then) |
  | Discover the associated tour | one tour; with several: “Told on N tours” plus links |
  | Coming soon | a label, not a link |

- The place filter appears only with ≥2 places and ≥8 stories (`site.json` `stories_index`). The chips use `aria-pressed` and a live count. Without JavaScript, the chips are hidden and every story is listed.
- The hero card says “A story on the way” and appears only when a public story with an excerpt is placed.

## D. Story pages and publication states (§5)

| `visibility` | Public | Page |
|---|---|---|
| editorial | card + page when the article is approved | `/stories/{slug}/` |
| excerpt (all 9 production stories) | title (+ short excerpt) | none |
| private | title inside its tour route only | never |

**Validation rules**
- An approved article needs ≥3 paragraphs and ≥250 words in every language it is shown in, at least one source, and ISO dates.
- Narration fields are refused.
- A private story may not carry an excerpt, article or audio, and may not be placed.
- `test` audio is refused in production.
- A language-only story may not be on a tour route.

**Page contents**
- Breadcrumbs, a history/legend/mixed label, body and sources.
- “Where you hear it”, with one link per tour to its `#story-NN-NN` anchor. The browser check confirmed each anchor exists.
- The sample player, related stories, and links back to the destination and to all stories.

No production story has an approved article, so there is no production story page. The demonstration pages are fixture-only (fictional, noindex, bannered):
- `/preview/fixtures/stories/the-lighthouse-keepers-ledger/`
- `/preview/fixtures/stories/nets-and-knots/`
- `/preview/fixtures/stories/the-weavers-strike/` (English only)

The handoff dataset builds no story page.

## E. How it works (§6)

- **Six steps:** choose · try it first · get it in the app · walk to the start · listen as you walk · pause when you like.
- **“On every walk” (platform):** location-started stories · stories between the stops · no group or booked time.
- **“Depends on the tour”:** computed from the tours on sale for preview, companion, lengths, questions, detours and offline. Today all but detours show “On Imperial Vienna”; detours show “Not confirmed for the tours on sale today”.
- **Caption:** Home, How it works and the tour page carry the exact caption in EN and DE: “This demonstration uses your device's voice to illustrate the listening experience. It is not the finished narration.” The demo player’s idle line no longer claims recorded narration.
- **Claim engine:** a new optional `single` form names the one tour on sale (“Imperial Vienna: 2 phones included…”). With several tours the copy says “every tour on sale today”. `src` output is unchanged.

## F. About (§7)

- **Hero:** “We wanted a different way to explore.” and “Hermit Guide grew from a simple idea: a guide should follow your curiosity, not the other way around.” Both are used as proposed directions; neither is presented as a quote.
- **Removed:** the founder, team and name placeholders, plus the per-tour promises (2 phones, buy once).
- **Added:** two purpose boxes and four beliefs, with CTAs to the tours and to How it works.

## G. Help (§8)

| Category | Answers |
|---|---|
| Getting started | 3 |
| Choosing a tour | 7 (incl. data-driven Vienna answer) |
| Listening and navigation | 5 |
| Tour modes and flexibility | 3 (2 new) |
| Companion listening | 1 |
| Pricing and previews | 3 |
| Offline use | 1 |
| Accessibility and practical information | 5 |
| Technical help | 1 (new) |

- **Consolidated:**
  - “Do I have to join a group?” is merged into “Do I need to book a time?”.
  - The duplicate Imperial Vienna duration answer is dropped.
  - “Mobile data in Vienna” now appears only on the Vienna page.
- **Tagged:** answers about a single tour or city say so and link to that page.
- **Not invented:** refund, purchase-restoration and support procedures. The How-it-works restore placeholder was removed and these are listed in N.

## H. Get the app (§9)

- **Generic journey (no `?tour`):** install · choose a tour · download on wifi.
- **Tour journey (`?tour=imperial-vienna`):**
  - It names the tour, its narration languages and its preview, and keeps the back link.
  - The id is validated against the list, as in 09.1.
  - `font=one` and the language switch keep the context; this was checked in the browser.
- **Stores:** with no store URL configured, the badges on this page are shown as not yet linked with a note (EN/DE). No store, deep link or QR behaviour is invented.

## I. Partners, Press, Contact (§10–12)

**Partners**
- Audiences: hotels, hostels, apartments and short-term rentals, tourism businesses.
- Value and the “one rule”, followed by a four-step workflow.
- The form is unchanged; its type options now follow the audiences.
- No commission, terms or dashboard.

**Press**
- A one-sentence description and a one-paragraph description. Features are described per tour.
- The fact sheet comes from the records (founded/founder rows removed).
- Downloads: icon SVG/PNG, figure, walk artwork, sharing image. All five links resolve in the built preview.
- Palette from the CSS tokens, the three typefaces, and a “not available yet” card for screenshots, photos and the fact sheet.
- Coverage section removed.

**Contact**
- Four inquiry types: customer help, partnerships, press, general.
- The form labels, topics and validation are unchanged.
- The placeholders and hours are removed; the imprint link stays.

## J. Claim verification (§13)

Accessed 2026-12-05. `wien.gv.at` pages refused fetching (robots.txt unreachable), so those sources are recorded as **search snippets** and none is reported as read in full. Full source records are in `next/content/editorial/verification.json`.

| # | Original | Outcome | Published wording | Key sources |
|---|---|---|---|---|
| 1 | reaches the city in about 36 hours, without a single pump | Verified with qualification | without a single pump · about one to one and a half days | wien.gv.at Wiener Wasser (weg, Kläfferquelle, video 116520) |
| 2 | around 1,800 drinking fountains are free to use | Verified with qualification | Around 1,800 public drinking fountains…; many are turned off in winter | wien.gv.at Wasserversorgung, ORF Wien, wien.gv.at winter break |
| 3 | No other city has more vineyards within its limits | Unsupported | Unusually for a big city, Vienna grows wine inside its own limits | wien.gv.at Wiener Wein; LK Wien (promotional) |
| 4 | about 700 hectares | Outdated (sources 588–700 ha) | several hundred hectares | wien.gv.at (700), wien.info (≈600), Austria-Forum (588), ORF (>650) |
| 5 | A branch … means it is open | Verified with qualification | bundle of pine branches … often with “Ausg’steckt” | wien.info Heurige; wien.gv.at wine taverns |
| 6 | stay all afternoon on one cup. The water comes free. | Unsupported as a rule | welcome to linger … a glass of water usually comes with it | WienTourismus press article |
| 7 | UNESCO … “only the coffee is found on the bill” | Verified with qualification | Austria’s UNESCO inventory … “but only the coffee is listed on the bill” | unesco.at national inventory (2011) |
| 8 | first made so carriage drivers’ coffee stayed warm | Unsupported (popular account) | The usual story says… | wien.info fun facts |
| 9 | Every Saturday from 6:30 | Verified | unchanged | wien.gv.at Flohmarkt (updated 30.06.2026), wien.info |
| 10 | around 400 sellers | Verified with qualification | unchanged | wien.info (“etwa 400”), wien.gv.at (“Rund 400”) |
| 11 | Tram 71 once carried coffins | Verified with qualification | From 1918, … for some years | Mobilitätsagentur Wien PDF; Der Standard (1918–1928) |
| 11b | so locals still say it | Outdated | older Viennese may say … “has taken the 71” | Spotted by Locals, Falter |
| 12 | moved there in 1888 | Verified | reburied there in 1888 | Wien Geschichte Wiki (Beethoven, Schubert), Beethoven-Haus Bonn |
| 13 | Six things most visitors miss. | Unsupported | Six local tips. | — |
| 14 | The Vienna most visitors walk past. | Unsupported | The Vienna you might walk past. | — |

German copy carries the same corrections. The register keeps `status` (for the Task 08 tests) and adds `original`, `outcome` and `sources[]` (URL, publisher, publication date where shown, access date, evidence, inspection method).

## K. Claims register and data-driven answers (§14–15)

- **`next/content/editorial/claims-register.json`** (+ `task10/claims-register.md`) has 30 entries with claim, pages, evidence, state, scope and correction. 20 were corrected, 2 verified, 1 unsupported (Home, out of scope), 5 unresolved (need the product owner or the app) and 2 flagged (legal pages only).
- **Vienna “Which tour can I walk today?”** now comes from `{destination:vienna.walk_today}`. The test covers every case: 0 tours, 1 on sale, several on sale, upcoming only, paused, and mixed with coming soon. Production reads “Today you can walk Imperial Vienna: … Five more tours are marked “Coming soon” on this page: they cannot be walked yet.”

## L. SEO and architecture (§16–17)

| Item | Implementation |
|---|---|
| Titles / descriptions | New descriptions for Help, How, About; story pages `{title}: a story from {destination}` |
| Canonical / hreflang | Unchanged mechanism; language-only pages list only their languages (no `x-default` without the default language) |
| OG | `og:type article` on story pages |
| Breadcrumbs | BreadcrumbList on story pages (Home › Stories › title) |
| Article data | Only with recorded author and date (fixture page shows it; the second fixture page correctly has none) |
| Sitemap | Story pages only when built in production (none today); preview/fixtures noindex and excluded |

- **Story content** is generated from records (`story_page.py`, `info_pages.py`). Pages are registered from `site.json` `routes.story`, so `src` without that route builds nothing new.
- **Language:** all new UI text is in `ui.json` or `de.json`. `i18n:report` shows 0 untranslated strings.
- **Task 11:** template text still goes through `de.json`; moving it into records belongs to Task 11.

## M. Scalability tests and QA (executed, Chromium only)

**Fictional fixture data** (never published to the default site; checked)
- 41 fixture stories, 38 public per language: 3 editorial pages, 1 draft, 1 private, EN-only, DE-only, long title, missing art, representative and test audio.
- One story on 2 tours and one on an archived tour.
- Indexes with 0 and 1 story are tested by mutation.
- Destinations with 0, 1, several, upcoming-only and paused tours are tested in walk-today.

| Suite | Result |
|---|---|
| `test_task10.py` (unit + built site) | 112/112 |
| All content suites (`run_all.py`) | 17/17 |
| `qa10.py` (overflow 320–1440 × 18 pages, contrast 1,300 samples, filter, no-JS, listen, anchors, Help links, Get-app journeys, caption, placeholders, console) | 38/38 |
| qa6 (walk, board, phone demo) on preview | 358/358 |
| qa7 / qa71 / qa8 / qa91 on preview | 61/61 · 80/80 · 64/64 · 71/71 |
| contrast91 / widths8 | 462 samples, 0 below; 80 views, 0 overflow |
| Default site vs baseline | byte-identical; canvas:check 0 drift |

**Legacy tests updated to the new copy** (strings only, not the assertions)
- task08: the Vienna answer.
- task09 and homepage: the caption.
- catalogue states: claim sentences moved to other pages; “every tour on sale today”.
- Fixture Help placements use general answers.

**Page heights** (`task10/heights.json`)

| Change | Pages |
|---|---|
| Shorter | About −20% / −22% |
| Longer, from content added | How +17% / +20%, Stories +12% / +22%, Help +9% / +8% |
| Within ±3% | others |

## N. Open items, decisions needed, next steps

1. **Promotion:** not done. Needs product-owner review of `/preview/`. Promotion would then:
   - copy `next/` to `src/`
   - upload the CSS blob
   - republish the 16 canvas pages with `shared_live:"public"`
2. **Product owner to supply or confirm** (not invented):
   - support channel and hours
   - refund and purchase-restoration procedure
   - store URLs
   - founder story, team and company details
   - app screenshots and photos
   - press contact
3. **Unresolved product behaviour** (app repository not accessed):
   - stories restart near places
   - story length
   - GPS start
   - pause and resume
   - font licences for press use
4. **No production story page yet.** A Vienna story needs an approved article (≥250 words, sources) before `/stories/{slug}/` exists.
5. **Flagged, not changed:**
   - Terms (“2 phones included with each tour”)
   - Privacy and Imprint placeholders
   - Home hero “most visitors walk past” and the “Ask the city” section (outside Task 10 pages)
6. **Testing gaps:**
   - Chromium only; no Safari or Firefox runs.
   - Screen readers not tested.
   - The `wien.gv.at` sources were seen as snippets only.
7. **Task 11:** move template text into records and review the German editorial copy of the new pages.

## Files

- **Content and templates:** `next/content/*`, `next/templates/` (story template + 9 pages), `next/i18n/*`, `next/css/site.css`, `next/components/demo-player/`
- **Tools:**
  - `tools/content/story_page.py`, `info_pages.py`
  - `model.py`, `render.py`, `generate.py`
  - `build.py`, `build_showcase.py`
- **Tests and fixtures:** `tools/content/tests/test_task10.py`, `fixtures/content/{stories,site,placements,tours}`
- **Docs:** `DESIGN.md` §22, `CONTENT.md` §20
- **Reports:** `reports/task10/` (screens before/after/fixtures, qa, heights, claims register)

## Deployed check (GitHub Pages, after `d767359`)

The Pages workflow for `d767359` succeeded. Fetched after deployment:

| Page | Result |
|---|---|
| `/HermitGuide-website/preview/stories/` | Task 10 page: “The stories.”, “Nine stories from Vienna, told on the walk.”, 9 cards (the last one “Coming soon”, no link), first action “Discover the associated tour”, no “Now playing” |
| `/HermitGuide-website/stories/` | Unchanged approved page (“Now playing · on the way”, “A few stories you could hear.”), as expected before promotion |
