# Task 05.1: Homepage final refinement and promotion

Status: **promoted**. The homepage refinements were reviewed in `/preview/`, passed QA there, and were moved into `src/`. `next/` is retired and the default site is rebuilt. The canvas is synchronised (0 drift).
Live URL: https://ristohajdukovic.github.io/HermitGuide-website/ (EN) and `/de/` (DE).
Rollback reference: `baad8e4`. Its default site is the same as `fe6aa6f` (Task 05 preview commit).

The accepted Task 05 decisions were not reopened: section order, hero search, headline, featured tours, board, phone, seven FAQs and final section. Task 06 and the Hermit walking animation were not touched.

## 1. Hero copy

| | EN | DE |
|---|---|---|
| Label | SELF-GUIDED GPS AUDIO WALKING TOURS | SELBSTGEFÜHRTE GPS-AUDIO-SPAZIERGÄNGE |
| Headline (kept) | Follow your curiosity. | (existing translation, unchanged) |
| Sub-headline (kept) | Discover cities through stories, at your own pace. | (unchanged) |
| Lead | Put on your headphones, follow the stories on your phone and explore on your own terms. From famous landmarks to the little things most visitors walk past. | Kopfhörer auf, den Geschichten auf deinem Handy folgen und die Stadt auf deine Art erkunden. Von den großen Sehenswürdigkeiten bis zu den kleinen Dingen, an denen die meisten vorbeigehen. |
| Search placeholder | Where would you like to explore? | Wo möchtest du losgehen? (kept) |
| CTAs | Explore tours · Try the audio demo | Touren entdecken · Audio-Demo ausprobieren |
| Benefits | the three Task 05 benefits, unchanged | unchanged |

Notes:
- The DE label was shortened from a longer first draft so it fits on one line at 360 px. Otherwise the 360×640 first screen did not show the search.
- First screen (EN and DE):

  | Sizes | On the first screen |
  |---|---|
  | 1440×900, 1440×700, 1280×720, 1180×800, 768×1024, 390×844, 360×640 | headline, search, Explore tours (homeqa) |
  | 844×390 | headline (homeqa) |
  | 1440×900, 1280×720, 768×1024, 390×844 | also the demo CTA and the demo note (extra51) |
  | 360×640 | the demo note falls just below the fold in EN and DE; in DE the demo CTA does too |

## 2. Audio demo

| Item | Implementation | Verified by |
|---|---|---|
| Label | "Try the audio demo" / "Audio-Demo ausprobieren" | test_homepage, homeqa |
| Note before playback | Under the CTAs, muted 14 px, linked with `aria-describedby`: "The demo uses your device's voice, not the recorded narration." / "Die Demo nutzt die Stimme deines Geräts, nicht die aufgenommene Erzählung." | test_homepage, homeqa |
| Intentional start | No speech on load. Speech starts only on the CTA or the phone's play control. | homeqa speech spy: 0 calls before the click |
| CTA activates the phone | Starts playback once; a second press does not restart it. Scrolls the phone into view and moves focus to its play/stop control (`preventScroll`, so there is no double jump). | homeqa: 390×844 and 1440×900 |
| Stoppable | The phone control stops playback and calls `speechSynthesis.cancel()`. | homeqa spy |
| No overlap | `cancel()` runs before each new utterance. A second CTA press while playing adds nothing. | homeqa: the spy counts utterances in flight |
| Fallback | No `speechSynthesis`, or a real `onerror` (interrupted and canceled are ignored): the caption reads "Your browser cannot read the demo aloud. How it works shows what the app does." and a **How it works** link appears in the phone. Without a demo page, the hero shows "How it works" in place of the demo CTA. | homeqa: synth removed and onerror forced |

Not verified: the quality of the speech output. The test browser has no audio output, so `speechSynthesis` was stubbed. No new audio was produced and no narration package was imported.

## 3. Conditional feature wording (§4, §5)

Each walk step now puts the benefit first; availability follows in a smaller line (`.walk-av`).

| Step | Benefit (EN) | Availability (EN) |
|---|---|---|
| Companion | Share the walk, not your headphones: a companion listens along on their own phone. | `home.bring`: "Available on tours with companion listening." If no tour has it: "Each tour page shows how many phones one purchase covers." |
| Pace and length | Make the walk your own: stop, pause and carry on whenever you like. | Supported tours also come in different lengths, from the essentials to the complete experience. |
| Detours | Something catch your eye? Your guide suggests a detour, with its own story and the time it adds. | Optional detours on supported tours. |
| Questions | Curious about something? Ask your guide about the place in front of you. | Available on supported tours. |

The repeated "On tours that…" openings are gone. All four lines are translated into DE.

**Phone Q&A line (§5).** The line follows the featured tour's `qa` state:

| `qa` state | Phone shows | Test |
|---|---|---|
| confirmed and available | "In the app, you can ask about this stop." | test_homepage |
| provisional | "On supported tours, you can ask your guide about what you discover." | test_homepage |
| unknown or missing | the same conditional line | test_homepage |
| explicitly unavailable | no Q&A line | test_homepage |

The real Imperial Vienna record is provisional, so the live homepage shows the conditional line. The unverified line was also removed from the How-it-works and Imperial Vienna phones. Those pages show the line only when Q&A is confirmed, and they have no conditional line. The tour's verification status was not changed.

## 4. Comparison table (§6)

Eight rows, each on its own line. Narration length is now separate from route and detours.

| Row (EN / DE) | Hermit Guide | Guided tour | Audio tour |
|---|---|---|---|
| When you start / Wann du startest | Whenever you like / Wann du willst | At set times / Zu festen Zeiten | Usually whenever you like |
| Your pace / Dein Tempo | Your own | The group's | Usually your own |
| How the stories start / Wie die Geschichten starten | By GPS, where they happened / Per GPS, dort, wo sie passiert sind | When the guide tells them / Wenn der Guide sie erzählt | GPS or play button, by provider / GPS oder Play-Taste, je nach Anbieter |
| Between the landmarks | Stories written for the walk | Depends on the guide / Hängt vom Guide ab | Depends on the provider |
| Story length / Länge der Erzählung | Several lengths on supported tours / Mehrere Längen bei unterstützten Touren | Usually fixed / Meist festgelegt | Usually one version / Meist eine Fassung |
| Detours / Umwege | Optional, on supported tours / Optional, bei unterstützten Touren | Set by the guide | Typically fixed |
| Questions | On supported tours | Ask the guide | Depends on the provider |
| Listening together / Gemeinsam hören | On tours with companion listening / Bei Touren mit Begleitfunktion | The whole group listens / Die ganze Gruppe hört zu | Depends on the provider |

Mobile (≤560 px): each row becomes a card with a 96 px label column. Tighter padding keeps the section at 1620 px for 8 rows (Task 05: 1570 px for 6). No horizontal scroll and no clipping from 320 to 560 px (qa2 overflow check, EN and DE).

## 5. Search fixes (§7)

One shared component (`[[hg:search]]` markup plus the `HG_SEARCH` script) now powers the hero search and the Tours page search, replacing two separate copies.

| Defect (both pages before) | Cause | Fix |
|---|---|---|
| Clicking a result did not navigate | `onMouseDown` closed the list before the click landed | Results navigate on click. Blur waits 180 ms and keeps the list open when focus moves inside `.tsearch`. |
| Tab from the input lost focus | The list closed on blur and focus went to a removed node | Tab moves through the results and "Browse all tours". Shift+Tab goes back. |
| Escape did nothing | No key handler | Escape closes the list and keeps focus in the input. |

Verified (homeqa plus extra51, Home and Tours, EN and DE):

| Case | Result |
|---|---|
| Mouse click, touch tap (mobile touch context), Enter on a focused result | navigates |
| Tab, Shift+Tab | correct order, focus stays visible |
| Escape | list closes |
| Clicking outside | list closes |
| No match | message naming the query; Home also links "Browse all tours" |
| Long list (fixture catalogue, ≥8 results) | the last result can be scrolled to and clicked |
| Upcoming destination | labelled "coming soon"; opens its destination page |
| Nested Pages path (`/HermitGuide-website/…`) | all of the above pass on the Pages copy |

No visual redesign.

## 6. Explore by interest (§8)

Hidden in the real catalogue: it has fewer than `min_themes` 3 themes. In fixtures, each theme heading is plain text and a separate count line ("3 tours, including:" / "3 Touren, darunter:") leads to the tour links. No "Explore history" links. Catalogue theme navigation is left to Task 07.

## 7. Help answers (§9)

The seven homepage FAQs are unchanged. Three Help answers that said Q&A was available everywhere were narrowed, EN and DE:
- can-i-ask-the-guide-questions
- how-is-hermit-guide-different-from-other-audio-guide-apps
- audio-tour-or-guided-tour-which-is-better

The companion, preview, modes and offline answers were already aligned in Task 05. Broader editorial review is left to Tasks 10/11.

## 8. Homepage heights (§10)

| Viewport | Before Task 05 | Task 05 | Task 05.1 |
|---|---|---|---|
| EN 1440×900 | 9020 | 9031 | 9195 |
| EN 390×844 | 9778 | 10560 | 10658 |
| DE 1440×900 | — | — | 9516 |
| DE 390×844 | — | — | 11207 |

The +164 px on desktop comes from the availability lines, the demo note and two more comparison rows. Nothing else grew, so no section was cut.

## 9. Before/after evidence

| File | Content |
|---|---|
| `reports/task05/sheet51_hero_desktop.jpg` | Task 05 preview vs 05.1, hero at 1440×900, EN and DE |
| `reports/task05/sheet51_mobile.jpg` | Task 05 preview vs 05.1 at 390 px: hero, walk steps, comparison |
| `reports/task05/sheet_*.jpg` | Task 05 sheets (unchanged reference) |

## 10. Regression results

All suites ran in Chromium (Playwright).

| Suite | Pre-promotion (preview) | Post-promotion (root) |
|---|---|---|
| Unit and generator tests (run_all, includes test_homepage 42 checks) | 12/12 | 12/12 |
| Smoke | 744 checks, 0 failures | 274 checks, 0 failures |
| homeqa (search, demo, first screen, overflow) | 74/74 | 74/74 root, 74/74 Pages copy |
| extra51 (touch tap, Enter on a result, demo CTA and note above the fold) | — | 16/18 root, 16/18 Pages copy; the 2 misses are the 360×640 items under §1 |
| navqa (shared navigation) | 349/349 | 349/349 |
| navqa2 | 70/70 | 70/70 |
| Catalogue UI | 0 differences | exit 0 |
| Accessibility (focus and contrast) | 1380 focus stops, 0 issues; 212 contrast samples, 0 failing | not rerun (output identical) |
| Font config | 40/40 + fixtures 40/40 | 40/40 |
| Label wrapping | 1824 labels, 0 worse | not rerun (output identical) |
| qa2 layout (9 pages × 18 viewports × default/menu) | 348 checks, 0 findings; fixtures 26, 0 | not rerun (output identical) |
| Promoted build = reviewed preview | 94/94 files identical (ignoring noindex) | — |
| canvas:check | 0 drifted, 0 missing, 0 extra | same |

Smoke has fewer checks post-promotion because `/preview/` (default pages) no longer exists.

Pricing is unchanged: EN €6.99, DE 6,99 €. No struck €9.99 and no launch label. A €9.99 appears only on the showcase demo card.

A contrast fix during QA: `.walk-av` measured 4.32:1 on the dimmed walk step and was raised to 5.45:1 minimum.

## 11. Files modified

| Area | Files |
|---|---|
| Templates | `src/templates/pages/PM-Home.dc.html`, `PM-Tours.dc.html`. Stylesheet link only: the other 12 page templates plus `destination.dc.html` and `tour.dc.html` |
| Generator | `tools/content/render.py` (shared search, `demo_qa_maybe`), `tools/content/tests/test_homepage.py` |
| Content | `src/content/ui.json`, `faqs/help.json`, `site.json`, `placements.json` |
| Translation, CSS | `src/i18n/de.json`, `src/css/site.css` |
| Generated | `src/canvas/**` (16 × 2 locales), `site/**` |
| Retired | `next/` (moved into `src/`), `site/preview/` default pages (fixtures remain at `/preview/fixtures/`) |
| Docs | `DESIGN.md` §17, `CONTENT.md` §16, this report, evidence sheets |

## 12. Canvas sync and rollback

| Item | Value |
|---|---|
| Canvas | "Hermit Guide — Combined website", version `1796341686-b615` (was `1796328886-b99f`) |
| Pages published | all 16 `project/PM-*.dc.html`. The 5 content pages changed (Home, Tours, How, FAQ, Imperial Vienna) plus the stylesheet link on every page |
| Stylesheet | The canvas pages linked a stylesheet asset matching repo `site.css` at commit `31b8a05`, older than Tasks 04–05.1. Current `src/css/site.css` uploaded as `/_blob/2d6760a5744120b57b552d1958c00a1e` (sha256 `7f29e5ed2622…`) and linked from all templates. The site build is unaffected (verified: rebuilt `site/` identical). |
| Hash check | `list_files` sha256 = local `src/canvas` for all 16 pages; `canvas:check` 0 drift |
| Untouched | showcase, fixtures, font=one setting, canvas pages not generated by the repo (Main, Design-System, City-Vienna, Tour-Imperial-Vienna, PM-Home-Mobile/Tablet) |
| Rollback | `git revert` of the Task 05.1 commit, or restore `site/` from `baad8e4`. Canvas: republish the `project/PM-*` files from `baad8e4:src/canvas` |

## 13. Limitations

| Limitation | Effect |
|---|---|
| Chromium only (the WebKit install failed in this environment) | Safari/iOS behaviour of search blur and focus is not tested |
| Speech stubbed, no audio output | Voice quality and real device voices are not verified |
| Touch is emulated; zoom is simulated by viewport | No real-device check |
| At 360×640 the demo note (and in DE the demo CTA) is just below the fold | Headline, search and Explore tours are still visible; left as is to avoid another hero change |
| bfcache: headless Chromium does not restore from it | Back-navigation with the search open is not tested |
| How-it-works and tour phones show only the confirmed Q&A line (no conditional line there) | Intentional; these pages show Q&A only once it is verified |
| Old search handlers remain unused in other templates | No behaviour effect; cleanup later |
| Explore by interest is hidden in the real catalogue | Theme navigation is Task 07 |
| Help, How and other copy outside the three answers | Editorial review is Tasks 10/11 |
