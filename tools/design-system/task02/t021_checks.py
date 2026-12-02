"""Task 02.1 checks on the showcase: stress grids, long buttons, zoom, state behaviour, audio semantics, state contrast."""
import json, sys
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8772/preview'
URL = BASE + '/design-system/'
OUT = {'stress': [], 'buttons': [], 'behaviour': {}, 'audio': {}, 'contrast': []}
STRESS = r"""() => {
 const issues = [];
 const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
 for (const box of document.querySelectorAll('.ds-stress')) {
  const cards = [...box.children].map(li => li.querySelector('.stamp, .tourcard') || li).filter(vis);
  const R = cards.map(c => c.getBoundingClientRect());
  for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) {
    const a = R[i], b = R[j]; const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left), iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (ix > 1 && iy > 1) issues.push('overlap ' + i + '/' + j + ' in ' + box.className); }
  cards.forEach((c, i) => {
    const cr = c.getBoundingClientRect();
    for (const e of c.querySelectorAll('*')) { if (!vis(e) || e.closest('svg') || e.closest('.sr')) continue; const st = getComputedStyle(e), r = e.getBoundingClientRect();
      if (e.children.length === 0 && e.textContent.trim()) {
        if (r.right > cr.right + 1 || r.left < cr.left - 1) issues.push('text outside card: ' + e.textContent.trim().slice(0, 30));
        if (/(hidden|clip)/.test(st.overflowX) && e.scrollWidth > e.clientWidth + 1) issues.push('clipped: ' + e.textContent.trim().slice(0, 30));
        if (st.textOverflow === 'ellipsis' || +st.webkitLineClamp > 0) issues.push('truncation: ' + e.className); }
      const bw = parseFloat(st.borderTopWidth) + parseFloat(st.borderBottomWidth);
      if (bw > 0 && !e.textContent.trim() && !e.querySelector('svg,img') && !e.matches('.stamp-art, .stamp-art *, .fo-box, .pm-i, .sw-dot') && r.height < 30) issues.push('empty separator: ' + e.className);
    }
    for (const p of c.querySelectorAll('.pmc-soon, .stamp-badge, .rt-free, .pill')) { const rg = document.createRange(); rg.selectNodeContents(p); if (new Set([...rg.getClientRects()].map(x => Math.round(x.top))).size > 1) issues.push('status pill wraps: ' + p.textContent); }
  });
  // rows: same image height, footers at the same distance from the card bottom
  const rows = {}; cards.forEach((c, i) => { const t = Math.round(R[i].top); (rows[t] = rows[t] || []).push(c); });
  for (const row of Object.values(rows)) { if (row.length < 2) continue;
    const ih = new Set(row.map(c => { const a = c.querySelector('.stamp-art'); return a ? Math.round(a.getBoundingClientRect().height) : -1; }).filter(h => h >= 0));
    if (ih.size > 1) issues.push('image heights differ in a row: ' + [...ih]);
    const fb = new Set(row.map(c => { const f = c.querySelector('.lc-foot'); return f ? Math.round(c.getBoundingClientRect().bottom - f.getBoundingClientRect().bottom) : null; }).filter(x => x !== null));
    if (fb.size > 1) issues.push('footers not aligned in a row: ' + [...fb]); }
 }
 return issues; }"""
BTN = r"""() => [...document.querySelectorAll('#buttons .btn, #stress .btn')].filter(b => b.getBoundingClientRect().width).map(b => {
  const r = b.getBoundingClientRect(), p = b.parentElement.getBoundingClientRect(), cs = getComputedStyle(b);
  const tops = []; for (const n of b.childNodes) if (n.nodeType === 3 && n.textContent.trim()) { const rg = document.createRange(); rg.selectNodeContents(n); for (const x of rg.getClientRects()) if (x.width > 2) tops.push(Math.round(x.top)); } const lines = new Set(tops).size;
  const svg = b.querySelector('svg'); let iconOk = true;
  if (svg) { const s = svg.getBoundingClientRect(); iconOk = Math.abs((s.top + s.bottom) / 2 - (r.top + r.bottom) / 2) < 2 && s.width === 18; }
  const textFits = b.scrollWidth <= b.clientWidth + 1;
  return {t: b.textContent.trim().slice(0, 28), lines, h: Math.round(r.height), inParent: r.right <= p.right + 1 && r.left >= p.left - 1 && r.right <= innerWidth + 1, fs: cs.fontSize, iconOk, textFits}; })"""
with sync_playwright() as p:
    b = p.chromium.launch()
    # ---- stress + buttons across widths and 200% zoom (device scale 2, half the CSS width)
    for (w, h, dsf) in [(320, 800, 1), (390, 844, 1), (560, 900, 1), (720, 900, 1), (768, 1024, 1), (1024, 800, 1), (1280, 800, 1), (1440, 900, 1), (640, 400, 2), (720, 450, 2), (960, 540, 2)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf); pg = ctx.new_page()
        pg.goto(URL); pg.wait_for_timeout(400)
        OUT['stress'].append({'vp': f'{w}x{h}@{dsf}x', 'issues': pg.evaluate(STRESS)})
        bt = pg.evaluate(BTN)
        OUT['buttons'].append({'vp': f'{w}x{h}@{dsf}x', 'overflow': [x for x in bt if not x['inParent'] or not x['textFits']], 'icon_misaligned': [x for x in bt if not x['iconOk']],
                               'wrapped': [(x['t'], x['lines'], x['h']) for x in bt if x['lines'] > 1], 'font_sizes': sorted({x['fs'] for x in bt}),
                               'short_wrapped': [x['t'] for x in bt if x['lines'] > 1 and len(x['t']) < 22]})
        ctx.close()
    # ---- behaviour
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); reqs = []
    pg.on('request', lambda r: reqs.append((r.method, r.url)) if r.method != 'GET' else None)
    pg.goto(URL); pg.wait_for_timeout(500)
    Bh = OUT['behaviour']
    Bh['native_disabled_click_fires'] = pg.evaluate("""() => { const b = document.querySelector('#buttons button[disabled]'); let n = 0; b.addEventListener('click', () => n++); b.click(); return n; }""")
    # aria-disabled link: mouse, Enter
    link = pg.locator('#buttons a[aria-disabled=true]'); link.click(force=True); pg.wait_for_timeout(200)
    Bh['aria_disabled_link_mouse_navigates'] = '#ds-should-not-open' in pg.url
    link.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    Bh['aria_disabled_link_enter_navigates'] = '#ds-should-not-open' in pg.url
    Bh['aria_disabled_link_focusable'] = pg.evaluate("document.activeElement.getAttribute('aria-disabled')") == 'true'
    # disabled hover: no movement, no tint
    for sel in ('#buttons button[disabled]', '#buttons a[aria-disabled=true]', '#buttons button[aria-busy=true]'):
        el = pg.locator(sel).first; before = el.evaluate("e => [getComputedStyle(e).transform, getComputedStyle(e).backgroundColor]")
        el.hover(force=True); pg.wait_for_timeout(250); after = el.evaluate("e => [getComputedStyle(e).transform, getComputedStyle(e).backgroundColor]")
        Bh[f'hover_unchanged {sel}'] = before == after
    # loading: one activation only, focus kept, status announced
    send = pg.locator('[data-ds=send]'); send.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    Bh['loading_label'] = send.text_content(); Bh['loading_aria'] = send.evaluate("e => [e.getAttribute('aria-busy'), e.getAttribute('aria-disabled')]")
    pg.keyboard.press('Enter'); send.click(force=True); pg.wait_for_timeout(100)
    Bh['loading_label_after_repeat'] = send.text_content()
    Bh['focus_stays_on_loading_button'] = pg.evaluate("document.activeElement && document.activeElement.dataset.ds") == 'send'
    Bh['status_message'] = pg.evaluate("document.getElementById('ds-live').textContent")
    pg.wait_for_timeout(2300); Bh['after_loading'] = [send.text_content(), send.get_attribute('aria-busy')]
    # messages associated with their fields
    Bh['messages_associated'] = pg.evaluate("""[...document.querySelectorAll('.field-msg')].map(m => !!(m.id && document.querySelector('[aria-describedby~="' + m.id + '"]')))""")
    # showcase forms never submit
    pg.locator('#forms form .btn').first.click(); pg.wait_for_timeout(500)
    Bh['form_requests'] = reqs[:]; Bh['url_after_submit'] = pg.url
    # ---- audio
    A = OUT['audio']
    A['aria_pressed_anywhere'] = pg.evaluate("document.querySelectorAll('[aria-pressed]').length")
    play = pg.locator('[data-ds=play]'); play.focus(); A['name_before'] = play.get_attribute('aria-label')
    pg.keyboard.press('Space'); pg.wait_for_timeout(2200)
    A['name_playing'] = play.get_attribute('aria-label'); A['progress'] = pg.evaluate("(() => { const b = document.querySelector('#audio .audio-bar'); return [b.getAttribute('aria-label'), b.getAttribute('aria-valuenow'), b.getAttribute('aria-valuetext')]; })()")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300); A['name_paused'] = play.get_attribute('aria-label'); A['live'] = pg.evaluate("document.getElementById('ds-a-live').textContent")
    A['loading_click_blocked'] = pg.evaluate("""() => { const b = document.querySelector('#audio .hw-play[aria-busy=true]'); let n = 0; b.addEventListener('click', () => n++); b.click(); return n === 0; }""")
    A['unavailable_disabled'] = pg.evaluate("document.querySelector('#audio .hw-play[disabled]') !== null")
    A['error_associated'] = pg.evaluate("(() => { const b = document.querySelector('#audio [aria-describedby=ds-a-err]'); return !!b && document.getElementById('ds-a-err').getAttribute('role') === 'alert'; })()")
    pg.close()
    ctx = b.new_context(reduced_motion='reduce', viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(400)
    A['reduced_motion_spinners'] = pg.evaluate("[...document.querySelectorAll('[aria-busy=true]')].map(e => getComputedStyle(e, '::after').animationName + '/' + getComputedStyle(e, '::before').animationName)")
    ctx.close()
    # production phone player keeps its working play/pause naming
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(BASE + '/'); pg.wait_for_function('window.__dcReady === true')
    pl = pg.locator('.hero .pl'); A['phone_before'] = pl.get_attribute('aria-label'); pl.click(); pg.wait_for_timeout(300)
    A['phone_after'] = pl.get_attribute('aria-label'); A['phone_bar'] = pg.evaluate("(() => { const b = document.querySelector('.hero .np-bar'); return [b.getAttribute('aria-label'), b.getAttribute('aria-valuetext')]; })()")
    pg.close()
    # ---- state contrast (composited), light and dark
    LUM = """const P=s=>{const m=s.match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const v=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number);return [v[0],v[1],v[2],v.length>3?v[3]:1]};
    const over=(f,b)=>{const a=f[3];return [f[0]*a+b[0]*(1-a),f[1]*a+b[1]*(1-a),f[2]*a+b[2]*(1-a),1]};
    const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
    const CR=(a,b)=>{const x=L(a),y=L(b);return +((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)};
    const bgOf=e=>{const ls=[];for(let n=e;n;n=n.parentElement){const b=P(getComputedStyle(n).backgroundColor);if(b&&b[3]>0){ls.push(b);if(b[3]>=1)break}}let bg=[255,255,255,1];for(let i=ls.length-1;i>=0;i--)bg=over(ls[i],bg);return bg};"""
    CASES = [  # (page, selector, state, what)
        ('/design-system/', '#buttons .btn-red', 'hover', 'text'), ('/design-system/', '#buttons .btn-red', 'active', 'text'),
        ('/design-system/', '#buttons .btn-line', 'hover', 'text'), ('/design-system/', '#buttons .btn-line', 'active', 'text'), ('/design-system/', '#buttons .btn-line', '', 'boundary'),
        ('/design-system/', '#buttons-dark .btn-line', '', 'boundary'), ('/design-system/', '#buttons-dark .btn-line', 'hover', 'text'), ('/design-system/', '#buttons-dark .btn-red', 'hover', 'text'),
        ('/design-system/', '#buttons .btn-text', 'hover', 'text'),
        ('/design-system/', '#buttons button[aria-busy=true]', '', 'text'), ('/design-system/', '#buttons button[disabled]', '', 'text-info'),
        ('/design-system/', '.field-msg.is-error', '', 'text'), ('/design-system/', '.field-msg.is-ok', '', 'text'),
        ('/design-system/', '#forms input[aria-invalid=true]', '', 'boundary'), ('/design-system/', '#forms .cform input:not([type=checkbox])', '', 'boundary'),
        ('/design-system/', '#forms input:disabled', '', 'text-info'), ('/design-system/', '#audio .field-msg', '', 'text'), ('/design-system/', '#audio .audio-time', '', 'text'),
        ('/tours/', 'button.fo[aria-checked=true] .fo-box', 'selected', 'boundary'), ('/tours/', 'button.fo .fo-box', '', 'boundary'), ('/tours/', 'button.fo', 'hover', 'text'),
        ('/tours/', '.sorts', '', 'boundary'), ('/', '.tsearch input', '', 'boundary'),
    ]
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); cur = None
    for path, sel, state, what in CASES:
        if path != cur: pg.goto(BASE + path); pg.wait_for_timeout(400); cur = path
        if path == '/tours/' and state == 'selected':
            pg.locator('button.fo').first.click(); pg.wait_for_timeout(300)
        el = pg.locator(sel + ':visible').first
        if not el.count(): OUT['contrast'].append({'sel': sel, 'missing': True}); continue
        el.scroll_into_view_if_needed(timeout=5000)
        if state == 'hover': el.hover(force=True); pg.wait_for_timeout(250)
        if state == 'active': el.hover(force=True); pg.mouse.down(); pg.wait_for_timeout(150)
        r = el.evaluate("(e, what) => {" + LUM + """const c=getComputedStyle(e);const bg=bgOf(e);const par=bgOf(e.parentElement);
            const fg=over(P(c.color),bg); const bc=P(c.borderTopColor); const bw=parseFloat(c.borderTopWidth);
            return {text:CR(fg,bg), boundary: bw>0 ? CR(over(bc,par),par) : CR(bg,par), bg:bg.slice(0,3).map(Math.round), fg:fg.slice(0,3).map(Math.round)}}""", what)
        if state == 'active': pg.mouse.up()
        need = 4.5 if what == 'text' else (3 if what == 'boundary' else 0)
        val = r['text'] if what.startswith('text') else r['boundary']
        OUT['contrast'].append({'sel': sel, 'state': state or 'default', 'what': what, 'ratio': val, 'need': need, 'pass': val >= need, **r})
    b.close()
json.dump(OUT, open('/home/claude/t2/t021.json', 'w'), indent=1, ensure_ascii=False)
print('stress issues:', sum(len(x['issues']) for x in OUT['stress']), [x for x in OUT['stress'] if x['issues']][:3])
print('button overflow:', sum(len(x['overflow']) for x in OUT['buttons']), 'icon misaligned:', sum(len(x['icon_misaligned']) for x in OUT['buttons']), 'short labels wrapped:', [x['short_wrapped'] for x in OUT['buttons'] if x['short_wrapped']][:3], 'font sizes:', sorted({f for x in OUT['buttons'] for f in x['font_sizes']}))
print('behaviour:', json.dumps(OUT['behaviour'], ensure_ascii=False))
print('audio:', json.dumps(OUT['audio'], ensure_ascii=False))
print('contrast:', [(c['sel'][:40], c.get('state'), c.get('ratio'), c.get('need')) for c in OUT['contrast']])
