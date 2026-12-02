"""Task 02.1 CSS edits on next/css/site.css (in place)."""
import re
P = '/home/claude/hermitguide-website/next/css/site.css'
s = open(P).read(); LOG = []
def rep(old, new, note):
    global s
    assert s.count(old) == 1, (s.count(old), old[:100]); s = s.replace(old, new); LOG.append(note)
# buttons: one line when there is room, wrap only when they would not fit, never overflow
rep('min-height:48px;padding:0 20px;text-align:center;', 'min-height:48px;max-width:100%;flex-shrink:0;padding:10px 20px;text-align:center;', 'btn: max-width 100%, no shrinking, 10px vertical padding for wrapped labels')
s, k = re.subn(r'(\.btn\{display:inline-flex;[^}]*?)white-space:nowrap;', r'\1', s, count=1); assert k == 1; LOG.append('btn: labels may wrap (was nowrap)')
rep('.hdr-cta{font-size:15px}', '.hdr-cta{font-size:15px;white-space:nowrap}', 'header CTA stays on one line')
# disabled / busy: no hover or pressed movement, no tint
rep('.btn:disabled,.btn[aria-disabled=true]{background:var(--paper-2);border-color:var(--line);color:var(--muted);cursor:not-allowed;transform:none}',
    '.btn:is(:disabled,[aria-disabled=true]):not([aria-busy=true]),.btn:is(:disabled,[aria-disabled=true]):not([aria-busy=true]):is(:hover,:active){background:var(--paper-2);border-color:var(--line);color:var(--muted);cursor:not-allowed;transform:none}', 'disabled: hover/active neutral')
rep('.btn[aria-busy=true]{cursor:progress}', '.btn[aria-busy=true],.btn[aria-busy=true]:is(:hover,:active){cursor:progress;transform:none}', 'busy: no hover movement')
rep('.btn-text:disabled,.linkbtn:disabled{', '.btn-text:is(:disabled,[aria-disabled=true]),.linkbtn:is(:disabled,[aria-disabled=true]){', 'text button aria-disabled')
# audio: unavailable via aria-disabled looks the same as disabled; loading is not dimmed
rep('.hw-play:disabled{opacity:.45;cursor:not-allowed}', '.hw-play:is(:disabled,[aria-disabled=true]){opacity:.45;cursor:not-allowed}\n.hw-play[aria-busy=true]{opacity:1}', 'audio unavailable/loading')
rep('.hw-play:not(:disabled):hover{', '.hw-play:not(:disabled,[aria-disabled=true]):hover{', 'audio hover only when available')
# field surface as a semantic token (same colour)
rep('--fs-input:16px;', '--fs-input:16px;--color-field:#FFFDF8;', 'token --color-field')
s, k = re.subn(r'(\.cform input:not\(\[type=checkbox\]\),\.cform select,\.cform textarea\{[^}]*?)background:#FFFDF8', r'\1background:var(--color-field)', s, count=1); assert k == 1; LOG.append('fields use --color-field')
# optional fields: an empty group leaves no separator or gap
rep('.tiny{font-size:var(--fs-caption);color:var(--color-text-muted)}', '.tiny{font-size:var(--fs-caption);color:var(--color-text-muted)}\n.lc-foot:empty,.tc-facts:empty,.tc-foot:empty,.pmc-tags:empty,.tc-kick:empty{display:none}', 'empty optional groups hidden')
# category tags: identical to a pill on one line; if a destination label is longer than the card, the tag wraps as a rounded box instead of overflowing
s, k = re.subn(r'(\.pmc-tag\{display:inline-flex;[^}]*?)border-radius:var\(--radius-pill\)', r'\1border-radius:12px', s, count=1); assert k == 1; LOG.append('pmc-tag radius 12px (same look on one line, wraps cleanly)')
# success message: text in navy (4.5:1 not reachable with the brand green at 13px), the check mark keeps the green
rep('.field-msg.is-ok{color:var(--tick)}', '.field-msg.is-ok{color:var(--navy)}\n.field-msg.is-ok::before{color:var(--tick)}', 'success text navy, icon green')
# link colour reset lives in the stylesheet with zero specificity (was an inline a:hover{color:inherit} in every page head,
# which beat .btn-red, .sbadge and .kit-dl on hover: red buttons turned dark navy text, 2.3:1)
rep(':where(.pm) a{color:inherit}', ':where(a){color:inherit}', 'link reset in the stylesheet, zero specificity (covers the whole page, not only .pm)')
open(P, 'w').write(s); print('\n'.join(LOG)); print('!important:', s.count('!important'))
