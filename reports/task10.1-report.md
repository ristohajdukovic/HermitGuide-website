# Task 10.1: editorial final refinement and promotion: report

Baseline/rollback reference `ee3f7e8`. Reviewed preview commit `5634444`. Promoted to `src/` and the canvas in this task. Browser testing was Chromium only. Website promotion is **not** commercial launch approval: see section 6.

## 1. Final story-publication rules

| State (`visibility`) | What is public | Page |
|---|---|---|
| `editorial` | card, page, sources, optional sample | `/stories/{slug}/` once `article.status` is `approved` and the story is available |
| `excerpt` (all 9 Vienna stories) | title and short excerpt on cards and tour routes | none |
| `private` | nothing; with `label_public: true`, only its title as a label inside its tour route | never |

**Private stories**
- A private story may not carry `excerpt`, `article`, `audio_sample`, `slug` or `art`.
- It cannot be placed, and narration fields are refused anywhere.
- Without `label_public`, its route shows “A story on the way”.

**Exposure test**
- `test_task10_1.py` scans every HTML, JS, JSON and XML file of the built fixture site:
  - The unlabelled private title appears nowhere.
  - The permitted label appears only on its own tour page and that page's script.
  - Neither appears in social metadata, structured data, sitemaps or search (also checked in the browser against `HG_INDEX`).
- Production holds no private, fixture or fictional story text.

**Article length**
- `site.json` `story_page` sets a guideline of 3 paragraphs and 250 words.
- A shorter approved article is published only with `article.length_exception`, which records who approved it and why. The test confirms such an article gets its page.
- Below `floor_words` (60), or with an empty body, nothing is published.

**Approval**
- Approval, sources and localization rules are unchanged.
- None of the Vienna stories is published as an article.

## 2. Product-claim verification-state behaviour

| Record state | How it works per-tour line | Site-wide sentences |
|---|---|---|
| confirmed, one tour | “On Imperial Vienna” | `single` form (“Imperial Vienna: First 2 stops free.”) |
| confirmed, every tour on sale (2+) | “On every tour on sale today” | `uniform`/`all` forms |
| provisional (today: all Imperial Vienna features) | “Planned for Imperial Vienna · not yet confirmed” | `single_provisional` / `provisional` forms, conditional and benefit-first (“Where a tour offers free preview stops, try them before you buy.”) |
| unknown / proposed (detours) | “Not confirmed for the tours on sale today” | — |

- **Q&A:** shown as “Planned … · not yet confirmed”. The Home section already says “planned · online only”, and its text is now conditional. The proposed handoff (Q&A disabled) was not imported.
- **Unchanged:**
  - Tour record, prices (€6.99 / 6,99 €, no struck price or discount), durations and narration languages.
  - Commercial presentation on the tour page.
  - Get-the-app tour context.
- **Tests cover:**
  - single provisional and single confirmed (by mutation)
  - several tours, provisional and confirmed
  - mixed states (legacy catalogue-state suite)

**App behaviour.** GPS trigger, returning near a place, replay, pause and resume, story length, offline audio and download requirements are now described only as the intended concept: “built around your location; each story belongs to a place on the route”. The device-voice demonstration and its disclaimer are unchanged.

**Copy removed** from Help, How it works, Get the app, Stories, Vienna FAQ and Home:
- “starts playing”
- “play again when you are back near them”
- “Mobile data can be off”
- “Once downloaded…”
- “pause the story”
- “finish another day”
- “a few minutes”
- “timed to fit”

## 3. Corrected Stories index wording

| | Before (Task 10) | Now |
|---|---|---|
| Lead (EN) | “Nine stories from Vienna, told on the walk.” | “Eight stories on tours you can walk today, from Vienna. One more comes with an upcoming tour.” |
| Lead (DE) | “Neun Geschichten aus Wien …” | “Acht Geschichten auf Touren, die du heute gehen kannst, aus Wien. Eine weitere kommt mit einer kommenden Tour.” |
| Heading | “The stories.” | unchanged (destination-independent) |

**How stories are counted**
- **Listenable:** an available story told on a tour available today.
- **Upcoming:** a coming-soon story, or a story told only on coming-soon tours.
- **Other:** no walkable tour (“N more are not part of a tour you can walk today”).

**Links and labels**
- Cards, Home and destination story cards and story pages never link to a coming-soon or paused tour.
- A story told only on an upcoming tour shows “Coming with an upcoming tour”.
- The card design is unchanged.

## 4. Editorial verification reconciliation

The 14 original claims map to 16 register entries: the water claim is split into two, and the tram claim into history plus the saying. Every entry has an outcome and an `evidence_level`.

- **Full:** at least one source fetched and read in full on 2026-12-05.
- **Snippet-only:** never presented as fully inspected.
- **Refused fetches:** `wien.gv.at` and `falter.at` (robots) are always recorded as snippets.

| # | Original claim | Published wording | Outcome | Fully inspected | Snippet only |
|---|---|---|---|---|---|
| 1 | reaches the city in about 36 hours, without a single pump | without a single pump | Verified with qualification | WienTourismus (water page) | Stadt Wien (3 pages) |
| 1 | (same) | takes about one to one and a half days | Verified with qualification | WienTourismus | Stadt Wien |
| 2 | around 1,800 drinking fountains | Around 1,800 public drinking fountains …; some are turned off in winter | Verified with qualification | ORF Wien (12 Apr 2026) | Stadt Wien (incl. winter note) |
| 3 | No other city has more vineyards | Unusually for a big city, Vienna grows wine inside its own limits | Unsupported → rewritten | WienTourismus (≈600 ha) | Stadt Wien, LK Wien |
| 4 | about 700 hectares | several hundred hectares | Outdated → rewritten | WienTourismus (≈600), Austria-Forum (588), ORF (>650, 2022) | Stadt Wien (700) |
| 5 | A branch … means it is open | bundle of pine branches … often “Ausg’steckt” | Verified with qualification | WienTourismus | Stadt Wien |
| 6 | stay all afternoon on one cup; water free | welcome to linger …; a glass of water usually comes with it | Unsupported → rewritten | WienTourismus (fun facts) | WienTourismus (press doc) |
| 7 | UNESCO “only the coffee is found on the bill” | Austria’s UNESCO inventory … “but only the coffee is listed on the bill” | Verified with qualification | unesco.at (inscribed 2011) | — |
| 8 | first made so carriage drivers’ coffee stayed warm | The usual story says … (tradition, not documented history) | Unsupported → rewritten | WienTourismus | — |
| 9 | Every Saturday from 6:30 | unchanged; tip shows “Checked 5 December 2026” and links to the City of Vienna market page | Verified | WienTourismus | Stadt Wien |
| 10 | around 400 sellers | unchanged | Verified with qualification | WienTourismus | — |
| 11 | Tram 71 once carried coffins | From 1918 … for some years | Verified with qualification | Mobilitätsagentur Wien | Der Standard (1918–1928) |
| 11 | so locals still say it | older Viennese may say … “has taken the 71” | Outdated → rewritten | Spotted by Locals, Mobilitätsagentur | Falter |
| 12 | moved there in 1888 | reburied there in 1888 | Verified | Wien Geschichte Wiki (Beethoven; Schubert, Sept 1888) | Beethoven-Haus Bonn |
| 13 | Six things most visitors miss. | Six local tips. | Unsupported → rewritten | — | — |
| 14 | The Vienna most visitors walk past. | The Vienna you might walk past. | Unsupported → rewritten | — | — |

Two errors in the Task 10 register are now fixed:
- WienTourismus gives 166 wine businesses, not 176.
- Austria-Forum’s 588 ha carries no data year; it is not “2025 figures”.

## 5. Remaining unresolved factual claims

| Wording | Why open |
|---|---|
| “some are turned off in winter” (fountains) | Seen only as a City of Vienna snippet |
| “for some years” (tram 71) | The end year 1928 is only in a Der Standard snippet; the article body was not retrievable |
| “Unusually for a big city” (wine) | Characterisation from a City of Vienna snippet; no full-page source states it |
| Platform description (location-based stories, stories between stops, no group or booked time) | App not inspected (application repository off limits); in the launch-readiness register |
| “Most are history; legends are told as legends” | Editorial policy, product owner to confirm |

## 6. Commercial launch-readiness register

`src/content/editorial/launch-readiness.json` (+ `task10.1/launch-readiness.md`) holds 23 items. **All are open, and none blocks website-design promotion.** The register is not a launch approval, and nothing in it confirms missing information.

| Category | Items |
|---|---|
| Product verification | final tour configurations · GPS-trigger behaviour · pause/resume/replay · story lengths · offline behaviour · recorded narration · companion functionality · conversational questions · purchase restoration |
| Commercial and operational | store URLs · support channels and hours · contact/partner form service · refund procedures · partner commercial terms · company and registration information · legal documentation (Terms’ universal “2 phones included with each tour” recorded for commercial and legal review; Terms, Privacy and Imprint not edited) |
| Brand and editorial | founder and team · app screenshots · photographs · press contact · approved editorial articles · outstanding factual verification · font licensing for press use |

## 7. Form and press resource verification

**Forms (contact, partners)**
- No submission service is configured (`form_endpoint` is empty).
- Submitting validates, then shows “This form is not connected yet, so nothing was sent. Please try again later.” (German: “… daher wurde nichts gesendet …”).
- No success message and no reference to an email address that does not exist.
- Checked in the browser on Contact, Partners and German Contact.

**Press downloads**
- Icon SVG, icon PNG, figure, walk artwork and sharing image all resolve, in the preview and in the promoted build.
- No font files are offered.
- The typefaces card makes no licence claim and points readers to Google Fonts to check each licence.
- Screenshots, photos and the fact sheet stay marked “not available yet”.

## 8. Actual regression-test results

| Suite | Preview (`5634444`) | Promoted |
|---|---|---|
| Content suites `run_all.py` (incl. new `test_task10_1.py`, 57 checks; `test_task10.py`, 113) | 18/18 | 18/18 |
| `qa101.py` | 47/47 | 47/47 |
| qa6 (walk, board, phone demo, reduced motion) | 358/358 | 358/358 |
| qa7 / qa71 (catalogue) | 61/61 · 80/80 | 61/61 · 80/80 (`_p`) |
| qa8 (destinations, incl. nested Pages paths) | 64/64 | 64/64 |
| qa91 (tour page, get-app context, one-font, language switch) | 71/71 | 71/71 |
| widths8 / contrast8 / contrast91 | 80 views 0 bad · 237 and 462 samples 0 below | same |
| Promoted build vs reviewed preview | — | 93/93 files identical apart from the `/preview/` prefix and noindex |

`qa101.py` covers:
- responsive 320–2560 px, incl. the 559/560, 639/640 and 979/980/981 boundaries (252 views)
- contrast (1,300 samples)
- filter, keyboard focus, no-JS, reduced motion, one-font
- forms, private search exposure, the market tip
- the nested GitHub Pages path, caption, anchors, and the Help and get-app journeys

**Legacy tests updated** (the assertions still cover the same things):
- task08: the Vienna answer
- task09 and homepage: the caption
- catalogue states: provisional records now use conditional wording; “every tour” only when all tours are confirmed

**Prices:** EN €6.99 and DE 6,99 €, with no crossed-out price.

## 9. Files and documentation modified

| Area | Files |
|---|---|
| Content | `src/content/{ui.json, site.json, placements.json, destinations/vienna.json, faqs/*.json, stories/vienna.json, editorial/{verification,claims-register,launch-readiness}.json}` |
| Templates | `src/templates/{story.dc.html, pages/PM-*.dc.html}`, i18n `de.json`, `same-in-german.json` |
| Code | `tools/content/{model,render,story_page,info_pages,tour_page,generate}.py`, `tools/{build,build_showcase}.py`, `src/js/dc.js`, `src/components/demo-player/demo-player.js`, `src/css/site.css` |
| Tests | `tools/content/tests/test_task10_1.py` (new), `test_task10.py`, `test_task08.py`, `test_task09.py`, `test_homepage.py`, `test_catalogue_states.py`, `run_all.py` |
| Fixtures | `fixtures/content/{stories,site,placements,tours/(aubrelle-markets, cormorant-coast, elmbridge-retired-walk, oldmere-gardens)}` |
| Docs | `DESIGN.md` §22 (+22.1), `CONTENT.md` §20 (+20.6) |
| Reports | `reports/task10.1/` (launch readiness, claims register, canvas-served.json, qa, screens) |
| Retired | `next/` (review sources) |

## 10. Canvas page and asset verification

| Check | Result |
|---|---|
| Version | `1796484026-0f8c` (was `1796461281-6e93`); 16 generated pages republished, patch mode |
| Sharing | unchanged (public); title unchanged |
| Stylesheet | `src/css/site.css` uploaded as `/_blob/ce303f348c6ec68bb233f440cd07604c` (sha256 `83726d2f…`); linked by all generated pages |
| Page hashes | served = local `src/canvas`: 16/16 |
| `canvas:check` | 16 pages, 0 drifted, 0 missing, 0 extra |
| `canvas:assets --served reports/task10.1/canvas-served.json` | 3 uploads used, served = recorded = repository; inline components current; 0 problems |
| Previous stylesheet | `/_blob/5c520c43…` stays on the canvas for rollback |

## 11. Promotion status, published URL, commit and rollback

| | |
|---|---|
| Status | **Promoted**: `src/` = reviewed preview; `next/` retired; default site rebuilt |
| Preserved | showcase (`/design-system/`), fixture catalogue (`/preview/fixtures/`), `font=one` |
| Reviewed preview commit | `5634444` |
| Promotion commit | `04e7317`; GitHub Pages run 47537678340 succeeded |
| Published | https://ristohajdukovic.github.io/HermitGuide-website/ (informational pages: `/stories/`, `/how-it-works/`, `/about/`, `/help/`, `/get-app/`, `/partners/`, `/press/`, `/contact/`, `/cities/vienna/`, each with `/de/…`) |
| Production sitemap | 32 URLs; no story, preview or fixture URL |
| Rollback | `ee3f7e8` (canvas stylesheet `5c520c43…` kept) |

## 12. Remaining limitations

1. **Testing:**
   - Chromium only; no Safari, Firefox or real-device testing.
   - No screen-reader pass.
2. **Product facts not confirmed:** all Imperial Vienna product facts remain provisional. The website does not confirm them, and the launch-readiness register lists everything still needed.
3. **Snippet-only support:** three wording details rest only on snippet evidence (section 5).
4. **Forms:** they cannot send anything until a submission service is configured.
5. **Out of scope:**
   - Terms, Privacy and Imprint were not edited.
   - Home layout and copy outside the two corrections are unchanged.
6. **Task 11:** template text still uses `de.json`; the localization migration is Task 11.

## Deployed check (GitHub Pages, after `04e7317`)

The shell cannot reach github.io (the egress proxy refused it), so these checks used fetched pages, which are summarised rather than byte-compared. The plain `/stories/` URL first returned the previous copy from a cache; with a cache-busting query it served the new page.

| Page | Result |
|---|---|
| `/stories/?v=04e7317` | “Eight stories on tours you can walk today, from Vienna. One more comes with an upcoming tour.”; no “Now playing”, “Nine stories”, private or fictional text |
| `/de/stories/?v=04e7317` | “Acht Geschichten auf Touren, die du heute gehen kannst, aus Wien. Eine weitere kommt mit einer kommenden Tour.” |
| `/de/how-it-works/` | five features “Geplant für Kaiserliches Wien · noch nicht bestätigt”, detours “Für die heute erhältlichen Touren nicht bestätigt”; German demonstration caption present |
| `/` | Ask the city: “Curious about something? On tours that offer it, ask your guide about the place in front of you.” |
| `/de/cities/vienna/` | “Sechs Tipps aus Wien.”; “Geprüft am 5. Dezember 2026 · Aktuelle Öffnungszeiten (Stadt Wien)”; “Heute kannst du Kaiserliches Wien gehen: …” |
| `/contact/?v=04e7317` | Customer help, Press, Partnerships, General questions; no email address or phone number |
| `/sitemap.xml` | 32 URLs; no `/preview/`; no story page |
