# Hermit Guide — Design System

**Status: default since Task 01.1** (December 2026). `src/css/site.css` is this design system; the canvas uses the same file. Rollback reference: commit `9dae67a` (`git show 9dae67a:src/css/site.css`) holds the previous stylesheet.

The site is a template for hundreds of tours, dozens of destinations and more languages. Every new page or component is built from the tokens and rules below; a value that is not a token needs a reason written next to it.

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
| `--pad-card` | `28px` |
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
| `--gutter-tablet` | `24px` |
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
| Compact control | sort select `.sorts`, 44px tall | sans | 15px (`--fs-button`) | 700 | normal | 0 |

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
| Card padding | `--pad-card` 28px, 24px on phones (`--space-lg`) |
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
| Controls (buttons, inputs, nav links, transcript) | `--radius-control` 14px | `--border` 1px |
| Cards (tour card, info cards, kit, team) | `--radius-card` 20px | 1px `--color-border` |
| Large containers (walk stage, hero media) | `--radius-lg` 24px | none |
| Pills, status badges, tags | `--radius-pill` | `--border-strong` 1.5px |
| Elevation | `--shadow` (resting), `--shadow-lift` (hover on clickable cards) | |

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

## 10. Building a new destination or tour page

1. Start from an existing template (`PM-City-Vienna`, `PM-Tour-Imperial-Vienna`); keep the section order and classes.
2. Sections: `section.sec` (+ `.band` or `.night`), content in `.wrap`, heading block `.sec-head` with `.mono` kicker, `h2.serif.d2`, `p.lead`.
3. Cards: `.tourcard`, `.lc` stamps, `.pmc` story cards — reuse, don't restyle. A new card type uses `--radius-card`, `--pad-card`, 1px `--color-border`, `--shadow`.
4. Labels: `.mono` (12px) for metadata, `.pill` for status. Copy rules (one phrase per fact) are in the content brief.
5. Breakpoints: only the tiers in §5.
6. No new colour values: pick a semantic token; if none fits, add a token here first.
7. Before merging: run `diff.py` (no unexpected differences), `qa.py` (no findings at 10 widths, both languages), `tools/test_site.py`.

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
| Sort menu | Kept: 15px (`--fs-button`), 44px tall | Compact control role. Note: iOS Safari zooms the page when a control under 16px gets focus |
| Story-card status pill | `white-space:nowrap`; the tag row wraps instead | At 12px "Coming soon" broke inside the pill at 320 and 760–980px |

No new tokens were added for these: each is either an existing token or a documented component variant.

## 13. Remaining complexity (kept on purpose)

**15 `!important` declarations**

| Rule | Why it is needed | Revisit in Task 02? |
|---|---|---|
| `a.stamp:hover`, `a.wavy:hover` transform | The cards carry their tilt as an inline `style="transform: rotate(…)"`; only `!important` beats it | Yes: move the tilt to a `--tilt` custom property, then drop both |
| `@media (prefers-reduced-motion)` `.pm *{transition:none}` | Must beat every component transition | No (standard pattern) |
| `@media (max-width:980px)` `.nav,.hdr-cta{display:none}` | Beats `.lang-sw` / `.btn` display rules of equal or higher specificity | Yes: scope the header layout so the order decides |
| `.soonb` background, colour | Overrides `.stamp-badge` (same specificity) on "Coming soon" stamps | Yes: `.stamp-badge.soonb` removes the need |
| `.cf-check` direction, gap; `.cf-check label` weight, colour | Beat the generic `.cf-f label` form rules | Yes: give the consent row its own block |
| `.lg-tbl … width:auto` (≤720px), `tr>*:last-child border-bottom:0` | Undo table column widths when the legal tables stack into cards | Maybe: depends on the table markup |
| `.cmpt tbody th/td` width, padding (≤560px) | Beat the comparison table's desktop cell rules | Yes, with the table component |

**100 rules placed later than their section** because an earlier rule with the same specificity styles the same element and moving them would change the result. Most are in the footer (14), story cards (11), filters (7), header, menu and language switch (22), and headings and containers that interact with container queries (13). They are correct as they are; Task 02 can fold them into their components when those components are touched.

**Inline styles** (Task 01.1 removed the redundant ones: 16× `min-height:48px` on the header button, 6 empty `style=""`, and the price note / tour-card text colours, now `.tiny` and `.tc-info>p`). What remains is intentional: stamp tilts, split-flap `--i` indices, the audio progress width, press-kit swatch colours, postmark positions, and the phone mockup's internal layout. The hero `max-width:540px` and a few flex wrappers are presentation that belongs in classes; they are left for Task 02's component work.
