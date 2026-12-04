# Task 07: Tour catalogue, search, filtering and discovery (review preview)

**Where:** `/preview/tours/` (real data), `/preview/fixtures/tours/` (fictional, 23 listed tours), EN and DE.
**Not changed:** the default website (`site/` outside `/preview/` is byte-identical to a build of approved `3663e95`), `src/` and the Claude Design canvas (16/16 live pages = local `src/canvas`, version `1796390913-da22`; nothing published).
**Not changed in data:** prices, narration languages, durations and tour configurations (provisional values keep their status). Imperial Vienna stays 90 / 120 / 150 min, €6.99 / 6,99 €, no struck €9.99.

## A. Audit (baseline `3663e95`)

Screenshots in `reports/task07/before/`, findings in `reports/task07/audit.md`.

| # | Problem found | Fixed by |
|---|---|---|
| 1 | Duration used the Balanced mode only (“Over 2 hours”: 0 tours, Imperial Vienna 150 min ignored) | any-mode matching (C, F) |
| 2 | Static counts disagreed with results (fixtures: free preview 12 vs 14 cards; under €10: 6 vs 8) | one engine for counts and results |
| 3 | Free preview presented as a price; under €10 for EUR only | `free` / `preview` / `unannounced` + per-currency bands |
| 4 | Search had no catalogue mode (Enter did nothing; no country names; coming-soon tours unfindable) | search v2 |
| 5 | URL parameters ignored; no shareable state | URL contract (H) |
| 6 | Filter groups collapsed on every change (`details[open]` reset by the morph) | state-held disclosure buttons |
| 7 | No active-filter chips, no conflict handling, minimal empty state | chips, notices, empty states |
| 8 | Featured block before results: first result at 1,336px (desktop), 1,484px (390px) | removed from Tours; first result at 552px / 807px |
| 9 | Coming soon mixed with available; fixture page 9,265px for 21 tours | sections + Show more (fixtures page 5,083px) |
| 10 | Mobile sheet applied each tap live behind the sheet | pending/applied state |
| 11 | Sorted cards kept document order (screen-reader and Tab order ≠ screen) | cards moved in the document after sorting |

## B. Page hierarchy

Title, lead, search → theme shortcuts (the theme filter, only with 2+ themes) → toolbar (summary `role=status`, Filters, Sort) → chips and notices → Available now → Temporarily unavailable → Coming soon → Show more / empty actions. No decorative block before the results. Evidence: `reports/task07/after/`.

## C. Central engine

| File | Role |
|---|---|
| `next/components/catalogue/catalogue.js` (`HG_CAT`) | matching, facet counts, sorting, sections, chips, conflicts, URL parse/serialize: the only implementation |
| `next/components/catalogue/text.js` (`HG_TEXT`) | one normalisation for catalogue search and suggestions |
| `next/components/catalogue/tours-page.js` (`HG_TOURS`) | page state: applied vs pending, history, focus, Show more |
| `tools/content/render.py` | `[[hg:js:catalogue]]` (data), `[[hg:catalogue section=…]]` (cards), `[[hg:search v=2]]`, `[[hg:js:search… v=2]]`, `[[hg:themes link=filter]]`; v1 output unchanged |

Contract documented in `CONTENT.md` §17 (fields, search index, rules, facets, duration, currency, sorting, availability, URL, pagination) and `DESIGN.md` §19 (layout, filter states, mobile sheet, cards, empty states).

## D. Search

Accent-, case- and whitespace-insensitive (`Kraków`→`krakow`, `ß`→`ss`, `Đ`→`d`); all words must match; destination, country and theme names in every website language; titles and descriptions in the page language. Suggestions include coming-soon tours (→ `/tours/?q=<title>#tour-<slug>`, no invented page). Enter / search button / “Show tours matching …” filter in place on Tours and open `/tours/?q=` from Home; typing adds no history entry. Without JavaScript the field is a GET form to `/tours/`. Keyboard, Escape, focus and nested Pages paths verified (H, K).

## E. Filters and counts

OR within a family, AND across families and with the search term; each tour once. Counts are contextual (same `matches` function, other families applied); zero options disabled but visible when selected; families that cannot change the results are hidden (real data: Country and City, since all six tours are in Vienna, Austria). Country/city conflicts get a notice with both removals. Counts after add / change / unpublish: workflow test 39/39 (Asterra 3 → 5, new theme 2, availability −1, archived city −1).

## F. Duration, language, price

| Topic | Rule | Check |
|---|---|---|
| Duration | `under-60` ≤59, `60-120` inclusive, `over-120` ≥121; any mode; unknown never | 59/60/120/121 boundaries; Imperial Vienna in 1–2 h and over 2 h |
| Card hint | “Fits: Short 1 h 30 · Balanced 2 h” only while a duration filter is on | browser QA |
| Language | narration ids, independent of site language; planned/unknown never match; names in site locale (“Englisch”) | 1, 2 and 4 languages |
| Currency | never compared across currencies; one currency = automatic scope; several = choose under Price; JPY no minor units | EUR/CHF/JPY/CZK fixtures |
| Free | `commercial.free` only; “Free preview included” is a separate option for paid tours | engine tests |

## G. Sorting and availability

Recommended (editorial), price ↑/↓ (only within a currency scope; otherwise the options are disabled and say “choose a currency under Price first”; a link asking for it shows a note), shortest (shortest mode), longest (longest mode). Unknown values last, editorial tie-break. No “Newest” (no reliable dates). Coming soon: no link, price, duration or language; temporarily unavailable: page link, price for reference, no purchase action. Drafts and archived excluded.

## H. URL state

`q, country, city, theme, duration, language, price, currency, availability, sort`; ids, comma lists, defaults omitted, other parameters kept. Verified in Chromium: direct links, reload, Back/Forward, return from a tour page (incl. Show more position), language switch keeps `?theme=history`, `?font=one` kept, invalid values reported and removed, removal via chips, GitHub Pages prefix `/HermitGuide-website/preview/…`, fixtures isolated under `/preview/fixtures/`. Canonical and sitemap unchanged (bare `/tours/`).

## I. Mobile and accessibility

Sheet: `role=dialog` + `aria-modal`, heading focused, background `inert`, scroll lock, safe areas, short-landscape layout, “Show N tours” before Apply, Cancel/×/Escape discard, focus back to Filters, URL only on Apply. Filters button beside the count. Contrast: 437 text samples, 0 below WCAG AA (disabled options 5.2:1). Targets ≥44px on touch widths; no text below 13px.

## J. Large sets

Pagination: 12 available + 6 coming soon, then “Show N more” (focus to the first new card; position kept in `history.state`). Cards generated once; renders change class and order only. Engine and markup checked at 1, 6, 24 and 80 tours (500 is Task 14).

## K. Tests (all run here, Chromium only)

| Suite | Result |
|---|---|
| `test_task07.py` (engine on synthetic data, real + fixture data, sizes 1/6/24/80) | 91/91 |
| `npm run test:content` (14 suites, incl. Task 06 46/46, workflow 39/39, states 48/48) | 14/14 |
| `npm test` (site) | 0 failures |
| Browser QA `reports/task07/qa7.json` | 61/61 |
| Layout 320–2560px, 844×390, EN/DE, default and one-font (`widths.json`) | 42/42, no overflow |
| Contrast (`contrast7.json`) | 437 samples, 0 failures |
| Default site vs approved build | identical |
| Canvas pages vs local `src/canvas` | 16/16 |
| `canvas_assets.py check` / `--review` | 0 problems / stylesheet PENDING upload at promotion; catalogue scripts current |

Not tested: Safari/WebKit and Firefox (not installable here), real screen readers.

## L. Files

`next/` (content copy + catalogue settings/strings, `css/site.css`, `components/catalogue/*`, templates), `tools/content/render.py`, `tools/build_showcase.py` (works with both layouts), `tools/canvas_assets.py` (`--review`, catalogue markers), `fixtures/content/site.json` (bucket slugs, catalogue settings), tests (`test_task07.py`, `catalogue_engine.py`, workflow/states adapted), `CONTENT.md` §17, `DESIGN.md` §19.

## M. For the product owner

1. **Featured tour removed from Tours** (it stays on Home). Keep it out?
2. **Price bands** EUR/CHF/JPY 10 and 20 (¥1,000 / ¥2,000), CZK 200 and 500: placeholders in `site.json`; confirm.
3. **Hidden single-option families** (Country, City today): they appear automatically with a second destination.
4. **Destination pages** keep “See all tours” to the whole catalogue (Task 08).
5. **Promotion steps:** copy `next/` into `src/`, upload `next/css/site.css` to the canvas and record it, republish, `canvas:check`, `canvas:assets` with served versions. Rollback: `3663e95`.

## Deployment check (GitHub Pages, commit `e5fc827`, workflow run 47359711939: success)

| Check | Result |
|---|---|
| `/HermitGuide-website/preview/tours/` | new catalogue: sections, 5 filter families, theme links `?theme=…`, no Featured block |
| `/HermitGuide-website/tours/` (default) | unchanged: Featured tour, 7 filter groups (approved version) |
| Deployed preview in Chrome: `?theme=history&city=atlantis&font=one` | invalid city dropped from the URL, `font=one` kept and applied, 2 cards; chip removal → 6 cards; Back → 2 cards; card links and search form keep the `/HermitGuide-website/` prefix |
