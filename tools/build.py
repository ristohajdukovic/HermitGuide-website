#!/usr/bin/env python3
"""Export the Hermit Guide design-canvas pages (*.dc.html) into a static website in ./site,
in English (/) and German (/de/).

Usage:  python3 tools/build.py            (then: python3 tools/prerender.py)
Config: site.config.json
"""
import json, os, re, shutil, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(os.environ.get('HG_SRC', ROOT / 'src'))      # overridable for the review preview (tools/build_preview.py)
OUT = Path(os.environ.get('HG_OUT', ROOT / 'site'))
CFG = json.loads((ROOT / 'site.config.json').read_text())
# links inherit their colour; the stylesheet owns this reset when it defines it with zero specificity (then hover/focus
# colours of link components such as .btn-red are not overridden). Older stylesheets get the previous inline reset.
LINK_RESET = '' if ':where(a){color:inherit}' in (SRC / 'css/site.css').read_text() else 'a{color:inherit}a:hover{color:inherit}'
SITE = CFG['site_url'].rstrip('/')
DE = json.loads((SRC / 'i18n/de.json').read_text(encoding='utf-8'))
LANGS = {'en': '', 'de': '/de'}  # language -> URL prefix

# canvas page  ->  (url path, page script name)
PAGES = {
    'PM-Home': ('/', 'home'),
    'PM-Tours': ('/tours/', 'tours'),
    'PM-Tour-Imperial-Vienna': ('/tours/imperial-vienna/', 'tour-imperial-vienna'),
    'PM-Cities': ('/cities/', 'cities'),
    'PM-City-Vienna': ('/cities/vienna/', 'city-vienna'),
    'PM-How': ('/how-it-works/', 'how-it-works'),
    'PM-Stories': ('/stories/', 'stories'),
    'PM-FAQ': ('/help/', 'help'),
    'PM-About': ('/about/', 'about'),
    'PM-Press': ('/press/', 'press'),
    'PM-Partner': ('/partners/', 'partners'),
    'PM-Contact': ('/contact/', 'contact'),
    'PM-Privacy': ('/privacy/', 'privacy'),
    'PM-Terms': ('/terms/', 'terms'),
    'PM-Imprint': ('/imprint/', 'imprint'),
    'PM-GetApp': ('/get-app/', 'get-app'),
}
# content-driven builds (tools/content/generate.py) write the page registry next to the generated canvas pages:
# every static page plus one page per published tour and destination. Without it, the list above is used.
REGISTRY = SRC / 'canvas' / 'pages.json'
if REGISTRY.exists():
    PAGES = {n: (p['path'], p['script']) for n, p in json.loads(REGISTRY.read_text(encoding='utf-8'))['pages'].items()}
TITLES = {  # pages whose canvas file has no SEO title/description of its own
    'PM-Home': ('Hermit Guide — GPS self-guided walking audio tours',
                'Self-guided GPS walking audio tours. Stories where they happened, and between the stops too. Ask your guide, take detours and walk at your own pace. Start in Vienna.'),
    'PM-FAQ': ('Help and FAQ — Hermit Guide',
               'Answers about Hermit Guide self-guided audio walking tours in Vienna: how it works, offline use, prices, and how to reach support on WhatsApp or email.'),
}
# canvas URLs of the Hermit Walk illustration (placeholder + uploaded blob) -> site asset
HW_ART = ('__HW_ART__', '/_blob/dd7bf3e1fe878e7cd01bf0a0cc4cdda5', '/_blob/5020b519fdf0ad78a6e92fb08615cc73')
LOGO_BLOBS = ('/_blob/f6d2cc9449ef749007c3cc0f6ff7d0ec', '/_blob/772d5becbd8ed4de3e480e780a5aaabc')
ATTRS = ('aria-label', 'alt', 'placeholder', 'title', 'data-offline', 'data-l')
OFFLINE_MSG = 'This form is not connected yet. Please write to us by email for now.'


def tr(text, lang):
    """Translate one string (exact match); unknown strings stay as they are."""
    if lang == 'en':
        return text
    return DE['html'].get(text, text)


def translate_markup(body, lang):
    if lang == 'en':
        return body
    def text_node(m):
        raw = m.group(1)
        s = html.unescape(raw)
        core = s.strip()
        t = DE['html'].get(core)
        if t is None:
            return m.group(0)
        lead = s[:len(s) - len(s.lstrip())]
        trail = s[len(s.rstrip()):]
        return '>' + lead + html.escape(t, quote=False) + trail + '<'
    def attr(m):
        t = DE['html'].get(html.unescape(m.group(2)))
        return m.group(0) if t is None else f' {m.group(1)}="{html.escape(t)}"'
    parts = re.split(r'(<style.*?</style>|<script.*?</script>)', body, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'>([^<>]+)<', text_node, parts[i])
        parts[i] = re.sub(r'\s(%s)="([^"]*)"' % '|'.join(ATTRS), attr, parts[i])
    return ''.join(parts)


def translate_js(js, lang):
    if lang == 'en':
        return js
    for en, de in sorted(DE['js'].items(), key=lambda kv: -len(kv[0])):
        de_lit = de.replace('\\', '\\\\')
        js = js.replace("'" + en + "'", "'" + de_lit.replace("'", "\\'") + "'")
        js = js.replace('"' + en + '"', '"' + de_lit.replace('"', '\\"') + '"')
    # the browser-voice demo reads German on German pages
    js = js.replace("u.lang = 'en-GB'", "u.lang = 'de-AT'")
    js = js.replace('/en-GB/i.test(x.lang)', '/^de/i.test(x.lang)').replace('/^en/i.test(x.lang)', '/^de/i.test(x.lang)')
    return js


def link_map(text, prefix):
    def rep(m):
        page, anchor = m.group(1), m.group(2) or ''
        return prefix + PAGES['PM-' + page][0] + anchor
    return re.sub(r'PM-([A-Za-z0-9-]+)\.dc\.html(#[\w-]+)?', rep, text)


def real_forms(tpl, kind):
    """Static canvas forms -> real <form> elements (endpoint optional, see site.config.json)."""
    action = CFG.get('form_endpoint', '')
    def rep(m):
        label, body = m.group(1), m.group(2)
        body = body.replace('<button type="button" class="btn btn-red">', '<button type="submit" class="btn btn-red">')
        body = re.sub(r'<span class="ct-ph"><span class="ph">\[form sends to … email\]</span></span>', '', body)
        body = body.replace('type="email"', 'type="email" required')
        body = re.sub(r'(<textarea [^>]*)>', r'\1 required>', body)
        body = re.sub(r'(<input id="[a-z]+-name" [^>]*)>', r'\1 required>', body)
        body += f'<p class="cf-msg" role="status" hidden data-offline="{OFFLINE_MSG}"></p>'
        return (f'<form class="cform" aria-label="{label}" data-form="{kind}" method="post" action="{action}">'
                f'<input type="hidden" name="form" value="{kind}">{body}</form>')
    return re.sub(r'<div class="cform" role="form" aria-label="([^"]*)">(.*?<div class="cf-actions">.*?</div>)</div>', rep, tpl, flags=re.S)


def qr_svg(url):
    import qrcode
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    d = ''.join(f'M{x} {y}h1v1h-1z' for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return n, d


def head(lang, title, desc, path, extra=''):
    url = SITE + LANGS[lang] + path
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{p}{path}">\n' for l, p in LANGS.items())
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{path}">\n'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>/* review switch: ?font=one shows the one-font version, ?font=original goes back (kept while browsing) */try{{var f=new URLSearchParams(location.search).get('font');if(f)sessionStorage.setItem('hg-font',f);if(sessionStorage.getItem('hg-font')==='one')document.documentElement.classList.add('one-font')}}catch(e){{}}</script>
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
{alts}<meta property="og:type" content="website">
<meta property="og:site_name" content="Hermit Guide">
<meta property="og:locale" content="{'de_AT' if lang == 'de' else 'en_GB'}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3E8D4">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/courier-prime-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/fonts.css">
<link rel="stylesheet" href="/assets/css/site.css">
<style>body{{margin:0}}{LINK_RESET}</style>{extra}
</head>
'''


LANG_NAMES = {'en': ('EN', 'English'), 'de': ('DE', 'Deutsch')}


def lang_switch(body, lang, path):
    """Rebuild every language switcher (header, menu, footer) for this page and language:
    both languages always visible, the current one marked, each linking to the same page."""
    def rep(m):
        cls, kind = m.group(1), m.group(2)
        links = ''
        for l, (code, name) in LANG_NAMES.items():
            cur = ' aria-current="true"' if l == lang else ''
            text, label = (code, f' aria-label="{name}"') if kind == 'hdr' else (name, '')
            links += f'<a href="{LANGS[l]}{path}" lang="{l}" hreflang="{l}"{label}{cur}>{text}</a>'
        group = 'Sprache' if lang == 'de' else 'Language'
        return f'<div class="{cls}" role="group" aria-label="{group}" data-ls="{kind}">{links}</div>'
    return re.sub(r'<div class="(lang-sw[^"]*)" role="group" aria-label="[^"]*" data-ls="(\w+)">.*?</div>', rep, body)


def store_links(body, lang):
    """Store badges: real store URLs once they exist (site.config.json), otherwise the Get the app page."""
    fallback = LANGS[lang] + '/get-app/'
    body = body.replace('href="#app-store"', f'href="{CFG.get("app_store_url") or fallback}"')
    return body.replace('href="#google-play"', f'href="{CFG.get("play_store_url") or fallback}"')


BOARD_DE = {'city': 'WIEN', 'cta': ['JETZT', 'ENTDECKEN']}


def board_de(body):
    """German split-flap departure board (the canvas board is English)."""
    import random
    rnd = random.Random(7)
    abc = 'ABCDEFGHIKLMNOPRSTUVWZ'
    tiles = ''
    for i, ch in enumerate(BOARD_DE['city']):
        a, b, c = rnd.sample([x for x in abc if x != ch], 3)
        seq_t, seq_b = [ch, a, b, c], [a, b, c, ch]
        tiles += (f'<span class="sf sf-xl fx" style="--i:{i}"><span class="h t"><b>{ch}</b></span><span class="h u"><b>{ch}</b></span>'
                  + ''.join(f'<span class="h t ft ft{k}"><b>{x}</b></span>' for k, x in enumerate(seq_t))
                  + ''.join(f'<span class="h u fb fb{k}"><b>{x}</b></span>' for k, x in enumerate(seq_b)) + '</span>')
    word = lambda w: '<span class="sfw">' + ''.join(f'<span class="sf sf-m"><b>{ch}</b></span>' for ch in w) + '</span>'
    live = (f'<span class="depb-row" aria-hidden="true"><span class="sfl"><span class="sfw">{tiles}</span></span>'
            f'<span class="sfl">{"".join(word(w) for w in BOARD_DE["cta"])}</span></span>')
    body = re.sub(r'(<a class="depb-e live"[^>]*>\n)<span class="depb-row".*?(\n</a>)', lambda m: m.group(1) + live + m.group(2), body, flags=re.S)
    return body


def build_page(name, lang, qr):
    path, slug = PAGES[name]
    prefix = LANGS[lang]
    # a content-driven build renders each locale separately (canvas/<lang>/); static UI text is still translated below
    localized = SRC / 'canvas' / lang / f'{name}.dc.html'
    localized = localized if lang != 'en' and localized.exists() else None
    raw = (localized or SRC / 'canvas' / f'{name}.dc.html').read_text(encoding='utf-8')
    raw = link_map(raw, prefix)
    for blob in LOGO_BLOBS:
        raw = raw.replace(blob, '/assets/img/hermit-guide-icon.svg')
    for blob in HW_ART:
        raw = raw.replace(blob, '/assets/img/hermit-walk.svg')
    title = html.unescape(re.search(r'<title>(.*?)</title>', raw, re.S).group(1))
    m = re.search(r'<meta name="description" content="([^"]*)">', raw)
    desc = html.unescape(m.group(1)) if m else ''
    if name in TITLES:
        title, desc = TITLES[name]
    title, desc = tr(title, lang), tr(desc, lang)
    body = re.search(r'<x-dc>(.*)</x-dc>', raw, re.S).group(1)
    body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S).strip()
    qn, qd = qr
    body = re.sub(r'<svg class="qr-svg" viewBox="0 0 \d+ \d+"([^>]*)><path d="[^"]*"',
                  lambda mm: f'<svg class="qr-svg" viewBox="0 0 {qn} {qn}"{mm.group(1)}><path d="{qd}"', body)
    if name in ('PM-Contact', 'PM-Partner'):
        body = real_forms(body, 'contact' if name == 'PM-Contact' else 'partner')
    body = translate_markup(body, lang)
    if lang == 'de' and not localized:
        body = board_de(body)
    body = store_links(lang_switch(body, lang, path), lang)
    script = re.search(r'<script type="text/x-dc" data-dc-script data-props=\'([^\']*)\'>(.*?)</script>', raw, re.S)
    props = {k: v.get('default') for k, v in json.loads(script.group(1)).items() if not k.startswith('$')}
    js_name = slug + ('.de' if lang == 'de' else '')
    js = ("import { DCLogic, mount } from '../dc.js';\n" + translate_js(script.group(2).strip(), lang) +
          f"\n\nmount(Component, {json.dumps(props)});\n")
    (OUT / f'assets/js/pages/{js_name}.js').write_text(js, encoding='utf-8')
    extra = ''
    crumbs = re.search(r'<nav class="crumbs[^"]*"[^>]*data-hg-crumbs><ol>(.*?)</ol></nav>', body)
    if crumbs:   # Task 04: BreadcrumbList from the same trail the page shows (shared breadcrumb renderer only)
        trail = re.findall(r'<li>(?:<a href="([^"]*)">|<span aria-current="page">)(.*?)</(?:a|span)></li>', crumbs.group(1))
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": html.unescape(t), "item": SITE + (h or prefix + path)}
            for i, (h, t) in enumerate(trail, 1)]}
        extra += f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    if name == 'PM-Home':
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Organization", "name": "Hermit Guide", "url": SITE + '/',
             "logo": SITE + '/assets/img/icon-512.png',
             "address": {"@type": "PostalAddress", "addressLocality": "Vienna", "addressCountry": "AT"}},
            {"@type": "WebSite", "name": "Hermit Guide", "url": SITE + '/', "inLanguage": ["en", "de"]}]}
        extra += f'\n<script type="application/ld+json">{json.dumps(ld)}</script>'
    page = (head(lang, title, desc, path, extra) +
            f'<body>\n<div id="dc-root">\n{body}\n</div>\n'
            f'<template id="dc-tpl">\n{body}\n</template>\n'
            f'<script type="module" src="/assets/js/pages/{js_name}.js"></script>\n</body>\n</html>\n')
    rel = (prefix + path).strip('/')
    dest = OUT / rel / 'index.html' if rel else OUT / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding='utf-8')
    return SITE + prefix + path


def build_404(lang):
    prefix = LANGS[lang]
    about = (OUT / (prefix.strip('/') + '/about/index.html').lstrip('/')).read_text(encoding='utf-8')
    t = lambda s: html.escape(tr(s, lang), quote=False)
    nf_main = ('<main id="top"><section class="sec tours-top pg-hero" aria-labelledby="nf-h"><div class="wrap">'
               f'<div class="sbs-head pg-head"><span class="mono">{t("Error 404")}</span>'
               f'<h1 id="nf-h" class="serif d1">{t("You took a wrong turn.")}</h1>'
               f'<p class="lead">{t("This street doesn’t exist, but plenty of good ones do.")}</p>'
               f'<div class="hero-ctas pg-ctas"><a class="btn btn-red" href="{prefix}/">{t("Back to the start")}</a>'
               f'<a class="btn btn-line" href="{prefix}/tours/">{t("See our tours")}</a></div></div></div></section></main>')
    nf = re.sub(r'<main id="top">.*?</main>', lambda _: nf_main, about, flags=re.S)
    if 'data-hg-nav' in nf:   # Task 04: shared navigation — the 404 is no page of its own: language links go to each
        nf = lang_switch(nf, lang, '/')                       # language's home, and no link claims to be the current page
        nf = nf.replace(' aria-current="page"', '')
    nf = re.sub(r'<title>.*?</title>', f'<title>{t("Page not found — Hermit Guide")}</title>', nf)
    nf = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n', '', nf)
    nf = nf.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">')
    (OUT / (prefix.strip('/') + '/404.html').lstrip('/')).write_text(nf, encoding='utf-8')


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'assets/js/pages').mkdir(parents=True)
    for d in ('css', 'img', 'fonts'):
        (OUT / 'assets' / d).mkdir(parents=True, exist_ok=True)
    shutil.copy(SRC / 'css/site.css', OUT / 'assets/css/site.css')
    shutil.copy(SRC / 'css/fonts.css', OUT / 'assets/css/fonts.css')
    for f in sorted((SRC / 'js').glob('*.js')):     # dc.js, idiomorph.esm.js and the shared modules dc.js imports
        shutil.copy(f, OUT / 'assets/js' / f.name)
    for f in (SRC / 'img').iterdir():
        shutil.copy(f, OUT / 'assets/img' / f.name)
    shutil.copy(SRC / 'img/favicon.ico', OUT / 'favicon.ico')
    shutil.copy(SRC / 'components/hermit-walk/hermit-walk.svg', OUT / 'assets/img/hermit-walk.svg')
    for f in (SRC / 'fonts').iterdir():
        shutil.copy(f, OUT / 'assets/fonts' / f.name)

    qr = qr_svg(SITE + '/app')
    sitemap = [build_page(name, lang, qr) for lang in LANGS for name in PAGES]
    for lang in LANGS:
        build_404(lang)

    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    urls = ''.join(f'  <url><loc>{u}</loc></url>\n' for u in sitemap)
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    # /app is the QR-code target: point it at the app stores once the store links exist
    redirects = f"/app {CFG.get('app_redirect') or '/get-app/'} 302\n"
    if REGISTRY.exists():   # explicit redirects of archived tours (content records), for every language
        for r in json.loads(REGISTRY.read_text(encoding='utf-8')).get('redirects', []):
            redirects += ''.join(f"{LANGS[l]}{r['from']} {LANGS[l]}{r['to']} 301\n" for l in LANGS)
    (OUT / '_redirects').write_text(redirects)
    (OUT / '_headers').write_text(
        '/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n'
        '  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  X-Frame-Options: SAMEORIGIN\n'
        '/assets/*\n  Cache-Control: public, max-age=604800\n'
        '/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n'
        '# keep the temporary *.workers.dev address out of search results\n'
        'https://:worker.:subdomain.workers.dev/*\n  X-Robots-Tag: noindex\n'
        '# development pages: the component showcase and any review preview\n'
        '/design-system/*\n  X-Robots-Tag: noindex, nofollow\n/preview/*\n  X-Robots-Tag: noindex, nofollow\n')
    print(f'built {len(sitemap)} pages ({len(PAGES)} per language) + 404s into {OUT}')


if __name__ == '__main__':
    build()
