import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
port = sys.argv[1]; site = Path('/home/claude/ds/baseline-site')
pages = sorted(str(p.relative_to(site).parent) for p in site.rglob('index.html'))
W = [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920, 2560]
JS = """() => { const vw = document.documentElement.clientWidth; const out = {overflow: document.documentElement.scrollWidth - vw, out: [], clip: []};
  const hiddenAnc = (e) => { for (let n = e.parentElement; n && n !== document.body && !n.classList.contains("pm"); n = n.parentElement) { const c = getComputedStyle(n); if (/(hidden|clip|auto|scroll)/.test(c.overflowX)) return true; } return false; };
  for (const e of document.querySelectorAll('.pm *')) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || c.position === 'fixed') continue;
    if (e.closest('.sr, [aria-hidden=true], svg, .mnav')) continue;
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    if ((r.right > vw + 1 || r.left < -1) && !hiddenAnc(e)) out.out.push((e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : e.tagName) + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
    if (/(hidden|clip)/.test(c.overflowX) && e.scrollWidth > e.clientWidth + 2 && e.children.length === 0 && e.textContent.trim()) out.clip.push((typeof e.className === 'string' ? e.className : e.tagName) + ': ' + e.textContent.trim().slice(0, 24)); }
  out.out = out.out.slice(0, 5); out.clip = out.clip.slice(0, 5); return out; }"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    for w in W:
        pg.set_viewport_size({'width': w, 'height': 900})
        for rel in pages:
            pg.goto(f'http://localhost:{port}/' + ('' if rel == '.' else rel + '/')); pg.wait_for_timeout(200)
            r = pg.evaluate(JS)
            if r['overflow'] > 0 or r['out'] or r['clip']: res[f'{rel}@{w}'] = r
    b.close()
Path(sys.argv[2]).write_text(json.dumps(res, indent=1))
print(len(pages) * len(W), 'page/width combinations;', len(res), 'with findings')
for k, v in list(res.items())[:25]: print(' ', k, v)
