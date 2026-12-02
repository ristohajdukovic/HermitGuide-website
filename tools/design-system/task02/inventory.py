"""Task 02 component inventory: rendered styles per component selector, pages, variants, targets and names."""
import json, sys
from collections import defaultdict
from playwright.sync_api import sync_playwright
BASE = sys.argv[1]  # e.g. http://localhost:8772  (default site) or .../preview
PAGES = ['/', '/tours/', '/tours/imperial-vienna/', '/cities/', '/cities/vienna/', '/how-it-works/', '/stories/', '/help/', '/about/', '/press/', '/partners/', '/contact/', '/get-app/', '/privacy/', '/terms/', '/imprint/']
COMP = {
 'button': '.btn', 'text button': '.linkbtn', 'search button': '.tsearch .go', 'menu button': '.menu-btn', 'filter open/close': '.fp-open,.fp-close',
 'audio play': '.pl, .hw-play, .tw-play, [class*=play]:is(button)', 'audio skip': '.sk', 'transcript toggle': '.tr-btn, [aria-controls*=tr]',
 'store badge': '.sbadge', 'lang switch link': '.lang-sw a', 'menu link': '.mnav a.ml', 'nav link': '.nav a', 'card stretched link': '.tc-link', 'arrow text link': '.kit-dl, .cc-go, .faq-all, .see-all a',
 'search input': '.tsearch input', 'text input': '.cform input:not([type=checkbox])', 'textarea': '.cform textarea', 'select': 'select',
 'checkbox': 'input[type=checkbox]', 'filter option': 'button.fo, .fo', 'consent': '.cf-check',
 'pill': '.pill', 'pill solid': '.pill-solid', 'story tag': '.pmc-tag', 'status pill (story)': '.pmc-soon', 'stamp badge': '.stamp-badge', 'free badge': '.rt-free', 'soon text': '.lc-soon, .hw-soon, .depb-k', 'filter count': '.fo-s, .fo-n',
 'tour card': '.tourcard', 'catalogue stamp card': 'a.lc, .lc', 'story card': '.pmc', 'info card (hw)': '.hw-card', 'contact card': '.ct-card', 'side card': '.side-card', 'team card': '.team-card', 'get-app card': '.ga-card', 'kit card': '.kit > li', 'about column': '.ab-col', 'compare cards': '.tw-a, .tw-b', 'wavy card': '.wavy', 'box': '.box',
 'section head': '.sec-head, .sbs-head, .tours-head, .pg-head, .faqp-head', 'kicker': '.sec-head .mono, .sbs-head > .mono, .pg-head .mono, .tours-head .mono', 'h1': '.d1', 'h2': '.d2', 'h3': '.d3', 'lead': '.lead',
 'breadcrumbs': '.crumbs', 'facts': '.tc-facts, .kv', 'price': '.price', 'duration line': '.lc-len',
 'accordion (faq)': '.faq details', 'accordion summary': '.faq summary', 'filter group': '.fg', 'legal toc': '.lg-toc',
 'comparison table': '.cmpt', 'info table': '.lg-tbl', 'phone player': '.np', 'sample player': '.hw-sample, .hw-samples > li',
 'feature icon': '.stico', 'icon svg in button': '.btn svg',
}
PROPS = ['height','minHeight','paddingTop','paddingLeft','borderRadius','borderTopWidth','borderTopColor','backgroundColor','color','fontSize','fontWeight','fontFamily','lineHeight','letterSpacing','textTransform','gap','boxShadow','textDecorationLine']
JS = """([sel, props]) => [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && !e.closest('[hidden],.sr,.mnav:not(.open)') }).slice(0, 40).map(e => {
  const c = getComputedStyle(e), r = e.getBoundingClientRect();
  const sig = props.map(p => p === 'fontFamily' ? c.fontFamily.split(',')[0].replace(/"/g,'') : (p==='height'? Math.round(r.height)+'px' : c[p])).join('|');
  const clickable = e.matches('a,button,input,select,textarea,summary,[role=button]');
  const name = clickable ? (e.getAttribute('aria-label') || e.labels?.[0]?.textContent || e.textContent || e.getAttribute('placeholder') || '').trim().slice(0, 30) : '';
  return {cls: (typeof e.className === 'string' ? e.className : '').trim().split(/\\s+/).slice(0, 3).join('.'), sig, w: Math.round(r.width), h: Math.round(r.height), clickable, name, exp: e.getAttribute('aria-expanded'), inline: e.getAttribute('style') || ''}; })"""
res = defaultdict(lambda: {'pages': set(), 'n': 0, 'sigs': defaultdict(lambda: {'n': 0, 'ex': set()}), 'small': set(), 'noname': set(), 'inline': set()})
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        for lang in ('', '/de'):
            for u in PAGES:
                pg.goto(BASE + lang + u); pg.wait_for_timeout(250)
                for comp, sel in COMP.items():
                    for o in pg.evaluate(JS, [sel, PROPS]):
                        d = res[comp]; d['pages'].add(u); d['n'] += 1
                        s = d['sigs'][f"{w}:{o['cls']}:{o['sig']}"]; s['n'] += 1; s['ex'].add(lang + u)
                        if o['clickable'] and (o['h'] < 24 or o['w'] < 24): d['small'].add(f"{o['cls']} {o['w']}x{o['h']} {lang}{u}@{w}")
                        if o['clickable'] and not o['name']: d['noname'].add(f"{o['cls']} {lang}{u}")
                        if o['inline']: d['inline'].add(o['inline'][:50])
        pg.close()
    b.close()
out = {k: {'pages': sorted(v['pages']), 'n': v['n'], 'variants': {s: {'n': x['n'], 'ex': sorted(x['ex'])[:3]} for s, x in v['sigs'].items()}, 'small': sorted(v['small'])[:8], 'noname': sorted(v['noname'])[:8], 'inline': sorted(v['inline'])[:8]} for k, v in res.items()}
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for k in COMP:
    v = out.get(k)
    if not v: print(f'{k:24} (not found)'); continue
    print(f"{k:24} n={v['n']:4} pages={len(v['pages']):2} variants={len(v['variants']):3} small={len(v['small'])} noname={len(v['noname'])} inline={len(v['inline'])}")
