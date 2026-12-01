# Hermit Guide website

The public website for **hermitguide.com**: GPS self-guided walking audio tours.
It is a static site (plain HTML, CSS and a little JavaScript) hosted on **Cloudflare Workers** (static assets, free).

```
site/                 ← the finished website. This is what Cloudflare serves.
src/canvas/           ← the design-canvas pages the site is exported from (*.dc.html)
src/css, src/js       ← stylesheet, self-hosted fonts CSS, page runtime
src/img, src/fonts    ← logo, icons, social-share image, fonts (self-hosted, no Google requests)
tools/build.py        ← exports src/ → site/
tools/prerender.py    ← bakes each page's first render into its HTML (search engines, no-JS visitors)
tools/test_site.py    ← smoke test: JS errors, broken links, overflow at 1440/390/320, interactions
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
| `/404.html` · `/app` | Not-found page · QR-code target (redirects, see below) |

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

`npm run dev` previews the built site locally with Cloudflare's own server.

## Settings (`site.config.json`)

| Key | What it does |
|---|---|
| `site_url` | Main domain, used for canonical links, the sitemap, social-share previews and the footer QR code |
| `form_endpoint` | Where the contact and partner forms post (e.g. a Formspree or Web3Forms URL). Empty = the form shows "not connected yet, please email us" |
| `app_redirect` | Where `/app` (the QR code) sends people. Set it to the store page once the app is live |

## Before launch

- [ ] Fill every `[bracket]` placeholder, at least in Imprint, Privacy and Terms, and have a lawyer review them
- [ ] Real App Store / Google Play links (footer badges, "Get the app") and `app_redirect`
- [ ] `form_endpoint`, or replace the forms with an email link
- [ ] WhatsApp number and support email on Help and Contact
- [ ] Turn on **Cloudflare Web Analytics** (no cookies, so no cookie banner needed)
- [ ] Submit `https://hermitguide.com/sitemap.xml` in Google Search Console
