# Task 05 — Homepage UX, product positioning and conversion hierarchy

**Status:** implemented in the review preview only. The default site, `src/` and the canvas are unchanged (section L).
**Review:** https://ristohajdukovic.github.io/HermitGuide-website/preview/ · German `/preview/de/` · several featured tours and Explore by interest: `/preview/fixtures/`
**Rollback reference:** `baad8e4` (Task 04.1).

## A. Audit of the current homepage (baseline screenshots: `reports/task05/`, left column of each sheet)

| # | Area | Confirmed problem | Evidence |
|---|---|---|---|
| A1 | First screen | Hero says “GPS-powered audio walking tours” but promises universal features: “ask questions, and change your route” (Q&A and detours depend on the tour) | hero lead |
| A2 | Discovery | Search sits in the Tours section, below the first screen everywhere | search top 1,074px (1440×900), 1,679px (390×844), 874px (1440×700) |
| A3 | CTA hierarchy | One hero action; no experiential action although the phone demo works; “See all tours” repeated 4× in `main` (hero, tours, walk, comparison) | markup |
| A4 | Storytelling | The stories section (the differentiator) comes after the 3,450px walk demo and the comparison: at 6,356px of 9,020 | section offsets |
| A5 | Repetition | Stories lead + three points restate the same idea (“what a story is / why between the stops / what it changes”) | markup |
| A6 | Tour-specific facts as global copy | Walk steps: “Short 1 h 30 · Balanced 2 h · Full 2 h 30” (Imperial Vienna), “Buy once, keep it for life. 2 phones included”, “answers … in seconds” | walk section |
| A7 | Comparison | Yes/no matrix with unsupported absolutes: guided tour “Stories play where they happened: Yes (Triggered by GPS)”, audio tours “No” for questions / route changes / stories between landmarks | table |
| A8 | FAQ | “Every tour comes in three lengths”; free preview “on every tour, with a few questions to the guide”; offline answer assumes live questions | `faqs/help.json`, claim keys |
| A9 | Metadata | Description ends “Start in Vienna.”; title in a hard-coded fallback table in `build.py`, not in the page | `<head>` |
| A10 | Final section | Store badges only (placeholder links); no route back to the tours | markup |
| A11 | Search defects (also on the default site) | Clicking a result did not open it (the press closed the list first); Tab into the results lost focus to the page | browser test |
| A12 | Scale | Featured renderer used the large editorial card for any number of tours; no inventory-driven interest discovery | renderer |

Not problems: the departure board placement (directly after the hero), the phone demo and its labelling, the stories’ card component, the FAQ component, spacing tokens.

## B. New hierarchy

| # | Section | Change and reason |
|---|---|---|
| 1 | Hero | product label, brand headline, supporting headline, lead, **search**, Explore tours + Hear a story, three benefits |
| 2 | Departure board | unchanged, still directly after the hero |
| 3 | Featured tours | search moved out; tours on sale only; one = editorial card, several = standard cards; own “Explore all tours” |
| 4 | Stories between the stops | **moved up** from 6th; one lead instead of lead + three repeating points |
| 5 | Walk with the Hermit | conditional, number-free steps; one action (How it works) instead of two |
| 6 | Comparison | qualified descriptions instead of a yes/no matrix |
| 7 | Explore by interest | new, shown only with ≥3 themes on sale (fixtures: yes; real catalogue: hidden) |
| 8 | FAQ | seven first-visit questions |
| 9 | Final section | “Your next walk starts here.”: Explore tours + Get the app |

No deviation from the recommended order. Section backgrounds were re-alternated (stories on the band colour, comparison plain) so neighbouring sections stay distinct.

## C. Hero copy

| | EN | DE |
|---|---|---|
| Label | Self-guided GPS audio tours | Selbstgeführte GPS-Audiotouren |
| H1 | Follow your curiosity. | Folge deiner Neugier. |
| Supporting headline | Discover cities through stories, at your own pace. | Entdecke Städte durch ihre Geschichten, in deinem eigenen Tempo. |
| Lead | Put on your headphones, follow the stories and explore on your own terms, from famous landmarks to the little things most visitors walk past. | Kopfhörer auf, den Geschichten folgen und die Stadt auf deine Art erkunden: von den großen Sehenswürdigkeiten bis zu den kleinen Dingen, an denen die meisten vorbeigehen. |
| Search placeholder | Where would you like to explore? | Wo möchtest du losgehen? |
| Actions | Explore tours · Hear a story | Touren entdecken · Geschichte anhören |
| Benefits | GPS-triggered stories · Your own pace · Stories between the stops | Geschichten per GPS · Dein eigenes Tempo · Geschichten zwischen den Stationen |
| Title | Hermit Guide — Self-guided GPS audio walking tours | Hermit Guide — Selbstgeführte GPS-Audio-Stadtspaziergänge |
| Description | Discover cities through stories with Hermit Guide. Explore at your own pace, hear the stories behind landmarks and discover what lies between the stops. | Entdecke Städte durch ihre Geschichten mit Hermit Guide. Erkunde sie in deinem eigenen Tempo, hör die Geschichten hinter den Sehenswürdigkeiten und entdecke, was zwischen den Stationen liegt. |

Changes to the suggested copy: “explore on your terms, From …” joined into one sentence (“on your own terms, from …”); German placeholder is a natural question (“Where would you like to set off?”) because a literal translation does not fit the field on a phone. GPS, phone and pace are carried by the label, lead and benefits rather than a feature list.

## D. CTA inventory (homepage `main`)

| Section | Action | Destination | Purpose |
|---|---|---|---|
| Header (global) | Get the app | /get-app/ | approved global action (unchanged) |
| Hero | Explore tours (primary) | /tours/ | browse everything, no search needed |
| Hero | Hear a story (secondary) | phone demo on the page | experience a story: plays stop 1 of the demo tour with the device voice (labelled), scrolls the phone into view on phones, focuses its control |
| Hero search | results / Browse all tours | tour or city page / /tours/ | targeted discovery; empty-search way on |
| Board | destination links | destination page | secondary discovery (unchanged) |
| Featured | Explore this walk (per card) | tour page | one action per card |
| Featured | Explore all tours | /tours/ | full catalogue |
| Stories | story cards / More about our stories | /stories/ | storytelling |
| Walk | How it works | /how-it-works/ | detail of the experience |
| Interests (when shown) | tour links per theme | tour page | discovery by interest (filtered catalogue links: Task 07) |
| FAQ | See all questions | /help/ | full answers |
| Final | Explore tours · Get the app | /tours/ · /get-app/ | next steps |

## E. Screenshots (before left, after right)

`reports/task05/sheet_desktop.jpg` (1440×900, 1440×700, 1180×800 DE), `sheet_tablet.jpg` (768×1024 EN/DE), `sheet_mobile.jpg` (390×844 EN/DE), `sheet_fullpage_desktop.jpg`, `sheet_fullpage_mobile.jpg`.

| First screen | Before | After |
|---|---|---|
| Search top, 1440×900 / 1440×700 / 390×844 | 1,074 / 874 / 1,679px | 555 / 503 / 460px |
| Headline, search and Explore tours on the first screen | — | 1440×900, 1440×700, 1280×720, 1180×800, 768×1024, 390×844, 360×640 (EN and DE) |
| Stories section offset, desktop | 6,356px | 1,882px |

## F. Featured tours and discovery by catalogue size (`test_homepage.py`, browser)

| Catalogue | Featured | Interests | Search |
|---|---|---|---|
| Real (1 tour on sale) | 1 editorial card | hidden (1 theme) | popular results, city and tour results, empty-search message |
| Fixtures (4 featured, 4 destinations, EUR/JPY/CHF/CZK, one coming-soon placement) | 4 standard cards; coming-soon left out | 5 themes; Art hidden (its tours are paused/coming soon) | several cities and tours, long titles |
| Several featured in one destination | 4 standard cards | — | — |
| One tour on sale | 1 editorial card | hidden | works |
| Upcoming tours only / none on sale | honest note + Explore all tours | hidden | works, empty-search message |
| Long German text | wraps; no overflow 320–2560 | — | — |

Product facts on cards (price, currency, duration, languages, preview, companion phones) come from the tour records; the homepage repeats none.

## G. Storytelling and claims

| Before | After |
|---|---|
| Stories 6th, lead + 3 repeating points | 4th, one lead on why the walk between sights matters, then the story cards |
| Walk “Short 1 h 30 · Balanced 2 h · Full 2 h 30” | “Where a tour offers several lengths: short for the essentials, balanced for more stories along the way, full for the complete experience” |
| “Buy once, keep it for life. 2 phones included” | “On tours that include a second phone, a companion listens along on their own phone. The tour page shows what one purchase covers.” |
| “Tell your guide what you love …” / “Ask about anything … in seconds” | “On tours with detours, …” / “On tours that support questions, …” |
| FAQ “Every tour comes in three lengths” | “It depends on the tour …” (record kept, now off the homepage) |
| “Yes. First 2 stops free on every tour, with a few questions to the guide. No account needed.” | “Yes, on tours with a free preview: their first stops play before you buy. Each tour page shows its preview.” |
| Companion “Yes. 2 phones included …” | “On tours that include a second phone, yes: …” |
| Offline “… live questions need a connection” | “… On tours that offer questions to the guide, asking needs a connection.” |
| New FAQ records | How does the audio start? · Do I need to book a time? · Can I walk at my own pace? (also added to Help) |

The FAQ and claim changes are shared records, so the Help page shows the same corrected answers (the only page outside the homepage whose text changed).

## H. Comparison

| Criterion | Hermit Guide | Guided group tour | Standard audio tour |
|---|---|---|---|
| When you start | Whenever you like | At set departure times | Usually whenever you like |
| Your pace | Your own | The group’s | Usually your own |
| The route | Choose a length; detours on supported tours | Set by the guide | Typically fixed |
| Questions | On supported tours | Ask the guide | Depends on the provider |
| Between the landmarks | Stories written for the walk | Depends on the guide | Depends on the provider |
| How the stories start | By GPS, when you arrive | The guide tells them on the spot | By GPS or by pressing play, depending on the provider |

Lead: “Guided group tours run on a schedule. Many audio tours play a fixed recording along a fixed route. Hermit Guide is built around stories, and around your own way of walking.” No competitor is named. Mobile (≤560px): one stacked block per criterion with the column name before each value.

## I. Changes by layer

| Layer | Files |
|---|---|
| Content | `next/content/ui.json` (3 claim keys conditional in every state), `faqs/help.json` (4 records edited, 3 new), `placements.json` (`home.faq`, Help groups), `site.json` (`homepage`: `featured_max`, `interest`) |
| Fixtures | `fixtures/content/placements.json` (`home.featured`: 5 entries across 4 destinations and currencies, one coming soon) |
| Template | `next/templates/pages/PM-Home.dc.html` (sections, hero, search handlers, Hear a story, metadata) |
| Translations | `next/i18n/de.json` (+54 strings) |
| Renderer | `tools/content/render.py`: `[[hg:if:not-…]]`, conditions `featured`, `themes`; `featured_tours`, `interest_themes`, `interest_cards`; home variant picks the card layout by count |
| Build | `tools/build.py`: a page’s own title/description wins over the fallback table |
| Style | `next/css/site.css`, block “Task 05 · Homepage” (hero, search, benefits, empty state, text comparison, interest cards, final section); hero rules scoped to `.hero-home`; no city- or tour-specific rules |
| Tests | `tools/content/tests/test_homepage.py` (35 checks) in `run_all.py` |
| Docs | DESIGN.md §17, CONTENT.md §16 |

## J. Tests executed (preview build)

| Suite | Result |
|---|---|
| Content suites (`run_all.py`, incl. homepage 35, navigation 1,249, locales 15) | 12/12 |
| Homepage browser QA (`homeqa.py`): search (popular, results EN/DE, empty state + link, click, Tab, Enter, Escape), all homepage links resolve, Hear a story (desktop, phone), keyboard order, first screen at 8 sizes EN/DE, overflow 320–2560 (home, DE, fixtures), targets ≥24px, no repeated badges/QR, board + Hermit walk mounted, reduced motion, page errors | 41/41 preview; 41/41 GitHub Pages copy |
| Smoke (`test_site.py`, preview) | 744 passes, 0 failures |
| Navigation (`navqa.py`, `navqa2.py`) | 349/349, 70/70 |
| Catalogue and search (`catalogue_ui.py`, default vs preview) | 0 differences |
| Canvas sources (`canvas:check` on `src/`) | 0 drift: tool changes are no-ops for the default site |
| Layout (`qa2.py`): home EN/DE, Help EN/DE, Tours, tour, destination × 18 viewports (320–2560, breakpoint ±1, 1440×700, 844×390) × default/menu | 290 checks, 0 findings; fixtures home EN/DE: 26 checks, 0 findings |
| Contrast, focus, touch, reduced motion (`a11y.py`) | 212 contrast samples, 0 below threshold; 1,380 focus stops, 0 without a visible ring; phone controls 48px hit areas; reduced motion: 0 running animations, board flaps hidden, walk steps still advance |
| `?font=one` (`fontcfg3.py`) | 40/40 preview + Pages copy; 40/40 fixtures |
| Label wrapping vs default (`wrapcheck3.py`, 5 pages) | 1,824 labels, 0 worse |

Performance (local server, median of 3, Chromium; not field data):

| | HTML | Transferred | Requests | DOM elements | Page height desktop / phone |
|---|---|---|---|---|---|
| Before | 77.3 kB | 738 kB | 15 | 734 | 9,020 / 9,778px |
| After | 73.6 kB | 739 kB (desktop), 577 kB (phone) | 15 / 14 | 692 | 9,031 / 10,560px |

FCP/LCP on localhost: 224–236 ms desktop, 152–156 ms phone, before and after (no meaningful change; localhost timings say nothing about real networks). The phone page is 8% longer: the stacked comparison (+470px) and the search/benefits in the hero (+216px). No conversion effect is claimed: that needs visitor data.

**Limitations:** Chromium only (no WebKit/Firefox here); no real devices or screen readers; 200% zoom only simulated (device scale factor 2, half viewport) in the navigation suite; speech synthesis is stubbed in tests (no audio device), so the voice itself is not verified; Lighthouse not available.

## K. Decisions for the product owner

| # | Decision |
|---|---|
| K1 | **Hear a story** plays the existing phone demo (stop 1 of Imperial Vienna, read by the device voice, labelled as a preview). Approve, or use How it works until recorded audio exists |
| K2 | The phone still shows “In the app, you can ask about this stop.” because the Imperial Vienna record has Q&A provisional = available. If the Vienna handoff disables Q&A, set `qa.available` to false and the line disappears |
| K3 | The final section has no store badges (they are placeholders); it links to Get the app. The footer keeps omitting its download block on the homepage |
| K4 | Help page also changes (shared FAQ records, 3 new questions). Other Help answers still describe Q&A as universal (“Can I ask the guide questions? Yes …”, “How is Hermit Guide different …”, “Audio tour or guided tour …”), and How/About/Stories copy is flagged by the existing `editorial_claims` rule: for Task 10/11 |
| K5 | The site-wide claim keys used on How, Terms, Get the app and Press still use their “every tour” forms when the (provisional) catalogue is uniform: for Task 10/11 |
| K6 | Explore by interest links to tours, not to a filtered catalogue (no URL filters yet): Task 07 |
| K7 | FAQ has seven questions (the brief’s list) instead of five |

## L. Review, rollback, unchanged default

| | |
|---|---|
| Preview | `/preview/` (built from `src/` + `next/`), fixtures `/preview/fixtures/` |
| Default site | not rebuilt; `git status` shows no change outside `site/preview/`; `canvas:check` on `src/` 0 drift |
| Canvas | not published; version `1796328886-b99f` (Task 04.1) |
| Rollback | revert this commit; the default site is unaffected either way |
| Promotion (after approval) | copy `next/` over `src/`, `npm run build`, republish the canvas pages, `canvas:check`, delete `next/` |
