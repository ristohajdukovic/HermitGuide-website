# Hermit Guide — Design System v2

**Status: review version.** Live on every URL with `?ds=2` (`?ds=1` goes back). When approved, `site-v2.css` replaces `site.css`, this file replaces `DESIGN.md`, and the canvas switches to the new stylesheet.

The site is a template for hundreds of tours, dozens of destinations and more languages. Every new page or component is built from the tokens and rules below; a value that is not a token needs a reason written next to it.

## 1. Files and structure

| File | Role |
|---|---|
| `src/css/site-v2.css` | The stylesheet. Generated, do not hand-edit until v2 is adopted (then it becomes the source). |
| `tools/design-system/build_v2.py` | Builds `site-v2.css` from the previous stylesheet: removes dead and shadowed CSS, consolidates breakpoints, applies tokens and the fixes below, orders the file by section without changing the cascade. |
| `tools/design-system/diff.py` | Computed-style diff of every element (and `::before`/`::after`) on every page, old vs new. The regression check for any CSS change. |
| `tools/design-system/qa.py` | Responsive QA at 320–2560px: elements outside the viewport (ignoring the page wrapper's clip), clipped text. |
| `tools/design-system/audit_render.py`, `probe.js`, `targets.py` | Rendered audit: headings, buttons, sections, gutters, labels, pills, contrast (WCAG 2.2), touch targets. |

Order inside `site-v2.css`:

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
| H3 large (featured card) | `.feat-tour .d3` | sans | `--fs-h3-lg` 36px (28px phone) | 800 | 1.17 | -.015em |
| Walk step title | `.walk-t` | sans | 34px (28px phone) — open item, see §12 | 800 | 40px / 34px | -.6px |
| H4 (small card title) | `h3` in cards | sans | `--fs-h4` 20px | 800 | 26px | 0 |
| Large body / lead | `.lead` | sans | `--fs-lead` (18–20px) | 400 | 1.5 | 0 |
| Body | base | sans | `--fs-body` 17px | 400 | 24px | 0 |
| Small body | captions, card text | sans | `--fs-body-sm` 15px | 400 | 22px | 0 |
| Caption | notes, form help | sans | `--fs-caption` 13px | 400–600 | 18px | 0 |
| Functional metadata | `.mono` | `--font-mono` | `--fs-label` 12px | 700 | 16px | `--ls-label` .08em, uppercase |
| Dense metadata | facts `dt`, table heads, badges | mono | `--fs-label-sm` 11px | 700 | 1.2 | .08em, uppercase |
| Navigation / group labels | `.nav a`, menu numbers, FAQ groups | mono | `--fs-label-lg` 13px | 700 | 1.2 | .08em, uppercase |
| Decorative handwriting | `.hand` (story titles on stamps) | `--font-hand` | per component (22–38px) | 600 | 1.15 | 0 |
| Buttons | `.btn` | sans | `--fs-button` 15px | 700 | 20px | 0 |
| Form controls | contact inputs 16px (prevents phone zoom); tours search 18px; sort select 15px | sans | — open item, see §12 | 400 | 22px | 0 |

Rules: headings use the `.d1`–`.d3` classes, never a new pixel size. Mono is for functional labels (status, metadata, navigation), never for sentences. The handwritten face is decoration on stamps and route stories only; its sizes are per component because Caveat runs small.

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
| Card padding | `--pad-card` 28px (24px on phones); tour cards 40px on desktop, contact card 22px on phones — open item, see §12 |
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

Previous one-off breakpoints (480, 640, 760, 860, 900, 1080) were folded into these tiers; 360 was replaced by an intrinsic `flex-wrap` on the footer download row. Prefer intrinsic layout (`flex-wrap`, `minmax()`, `auto-fit`) before adding a breakpoint.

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
| Same-selector blocks merged | 24 |
| `!important` removed | 5 |
| Label sizes / tracking unified | 17 |

## 12. Open items (kept as-is in v2, need a decision)

| Item | Now | Proposed |
|---|---|---|
| Walk step title | 34px / 28px | `--fs-h3-lg` 36 / 28 like the featured card |
| Tour card padding | 40px desktop | `--pad-card` 28px, or document 40px as the tour-card variant |
| Contact card padding (phone) | 22px | 24px |
| Tours search / sort select | 18px / 15px | 16px for both (form-control role) |
| Inline `style=""` in page markup | present on several pages | move into classes during the canvas update |
| Old demo script code (length picker, ask demo) | still in page scripts | remove during the canvas update |
