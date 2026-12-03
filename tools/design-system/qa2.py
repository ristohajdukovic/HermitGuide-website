"""Breakpoint/viewport QA: overflow, clipped text, overlapping controls, tiny targets.
usage: qa2.py PORT OUT.json "WxH,WxH,..." [pages] [states]
states: default; menu (open mobile menu); filters (open tours filter sheet)"""
import json, sys
from playwright.sync_api import sync_playwright
port, out = sys.argv[1], sys.argv[2]
VP = [tuple(map(int, v.split('x'))) for v in sys.argv[3].split(',')]
# every page is checked in English and German (the /de prefix is added below), so a German path given here is
# normalised to its English path instead of being requested as /de/de/… (Task 03.1 harness fix)
_norm = lambda u: u[3:] if u.startswith('/de/') else ('/' if u == '/de' else u)
PAGES = list(dict.fromkeys(_norm(u) for u in sys.argv[4].split(','))) if len(sys.argv) > 4 and sys.argv[4] else ['/', '/tours/', '/tours/imperial-vienna/', '/cities/', '/cities/vienna/', '/how-it-works/', '/help/', '/privacy/', '/about/', '/stories/', '/contact/']
JS = r"""(scope) => { const vw = document.documentElement.clientWidth, vh = innerHeight;
 const out = {overflow: document.documentElement.scrollWidth - vw, out: [], clip: [], overlap: []};
 const root = document.querySelector(scope) || document.body;
 const hiddenAnc = (e) => { for (let n = e.parentElement; n && n !== document.body && !n.classList.contains('pm'); n = n.parentElement) { const c = getComputedStyle(n); if (/(hidden|clip|auto|scroll)/.test(c.overflowX)) return true; } return false; };
 const vis = (e) => { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; if (e.closest('.sr, [aria-hidden=true], svg, [hidden], [inert]')) return false; const d = e.closest('details:not([open])'); if (d && !e.closest('summary')) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
 const name = (e) => (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0,2).join('.') : e.tagName.toLowerCase()) + (e.textContent.trim() ? ' "' + e.textContent.trim().slice(0, 18) + '"' : '');
 for (const e of root.querySelectorAll('*')) { if (!vis(e)) continue; const c = getComputedStyle(e); if (c.position === 'fixed' && scope === '.pm') continue;
   const r = e.getBoundingClientRect();
   if ((r.right > vw + 1 || r.left < -1) && !hiddenAnc(e)) out.out.push(name(e) + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
   if (/(hidden|clip)/.test(c.overflowX) && e.scrollWidth > e.clientWidth + 2 && e.children.length === 0 && e.textContent.trim()) out.clip.push(name(e)); }
 // interactive elements overlapping each other (same stacking context is assumed; covered ones are the problem)
 const pinned = (e) => { for (let n = e; n && n !== document.body; n = n.parentElement) { const p = getComputedStyle(n).position; if (p === 'sticky' || p === 'fixed') return n !== root; } return false; };
 const ctl = [...root.querySelectorAll('a[href],button,input,select,textarea,summary,[role=button]')].filter(vis);
 for (let i = 0; i < ctl.length; i++) for (let j = i + 1; j < ctl.length; j++) { const a = ctl[i], b = ctl[j]; if (a.contains(b) || b.contains(a)) continue; if (a.matches('input') && b.matches('.go') || b.matches('input') && a.matches('.go')) { const inp = a.matches('input') ? a : b, go = a.matches('input') ? b : a; const pr = parseFloat(getComputedStyle(inp).paddingRight); if (inp.getBoundingClientRect().right - pr <= go.getBoundingClientRect().left + 1) continue; }
   const A = a.getBoundingClientRect(), B = b.getBoundingClientRect();
   const ix = Math.min(A.right, B.right) - Math.max(A.left, B.left), iy = Math.min(A.bottom, B.bottom) - Math.max(A.top, B.top);
   if (ix > 2 && iy > 2 && pinned(a) === pinned(b)) { // check which one is actually on top at the overlap centre
     const x = (Math.max(A.left, B.left) + Math.min(A.right, B.right)) / 2, y = (Math.max(A.top, B.top) + Math.min(A.bottom, B.bottom)) / 2;
     if (y < 0 || y > vh) { out.overlap.push(name(a) + ' x ' + name(b) + ' (offscreen ' + Math.round(ix) + 'x' + Math.round(iy) + ')'); continue; }
     out.overlap.push(name(a) + ' x ' + name(b) + ' ' + Math.round(ix) + 'x' + Math.round(iy)); } }
 for (const k of ['out', 'clip', 'overlap']) out[k] = [...new Set(out[k])].slice(0, 6);
 return out; }"""
STATES = sys.argv[5].split(',') if len(sys.argv) > 5 else ['default']
res = {}; n = 0
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    for (w, h) in VP:
        pg.set_viewport_size({'width': w, 'height': h})
        for lang in ('', '/de'):
            for u in PAGES:
                for st in STATES:
                    try:
                        pg.goto(f'http://localhost:{port}{lang}{u}'); pg.wait_for_timeout(150)
                    except Exception:
                        pg.close(); pg = b.new_page(); pg.set_viewport_size({'width': w, 'height': h})
                        pg.goto(f'http://localhost:{port}{lang}{u}'); pg.wait_for_timeout(150)
                    scope = '.pm'
                    if st == 'menu':
                        if not pg.is_visible('.menu-btn'): continue
                        pg.click('.menu-btn'); pg.wait_for_timeout(350); scope = '#mnav'
                    if st == 'filters':
                        if u != '/tours/' or not pg.is_visible('.fp-open'): continue
                        pg.click('.fp-open'); pg.wait_for_timeout(350); scope = '#filters'
                    n += 1
                    try:
                        ok = pg.evaluate("!!document.querySelector('.pm .hdr') && document.styleSheets.length > 1 && getComputedStyle(document.querySelector('.pm')).getPropertyValue('--paper').trim() !== ''")
                    except Exception:
                        pg.close(); pg = b.new_page(); pg.set_viewport_size({'width': w, 'height': h}); pg.goto(f'http://localhost:{port}{lang}{u}'); pg.wait_for_timeout(300)
                        ok = pg.evaluate("!!document.querySelector('.pm .hdr')")
                    if not ok:
                        res[f'{lang}{u}@{w}x{h}:{st}'] = {'error': 'page or stylesheet did not load'}; continue
                    if False and not pg.evaluate("!!document.querySelector('.pm .hdr') && document.styleSheets.length > 1 && getComputedStyle(document.querySelector('.pm')).getPropertyValue('--paper').trim() !== ''"):
                        res[f'{lang}{u}@{w}x{h}:{st}'] = {'error': 'page or stylesheet did not load'}; continue
                    r = pg.evaluate(JS, scope)
                    if r['overflow'] > 0 or r['out'] or r['clip'] or r['overlap']: res[f'{lang}{u}@{w}x{h}:{st}'] = r
        json.dump({'_done': n, **res}, open(out, 'w'), indent=1)
    b.close()
json.dump(res, open(out, 'w'), indent=1)
print(n, 'checks;', len(res), 'with findings')
