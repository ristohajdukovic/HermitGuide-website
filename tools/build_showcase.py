#!/usr/bin/env python3
"""Component showcase for the review preview: /preview/design-system/ (noindex, not linked from the site).

Built from the real pages of the preview build (their markup is copied, so every example is the production component
with the production stylesheet). Demonstration variants (long titles, other prices, missing images) are clearly marked
as demo data and exist only on this page.

Usage: python3 tools/build_showcase.py <built-site-dir>   (called by tools/build_preview.py before paths are rebased)"""
import copy, re, sys
from pathlib import Path
from bs4 import BeautifulSoup

SITE = Path(sys.argv[1])
_cache = {}
_n = 0
def page(rel):
    if rel not in _cache:
        _cache[rel] = BeautifulSoup((SITE / rel / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    return _cache[rel]
def pick(rel, sel, i=0, n=None):
    found = page(rel).select(sel)
    if not found: raise SystemExit(f'showcase: {sel} not found on {rel}')
    els = found[i:i + n] if n else [found[i]]
    out = []
    for e in els:
        e = copy.copy(e)
        for a in list(e.attrs):
            if a.startswith('data-on-') or a in ('data-dc-bound',): del e[a]
        for c in e.find_all(True):
            for a in list(c.attrs):
                if a.startswith('data-on-') or a == 'data-dc-bound': del c[a]
        # ids must stay unique on the showcase page: suffix them, and every reference inside the copied snippet
        global _n; _n += 1
        ids = {t['id'] for t in [e] + e.find_all(True) if t.has_attr('id')}
        for t in [e] + e.find_all(True):
            if t.has_attr('id'): t['id'] = f"{t['id']}-ds{_n}"
            for a in ('for', 'aria-labelledby', 'aria-controls', 'aria-describedby'):
                if t.has_attr(a):
                    v = t[a] if isinstance(t[a], str) else ' '.join(t[a])
                    t[a] = ' '.join(f'{x}-ds{_n}' if x in ids else x for x in v.split())
        out.append(str(e))
    return ''.join(out)
def soup(html): return BeautifulSoup(html, 'html.parser')

SECTIONS = []
def section(sid, name, use, variants, body, band=False, night=False):
    cls = 'sec ds-sec' + (' band' if band else '') + (' night' if night else '')
    SECTIONS.append((sid, name, f'''<section id="{sid}" class="{cls}" aria-labelledby="{sid}-h"><div class="wrap">
<header class="ds-head"><span class="mono">Component</span><h2 id="{sid}-h" class="serif d3">{name}</h2>
<p class="ds-use"><b>Use:</b> {use}</p><p class="ds-use"><b>Variants:</b> {variants}</p></header>
{body}</div></section>'''))
def ex(label, html, wide=False, note=''):
    return f'<figure class="ds-ex{" ds-wide" if wide else ""}"><figcaption class="mono">{label}</figcaption><div class="ds-demo">{html}</div>{f"<p class=ds-note>{note}</p>" if note else ""}</figure>'
def grid(*items): return '<div class="ds-grid">' + ''.join(items) + '</div>'
DEMO = '<span class="ds-demo-tag">Demo data</span>'

# ---------------------------------------------------------------- tokens
css = (SITE / 'assets/css/site.css').read_text(encoding='utf-8')
root = re.search(r':root\{([^}]*)\}', css).group(1)
toks = re.findall(r'(--[\w-]+):([^;]+)', root)
colour = [(k, v) for k, v in toks if k.startswith('--color-') or v.strip().startswith('#')]
sw = ''.join(f'<li><span class="ds-chip" style="background:var({k})"></span><code>{k}</code><span class="tiny">{v.strip()}</span></li>' for k, v in colour)
section('colour', 'Colour roles', 'Semantic roles for new work; palette names for brand components.', 'Brand palette, supporting values, semantic roles (text, surface, action, link, label, focus, status).',
        f'<ul class="ds-swatches">{sw}</ul>')

type_rows = [
    ('Display / H1', '<p class="serif d1 h-display">Follow your curiosity.</p>', '.d1 / .h-display'),
    ('Section heading / H2', '<p class="serif d2 h-section">Your adventure starts here.</p>', '.d2 / .h-section'),
    ('Card heading / H3', '<p class="serif d3 h-card">Imperial Vienna</p>', '.d3 / .h-card'),
    ('Lead', '<p class="lead">Explore cities your own way with GPS-powered audio walking tours.</p>', '.lead'),
    ('Body', '<p>Stories at the stops and on the way between them.</p>', 'base'),
    ('Functional label', '<span class="mono">Our tours</span>', '.mono, 12px'),
    ('Decorative stamp label', '<span class="stamp-iss">Issued 2026</span>', '.stamp-iss, 11px'),
    ('Handwritten (stamps only)', '<span class="hand" style="font-size:28px">How Mozart made a living</span>', '.hand'),
]
section('type', 'Typography roles', 'Headings use the role classes, never a new pixel size. Mono is for labels, never for sentences.',
        'Display, section, card, lead, body, functional label (12px), decorative label (11px), handwriting.',
        '<div class="ds-stack">' + ''.join(f'<div class="ds-row"><span class="mono ds-k">{a}<br><code>{c}</code></span><div>{b}</div></div>' for a, b, c in type_rows) + '</div>')

# ---------------------------------------------------------------- buttons
icon = pick('', '.hdr .btn-red svg')
btns = grid(
    ex('Primary · .btn.btn-red', f'<div class="btn-row"><a class="btn btn-red" href="#">See all tours</a><a class="btn btn-red" href="#">{icon}Get the app</a></div>'),
    ex('Secondary · .btn.btn-line', '<div class="btn-row"><a class="btn btn-line" href="#">How it works</a><a class="btn btn-red" href="#">See all tours</a></div>', note='Primary and secondary side by side share height and baseline.'),
    ex('Tertiary · .btn-text', '<div class="btn-row"><button type="button" class="btn-text">Clear all</button><a class="kit-dl" href="#">Download <span aria-hidden="true">↓</span></a></div>'),
    ex('States', '<div class="btn-row"><button type="button" class="btn btn-red" disabled>Disabled</button><button type="button" class="btn btn-red" aria-busy="true">Sending…</button><button type="button" class="btn btn-line" aria-disabled="true">Not available</button></div>', note='Click "Toggle loading" to see aria-busy.'),
    ex('German labels', '<div class="btn-row"><a class="btn btn-red" href="#">Erste 2 Stationen gratis</a><a class="btn btn-line" href="#">Alle Fragen ansehen</a></div>'),
    ex('Icon buttons', '<div class="ds-inline">' + pick('', '.menu-btn') + '<div class="tsearch" style="width:60px;height:60px">' + pick('', '.tsearch .go') + '</div>' + pick('tours', '.fp-close') + '</div>', note='44–48px targets and an accessible name on every icon-only button. The menu and filter-close buttons only show below 981px: narrow the window to see them.'),
    ex('Small phones · .btn-row', '<div class="btn-row" style="max-width:300px"><a class="btn btn-red" href="#">See all tours</a><a class="btn btn-line" href="#">How it works</a></div>', note='Below 561px every button in a .btn-row takes the full width.'),
)
section('buttons', 'Buttons', 'Primary for the main action of a view (one per group), secondary for an alternative, tertiary for low-priority actions.',
        'Primary, secondary, secondary on dark, tertiary text, icon; default, hover, active, focus, disabled, loading.', btns + '<p class="ds-note"><button type="button" class="btn-text" data-ds="busy">Toggle loading</button></p>')
section('buttons-dark', 'Buttons on dark sections', 'Inside .night sections the secondary button inverts.', 'Primary, secondary.',
        '<div class="btn-row"><a class="btn btn-red" href="#">See all tours</a><a class="btn btn-line" href="#">How it works</a></div>', night=True)

# ---------------------------------------------------------------- forms
form = pick('contact', '.cform')
states = f'''<div class="cform ds-form">
<div class="cf-f"><label for="ds-e">Email</label><input id="ds-e" type="email" value="anna@example" aria-invalid="true" aria-describedby="ds-e-m"><p class="field-msg is-error" id="ds-e-m">Enter a full email address, like name@example.com.</p></div>
<div class="cf-f"><label for="ds-n">Your name</label><input id="ds-n" type="text" value="Anna"><p class="field-msg is-ok">Looks good.</p></div>
<div class="cf-f"><label for="ds-d">Organisation</label><input id="ds-d" type="text" value="Not editable" disabled></div>
<div class="cf-f"><label for="ds-de">Ihre Nachricht</label><input id="ds-de" type="text" placeholder="z. B. Gruppenführung im Mai"></div></div>'''
search = pick('tours', '.tsearch')
search = re.sub(r'<div class="tpop[\s\S]*$', '</div>', search) if 'tpop' in search else search
sortc = pick('tours', '.sortl')
section('forms', 'Form controls', 'Every field has a visible label; placeholders only give examples. Text in editable fields is at least 16px.',
        'Text input, select, textarea, consent checkbox; default, focus, invalid, valid, disabled. Prominent search (18px, 60px tall). Compact sort select (16px, 44px tall).',
        grid(ex('Contact form (production)', form, wide=True), ex('States', states, wide=True), ex('Prominent search', search), ex('Sort select', sortc)))

# ---------------------------------------------------------------- filters, pills
section('filters', 'Filter group and options', 'Faceted filters: one group per facet, counts after the label, unavailable options say why in text.',
        'Option (checkbox role), selected, unavailable (coming soon), no results (count 0).',
        grid(ex('Filter group (production)', pick('tours', 'details.fg', 0)), ex('Filter group, German', pick('de/tours', 'details.fg', 1))))
pills = [('Featured tour · .pill.pill-solid (13px)', '<span class="pill pill-solid">Featured tour</span> <span class="pill pill-solid">Empfohlene Tour</span>'),
         ('Outline pill · .pill (13px)', '<span class="pill">Ask the city: planned · online only</span>'),
         ('Availability · .pmc-soon (12px)', '<span class="pmc-soon">Coming soon</span> <span class="pmc-soon">Demnächst</span>'),
         ('Free preview · .rt-free (12px)', '<span class="rt-free">Free</span> <span class="rt-free">Gratis</span>'),
         ('Category tag · .pmc-tag (12px)', '<span class="pmc-tag">Vienna</span> <span class="pmc-tag">Wien</span>'),
         ('Stamp status · .stamp-badge', '<span style="position:relative;display:inline-block;width:170px;height:44px"><span class="stamp-badge soonb">Coming soon</span></span><span style="position:relative;display:inline-block;width:150px;height:44px"><span class="stamp-badge">Live</span></span>'),
         ('Functional label · .mono', '<span class="mono">Vienna, Austria · History</span>'),
         ('Decorative · .stamp-iss (11px)', '<span class="stamp-iss">Issued 2026</span> <span class="stamp-iss">Ausgestellt 2026</span>')]
section('pills', 'Pills, badges and labels', 'Different purposes, different treatments. Status is always text, never colour alone; pills never break inside.',
        'Featured, outline, availability, free preview, category, stamp status, functional label, decorative label.',
        '<div class="ds-stack">' + ''.join(f'<div class="ds-row"><span class="mono ds-k">{a}</span><div class="ds-inline">{b}</div></div>' for a, b in pills) + '</div>')

# ---------------------------------------------------------------- price
prices = [('Discounted (production)', pick('tours/imperial-vienna', '.hero-buy .price')),
          ('Discounted, German (production)', pick('de/tours/imperial-vienna', '.hero-buy .price')),
          ('Standard ' + DEMO, '<span class="price"><b>€12.00</b><span class="tiny">per tour · 2 phones included</span></span>'),
          ('Other currency ' + DEMO, '<span class="price"><b>CHF 14.90</b><s><span class="sr">Previous price: </span>CHF 19.90</s><span class="tiny">per tour</span></span>'),
          ('Free preview is not a free tour ' + DEMO, '<span class="price"><b>€6.99</b><span class="tiny">per tour</span></span><p class="price-free">First 2 stops free</p>'),
          ('Catalogue size (production)', pick('tours', '.lc-foot .price'))]
section('price', 'Price display', 'Current price strongest; the previous price is struck through and announced as "Previous price"; the purchase unit stays readable.',
        'Standard, discounted, other currency, free preview note, catalogue size. Localised formatting comes from the translation (€6.99 / €6,99).',
        grid(*[ex(a, b) for a, b in prices]))

# ---------------------------------------------------------------- cards
section('tour-cards', 'Tour cards', 'Product order: destination · category, name, description, duration, distance and stops, languages, preview, price and purchase unit, action.',
        'Featured (40px padding, wide), standard (28px). The whole card is clickable through the title link.',
        grid(ex('Featured tour (production)', pick('', '.tourcard.feat-tour'), wide=True), ex('Featured tour, German (production)', pick('de', '.tourcard.feat-tour'), wide=True), ex('Standard tour card (production)', pick('tours', '.tourcard'), wide=True)))
# catalogue stamp cards: production cards plus demo variants in one grid, to check alignment with uneven content
avail = soup(pick('tours', '.tl-grid > li', 0)); soon = pick('tours', '.tl-grid > li', 1)
def variant(title, desc, length, price, tags, no_art=False):
    v = copy.copy(avail)
    v.select_one('.lc-t').string = title; v.select_one('.lc-p').string = desc; v.select_one('.lc-len').string = length; v.select_one('.lc-tags').string = tags
    pr = v.select_one('.price'); pr.clear(); pr.append(soup(price))
    a = v.select_one('a'); a['href'] = '#'; a['aria-label'] = title + ' (demo)'
    if no_art:
        art = v.select_one('.stamp-art svg')
        if art: art.decompose()
    return str(v)
demo = ''.join([
    variant('Wien', 'Kurz.', '45 min · 4 Stationen', '<b>€3,99</b>', 'Wien · Geschichte'),
    variant('Kaffeehäuser, Konditoreien und die Geschichten der Wiener Mehlspeisenküche', 'Von den Hofzuckerbäckern bis zum Kaffeehaus an der Ecke: eine lange deutsche Beschreibung, die über mehrere Zeilen läuft und trotzdem vollständig bleibt.', '3 h 15 – 4 h · 21 Stationen · EN, DE, IT, FR', '<b>CHF 24.90</b><s><span class="sr">Previous price: </span>CHF 29.90</s>', 'Wien · Essen & Trinken'),
    variant('No picture yet', 'A card whose illustration is missing keeps its shape.', '2 h · 9 stops', '<b>€8.99</b>', 'Prague · Music', no_art=True),
])
section('catalogue-cards', 'Catalogue stamp cards', 'Perforated stamp cards for tour lists. Image, category, name, description, then duration and price in one footer that sits at the bottom of every card in a row.',
        'Available, coming soon, long titles, long German text, missing image. Stamp edges are a brand exception (no radius, no border).',
        f'<p class="ds-note">The first two cards are production; the rest are {DEMO}.</p><ul class="lc-grid tl-grid">{avail}{soon}{demo}</ul>')
section('destination-cards', 'Destination cards', 'One card per city: country, city, tours and status.', 'Live, coming soon.',
        f'<ul class="lc-grid cities-grid">{pick("cities", ".cities-grid > li", 0, 3)}</ul>')
section('story-cards', 'Story cards', 'A story between the stops: title and city tag only.', 'Default, coming soon, German.',
        f'<ul class="pmc-grid st-grid">{pick("stories", ".st-grid > li", 0, 3)}{pick("de/stories", ".st-grid > li", 3)}</ul>', band=True)
section('info-cards', 'Information and feature cards', 'Explanations, contact routes, people. 28px padding (24px on phones), 20px radius.',
        'Feature card with stamp icon, contact card, team card, side card, rule callout.',
        grid(ex('Feature card', pick('about', '.hw-card')), ex('Contact card', pick('contact', '.ct-card')), ex('Team card', pick('about', '.team-card')), ex('Side card', pick('partners', '.side-card')), ex('Rule callout', pick('partners', '.pt-rule'), wide=True)))

# ---------------------------------------------------------------- headings, metadata, audio, accordions, tables, states
section('headings', 'Section headings', 'Kicker (12px label), heading, lead; 16px between heading and lead, 40px (32px phone) to the content.',
        'Marketing (.sec-head, with optional action), editorial (.sbs-head), page hero (.pg-head / .tours-head), compact (.faqp-head).',
        grid(ex('Marketing', pick('', '#why .sec-head'), wide=True), ex('Editorial', pick('', '#between .sbs-head'), wide=True), ex('Page hero', pick('tours', '.tours-head'), wide=True)))
section('metadata', 'Metadata, breadcrumbs and icons', 'The same fact always looks the same: label in mono, value in body text. Stamp icons are decoration (aria-hidden).',
        'Fact list, compact duration line, breadcrumbs, language switch, feature icons (64–76px, 2px tilt via --tilt).',
        grid(ex('Fact list', pick('tours/imperial-vienna', '.hero-facts')), ex('Compact duration line', pick('tours', '.lc-len')),
             ex('Breadcrumbs', pick('tours/imperial-vienna', '.crumbs')), ex('Language switch', pick('', '.lang-sw.hdr-cta') + ' ' + pick('', '.lang-sw-ft')),
             ex('Feature icons', '<div class="ds-inline">' + pick('tours/imperial-vienna', '.inc .stico', 0, 4) + '</div>', wide=True)))
sample = pick('how-it-works', '.hw-sample')
SOON = '<span class="hw-soon">Sample coming soon</span>'
assert SOON in sample
playing = sample.replace('disabled=""', 'aria-pressed="true"').replace(' (coming soon)', '').replace(SOON, '<span class="audio-time">0:12 / 0:38</span>')
playing = playing.replace('</li>', '<div class="audio-bar" role="progressbar" aria-label="Sample progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="32"><i style="width:32%"></i></div></li>')
loading = sample.replace('disabled=""', 'aria-busy="true"').replace(' (coming soon)', '').replace(SOON, '<span class="audio-time">Loading…</span>')
error = sample.replace('disabled=""', '').replace(' (coming soon)', '').replace(SOON, '<p class="field-msg is-error" role="alert">The sample could not load. Try again.</p>')
section('audio', 'Audio players', 'Website sample rows. The phone mockup on Home and tour pages is the app interface and keeps its own look.',
        'Unavailable (production), playing with progress, loading, error.',
        f'<ul class="hw-samples ds-audio">{sample}{playing}{loading}{error}</ul>' + f'<p class="ds-note">{DEMO}: playing, loading and error rows show the states; the site has no recorded samples yet.</p>')
section('accordions', 'Accordions', 'Native details/summary: keyboard and expanded state come from the browser. One question per summary.',
        'FAQ (large, numbered), filter group (compact), legal contents (small).',
        grid(ex('FAQ (production)', '<div class="faq">' + pick('help', '.faq details', 0, 2) + '</div>', wide=True), ex('FAQ, German', '<div class="faq">' + pick('de/help', '.faq details', 0) + '</div>', wide=True), ex('Legal contents', pick('privacy', '.lg-toc'))))
section('tables', 'Tables', 'Comparison tables compare formats with icons and short words; information tables hold text. On phones both keep each value next to its label.',
        'Comparison (.cmpt), information (.lg-tbl).',
        grid(ex('Comparison', pick('', '.cmpt-wrap'), wide=True), ex('Information', pick('privacy', '.lg-tw'), wide=True)))
section('states', 'Empty, loading and error states', 'Say what happened and what to do next, in one sentence.', 'Search without results, loading button, field error, audio error.',
        grid(ex('Search, no results', '<div class="tpop ds-static"><span class="tpop-l">0 results</span><p class="tpop-empty">No tour for “Lisbon” yet. Vienna is available today; more cities are coming soon.</p></div>'),
             ex('Loading button', '<button type="button" class="btn btn-red" aria-busy="true">Sending…</button>'),
             ex('Field error', '<div class="cform ds-form"><div class="cf-f"><label for="ds-x">Email</label><input id="ds-x" value="anna@" aria-invalid="true" aria-describedby="ds-x-m"><p id="ds-x-m" class="field-msg is-error">Enter a full email address.</p></div></div>')))

nav = ''.join(f'<li><a href="#{sid}">{name}</a></li>' for sid, name, _ in SECTIONS)
shell = page('about')
head = str(shell.head)
head = re.sub(r'<title>.*?</title>', '<title>Component showcase — Hermit Guide (development)</title>', head)
head = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n?', '', head)
head = head.replace('</head>', '''<meta name="robots" content="noindex, nofollow">
<style>/* showcase frame only: layout of the examples, never component styles */
.ds-top{padding:48px 0 24px}.ds-toc{display:flex;flex-wrap:wrap;gap:8px 16px;list-style:none;padding:0;margin:16px 0 0;font-size:14px}.ds-toc a{color:var(--red-ink)}
.ds-sec{padding:56px 0}.ds-head{display:flex;flex-direction:column;gap:6px;margin-bottom:28px;max-width:860px}.ds-use{font-size:15px;color:var(--muted)}
.ds-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:24px}.ds-ex{margin:0;display:flex;flex-direction:column;gap:10px;min-width:0}.ds-wide{grid-column:1/-1}
.night .ds-use{color:rgba(251,246,236,.8)}
.ds-demo{padding:20px;border:1px dashed var(--line);border-radius:12px;min-width:0}.night .ds-demo{border-color:rgba(251,246,236,.3)}.ds-note{font-size:14px;color:var(--muted)}
.ds-stack{display:flex;flex-direction:column;gap:18px}.ds-row{display:grid;grid-template-columns:220px minmax(0,1fr);gap:16px;align-items:center}.ds-k{color:var(--muted)}
.ds-inline{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.ds-swatches{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.ds-swatches li{display:grid;grid-template-columns:32px 1fr;column-gap:10px;align-items:center;font-size:13px}.ds-chip{grid-row:1/3;width:32px;height:32px;border-radius:8px;border:1px solid rgba(27,36,64,.2)}
.ds-demo-tag{display:inline-block;padding:1px 8px;border-radius:999px;background:var(--mustard);color:var(--navy);font-family:var(--font-mono);font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.ds-form{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px;padding:0;box-shadow:none;background:none}.ds-audio{grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
.ds-static{position:static;display:block;max-width:420px}
@media (max-width:720px){.ds-row{grid-template-columns:1fr}}</style>
</head>''')
html = f'''<!doctype html>
<html lang="en">
{head}
<body><div class="pm">
<main id="top">
<section class="ds-top"><div class="wrap"><span class="mono">Development only · not linked from the site · noindex</span><h1 class="serif d2">Hermit Guide component showcase</h1>
<p class="lead">Every example uses the site’s own stylesheet. Production examples are copied from the built pages at build time; demo data is labelled. Reference: DESIGN.md.</p>
<ul class="ds-toc">{nav}</ul></div></section>
{''.join(b for _, _, b in SECTIONS)}
</main></div>
<script>/* showcase interactions only */
document.addEventListener('click', function (e) {{
  var t = e.target.closest('a[href="#"]'); if (t) e.preventDefault();
  var fo = e.target.closest('button.fo'); if (fo) fo.setAttribute('aria-checked', fo.getAttribute('aria-checked') === 'true' ? 'false' : 'true');
  if (e.target.closest('[data-ds=busy]')) document.querySelectorAll('#buttons .btn').forEach(function (b) {{ if (b.hasAttribute('aria-busy')) b.removeAttribute('aria-busy'); else if (!b.disabled && b.tagName === 'BUTTON') b.setAttribute('aria-busy', 'true'); }});
  var pl = e.target.closest('.ds-audio .hw-play:not(:disabled)'); if (pl) pl.setAttribute('aria-pressed', pl.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
}});
</script>
</body></html>'''
out = SITE / 'design-system' / 'index.html'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding='utf-8')
print('showcase:', out, len(SECTIONS), 'sections')
