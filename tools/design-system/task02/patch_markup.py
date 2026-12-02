"""Task 02 markup changes on next/canvas pages (static inline presentation styles -> classes, consent block, price a11y, fact order)."""
import re, glob, json
from collections import Counter
D = '/home/claude/hermitguide-website/next/'
C = Counter()
for f in sorted(glob.glob(D + 'canvas/*.dc.html')):
    s = open(f).read(); o = s
    def sub(pat, rep, key, flags=0):
        global s
        s2, k = re.subn(pat, rep, s, flags=flags); C[key] += k; s = s2
    sub(r'<div class="cf-f full cf-check">', '<div class="cf-consent">', 'consent block')
    sub(r'(<svg class="stico"[^>]*?) style="transform: rotate\(([-\d.]+deg)\);"', r'\1 style="--tilt:\2"', 'stamp icon tilt -> --tilt')
    sub(r'<span style="display: flex; flex-direction: column; gap: 1px;"><span style="font-weight: 700; font-size: 17px;">\{\{r\.title\}\}</span><span class="mono" style="font-size: 11px;">\{\{r\.sub\}\}</span></span>',
        '<span class="tres-txt"><span class="tres-t">{{r.title}}</span><span class="mono tres-s">{{r.sub}}</span></span>', 'search result inline styles')
    sub(r'<p style="padding: 10px 12px; font-size: 15px;">', '<p class="tpop-empty">', 'search empty-state inline style')
    sub(r'<p class="lead" style="max-width: 540px;">', '<p class="lead">', 'hero lead max-width -> .hero-copy .lead')
    sub(r'<div class="wrap two faq-two" style="align-items: start;">', '<div class="wrap two faq-two">', 'faq-two inline')
    sub(r'<section class="hero( hero-full)?" ([^>]*?)style="position: relative;"', r'<section class="hero\1" \2', 'hero position inline')
    sub(r'<section class="hero( hero-full)?" ([^>]*?) >', r'<section class="hero\1" \2>', 'tidy')
    sub(r'<div style="position: relative;"><div class="phone hero-ph">', '<div class="hero-media"><div class="phone hero-ph">', 'hero media wrapper')
    sub(r'<div style="display: flex; flex-direction: column; gap: 12px;"><h1', '<div class="head-stack"><h1', 'tours head stack')
    sub(r'<div style="display: flex; flex-direction: column; gap: 12px;"><span class="mono">', '<div class="head-stack"><span class="mono">', 'home tours head stack')
    sub(r'<div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center;">', '<div class="kick-row">', 'kicker row')
    # previous price is announced, not only struck through
    sub(r'<s>(€[\d.,]+)</s>', r'<s><span class="sr">Previous price: </span>\1</s>', 'previous price label')
    # catalogue card: duration before price (product order), price stays right-aligned
    sub(r'<div class="lc-foot"><span class="price">(.*?</s>)</span><span class="mono lc-len">(.*?)</span></div>',
        r'<div class="lc-foot"><span class="mono lc-len">\2</span><span class="price">\1</span></div>', 'lc-foot order')
    # featured card facts: languages and preview before the purchase unit (companion)
    sub(r'(<div><dt>Companion</dt><dd>[^<]*</dd></div>)\s*(<div><dt>Audio</dt><dd>[^<]*</dd></div>)\s*(<div><dt>Before you buy</dt><dd>[^<]*</dd></div>)',
        r'\2\n\3\n\1', 'facts order')
    if s != o: open(f, 'w').write(s)
for k, v in C.items(): print(f'{v:4}  {k}')
# German for the new screen-reader text
p = D + 'i18n/de.json'; de = json.load(open(p))
de['html'].setdefault('Previous price:', 'Bisheriger Preis:')
open(p, 'w').write(json.dumps(de, ensure_ascii=False, indent=1) + '\n')
