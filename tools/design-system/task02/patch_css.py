"""Task 02 CSS changes on next/css/site.css (edits in place, no appended layer)."""
import re, sys
P = '/home/claude/hermitguide-website/next/css/site.css'
s = open(P).read()
LOG = []
def rep(old, new, n=1, note=''):
    global s
    c = s.count(old)
    assert c == n, (c, old[:120])
    s = s.replace(old, new); LOG.append(note or old[:60])
def media_rule(media, old, new, note=''):
    """replace a declaration block inside a given @media block (first occurrence)"""
    global s
    pat = re.compile(re.escape('@media ' + media) + r'\{((?:[^{}]*\{[^{}]*\})*)\}')
    for m in pat.finditer(s):
        if old in m.group(1):
            inner = m.group(1).replace(old, new, 1)
            if inner.strip() == '':
                s = s[:m.start()] + s[m.end():]
            else:
                s = s[:m.start(1)] + inner + s[m.end(1):]
            LOG.append(note or old[:60]); return
    raise AssertionError(('media', media, old[:80]))

# ---------- tokens
rep('--gutter-tablet:24px;', '', note='token: --gutter-tablet removed (unused; tablets use --gutter 32px)')
rep('--pad-card:28px;', '--pad-card:28px;--pad-card-phone:var(--space-lg);--fs-input:16px;', note='tokens: --pad-card-phone 24, --fs-input 16')

# ---------- buttons: one family (primary .btn-red, secondary .btn-line, tertiary .btn-text, icon buttons)
rep('.btn:hover{transform:translateY(-1px)}',
    '.btn:hover{transform:translateY(-1px)}\n.btn:active{transform:translateY(0)}\n'
    '.btn:disabled,.btn[aria-disabled=true]{background:var(--paper-2);border-color:var(--line);color:var(--muted);cursor:not-allowed;transform:none}\n'
    '.btn[aria-busy=true]{cursor:progress}\n'
    '.btn[aria-busy=true]::before{content:"";flex:none;width:16px;height:16px;border-radius:var(--radius-pill);border:2px solid currentColor;border-right-color:transparent;animation:btn-spin .8s linear infinite}\n'
    '@keyframes btn-spin{to{transform:rotate(360deg)}}\n'
    '@media (prefers-reduced-motion:reduce){.btn[aria-busy=true]::before{animation:none;border-right-color:currentColor;opacity:.6}}\n'
    '.btn svg{flex:none;width:18px;height:18px}',
    note='buttons: active, disabled, loading (aria-busy) states; icons 18px')
rep('.btn-red{background:var(--red-btn);color:var(--cream-hi)}',
    '.btn-red{background:var(--red-btn);color:var(--cream-hi)}\n.btn-red:active{background:var(--red-ink)}', note='primary pressed')
rep('.btn-line{border-color:var(--navy);color:var(--navy);background:transparent}',
    '.btn-line{border-color:var(--navy);color:var(--navy);background:transparent}\n.btn-line:hover{background:rgba(27,36,64,.06)}\n.btn-line:active{background:rgba(27,36,64,.12)}\n.night .btn-line:hover{background:rgba(251,246,236,.08)}', note='secondary hover/pressed')
rep('.btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--gap-icon);min-height:48px;padding:0 20px;',
    '.btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--gap-icon);min-height:48px;padding:0 20px;text-align:center;', note='btn text-align')
# a row of actions: wraps; on small phones every button is full width with equal height
rep('.hero-ctas{display:flex;flex-wrap:wrap;gap:12px}',
    '.btn-row,.hero-ctas{display:flex;flex-wrap:wrap;align-items:stretch;gap:var(--gap-buttons)}\n@media (max-width:560px){.btn-row>.btn,.hero-ctas>.btn{flex:1 1 100%}}', note='.btn-row')
# tertiary / text buttons: one style (was 14px underlined .linkbtn, 17px .kit-dl, 14px .cc-go)
for old in ['.fp-head .linkbtn{font-size:14px}', '.linkbtn{display:inline-flex;align-items:center;min-height:44px}']:
    if s.count(old) == 1: rep(old, '', note='linkbtn duplicates removed')
    else:
        # inside a media block or merged elsewhere
        pass
rep('.linkbtn{background:none;border:0;padding:0;font:inherit;font-weight:var(--fw-bold);color:var(--red-ink);text-decoration:underline;cursor:pointer}',
    '.btn-text,.linkbtn{display:inline-flex;align-items:center;gap:6px;min-height:44px;background:none;border:0;padding:0;font:inherit;font-size:var(--fs-button);line-height:var(--lh-button);font-weight:var(--fw-bold);color:var(--red-ink);text-decoration:underline;text-underline-offset:3px;cursor:pointer}\n'
    '.btn-text:hover,.linkbtn:hover{text-decoration-thickness:2px}\n.btn-text:disabled,.linkbtn:disabled{color:var(--muted);text-decoration:none;cursor:not-allowed}',
    note='tertiary .btn-text (alias .linkbtn)')
rep('.kit-dl{display:inline-flex;align-items:center;gap:6px;min-height:44px;margin:4px 6px 0;color:var(--red-ink);font-weight:var(--fw-bold);text-decoration:none}',
    '.kit-dl{display:inline-flex;align-items:center;gap:6px;min-height:44px;margin:4px 6px 0;color:var(--red-ink);font-size:var(--fs-button);line-height:var(--lh-button);font-weight:var(--fw-bold);text-decoration:none}', note='kit-dl text size = tertiary')
rep('.cc-go{font-weight:var(--fw-bold);color:var(--red-ink);font-size:14px}', '.cc-go{font-weight:var(--fw-bold);color:var(--red-ink);font-size:var(--fs-button)}', note='cc-go 14->15')

# ---------- header: hide desktop nav without !important
rep('.nav,.hdr-cta{display:none!important}', '.hdr-row .nav,.hdr-row .hdr-cta{display:none}', note='header !important removed')

# ---------- form controls
rep('.cform input:not([type=checkbox]),.cform select,.cform textarea{width:100%;min-height:50px;padding:12px 14px;border-radius:12px;border:var(--border-strong) solid #C9B994;',
    '.cform input:not([type=checkbox]),.cform select,.cform textarea{width:100%;min-height:50px;padding:12px 14px;border-radius:var(--radius-control);border:var(--border-strong) solid var(--muted-light);', note='inputs consolidated')
for dup in ['.cform input:not([type=checkbox]),.cform select,.cform textarea{border-color:var(--muted-light)}', '.cform input:not([type=checkbox]), .cform select, .cform textarea{border-radius:var(--radius-control)}']:
    rep(dup, '', note='superseded input declarations removed')
rep('font-size:16px;line-height:22px}', 'font-size:var(--fs-input);line-height:22px}\n'
    '.cform ::placeholder{color:var(--muted);opacity:1}\n'
    '.cform :is(input,select,textarea):disabled{background:var(--paper);color:var(--muted);cursor:not-allowed}\n'
    '.cform :is(input,select,textarea)[aria-invalid=true]{border-color:var(--color-error);box-shadow:inset 0 0 0 1px var(--color-error)}\n'
    '.field-msg{display:flex;gap:6px;font-size:var(--fs-caption);line-height:18px;font-weight:var(--fw-bold)}\n'
    '.field-msg.is-error{color:var(--color-error)}\n.field-msg.is-ok{color:var(--tick)}\n'
    '.field-msg.is-error::before{content:"!";font-family:var(--font-mono)}\n.field-msg.is-ok::before{content:"✓"}', note='form states: placeholder, disabled, invalid, messages')
# consent row: its own block, no !important
rep('.cf-check{flex-direction:row!important;align-items:flex-start;gap:12px!important}', '.cf-consent{grid-column:1/-1;display:flex;align-items:flex-start;gap:12px;min-width:0}', note='consent block')
rep('.cf-check label{font-size:15px;line-height:22px;font-weight:var(--fw-regular)!important;color:var(--muted)!important}', '.cf-consent label{font-size:15px;line-height:22px;color:var(--muted)}', note='consent label, 4 !important removed')
rep('.cf-check input{flex:none;width:22px;height:22px;margin:0;accent-color:var(--red-btn)}', '.cf-consent input{flex:none;width:22px;height:22px;margin:1px 0 0;accent-color:var(--red-btn)}', note='consent input')
rep('.cf-check a{', '.cf-consent a{', note='consent link')
# sort control 15 -> 16px
s, k = re.subn(r'(\.sorts\{[^}]*?)font-size:15px', r'\1font-size:var(--fs-input)', s, count=1); assert k == 1; LOG.append('sort select 15 -> 16px')

# ---------- cards
rep('.tourcard{display:grid;grid-template-columns:240px minmax(0,1fr);gap:28px;padding:28px;border-radius:22px;', '.tourcard{display:grid;grid-template-columns:240px minmax(0,1fr);gap:28px;padding:var(--pad-card);', note='tourcard radius via shared rule, padding token')
# one card padding token, 28px desktop / 24px phone (was 28 / 20-22 depending on the card)
for sel in ('.ct-card{display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:28px', '.tw-a,.tw-b{display:flex;flex-direction:column;gap:12px;padding:28px',
            '.team-card{display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:28px', '.side-card{display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:28px',
            '.hw-card,.ct-card,.side-card,.team-card,.ab-col,.cform,.tw-a,.tw-b{padding:28px', '.ga-card{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:28px'):
    rep(sel, sel.replace('padding:28px', 'padding:var(--pad-card)'), note='card padding -> --pad-card')
media_rule('(max-width:720px)', '.tourcard{grid-template-columns:minmax(0,1fr);padding:20px}', '.tourcard{grid-template-columns:minmax(0,1fr)}', note='tourcard phone 20 -> token 24')
media_rule('(max-width:720px)', '.hw-card,.ct-card,.side-card,.team-card,.ab-col,.cform,.tw-a,.tw-b{padding:22px}', '', note='info cards phone 22 -> token 24')
media_rule('(max-width:720px)', '.ab-col{padding:22px}', '', note='dup ab-col padding')
media_rule('(max-width:720px)', '.ga-card{padding:22px}', '', note='dup ga-card padding')
rep('--pad-card:28px;--pad-card-phone:var(--space-lg);--fs-input:16px;', '--pad-card:28px;--pad-card-phone:var(--space-lg);--fs-input:16px;', note='-')
rep('margin-top:48px;padding:22px 26px;border-left:6px solid var(--red)}', 'margin-top:48px;padding:var(--pad-card);border-left:6px solid var(--red)}', note='pt-rule padding = card')
# the card padding token steps down on phones
s = re.sub(r'(:root\{[^}]*\})', r'\1\n@media (max-width:720px){:root{--pad-card:var(--pad-card-phone)}}', s, count=1); LOG.append('phone card padding via token')
# stamp cards: tilt + lift composed through custom properties (no !important, no inline transforms)
rep('a.stamp:hover{transform:rotate(0deg) translateY(-4px)!important}', 'a.stamp{transform:translateY(var(--lift,0px)) rotate(var(--tilt,0deg))}\na.stamp:hover{--lift:-4px;--tilt:0deg}', note='stamp hover via --lift/--tilt')
rep('.pmc:hover{transform:translateY(-4px) rotate(-.6deg)}', '', note='dead .pmc:hover (always overridden)')
rep('a.lc:hover{transform:translateY(-4px) rotate(-.5deg)}', '', note='dead a.lc:hover (always overridden)')
rep('a.wavy:hover{transform:translateY(-4px)!important}', '', note='dead a.wavy:hover (no linked wavy cards)')
rep('.st-card{width:100%;max-width:460px;transform:rotate(-1.5deg)}', '.st-card{--tilt:-1.5deg;width:100%;max-width:460px;transform:rotate(var(--tilt))}', note='st-card --tilt')
s, k = re.subn(r'\.st-card\{transform:none\}', '.st-card{--tilt:0deg}', s); assert k == 1; LOG.append('st-card mobile tilt 0 via token')
rep('.inc .stico{width:76px;height:76px}', '.stico{flex:none;width:64px;height:64px;transform:rotate(var(--tilt,0deg))}\n.inc .stico{width:76px;height:76px}', note='stamp icons tilt via --tilt')

# ---------- pills
rep('.soonb{background:var(--navy)!important;color:var(--card)!important}', '.stamp-badge.soonb{background:var(--navy);color:var(--card)}', note='soonb without !important')
rep('.tpop-l{padding:8px 12px 6px;font-family:var(--font-mono);font-size:12px;font-weight:var(--fw-bold);letter-spacing:.12em;', '.tpop-l{padding:8px 12px 6px;font-family:var(--font-mono);font-size:var(--fs-label);font-weight:var(--fw-bold);letter-spacing:var(--ls-label);', note='search popup label tracking')
# search results (were inline styles)
rep('.tres:hover{background:var(--paper-2)}', '.tres:hover{background:var(--paper-2)}\n.tres-txt{display:flex;flex-direction:column;gap:2px;min-width:0}\n.tres-t{font-weight:var(--fw-bold);font-size:var(--fs-body);line-height:22px}\n.tres-s{font-size:var(--fs-label)}\n.tpop-empty{padding:10px 12px;font-size:var(--fs-body-sm);line-height:22px}', note='search result classes')

# ---------- tables without !important
media_rule('(max-width:720px)', '.lg-tbl,.lg-tbl tbody,.lg-tbl tr,.lg-tbl th,.lg-tbl td{display:block;width:auto!important}', '.lg-tbl,.lg-tbl tbody,.lg-tbl tr,.lg-tbl th,.lg-tbl tbody th,.lg-tbl td{display:block;width:auto}', note='lg-tbl width !important removed')
media_rule('(max-width:720px)', '.lg-tbl tr>*:last-child{border-bottom:0!important}', '.lg-tbl tr>*:last-child{border-bottom:0}', note='lg-tbl border !important removed')
media_rule('(max-width:560px)', '.cmpt tbody th{grid-column:1/-1;width:auto!important;padding:0 4px 8px!important;border:0}', '.cmpt tbody th{grid-column:1/-1;width:auto;padding:0 4px 8px;border:0}', note='cmpt th !important removed')
s, k = re.subn(r'(\.cmpt tbody td\{display:flex;[^}]*?)padding:8px 4px 10px!important', r'\1padding:8px 4px 10px', s); assert k == 1; LOG.append('cmpt td !important removed')

# ---------- headings: semantic aliases for the legacy display classes
for old, alias in (('.d1', '.h-display'), ('.d2', '.h-section'), ('.d3', '.h-card')):
    n0 = 0
    def add(m):
        global n0
        parts = [p.strip() for p in m.group(1).split(',')]
        extra = [p.replace(old, alias) for p in parts if re.search(re.escape(old) + r'(?![\w-])', p) and alias not in p]
        if not extra: return m.group(0)
        n0 += 1
        return m.group(1) + ',' + ','.join(extra) + '{'
    s = re.sub(r'(?<=[}\n])([^{}@]*' + re.escape(old) + r'(?![\w-])[^{}@]*)\{', add, s)
    LOG.append(f'heading alias {alias} added to {n0} rules')
# heading-block helpers (were inline styles)
rep('.sec-head>div{display:flex;flex-direction:column;gap:12px;max-width:760px}', '.sec-head>div,.head-stack{display:flex;flex-direction:column;gap:12px;max-width:760px}\n.kick-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}', note='.head-stack, .kick-row')
rep('.hero-copy{display:flex;flex-direction:column;gap:24px;position:relative;z-index:5}', '.hero-copy{display:flex;flex-direction:column;gap:24px;position:relative;z-index:5}\n.hero-copy .lead{max-width:540px}\n.hero,.hero-media{position:relative}\n.faq-two{align-items:start}', note='hero/faq layout from inline styles')

# ---------- price
rep('.price s{color:var(--muted)}', '.price s{color:var(--muted);font-size:var(--fs-body);text-decoration-thickness:1.5px}\n.price-free{font-weight:var(--fw-bold);color:var(--tick)}', note='price: previous price, free preview')

# ---------- known issues
media_rule('(max-width:980px)', '.walk-stage{top:69px;z-index:2;height:min(46svh,420px);min-height:260px;max-height:none;margin:0 -24px}',
           '.walk-stage{top:69px;z-index:2;height:clamp(160px,46svh,420px);min-height:0;max-height:none;margin:0 calc(-1 * var(--gutter))}', note='walk stage: height scales with short screens; bleed = gutter')
media_rule('(max-width:720px)', '.walk-stage{margin:0 -16px}', '.walk-stage{margin:0 calc(-1 * var(--gutter-phone))}', note='walk bleed phone token')
rep('.sw{list-style:none;padding:0 18px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 14px;width:100%}',
    '.sw{list-style:none;padding:0 12px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 10px;width:100%}', note='swatches: more room per column')

# ---------- audio: sample row states and a progress bar that is not tied to the phone mockup
rep('.np-bar{', '.np-bar,.audio-bar{', note='audio-bar alias')
rep('.np-bar i{', '.np-bar i,.audio-bar i{', note='audio-bar fill alias')
s, k = re.subn(r'(\.hw-play\{[^}]*?)opacity:\.45;cursor:not-allowed', r'\1cursor:pointer', s, count=1); assert k == 1; LOG.append('hw-play: enabled by default')
rep('.hw-s-txt{', '.hw-play:disabled{opacity:.45;cursor:not-allowed}\n.hw-play:not(:disabled):hover{background:var(--red-ink)}\n.hw-play[aria-busy=true] svg{opacity:0}\n.hw-play[aria-busy=true]{position:relative;cursor:progress}\n.hw-play[aria-busy=true]::after{content:"";position:absolute;inset:16px;border-radius:var(--radius-pill);border:2px solid currentColor;border-right-color:transparent;animation:btn-spin .8s linear infinite}\n@media (prefers-reduced-motion:reduce){.hw-play[aria-busy=true]::after{animation:none}}\n.hw-sample .audio-bar,.hw-sample .field-msg{grid-column:2}\n.audio-time{font-family:var(--font-mono);font-size:var(--fs-label);font-weight:var(--fw-bold);letter-spacing:var(--ls-label);color:var(--muted)}\n.hw-s-txt{', note='hw-play states: disabled, hover, loading; audio time')

open(P, 'w').write(s)
print('\n'.join(LOG)); print('!important left:', s.count('!important'))
