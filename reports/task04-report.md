# Task 04 — Global navigation, header and footer: implementation report

**Status:** implemented in the review preview only. The default site (`site/` outside `/preview/`), `src/` and the canvas are unchanged (section J).
**Review:** https://ristohajdukovic.github.io/HermitGuide-website/preview/ · fixtures: `/preview/fixtures/` · showcase: `/preview/design-system/#navigation`
**Rollback reference:** `76eb451` (Task 03.1, the current default).

## A. Audit: problems found

| # | Area | Problem (before) | Evidence |
|---|---|---|---|
| A1 | Architecture | Header, menu, breadcrumbs and footer were hand-copied into all 16 templates; the menu script (`setMenu`, `renderVals` part) was duplicated 16 times | template diff |
| A2 | Active state | `aria-current` hand-written per template; tour pages marked **Tours** as the current page (`aria-current` on an ancestor) | markup |
| A3 | Labels | “Cities” / “Städte” instead of the content term “Destinations” / “Reiseziele”; DE CTA “App holen” | markup |
| A4 | Mobile menu | No current-page indication | screenshot `before/m_cities_menu` |
| A5 | Mobile menu | Widening the window with the menu open left `main` and footer **inert** and scrolling locked on desktop | browser test (inert = true at 1200px) |
| A6 | Mobile menu | Choosing a link to the current page left the menu open | browser test |
| A7 | Mobile menu | Tablet: list and social links at 20px, CTA row centred, logo at 32px — three alignments | screenshot `before/tablet_tours_menu` |
| A8 | Language switch | Dropped `?font=one` and the anchor (`/help/?font=one#walk` → `/de/help/`) | browser test |
| A9 | 404 | Language links pointed to `/about/` (404 is derived from About) | `site/404.html` |
| A10 | Sticky header | 69px sticky header could cover anchor targets and focused elements; only three ad-hoc `scroll-margin` values | CSS |
| A11 | Breadcrumbs | Hand-written; destination trail skipped the section (Home → Vienna); destination's last item had no `aria-current`; no list semantics; no structured data | markup |
| A12 | Tour → destination | No link from a tour page to its destination | markup |
| A13 | Footer | “made in Vienna” in the brand text; a Vienna tour as a fixed footer link; duplicates (FAQ + Support → Help, “Ask your guide” → a Home anchor); 12 links in one flat list without groups | markup |
| A14 | Footer | QR code and store badges repeated the get-app band directly above it on 9 of 16 pages | markup |
| A15 | Skip link | None | markup |
| A16 | German wording | “gratis” mixed with “kostenlos” for product claims; “Hörprobe abspielen”; “Erste 2 Stationen gratis” | ui.json, de.json, help.json |

No header overflow was found at 320–2560px before or after; the header `.wrap` already aligned with the content.

## B. Changes

| Change | Where |
|---|---|
| One renderer each for header + menu, breadcrumbs, footer, menu behaviour (directives `[[hg:header]]`, `[[hg:crumbs]]`, `[[hg:footer]]`, `[[hg:js:nav]]`); 16 templates now call them (templates 469 → 227 kB) | `tools/content/render.py`, `next/templates/` |
| Navigation configuration + validation (pages exist, labels in every locale, one section per kind, featured placement exists) | `next/content/navigation.json`, `tools/content/model.py` |
| Labels EN/DE (`nav.*`, `footer.*`, `page.*`); breadcrumb label per static page | `next/content/ui.json`, `next/content/pages.json` |
| Active states derived from page kind; `aria-current="page"` only on the page itself, `is-section` for ancestors | `render.py` |
| Menu: current-page tag, section underline, closes on link choice / desktop width / bfcache restore, aligned to the page gutter, short-landscape density | `render.py`, `next/css/site.css` |
| Language links keep query and anchor; 404 links to each home | `next/js/nav.js` (imported by `next/js/dc.js`), `tools/build.py` |
| `scroll-padding-top` from the header height; per-section margins removed | `next/css/site.css` |
| Breadcrumbs as an ordered list from the registry; tour → “Explore {destination}”; `BreadcrumbList` JSON-LD from the same trail | `render.py`, `tools/build.py` |
| Footer: brand column (logo, tagline, description, follow us), Explore / The experience / Hermit Guide / Support, legal row; download block only without a get-app band; QR hidden ≤720px | `render.py`, `next/css/site.css` |
| Skip link “Skip to content” / “Zum Inhalt springen” | `render.py`, `next/css/site.css` |
| German: kostenlos (5 ui keys, 3 de.json entries, 1 FAQ), “Hörprobe anhören”, “App herunterladen” | `next/content/ui.json`, `next/i18n/de.json`, `next/content/faqs/help.json` |
| Build copies every `js/*.js` (adds `nav.js`) | `tools/build.py` |
| Showcase: Global navigation + Footer sections (built only when the pages use the renderers) | `tools/build_showcase.py` |
| Tests: `test_navigation.py` (1,249 checks) added to `run_all.py` | `tools/content/tests/` |
| Docs: DESIGN.md §16, CONTENT.md §15 (+ directory list and how-to) | root |

Tool changes are no-ops for `src/`: the default site rebuilt from `src/` is byte-identical (J).

## C. Hierarchy

| Level | EN | DE | Target |
|---|---|---|---|
| Logo | Hermit Guide, home | Hermit Guide, Startseite | `/` · `/de/` |
| Primary | Tours · Destinations · How it works · Stories · Help | Touren · Reiseziele · So funktioniert’s · Geschichten · Hilfe | `/tours/` `/cities/` `/how-it-works/` `/stories/` `/help/` |
| CTA | Get the app | App herunterladen | `/get-app/` |
| Breadcrumb: tour | Home / Tours / {title} · Explore {destination} | Start / Touren / {Titel} · {Reiseziel} entdecken | |
| Breadcrumb: destination | Home / Destinations / {name} | Start / Reiseziele / {Name} | |
| Breadcrumb: story (when pages exist) | Home / Stories / {title} | Start / Geschichten / {Titel} | `kinds: ["story"]` already configured |
| Footer: Explore | All tours · Destinations · Stories | Alle Touren · Reiseziele · Geschichten | |
| Footer: The experience | How it works · Get the app | So funktioniert’s · App herunterladen | |
| Footer: Hermit Guide | About us · Partners · Press | Über uns · Partner · Presse | |
| Footer: Support | Help centre · Contact · language | Hilfe-Center · Kontakt · Sprache | |
| Legal row | Imprint · Privacy · Terms · Cookies | Impressum · Datenschutz · AGB · Cookies | |

## D. Specifications

Full rules: DESIGN.md §16. Summary:

| Component | Key rules |
|---|---|
| Desktop header (≥981px) | 69px sticky; content-width `.wrap`; logo · centred nav · language · CTA; mono 13px (981–1180px: 12.5px, 8px padding); current = tint + 3px red rule + `aria-current`; section = navy + 2px rule; 3px focus ring |
| Menu (≤980px) | disclosure button (`aria-expanded`, `aria-controls`) + `nav`; focus to first item; background `inert`; scroll lock; Escape returns focus; closes on link / ≥981px / bfcache; scrollable panel with safe-area padding; ≤520px tall: 52px rows |
| Active rules | derived from page kind; one `aria-current="page"` target per page; ancestors visual only |
| Language switcher | header codes (named English/Deutsch), menu and footer full names; no flags; same page in the other language + query + anchor; fallback: plain localized page, 404 → home |
| Breadcrumbs | `nav > ol`; CSS separators not announced; last item `aria-current="page"`; wrap, no overflow; JSON-LD from the same trail |
| Footer | brand column + 4 groups (≥1181px), stacked (≤1180px), 2 per row (≤720px), Support full width (≤560px); 44px links |
| Brand exceptions | menu height query (≤520px tall); `.ft4` footer class kept beside `.ft3` so existing footer rules (follow us, legal row) stay in one place |

## E. Architecture and files

| Layer | File |
|---|---|
| Configuration | `next/content/navigation.json` |
| Labels | `next/content/ui.json` (`nav.*`, `footer.*`, `page.*`), `next/content/pages.json` (`label`) |
| Page context | page registry (`generate.py` → `Renderer.page`) |
| Markup | `tools/content/render.py`: `section`, `cur`, `lang_sw`, `header`, `crumbs`, `footer` |
| Behaviour | `render.py` → `js_nav` (menu, DCLogic); `next/js/nav.js` (language links) |
| Style | `next/css/site.css`, block “Task 04 · Global navigation” |
| Build | `tools/build.py`: `lang_switch` (all switchers), BreadcrumbList, 404 fix (both guarded by the renderer markers) |
| Artwork | `next/content/media/nav/` (logo, QR, store badges, CTA icon, menu postmark) |
| Generated, never edited | `src/canvas/**`, `site/**` |

## F. Screenshots (before → after)

`reports/task04/sheet_desktop.jpg` (1440 EN, 981 and 1180 DE headers; footers with and without the download block), `sheet_tablet.jpg` (768 menu and footer), `sheet_mobile.jpg` (390 tour with breadcrumb and destination link, menus on a tour and on Destinations, 844×390 landscape menu, German footer).

## G. Fixture scalability

| Scenario | Result |
|---|---|
| Fixture catalogue: 8 destination pages, 15 tour pages, archived and draft tours | every page gets header, footer, breadcrumbs and section state from its kind; menu stays 5 items; archived tour has no page and no link |
| No available tour (all temporarily unavailable) | builds; navigation unchanged |
| Upcoming tours only | builds; navigation unchanged (archived redirects to tours without pages are rejected by validation, as designed) |
| Featured footer tours 0 / 1 / 4 (one without a page) | 3 / 4 / 6 links: only tours with pages are added |
| Long tour title (fixture) | last breadcrumb wraps; no overflow at 320px |
| Fixture isolation | fixture pages link only inside `/preview/fixtures/` (run_all: 14/14) |
| Templates without the directives (`src/`) | render exactly as before (test E; byte-identical default site) |

## H. Tests actually executed (final build)

| Suite | Scope | Result |
|---|---|---|
| `test_navigation.py` | content level, A–E above | 1,249/1,249 |
| `run_all.py` | validation, workflow, mutations, catalogue states, navigation, counts, determinism, fixture isolation | 10/10 suites |
| Navigation browser QA (`navqa.py`) | 32 pages EN/DE: active semantics, breadcrumbs + JSON-LD, footer, switchers, skip link; tour → destination; language links keep query + anchor (header, menu, footer); 404; menu open/Escape/focus/inert/scroll lock/link close/resize/back/landscape/keyboard/reduced motion; anchors and Tab focus below the sticky header (1440×900, 390×844, 1440×500); targets; overflow at 320–2560, 1440×600, 720×450 and 640×400 (200% zoom of 1440×900 and 1280×800) | 349/349 on `/preview/`; 349/349 on the GitHub Pages subfolder copy |
| `qa2.py` layout | 19 pages × 16 widths (320–2560 incl. ±1 at 560/720/980/1180) × default/menu/filters | first run: 7 findings, all the same overlap of breadcrumb and destination-link targets on tour pages → fixed (28px row gap); rerun of affected pages: 0 findings |
| `qa2.py` fixtures | 12 pages × 7 widths × default/menu | first run 8 findings (same overlap) → rerun: 0 |
| `catalogue_ui.py` | default vs preview: options, sorts, searches EN/DE | 2 differences, both the renamed German option label (“Die ersten 2 Stationen kostenlos”), same results |
| `catalogue_ui.py` fixtures | | exit 0 |
| `a11y.py` | contrast (212 samples), 1,380 focus stops, reduced motion | 0 below threshold, 0 without ring, 0 running animations |
| `fontcfg3.py` | `?font=one` on preview and Pages copy; fixtures | 40/40 · 40/40 |
| `wrapcheck3.py` | label wrapping default vs preview | 3,264 instances, 0 worse |
| `test_site.py` | default site smoke | 244 passes, 0 failures |
| `canvas:check` | `src/canvas` vs generator | 0 drift |
| `i18n_report.py` | untranslated German template text | no new strings |

Targets: all navigation targets ≥24×24px; all except the footer language links ≥40px (those are 38px inside a 44px group). These checks support, but do not establish, WCAG conformance.

## I. Issues and decisions

| # | Decision |
|---|---|
| I1 | Tour and destination pages mark Tours / Destinations visually only; before, Tours carried `aria-current` on tour pages |
| I2 | Help keeps no breadcrumb (top level, like Home) |
| I3 | Contextual link text “Explore {destination}” instead of “More walks in…”, which would be false with one tour |
| I4 | Footer featured items supported and tested, **off** in production (`featured: null`): the brief's Explore group lists three links; Imperial Vienna is no longer a fixed footer link |
| I5 | “© 2026 Hermit Guide · Vienna, Austria” kept: company location in the legal row, not branding (legal details out of scope) |
| I6 | Cookies link kept in the legal row (existing link, no new service) |
| I7 | Collapsible footer groups not added: the 320px footer is readable without them |
| I8 | `So funktioniert’s` keeps the typographic apostrophe already used on the site |
| I9 | “App herunterladen” applied to every “Get the app” label in German (de.json), not only the header, for one term per action |
| I10 | Scroll lock uses `overflow:hidden` on `html` and `body`; iOS Safari can still rubber-band the page behind the menu (not testable here) |
| I11 | Canvas: the menu is rendered only while open (sc-if), as before |
| I12 | Language names (“English”, “Deutsch”) live in `render.py` and `build.py`; a third language needs both (documented) |
| I13 | Not tested: real iOS/Android devices, screen readers, Firefox/Safari engines (Chromium only) |

## J. Review, rollback, unchanged default

| | |
|---|---|
| Review URL | https://ristohajdukovic.github.io/HermitGuide-website/preview/ (EN), `/preview/de/` (DE), `/preview/fixtures/`, `/preview/design-system/#navigation` |
| Default site | rebuilt from `src/` with the new tools: `git status` shows no change outside `site/preview/` |
| Canvas | not published; version `1796311110-77bb` (unchanged); `canvas:check` 0 drift |
| Rollback | the preview lives in `next/` and `site/preview/`; tool changes are inert without the new directives. To undo: revert this commit (default site unaffected either way) |
| Promotion (after approval) | copy `next/` over `src/`, `npm run build`, republish the 16 canvas pages, `canvas:check`, delete `next/` |
