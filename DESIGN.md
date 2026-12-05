# Hermit Guide — Design System

**Status: default since Task 02.1** (December 2026). `src/css/site.css` is this design system and the canvas uses the same file. Component reference: the showcase at `/design-system/` (§15). Rollback reference: commit `8620dd6` (the Task 01.1 default before Task 02 was promoted).

The site is a template for hundreds of tours, dozens of destinations and more languages. Product facts and the content model are documented in [CONTENT.md](CONTENT.md); this file is the visual reference. Every new page or component is built from the tokens and rules below; a value that is not a token needs a reason written next to it.

## 1. Files and structure

| File | Role |
|---|---|
| `src/css/site.css` | The stylesheet, and the source from now on: edit it by hand, following this document. |
| `tools/design-system/build_v2.py` | (History) built this stylesheet from the previous one: removes dead and shadowed CSS, consolidates breakpoints, applies tokens and the fixes below, orders the file by section without changing the cascade. |
| `tools/design-system/diff.py` | Computed-style diff of every element (and `::before`/`::after`) on every page, old vs new. The regression check for any CSS change. |
| `tools/design-system/qa.py` | Responsive QA at 320–2560px: elements outside the viewport (ignoring the page wrapper's clip), clipped text. |
| `tools/design-system/audit_render.py`, `probe.js`, `targets.py` | Rendered audit: headings, buttons, sections, gutters, labels, pills, contrast (WCAG 2.2), touch targets. |

Order inside `site.css`:

1. **Tokens** (`:root`), 2. **Base** (reset, links, focus), 3. **Typography** (roles), 4. **Layout** (container, sections, bands), 5. **Shared components** (buttons, pills, cards, header, footer, menu, search, filters, phone mockup, stamps, split-flap board, story cards), 6. **Page-specific** (one page or one homepage section only), 7. **Utilities and review switches**.

Responsive rules sit next to the component they change (not in a separate block at the end), so a component is read and changed in one place. A few rules sit later than their section because an earlier rule with the same specificity styles the same element; moving them would change the result (the builder checks this against every page's real DOM).

## 2. Tokens

### Brand palette (unchanged values)

| Token | Value |
|---|---|
| `--paper` | `#F3E8D4` |
| `--paper-2` | `#EADBBF` |
| `--card` | `#FBF6EC` |
| `--line` | `#DCCDB0` |
| `--navy` | `#1B2440` |
| `--navy-2` | `#232E52` |
| `--navy-3` | `#2D3961` |
| `--ink` | `#1B2440` |
| `--text` | `#2F3651` |
| `--muted` | `#5F5848` |
| `--red` | `#D2452F` |
| `--red-ink` | `#A9351F` |
| `--red-btn` | `#C13F29` |
| `--mint` | `#94D7C2` |
| `--teal` | `#2C8A74` |
| `--mustard` | `#E9B24C` |
| `--blush` | `#F2D0C3` |
| `--tile` | `#3E5BA6` |
| `--sky` | `#D3EAE5` |

### Supporting brand values already in use (named, not new)

| Token | Value |
|---|---|
| `--cream-hi` | `#FFF7EE` |
| `--cream-2` | `#FFF8EC` |
| `--red-on-dark` | `#FF8D76` |
| `--postmark` | `#33458A` |
| `--amber` | `#E2AB4E` |
| `--tick` | `#2F7D6D` |
| `--mustard-ink` | `#8A6410` |
| `--muted-light` | `#8F8574` |

### Semantic colour roles

| Token | Value |
|---|---|
| `--color-bg` | `var(--paper)` |
| `--color-bg-alt` | `var(--paper-2)` |
| `--color-bg-dark` | `var(--navy)` |
| `--color-surface` | `var(--card)` |
| `--color-surface-raised` | `var(--cream-2)` |
| `--color-text` | `var(--text)` |
| `--color-heading` | `var(--ink)` |
| `--color-text-muted` | `var(--muted)` |
| `--color-text-on-dark` | `var(--card)` |
| `--color-text-on-dark-muted` | `rgba(251,246,236,.8)` |
| `--color-border` | `var(--line)` |
| `--color-border-strong` | `var(--navy)` |
| `--color-border-on-dark` | `rgba(251,246,236,.18)` |
| `--color-action` | `var(--red-btn)` |
| `--color-action-text` | `var(--cream-hi)` |
| `--color-action-secondary` | `var(--navy)` |
| `--color-link` | `var(--red-ink)` |
| `--color-label` | `var(--muted)` |
| `--color-label-accent` | `var(--red-ink)` |
| `--color-focus` | `var(--red)` |
| `--color-success` | `var(--teal)` |
| `--color-warning` | `var(--mustard-ink)` |
| `--color-error` | `var(--red-ink)` |
| `--color-hand` | `var(--tile)` |

### Typography: families

| Token | Value |
|---|---|
| `--font-sans` | `'Plus Jakarta Sans',ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif` |
| `--font-mono` | `'Courier Prime','Courier New',monospace` |
| `--font-hand` | `'Caveat',cursive` |

### Typography: roles (size / line height / tracking)

| Token | Value |
|---|---|
| `--fs-display` | `clamp(40px,3.4vw + 24px,72px)` |
| `--lh-display` | `1.04` |
| `--ls-display` | `-.02em` |
| `--fs-h2` | `clamp(32px,1.9vw + 24px,48px)` |
| `--lh-h2` | `1.08` |
| `--ls-h2` | `-.02em` |
| `--fs-h3` | `clamp(24px,.6vw + 20px,28px)` |
| `--lh-h3` | `1.2` |
| `--ls-h3` | `-.01em` |
| `--fs-h3-lg` | `36px` |
| `--fs-h4` | `20px` |
| `--lh-h4` | `26px` |
| `--fs-lead` | `clamp(18px,.3vw + 17px,20px)` |
| `--lh-lead` | `1.5` |
| `--fs-body` | `17px` |
| `--lh-body` | `24px` |
| `--fs-body-sm` | `15px` |
| `--lh-body-sm` | `22px` |
| `--fs-caption` | `13px` |
| `--lh-caption` | `18px` |
| `--fs-label` | `12px` |
| `--fs-label-sm` | `11px` |
| `--fs-label-lg` | `13px` |
| `--lh-label` | `16px` |
| `--ls-label` | `.08em` |
| `--fs-button` | `15px` |
| `--lh-button` | `20px` |
| `--fw-regular` | `400` |
| `--fw-medium` | `500` |
| `--fw-semibold` | `600` |
| `--fw-bold` | `700` |
| `--fw-heavy` | `800` |

### Spacing scale

| Token | Value |
|---|---|
| `--space-3xs` | `2px` |
| `--space-2xs` | `4px` |
| `--space-xs` | `8px` |
| `--space-sm` | `12px` |
| `--space-md` | `16px` |
| `--space-lg` | `24px` |
| `--space-xl` | `32px` |
| `--space-2xl` | `48px` |
| `--space-3xl` | `64px` |
| `--gap-icon` | `var(--space-xs)` |
| `--gap-inline` | `var(--space-sm)` |
| `--gap-buttons` | `var(--space-sm)` |
| `--gap-cards` | `var(--space-lg)` |
| `--gap-grid` | `var(--space-lg)` |
| `--pad-card` | `28px` (steps down to `--pad-card-phone` 24px at 720px and below) |
| `--pad-card-phone` | `var(--space-lg)` = 24px |
| `--fs-input` | `16px` (every editable field and native select) |
| `--color-field` | `#FFFDF8` (surface of text fields, selects and textareas) |
| `--stack-heading` | `var(--space-md)` |
| `--stack-content` | `var(--space-2xl)` |
| `--section-y` | `112px` |
| `--section-y-tablet` | `88px` |
| `--section-y-phone` | `72px` |

### Layout

| Token | Value |
|---|---|
| `--w-content` | `1280px` |
| `--w-narrow` | `720px` |
| `--w-wide` | `1440px` |
| `--gutter` | `32px` |
| `--gutter-phone` | `16px` |
| `--header-h` | `69px` |

### Shape

| Token | Value |
|---|---|
| `--border` | `1px` |
| `--border-strong` | `1.5px` |
| `--radius-sm` | `8px` |
| `--radius-control` | `14px` |
| `--radius-card` | `20px` |
| `--radius-lg` | `24px` |
| `--radius-pill` | `999px` |
| `--shadow` | `0 1px 2px rgba(27,36,64,.08),0 14px 34px rgba(27,36,64,.12)` |
| `--shadow-lift` | `0 2px 4px rgba(27,36,64,.08),0 22px 48px rgba(27,36,64,.18)` |

### Motion

| Token | Value |
|---|---|
| `--dur-fast` | `.15s` |
| `--dur-base` | `.2s` |
| `--dur-slow` | `.3s` |
| `--ease` | `ease` |
| `--ease-out` | `cubic-bezier(.2,.8,.2,1)` |
| `--transition-hover` | `transform var(--dur-base) var(--ease),box-shadow var(--dur-base) var(--ease)` |

### Deprecated aliases (kept for markup that still uses them)

| Token | Value |
|---|---|
| `--rc` | `var(--radius-card)` |
| `--rs` | `var(--radius-control)` |
| `--bw` | `var(--border-strong)` |

## 3. Typography

| Role | Class / element | Family | Size | Weight | Line height | Tracking |
|---|---|---|---|---|---|---|
| Display / H1 | `.serif.d1` | `--font-sans` | `--fs-display` (40–72px) | 800 | `--lh-display` 1.04 | `--ls-display` |
| H2 (section heading) | `.serif.d2` | sans | `--fs-h2` (32–48px) | 800 | 1.08 | -.02em |
| H3 (card, step title) | `.serif.d3` | sans | `--fs-h3` (24–28px) | 700–800 | 1.2 | -.01em |
| H3 large (featured card, walk steps) | `.feat-tour .d3` | sans | `--fs-h3-lg` 36px (28px phone) | 800 | 1.17 | -.015em |
| Walk step title | `.walk-t` | sans | `--fs-h3-lg` 36px (28px phone) | 800 | 42px / 34px | -.6px |
| H4 (small card title) | `h3` in cards | sans | `--fs-h4` 20px | 800 | 26px | 0 |
| Large body / lead | `.lead` | sans | `--fs-lead` (18–20px) | 400 | 1.5 | 0 |
| Body | base | sans | `--fs-body` 17px | 400 | 24px | 0 |
| Small body | captions, card text | sans | `--fs-body-sm` 15px | 400 | 22px | 0 |
| Caption | notes, form help | sans | `--fs-caption` 13px | 400–600 | 18px | 0 |
| Labels | see §3a (label roles) | mono | 11–13px by role | 700 | 16px | `--ls-label` .08em, uppercase |
| Navigation / group labels | `.nav a`, menu numbers, FAQ groups | mono | `--fs-label-lg` 13px | 700 | 1.2 | .08em, uppercase |
| Decorative handwriting | `.hand` (story titles on stamps) | `--font-hand` | per component (22–38px) | 600 | 1.15 | 0 |
| Buttons | `.btn` | sans | `--fs-button` 15px | 700 | 20px | 0 |
| Form fields | contact and partner inputs, textareas | sans | 16px (never below: prevents phone zoom) | 400 | 22px | 0 |
| Prominent search (variant) | `.tsearch input` (home, tours), 60px tall | sans | 18px | 500 | normal | 0 |
| Compact control | sort select `.sorts`, 44px tall | sans | 16px (`--fs-input`) | 700 | normal | 0 |

Rules: headings use the `.d1`–`.d3` classes, never a new pixel size. Mono is for functional labels (status, metadata, navigation), never for sentences. The handwritten face is decoration on stamps and route stories only; its sizes are per component because Caveat runs small.

### 3a. Label roles

| Role | Examples | Size | Style | Rule |
|---|---|---|---|---|
| Decorative (stamp, passport, postmark) | "Issued 2026" (`.stamp-iss`), stamp numbers, postmark text inside illustrations | 11px (`--fs-label-sm`); city stamps 13px | mono, uppercase, muted | Never carries information that appears nowhere else |
| Functional metadata | section kickers (`.mono`), breadcrumbs, fact labels (`.tc-facts dt`, `.kv dt`), table heads, sort label | 12px (`--fs-label`) | mono, uppercase, .08em | The default label |
| Availability and status | "Coming soon" (`.pmc-soon`, `.stamp-badge`, `.lc-soon`, `.depb-k`), "Free" (`.rt-free`), "Sample coming soon" (`.hw-soon`), filter counts (`.fo-s`) | 12px | mono, uppercase, on a pill or muted | Always text, never colour alone; must not wrap inside a pill (`white-space:nowrap`) |
| Highlight pill | "Featured tour" (`.pill-solid`), `.pill` | 13px | mono, .04em (pills fit German on one line) | One per card |
| Tour category | card kicker "Vienna, Austria · History" (`.tc-kick .mono`), stamp tags (`.lc-tags`), story city tag (`.pmc-tag`) | 12px; 13px on catalogue stamps | mono, uppercase | City first, then theme |
| Narration languages | fact "Audio: English, German" (`dt` 12px label + `dd` body text), filter group "Narration language" | label 12px, value 15–17px body | label mono, value sans | Language names are values, not labels: never in mono caps |
| Duration and price | `.lc-len` "1 h 30 – 2 h 30 · 12 stops" 13px; facts `dd`; price `b` 20px+ with `.tiny` note 13px | 13px minimum for numbers in labels | mono for the compact line, sans for prices | Prices never in a label size |
| Phone mockup UI | text inside `.phone` | 10–11px at 0.8 scale | app UI | Brand exception: it shows the app, it is not site text |

Functional text is never reduced to match a decorative label. All label roles were checked for wrapping and overflow in English and German at 24 widths from 320 to 1440px.

## 4. Spacing and layout

| What | Value |
|---|---|
| Content width | `--w-content` 1280px (`.wrap`) |
| Reading width | `--w-narrow` 720px (legal text, long answers) |
| Wide | `--w-wide` 1440px (full-bleed media only) |
| Page gutter | `--gutter` 32px from 721px up, `--gutter-phone` 16px at 720px and below |
| Section padding | `--section-y` 112px, `--section-y-tablet` 88px (721–980), `--section-y-phone` 72px |
| Page hero | 64px top, 72px bottom (`.pg-hero`) — a documented variant |
| Grid / card gaps | `--gap-grid` / `--gap-cards` 24px |
| Card padding | `--pad-card`: 28px, 24px at 720px and below (the token changes; cards never set their own phone padding) |
| Featured card (variant) | `.feat-tour`: 40px from 981px up, 24px below — the one wide featured tour card on Home, Tours and City pages |
| Heading → description | `--stack-heading` 16px |
| Heading block → content | `--stack-content` 48px |
| Icon → text | `--gap-icon` 8px; inline groups `--gap-inline` 12px; button groups `--gap-buttons` 12px |

## 5. Breakpoints

| Tier | Query | Use |
|---|---|---|
| Small phone | `(max-width:560px)` | single column for dense grids and tables |
| Phone | `(max-width:720px)` | phone layout, 16px gutter, 72px sections |
| Tablet | `(max-width:980px)` (tablet only: `(min-width:721px) and (max-width:980px)`) | mobile menu, stacked heroes, 88px sections |
| Small desktop | `(max-width:1180px)` | 4-up grids become 2-up, split-flap board stacks |
| Full-screen hero | `(min-width:981px) and (max-height:…)` | the only height queries: fit the homepage hero to short screens |

Previous one-off breakpoints (480, 640, 760, 860, 900, 1080) were folded into these tiers. Card grids are the exception to the nearest-tier rule: grids that went to one column at 640px now do so at 560 (two columns still fit at 561–720px), and three-column grids that went to two at 1080px now do so at 980 (cities, press kit, How-it-works cards, audio samples). Checked at ±1px around every tier and every 20px from 320 to 1440px, both languages; 360 was replaced by an intrinsic `flex-wrap` on the footer download row. Prefer intrinsic layout (`flex-wrap`, `minmax()`, `auto-fit`) before adding a breakpoint.

## 6. Shape, borders, elevation

| Element | Radius | Border |
|---|---|---|
| Controls (buttons, inputs, selects) | `--radius-control` 14px | `--border-strong` 1.5px (transparent on the primary button) |
| Cards (tour card, info cards, kit, team, forms, tables) | `--radius-card` 20px | `--border-strong` 1.5px `--line` |
| Large containers (walk stage, hero media) | `--radius-lg` 24px | none |
| Pills, status badges, tags | `--radius-pill` | `--border-strong` 1.5px |
| Elevation | `--shadow` (resting), `--shadow-lift` (hover on clickable cards) | |

Borders are declared at 1.5px; Chrome currently draws a 1.5px border as 1px on most screens, so screenshots show 1px. Use the token, not 1px.

**Brand exceptions (documented, not inconsistencies):** stamps (perforated edges drawn with radial gradients, own `--r`/`--p` per stamp size), passport/visa pages, tickets, the split-flap board (flap metrics `--w`/`--h`/`--fs` per size), illustrations, the phone mockup (an app UI at 0.8 scale, its own small sizes) and the airmail menu sheet.

## 7. Colour roles

Use semantic tokens in new work (`--color-text`, `--color-text-muted`, `--color-action`, …); the palette names stay for brand components. Contrast (measured on the rendered pages):

| Pair | Ratio | Use |
|---|---|---|
| `--text` on `--paper` | 9.8:1 | body |
| `--muted` on `--card` / `--paper` | 6.6 / 5.8:1 | secondary text, labels |
| `--red-ink` on `--paper` | 5.4:1 | red labels, links — use `--red-ink`, never `--red`, for text |
| `--red` on `--paper` | 3.7:1 | large text, icons, focus ring only (3.4:1 on navy) |
| `--color-action-text` on `--red-btn` | 4.9:1 | buttons |
| cream on `--navy` at .8 | 9.6:1 | text on dark sections |

## 8. Interaction states and motion

| State | Rule |
|---|---|
| Focus | `:focus-visible` 3px `--color-focus` outline, 3px offset, on every interactive element |
| Hover on clickable cards | lift 3–4px + `--shadow-lift`, `--dur-base` |
| Buttons | colour/background change `--dur-fast`; no layout shift |
| Accordions | marker rotates `--dur-base`; content appears without animation |
| Menu sheet | slide/fade ~.18s; focus trapped, Esc closes, background inert |
| Status | never by colour alone: text label ("Coming soon", counts) next to colour |
| Reduced motion | transitions off for `.pm *`; split-flap shows final state; the Hermit walk jumps checkpoint to checkpoint (component handles it) |

## 9. Accessibility requirements

WCAG 2.2 AA: body text ≥4.5:1, large text ≥3:1, focus visible, targets ≥24px (aim 44px for primary phone controls), no status by colour alone, readable text in inactive animation states, reduced motion respected. `npm`-free checks: `audit_render.py` (contrast), `targets.py` (targets).

## 10. New destinations and tours

New destinations and tours are **content, not pages**: add records under `src/content/` as described in [CONTENT.md](CONTENT.md).
Their pages are generated from the shared templates `src/templates/destination.dc.html` and `src/templates/tour.dc.html` by the
renderers in `tools/content/render.py` (tour cards, catalogue stamps, city and story cards, facts, prices, route, FAQs, board,
filters, search). Do not copy an existing page, and do not add CSS, markup or scripts for an ordinary new destination or tour.
The canvas pages in `src/canvas/` are generated output: change a template, regenerate (`npm run build`), then sync the canvas.

Change a template only for design work, and then for every destination or tour at once:

1. Keep the section order and classes. Sections: `section.sec` (+ `.band` or `.night`), content in `.wrap`, heading block `.sec-head` with `.mono` kicker, `h2.serif.d2`, `p.lead`.
2. Product facts and component text come from renderer directives (`[[hg:…]]`, see CONTENT.md §5); never type a price, duration, count or tour name into a template.
3. Cards: `.tourcard`, `.lc` stamps, `.pmc` story cards — reuse, don't restyle. A new card type uses `--radius-card`, `--pad-card`, 1px `--color-border`, `--shadow`.
4. Labels: `.mono` (12px) for metadata, `.pill` for status. Copy rules (one phrase per fact) are in the content brief.
5. Breakpoints: only the tiers in §5. No new colour values: pick a semantic token; if none fits, add a token here first.
6. Before merging: `npm run test:content`, `diff.py` (no unexpected differences), `qa.py` (no findings at 10 widths, both languages), `tools/test_site.py`, and check the fictional catalogue at `/preview/fixtures/` (long names, other currencies, missing optional data).

## 11. What v2 changed (from the generator log)

| Change | Count |
|---|---|
| Dead rules removed (styles for components no longer on any page) | 351 |
| Dead selectors removed from shared rules | 30 |
| Shadowed declarations removed (a later rule always wins) | 65 |
| Media queries moved to the four tiers | 55 |
| Same-selector blocks merged | 26 |
| `!important` declarations | 25 → 15 |
| Label sizes / tracking unified | 17 rules; label roles (§3a) 8 rules |
| Focus rings moved to `--color-focus` on light surfaces | 11 rules |

## 12. Size variants (decided in Task 01.1)

| Item | Decision | Why |
|---|---|---|
| Walk step title | Uses `--fs-h3-lg` (36px, 28px on phones) | Same role as the featured tour title; 34px was a one-off |
| Featured tour card padding | Kept: 40px from 981px up, 24px below (`.feat-tour`) | One wide featured card per page; 28px looked cramped at full width |
| Contact card padding on phones | 24px (`--space-lg`), was 22px | Standard phone card padding |
| Tour search field | Kept: 18px text, 60px tall | Prominent-search variant, the main action of Home and Tours |
| Sort menu | 16px (`--fs-input`), 44px tall (Task 02; was 15px) | Compact control role; 16px stops iOS Safari zooming the page on focus |
| Story-card status pill | `white-space:nowrap`; the tag row wraps instead | At 12px "Coming soon" broke inside the pill at 320 and 760–980px |

No new tokens were added for these: each is either an existing token or a documented component variant.

## 13. Remaining complexity (kept on purpose)

**1 `!important` declaration** (was 15 before Task 02)

| Rule | Why it is needed |
|---|---|
| `@media (prefers-reduced-motion:reduce)` `.pm *{transition:none}` | Must beat every component transition (standard pattern) |

Removed in Task 02: stamp and wavy hover (tilt and lift now compose through `--tilt` / `--lift`), header hide (`.hdr-row .nav`), "Coming soon" stamp badge (`.stamp-badge.soonb`), consent row (own `.cf-consent` block), legal and comparison table overrides (selectors that match the base rules).

**About 100 rules placed later than their section** (a Task 01 measurement from the generator, not recounted since the stylesheet became hand-edited) because an earlier rule with the same specificity styles the same element and moving them would change the result. Most are in the footer (14), story cards (11), filters (7), header, menu and language switch (22), and headings and containers that interact with container queries (13). They are correct as they are; Task 02 can fold them into their components when those components are touched.

**Inline styles** (Task 02 moved the hero lead width, hero and FAQ layout, heading stacks, kicker rows and search-result typography into classes; stamp icons now carry `style="--tilt:…"` instead of a transform. Task 01.1 removed the redundant ones: 16× `min-height:48px` on the header button, 6 empty `style=""`, and the price note / tour-card text colours, now `.tiny` and `.tc-info>p`). What remains is intentional: stamp tilts, split-flap `--i` indices, the audio progress width, press-kit swatch colours, postmark positions, and the phone mockup's internal layout.

## 14. Components (Task 02)

The reference rendering of every component is the showcase at `/design-system/` (see §15).

### 14.1 Component matrix

| Component | Class / reference | Variants | Where |
|---|---|---|---|
| Primary button | `.btn.btn-red` | default, hover (lift 1px), active (darker), focus ring, disabled, loading (`aria-busy="true"`), with icon | all pages |
| Secondary button | `.btn.btn-line` | as primary; inverted inside `.night` | all pages |
| Tertiary button / link | `.btn-text` (aliases: `.linkbtn`, `.kit-dl`, `.cc-go` text) | default, hover (thicker underline), disabled | filters, press kit, city cards |
| Icon button | `.tsearch .go`, `.menu-btn`, `.fp-close`, `.sk`, `.pl`, `.hw-play` | 44–74px, always an `aria-label` | header, search, filters, audio |
| Button group | `.btn-row` (and `.hero-ctas`) | wraps; full-width buttons below 561px | heroes, CTAs |
| State behaviour | `states.js` (loaded by the page runtime and the showcase) | `aria-disabled` / `aria-busy` controls cannot be activated | all pages |
| Text field / textarea / select | `.cform input`, `textarea`, `select` | default, focus, `aria-invalid`, valid message, disabled, placeholder | contact, partners |
| Field message | `.field-msg.is-error` / `.is-ok` | error (with "!"), success (with "✓") | forms, audio |
| Consent checkbox | `.cf-consent` | default, checked, focus | contact, partners |
| Prominent search | `.tsearch` | 18px text, 60px tall, results popup `.tpop` with `.tres`, empty state `.tpop-empty` | home, tours |
| Compact select | `.sorts` | 16px, 44px tall | tours |
| Filter group / option | `details.fg`, `button.fo[role=checkbox]` | selected (`aria-checked`), unavailable (`.is-soon`, `aria-disabled`), no results (`.is-zero`), counts `.fo-n`, `.fo-s` | tours |
| Pills and badges | `.pill`, `.pill-solid`, `.pmc-soon`, `.rt-free`, `.pmc-tag`, `.stamp-badge(.soonb)` | see 3a | cards, filters, route |
| Price | `.price` (`b` current, `s` previous with a screen-reader "Previous price:", `.tiny` purchase unit), `.price-free` | standard, discounted, other currency, catalogue size | tour cards, tour page |
| Featured tour card | `.tourcard.feat-tour` | 40px padding (24px phones), wide | home, tours, city |
| Standard tour card | `.tourcard` | 28px / 24px padding | tours, city |
| Catalogue stamp card | `.stamp.lc` in `.lc-grid` | available (link), coming soon (`.lc-soon-card`), missing image | tours, city |
| Destination card | `.stamp.lc` in `.cities-grid` | live, coming soon | cities |
| Story card | `.stamp.pmc` in `.pmc-grid` | default, coming soon (`.pmc-soon` in `.pmc-tags`) | home, stories, city |
| Information card | `.hw-card`, `.ct-card`, `.team-card`, `.side-card`, `.ga-card`, `.ab-col`, `.pt-rule` | with stamp icon, with action | info pages |
| Section heading | `.sec-head`, `.sbs-head`, `.pg-head`, `.tours-head`, `.faqp-head`; `.head-stack`, `.kick-row` | marketing, editorial, page, compact | all pages |
| Heading roles | `.d1` / `.h-display`, `.d2` / `.h-section`, `.d3` / `.h-card` | — | all pages |
| Metadata | `.tc-facts` / `.hero-facts` (dl), `.kv`, `.lc-len`, `.crumbs` | — | cards, tour page |
| Audio sample row | `.hw-sample` with `.hw-play`, `.audio-bar`, `.audio-time` | unavailable (disabled), play/pause (name changes, no aria-pressed), loading (`aria-busy`), error (`.field-msg`, `role="alert"`) | how it works |
| Phone mockup player | `.phone .np` | app interface (brand exception) | home, tour, how |
| Accordion | `.faq details`, `details.fg`, `.lg-toc` | FAQ (numbered, large), filter (compact), contents (small) | help, tour, city, legal |
| Comparison table | `.cmpt` | desktop table; ≤720px short headers; ≤560px one card per row | home |
| Information table | `.lg-tbl` | desktop table; ≤720px one card per row with `data-l` labels | privacy |
| Language switch | `.lang-sw` (`.hdr-cta`, `-menu`, `-ft`) | pill (header), full names (menu, footer) | all pages |

### 14.2 Buttons

| Property | Value |
|---|---|
| Height | `min-height:48px` (primary, secondary); text buttons `min-height:44px` |
| Padding | `0 20px`; text buttons 0 |
| Radius / border | `--radius-control` (14px) / `1.5px solid` (transparent on primary, navy on secondary) |
| Type | `--fs-button` 15px / 20px, 700; text centred; never smaller to make a label fit |
| Wrapping | One line wherever it fits. A button never shrinks below its label (`flex-shrink:0`) and never gets wider than its container (`max-width:100%`): in a row, the group wraps first; a label longer than the container wraps inside the button, which grows in height (10px vertical padding). The header CTA stays on one line. |
| Icon | 18×18, `--gap-icon` 8px before the label, `aria-hidden` |
| Hover / active | lift 1px / back to 0; primary darkens to `--red-ink`; secondary tints the background |
| Focus | 3px `--color-focus` ring, 3px offset |
| Disabled | Native `disabled` for buttons that are simply unavailable (the browser blocks them and removes them from the tab order). `aria-disabled="true"` when the control must stay focusable (a link, or a button whose reason is explained next to it): `states.js` blocks click, Enter and Space. Paper-2 background, muted text (5.2:1), no hover or pressed movement. |
| Loading | Set `aria-busy="true"` and `aria-disabled="true"` (not `disabled`, so focus stays on the button), change the label to the action in progress ("Sending…") and announce it in a `role="status"` region. The button keeps its colour and shows a spinner (a static ring under reduced motion); `states.js` ignores further presses until the attributes are removed. |
| Phones | inside `.btn-row` every button is full width below 561px, so primary and secondary stay the same height |
| Link colour | Links inherit their colour through `:where(a){color:inherit}` (zero specificity) in the stylesheet, so a link component (`.btn-red`, `.sbadge`, `.kit-dl`) keeps its own colour on hover and focus. Never add `a:hover{color:…}` without a component class. |

Use one primary button per group. Long German labels are fine: buttons grow, groups wrap. Do not add new colours or sizes; a third emphasis is `.btn-text`.

### 14.3 Form controls

Fields: `--fs-input` 16px, `min-height:50px`, `12px 14px` padding, `--radius-control`, `1.5px` `--muted-light` border, `--color-field` fill; focus = red ring; invalid = `aria-invalid="true"` (red border + 1px inner line) plus a `.field-msg.is-error` connected with `aria-describedby`; success = `.field-msg.is-ok` (navy text with a green ✓; the brand green is 4.1:1 at 13px, too low for text), also connected with `aria-describedby`; disabled = paper fill, muted text. Every field has a `<label for>`; placeholders only show an example. The consent row is `.cf-consent` (checkbox 24px, label 15px muted) and is separate from `.cf-f` field labels. Search keeps 18px and 60px height (prominent variant); the sort select is the compact variant (16px, 44px). Browser zoom is never blocked.

### 14.4 Cards

Shared foundation: `--card` surface, `--radius-card` 20px, `1.5px --line` border, `--shadow`, `--pad-card` (28 / 24px). Card text: heading `.d3` or 20px/26px 800 (`h3` in info cards), description 15–17px muted, metadata 12px mono labels, price 22–28px.

Tour cards follow one order where the fields exist: destination · category → name → description → duration → distance and stops → languages → preview ("First 2 stops free") → price and purchase unit → action. Compact cards drop the later fields, never reorder them. The catalogue card footer holds duration on the left and price on the right and sits at the bottom of the card (`margin-top:auto`), so cards in one row line up even when titles run to three lines. No fixed heights, no truncation.

Optional fields are left out of the markup, not emptied; an empty `.lc-foot`, `.tc-facts`, `.tc-foot`, `.tc-kick` or `.pmc-tags` is hidden, so a missing value never leaves a separator or a gap. Category tags (`.pmc-tag`) have a 12px radius: identical to a pill on one line, and a clean rounded box if a long destination label has to wrap; status pills never wrap.

Brand exceptions: perforated stamps (`.stamp`, own `--r`/`--p`, no radius, no border, drop shadow instead of `--shadow`), wavy story ticket (`.wavy`), passport pages, the press-kit card (16px inner padding around a preview area). Stamp links tilt and lift through custom properties: `transform: translateY(var(--lift)) rotate(var(--tilt))`; hover sets `--lift:-4px; --tilt:0deg`. Set a tilt with `style="--tilt:-1.5deg"`, never with an inline `transform`.

### 14.5 Pills, badges, metadata, price

Roles and sizes are in §3a. Status and highlight pills never wrap inside (`white-space:nowrap`); groups wrap; category tags wrap only when a label is longer than the card. One highlight pill per card. Status is always words. Price: current price in `b` (strongest), previous price in `s` with a visually hidden "Previous price:" (German "Bisheriger Preis:"), purchase unit in `.tiny` (13px muted). A free preview is written as a fact or `.price-free` next to the price ("First 2 stops free"), never in place of the price. Currency and number format come from the translation; do not hard-code a currency in CSS.

### 14.6 Audio

Website sample rows (`.hw-sample`): 52px play button, title 17px bold, kicker 12px label, status/time 12px mono, progress `.audio-bar`.

| Aspect | Rule |
|---|---|
| Play / pause | One command button. Its accessible name says what pressing it does next: "Play sample: Vienna State Opera" ↔ "Pause sample: Vienna State Opera" (the icon changes with it). No `aria-pressed`: a changing name and a toggle state together are announced twice. |
| Keyboard | A native `<button>`: Tab to reach, Enter or Space to activate. |
| State changes | Announced in a `role="status"` region ("Playing", "Paused", "Finished"). |
| Progress | `role="progressbar"` with an `aria-label` ("Sample progress", "Story progress"), `aria-valuenow` 0–100 and `aria-valuetext` in time ("0:12 of 0:38"); the phone mockup gives "0:12 / 0:38". |
| Loading | `aria-busy="true"` + `aria-disabled="true"`, name "Loading sample: …", spinner (static under reduced motion), presses ignored. |
| Error | Button stays available as "Try again: …", connected with `aria-describedby` to a `.field-msg.is-error` that has `role="alert"`. |
| Unavailable | Native `disabled`, name ends "(coming soon)", visible text "Sample coming soon". |

The phone mockup (`.np`) is the app's interface at 0.8 scale with the working spoken preview; its skip buttons have a 44px hit area. In the showcase only the first sample row is production; the second is an interactive simulation without sound, loading and error are fixed states.

### 14.7 Accordions and tables

Accordions are native `details`/`summary` (keyboard and expanded state from the browser). FAQ: 20px question, 14px mono number, plus icon that turns into a cross, dashed divider, answer indented to the question. Filter groups: compact 16px summary with chevron. Tables: header row in 11–12px mono labels on paper; 12–20px cell padding; 1–1.5px `--line` dividers; first column left-aligned, values centred in comparison tables. On phones each row becomes a card and every value keeps its label (`data-l`).

### 14.8 Icons

| Kind | Size | Notes |
|---|---|---|
| Functional (inside buttons, links) | 18px (buttons), 20–24px (search, audio skip) | `currentColor`, 2–2.4px stroke, `aria-hidden` |
| Feature stamps (`.stico`) | 64px default; 72px steps; 76px "what's included" | decorative, `aria-hidden`, colour per stamp, tilt via `--tilt` |
| Illustrations | per component | stamps, postmarks, the walk, the departure board |

Facts (duration, distance, stops, languages, companion) are written as label + value everywhere; they do not use icons, so the same fact never has two representations.

### 14.9 When to make a new variant

Use the standard component unless the content type is genuinely different (a stamp for a collectible, a ticket for a story, a table for a comparison). A new variant needs: a purpose different from every existing one, the shared tokens, the states above, a showcase entry and a line in this section.

## 15. Component showcase

| | |
|---|---|
| URL | `/design-system/` (GitHub Pages preview: `/HermitGuide-website/design-system/`) |
| Built by | `tools/build_showcase.py`, run by `npm run build` after the site is built: it copies the real markup of the built pages, so it always shows the current production components with the production stylesheet |
| Visibility | Not linked from the site, not in the sitemap, `noindex, nofollow` meta tag and an `X-Robots-Tag: noindex` header on Cloudflare. Noindex is not access control: never put private data there. |
| Demo data | Labelled "Demo data", exists only on that page; it is never added to the catalogue, the search index or a sitemap |
| Showcase styles | Only `.ds-*` layout classes in the page's own `<style>`; they never target a component class |
| Interactions | Filter options, accordions, the loading button and the audio simulation work; `states.js` is the production file. Forms never submit. |

**Stress test section** (`#stress`): catalogue stamp cards with 10, 50 and 100+ character titles, short and long German descriptions, five narration languages, 4 to 21 stops, 45 min to 4 h 45, standard and discounted prices in €, CHF, £ and ¥, available and coming soon, and with no description, image, price or metadata; tour cards with long titles, long CTAs, all facts and none; destination cards with short, long, accented and Greek names, long country names, 1 to 48 tours and no image; story cards with short and long titles, long destination tags, no tag; a long FAQ, long filter labels with two selected options and four-digit counts, a long validation message and long metadata values. Checked automatically for overlap, clipping, truncation, empty separators, pill wrapping, image height and footer alignment per row (`tools/design-system/task02/t021_checks.py`).

**Navigation sections** (`#navigation`, `#footer`, Task 04): header states, the mobile menu shown open and static, breadcrumbs (tour with destination link, destination, static, German, long title), the three language switchers and both footer variants. They are built only when the pages use the shared navigation renderers (now: `/preview/design-system/`).

**Reviewing a change:** build the site, open `/design-system/`, check the component in every state and in the stress grid, then run the checks in `tools/design-system/`.

## 16. Global navigation, header and footer (Task 04)

One implementation per component (Task 04, promoted in Task 04.1): never edit navigation markup in a template or a generated file.

### 16.1 Where things live

| Concern | Authoritative location |
|---|---|
| Items, order, footer groups, social links, featured items | `content/navigation.json` |
| Labels (EN/DE) | `content/ui.json`, keys `nav.*`, `footer.*`, `page.*` |
| Page names in breadcrumbs | `content/pages.json` → `label` (a `ui.json` key) per static page; tour and destination names from their records |
| Page context (current page, section) | page registry (`kind`, `name`) — computed, never listed by hand |
| Markup | `tools/content/render.py` → `header()`, `crumbs()`, `footer()`, `lang_sw()` (directives `[[hg:header]]`, `[[hg:crumbs]]`, `[[hg:footer]]`) |
| Menu behaviour | `render.py` → `js_nav()` (directive `[[hg:js:nav]]`; templates call `HG_NAV.init(this)` and `...HG_NAV.vals(this)`) |
| Website languages (order, default, names, codes, URL prefixes) | `content/locales.json` — read by the renderer, the build, the preview and the Pages tools |
| Language links (per page) | `tools/build.py` → `lang_switch()`; query and anchor kept by `js/nav.js` |
| Breadcrumb metadata | `tools/build.py` → `BreadcrumbList` JSON-LD from the rendered trail |
| Style | `css/site.css`, block “Task 04 · Global navigation” (header and menu rules stay with their components above it) |

### 16.2 Information architecture

| | EN | DE | URL |
|---|---|---|---|
| Logo | Hermit Guide, home | Hermit Guide, Startseite | `/` · `/de/` |
| 1 | Tours | Touren | `/tours/` |
| 2 | Destinations | Reiseziele | `/cities/` (URL kept) |
| 3 | How it works | So funktioniert’s | `/how-it-works/` |
| 4 | Stories | Geschichten | `/stories/` |
| 5 | Help | Hilfe | `/help/` |
| CTA | Get the app | App herunterladen | `/get-app/` |

No per-destination items, no mega-menu, no destination as a top-level item: destinations are reached from Destinations, tours from Tours. The menu is the same five items for 1 or 100 destinations.

### 16.3 Desktop header (≥981px)

| Rule | Value |
|---|---|
| Height | 68px row + 1px rule = 69px (`--hdr-h`); sticky, `z-index:30`, paper at 92% with 8px blur |
| Width | same `.wrap` as the page content (max 1280px, 32px gutter): logo and CTA align with the content edges |
| Order | logo · nav (centred, takes the free space) · language switch · CTA |
| Nav type | mono, uppercase, 13px, 1px tracking (981–1180px: 12.5px, 0.5px, 8px padding so long German labels fit), 48px tall targets, no wrapping |
| Current page | navy text, 7% navy tint, 3px red rule at the bottom, `aria-current="page"` |
| Section (tour, destination pages) | navy text and a 2px navy rule, **no** `aria-current` (class `is-section`) |
| Hover | navy text and tint (no rule) — distinct from current |
| Focus | 3px focus outline (`--color-focus`) with 2px offset, on every header control |
| Anchors and focus | `html{scroll-padding-top: var(--hdr-h) + 16px}`: anchor targets and focused elements stop below the header; per-section `scroll-margin` values were removed. Header controls carry the opposite `scroll-margin-top`, so focusing them (always visible) never scrolls the page |
| Skip link | first focus stop, “Skip to content” → `#top`; `main` has `tabindex="-1"`, so focus moves into the content (no ring on `main`) |

### 16.4 Mobile and tablet menu (≤980px)

Disclosure pattern: a `button` with `aria-expanded` and `aria-controls="mnav"` opens a `nav` (“Menu”) below the header. Airmail stripe and postmark kept.

| Behaviour | Rule |
|---|---|
| Content | 5 numbered items, Get the app, language switch (full names), social links; logo (home) and the Close button stay visible |
| Current page | red title and a “You are here” postmark tag in place of the arrow, `aria-current="page"`; section of a tour/destination page: red underline |
| Open | focus to the first item (`preventScroll`: the sticky header must not scroll the page); skip link, `main` and footer `inert` through the template binding `inert="{{menuOpen}}"` (vanilla attributes would be reverted by the morphing renderer); page scroll locked on the root only (`html.menu-open{overflow:hidden}` — a hidden `body` would become the scroller and unstick the header) |
| Close | Close button, Escape (focus back to the menu button, scroll position kept), choosing any link (incl. the current page and a language), widening to ≥981px, `pageshow` from the back/forward cache |
| Semantics | disclosure, not a dialog: the header (logo, Close) stays operable and visible above the panel; everything else is inert, so Tab and Shift+Tab move only through the header and the menu |
| Scrolling | the panel scrolls on its own (`overflow-y:auto`, `overscroll-behavior:contain`); safe-area padding at the bottom |
| Short landscape (≤520px tall) | tighter rows (52px), postmark hidden — brand exception: the only height query besides the homepage hero |
| Alignment | menu content starts at the page gutter, like the logo (32px tablet, 16px phone) |
| Motion | 220ms slide-in; none with reduced motion |

### 16.5 Active states

Derived, never listed by hand: a static page is current on the item whose `page` is the page; tour and destination pages belong to the item whose `kinds` include their kind (`tour` → Tours, `destination` → Destinations, `story` → Stories once story pages exist). `aria-current="page"` appears only on links to the page itself (header, menu, footer, breadcrumb end); ancestors get the visual `is-section` state only.

### 16.6 Language switcher

| | Header | Menu | Footer |
|---|---|---|---|
| Text | EN · DE (accessible names “English”, “Deutsch”) | English · Deutsch | English · Deutsch |
| Current | filled navy pill, `aria-current="true"` | same | filled paper pill |
| Group name | “Language” / “Sprache” | same | same |

No flags. Each link goes to the corresponding localized page (`lang`, `hreflang`); `js/nav.js` adds the current query (e.g. `?font=one`) and anchor when the link is used; if the localized page has no element for that anchor, the anchor is dropped on arrival (top of the page, clean address). **Fallback:** without JavaScript the plain localized page; on the 404 page, each language’s home. Hit areas are at least 44px tall (`::after`, centred, never wider than the link) while the pills keep their visual size (38–42px). **Adding a language:** `content/locales.json` only (id in `order`, name, native name, code, prefix) plus its texts (CONTENT.md §15); no change to the renderer or the build — tested with a hypothetical third locale (`test_locales.py`).

### 16.7 Breadcrumbs

| Page | Trail |
|---|---|
| Tour | Home → Tours → tour title, plus a contextual link “Explore {destination}” to the tour’s destination page (if it has one) |
| Destination | Home → Destinations → destination name |
| Story (when story pages exist) | Home → Stories → story title (the Stories item has `kinds: ["story"]`) |
| Static page | Home → page label (`pages.json`) |
| Home, Help | none (top level) |

`nav` (“Breadcrumb”) with an ordered list; separators are CSS (`content:"/" / ""`, not announced); the last item is text with `aria-current="page"`; long titles wrap (`overflow-wrap:anywhere`). The same trail becomes `BreadcrumbList` JSON-LD in the page head.

### 16.8 Footer

| Part | Content |
|---|---|
| Brand column | logo + name (home link), tagline “Follow your curiosity.”, description (no city branding), download block, Follow us |
| Download block | QR code + store badges, **only on pages without the get-app band** (decided by the renderer from the template), hidden QR ≤720px |
| Explore | All tours, Destinations, Stories (+ featured tours from `footer.featured` if configured: 0/1/many) |
| The experience | How it works, Get the app |
| Hermit Guide | About us, Partners, Press |
| Support | Help centre, Contact, language switcher |
| Legal row | © line · Imprint, Privacy, Terms, Cookies |

Layout: brand column + 4 groups (≥1181px); groups below the brand column (≤1180px); 2 groups per row ≤720px, Support full width ≤560px. Group headings: mono 13px mustard on navy (7.3:1). Links: 16px bold, 44px targets. Collapsible groups were not added: at 320px the footer is fully readable without them, and hiding links behind toggles would cost a tap for every link.

### 16.9 Accessibility checks (not a compliance claim)

Checked by `tools/content/tests/test_navigation.py` (content level) and the Task 04 browser QA (report): one `aria-current="page"` per link set, keyboard order, Escape and focus return, inert background, scroll lock, focus never hidden under the sticky header, targets ≥24px (navigation links ≥44px), contrast of navigation text, reduced motion, 200% zoom (CSS 720 and 640px wide).

## 17. Homepage (Task 05)

Tasks 05 and 05.1. The homepage explains the product before it sells it, and stays destination-independent: tours, destinations and stories come from records and placements, never from homepage copy.

### 17.1 Section order

| # | Section | Purpose | Source |
|---|---|---|---|
| 1 | Hero | what it is, how it feels, find a tour, two actions | template + `de.json`; search index; phone demo (`demo` placement) |
| 2 | Departure board | destinations at a glance (secondary discovery) | `[[hg:board]]`, destination records + `board.live` |
| 3 | Featured tours | a curated selection, not a catalogue | `home.featured` (tours on sale only, max `homepage.featured_max`) |
| 4 | Stories between the stops | the editorial core: why the walk between sights matters | `home.stories` |
| 5 | Walk with the Hermit | what a walker can shape; conditional on the tour | template; animation unchanged (Task 06) |
| 6 | Comparison | qualified differences from group and audio tours | template (`cmpt cmpt-text`) |
| 7 | Explore by interest | only with ≥ `homepage.interest.min_themes` themes on sale | `[[hg:if:themes]]`, theme records |
| 8 | FAQ | seven first-visit questions | `home.faq` |
| 9 | Final section | next steps: Explore tours · Get the app | template |

### 17.2 Hero

| Element | EN | DE | Style |
|---|---|---|---|
| Category label | Self-guided GPS audio walking tours | Selbstgeführte GPS-Audio-Spaziergänge | `.mono` (one line on a 360px phone in both languages) |
| Brand headline (h1) | Follow your curiosity. | Folge deiner Neugier. | `.d1` |
| Supporting headline | Discover cities through stories, at your own pace. | Entdecke Städte durch ihre Geschichten, in deinem eigenen Tempo. | `.hero-sub` 22–30px bold navy (21px ≤720px) |
| Lead | Put on your headphones, follow the stories on your phone and explore on your own terms. From famous landmarks to the little things most visitors walk past. | Kopfhörer auf, den Geschichten auf deinem Handy folgen und die Stadt auf deine Art erkunden. Von den großen Sehenswürdigkeiten bis zu den kleinen Dingen, an denen die meisten vorbeigehen. | `.lead` |
| Search | placeholder “Where would you like to explore?” | „Wo möchtest du losgehen?“ | approved `.tsearch` + `.hero-search` (max 540px) |
| Actions | Explore tours (primary) · Try the audio demo (secondary) | Touren entdecken · Audio-Demo ausprobieren | `.btn-red`, `.btn-line`; full width ≤560px |
| Demo note | The demo uses your device’s voice, not the recorded narration. | Die Demo nutzt die Stimme deines Geräts, nicht die aufgenommene Erzählung. | `.hero-note` 14px muted, `aria-describedby` of the demo button |
| Benefits | GPS-triggered stories · Your own pace · Stories between the stops | Geschichten per GPS · Dein eigenes Tempo · Geschichten zwischen den Stationen | `.hero-bens` mono labels with a red dot |

Rules: no fixed viewport height; headline, search and the primary action fit the first screen from 360×640 up in both languages; the phone follows the text on narrow screens. **Try the audio demo** starts the existing phone demo (stop 1 of the demo tour, device voice) only when pressed, once (a press while it plays does not restart it), brings the phone into view and moves focus to its pause control; the phone's play button stops it. Without speech synthesis, or when the voice fails, the caption says the browser cannot read the demo aloud and a **How it works** link appears in the phone. Get the app stays in the header only.

**Phone Q&A line** (`demo_qa`, `demo_qa_maybe`): Q&A confirmed and available → “In the app, you can ask about this stop.”; provisional-available or unknown → “On supported tours, you can ask your guide about what you discover.” (Home only); not available (confirmed or provisional) → no line. How and tour pages show only the confirmed line.

Search: one component for Home and Tours (`[[hg:search]]` markup, `[[hg:js:search]]` → `HG_SEARCH.vals(this)` behaviour, labels `search.*` in ui.json). Results open on click and Enter, Tab and Shift+Tab move through the open results, Escape and a click outside close them; an empty search shows the existing message, plus “Browse all tours” on Home (`all=yes`).

### 17.3 Claims

Walk steps: the benefit first (“Share the walk, not your headphones”, “Make the walk your own”, “Something catch your eye?”, “Curious about something?”), the availability second in a smaller line (`.walk-av`: “Available on tours with companion listening.”, “Optional detours on supported tours.” …).

Copy that applies to every tour describes the experience (self-guided, GPS-started stories, stories between the stops, own pace). Anything a tour may or may not offer is conditional: companion phones, several lengths, detours, questions, free preview, offline (“on tours that …”, “where a tour offers …”, “each tour page shows …”). No tour-specific numbers (durations, phones, stops) outside tour cards.

### 17.4 Featured tours and interests

One tour on sale → the editorial card (`.feat-tour`); two or more → the standard tour cards in `.tour-grid`; none → `.feat-empty` note and the catalogue link. Coming-soon and paused tours never appear here. Explore by interest lists, per theme, the number of tours on sale and up to `tours_per_theme` tour links; links to a filtered catalogue wait for Task 07 (the catalogue has no URL filters yet).

### 17.5 Comparison

Text in every cell (`.cmpt-text .cv`; Hermit Guide column navy bold, others muted), no yes/no marks, one row per distinction: When you start · Your pace · How the stories start · Between the landmarks · Story length · Detours · Questions · Listening together, with qualified values (“Usually …”, “Typically fixed”, “Depends on the provider/guide”, “On supported tours”). ≤560px: one stacked block per criterion, column name before each value, compact padding (no clipped table). Note below: formats vary.

## 18. Interactive experiences (Tasks 06 and 06.1)

### 18.1 The Hermit walk

| Item | Specification |
|---|---|
| Illustration | `tools/hermit_street_art.py` → `components/hermit-walk/hermit-walk.svg` (3400×600, ~118 KB, served as `/assets/img/hermit-walk.svg`). A side-view old-town street, city-independent: row houses, a clock tower, a café, a park with a bandstand behind a hedge and a garden gate, a domed building at the end. Same palette, outline (`.l`), and the same articulated Hermit and companion as before (`tools/hermit_figures.py`, shared with the town illustration). No prices, durations, seat counts or city names in the art; the only texts are 01–04, SHORT / BALANCED / FULL (translated from the page's `.walk-l` labels) and “?”. |
| Journey | One street, left to right. 01: the companion waits by the fountain, waves while he walks up, and walks beside him; a card shows two phones playing one story. 02: they stop at the café (`data-hold` .5: the first half of the step is a stop, coffee cup in hand); a card shows pause and three narration lengths, Balanced selected. 03: at the garden gate a detour sign appears, the planned line runs straight on and stays faint (the road not taken); they loop through the park past the bandstand (walkers a little smaller up the path, `data-persp`). 04: at the domed building the Hermit looks up and points; a “?” then an answer card (waveform and lines, no words). |
| Scroll mapping | Native scrolling only (no wheel/touch listeners, no `scrollTo`, no snapping). Step n runs from checkpoint n to n+1 (`.hw-cp[data-at]`), the last step to the end of the route. Desktop: a step starts when its top third reaches the middle of the window. Phones: when the step comes into view under the pinned art (the reading line never below 85% of the window). The last scene completes within the step's own reading room (desktop 38% of the window, 22% on short screens; phones max(130px, 17%)) and then holds, so the question and answer are on screen while step 4 is read. Story cards last for their whole stage: the listening-along card from the start of step 1 to the café, the detour sign from the gate until the street, the question through step 4. Forward and backward scrolling are symmetric; the scene always settles on the scroll position. |
| Desktop ≥981 | Steps left, art pinned right (`top:93px`, `calc(100svh - 117px)`, 440–800px). Steps `min-height:50svh`, list `padding-bottom:24svh`. The street fills the stage height less up to 100 art px of empty sky (`data-sky`), so the walkers are ~16% of the stage height (129px at 1440×900); the camera follows the Hermit with a small look-ahead (composited `translate3d`). Walkers are drawn at 1.22 (Hermit) and 1.16 (companion). |
| Phones and tablets ≤980 | The art is a compact band pinned under the header (`clamp(200px, 34svh, 300px)`, full bleed); steps have no minimum height, the number sits beside the title (stacked under 360px). Zoom at least 0.76 (phones) / 0.9 (tablets): walkers ~63px on a phone, ~74px on a tablet. |
| Short landscape (≤980 wide, ≤560 tall) | Two columns again: steps left, art pinned right at the window height (no pinned band over the text). |
| Progress line | `.walk-prog` inside the stage, `aria-hidden`: a route with checkpoints 01–04 and an end marker; the walked part in red (`--p`), the active checkpoint filled red, done ones outlined red. Decorative, not a control; the steps themselves are the ordered list (`aria-current="step"` on the active one). |
| Reduced motion | No walk cycle, no camera glide, no pops animating: each step shows its moment as a still (`.hw-cp[data-still]`), cut from one to the next. Switching the preference while the page is open is followed. |
| No JavaScript | The four steps are normal content at full opacity; the `<img>` shows the start of the street (`object-position:4% 50%`); no progress line. |
| Performance rules | Layout is read only on load, resize, when the section or page changes size (`ResizeObserver`) and when the section enters the view; each frame reads `scrollY` only. Frames run only while something moves; a settled scene requests none. Out of view: no frames and no scroll work. No passers-by, no looping water; headphone waves pulse only while walking. The page runtime's re-render is followed by a `MutationObserver` that restores the step states. |

### 18.2 Departure board (v2)

| Item | Specification |
|---|---|
| Content | `board.live` placements (available destinations with a page), stacked in `.depb-lives`: up to `live_max` (4) from 721px, `live_max_mobile` (2) on phones (`.depb-wide` hides the rest). **All destinations** (`.depb-all`, count of every available destination, to the city list) whenever an available destination is not shown at that width (`.depb-all-phone` when only phones hide some). Upcoming destinations: one “coming soon” link to the city list, at most `soon_max` (6) names then “+N more” (the link label names them all). No destinations at all → no board section (`[[hg:if:board]]`). An upcoming destination is never shown as live. |
| Names | Tiles per word; names wrap between words and after hyphens. Names longer than `long_name` (16) characters are one line of board type (`.depb-name-txt`, sans bold, tracked capitals, wraps after hyphens) instead of tiles, never five rows of flaps; the full name is always shown. Accented capitals (È, Ü, Ó). The link carries the accessible name (“Vienna: explore now…”); the visual row is `aria-hidden`. |
| Motion | Each tile turns through three letters once, when a quarter of the board is in view (`html.depb-go`, IntersectionObserver), 80 ms per flap, 45 ms stagger per letter (capped at 14): settled within ~1.2 s. Nothing loops. The final name is what is shown before the flip, without JS and with reduced motion. Links work from the first moment. |
| Rotation | None. A larger catalogue is curated through `board.live` and the cap; the fixture catalogue demonstrates four live destinations, a 49-character accented name and three upcoming cities. |

### 18.3 Phone demo

One player for Home, How it works and tour pages (`components/demo-player/demo-player.js`, `HG_DEMO`). Starts only on a press; one voice at a time (starting a demo stops any other, a playing `<audio>`/`<video>` pauses it); leaving the page or switching language stops the voice (`pagehide`); previous/next jump while playing and only move the place while paused; pause returns to the start of the sentence (the device voice cannot reliably resume mid-sentence) and says so: the button reads “Continue from the start of sentence n” and the status line “Demo paused. Play continues from the start of this sentence.”; under the bar “Sentence n of N” and “Device voice” instead of an estimated clock; a missing or failing voice ends with a message (and How it works where that is another page). The phone is a named group (“Audio demo”), the status bar is hidden from screen readers, the caption is no longer a live region (screen readers would read each sentence over the device voice); a polite status line announces playing, paused, finished and failure. Controls: 41/64/41px on desktop, 38/59/38px at 390px plus a 4px invisible margin each (≥44px targets).

## 19. Catalogue (Tasks 07 and 07.1)

### 19.1 Order on the page

| # | Part | Notes |
|---|---|---|
| 1 | Title, lead, search | search keeps its Task 05.1 look; now a form |
| 2 | Theme shortcuts | the theme filter as pill links with counts; only with 2+ themes; selected = navy |
| 3 | Toolbar | “All tours”, result summary (`role=status`), Filters button (below 981px), Sort |
| 4 | Chips, notices | chip per value (family label + value + ×), Clear all; invalid-link and conflict notices with actions |
| 5 | Results | Available now → Temporarily unavailable → Coming soon, each with a mono heading and count |
| 6 | Show more, empty states | one button per section (available 12, temporarily unavailable 6, coming soon 6 per step); empty states say what happened and offer only real actions |

The Featured block is gone from Tours (it pushed results ~1,300px down); featured tours stay on Home.

### 19.2 Filter panel

Desktop (≥981px): a 232px column beside the results, under its heading a line saying that several choices in one group show tours matching any of them; options are named with their count (“History, 11 tours”); groups are buttons with `aria-expanded` (state kept across renders; the first five open, any group with a selection open). Options are `role=checkbox` buttons with count; 0-result options are `aria-disabled` (#7A7262, 5.2:1). Changes apply at once. Price: with several currencies a radio group (All currencies, EUR, CHF, …) above the options; the chosen currency's ranges follow.
Below 981px: “Filters (n)” opens a full-screen sheet (`role=dialog`, `aria-modal`), heading focused, everything else `inert`, page scroll locked, safe-area padding, header and footer sticky (static header in short landscape). The sheet edits a pending copy; “Show N tours” applies it (one history entry), Cancel, × and Escape discard it; focus returns to the Filters button. Widening past 980px closes it without applying; a page restored by Back never stays locked. Choices that give no results stay visible (“No tours match” on the button) and can be cleared.

### 19.3 Catalogue stamp card

Image (2:1; 5:2 on phones) · destination · themes · title (wraps, never truncated) · summary · duration range · stops · “Audio: <languages>” · free preview (red) · matching modes while a duration filter is on (“Fits: Short 1 h 30 · Balanced 2 h”) · price + “View tour →”. The whole stamp is one link; no nested controls. Coming soon: no link, no price, badge + “Coming soon”. Temporarily unavailable: badge, price for reference, status instead of the action.
Grid: 3 columns ≥1181px, 2 at 621–1180px, 1 below.

### 19.4 Targets and text

Chips, shortcuts, group toggles, Show more and notice buttons ≥44px tall, filter options 40px on desktop and 44px below 981px; no text below 13px in cards, counts or options; tested 320–2560px, 844×390, EN/DE, default and `?font=one`.

## 20. Destinations (Tasks 08 and 08.1)

### 20.1 Directory

Hero: “Where will you walk?”, destination-independent lead, destination search (the search field component; a clear button replaces the search icon while there is a term). Then “All destinations” with a live count (`role=status`), “Clear search and filters” while a term or choice is active, and the availability choices when useful (pill buttons with `aria-pressed`, 44px). Cards in a 4-column grid (3 ≤1180px, 2 ≤860px, 1 ≤480px), under mono country headings with counts when grouping applies (empty groups hidden). No departure board. Empty results name the cause (search, availability, or both) and offer “Show all destinations” / “Browse all tours”.

### 20.2 Destination card states

| State | Artwork badge | Lines | Action |
|---|---|---|---|
| available | — | “N tours available” (bold), upcoming / unavailable lines (muted) | Explore X → |
| soon | Coming soon | “N tours coming soon” | Explore X → (page) |
| paused | Temporarily unavailable | “N tours temporarily unavailable” | Explore X → |
| editorial | — | “No tours yet” | Explore X → |
| announced | Coming soon | — | none (not a link) |

Names wrap and are never truncated. Artwork 5:4 (5:2 on phones).

### 20.3 Generic artwork fallback

`media/fallback/destination.svg`: the illustration frame (120×100) with sun, postmark waves, two hills in the brand green and navy, a dashed footpath and a red flag; no landmark, no text, decorative (`aria-hidden`). Used automatically wherever destination art is absent or in preparation; no page-specific CSS.

### 20.4 Destination page

Hero: title, red mono status line, one primary action (Explore tours → local tours) and an optional outline action (Discover X → local information or stories). Tours in X: availability groups with mono headings and counts; a footer with “Browse all tours in X” and, where configured, a text link to one tour's route and practical information. Then explore by interest (theme pills with counts), stories, local information, plan your visit (destination-wide only), FAQ, related destinations (destination cards, up to 3), a centred final action. Sections without content are not rendered.

### 20.5 Checks

320–2560px, 844×390 and the breakpoint boundaries (480/481, 620/621, 720/721, 860/861, 980/981, 1180/1181), EN/DE, default and `?font=one`: no overflow, actions and choices ≥44px, no text below 13px, contrast ≥4.5:1 on all sampled text (Chromium only).

## 21. Tour page (Tasks 09 and 09.1)

One template (`tour.dc.html`) and one set of components for every tour; the parts are rendered by `tools/content/tour_page.py` from the tour record. Sections without true content are not rendered. No page-specific CSS.

### 21.1 Order

| # | Section | Shown when |
|---|---|---|
| 1 | Breadcrumb + destination link | always |
| 2 | Hero + purchase ticket | always |
| 3 | Highlights | the record has `highlights` |
| 4 | Listen (`#listen`) | a recorded sample or device-voice demo exists |
| 5–7 | The route (`#route`): route facts, modes, map, itinerary | the route is known (or declared by `route.summary`) |
| 8 | Optional routes (`#detours`) | confirmed detours or alternative ways |
| 9 | Included features (`#included`) | a configured feature no other section states (offline, GPS, Q&A…) |
| 10 | Practical (`#practical`) | the route is known |
| 11 | Tour FAQ (`#faq`) | a purchase question no other section answers, or an authored question |
| 12 | Related tours (`#related`) | at least one suitable tour |
| 13 | Final action (`#next-step`) | always |

Deviation from the brief's order: modes (5) are inside the route section, next to the map, because both describe the walk; a separate section repeated the hero's time range.

Each section has one job (09.1): hero facts = at a glance (time, stops, distance, languages); ticket = price, what one purchase covers, preview, action; route = shape of the walk, modes, itinerary (no repeated distance or stop count); features = app capabilities no other section states; practical = getting there and conditions; FAQ = remaining purchase uncertainties; final = the action again.

### 21.2 Tour hero

Two columns ≥981px (copy 1.12fr, ticket .88fr), one column below. Copy: breadcrumb, red mono kicker (theme, or `City · theme` when the destination has no page), H1 (`.d1`, wraps, hyphenates), optional subtitle (22/30 bold navy-3), description (`.lead`, max 600px), facts (`.tc-facts`, 4 columns; 2 ≤720px): Estimated time, Stops, Distance, Narration. Side: the tour stamp tilted 4°, overlapping the ticket's top edge (184px; 168px ≤980px; hidden ≤720px).

### 21.3 Purchase ticket

The `.wavy` ticket (perforated edges) on `--card`. Mono kicker, price (44px heavy; 38px ≤720px), terms with teal ticks, actions full width. On phones the actions come before the terms so the primary action sits near the first screen.

| Tour state | Kicker | Price line | Terms | Actions |
|---|---|---|---|---|
| on sale, preview n | Price for the whole tour | price (+ struck reference only if `display` allows) | phones; "first n stops are free; you pay only to continue" | Try n stops free in the app (red) · Listen to a sample / See the route |
| on sale, no preview | same | price | phones | Get the app · secondary |
| free tour | Free tour | Free | The whole tour is free. | Get the app · secondary |
| temporarily unavailable | Temporarily unavailable | price muted (`.is-off`) + state line | — | See tours in X (outline) |
| price not announced | Price | Not announced yet | — | secondary only |

The red action always opens the get-app page with `?tour=<website slug>`; the label says "in the app" because nothing plays on the website.

### 21.4 Phone conversion bar

≤980px only. Same price and action as the ticket (rendered by the same functions). Fixed to the bottom, cream-2 with a top rule, `env(safe-area-inset-bottom)` padding, price (22px heavy) + one line (13px, hidden ≤380px) + one red button. Appears only after the purchase ticket has scrolled above the viewport; hidden again before the final action, over the footer and while the menu is open. Hidden = `visibility:hidden` + `inert` + `aria-hidden`; if one of its controls had focus, focus moves to the visible action (final or ticket). `scroll-padding-bottom:96px` while shown, so focused content is never under it. Slide 300ms; none with reduced motion. Not rendered for tours that cannot be bought. A desktop sticky panel was considered and not used: the route, itinerary and optional-route grids need the full width, and a sticky side column would leave a tall empty column beside them.

### 21.5 Listen

Two columns (copy | phone 380px) ≥981px. Heading, mustard pill and lead follow the media kind:

| Kind | Heading | Pill | Lead |
|---|---|---|---|
| device voice (demo sentences) | How the audio tour works | Device-voice demonstration · not the finished narration | An illustration of how the audio tour works, using your device's voice. This is not the finished narration. |
| recorded (from this tour) | Hear a sample | Recorded narration from this tour | A recorded excerpt of this tour's narration. |
| representative | Hear a sample | Representative recording, not from this tour | …It is not from this tour. |
| test (fixtures only) | Audio player test | Technical test audio · not narration | A technical test file… not narration and not part of any tour. |
 Recorded samples use `.tp-player`: 52px red play/pause (label says the next action), title, `.np-bar` progressbar with time text (`0:12 / 0:38`; elapsed only when neither the record nor the file gives a length), polite status line, transcript (`details`) only when the record has one. The note under it says where the real free preview is (in the app).

### 21.6 Modes

`.tp-modes` table on `--card`: Mode (name + optional description), Estimated time (if per-mode), Narration length (if any measured). Notes: "Estimates for the whole walk…" / "Estimated time for the whole experience: …", and "Narration length is measured audio, not walking time." ≤560px rows become cards with mono labels. Not shown for a single mode without description or measured length.

### 21.7 Route overview and map

Heading from story positions: "N stops, with a walking story between each" / "A story between most of them" (more than half the gaps) / "with walking stories along the way" / "N stops."; "Explore the route" when placement is unknown (declared recordings only) or the list is incomplete. Route facts as pills (`.tp-meta`), never repeating the hero distance or the heading count: route type, brief stops (included / not counted), walking stories or recordings ("25 walking-story recordings, heard at 27 points on the route"), optional stops, detours, possible stops in total (only when declared). Map only from coordinates of every numbered stop: inline SVG, positions to scale, no tiles. With `route.geometry`: solid navy core path, dashed red optional paths. Without: dotted connectors with the caption "The lines only join the stops in order; they are not the walking path." Numbered red markers; optional stops as hollow markers. Without coordinates: no map; the itinerary is the ordered overview.

### 21.8 Itinerary

| Entry | Treatment |
|---|---|
| core stop | `.rt-stop` card, mono number, name, Free tag on preview stops |
| flexible stop | same card, dashed navy-3 border, "Flexible" tag |
| brief (micro) stop, not counted | compact row, dot, unnumbered, "Brief stop" tag |
| brief stop counted (`micro_in_count`) | numbered card with lighter name and "Brief stop" tag |
| walking story | `.rt-story` (hand title on the dotted connector) + excerpt from the story record |
| detour / alternative leaves here | dashed red pointer link to its card |
| navigation | not shown |
| declared but unnamed stops | dashed box "N more stops on the core route; names not listed yet" |

>8 numbered stops (`site.tour_page.itinerary_compact_after`): the list opens as an **overview**: stops 1–3, a dashed summary row ("8 more stops and 8 walking stories"), the final stop, and "Show complete itinerary (12 stops)" (`aria-expanded`, `aria-controls`). Expanded: the whole list (two columns ≥981px), excerpts, brief stops, branch pointers; the button becomes "Show the short overview". One list in the DOM (no copies); the overview CSS applies only under `html.tp-js` (set by the script), so the baked page and visitors without JavaScript get the whole list and no button. The state survives Back (`history.state`); a URL or same-page link to `#stop-NN` / `#story-NN-NN` opens the list and scrolls to the entry. Route facts and start / finish stay visible in both states. Legend shows only the kinds present; the flexible-stop key is just "Flexible stop" (no claim about modes).

### 21.9 Optional routes

Cards (3 / 2 / 1 columns at >1180 / >720 / below): dashed red border (detour) or dashed navy-3 (alternative), kind pill, title, optional summary, extras pills (+distance, "about +n on foot": route time only), then mono-labelled rows: leaves after / rejoins at (or "Leaves and returns at"; "Not specified yet" when unknown), stops, stories ("also on the main route" for repeats). Lead: "Optional routes are not counted in the N stops."

### 21.10 Included features and practical information

Features use `.inc.tp-inc` (icon left 64px, text right; 3 columns ≥981px). Shown: configured features with a shown status whose requirement holds (Q&A only when confirmed and available), **except** those another section presents (stops and stories → route; pace → modes; detours → optional routes) and the phones / preview (ticket). Wording claims only what the feature establishes: "Listen offline: …the audio then plays without a data connection" (no map); "GPS-triggered stories: A stop's story starts when you reach the stop" (no start-anywhere). Practical uses `.know` in 2 columns (1 ≤560px): Start, Getting there, Finish, Tickets, Indoors or outdoors, Surface, Steps, Accessibility (always present; "We don't have verified accessibility information…" when unknown), Before you set off, Internet (authored only).

### 21.11 Proposed values (handoff demonstration only)

`.tp-prop`: small dashed mustard pill "Proposed" after the value, plus a page note at the top. Never rendered outside the handoff dataset.

## 22. Informational pages and stories (Tasks 10 and 10.1)

Status: promoted in Task 10.1 (rollback reference `ee3f7e8`).

| Page | Purpose | Main action | Structure |
|---|---|---|---|
| Stories `/stories/` | Discovery of public stories | Read the story · Listen to a sample · Discover the associated tour · Coming soon | Hero (story card only when a public story with an excerpt is placed), Directions vs story, why stories, all stories (place filter only with ≥2 places and ≥8 stories), FAQ |
| Story `/stories/{slug}/` | One approved editorial article | Tour anchor, destination, all stories | Crumbs, kicker (place · History/Legend/Mixed), title, lead, kind note, body (max 680px), side panel (where you hear it, sample), sources, related (same place, max 3), final actions |
| How it works | Customer journey and what depends on the tour | See all tours | Phone demo with the shared caption, six steps, “On every walk” (platform), “Depends on the tour” (per-tour list from the records), samples, four checks, FAQ |
| About | Purpose and philosophy | See all tours · How it works | Proposed directions as hero, two purpose boxes, four beliefs, link to tour pages for per-tour features |
| Help | Answers by nine topics | Topic jump links · Contact form | Two route cards, nine categories (general first), tour/city tags with links |
| Get the app | Install, generic or for one tour | Store (when linked) | Generic three steps or tour journey (name, languages, preview, back link, `font=one` kept); stores without URLs shown as not yet linked; QR opens the page on a phone |
| Partners | Hotels, hostels, apartments, tourism businesses | Inquiry form | Audiences, value, one rule, four steps, form |
| Press | Descriptions and assets | Logos and artwork | One-sentence and one-paragraph descriptions, fact sheet from records, downloadable assets that exist, palette, type, “not available yet” card |
| Contact | Route each question | Form | Four inquiry types, form unchanged (labels, validation), imprint link |

Components (CSS in `site.css`, “Task 10” block):
- **Story card** (`.stc`, stamp): city tag (mono, red-ink), title (Caveat 26/24px), optional excerpt, actions column. A play icon (`.stc-play`) is drawn only inside a listen control that has audio. Coming soon is a label, never a link.
- **Filter chips** (`.chip`, 44px, `aria-pressed`, live count `role="status"`): hidden without JavaScript (`html.st-js`), when every story is listed.
- **Story page side panel** (`.sp-side`): sticky from 981px, static below.
- **Per-tour feature card** (`.hw-feat`): status line names the tours that have it (navy with a teal dot), “Not confirmed…” (muted) or “Each tour page will show…”.
- **FAQ scope tag** (`.faq-scope`): mono label “About the tour / About” with a link.
- **Pending store badge** (`.sbadge.is-pending`, 45% opacity, not focusable) with a note.
- Shared phone caption (Home, How it works, tour page): “This demonstration uses your device's voice to illustrate the listening experience. It is not the finished narration.”

### 22.1 Task 10.1 refinements
- **Per-tour feature card** status line now follows the record state:

  | Record state | Status line | Marker |
  |---|---|---|
  | confirmed | “On <tours>” | filled teal dot |
  | provisional | “Planned for <tours> · not yet confirmed” | outlined teal dot, navy text |
  | unknown or proposed | “Not confirmed for the tours on sale today” | muted |

  “On every tour on sale today” only with two or more tours, all confirmed.
- **Stories index lead** counts only stories told on a tour you can walk today. Then: “N more come with upcoming tours” and “N more are not part of a tour you can walk today”. The card for a story told only on a coming-soon tour shows the label “Coming with an upcoming tour” and no link.
- **Vienna tip source line** (`.tip-src`): mono 12px, “Checked 5 December 2026 · Current opening hours (City of Vienna)”, used for changing practical details.
- **Press typefaces card**: no licence claim and no font files; points to Google Fonts and asks readers to check each licence.
- **Form status message** (`.cf-msg`) when no submission service exists: “This form is not connected yet, so nothing was sent. Please try again later.” There is never a success message.

## 23. Terminology and localization (Task 11)

This task is under review in `next/` (served at `/preview/`). It changes no layout, component or brand rule. The full editor guide is CONTENT.md §21; this section records the design-side rules.

### 23.1 Approved terminology (from `content/glossary.json`)

| Concept | English | German |
|---|---|---|
| Product category | self-guided GPS audio walking tour | selbstgeführter GPS-Audio-Spaziergang |
| Destination | destination | Reiseziel |
| Experience | tour | Tour |
| Main stop / brief stop | stop / brief stop | Station / kurzer Zwischenstopp |
| Walking story | walking story | Geschichte unterwegs |
| Estimated duration / listening time | estimated duration / listening time | voraussichtliche Dauer / Hördauer |
| Narration mode (Short · Balanced · Full) | narration mode | Erzählvariante (Kurz · Ausgewogen · Vollständig) |
| Optional detour | optional detour | optionaler Abstecher |
| Companion listening | listen together | gemeinsam hören |
| Conversational questions | Ask your guide | Frag deinen Guide |
| Free preview / audio sample / audio demo | free preview / audio sample / audio demo | kostenlose Vorschau / Hörprobe / Audio-Demo |
| Download | Get the app | App herunterladen |
| Availability | Available now · Coming soon · Temporarily unavailable · Not yet confirmed | Jetzt verfügbar · Demnächst verfügbar · Vorübergehend nicht verfügbar · Noch nicht bestätigt |

**Deviations from the starting table**
- **"Stadtspaziergang"** stays in German FAQ questions that mirror search phrasing.
- **Phone count:** the entitlement fact keeps "{n} phones included" / "{n} Handys inklusive", because it states the exact number.
- **"Cities" in navigation:** the navigation already said "Destinations"; the earlier "See all cities" links now match it.

**Action labels**
- Short, each naming its destination: Explore tours · Explore this tour · Browse all tours · Try the audio demo · Read the story · Get the app.
- A label changes only if its target or behaviour stays true.

### 23.2 Writing

- **English:** British spelling, conversational, no unsupported superlatives.
- **German:** Austrian standard, informal *du*, written as German. Use natural verbs and readable compounds ("Audio-Spaziergang", not "Audio-Stadtspaziergang"), and the right case after numbers.
- **Verification state:** a translation never changes a feature's verification state. English and German show the same "Planned for … · not yet confirmed" / "Geplant für … · noch nicht bestätigt" markers, and a test counts them.

### 23.3 Formats and longer text

- **Numbers and units** come from `locales.json`. A no-break space joins number and unit and keeps "1 h 30 min" / "1 Std. 30 Min." on one line. A range writes the unit once.
- **Longer German** must never clip or overlap. At ≤560 px, the mode table's repeated column label wraps instead of running into the mode name (`site.css`, Task 11 block). Browser QA checks 320–2560 px in EN and DE, with default and one-font.
- **Right-to-left** layout is not implemented or tested. It is a future requirement.

### 23.4 Runtime texts

Scripts carry no English literals and no two-form plural. Every page defines `HG_RT`:
- the page language and device-voice language;
- the locale's plural rule;
- `num()` for grouped counts;
- the `runtime.*` texts.

Components call `HG_RT.t(key, values)` and `HG_RT.pick(forms, n)`.
