# Hermit Guide website

The public website for **hermitguide.com**: GPS self-guided walking audio tours.
It is a static site (plain HTML, CSS and a little JavaScript) in **English (`/`) and German (`/de/`)**, hosted on **Cloudflare Workers** (static assets, free).

## Previews (before the domain is connected)

| Where | Address | Notes |
|---|---|---|
| Cloudflare | `https://hermitguide-website.<your-subdomain>.workers.dev` (Cloudflare dashboard → Workers & Pages → hermitguide-website) | Deploys automatically on every push to `main`. Kept out of Google. |
| GitHub Pages | `https://ristohajdukovic.github.io/HermitGuide-website/` | One-time: GitHub Pages needs a **public** repository (or GitHub Pro for private ones). Then *Settings → Pages → Source: GitHub Actions*, and re-run the "GitHub Pages preview" workflow under *Actions*. Every page is `noindex`. |

```
site/                 ← the finished website. This is what Cloudflare serves.
src/canvas/           ← the design-canvas pages the site is exported from (*.dc.html)
src/i18n/de.json      ← German translations (English text → German), for pages and scripts
src/css, src/js       ← stylesheet, self-hosted fonts CSS, page runtime
src/img, src/fonts    ← logo, icons, social-share image, fonts (self-hosted, no Google requests)
tools/build.py        ← exports src/ → site/
tools/prerender.py    ← bakes each page's first render into its HTML (search engines, no-JS visitors)
tools/test_site.py    ← smoke test: JS errors, broken links, overflow at 1440/390/320, interactions (EN + DE)
tools/pages_variant.py← copy of the site for a sub-folder (GitHub Pages)
site.config.json      ← domain, form endpoint, QR-code target
wrangler.jsonc        ← Cloudflare config
```

## Pages

| URL | Page |
|---|---|
| `/` | Home |
| `/tours/` · `/tours/imperial-vienna/` | Tours (filters, sort) · Imperial Vienna |
| `/cities/` · `/cities/vienna/` | Cities · Vienna |
| `/how-it-works/` · `/stories/` · `/help/` | How it works · Stories · Help and FAQ |
| `/about/` · `/press/` · `/partners/` · `/contact/` | Company pages |
| `/privacy/` · `/terms/` · `/imprint/` | Legal pages (drafts: fill the [brackets]) |
| `/get-app/` | Get the app: App Store and Google Play, highlights the visitor's phone, QR code on computers |
| `/404.html` · `/app` | Not-found page · QR-code target (redirects to `/get-app/`) |
| `/de/…` | The same 15 pages in German, e.g. `/de/tours/`. The **EN · DE** button switches to the same page in the other language. |

## Put it online (first time)

1. **Cloudflare account** → *Workers & Pages* → *Create* → *Import a repository* → pick `HermitGuide-website`.
2. Settings for the build:
   - **Build command:** leave empty (the finished site is already in `site/`)
   - **Deploy command:** `npx wrangler deploy`
3. *Save and Deploy*. You get a preview address like `hermit-guide-website.<you>.workers.dev` (kept out of Google automatically).
4. **Domain:** add `hermitguide.com` to Cloudflare (*Add a domain*, then change the nameservers at your registrar to the two Cloudflare shows).
   Then in the Worker: *Settings → Domains & Routes → Add → Custom domain* → `hermitguide.com`. HTTPS is automatic.

From then on, **every push to `main` goes live** within a minute.

### Extra domains (all forwarding to hermitguide.com)

Search engines should see one site, so every other domain sends a permanent redirect to `https://hermitguide.com`, keeping the path:

1. Add the extra domain to Cloudflare (free plan) and switch its nameservers.
2. *DNS*: add a proxied record so traffic reaches Cloudflare, e.g. `A  @  192.0.2.1  (Proxied)` and `A  www  192.0.2.1  (Proxied)`.
3. *Rules → Redirect Rules → Create rule*:
   - When: *All incoming requests*
   - Then: *Dynamic* · expression `concat("https://hermitguide.com", http.request.uri.path)` · status **301** · *Preserve query string* on.

Do the same for `www.hermitguide.com` inside the hermitguide.com zone (rule: *Hostname equals* `www.hermitguide.com`).

## Change the site

1. Edit the design on the canvas, then copy the changed `*.dc.html` into `src/canvas/` (and the stylesheet into `src/css/site.css`).
2. Rebuild and test (needs Python 3, `pip install playwright qrcode` and `playwright install chromium`, plus `npm install`):
   ```
   npm run build
   npm test
   ```
3. Commit and push. Cloudflare deploys it.

**German text:** new or changed English text stays English on `/de/` until it is added to `src/i18n/de.json` (key = the exact English text, value = German). The test prints any page that still shows English. *Task 11 (in review in `next/`) replaces this with semantic keys in `content/copy/*.json`; the build then refuses any translated page that shows English text (CONTENT.md §21).*

`npm run dev` previews the built site locally with Cloudflare's own server.

## Settings (`site.config.json`)

| Key | What it does |
|---|---|
| `site_url` | Main domain, used for canonical links, the sitemap, social-share previews and the footer QR code |
| `form_endpoint` | Where the contact and partner forms post (e.g. a Formspree or Web3Forms URL). Empty = the form shows "not connected yet, please email us" |
| `app_store_url`, `play_store_url` | Store pages. Every App Store / Google Play badge on the site uses them. Empty = the badges lead to `/get-app/` |
| `app_redirect` | Where `/app` (the QR code) sends people. Default `/get-app/` |

## Before launch

- [ ] Fill every `[bracket]` placeholder, at least in Imprint, Privacy and Terms, and have a lawyer review them
- [ ] `app_store_url` and `play_store_url` in `site.config.json`
- [ ] `form_endpoint`, or replace the forms with an email link
- [ ] WhatsApp number and support email on Help and Contact
- [ ] Turn on **Cloudflare Web Analytics** (no cookies, so no cookie banner needed)
- [ ] Submit `https://hermitguide.com/sitemap.xml` in Google Search Console

## Language switcher

Header (`EN | DE`), mobile menu and footer (`English | Deutsch`): both languages always visible, the current one highlighted, each link goes to **the same page** in the other language. No flags (German is not one country) and no automatic redirect by location, so people and search engines always get the page they asked for. `hreflang` tags tell Google which page is which language.

## Reviewing the one-font version

Add `?font=one` to any page URL to see the whole site in Plus Jakarta Sans only (labels, story titles, the departure board and the walk illustration included). It stays on while you browse; `?font=original` switches back. In the canvas, each page has a "oneFont" toggle under Typography.

## Content

Product facts (tours, destinations, prices, languages, routes, stories, FAQs) are JSON records rendered into the pages by
`tools/content/`; see [CONTENT.md](CONTENT.md) for the model, the how-tos and the validation rules. Sources: `src/content/`
(records) and `src/templates/` (layout). `npm run build` regenerates `src/canvas/` (also the Claude Design canvas source) and
builds the fictional test catalogue at `/preview/fixtures/` (noindex, never part of the real site).

- `npm run content:validate` · `npm run content:report` (facts awaiting product verification) · `npm run test:content` · `npm run i18n:report` · `npm run canvas:check -- --canvas DIR`

## Design system

Styles live in `src/css/site.css`, documented in `DESIGN.md` (tokens, type and label roles, breakpoints, components, accessibility).

- **Component showcase:** `/design-system/` (on the GitHub Pages preview: `/HermitGuide-website/design-system/`). Built by `tools/build_showcase.py` from the real built pages on every `npm run build`; not linked, not in the sitemap, noindex. Review every component change there, including the stress-test section.
- **Review previews:** to review a larger change before it becomes the default, put the changed files in `next/` (same layout as `src/`); `npm run build` then also publishes `/preview/` (noindex). Delete `next/` when the change is promoted.
- **Rollback:** Task 03.1 promotion of the content architecture — commit `6834b00` is the approved Task 02.1 site before it; Task 02 promotion — commit `8620dd6`; Task 01 — commit `9dae67a`.
