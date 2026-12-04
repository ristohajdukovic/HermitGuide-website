# Task 07.1: Catalogue final verification and promotion

**Status: promoted.** The Task 07 catalogue, with the 07.1 corrections, now lives in `src/`. `next/` is retired, the default site is rebuilt, and the canvas pages and stylesheet are republished and verified against what the canvas serves. Rollback: `3663e95`.
Provisional facts unchanged: Imperial Vienna 90 / 120 / 150 min, €6.99 (EN) / 6,99 € (DE), no struck €9.99, no launch discount. The proposed app tour specification was not imported.

## 1. URL and option validation

| Before (Task 07) | Now |
|---|---|
| `opt[f][v]`, `opt.price[id]`, `bands[id]`, `D.cur[cur]`, `AV[v]` plain-object lookups | `Map`/`Set` built from the data (`OPT`, `BANDS`, `CUR`, `AV`, `FAMSET`, `SORTSET`, `KINDS`); `own()` (`hasOwnProperty.call`) for the remaining data lookups (`D.fam`, `D.modes`, `D.minutes`, `state.open`) |
| `URLSearchParams.get`: repeated parameters dropped | `getAll`: repeated parameters merge; duplicates and empty values dropped silently |
| Term trimmed to 120 when read from a URL only | One rule, `HG_CAT.cleanQ`, for submit, URL read and URL write (spaces collapsed, 120 characters, punctuation-only = no term); field `maxlength=120` |
| `toggle`/`label` accepted any family and id | Unknown families or ids leave the state unchanged; labels of unknown ids are empty |
| Invalid values reported in full | Reported (≤40 characters each, at most 6 listed) and removed with `replaceState`; valid values and other parameters (`font=one`, `utm_…`) kept; a non-canonical URL (empties, duplicates) is cleaned silently |

Text safety: the page runtime writes bindings with `createTextNode`/`setAttribute` only; verified with `?q=<img src=x onerror=alert(1)><b>bold</b>` and `?city=<script>alert(2)</script>`: shown as text in chip, notice and empty state, no element created, no dialog.

| Tests | Result |
|---|---|
| Engine: `constructor`, `toString`, `__proto__`, `hasOwnProperty`, `valueOf` in 7 families + sort + currency; unknown currency; empty values; repeated parameters; `%2C` and encoded punctuation; obsolete ids (`d3`, `over-2h`, `architecture`); 300-character values; 500-character term; punctuation-only term | 14 checks, all pass (`test_task07.py`) |
| Browser (Chromium) | 10 checks, all pass (`qa71.json` §1) |

## 2. Currency contract (CONTENT.md §17.3a)

| Case | Behaviour |
|---|---|
| One currency in the catalogue (real data: EUR) | Implied: ranges and price sorting work at once; no currency control; `?currency=EUR` implied |
| Several, none chosen | All tours; no ranges; price sorting disabled, options say “choose a currency under Price first” |
| A currency chosen | **Restriction**: paid tours priced in another currency are left out; free tours and not-yet-priced tours stay; that currency's ranges appear; price sorting works |
| Switching / clearing | Ranges of the old currency are removed; clearing restores every currency |
| Link with a range only | Its currency is implied (`?price=eur-lt10` → EUR) |
| Link mixing currencies | Other currency's range reported and dropped |
| Free / free preview / not announced | Three separate options: free = `commercial.free`; free preview = paid with a preview; not announced = no price. Free counts 0 in price sorting; not announced last; neither is ever in a range |
| Currency without configured ranges | Listed, choosable, sortable; no ranges (tested with JPY ranges removed) |

Thresholds unchanged: EUR 10/20, CHF 10/20, CZK 200/500, JPY 1,000/2,000. Labels exact and non-overlapping, locale-formatted: “Under €10 · €10.00 – €19.99 · €20 and more”, “Unter 1.000 ¥”. The currency label repeats no symbol that equals the code (“CHF”, not “CHF (CHF)”). A range no tour falls into is not offered. Currency counts = results after choosing that currency (property-tested over 4 states).

## 3. Search and deep links

| Check | Result |
|---|---|
| Upcoming tour outside the first six (fixtures: 8 coming soon, 6 per page): `/tours/#tour-kiyora-coming` | Card revealed (extent raised to 12), scrolled below the sticky header (`scroll-margin-top`), focused, hash kept; also on hash-only changes |
| Home suggestion for an upcoming tour (“pier sketch”) | Links to `/tours/?q=Pier%20Sketches#tour-pier-sketches`; lands on the visible, focused card |
| Every suggestion link for “e” in the fixtures | All resolve (HTTP 200); none points to a missing detail page |
| Long terms | Same 120-character term, same results and same URL before and after reload |
| Accented / unaccented, DE / EN names, multi-word, empty, punctuation-only | “Wien”, “VIENNA”, “osterreich”, “Österreich”, “imperial oper”, “Habsburg”, “Saint Aubrelle”, “kiyora” all find; empty and “!?!” return the whole catalogue with a clean URL |
| Home and Tours | Same `HG_TEXT` normalisation and suggestion index |

## 4. Result management

| Section | Page size (`site.json` → `catalogue`) | Show more |
|---|---|---|
| Available | `page_size` 12 | yes |
| Temporarily unavailable | `paused_page_size` 6 (new) | yes (new) |
| Coming soon | `soon_page_size` 6 | yes |

80-tour catalogue (40 / 20 / 20): each section starts at 12 / 6 / 6 and grows independently to 24 / 12 / 12; focus moves to the first new, visible card in each (coming-soon cards are focusable, named `role=group`); Back from a tour page and reload restore 24 / 12 / 12 (`history.state.cxLim` per section); a directly opened URL starts at the first page; sorted cards keep document order = visual order in every section. No infinite scrolling.

## 5. Customer journeys (Chromium, `qa71.json` §5)

| # | Journey | Result |
|---|---|---|
| 1 | Vienna + history + English + over 2 h (real) | Imperial Vienna only; card shows “Fits: Full 2 h 30”; `?city=vienna&theme=history&duration=over-120&language=en` |
| 2 | German site + English narration | `/de/tours/?language=en`, 1 tour, chip “Sprache der Erzählung: Englisch” |
| 3 | History OR nightlife (a tour in both) | Each tour once; summary = cards |
| 4 | Country Vellen + city Kiyora | Notice with both removals; 0 results |
| 5 | Remove English from three filters | Other two kept |
| 6 | JPY → under ¥1,000 → CZK | ¥980 tour; switching to CZK drops the yen range; summary = sum of sections |
| 7 | Price sort without a currency | Note under the toolbar; editorial order; option explains |
| 8 | Search an upcoming tour | Shown under Coming soon |
| 9 | Search with no results | Message with the term as text; “Clear the search” |
| 10 | Show more, open a tour, Back | Extents restored (also covered in 4) |

Counts: the summary is the total of the matching catalogue (= sum of the section counts); option counts are named separately (“History, 11 tours”); the panel says “Several choices in one group show tours that match any of them.” Matching semantics unchanged.

## 6. Mobile filter sheet

| Check | 390×844 | 320×480 | 844×390 |
|---|---|---|---|
| Tab stays inside the sheet (60 presses) | ✓ | ✓ | ✓ |
| Pointer reaches only the sheet | ✓ | ✓ | ✓ |
| Long list scrolls; Apply visible and ≥44px | ✓ | ✓ | ✓ |

Apply commits once; Cancel, × and Escape discard (focus back to Filters); Back with the sheet open leaves the page unlocked and live (also on a back/forward-cache restore: `pageshow`); widening past 980 px closes it safely; zero-result selections from a link stay visible, the button says “No tours match”, “Clear all” resets the pending choices without touching the URL. Safari/iOS not available here (deferred).

## 7. Screenshots

`reports/task07.1/screens/`: real EN/DE desktop and phone, journey 1, fixtures desktop, CHF filter with range chip, invalid-link notice, deep-linked upcoming card, phone sheet EN/DE (JPY ranges), short-landscape sheet.

## 8. Regression results (all run here, Chromium only)

| Suite | Reviewed preview | Promoted default site |
|---|---|---|
| `test_task07.py` (engine, malformed URLs, currency, durations 59/60/120/121, real/fixture data, 0/1/6/24/80 tours) | 121/121 | 121/121 (in content suites) |
| Content suites (`npm run test:content`, 14 suites incl. workflow, states, navigation, homepage, Task 06, fixture isolation) | 14/14 | 14/14 |
| Site smoke (`npm test`) | — | 0 failures (count selector updated to the new toolbar) |
| Catalogue browser QA Task 07 | 61/61 | 61/61 |
| Catalogue browser QA Task 07.1 | 80/80 | 80/80 |
| Walk, departure board, audio player (Task 06 QA) | 358/358 | 358/358 |
| Layout 320–2560 px, 844×390, EN/DE, default and `?font=one` | 42/42 (after narrowing the sort select) | 42/42 |
| Contrast | 437 samples, 0 below AA | 437 samples, 0 below AA |
| Promoted vs reviewed build | — | 93/93 files identical apart from the `/preview` path prefix and `noindex` |

## 9. Files modified

| Area | Files |
|---|---|
| Engine and page | `src/components/catalogue/{catalogue.js, tours-page.js, text.js}` |
| Generator | `tools/content/render.py` (pausedPage, exact range labels, currency label, soon card focus/role, `maxlength`, preview option only for paid tours) |
| Content | `src/content/site.json` (`catalogue.paused_page_size`, notes), `src/content/ui.json` (`cat.or_hint`, `cat.cur_any`, sort hint), `fixtures/content/site.json` |
| Templates, styles | `src/templates/pages/PM-Tours.dc.html`, `PM-Home.dc.html`; all 16 templates now link the new stylesheet upload; `src/css/site.css` |
| Tools, tests | `tools/canvas-assets.json`, `tools/canvas_assets.py` (`--review`, catalogue markers), `tools/test_site.py`, `tools/content/tests/test_task07.py`, `catalogue_engine.py` |
| Docs | `CONTENT.md` §17 (currency contract, URL validation, pagination, deep links), `DESIGN.md` §19 |
| Retired | `next/` |

## 10. Remaining limitations

| Limitation | Effect |
|---|---|
| Chromium only (WebKit/Firefox not installable) | No Safari/iOS evidence for the sheet, safe areas or scrolling |
| Headless back/forward cache not used | bfcache restore covered by a `pageshow` handler, tested as a fresh load |
| Empty catalogue (0 tours) | The content model requires a demo tour, so 0 tours is tested by rendering with an emptied listing, not as a full site build |
| Search matches any part of a word | “oper” finds “Opera” (accepted Task 07 semantics); a short term can match more than intended |

## 11. Promotion

| | |
|---|---|
| Preview commit | `c27aafb` |
| Promotion commit | `a150d3a`; GitHub Pages run 47374966656 succeeded |
| Rollback | `3663e95` (approved Task 06.1). Revert the Task 07/07.1 commits or restore `site/` and the canvas pages from it; the previous stylesheet upload `/_blob/44a27bdb…` still exists on the canvas |

## 12. Canvas

| Check | Result |
|---|---|
| Canvas “Hermit Guide — Combined website” | version `1796400168-b063` (was `1796390913-da22`); 16 generated pages republished |
| Stylesheet | `src/css/site.css` uploaded as `/_blob/5a6d20d3d9817f3aeca342e45f44896c` (sha256 `e74401ee…`), linked by all 32 pages |
| Page hashes | `list_files` sha256 = local `src/canvas`: 16/16; `canvas:check`: 0 drifted, 0 missing, 0 extra |
| `canvas:assets --served reports/task07.1/canvas-served.json` | 3 uploads served = uploaded = repository; inline scripts current: `text.js` (4 pages), `catalogue.js` (2), `tours-page.js` (2), `hermit-walk.js` (2), `demo-player.js` (6); 0 problems |

## 13. Published URLs

- https://ristohajdukovic.github.io/HermitGuide-website/tours/ and `/de/tours/`
- Filtered: `/tours/?theme=history`, `/tours/?city=vienna&language=en`, `/tours/?duration=over-120`
- Fictional catalogue (noindex): `/preview/fixtures/tours/`; component showcase `/design-system/`
- Rollback reference: `3663e95`

## Deployed check (GitHub Pages, `a150d3a`, in Chrome)

| URL | Result |
|---|---|
| `/tours/` | new catalogue, no Featured block; “6 tours · 1 available now · 5 coming soon”; €6.99, no struck price |
| `/de/tours/` | “6 Touren · 1 jetzt verfügbar · 5 demnächst”; 6,99 € |
| `/tours/?theme=history` · `/de/tours/?theme=history` | 2 tours (1 available, 1 coming soon); chip History / Geschichte |
| `/tours/?city=vienna&language=en` | 1 tour; chips Vienna, English |
| `/tours/?duration=over-120` | 1 tour (Imperial Vienna, 150-minute mode) |
| `/tours/?city=constructor&theme=history` | notice “…left out: city=constructor”; removed from the address; History kept |
| `/preview/fixtures/tours/?currency=CHF` | 9 tours (1 CHF tour + 8 not yet priced); chip CHF |
