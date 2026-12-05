# Task 11 — Product terminology, localization and language architecture

**Status:** implemented in `next/`, served at `/preview/`. It is **not promoted**.

- The approved website (`site/`, built from `src/`) is unchanged: it is byte-identical to the build at `04e7317`.
- The canvas is unchanged: version `1796484026-0f8c`, public, `canvas:check` reports 0 drift.
- Rollback reference: `04e7317`.

Testing was done in Chromium only. No screen reader was used.

---

## A. Initial terminology and localization audit (baseline `04e7317`)

### A.1 Several terms for one concept

| Concept | English before | German before |
|---|---|---|
| Conversational questions | "Ask the city" (Home heading), "Ask the guide" (comparison), "Ask your guide" (tour page) | "Frag die Stadt", "Frag den Guide", "Frag deinen Guide" |
| Optional detour | "Detours", "Take a detour", "side trip" | "Umweg" / "Umwege" (Home, 4×), "Abstecher" (tour page, FAQ) |
| Companion listening | "Companion listening", "Listening together", "Companion" | "Begleitung", "Begleitfunktion", "Gemeinsam hören" |
| Estimated duration | "Estimated time", "Duration" | "Geschätzte Dauer", "Dauer" |
| Listening time (measured audio) | "Narration length", "Story length" | "Länge der Erzählung" |
| Narration mode | "Choose your mode", "Mode", "Tour modes", "a choice of lengths" | "Modus", "Tourvarianten", "Erzähllängen", "Verschiedene Längen" |
| Brief stop | "Brief stop" | "Kurzer Halt" |
| Product category | "self-guided walking audio tour", "GPS self-guided walking audio tour", "audio walking tour" | "Audio-Stadtspaziergang", "GPS-Audio-Stadtspaziergang", "Hermit-Guide-Audio-Stadtspaziergänge" |
| Destination | Navigation "Destinations", but links "See all cities" | "Reiseziele" and "Alle Städte ansehen" |
| Coming soon | "Coming soon" | "Demnächst" (badges and filters) |

### A.2 One term for different concepts

- **"Ask the guide"** named both the app feature and a human guide (in the comparison table's guided-tour column).
- **"Länge" / "length"** meant both narration modes and the walk's length.
- **"Demnächst"** was used both as a status label and as an adverb.

### A.3 Literal or awkward German

| Before | Problem |
|---|---|
| "Acht Geschichten auf Touren, die du heute gehen kannst, aus Wien. Eine weitere kommt mit einer kommenden Tour." | Literal word order; "kommt mit einer kommenden" |
| "Jede Tour, die es heute gibt" (5 claim texts) | Literal translation of "on sale today" |
| "Welche Wiener Tour kann ich heute gehen?" | "eine Tour gehen" is not idiomatic |
| "Hör eine Probe" | Literal translation of "Hear a sample" |
| "Halt an und geh weiter" | "Halt an" reads as an order to stop |
| "In der App holen" | Incomplete |
| "{Wien} gibt es schon heute" (search, no results) | "Vienna exists already" |
| "Eine kurze Hörprobe aus Kaiserliches Wien" | Case after "aus" |
| "Optionale Wege zählen nicht zu der 1 Station" | Ungrammatical in the singular |
| "Erste 2 Stationen kostenlos in der App" | Missing article |
| "Nach Interessen entdecken" / "Nach Interesse entdecken" | One English text, two German records |

### A.4 Untranslated, hardcoded and duplicated text

| Finding | Where |
|---|---|
| **"Companion listening" shown in English on /de/help/** (jump navigation and heading) | The untranslated-text report skipped it because the same English existed as a record value |
| **FAQ numbers "Q.24"–"Q.29" in English on /de/help/** | `de.json` covered only Q.01–Q.23 |
| "STOP 01" postmark on German pages | Hardcoded in `render.py` |
| Demo player: 9 English strings and `'en-GB'` | Translated by string replacement in `build.py`; How page passed an English literal `fail:` text |
| Month names and `if loc == 'de'` date logic | `render.py` (tip "Checked …") |
| 404 page, "store link added later", form status | English literals in `build.py`, translated by exact match |
| QR code label, store badge words | English in shared media snippets |
| Exact-English map `i18n/de.json` | 858 HTML + 22 JS entries. 308 were obsolete (no template uses them, or they duplicated `ui.json` values) and 8 JS entries were unused |
| Mechanism risk | Any change to English punctuation silently dropped the German |

### A.5 Plurals, grammar and formats

| Finding | Example |
|---|---|
| Two-form plural hardcoded in browser code | `n === 1 ? '.one' : '.other'` (catalogue), `count_one` (directory) |
| Search count built from rendered text | Replaced "1" and "2" in "1 result" / "2 results" |
| Missing plural forms fell back silently to "other" | No validation |
| German duration with English unit | "1 h 30", "1 h 30 – 2 h 30" |
| English duration without "min" | "1 h 30" |
| Audio time zero-padded, English units in German | "54 min 08 s" |
| No no-break space between number and unit | "6,1 km", "45 Min." could break across lines |

### A.6 Claims whose meaning differed between languages

- No verification state differed between English and German.
- "On sale today" (EN) and "die es heute gibt" ("that exists today", DE) carried different nuances. Both now say "available now" / "derzeit verfügbar".

---

## B. Final English/German glossary

The authority is `next/content/glossary.json`: 22 concepts, each with notes and lists of variants to avoid. A test checks every generated page against those lists.

| Concept | English | German |
|---|---|---|
| Product category | self-guided GPS audio walking tour | selbstgeführter GPS-Audio-Spaziergang |
| Destination | destination | Reiseziel |
| Experience | tour | Tour |
| Main stop | stop | Station |
| Brief stop | brief stop | kurzer Zwischenstopp |
| Walking story | walking story | Geschichte unterwegs |
| Estimated experience duration | estimated duration | voraussichtliche Dauer |
| Audio playback duration | listening time | Hördauer |
| Narration mode | narration mode | Erzählvariante |
| Mode names | Short · Balanced · Full | Kurz · Ausgewogen · Vollständig |
| Optional detour | optional detour | optionaler Abstecher |
| Companion listening | listen together | gemeinsam hören |
| Conversational questions | Ask your guide | Frag deinen Guide |
| Free preview | free preview | kostenlose Vorschau |
| Recorded sample | audio sample | Hörprobe |
| Device-voice demo | audio demo | Audio-Demo |
| Download CTA | Get the app | App herunterladen |
| Available | Available now | Jetzt verfügbar |
| Coming soon | Coming soon | Demnächst verfügbar |
| Temporarily unavailable | Temporarily unavailable | Vorübergehend nicht verfügbar |
| Unconfirmed | Not yet confirmed | Noch nicht bestätigt |
| Website language | language (of the website) | Sprache (der Website) |

**Conventions**
- English: British spelling, matching the existing `en_GB` locale. The English text already used this spelling consistently; no American spellings were found.
- German: Austrian standard German, informal *du* throughout, "Jänner", "Handy", „…“ quotation marks.

**Deviations from the starting table, with reasons**

| Deviation | Reason |
|---|---|
| "Stadtspaziergang" stays in German FAQ questions | They mirror search phrasing ("… für einen Stadtspaziergang in Wien") |
| Phone-count fact keeps "2 phones included" / "2 Handys inklusive" | It states the exact number of phones a purchase covers. "Gemeinsam hören" is the feature name; a vaguer phrase would weaken the "not unlimited" distinction |
| The comparison table's guided-tour column says "Ask the guide in person" / "Den Guide direkt fragen" | That cell describes a human guide, not the app feature |
| "Demnächst" alone inside a sentence | Avoids repeating "verfügbar" ("Weitere Reiseziele folgen demnächst") |
| Filter and fact labels shorten to "Duration" / "Dauer" | Chip width; the fact itself is labelled "Estimated duration" |

---

## C. Significant wording corrections

`reports/task11/wording.json` lists every change: 41 key edits, 73 term replacements and 12 German idiom fixes, each with before and after.

| Where | Before (EN / DE) | After (EN / DE) |
|---|---|---|
| Stories index | "Eight stories on tours you can walk today, from Vienna. One more comes with an upcoming tour." / "Acht Geschichten auf Touren, die du heute gehen kannst, aus Wien. Eine weitere kommt mit einer kommenden Tour." | "Discover eight stories on tours available now in Vienna. One more is waiting on a future tour." / "Entdecke acht Geschichten auf verfügbaren Touren in Wien. Eine weitere erwartet dich auf einer zukünftigen Tour." Both sentences are still built from the catalogue (one, upcoming and other forms) |
| Tour page modes | "Choose your mode", "Mode", "Narration length" / "Wähle deinen Modus", "Modus", "Länge der Erzählung" | "Choose your narration mode", "Narration mode", "Listening time" / "Wähle deine Erzählvariante", "Erzählvariante", "Hördauer" |
| Tour facts | "Estimated time" / "Geschätzte Dauer" | "Estimated duration" / "Voraussichtliche Dauer" |
| Itinerary | "Kurzer Halt", "kurze Halte" | "Kurzer Zwischenstopp", "kurze Zwischenstopps" (with correct dative) |
| Home walk section | "Ask the city" / "Frag die Stadt"; "Nimm einen Umweg" | "Ask your guide" / "Frag deinen Guide"; "Take an optional detour" / "Mach einen Abstecher" |
| Home comparison table | "Story length", "Detours", "Listening together"; "Bei Touren mit Begleitfunktion" | "Narration modes", "Optional detours", "Listen together"; "Bei Touren, die gemeinsames Hören unterstützen" |
| Help topics | "Companion listening" (English on /de/), "Tour modes and flexibility" / "Tourvarianten …" | "Listen together" / "Gemeinsam hören"; "Narration modes and flexibility" / "Erzählvarianten und Flexibilität" |
| Claims | "Every tour on sale today" / "Jede Tour, die es heute gibt" | "Every tour available now" / "Jede derzeit verfügbare Tour". Still used only in confirmed-claim forms |
| Availability | "Demnächst"; "Coming soon: … See all cities." | "Demnächst verfügbar"; "… See all destinations." / "Alle Reiseziele ansehen." |
| Category (metadata, press, leads) | "walking audio tour", "Audio-Stadtspaziergänge" | "audio walking tour", "Audio-Spaziergänge" |
| Actions | "View tour", "Explore this walk", "See our tours", footer "Download the app" | "Explore this tour" / "Diese Tour entdecken", "Explore tours", "Get the app" |
| Destination lead | "One tour today" / "Eine Tour heute" | "One tour available now" / "Eine Tour jetzt verfügbar" |
| Search, no results | "… is available today …" / "{Wien} gibt es schon heute …" | "… is available now …" / "Touren in Wien sind schon verfügbar, weitere Reiseziele folgen demnächst." |
| How it works, unknown state | "Not confirmed for the tours on sale today" | "Not yet confirmed for the tours available now" / "Für die derzeit verfügbaren Touren noch nicht bestätigt" |
| Mode name | "Voll" | "Vollständig" |

---

## D. Translation architecture before and after

| | Before (`src/`, live) | After (`next/`, preview) |
|---|---|---|
| Static template text | English literals in templates, translated after rendering by exact English string (`i18n/de.json`, 858 entries) | `[[hg:t:KEY]]` (text) and `[[hg:a:KEY]]` (attribute) with semantic keys in `content/copy/<page>.json` |
| Shared interface and sentence patterns | `ui.json` | `ui.json` (unchanged role) |
| Metadata and accessible names | Literal `<title>`, meta and aria text | `page.<page>.meta.*` and `page.<page>.a11y.*` keys |
| Browser texts | English in components, replaced by regex | `HG_RT` on every page: locale, device voice, plural rule (JS twin of `PLURAL_RULES`), `num()` and `runtime.*` texts |
| Build-time text | English literals in `build.py` | `copy/system.json`. The build stops if a language is missing |
| Formats | Hardcoded "h", months in code | `locales.json`: `units`, `months`, `date_pattern`, separators |
| Missing translation | Silent English; report only | Validation errors (file, key, language), plus a generator gate that refuses a translated page showing default-language text |
| Locale-independent text | `same-in-german.json` | `content/l10n.json` (29 names, citations, endonyms and placeholders) and data-declared identical values |

**Unchanged:**
- One content model and one generator; no new framework.
- Product facts stay only in records. A test confirms no price appears in a text record.
- The default build is untouched: tools take the old path when `content/copy` is absent. That path is removed at promotion.

---

## E. Migration inventory and remaining exceptions

| Item | Count |
|---|---|
| Literal-string translations before | 858 HTML + 22 JS (+ 31 "same in German") |
| Literal-string translations after (review sources) | 0. `i18n/de.json` and `same-in-german.json` are retired in `next/` |
| Migrated to new semantic keys | 526 template texts, plus 8 system texts, 10 runtime texts and 5 code texts (FAQ number, store badges, QR label, stamps) |
| Reused existing `ui.json` keys (avoided duplicates) | 29 |
| Obsolete entries removed | 308 HTML + 8 JS |
| Intentionally identical keys (English word = German word) | "Organisation", "Cookies", "LIVE" (postmark). A third language translates them |
| Invariant literals kept | 29 in `content/l10n.json`: brand, stores, networks, typefaces, legal citations, "English"/"Deutsch", legal placeholders |
| Text found with no German | 1 ("Companion listening"), now "Gemeinsam hören" |
| Same English, different German | 1 ("Explore by interest"), aligned |
| Missing keys | 0 (validation) |
| Keys total | 1117 (ui.json 567, copy 550) |
| Keys not read by real + fixture renders | 109. These are state-dependent texts (announced or paused destinations, claim forms, empty states) and legacy keys. They are listed by `l10n.usage()` and not deleted: each needs review |

**Remaining exceptions**
- **Imperial Vienna German meta description** still says "Audio-Stadtspaziergang". It is in the provisional tour record, which Task 11 must not edit (see M).
- **The "AIR MAIL" postmark** (decorative, `aria-hidden`) stays as brand artwork.
- **Postmark town names** print the destination's local name (WIEN) in every language.
- **Browser-native form validation bubbles** follow the browser language, not the page language.

---

## F. Dynamic grammar and formatting examples

| Case | English | German |
|---|---|---|
| 0 / 1 / 2 / 21 / 1000 search results | No results · 1 result · 2 results · 21 results · 1,000 results | Keine Ergebnisse · 1 Ergebnis · 2 Ergebnisse · 21 Ergebnisse · 1.000 Ergebnisse |
| Brief stops (dative) | Includes 1 brief stop / 3 brief stops | Inklusive 1 kurzem Zwischenstopp / 3 kurzen Zwischenstopps |
| Optional detours | 1 optional detour · 2 optional detours | 1 optionaler Abstecher · 2 optionale Abstecher |
| Free preview | First stop free · First 2 stops free | Die erste Station kostenlos · Die ersten 2 Stationen kostenlos |
| Phones | 1 phone included · 2 phones included | 1 Handy inklusive · 2 Handys inklusive |
| Single vs several tours (claims) | "Planned for Imperial Vienna: …" (single, provisional) | "Geplant für Kaiserliches Wien: …" |
| Estimated duration | 1 h 30 min · 2 h · 45–60 min · 1 h 30 – 2 h 30 min | 1 Std. 30 Min. · 2 Std. · 45–60 Min. · 1 Std. 30 – 2 Std. 30 Min. |
| Listening time | 54 min 8 s | 54 Min. 8 Sek. |
| Distance | 6.1 km · 350 m | 6,1 km · 350 m |
| Date | 5 December 2026 | 5. Dezember 2026 · 9. Jänner 2027 |
| Price (unchanged) | €6.99 | 6,99 € |

**Typography**
- A no-break space joins a number and its unit, keeps each duration on one line, and keeps "12 Stationen" together on cards.
- A doubled full stop after an abbreviated unit ("… 30 Min.. Die …") is removed.

**Unchanged:** stored minutes, seconds, prices and filter boundaries. EUR, CHF, CZK and JPY keep their own patterns and are not converted.

---

## G. Third locale and pluralization tests

`tools/content/l10n_pseudo.py` builds a pseudo language "xx" in a temporary copy only. It is never published. It differs from English and German in:
- plural rule: one / few / many, Polish-like;
- decimal comma and no-break-space thousands;
- date order and unit words;
- word order, with the number last;
- text about 50 % longer, with accented characters;
- device voice pl-PL.

| Check | Result |
|---|---|
| The site generates in 3 languages with no rendering-code change | pass (16 pages × 3) |
| Full build: /xx/ pages, html lang, og:locale, hreflang en/de/xx/x-default, sitemap (48 URLs), language switches, breadcrumbs, JSON-LD | pass |
| Browser, 5 xx pages: no page or console errors; no plain English left (only WIEN and STAATSOPER postmarks, brand) | pass |
| Plural categories: 1 → one, 3 → few, 5 → many, 22 → few, 25 → many | pass |
| Rule parity: build (Python) vs browser (JS) for 0–1000, all four rules | pass (node) |
| Missing translation: one key without xx stops generation with "copy/home.json: 'page.home.featured_tours' has no xx text" | pass |
| English-only story: no xx or de page, no links; the others have pages | pass |
| English literal added to a template: generation refused, naming page and text | pass |
| Mismatched placeholder or missing plural form: error naming file, key and language | pass |
| Task 04.1 hypothetical-locale test (now with marked clones) | 15/15 |

---

## H. Verification-state consistency

- **Imperial Vienna record:** unchanged (a test compares bytes). €6.99 / 6,99 €, no struck price, no launch discount.
- **Planned and unconfirmed markers:** How it works shows the same number in English and German: 12 "not yet confirmed" / 12 "noch nicht bestätigt", and 12 "Planned for" / 12 "Geplant für". A test checks this.
- **Claim forms:** every site-wide claim has the same set of forms (`single`, `single_provisional`, `provisional` …) in both languages.
- **"Every tour available now"** appears only in confirmed-claim forms.
- **Features reviewed:** Q&A, listening together, offline, free preview, narration modes, detours, GPS and recorded narration. None became more certain through wording.
  - Listening together keeps its exact phone count.
  - The free preview stays distinct from a free tour.
- **Register discrepancy reconciled.** The launch register's "2" counted the two rewritten headings that had no source at all, not snippet support.
  - Three published wording details rest only on snippet evidence: fountains "some are turned off in winter", tram 71 "for some years", wine "Unusually for a big city".
  - They are now marked in `verification.json` (`snippet_only_wording`), and the launch register states both counts.
  - No historical research was reopened.

---

## I. URL, search and language-switch regression

See the table in L.

- The language switch keeps the query string: `?theme=history&language=de` → `/de/tours/?theme=history&language=de`.
- Back and Forward restore both states.
- The narration-language filter `language=de` on the German page filters the tours' narration, not the interface.
- No URL, slug, parameter or canonical changed.
- The production sitemap contains no preview, fixture or handoff URL. Preview pages are noindex.

---

## J. Before-and-after screenshots

In `reports/task11/screens/`, before on the left, after on the right:

| File | Shows |
|---|---|
| `de-tour-facts-1440`, `de-tour-facts-390`, `en-tour-facts-390` | Estimated duration and units |
| `de-tour-modes-1440`, `de-tour-modes-320` | Narration modes and listening time. Shows the wrapping fix for the long "Voraussichtliche Dauer" label at ≤560 px |
| `de-itinerary-legend-390` | Brief stop and walking story |
| `de-home-walk-1440`, `de-home-compare-1440`, `de-home-compare-390` | Ask your guide, Abstecher, Erzählvarianten, Gemeinsam hören |
| `de-help-topics-390` | Help topics, no English |
| `de-stories-lead-1440` | New dynamic sentence |
| `de-catalogue-card-390`, `en-catalogue-card-390` | Durations; card facts no longer break inside "12 Stationen" |
| `de-how-features-1440` | Planned / not yet confirmed lines |

---

## K. Files and documentation modified

**Review sources (`next/`)**
- `content/copy/*.json`: 18 new files.
- `content/glossary.json` and `content/l10n.json`: new.
- `content/ui.json` and `content/locales.json`: changed.
- Editorial and FAQ records: wording only.
- Templates: keys.
- Components: demo player, catalogue, directory (`HG_RT`).
- `css/site.css`: one Task 11 rule.
- `i18n/` is retired.

**Tools**
- New: `tools/content/l10n.py`, `l10n_pseudo.py`, `migration/task11_keys.py`, `migration/task11_wording.py`.
- Changed:
  - `model.py`: loads copy files.
  - `render.py`: `a:` directive, `HG_RT`, plural forms, `meta_join`, FAQ number, stamps, dates.
  - `fmt.py`: plural rules with JS twins, units, audio, date, ranges.
  - `generate.py`: validation and gate.
  - `tour_page.py`, `build.py`: key-based system text, any-language form placeholder.

**Tests**
- New: `test_task11.py` (60 checks).
- Earlier suites updated where exact wording changed:
  - `test_workflow`, `test_catalogue_states`, `test_homepage`, `test_task07`/`08`/`09`/`10`/`10_1`, `test_counts`, `test_locales`, `qa71`.
  - Each update keeps the original assertion for older sources and states its purpose in a comment.
  - Two of them now really check something:
    - the German hero check in `test_homepage` had been skipped before;
    - `test_locales` now proves the gate refuses English clones.

**Docs**
- `CONTENT.md` §21: where text lives, placeholders and plurals, terminology, formats, missing translations, language-only content, interface vs narration language, adding a language.
- `DESIGN.md` §23.
- `README.md` note.

**Reports:** `reports/task11/{migration.json, wording.json, screens/, qa/}`.

---

## L. Tests executed and limitations

| Suite | Result |
|---|---|
| `run_all.py` (19 content suites incl. Task 11) | 19/19 |
| `qa11.py` Task 11 browser QA (local) | 17/17 (442 layout views, 0 overflow, 0 clipped) |
| `qa11.py` on the GitHub Pages nested path `/HermitGuide-website/preview/` | 17/17 |
| `qa6.py` homepage | 358/358 |
| `qa7.py` / `qa71.py` catalogue, URL state, Back/Forward, Pages paths, font=one | 61/61 / 80/80 |
| `qa8.py` / `widths8.py` / `contrast8.py` destinations | 64/64 / 80 views, 0 bad / 237 samples, 0 below contrast threshold |
| `qa91.py` / `contrast91.py` tour page | 71/71 / 462 samples, 0 below threshold |
| `qa101.py` stories and info pages | 47/47 |
| Default site vs `04e7317` build | identical (diff of every file outside `/preview/`) |
| `canvas:check` / `canvas:assets` | 0 drifted / 0 problems |

`qa11.py` covers:
- **Layout:** 13 pages in EN and DE at 320, 390, 559/560, 639/640, 834, 979/980/981, 1280, 1440, 1920 and 2560 px, plus one-font at 320/390/1440 (442 views). Checks overflow and clipped or off-screen labels.
- **Runtime:** German plural, zero form and grouping in the browser.
- **Search and demo:** German search count; demo labels ("Satz 1 von 5").
- **URLs:** language switch with query, Back/Forward, narration filter.
- **Language:** `html lang`, switcher `lang`, German accessible names.
- **Pages:** contact status, 404, console errors.

`qa10.py` (Task 10) is superseded by `qa101.py` since Task 10.1; it still expects the earlier fixture count of 38 stories.

**Limitations**
- Chromium only, no screen reader.
- Right-to-left layout is neither implemented nor tested.
- Browser-native form validation bubbles appear in the browser's language.
- The deployed site was checked through the fetch tool only, because the shell cannot reach github.io. Pages run 47565873536 succeeded. `/preview/de/stories/` shows the new sentence ("Entdecke acht Geschichten auf verfügbaren Touren in Wien …"), while the live `/de/stories/` still shows the approved one ("Acht Geschichten auf Touren, die du heute gehen kannst …").
- German review is by Claude, not by a native Austrian editor.

---

## M. Decisions requiring product-owner approval

1. **German category term.** Approve "Audio-Spaziergang" (glossary) over the previous "Audio-Stadtspaziergang", and the SEO exception for FAQ questions.
2. **Provisional tour record.** It still contains "Selbstgeführter Audio-Stadtspaziergang …" in its German meta description. It was not edited (Task 11 §14). Approve a one-word record change, or keep it.
3. **Phone-count wording.** Keep "2 phones included" / "2 Handys inklusive" as the exact entitlement next to the feature name "Listen together" / "Gemeinsam hören".
4. **Action label.** "Explore this tour" / "Diese Tour entdecken" replaces "View tour" / "Tour ansehen" on cards (longer in German; checked at 320 px).
5. **"Jänner"** in German dates (Austrian) rather than "Januar".
6. **Stories index sentence.** "Entdecke acht Geschichten auf verfügbaren Touren in Wien. Eine weitere erwartet dich auf einer zukünftigen Tour." It is close to the brief's suggestion, but "auf verfügbaren Touren in {Ort}" was chosen so it reads correctly for several destinations.
7. **Unused keys.** Review the 109 keys not read by current renders before deleting any.
8. **Native German review** of the full German copy before publication.

---

## N. Preview, rollback, unchanged default

**Preview**
- https://ristohajdukovic.github.io/HermitGuide-website/preview/
- https://ristohajdukovic.github.io/HermitGuide-website/preview/de/
- Fixtures: `/preview/fixtures/`

**Rollback:** `04e7317` (approved baseline). Task 11 commits only add `next/`, tools that stay backward-compatible, tests, docs and `site/preview/`.

**Default website**
- `src/` is unchanged since `04e7317`.
- The default build output equals the `04e7317` build: every file outside `/preview/` was compared.

**Canvas**
- Not republished: version `1796484026-0f8c`, sharing still public.
- `canvas:check` 0 drifted; `canvas:assets` 0 problems.

Task 12 has not been started. No language was published.
