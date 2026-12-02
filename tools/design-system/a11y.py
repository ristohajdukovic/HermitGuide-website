"""Task 01.1 accessibility checks on rendered pages (composited colours), focus, tap target, reduced motion."""
import json, sys
from playwright.sync_api import sync_playwright
PORT = sys.argv[1]
U = lambda p: f'http://localhost:{PORT}{p}'
# effective colours: text colour alpha x opacity of every ancestor, over the stacked background colours of the ancestors
LUM = r"""
const P = (s) => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
const over = (f, b) => { const a = f[3]; return [f[0]*a + b[0]*(1-a), f[1]*a + b[1]*(1-a), f[2]*a + b[2]*(1-a), 1]; };
const L = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v/12.92 : Math.pow((v + .055)/1.055, 2.4); }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
const CR = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
const bgOf = (e) => { const layers = []; let img = false; for (let n = e; n; n = n.parentElement) { const c = getComputedStyle(n); const b = P(c.backgroundColor); if (c.backgroundImage !== 'none' && !/url\(/.test(c.backgroundImage)) img = true; if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } } let bg = [255,255,255,1]; for (let i = layers.length - 1; i >= 0; i--) bg = over(layers[i], bg); return {bg, img}; };
const opa = (e) => { let o = 1; for (let n = e; n; n = n.parentElement) o *= +getComputedStyle(n).opacity; return o; };
const eff = (e) => { const c = getComputedStyle(e); const f = P(c.color); const {bg, img} = bgOf(e); const fg = [f[0], f[1], f[2], f[3] * opa(e)]; const fc = over(fg, bg);
  const size = parseFloat(c.fontSize), bold = +c.fontWeight >= 700; const large = size >= 24 || (bold && size >= 18.66);
  return {ratio: +CR(fc, bg).toFixed(2), need: large ? 3 : 4.5, fg: fc.slice(0,3).map(Math.round), bg: bg.slice(0,3).map(Math.round), size, opacity: +opa(e).toFixed(2), gradientBehind: img}; };
"""
CHECKS = {
 '/': ['.walk-step .walk-t', '.walk-step p', '.walk-step .walk-n', '.pill-solid', '.tc-kick .mono', '.nav a', '.lang-sw a', '.depb-k', '.depb-c', '.pmc-tag', '.ft3-h', '.ft3-links a', '.ft3-bot p', '.ft3-soc', '.cmpt-note', '.cf-d', '.tiny', '.tc-info>p', '.lead'],
 '/tours/': ['.fo .fo-l', '.fo.is-soon .fo-l', '.fo-n', '.fo-s', '.pmc-soon', '.stamp-badge', '.lc-soon', '.lc-len', '.lc-tags', '.all-count', '.sortl .mono', '.linkbtn', '.fg summary'],
 '/tours/imperial-vienna/': ['.rt-free', '.crumbs a', '.crumbs span', '.tc-facts dt', '.kv dt'],
 '/cities/': ['.stamp-badge', '.lc-soon', '.stamp-iss'],
 '/how-it-works/': ['.hw-soon', '.hw-n'],
 '/stories/': ['.pmc-soon', '.pmc-tag'],
 '/press/': ['.sw .mono', '.kit-dl'],
 '/help/': ['.faqp-gh', '.faqp-jump a', '.qn'],
 '/privacy/': ['.lg-tbl thead th', '.pm p a', '.lg-meta'],
 '/about/': ['.pm p a'],
}
out = {'contrast': [], 'focus': [], 'links': [], 'tap': {}, 'reduced': {}}
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in ('', '/de'):
        for w in (1440, 390):
            pg = b.new_page(viewport={'width': w, 'height': 900})
            for path, sels in CHECKS.items():
                pg.goto(U(lang + path)); pg.wait_for_timeout(400)
                if path == '/':   # put the walk in the middle: one active step, others inactive
                    pg.evaluate("document.querySelector('#ask').scrollIntoView()"); pg.mouse.wheel(0, 900); pg.wait_for_timeout(800)
                for s in sels:
                    r = pg.evaluate("(s)=>{" + LUM + "const els=[...document.querySelectorAll(s)].filter(e=>e.getBoundingClientRect().width&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('[hidden],.sr,details:not([open])>:not(summary)'));"
                                    "return els.slice(0,40).map(e=>({cls:(e.closest('.walk-step')||e).className.toString().split(' ').slice(-1)[0],t:e.textContent.trim().slice(0,22),...eff(e)}))}", s)
                    if not r: out['contrast'].append({'page': lang+path, 'w': w, 'sel': s, 'missing': True}); continue
                    worst = min(r, key=lambda x: x['ratio'] / x['need'])
                    out['contrast'].append({'page': lang+path, 'w': w, 'sel': s, 'n': len(r), **worst, 'pass': worst['ratio'] >= worst['need']})
            # focus: tab through the page, outline must be visible and 3:1 against what is behind it
            for path in ('/', '/tours/', '/tours/imperial-vienna/', '/help/', '/contact/'):
                pg.goto(U(lang + path)); pg.wait_for_timeout(300)
                for i in range(70):
                    pg.keyboard.press('Tab')
                    r = pg.evaluate("()=>{" + LUM + "const e=document.activeElement;if(!e||e===document.body)return null;let c=getComputedStyle(e);if(c.outlineStyle==='none'){const a=getComputedStyle(e,'::after');if(a.outlineStyle!=='none')c=a;}const oc=P(c.outlineColor);const {bg}=bgOf(e.parentElement||e);"
                                    "const ring=c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>=2;const sh=c.boxShadow!=='none';return {el:(e.className&&typeof e.className==='string'?'.'+e.className.split(' ')[0]:e.tagName)+' '+(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,18),"
                                    "ring,shadow:sh,w:c.outlineWidth,ratio:oc?+CR(over(oc,bg),bg).toFixed(2):0,visible:e.getBoundingClientRect().width>0}}")
                    if r: out['focus'].append({'page': lang+path, 'w': w, **r})
            # inline links in running text: underlined or 3:1 against the surrounding text
            for path in ('/about/', '/privacy/', '/help/', '/terms/', '/partners/'):
                pg.goto(U(lang + path)); pg.wait_for_timeout(250)
                out['links'] += [{'page': lang+path, 'w': w, **x} for x in pg.evaluate("()=>{" + LUM + "return [...document.querySelectorAll('.pm main p a, .pm main li a')].filter(a=>!a.className&&a.getBoundingClientRect().width).slice(0,12).map(a=>{const c=getComputedStyle(a);const pc=P(getComputedStyle(a.parentElement).color);const ac=P(c.color);"
                    "return {t:a.textContent.trim().slice(0,20),underline:c.textDecorationLine.includes('underline'),vsText:+CR(ac,pc).toFixed(2),...eff(a)}})}")]
            pg.close()
    # departure-board / phone skip buttons: expanded hit area must not take clicks from the play button
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(U('/')); pg.wait_for_timeout(500)
    out['tap'] = pg.evaluate("""()=>{const sk=[...document.querySelectorAll('.hero .sk')], pl=document.querySelector('.hero .pl');const R=e=>e.getBoundingClientRect();const res=[];
      for(const s of sk){const r=R(s),a=getComputedStyle(s,'::after');const ins=parseFloat(a.top);
        // the ::after box in screen pixels (the mockup is scaled)
        const sc=r.width/s.offsetWidth;const hx={l:r.left+ins*sc,t:r.top+ins*sc,r:r.right-ins*sc,b:r.bottom-ins*sc};
        const p=R(pl);const ov=Math.max(0,Math.min(hx.r,p.right)-Math.max(hx.l,p.left))*Math.max(0,Math.min(hx.b,p.bottom)-Math.max(hx.t,p.top));
        const pts=[[hx.l+1,(hx.t+hx.b)/2],[hx.r-1,(hx.t+hx.b)/2],[(hx.l+hx.r)/2,hx.t+1],[(hx.l+hx.r)/2,hx.b-1]].map(([x,y])=>{const h=document.elementFromPoint(x,y);return h&&h.closest('.sk')===s?'sk':(h&&h.closest('button')?'other button':'none')});
        res.push({label:s.getAttribute('aria-label'),visual:[Math.round(r.width),Math.round(r.height)],hit:[Math.round(hx.r-hx.l),Math.round(hx.b-hx.t)],overlapWithPlay:Math.round(ov),edgeHits:pts});}
      return res}""")
    # click inside the extra ring: the skip action runs, the play button does not
    s = pg.query_selector('.hero .sk[aria-label="Next sentence"]'); r = s.bounding_box()
    before = pg.evaluate("document.querySelector('.hero .np-cap').textContent")
    pg.mouse.click(r['x'] + r['width'] + 2, r['y'] + r['height'] / 2); pg.wait_for_timeout(300)
    after = pg.evaluate("document.querySelector('.hero .np-cap').textContent"); playing = pg.evaluate("document.querySelector('.hero .pl').getAttribute('aria-label')")
    out['tap_click'] = {'caption_changed': before != after, 'play_label_after': playing}
    pg.close()
    # reduced motion
    ctx = b.new_context(reduced_motion='reduce', viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    pg.goto(U('/')); pg.wait_for_timeout(1200)
    out['reduced']['transitions_nonzero'] = pg.evaluate("[...document.querySelectorAll('.pm *')].filter(e=>parseFloat(getComputedStyle(e).transitionDuration)>0).length")
    out['reduced']['running_css_animations'] = pg.evaluate("document.getAnimations().filter(a=>a.playState==='running').map(a=>a.animationName||a.constructor.name).slice(0,10)")
    out['reduced']['board_flaps_hidden'] = pg.evaluate("[...document.querySelectorAll('.fx .ft,.fx .fb')].every(e=>getComputedStyle(e).display==='none')")
    pg.evaluate("document.querySelector('#ask').scrollIntoView()")
    xs = []
    for i in range(8):
        pg.mouse.wheel(0, 260); pg.wait_for_timeout(120)
        xs.append(pg.evaluate("(()=>{const h=document.querySelector('[data-hermit-walk] .walk-art');const r=h&&h.shadowRoot;return document.querySelector('.walk-step.is-active')?.querySelector('.walk-t')?.textContent||''})()"))
    out['reduced']['walk_active_steps_seen'] = xs
    out['reduced']['walk_reports_reduce'] = pg.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    ctx.close(); b.close()
json.dump(out, open(sys.argv[2], 'w'), indent=1)
c = out['contrast']; print('contrast checks', len(c), 'fail', sum(1 for x in c if x.get('pass') is False), 'missing', sum(1 for x in c if x.get('missing')))
f = out['focus']; print('focus stops', len(f), 'no ring', sum(1 for x in f if not x['ring'] and not x['shadow']), 'ring <3:1', sum(1 for x in f if x['ring'] and x['ratio'] < 3))
print('tap', out['tap'], out['tap_click']); print('reduced', out['reduced'])
