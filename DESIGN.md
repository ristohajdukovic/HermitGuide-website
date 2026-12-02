# Hermit Guide — design system notes

The rules the site already follows, written down so new pages and the app stay consistent.
Source of truth for styles: `src/css/site.css` (tokens at the top of `.pm`).

## Layout

| Token | Value |
|---|---|
| Content width | `.wrap` max **1280px** (design frame 1440px) |
| Page gutters | 32px, 16px at ≤720px |
| Section spacing (`.sec`) | **112px** desktop · **88px** tablet (721–980px) · **72px** phone |
| Heading → content | 40px, 32px on phones |
| Card grids | 24px gap · open lists (steps, points) 32px |

### Page header archetypes

| Archetype | Used on | Header |
|---|---|---|
| Marketing | Home, City, Tour, How it works, Stories | Large hero with illustration or phone mockup |
| Catalogue / help | Tours, Cities, Help, About, Press, Partners, Contact, Get the app | Breadcrumb, kicker, H1, lead; 64px top, 72px bottom |
| Legal | Imprint, Privacy, Terms | Compact header, draft note, sticky table of contents; 24px into the body |

### Home first screen

On laptops and desktops (≥981px wide) header + hero + departure board fill exactly one screen (`100svh`); the phone mockup scales with screen height. On phones the hero is content-height: headline and button above the fold.

### Mobile menu

Button with icon **and** the word "Menu" (turns into ✕ "Close"). Opens a full-screen airmail sheet under the header: numbered links, Get the app, language switch, socials, postmark. Esc closes it, focus moves into the menu and back, the page behind is locked.

### Hermit Walk (homepage story section)

Navy `.night` section `#ask` after the tours: the four guide features (bring someone along, set your pace, take a detour, ask the city) beside a pinned isometric old-town illustration where the Hermit and a companion walk the route as you scroll. City-independent by design (no real landmarks); destination pages can get their own illustration from the same generator. Details: `src/components/hermit-walk/README.md`.

The tour card is clickable as a whole: the title link stretches over the card (`.tc-link::after`); the button stays on top. On the homepage it is the full-width featured card (`.feat-tour`).

Note: `.pm` uses `overflow-x:clip` (with `hidden` as the fallback). `hidden` turns the page wrapper into a scroll container and disables `position:sticky` for the header and the pinned art.

## Logo

| File | Use |
|---|---|
| `hermit-guide-icon.svg` | App icon / header tile (navy and mustard on cream) |
| `hermit-guide-icon-teal.svg` | Same icon in teal, if preferred |
| `hermit-guide-figure.svg` | The full hermit figure, for large illustrations |
| `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-512.png` | Browser and phone icons |

## Type

| Role | Style |
|---|---|
| H1 `.d1` | Plus Jakarta Sans 800, fluid 40→72px |
| H2 `.d2` | fluid 32→48px |
| Card-level heading `.d3` | fluid 24→28px |
| Card title (h3 in cards) | 20/26px 800 |
| Lead | fluid 18→20px |
| Body | 16–17px |
| Labels (kicker, dt, table heads) | Courier Prime 12px, uppercase, 1px tracking — decorative |
| Information people act on (duration, stops, theme, counts) | 13px or larger |
| Status badges (Soon) | 11px, uppercase |
| Handwriting | Caveat, only on postcards |

**Heading punctuation:** statements end with a full stop ("Follow your curiosity."), questions with a question mark ("Where will you walk?"), page names have none ("Our tours", "Privacy policy"). Same rule in German.

## Shape

| Element | Radius |
|---|---|
| Buttons, inputs, search field | 14px (`--rs`) |
| Control inside a control (search button) | 10px (inner radius = outer − padding) |
| Content cards | 20px (`--rc`) |
| Pills, chips, language switch | 999px |
| Stamps, tickets, phone mockup, split-flap tiles | Their own shapes — intentional exceptions |

Borders 1.5px (`--bw`) in `--line`; one card shadow (`--shadow`).

## Colour roles

| Role | Value |
|---|---|
| Paper (page) | `#F3E8D4` |
| Card | `#FBF6EC` |
| Band (alternating sections) | `#EADBBF` — two adjacent sections never share a band; a section after paper gets a 1.5px top rule |
| Heading / navy | `#1B2440` |
| Primary action (button) | `#C13F29` |
| Small red text | `#A9351F` (`--red-ink`) — 5.4:1 on paper |
| Decorative red (stamps, icons) | `#D2452F` (`--red`) — never for small text (3.7:1 on paper) |
| Affirmative ("yes" tick) | `#2F7D6D` — the same in every column |
| Highlight | `#E9B24C` (focus ring, "your phone") |

## Words

| Thing | Use |
|---|---|
| The product you buy | **Tour** (a tour is a walk; "walk" is fine in running text) |
| A place we cover | **City** (nav, pages). "Destinations" only on the departure board |
| The signature feature | **Stories between the stops** |
| Support | **Help** (page title: "How can we help?", contains the FAQ) |
| Durations | `1 h 30 – 2 h 30` (Short – Full); a single time only with its mode, e.g. "Full: 2 h 30" |
| Languages | In English: English, German. In German: Englisch, Deutsch. `EN`/`DE` only in the switcher |

### Availability states

| State | Label | Where |
|---|---|---|
| available | Available now / LIVE stamp | filters, cards, counts |
| planned (no date) | Coming soon / "Soon" badge | filters, cards, counts |
| unavailable | not shown | — |

Counts always split the two: "1 available now · 5 coming soon". The departure board may use its own editorial wording (EXPLORE NOW / TO BE ANNOUNCED).

## Before a refactor

`site.css` grew in rounds (marked `/* ===== round N */`); later rounds override earlier ones. When the site moves into the production codebase, rebuild it per component with these tokens, then compare screenshots at 320, 390, 768, 1024 and 1440px before and after.
