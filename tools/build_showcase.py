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
def pick_any(*cands):
    """the first candidate (rel, selector[, index]) present: Task 07 reworked the Tours page in the review preview"""
    for c in cands:
        rel, sel, i = (c + (0,))[:3]
        if len(page(rel).select(sel)) > i:
            return pick(rel, sel, i)
    raise SystemExit(f'showcase: none of {cands} found')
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
    ex('States', '<div class="btn-row"><button type="button" class="btn btn-red" disabled>Disabled</button><button type="button" class="btn btn-red" aria-busy="true" aria-disabled="true">Sending…</button><a class="btn btn-line" href="#ds-should-not-open" aria-disabled="true">Not available</a></div>', note='Disabled and aria-disabled controls do nothing on click, Enter or Space (states.js). The busy button keeps focus and cannot be pressed twice.'),
    ex('Loading, live', '<div class="btn-row"><button type="button" class="btn btn-red" data-ds="send">Send message</button></div><p class="sr" role="status" id="ds-live"></p>', note='Press it: the label becomes “Sending…”, aria-busy and aria-disabled are set, a status message is announced, and the button stays focused; after 2 seconds it returns. Repeated presses are ignored.'),
    ex('German labels', '<div class="btn-row"><a class="btn btn-red" href="#">Erste 2 Stationen gratis</a><a class="btn btn-line" href="#">Alle Fragen ansehen</a></div>'),
    ex('Icon buttons', '<div class="ds-inline">' + pick('', '.menu-btn') + '<div class="tsearch" style="width:60px;height:60px">' + pick('', '.tsearch .go') + '</div>' + pick('tours', '.fp-close') + '</div>', note='44–48px targets and an accessible name on every icon-only button. The menu and filter-close buttons only show below 981px: narrow the window to see them.'),
    ex('Small phones · .btn-row', '<div class="btn-row" style="max-width:300px"><a class="btn btn-red" href="#">See all tours</a><a class="btn btn-line" href="#">How it works</a></div>', note='Below 561px every button in a .btn-row takes the full width.'),
    ex('Long labels ' + DEMO + ' (test fixtures, not site languages)', '<div class="btn-row" style="max-width:340px">'
       '<a class="btn btn-red" href="#">' + icon + 'Download the offline map and every story before you travel</a>'
       '<a class="btn btn-line" href="#">Alle Geschichten und die Offline-Karte vor der Reise herunterladen</a>'
       '<a class="btn btn-red" href="#">Télécharger la carte hors ligne et toutes les histoires avant le départ</a>'
       '<a class="btn btn-line" href="#">Scarica la mappa offline e tutte le storie prima di partire</a></div>', note='Labels stay on one line when they fit, wrap when they do not, and the button grows; the text size never shrinks.'),
)
section('buttons', 'Buttons', 'Primary for the main action of a view (one per group), secondary for an alternative, tertiary for low-priority actions.',
        'Primary, secondary, secondary on dark, tertiary text, icon; default, hover, active, focus, disabled, loading.', btns)
section('buttons-dark', 'Buttons on dark sections', 'Inside .night sections the secondary button inverts.', 'Primary, secondary.',
        '<div class="btn-row"><a class="btn btn-red" href="#">See all tours</a><a class="btn btn-line" href="#">How it works</a></div>', night=True)

# ---------------------------------------------------------------- forms
form = pick('contact', '.cform')
form = re.sub(r'\saction="[^"]*"', '', form).replace('<form', '<form data-ds-demo=""', 1)   # showcase copy never submits
states = f'''<div class="cform ds-form">
<div class="cf-f"><label for="ds-e">Email</label><input id="ds-e" type="email" value="anna@example" aria-invalid="true" aria-describedby="ds-e-m"><p class="field-msg is-error" id="ds-e-m">Enter a full email address, like name@example.com.</p></div>
<div class="cf-f"><label for="ds-n">Your name</label><input id="ds-n" type="text" value="Anna" aria-describedby="ds-n-m"><p class="field-msg is-ok" id="ds-n-m">Looks good.</p></div>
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
        grid(ex('Filter group (production)', pick_any(('tours', 'details.fg', 0), ('tours', '.cx-fg', 0))), ex('Filter group, German', pick_any(('de/tours', 'details.fg', 1), ('de/tours', '.cx-fg', 1)))))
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
prices = [('Discounted (production)', pick_any(('tours/imperial-vienna', '.hero-buy .price'), ('tours/imperial-vienna', '.tp-price'))),
          ('Discounted, German (production)', pick_any(('de/tours/imperial-vienna', '.hero-buy .price'), ('de/tours/imperial-vienna', '.tp-price'))),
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
        grid(ex('Featured tour (production)', pick('', '.tourcard.feat-tour'), wide=True), ex('Featured tour, German (production)', pick('de', '.tourcard.feat-tour'), wide=True), ex('Standard tour card (production)', pick_any(('tours', '.tourcard'), ('cities/vienna', '.tourcard')), wide=True)))
# catalogue stamp cards: production cards plus demo variants in one grid, to check alignment with uneven content
avail = soup(pick_any(('tours', '.tl-grid > li', 0), ('tours', '.cx-grid > li', 0))); soon = pick_any(('tours', '.tl-grid > li', 1), ('tours', '.cx-grid > li', 1))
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
NEW_STORIES = bool(page('stories').select('.st-list > li'))      # Task 10: story cards with actions (review preview)
if NEW_STORIES:
    section('story-cards', 'Story cards', 'A story: city tag, title, optional excerpt and only the actions that exist (read, listen, tour).',
            'With a tour link, coming soon, German.',
            f'<ul class="st-list">{pick("stories", ".st-list > li", 0, 3)}{pick("de/stories", ".st-list > li", 8)}</ul>', band=True)
else:
    section('story-cards', 'Story cards', 'A story between the stops: title and city tag only.', 'Default, coming soon, German.',
            f'<ul class="pmc-grid st-grid">{pick("stories", ".st-grid > li", 0, 3)}{pick("de/stories", ".st-grid > li", 3)}</ul>', band=True)
section('info-cards', 'Information and feature cards', 'Explanations, contact routes, people. 28px padding (24px on phones), 20px radius.',
        'Feature card with stamp icon, contact card, team card, side card, rule callout.',
        grid(ex('Feature card', pick('about', '.hw-card')), ex('Contact card', pick('contact', '.ct-card')), ex('Team card' if page('about').select('.team-card') else 'Column box', pick_any(('about', '.team-card'), ('about', '.ab-col'))), ex('Side card', pick('partners', '.side-card')), ex('Rule callout', pick_any(('partners', '.pt-rule'), ('partners', '#why .ab-col', 1)), wide=True)))

# ---------------------------------------------------------------- headings, metadata, audio, accordions, tables, states
section('headings', 'Section headings', 'Kicker (12px label), heading, lead; 16px between heading and lead, 40px (32px phone) to the content.',
        'Marketing (.sec-head, with optional action), editorial (.sbs-head), page hero (.pg-head / .tours-head), compact (.faqp-head).',
        grid(ex('Marketing', pick('', '#why .sec-head'), wide=True), ex('Editorial', pick('', '#between .sbs-head'), wide=True), ex('Page hero', pick('tours', '.tours-head'), wide=True)))
section('metadata', 'Metadata, breadcrumbs and icons', 'The same fact always looks the same: label in mono, value in body text. Stamp icons are decoration (aria-hidden).',
        'Fact list, compact duration line, breadcrumbs, language switch, feature icons (64–76px, 2px tilt via --tilt).',
        grid(ex('Fact list', pick_any(('tours/imperial-vienna', '.hero-facts'), ('tours/imperial-vienna', '.tp-facts'))), ex('Compact duration line', pick('tours', '.lc-len')),
             ex('Breadcrumbs', pick('tours/imperial-vienna', '.crumbs')), ex('Language switch', pick('', '.lang-sw.hdr-cta') + ' ' + pick('', '.lang-sw-ft')),
             ex('Feature icons', '<div class="ds-inline">' + pick('tours/imperial-vienna', '.inc .stico', 0, 4) + '</div>', wide=True)))
# ---------------------------------------------------------------- Task 04: global navigation (only when the build uses the shared renderers)
if page('').select_one('header.hdr[data-hg-nav]'):
    def menu_of(rel):
        """The mobile menu lives in the page template (it is rendered only while open): copy it from there, static."""
        m = copy.copy(page(rel).select_one('#dc-tpl #mnav'))
        for t in [m] + m.find_all(True):
            for a in list(t.attrs):
                if '{{' in (t[a] if isinstance(t[a], str) else ' '.join(t[a])):
                    del t[a]
        sfx = '-ds-' + (rel.replace('/', '-') or 'home')
        for t in m.find_all(True):                      # ids stay unique on the showcase page (the postmark arc path)
            if t.has_attr('id'):
                t['id'] += sfx
            if t.name == 'textpath' and t.get('href', '').startswith('#'):
                t['href'] += sfx
        m['id'] = 'mnav' + sfx
        m['style'] = 'position:relative;top:auto;height:auto;animation:none;padding-top:28px'
        return f'<div class="hdr" style="position:relative;backdrop-filter:none">{m}</div>'
    long_crumb = soup(pick('tours/imperial-vienna', '.crumbs'))
    long_crumb.select('li span[aria-current]')[0].string = 'A very long walk title: from the old harbour wall to the last tram stop at the edge of the city'
    section('navigation', 'Global navigation', 'One implementation for every page (DESIGN.md §16): header, mobile menu, breadcrumbs, language switcher and footer are rendered from content/navigation.json. Never edit them in a template.',
            'Header: current page (tint + red rule), section of a tour or destination page (navy + thin rule). Menu: current page tag, section underline. Breadcrumbs: static, tour (with destination link), destination, German, long title. Footer: with and without the download block.',
            grid(ex('Header, current page (Tours)', pick('tours', '.hdr .hdr-row'), wide=True),
                 ex('Header, section of a tour page, German', pick('de/tours/imperial-vienna', '.hdr .hdr-row'), wide=True),
                 ex('Mobile menu, current page (Destinations)', menu_of('cities'), note='Shown open and static here; on the site it opens below 981px.'),
                 ex('Mobile menu, tour page (section), German', menu_of('de/tours/imperial-vienna')),
                 ex('Breadcrumbs, tour with destination link', pick('tours/imperial-vienna', '.crumbs-row'), wide=True),
                 ex('Breadcrumbs, destination, German', pick('de/cities/vienna', '.crumbs'), wide=True),
                 ex('Breadcrumbs, static page', pick('contact', '.crumbs'), wide=True),
                 ex('Breadcrumbs, long title ' + DEMO, str(long_crumb), wide=True),
                 ex('Language switcher: header, menu, footer', '<div class="ds-inline">' + pick('', '.lang-sw.hdr-cta') + menu_of('').split('<div class="mnav-end">')[1].split('</div></div>')[0].split('</a>', 1)[1] + '</div>'
                    + '<div class="night" style="padding:16px;margin-top:12px;border-radius:12px;background:var(--navy)"><div class="ft4">' + pick('', '.lang-sw-ft') + '</div></div>')))
    section('footer', 'Footer', 'Brand column (logo, tagline, description, follow us) and four link groups; legal row below. The download block (QR code and store badges) appears only on pages without the get-app band.',
            'With download block (Contact), without (Tours).',
            grid(ex('Footer without a get-app band on the page (Contact)', pick('contact', '#site-footer'), wide=True),
                 ex('Footer, German, after a get-app band (Tours)', pick('de/tours', '#site-footer'), wide=True)))
sample = pick('how-it-works', '.hw-sample')
SOON = '<span class="hw-soon">Sample coming soon</span>'
assert SOON in sample
PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"></path></svg>'
def row(btn, kicker, title, status, extra=''):
    return f'<li class="hw-sample">{btn}<span class="hw-s-txt"><span class="mono">{kicker}</span><b>{title}</b></span>{status}{extra}</li>'
sim = row(f'<button type="button" class="hw-play" data-ds="play" aria-label="Play sample: Vienna State Opera" aria-describedby="ds-a-t">{PLAY}</button>', 'At a stop', 'Vienna State Opera',
          '<span class="audio-time" id="ds-a-t">0:00 / 0:38</span>',
          '<div class="audio-bar" role="progressbar" aria-label="Sample progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-valuetext="0:00 of 0:38"><i style="width:0%"></i></div>')
loading = row(f'<button type="button" class="hw-play" aria-busy="true" aria-disabled="true" aria-label="Loading sample: How Mozart made a living">{PLAY}</button>', 'Between the stops', 'How Mozart made a living', '<span class="audio-time">Loading…</span>')
error = row(f'<button type="button" class="hw-play" aria-label="Try again: Why is the roof tiled like that?" aria-describedby="ds-a-err">{PLAY}</button>', 'Asking your guide', '“Why is the roof tiled like that?”', '<p class="field-msg is-error" id="ds-a-err" role="alert">The sample could not load. Check your connection and try again.</p>')
section('audio', 'Audio players', 'One Play/Pause command button whose accessible name says what pressing it will do next (“Play sample: …” / “Pause sample: …”); no toggle (aria-pressed) semantics. The phone mockup on Home, How it works and the tour page is the app interface with the working spoken preview.',
        'Unavailable (production, disabled), interactive simulation (no sound), loading, error.',
        f'<ul class="hw-samples ds-audio">{sample}{sim}{loading}{error}</ul>' + f'<p class="ds-note">{DEMO} Only the first row is production. The second row is an <b>interactive simulation without sound</b> (it runs a timer to show the states); loading and error are fixed states. Real playback on the site is the phone mockup.</p><p class="sr" role="status" id="ds-a-live"></p>')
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


# ---------------------------------------------------------------- stress test (Task 02.1): production components, demo content
def card_lc(title, tags, desc=None, length=None, price=None, soon=False, art=True):
    """catalogue stamp card built from the production available card; optional parts are left out, not emptied"""
    v = copy.copy(avail if not soon else soup(soon_html))
    li = v.find('li')
    li.select_one('.lc-t').string = title; li.select_one('.lc-tags').string = tags
    p_ = li.select_one('.lc-p')
    if desc is None: p_.decompose()
    else: p_.string = desc
    foot = li.select_one('.lc-foot')
    if not soon:
        ln, pr = li.select_one('.lc-len'), foot.select_one('.price')
        if length is None: ln.decompose()
        else: ln.string = length
        if price is None: pr.decompose()
        else: pr.clear(); pr.append(soup(price))
        if not foot.find(True): foot.decompose()
        a = li.select_one('a'); a['href'] = '#'; a['aria-label'] = title + ' (demo)'
    else:
        st = li.select_one('[aria-label]')
        if st: st['aria-label'] = title + ', coming soon (demo)'
    if not art:
        for svg in li.select('.stamp-art svg'): svg.decompose()
    return str(li)
soon_html = pick_any(('tours', '.tl-grid > li', 1), ('tours', '.cx-grid > li', 1))
P = lambda now, was=None, unit=None: f'<b>{now}</b>' + (f'<s><span class="sr">Previous price: </span>{was}</s>' if was else '') + (f'<span class="tiny">{unit}</span>' if unit else '')
cards = ''.join([
    card_lc('Wien Mitte', 'Vienna · History', 'Short.', '45 min · 4 stops', P('€3.99')),
    card_lc('The Ringstrasse at Night: Palaces, Parks and Ghosts', 'Vienna · Night walks', 'A medium description that runs to about two lines on a normal card.', '1 h 30 – 2 h · 9 stops', P('€7.49', '€9.99')),
    card_lc('Kaffeehäuser, Konditoreien und Hofzuckerbäcker: die Geschichte der Wiener Mehlspeisenküche von Maria Theresia bis heute', 'Wien, Österreich · Essen & Trinken',
            'Von den Hofzuckerbäckern bis zum Kaffeehaus an der Ecke: eine lange deutsche Beschreibung, die über mehrere Zeilen läuft und trotzdem vollständig bleibt, ohne abgeschnitten zu werden.',
            '3 h 15 – 4 h 45 · 21 Stationen · EN · DE · IT · FR · ES', P('CHF 24.90', 'CHF 29.90')),
    card_lc('Old Town in Five Languages', 'Prague · Architecture', 'Narrated in English, German, Italian, French and Spanish.', '2 h · 14 stops · 5 languages', P('£5.99')),
    card_lc('No description', 'Bratislava · Music', None, '1 h · 6 stops', P('€4.99')),
    card_lc('No picture', 'Budapest · Thermal baths', 'The stamp keeps its shape without an illustration.', '2 h 30 · 11 stops', P('€8.99'), art=False),
    card_lc('No price yet', 'Ljubljana · Food', 'The footer shows only what exists.', '1 h 45 · 8 stops', None),
    card_lc('No metadata', 'Kraków', 'Neither duration nor price: no empty footer line.', None, None),
    card_lc('Tokyo after dark', 'Tokyo · Night', 'Yen without decimals.', '2 h · 10 stops', P('¥1,200')),
    card_lc('Zagreb Upper Town', 'Zagreb · History', 'Coming-soon state.', soon=True),
])
def tourcard(title, kick, desc, facts, price, cta='Explore this walk'):
    t = copy.copy(soup(pick_any(('tours', '.tourcard'), ('cities/vienna', '.tourcard'))))
    a = t.select_one('.tc-link'); a.string = title; a['href'] = '#'
    nm = t.select_one('.stamp-name')
    if nm: nm.string = 'Demo'
    t.select_one('.tc-info > .mono').string = kick
    p_ = t.select_one('.tc-info > p')
    if desc is None: p_.decompose()
    else: p_.string = desc
    dl = t.select_one('.tc-facts')
    if not facts: dl.decompose()
    else:
        dl.clear(); dl.append(soup(''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)))
    foot = t.select_one('.tc-foot'); pr = foot.select_one('.price')
    if price is None: pr.decompose()
    else: pr.clear(); pr.append(soup(price))
    b = foot.select_one('.btn'); b.string = cta; b['href'] = '#'
    return str(t)
FULL = [('Duration', '1 h 30 – 4 h 45, depending on detours and how long you stay at each stop'), ('Distance', '6.1 km'), ('Stops', '21'), ('Audio', 'English, German, Italian, French, Spanish'), ('Before you buy', 'First 2 stops free'), ('Companion', '2 phones included')]
tcards = ''.join([
    tourcard('Wien Mitte', 'Vienna, Austria · History', 'Short description.', FULL[:3], P('€3.99', unit='per tour')),
    tourcard('A title that is deliberately longer than one hundred characters, to see how the card heading wraps over several lines', 'Prague, Czechia · Architecture and the stories behind the façades',
             'A long description: the card must keep every word, wrap naturally and push the footer down instead of cutting the text or overlapping the price and the button.', FULL, P('€12.49', '€15.99', 'launch price · 2 phones included'), 'Diesen Spaziergang jetzt ansehen und die ersten zwei Stationen gratis hören'),
    tourcard('No facts, no price', 'Bratislava, Slovakia', None, [], None),
])
cities = ''.join(f'<li class="lc-li">{c}</li>' for c in [])
city_tpl = soup(pick('cities', '.cities-grid > li', 0))
def city(name, country, count, go=True, art=True):
    c = copy.copy(city_tpl)
    c.select_one('.lc-t').string = name; c.select_one('.lc-tags').string = country
    a = c.select_one('a'); a['href'] = '#'
    ln = c.select_one('.lc-len')
    if ln:
        ln.string = count
    else:                    # Task 08 destination card: one line per count
        ns = c.select('.dc-n')
        for x in ns[1:]: x.decompose()
        if ns: ns[0].string = count
    g = c.select_one('.cc-go')
    if go: g.clear(); g.append(soup(f'Explore {name} <span aria-hidden="true">→</span>'))
    else: g.decompose()
    if not art:
        for svg in c.select('.stamp-art svg'): svg.decompose()
    return str(c)
cities = ''.join([city('Ulm', 'Germany', '1 tour'), city('Llanfairpwllgwyngyll', 'United Kingdom of Great Britain and Northern Ireland', '3 tours · 1 coming'),
                  city('České Budějovice', 'Czechia', '12 tours'), city('Thessaloníki · Θεσσαλονίκη', 'Greece', '48 tours · 6 coming'),
                  city('Sarajevo', 'Bosnia and Herzegovina', '2 tours', art=False), city('Zürich', 'Switzerland', 'Coming soon', go=False)])
story_tpl = soup(pick_any(('stories', '.st-grid > li', 3), ('stories', '.st-list > li', 8)))
def story(title, tag, soon=True, tagged=True):
    st = copy.copy(story_tpl)
    if st.select_one('.stc-t'):          # Task 10 card: tag, title, actions
        st.select_one('.stc-t').string = title
        if not tagged: st.select_one('.stc-tag').decompose()
        else: st.select_one('.stc-tag').string = tag
        if not soon: st.select_one('.stc-acts').decompose()
        return str(st)
    st.select_one('.pmc-t').string = title
    tags = st.select_one('.pmc-tags')
    if not tagged: tags.decompose()
    else:
        tags.select_one('.pmc-tag').string = tag
        if not soon: tags.select_one('.pmc-soon').decompose()
    return str(st)
stories = ''.join([story('Ghosts', 'Vienna', soon=False), story('The baker’s apprentice who heard the Turkish sappers digging under the city walls in 1683', 'Vienna · Leopoldstadt · Second district'),
                   story('A story without a tag', '', tagged=False), story('Kavárna Slavia', 'Prague', soon=False)])
faq_long = '<div class="faq"><details open><summary><span class="qn">Q.99</span><span class="qt">Can I pause a tour on one day, continue it on another day in a different order, and still hear every story between the stops I have not walked yet?</span><span class="pm-i" aria-hidden="true"></span></summary><p>Yes. Your progress is saved on your phone. When you come back, the app shows which stops and stories you have not heard yet, and you can start from any of them; the stories between stops play when you walk the section they belong to, in either direction, so changing the order does not lose anything. This answer is deliberately long to check how answer text wraps and keeps its indentation.</p></details></div>'
fg_tpl = soup(pick_any(('tours', 'details.fg', 0), ('tours', '.cx-fg', 0)))
opt = fg_tpl.select_one('button.fo')
fo_list = fg_tpl.select_one('.fo-list'); fo_list.clear()
for label, n, on in [('Bosnia and Herzegovina', '1,284', True), ('United Kingdom of Great Britain and Northern Ireland', '37', True), ('Österreich', '12', False), ('Czechia', '0', False)]:
    o = copy.copy(opt); o['aria-checked'] = 'true' if on else 'false'
    o.select_one('.fo-l').string = label; o.select_one('.fo-n').string = n
    fs = o.select_one('.fo-s')
    if fs: fs.decompose()
    li = fg_tpl.new_tag('li'); li.append(o); fo_list.append(li)
(fg_tpl.select_one('summary') or fg_tpl.select_one('.fg-t > span')).string = 'Country (2 selected)'
valid = '<div class="cform ds-form"><div class="cf-f"><label for="ds-v">Postcode / Postleitzahl</label><input id="ds-v" value="10115 Berlin" aria-invalid="true" aria-describedby="ds-v-m"><p class="field-msg is-error" id="ds-v-m">Enter only the postcode, without the city name: for Austria four digits (1010), for Germany five digits (10115). Bitte nur die Postleitzahl eingeben.</p></div></div>'
meta = '<dl class="tc-facts"><div><dt>Duration</dt><dd>1 h 30 – 4 h 45, depending on detours</dd></div><div><dt>Audio</dt><dd>English, German, Italian, French, Spanish</dd></div><div><dt>Start</dt><dd>Staatsoper, Opernring 2, at the corner of Kärntner Straße (U1, U2, U4 Karlsplatz)</dd></div></dl>'
section('stress', 'Stress test: variable content', 'Mixed real-world lengths in the production components, side by side in the same grids. Nothing here is a product: every card below is ' + DEMO + ' and exists only on this page.',
        'Tour cards (10 / 50 / 100+ character titles, short and long descriptions, five languages, different stops and durations, standard / discounted / other currencies, available / coming soon, missing description, image, price and metadata); destination cards (short, long, accented and non-Latin names, long countries, 1 to 48 tours, no image); story cards; long accordion, filter, validation and metadata text.',
        f'<h3 class="ds-sub">Catalogue stamp cards {DEMO}</h3><ul class="lc-grid tl-grid ds-stress">{cards}</ul>'
        f'<h3 class="ds-sub">Tour cards {DEMO}</h3><div class="ds-stack ds-stress">{tcards}</div>'
        f'<h3 class="ds-sub">Destination cards {DEMO}</h3><ul class="lc-grid cities-grid ds-stress">{cities}</ul>'
        f'<h3 class="ds-sub">Story cards {DEMO}</h3><ul class="{'st-list' if NEW_STORIES else 'pmc-grid st-grid'} ds-stress">{stories}</ul>'
        f'<h3 class="ds-sub">Other components {DEMO}</h3>' + grid(ex('Long accordion', faq_long, wide=True), ex('Long filter labels, 2 selected, large counts', str(fg_tpl)), ex('Long validation message', valid), ex('Long metadata values', meta)))

nav = ''.join(f'<li><a href="#{sid}">{name}</a></li>' for sid, name, _ in SECTIONS)
shell = page('about')
head = str(shell.head)
head = re.sub(r'<title>.*?</title>', '<title>Component showcase — Hermit Guide (development)</title>', head)
head = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n?', '', head)
head = re.sub(r'<meta[^>]*(?:property="og:|name="twitter:|name="description")[^>]*>\n?', '', head)   # not a public page: no social or search metadata
head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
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
.ds-sub{margin:40px 0 16px;font-size:20px;line-height:26px;color:var(--navy)}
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
<script type="module" src="/assets/js/states.js"></script>
<script>/* showcase interactions only (simulations, no network, no audio) */
document.addEventListener('submit', function (e) {{ e.preventDefault(); }});
document.addEventListener('click', function (e) {{
  var t = e.target.closest('a[href^="#"]'); if (t && !t.hasAttribute('aria-disabled')) e.preventDefault();
  var fo = e.target.closest('button.fo'); if (fo) fo.setAttribute('aria-checked', fo.getAttribute('aria-checked') === 'true' ? 'false' : 'true');
  var send = e.target.closest('[data-ds=send]');
  if (send) {{
    var label = send.textContent; send.textContent = 'Sending…'; send.setAttribute('aria-busy', 'true'); send.setAttribute('aria-disabled', 'true');
    document.getElementById('ds-live').textContent = 'Sending your message…';
    setTimeout(function () {{ send.textContent = label; send.removeAttribute('aria-busy'); send.removeAttribute('aria-disabled'); document.getElementById('ds-live').textContent = 'Message sent (simulation).'; }}, 2000);
  }}
  var pl = e.target.closest('[data-ds=play]');
  if (pl) {{
    var row = pl.closest('.hw-sample'), bar = row.querySelector('.audio-bar'), time = row.querySelector('.audio-time'), title = row.querySelector('b').textContent;
    var fmt = function (s) {{ return Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0'); }};
    if (pl._timer) {{ clearInterval(pl._timer); pl._timer = null; pl.setAttribute('aria-label', 'Play sample: ' + title); pl.innerHTML = PLAY; document.getElementById('ds-a-live').textContent = 'Paused'; return; }}
    pl.setAttribute('aria-label', 'Pause sample: ' + title); pl.innerHTML = PAUSE; document.getElementById('ds-a-live').textContent = 'Playing';
    pl._t = pl._t || 0;
    pl._timer = setInterval(function () {{
      pl._t = Math.min(38, pl._t + 1); var pct = Math.round(pl._t / 38 * 100);
      bar.setAttribute('aria-valuenow', pct); bar.setAttribute('aria-valuetext', fmt(pl._t) + ' of 0:38'); bar.firstElementChild.style.width = pct + '%'; time.textContent = fmt(pl._t) + ' / 0:38';
      if (pl._t >= 38) {{ clearInterval(pl._timer); pl._timer = null; pl._t = 0; pl.setAttribute('aria-label', 'Play sample: ' + title); pl.innerHTML = PLAY; document.getElementById('ds-a-live').textContent = 'Finished'; }}
    }}, 1000);
  }}
}});
var PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"></path></svg>';
var PAUSE = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"></path></svg>';
</script>
</body></html>'''
out = SITE / 'design-system' / 'index.html'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding='utf-8')
print('showcase:', out, len(SECTIONS), 'sections')
