# Task 04.1 — Navigation final verification and promotion

**Status:** promoted. The Task 04 navigation is the default site; the canvas is synchronised. Rollback reference: `76eb451` (before Task 04).

## 1. Centralised locale configuration

| Before | After |
|---|---|
| Language names in `render.py` and `build.py` (`LANG_NAMES`), prefixes in `build.py` (`LANGS`), `de` hard-coded in `build_preview.py`, `pages_variant.py`, og:locale, speech language, script names | One file: `content/locales.json` → `order`, `default`, and per locale `name`, `native_name`, `code`, `prefix`, `og_locale`, `speech` (+ existing formats) |
| | Read by `render.py` (`lang_sw`), `generate.py` (default locale), `build.py` (prefixes, switchers, alternates, sitemap, og:locale, script names, static-text maps `i18n/<id>.json` for any locale), `build_preview.py` and `pages_variant.py` (URL prefixes) |
| | Validated in `model.py`: fields present, default in `order`, `""` prefix for the default, unique `/segment` prefixes for the others |
| | Obsolete German-only board fallback (`BOARD_DE`) removed from `build.py` (unused since pages are generated per language) |

## 2. Third-locale test

`tools/content/tests/test_locales.py` (in `run_all.py`): a temporary copy adds a hypothetical locale `xx` (“Hypothetical” / “Hypothetica”, code XX, prefix `/xx`), cloning English text; nothing published, repository untouched. **15/15:** validates and generates; header, menu and footer switchers list en · de · xx in order with the current one marked; `/xx/` pages with `lang="xx"` and `og:locale`; links to the same page in every language (also from German pages); hreflang alternates; sitemap; per-language script; 404 links to each home; no language names or prefixes in `render.py` / `build.py`.

## 3. Language switching

| Check | Result |
|---|---|
| Header, menu and footer switches on home, static, destination, tour, German pages, fictional catalogue (home, tour, destination) | 24/24 go to the same page in the other language |
| `?font=one` | kept on every switch; one-font mode stays on |
| Anchor that exists (`/help/#walk` → `/de/help/#walk`) | kept and scrolled to |
| Anchor that does not exist on the target | **new:** dropped on arrival (`/de/tours/`, top of page, clean address) |
| 404 (EN, DE, fixtures) | each language’s home (accepted fallback), no current-page claim |
| GitHub Pages subfolder (local copy of the Pages build) | same suite, 70/70 |

## 4. Mobile menu

Semantics: disclosure (`button` with `aria-expanded`/`aria-controls` + `nav`); the header (logo, Close) stays operable; everything else is inert. Two real defects were found and fixed:

| Defect | Cause | Fix |
|---|---|---|
| Opening the menu after scrolling jumped the page to the top, and closing it left the visitor there (also in Task 03.1) | `focus()` in the sticky header scrolled to its static position | `focus({preventScroll: true})`; scroll lock on `html` only (a hidden `body` became the scroller and unstuck the header) |
| `inert` could be removed by a re-render | set by script inside the morphed root | template binding `inert="{{menuOpen}}"` on skip link, `main`, footer |
| Focusing a header control scrolled the page up ~460px (Task 04 `scroll-padding`) | scroll padding applied to the always-visible sticky header | opposite `scroll-margin-top` on header controls |

Tested (Chromium): 5 open/close cycles (state, inert, scroll position, header position); Escape (focus to button, position kept); Tab ×16 and Shift+Tab ×16 stay in the visible header and menu; pointer and wheel cannot reach the page; portrait → landscape → portrait while open; resize across 981px both ways; back navigation; `pageshow` (persisted) handler; choosing the current page; changing language from the open menu; short landscape 844×390. **WebKit/Safari not available here** (no WebKit build in this environment) → iOS scroll lock deferred to Tasks 12 and 13; no iPhone claim.

## 5. Footer language targets

Visual pills unchanged (38px footer, 42px menu, 40px header); hit areas now 44px tall through a centred `::after` that is never wider than its link. Measured by hit-testing: 44px for every language link in all three switchers; no shared points with the neighbouring link or the links above. See `reports/task04/` (no visible change).

## 6. Breadcrumbs and sticky header

| Check | Result |
|---|---|
| Tour / destination pages | Tours / Destinations visual section state only; one `aria-current="page"` per link set, on the page itself |
| Long translated title (fixture, DE and EN, 320/390/1440px) | wraps; no overflow |
| BreadcrumbList = visible trail | all 32 pages (EN, DE) and the fixture long-title page |
| “Explore {destination}” vs trail | 44px targets share no point (row gap 28px) |
| Anchors and focus under the sticky header | targets below the header; no focused element hidden; header focus no longer scrolls |
| Skip link | **new:** `main` has `tabindex="-1"`: Enter moves focus into `main`, next Tab stays in the content |

## 7. Pricing discrepancy

| Source | Result |
|---|---|
| Committed default site (before and after promotion) | €6.99 (EN), 6,99 € (DE); no 9.99, no strike-through, no launch label; tour, feature and site data unchanged |
| GitHub Pages default homepage (fetched today) | €6.99, “First 2 stops free”, no struck price |
| Git history | the €9.99 strike-through and launch label were last in `3f6d48c` and removed by Task 03.1 (`76eb451`) |
| hermitguide.com / Cloudflare | could not be reached from this environment |
| Only remaining “9.99” | showcase stress card labelled demo data (`/design-system/`, not indexed) |

| Cache evidence | Four minutes after this deployment, a plain fetch of `/de/tours/imperial-vienna/` still returned the pre-promotion page (“Städte”, “App holen”); the same URL with `?v=b3871f1` returned the new one (“Reiseziele”, “App herunterladen”, “Wien entdecken”). Retrievals can therefore see an older copy for a while |

**Conclusion:** no discrepancy in the repository or on GitHub Pages; the old price was a cached copy or a Cloudflare deployment older than Task 03.1. Please check the Cloudflare dashboard: the latest deployment should show commit `76eb451` or later.

## 8. Regression tests (final preview, then the promoted site)

| Suite | Preview | Promoted default site |
|---|---|---|
| Content suites (`run_all.py`, incl. navigation 1,249 and locales 15) | 11/11 | 11/11 |
| Full smoke test (`test_site.py`) | 744 passes, 0 failures | 274 passes, 0 failures |
| Navigation browser QA (`navqa.py`) | 349/349 (+ Pages copy 349/349) | 349/349 |
| Task 04.1 browser QA (`navqa2.py`) | 70/70 | 70/70 (+ Pages copy 70/70) |
| Layout `qa2.py`, 16 widths 320–2560 incl. breakpoint ±1, default/menu/filters | 696 checks, 0 findings; fixtures 288, 0 | — (identical output, see below) |
| Contrast / focus / targets / reduced motion (`a11y.py`) | 212 contrast samples 0 below; 1,380 focus stops 0 without ring; reduced motion 0 running animations | |
| Catalogue and search (`catalogue_ui.py`) | same results as default (2 label differences: renamed German option) | exit 0 |
| `?font=one` (`fontcfg3.py`) | 40/40, fixtures 40/40 | 40/40 incl. Pages copy |
| Label wrapping (`wrapcheck3.py`) | 3,264 labels, 0 worse | |
| Existing URLs, assets, animations, phone mockup | covered by the smoke test (pages, assets, board, walk, phone player) | |
| 200% zoom | **simulation only:** device scale factor 2 with the CSS viewport halved (720×450, 640×400): no overflow, menu reachable. True browser zoom (Ctrl +) cannot be driven in headless Chromium | |

**Promoted = reviewed:** after promotion, 91 of 94 files of the reviewed preview are byte-identical to the default site once the `/preview` prefix is removed; the other 3 differ only in the `noindex` line (404 pages, showcase).

## 9. Files modified

`src/content/locales.json`, `navigation.json` (new), `ui.json`, `pages.json`, `faqs/help.json`, `media/nav/` (new) · `src/templates/` (16) · `src/i18n/de.json` · `src/css/site.css` · `src/js/dc.js`, `nav.js` (new) · `tools/build.py`, `build_preview.py`, `pages_variant.py`, `build_showcase.py` · `tools/content/model.py`, `render.py`, `generate.py` · tests: `test_navigation.py`, `test_locales.py` (new), `test_workflow.py`, `run_all.py` · `DESIGN.md` §16, `CONTENT.md` §15 · generated: `src/canvas/**`, `site/**`. Retired: `next/` (review sources); `/preview/` now holds only the fixture catalogue.

## 10. Remaining limitations

No WebKit/Safari or Firefox runs (Chromium only); iOS scroll lock deferred to Tasks 12–13. No real devices or screen readers. The test browser reloads on Back (no bfcache), so restoration is covered through the `pageshow` handler. 200% zoom simulated. hermitguide.com/Cloudflare not reachable from here. No WCAG compliance claim.

## 11. Promotion

Default site: https://ristohajdukovic.github.io/HermitGuide-website/ (German `/de/`, fixtures `/preview/fixtures/`, showcase `/design-system/#navigation`). Verified after deployment (cache-busted fetch): EN header Tours · Destinations · How it works · Stories · Help + Get the app, €6.99 with no struck price; DE Touren · Reiseziele · So funktioniert’s · Geschichten · Hilfe + App herunterladen, breadcrumb Start / Touren / Kaiserliches Wien + “Wien entdecken”, 6,99 €; footer Explore · The experience · Hermit Guide · Support.

## 12. Canvas

16 pages republished to “Hermit Guide — Combined website”: version `1796311110-77bb` → `1796328886-b99f`. The canvas sha256 of all 16 pages matches `src/canvas`; `canvas:check` 0 drifted, 0 missing, 0 extra. Rollback: `76eb451` (site) and canvas version `1796311110-77bb`.
