#!/usr/bin/env python3
"""Export the Hermit Guide design-canvas pages (*.dc.html) into a static website in ./site.

Usage:  python3 tools/build.py            (then: python3 tools/prerender.py)
Config: site.config.json  ->  {"site_url": "https://www.example.com"}
"""
import json, re, shutil, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
OUT = ROOT / 'site'
CFG = json.loads((ROOT / 'site.config.json').read_text())
SITE = CFG['site_url'].rstrip('/')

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
}
TITLES = {  # pages whose canvas file has no SEO title/description of its own
    'PM-Home': ('Hermit Guide — GPS self-guided walking audio tours',
                'Self-guided GPS walking audio tours. Stories where they happened, and between the stops too. Ask your guide, take detours and walk at your own pace. Start in Vienna.'),
    'PM-FAQ': ('Help and FAQ — Hermit Guide',
               'Answers about Hermit Guide self-guided audio walking tours in Vienna: how it works, offline use, prices, and how to reach support on WhatsApp or email.'),
}
LOGO_BLOB = '/_blob/f6d2cc9449ef749007c3cc0f6ff7d0ec'
CSS_BLOB = re.compile(r'/_blob/[0-9a-f]{32}')


def link_map(text):
    def rep(m):
        page, anchor = m.group(1), m.group(2) or ''
        return PAGES['PM-' + page][0] + anchor
    return re.sub(r'PM-([A-Za-z-]+)\.dc\.html(#[\w-]+)?', rep, text)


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
        body += ('<p class="cf-msg" role="status" hidden '
                 'data-offline="This form is not connected yet. Please write to us by email for now."></p>')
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


def head(name, title, desc, path, extra=''):
    url = SITE + path
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Hermit Guide">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3E8D4">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/courier-prime-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/fonts.css">
<link rel="stylesheet" href="/assets/css/site.css">
<style>body{{margin:0}}a{{color:inherit}}a:hover{{color:inherit}}</style>{extra}
</head>
'''


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'assets/js/pages').mkdir(parents=True)
    for d in ('css', 'img', 'fonts'):
        (OUT / 'assets' / d).mkdir(parents=True, exist_ok=True)
    # static assets
    shutil.copy(SRC / 'css/site.css', OUT / 'assets/css/site.css')
    shutil.copy(SRC / 'css/fonts.css', OUT / 'assets/css/fonts.css')
    shutil.copy(SRC / 'js/dc.js', OUT / 'assets/js/dc.js')
    shutil.copy(ROOT / 'node_modules/idiomorph/dist/idiomorph.esm.js', OUT / 'assets/js/idiomorph.esm.js')
    for f in (SRC / 'img').iterdir():
        shutil.copy(f, OUT / 'assets/img' / f.name)
    shutil.copy(SRC / 'img/favicon.ico', OUT / 'favicon.ico')
    for f in (SRC / 'fonts').iterdir():
        shutil.copy(f, OUT / 'assets/fonts' / f.name)

    qn, qd = qr_svg(SITE + '/app')
    sitemap = []
    for name, (path, slug) in PAGES.items():
        raw = (SRC / 'canvas' / f'{name}.dc.html').read_text(encoding='utf-8')
        raw = link_map(raw).replace(LOGO_BLOB, '/assets/img/hermit-guide-logo.png')
        title = re.search(r'<title>(.*?)</title>', raw, re.S).group(1)
        m = re.search(r'<meta name="description" content="([^"]*)">', raw)
        desc = html.unescape(m.group(1)) if m else ''
        if name in TITLES:
            title, desc = TITLES[name]
        title = html.unescape(title)
        body = re.search(r'<x-dc>(.*)</x-dc>', raw, re.S).group(1)
        body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S).strip()
        body = re.sub(r'<svg class="qr-svg" viewBox="0 0 \d+ \d+"([^>]*)><path d="[^"]*"',
                      lambda mm: f'<svg class="qr-svg" viewBox="0 0 {qn} {qn}"{mm.group(1)}><path d="{qd}"', body)
        if name in ('PM-Contact', 'PM-Partner'):
            body = real_forms(body, 'contact' if name == 'PM-Contact' else 'partner')
        script = re.search(r'<script type="text/x-dc" data-dc-script data-props=\'([^\']*)\'>(.*?)</script>', raw, re.S)
        props = {k: v.get('default') for k, v in json.loads(script.group(1)).items() if not k.startswith('$')}
        js = ("import { DCLogic, mount } from '../dc.js';\n" + script.group(2).strip() +
              f"\n\nmount(Component, {json.dumps(props)});\n")
        (OUT / f'assets/js/pages/{slug}.js').write_text(js, encoding='utf-8')
        extra = ''
        if name == 'PM-Home':
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "Organization", "name": "Hermit Guide", "url": SITE + '/',
                 "logo": SITE + '/assets/img/hermit-guide-logo.png',
                 "address": {"@type": "PostalAddress", "addressLocality": "Vienna", "addressCountry": "AT"}},
                {"@type": "WebSite", "name": "Hermit Guide", "url": SITE + '/'}]}
            extra = f'\n<script type="application/ld+json">{json.dumps(ld)}</script>'
        page = (head(name, title, desc, path, extra) +
                f'<body>\n<div id="dc-root">\n{body}\n</div>\n'
                f'<template id="dc-tpl">\n{body}\n</template>\n'
                f'<script type="module" src="/assets/js/pages/{slug}.js"></script>\n</body>\n</html>\n')
        dest = OUT / path.strip('/') / 'index.html' if path != '/' else OUT / 'index.html'
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding='utf-8')
        sitemap.append(SITE + path)

    # 404 page, built from the About page shell
    about = (OUT / 'about/index.html').read_text(encoding='utf-8')
    nf_main = ('<main id="top"><section class="sec tours-top pg-hero" aria-labelledby="nf-h"><div class="wrap">'
               '<div class="sbs-head pg-head"><span class="mono">Error 404</span>'
               '<h1 id="nf-h" class="serif d1">You took a wrong turn.</h1>'
               '<p class="lead">This street doesn’t exist, but plenty of good ones do.</p>'
               '<div class="hero-ctas pg-ctas"><a class="btn btn-red" href="/">Back to the start</a>'
               '<a class="btn btn-line" href="/tours/">See our tours</a></div></div></div></section></main>')
    nf = re.sub(r'<main id="top">.*?</main>', lambda _: nf_main, about, flags=re.S)
    nf = re.sub(r'<title>.*?</title>', '<title>Page not found — Hermit Guide</title>', nf)
    nf = re.sub(r'<link rel="canonical"[^>]*>\n', '', nf).replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">')
    (OUT / '404.html').write_text(nf, encoding='utf-8')

    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    urls = ''.join(f'  <url><loc>{u}</loc></url>\n' for u in sitemap)
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    # /app is the QR-code target: point it at the app stores once the store links exist
    (OUT / '_redirects').write_text(f"/app {CFG.get('app_redirect', '/#get-app')} 302\n")
    (OUT / '_headers').write_text(
        '/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n'
        '  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  X-Frame-Options: SAMEORIGIN\n'
        '/assets/*\n  Cache-Control: public, max-age=604800\n'
        '/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n'
        '# keep the temporary *.workers.dev address out of search results\n'
        'https://:worker.:subdomain.workers.dev/*\n  X-Robots-Tag: noindex\n')
    print(f'built {len(PAGES)} pages + 404 into {OUT}')


if __name__ == '__main__':
    build()
