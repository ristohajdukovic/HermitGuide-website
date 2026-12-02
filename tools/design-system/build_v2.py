#!/usr/bin/env python3
"""Build site-v2.css: the consolidated design system.

Steps (every step is checked afterwards by a computed-style diff on all pages):
 1. parse the current stylesheet (pm.css)
 2. drop dead rules: selectors whose class/id exists nowhere in the page sources, scripts or build
 3. drop shadowed declarations: a later rule with the same selector, a media context that covers this one
    and the same property always wins, so the earlier declaration never applies
 4. consolidate breakpoints to four tiers (560 / 720 / 980 / 1180)
 5. design fixes (documented in DESIGN.v2.md): labels, pills, contrast, touch targets, specificity
 6. tokens: one :root block; literal values that equal a token are written as var(--token)
 7. reorder into sections (tokens, base, typography, layout, components, pages, utilities) without ever
    changing the order of two rules that can style the same element with the same specificity
 8. merge blocks of the same selector where that cannot change the cascade
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, '/home/claude/ds')
from cssparse import parse
from selx import split_list, for_matching, specificity

import subprocess
# source: the pre-consolidation stylesheet (commit 9dae67a), read from git history
_SRC_TEXT = subprocess.run(['git', 'show', '9dae67a:src/css/site.css'], capture_output=True, text=True, check=True, cwd=Path(__file__).resolve().parents[2]).stdout
class _Src:
    def read_text(self): return _SRC_TEXT
SRC = _Src()
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ds/site-v2.css')
MATCH = json.loads(Path('/home/claude/ds/matches.json').read_text())
SUPER_MAP = json.loads(Path('/home/claude/ds/superset_map.json').read_text())
SUPER = json.loads(Path('/home/claude/ds/matches_super.json').read_text())
DEAD = set(json.loads(Path('/home/claude/ds/dead.json').read_text()))
LOG = defaultdict(list)

# ------------------------------------------------------------------ tokens
TOKENS = [
    ('Brand palette (unchanged values)', [
        ('--paper', '#F3E8D4'), ('--paper-2', '#EADBBF'), ('--card', '#FBF6EC'), ('--line', '#DCCDB0'),
        ('--navy', '#1B2440'), ('--navy-2', '#232E52'), ('--navy-3', '#2D3961'), ('--ink', '#1B2440'), ('--text', '#2F3651'),
        ('--muted', '#5F5848'), ('--red', '#D2452F'), ('--red-ink', '#A9351F'), ('--red-btn', '#C13F29'), ('--mint', '#94D7C2'),
        ('--teal', '#2C8A74'), ('--mustard', '#E9B24C'), ('--blush', '#F2D0C3'), ('--tile', '#3E5BA6'), ('--sky', '#D3EAE5'),
    ]),
    ('Supporting brand values already in use (named, not new)', [
        ('--cream-hi', '#FFF7EE'), ('--cream-2', '#FFF8EC'), ('--red-on-dark', '#FF8D76'), ('--postmark', '#33458A'),
        ('--amber', '#E2AB4E'), ('--tick', '#2F7D6D'), ('--mustard-ink', '#8A6410'), ('--muted-light', '#8F8574'),
    ]),
    ('Semantic colour roles', [
        ('--color-bg', 'var(--paper)'), ('--color-bg-alt', 'var(--paper-2)'), ('--color-bg-dark', 'var(--navy)'),
        ('--color-surface', 'var(--card)'), ('--color-surface-raised', 'var(--cream-2)'),
        ('--color-text', 'var(--text)'), ('--color-heading', 'var(--ink)'), ('--color-text-muted', 'var(--muted)'),
        ('--color-text-on-dark', 'var(--card)'), ('--color-text-on-dark-muted', 'rgba(251,246,236,.8)'),
        ('--color-border', 'var(--line)'), ('--color-border-strong', 'var(--navy)'), ('--color-border-on-dark', 'rgba(251,246,236,.18)'),
        ('--color-action', 'var(--red-btn)'), ('--color-action-text', 'var(--cream-hi)'), ('--color-action-secondary', 'var(--navy)'),
        ('--color-link', 'var(--red-ink)'), ('--color-label', 'var(--muted)'), ('--color-label-accent', 'var(--red-ink)'),
        ('--color-focus', 'var(--red)'), ('--color-success', 'var(--teal)'), ('--color-warning', 'var(--mustard-ink)'),
        ('--color-error', 'var(--red-ink)'), ('--color-hand', 'var(--tile)'),
    ]),
    ('Typography: families', [
        ('--font-sans', "'Plus Jakarta Sans',ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif"),
        ('--font-mono', "'Courier Prime','Courier New',monospace"),
        ('--font-hand', "'Caveat',cursive"),
    ]),
    ('Typography: roles (size / line height / tracking)', [
        ('--fs-display', 'clamp(40px,3.4vw + 24px,72px)'), ('--lh-display', '1.04'), ('--ls-display', '-.02em'),
        ('--fs-h2', 'clamp(32px,1.9vw + 24px,48px)'), ('--lh-h2', '1.08'), ('--ls-h2', '-.02em'),
        ('--fs-h3', 'clamp(24px,.6vw + 20px,28px)'), ('--lh-h3', '1.2'), ('--ls-h3', '-.01em'),
        ('--fs-h3-lg', '36px'), ('--fs-h4', '20px'), ('--lh-h4', '26px'),
        ('--fs-lead', 'clamp(18px,.3vw + 17px,20px)'), ('--lh-lead', '1.5'),
        ('--fs-body', '17px'), ('--lh-body', '24px'),
        ('--fs-body-sm', '15px'), ('--lh-body-sm', '22px'),
        ('--fs-caption', '13px'), ('--lh-caption', '18px'),
        ('--fs-label', '12px'), ('--fs-label-sm', '11px'), ('--fs-label-lg', '13px'), ('--lh-label', '16px'), ('--ls-label', '.08em'),
        ('--fs-button', '15px'), ('--lh-button', '20px'),
        ('--fw-regular', '400'), ('--fw-medium', '500'), ('--fw-semibold', '600'), ('--fw-bold', '700'), ('--fw-heavy', '800'),
    ]),
    ('Spacing scale', [
        ('--space-3xs', '2px'), ('--space-2xs', '4px'), ('--space-xs', '8px'), ('--space-sm', '12px'), ('--space-md', '16px'),
        ('--space-lg', '24px'), ('--space-xl', '32px'), ('--space-2xl', '48px'), ('--space-3xl', '64px'),
        ('--gap-icon', 'var(--space-xs)'), ('--gap-inline', 'var(--space-sm)'), ('--gap-buttons', 'var(--space-sm)'),
        ('--gap-cards', 'var(--space-lg)'), ('--gap-grid', 'var(--space-lg)'), ('--pad-card', '28px'),
        ('--stack-heading', 'var(--space-md)'), ('--stack-content', 'var(--space-2xl)'),
        ('--section-y', '112px'), ('--section-y-tablet', '88px'), ('--section-y-phone', '72px'),
    ]),
    ('Layout', [
        ('--w-content', '1280px'), ('--w-narrow', '720px'), ('--w-wide', '1440px'),
        ('--gutter', '32px'), ('--gutter-tablet', '24px'), ('--gutter-phone', '16px'), ('--header-h', '69px'),
    ]),
    ('Shape', [
        ('--border', '1px'), ('--border-strong', '1.5px'), ('--radius-sm', '8px'), ('--radius-control', '14px'),
        ('--radius-card', '20px'), ('--radius-lg', '24px'), ('--radius-pill', '999px'),
        ('--shadow', '0 1px 2px rgba(27,36,64,.08),0 14px 34px rgba(27,36,64,.12)'),
        ('--shadow-lift', '0 2px 4px rgba(27,36,64,.08),0 22px 48px rgba(27,36,64,.18)'),
    ]),
    ('Motion', [
        ('--dur-fast', '.15s'), ('--dur-base', '.2s'), ('--dur-slow', '.3s'), ('--ease', 'ease'),
        ('--ease-out', 'cubic-bezier(.2,.8,.2,1)'), ('--transition-hover', 'transform var(--dur-base) var(--ease),box-shadow var(--dur-base) var(--ease)'),
    ]),
    ('Deprecated aliases (kept for markup that still uses them)', [
        ('--rc', 'var(--radius-card)'), ('--rs', 'var(--radius-control)'), ('--bw', 'var(--border-strong)'),
    ]),
]
FLAT = dict(kv for _, grp in TOKENS for kv in grp)
HEX_TOKENS = {v.upper(): k for k, v in FLAT.items() if re.fullmatch(r'#[0-9A-Fa-f]{6}', v) and k not in ('--ink',)}

# ------------------------------------------------------------------ 1. parse
R = parse(SRC.read_text())
rules = []
for r in R:
    rules.append(dict(r, decls=list(r['decls']), keep=True))

# ------------------------------------------------------------------ 2. dead rules
DEAD_EXTRA = re.compile(r'\.len-(?:bar|dots)\b')     # the removed length control (its class strings survive only in unused script)
for r in rules:
    if r['sel'].startswith('@'): continue
    parts = split_list(r['sel'])
    live = [p for p in parts if p not in DEAD and not DEAD_EXTRA.search(p)]
    if not live:
        r['keep'] = False; LOG['dead rules'].append(r['sel'])
    elif len(live) < len(parts):
        LOG['dead selector parts'] += [p for p in parts if p not in live]
        r['sel'] = ', '.join(live)

# ------------------------------------------------------------------ 3. shadowed declarations
def width_range(media):
    lo, hi = 0, 99999
    for m in re.finditer(r'\((min|max)-width:\s*(\d+)px\)', media or ''):
        if m.group(1) == 'min': lo = max(lo, int(m.group(2)))
        else: hi = min(hi, int(m.group(2)))
    return lo, hi

def other_conditions(media):
    return re.sub(r'\((?:min|max)-width:\s*\d+px\)', '', media or '').replace('@media', '').replace('and', '').replace('&', '').strip()

def covers(later_media, earlier_media):
    """Does the later rule apply everywhere the earlier one does?"""
    if not later_media: return True
    if other_conditions(later_media) != other_conditions(earlier_media) and other_conditions(later_media): return False
    a, b = width_range(earlier_media), width_range(later_media)
    return b[0] <= a[0] and b[1] >= a[1]

live_rules = [r for r in rules if r['keep'] and not r['sel'].startswith('@')]
latest = defaultdict(list)            # (sel, prop) -> [(index, media, important)]
for r in live_rules:
    for p, v, imp in r['decls']:
        latest[(r['sel'], p)].append((r['i'], r['media'], imp))
for r in live_rules:
    kept = []
    for p, v, imp in r['decls']:
        shadowed = any(j > r['i'] and covers(m, r['media']) and (imp2 or not imp) for j, m, imp2 in latest[(r['sel'], p)])
        if shadowed: LOG['shadowed declarations'].append(f"{r['media'] or ''} {r['sel']} {{{p}:{v}}}".strip())
        else: kept.append((p, v, imp))
    r['decls'] = kept
    if not kept: r['keep'] = False

# ------------------------------------------------------------------ 4. breakpoints: four tiers
BP = {'480': '560', '640': '720', '760': '720', '860': '980', '900': '980', '1080': '1180'}
# Task 01.1: card grids that went to one column at 640px move to the small-phone tier (560), not 720:
# at 641-720px the content is 609-687px wide and two columns of cards fit (one column made 660px-wide tour stamps)
GRID_640 = {'.lc-grid', '.tl-grid', '.hw-steps,.hw-tips,.hw-grid', '.team,.kit,.pm .ct-grid.four,.pr-logos', '.ga-grid'}
# three-column card grids that went to two columns at 1080px move to 980, not 1180: two columns at 1081-1180px
# made city stamps and kit cards about 520px wide; three columns of 285-355px fit there
GRID_1080 = {'.lc-grid', '.hw-grid', '.hw-samples', '.kit'}
for r in rules:
    if not r['media']: continue
    bp = dict(BP, **({'640': '560'} if r['sel'] in GRID_640 else {}), **({'1080': '980'} if r['sel'] in GRID_1080 else {}))
    new = re.sub(r'\(max-width:\s*(\d+)px\)', lambda m: f"(max-width:{bp.get(m.group(1), m.group(1))}px)", r['media'])
    if new != r['media']:
        LOG['breakpoints'].append(f"{r['media']} -> {new}  {r['sel']}"); r['media'] = new

# ------------------------------------------------------------------ 5. design fixes
def decl_set(r, prop, val, imp=False):
    r['decls'] = [(p, v, i) for p, v, i in r['decls'] if p != prop] + [(prop, val, imp)]

def find(sel, media=''):
    return [r for r in rules if r['keep'] and r['sel'] == sel and (r['media'] or '') == media]

# 5a. links inherit colour with zero extra specificity, so buttons need no !important
for r in find('.pm a'):
    r['sel'] = ':where(.pm) a'; LOG['specificity'].append('.pm a -> :where(.pm) a')
for r in find(':where(.pm) a'): pass
for r in rules:
    if not r['keep'] or r['sel'].startswith('@'): continue
    if r['sel'] in ('.btn-red', '.btn-navy', '.btn-line', '.night .btn-line', '.store', '.night .store', '.getapp .store', '.sbadge'):
        nd = []
        for p, v, imp in r['decls']:
            if imp and p == 'color': LOG['!important removed'].append(f"{r['sel']} {{{p}}}"); imp = False
            nd.append((p, v, imp))
        r['decls'] = nd
# 5b. functional labels: three sizes, one tracking
LABEL_SEL = re.compile(r'(\.mono\b|\.pill\b|-tag\b|\.pmc-soon|\.rt-free|\.hw-soon|\.soon\b|\.stamp-iss|\.stamp-facts dt|\.tc-facts dt|\.cmp-row dt|\.lg-tbl thead th|\.fo-s|\.faqp-gh|\.ft2-col h3|\.lg-sec h2 \.mono|td::before)')
for r in rules:
    if not r['keep'] or r['sel'].startswith('@') or not LABEL_SEL.search(r['sel']): continue
    nd = []
    for p, v, imp in r['decls']:
        if p == 'font-size' and v in ('10px', '10.5px', '11.5px'):
            LOG['labels'].append(f"{r['sel']} font-size {v} -> 11px"); v = 'var(--fs-label-sm)'
        if p == 'letter-spacing' and re.search(r'\.pill\b', r['sel']): pass   # pills keep .04em: the phone header pill must fit one line in German
        elif p == 'letter-spacing' and v in ('1px', '.5px', '1.5px', '2px', '.04em', '.06em', '.1em', '.07em', '.08em', '.12em', '.14em'):
            if v != '.08em': LOG['labels'].append(f"{r['sel']} letter-spacing {v} -> .08em")
            v = 'var(--ls-label)'
        nd.append((p, v, imp))
    r['decls'] = nd
# 5c. label roles (Task 01.1): decorative stamp/passport text may be 11px; functional labels are 12-13px.
#     Status and availability (Coming soon, Free, counts), category tags and swatch codes -> --fs-label (12px).
#     Pills (.pill, .pill-solid "Featured tour") keep 13px. Stamp issue lines ("Issued 2026") stay 11px.
ROLE_STATUS = {'.fo-s', '.pmc-soon', '.rt-free', '.hw-soon', '.stamp-badge', '.pmc-tag'}   # .sw .mono (hex codes in the press-kit preview thumbnail) stays 11px: decorative preview
for r in rules:
    if not r['keep'] or r['sel'].startswith('@'): continue
    parts = {x.strip() for x in r['sel'].split(',')}
    if parts and parts <= ROLE_STATUS and any(p == 'font-size' for p, _, _ in r['decls']):
        old_v = next(v for p, v, _ in r['decls'] if p == 'font-size')
        if old_v != 'var(--fs-label)':
            decl_set(r, 'font-size', 'var(--fs-label)'); LOG['label roles'].append(f"{r['sel']} font-size {old_v} -> 12px (functional status/category)")
# 5c2. size exceptions (Task 01.1): walk step titles use the large-H3 role like the featured tour title;
#      the contact card uses the standard phone card padding
for r in rules:
    if not r['keep'] or r['sel'] != '.walk-t': continue
    m = r['media'] or ''
    d = {p: v for p, v, _ in r['decls']}
    if not m and d.get('font-size') == '34px':
        decl_set(r, 'font-size', 'var(--fs-h3-lg)'); LOG['size exceptions'].append('.walk-t 34px -> --fs-h3-lg 36px')
    if not m and d.get('line-height') == '40px':
        decl_set(r, 'line-height', '42px')
    if '980' in m and d.get('line-height') == '34px':
        decl_set(r, 'line-height', '42px')
    if '720' in m and d.get('font-size') == '28px':
        decl_set(r, 'line-height', '34px')
for r in rules:
    if r['keep'] and r['sel'] == '.ct-card' and '720' in (r['media'] or '') and any(p == 'padding' and v == '22px' for p, v, _ in r['decls']):
        decl_set(r, 'padding', 'var(--space-lg)'); LOG['size exceptions'].append('.ct-card phone padding 22px -> 24px')
# 5c3. a 12px status pill must not break inside a narrow story card: it moves to its own line instead
EXTRA_RULES_PRE = [('components', '', '.pmc-soon', [('white-space', 'nowrap', False)]),
                   ('components', '', '.pmc-tags', [('flex-wrap', 'wrap', False), ('row-gap', '6px', False)])]
LOG['label roles'].append('.pmc-soon nowrap, .pmc-tags wraps (EN "Coming soon" broke onto 2 lines at 320 and 760-980px)')
# 5c4. focus rings (Task 01.1): the mustard ring is 1.6:1 on cream and paper; on light surfaces every ring uses
#      --color-focus (red, 3.7:1 on paper, 3.4:1 on navy). Mustard stays only where the surface is always dark.
DARK_CTX = re.compile(r'\.ft3\b|depb|\.night\b')
for r in rules:
    if not r['keep'] or r['sel'].startswith('@') or 'focus' not in r['sel'] or DARK_CTX.search(r['sel']): continue
    nd = []
    for p_, v, imp in r['decls']:
        if p_ in ('outline', 'outline-color') and re.search(r'var\(--mustard\)|#e9b24c', v, re.I):
            LOG['focus'].append(f"{r['sel']} {p_}: mustard -> --color-focus"); v = re.sub(r'var\(--mustard\)|#e9b24c', 'var(--color-focus)', v, flags=re.I)
        nd.append((p_, v, imp))
    r['decls'] = nd
for r in find('.pm :focus-visible'):
    r['decls'] = [(p_, v.replace('var(--red)', 'var(--color-focus)'), i) for p_, v, i in r['decls']]
# 5d. contrast: inactive walk steps stay readable (no whole-block fading below 4.5:1)
for r in find('.walk-js .walk-step'):
    decl_set(r, 'opacity', '.72'); LOG['contrast'].append('.walk-js .walk-step opacity .42 -> .72')
for r in find('.walk-js .walk-step.is-done'):
    decl_set(r, 'opacity', '.84'); LOG['contrast'].append('.walk-js .walk-step.is-done opacity .6 -> .84')
# 5e. filter options with no results: readable, status carried by the count, not by fading
EXTRA_RULES = list(EXTRA_RULES_PRE)
# Task 01.1: long German colour names ("Briefkastenrot") ran into the next swatch column (also before, at 700 and 1081px)
EXTRA_RULES.append(('components', '', '.sw b', [('hyphens', 'auto', False), ('overflow-wrap', 'anywhere', False)]))
# Task 01.1: inline presentation styles moved into the components they belong to
EXTRA_RULES.append(('components', '', '.tiny', [('font-size', 'var(--fs-caption)', False), ('color', 'var(--color-text-muted)', False)]))
EXTRA_RULES.append(('components', '', '.tc-info>p', [('color', 'var(--color-text-muted)', False)]))
EXTRA_RULES.append(('components', '', '.fo:disabled .fo-l,.fo[aria-disabled=true] .fo-l', [('color', 'var(--color-text-muted)', False)]))
LOG['contrast'].append('disabled filter options: label colour #8A8170 (2.8:1) -> --color-text-muted (6.6:1)')
# 5f. touch targets: the phone mockup's skip buttons get a 44px hit area without changing their look
EXTRA_RULES.append(('components', '', '.sk', [('position', 'relative', False)]))
EXTRA_RULES.append(('components', '', '.sk::after', [('content', '""', False), ('position', 'absolute', False), ('inset', '-4px', False)]))
LOG['touch targets'].append('.sk (phone mockup skip, 38px on screen) -> 44px hit area via ::after (inset -4px, mockup scale .8)')
# 5f2. the footer download row wraps by itself instead of needing a 360px breakpoint
for r in rules:
    if r['keep'] and r['sel'] == '.ft3-dl' and r['media'] and '360px' in r['media']:
        r['keep'] = False; LOG['breakpoints'].append('removed (max-width:360px) .ft3-dl: replaced by flex-wrap')
for r in find('.ft3-dl'):
    decl_set(r, 'flex-wrap', 'wrap')
# 5g. one font version via tokens, no !important
for r in rules:
    if r['keep'] and r['sel'] in ('.one-font,.one-font *', '.one-font, .one-font *'):
        r['keep'] = False
EXTRA_RULES.append(('utilities', '', '.one-font', [('--font-mono', 'var(--font-sans)', False), ('--font-hand', 'var(--font-sans)', False)]))
EXTRA_RULES.append(('utilities', '', '.one-font svg text', [('font-family', 'var(--font-sans)', False)]))
LOG['!important removed'].append('.one-font,.one-font * {font-family} -> font tokens')
# ------------------------------------------------------------------ 6. tokens: literal -> var()
FONT_MAP = [
    (re.compile(r"^[\"']Plus Jakarta Sans[\"'].*$"), 'var(--font-sans)'),
    (re.compile(r"[\"']Courier Prime[\"'](?:\s*,\s*[\"']Courier New[\"'])?\s*,\s*monospace"), 'var(--font-mono)'),
    (re.compile(r"[\"']Caveat[\"']\s*,\s*cursive"), 'var(--font-hand)'),
]
ROLE = {  # (selector, prop, literal) -> token
    ('.d1', 'font-size'): 'var(--fs-display)', ('.d2', 'font-size'): 'var(--fs-h2)', ('.d3', 'font-size'): 'var(--fs-h3)',
    ('.lead', 'font-size'): 'var(--fs-lead)', ('.lead', 'line-height'): 'var(--lh-lead)', ('.btn', 'font-size'): 'var(--fs-button)',
    ('.btn', 'line-height'): 'var(--lh-button)', ('.mono', 'font-size'): 'var(--fs-label)', ('.mono', 'line-height'): 'var(--lh-label)',
    ('.btn', 'border-radius'): 'var(--radius-control)', ('.btn', 'gap'): 'var(--gap-icon)',
    ('.wrap', 'max-width'): 'var(--w-content)', ('.sec', 'padding'): None,
}
def tokenize(sel, p, v, media):
    if p.startswith('--'): return v
    for rx, tok in FONT_MAP: v = rx.sub(tok, v)
    if (sel, p) in ROLE and ROLE[(sel, p)]: return ROLE[(sel, p)]
    if sel == '.sec' and p == 'padding':
        return {'112px 0': 'var(--section-y) 0', '88px 0': 'var(--section-y-tablet) 0', '72px 0': 'var(--section-y-phone) 0'}.get(v, v)
    if sel == '.wrap' and p == 'padding':
        return {'0 32px': '0 var(--gutter)', '0 24px': '0 var(--gutter-tablet)', '0 16px': '0 var(--gutter-phone)'}.get(v, v)
    if p == 'border-radius':
        v = {'999px': 'var(--radius-pill)', '20px': 'var(--radius-card)', '14px': 'var(--radius-control)', 'var(--rc)': 'var(--radius-card)', 'var(--rs)': 'var(--radius-control)'}.get(v, v)
    v = v.replace('var(--bw)', 'var(--border-strong)').replace('var(--shadow)', 'var(--shadow)')
    if p in ('font-weight',):
        v = {'400': 'var(--fw-regular)', '500': 'var(--fw-medium)', '600': 'var(--fw-semibold)', '700': 'var(--fw-bold)', '800': 'var(--fw-heavy)'}.get(v, v)
    v = re.sub(r'#[0-9A-Fa-f]{6}\b', lambda m: f"var({HEX_TOKENS[m.group(0).upper()]})" if m.group(0).upper() in HEX_TOKENS else m.group(0), v)
    return v

for r in rules:
    if not r['keep'] or r['sel'].startswith('@'): continue
    if r['sel'] == '.pm':   # palette moves to :root
        r['decls'] = [(p, v, i) for p, v, i in r['decls'] if not p.startswith('--')]
        if not r['decls']: r['keep'] = False
    r['decls'] = [(p, tokenize(r['sel'], p, v, r['media']), i) for p, v, i in r['decls']]
    # 'transition: transform .25s ease,box-shadow .25s ease' style values keep their numbers (component-specific)

# ------------------------------------------------------------------ 7. sections + safe ordering
SECTIONS = ['base', 'typography', 'layout', 'components', 'pages', 'utilities']
TYPO = re.compile(r'^(\.serif|\.d[1-3]|\.lead|\.mono|\.hand|\.eyebrow|\.red\b|\.mono\.red|\.night \.mono|\.night \.lead|\.night \.serif|\.kick)')
LAYOUT = re.compile(r'^(\.wrap|\.sec\b|\.band|\.night\b(?! \.)|\.grid\d|\.sec-head|\.split|\.cols|\.stack|\.center)')
PAGES = re.compile(r'(\.hw-|\.ab-|\.ct-|\.lg-|\.ga-|\.pr-|\.st-|\.faqp|\.cn-|\.walk|\.cmpt|\.sbs-|\.rt\b|\.rt-|\.tw\b|\.city-|\.cities-|\.tours-top|\.tl-|\.team|\.kit|\.cform|\.know|\.inc\b|\.help-|\.side-|\.pg-hero|\.getapp|\.ga\b|\.hero|\.depb|\.between|\.ask|\.why|\.faq\b|\.faq-)')
BASE = re.compile(r'^(\.pm\b(?!-)|:where\(\.pm\)|html|body|\*|::selection|a\b|img\b|button\b|\.sr\b|\.pm \.sr)')
UTIL = re.compile(r'^(\.one-font|\.sr-only|\.u-)')
def section_of(r):
    s = r['sel']
    if s.startswith('@keyframes') or s.startswith('@container'): return 'components'
    if UTIL.search(s): return 'utilities'
    if BASE.search(s) and not re.search(r'\.(?!pm\b)[\w-]+', s.replace(':where(.pm)', '').replace('.pm ', ' ')): return 'base'
    first = split_list(s)[0]
    if TYPO.search(first): return 'typography'
    if LAYOUT.search(first): return 'layout'
    if PAGES.search(first): return 'pages'
    return 'components'

ordered = [r for r in rules if r['keep']]
for sec, media, sel, decls in EXTRA_RULES:
    ordered.append({'i': 10_000 + len(ordered), 'media': media, 'sel': sel, 'decls': decls, 'keep': True, 'forced': sec})
for r in ordered: r['b'] = SECTIONS.index(r.get('forced') or section_of(r))

def family(p):
    if p.startswith('--'): return p
    if p in ('inset', 'top', 'left', 'right', 'bottom'): return 'inset'
    if p in ('gap', 'row-gap', 'column-gap', 'grid-gap'): return 'gap'
    if p.startswith(('align-', 'justify-', 'place-')): return p
    return p.split('-')[0]

def elems(part):
    q, pe = for_matching(part)
    m = MATCH.get(q)
    if not m and q in SUPER_MAP: m = SUPER.get(SUPER_MAP[q])   # state selector: superset from its subject compound
    if not m or m == 'ERR': return None   # unknown: conservative
    return {f'{e}|{pe}' for e in m}

info = {}
for r in ordered:
    if r['sel'].startswith('@'):
        info[r['i']] = None; continue
    info[r['i']] = [(specificity(p), elems(p), bool(re.search(r':(?:is|not|has)\(', p))) for p in split_list(r['sel'])]

def media_overlap(a, b):
    if not a or not b: return True
    (l1, h1), (l2, h2) = width_range(a), width_range(b)
    return max(l1, l2) <= min(h1, h2)

def conflict(a, b):
    """Can rules a and b style the same box with the same specificity on a shared property family?"""
    if a['sel'].startswith('@') or b['sel'].startswith('@'): return a['sel'].startswith('@container') or b['sel'].startswith('@container')
    fa = {family(p) for p, _, _ in a['decls']}; fb = {family(p) for p, _, _ in b['decls']}
    if not fa & fb or not media_overlap(a['media'], b['media']): return False
    for sa, ea, fuzzy_a in info[a['i']]:
        for sb, eb, fuzzy_b in info[b['i']]:
            if sa != sb and not (fuzzy_a or fuzzy_b): continue
            if ea is None or eb is None or ea & eb: return True
    return False

orig = sorted(ordered, key=lambda r: r['i'])
for j, b in enumerate(orig):
    for a in orig[:j]:
        if a['b'] > b['b'] and conflict(a, b):
            LOG['kept later for the cascade'].append(f"{b['sel']} ({SECTIONS[b['b']]} -> {SECTIONS[a['b']]}) because of {a['sel']}")
            b['b'] = a['b']
final = sorted(orig, key=lambda r: (r['b'], r['i']))

# ------------------------------------------------------------------ 8. merge same-selector blocks where safe
pos = {id(r): k for k, r in enumerate(final)}
groups = defaultdict(list)
for r in final:
    if not r['sel'].startswith('@'): groups[(r['media'] or '', r['sel'], r['b'])].append(r)
for key, blocks in groups.items():
    while len(blocks) > 1:
        a, b = blocks[0], blocks[1]
        between = final[pos[id(a)] + 1:pos[id(b)]]
        if any(conflict(a, x) or conflict(x, b) for x in between if x['keep']):
            blocks.pop(0); continue
        # move b's declarations into a (a's earlier position is safe: nothing in between competes with either)
        merged = [(p, v, i) for p, v, i in a['decls'] if p not in {q for q, _, _ in b['decls']}] + b['decls']
        a['decls'] = merged; b['keep'] = False; blocks.pop(1)
        LOG['merged blocks'].append(key[1])
final = [r for r in final if r['keep']]

# ------------------------------------------------------------------ emit
def fmt_decls(d):
    return ';'.join(f"{p}:{v}{'!important' if i else ''}" for p, v, i in d)
out = ['/* Hermit Guide — design system v2 (Postmark edition).\n   Generated by tools/design-system/build_v2.py from the previous stylesheet; see DESIGN.v2.md.\n   Order: tokens, base, typography, layout, components, pages, utilities. Breakpoints: 560 / 720 / 980 / 1180. */']
out.append('\n/* ============================== 1. TOKENS ============================== */')
out.append(':root{')
for title, grp in TOKENS:
    out.append(f'  /* {title} */')
    for k, v in grp: out.append(f'  {k}:{v};')
out.append('}')
pass  # tablets keep the 32px gutter
cur = None
TITLES = {'base': '2. BASE', 'typography': '3. TYPOGRAPHY', 'layout': '4. LAYOUT', 'components': '5. SHARED COMPONENTS (incl. brand components: stamps, split-flap, phone)', 'pages': '6. PAGE-SPECIFIC', 'utilities': '7. UTILITIES & SWITCHES'}
run_media = None; buf = []
def flush():
    global buf, run_media
    if not buf: return
    if run_media:
        out.append(f"{run_media.replace(' & ', ' ')}{{{''.join(buf)}}}" if not run_media.startswith('@supports') else f"{run_media}{{{''.join(buf)}}}")
    else: out.extend(buf)
    buf = []
for r in final:
    sec = SECTIONS[r['b']]
    if sec != cur:
        flush(); run_media = None
        out.append(f'\n/* ============================== {TITLES[sec]} ============================== */'); cur = sec
    media = r['media'] or None
    if r['sel'].startswith('@'):
        flush(); run_media = None; out.append(r.get('raw') or r['sel']); continue
    if media != run_media: flush(); run_media = media
    block = f"{r['sel']}{{{fmt_decls(r['decls'])}}}"
    buf.append(block if media else block)
flush()
# nested contexts were flattened as "@supports X & @media Y" or "@media A & @media B": rebuild nesting
text = '\n'.join(out)
text = re.sub(r'^(@supports [^{&]+) & (@media [^{]+)\{(.*)\}$', r'\1{\2{\3}}', text, flags=re.M)
OUT.write_text(text + '\n')
Path('/home/claude/ds/build_log.json').write_text(json.dumps({k: v for k, v in LOG.items()}, indent=1, ensure_ascii=False))
src_rules = sum(1 for r in R if not r['sel'].startswith('@'))
print(f"rules {src_rules} -> {sum(1 for r in final if not r['sel'].startswith('@'))}; bytes {len(SRC.read_text())} -> {len(text)}")
print({k: len(v) for k, v in LOG.items()})
print('!important left:', sum(i for r in final for _, _, i in r['decls']))
