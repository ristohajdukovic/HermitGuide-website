# For each inline style value pattern (static, no template vars): remove it from every element that carries it and
# check whether the element or its descendants change (computed style of the declared props + boxes). Redundant = no change anywhere.
import json, sys, re
from collections import defaultdict
from playwright.sync_api import sync_playwright
PAGES=['/','/tours/','/tours/imperial-vienna/','/cities/','/cities/vienna/','/how-it-works/','/stories/','/help/','/about/','/press/','/partners/','/contact/','/get-app/','/privacy/','/terms/','/imprint/']
JS=r"""() => { const res = {}; const els = [...document.querySelectorAll('.pm [style]')].filter(e => !e.closest('#walk-art'));
 const snap = (e) => [e, ...e.querySelectorAll('*')].map(n => { const r = n.getBoundingClientRect(); const c = getComputedStyle(n); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height), c.color, c.fontSize, c.display, c.transform, c.minHeight, c.position, c.alignItems, c.marginTop, c.maxWidth, c.padding, c.gap, c.lineHeight, c.boxShadow].join('|'); }).join('/');
 for (const e of els) { const st = e.getAttribute('style'); const k = st.trim(); if (!k) { (res[''] = res[''] || [0, 0])[0]++; continue; }
   const before = snap(e.parentElement || e); e.removeAttribute('style'); const after = snap(e.parentElement || e); e.setAttribute('style', st);
   const o = res[k] = res[k] || [0, 0]; o[0]++; if (before !== after) o[1]++; }
 return res; }"""
agg=defaultdict(lambda:[0,0])
with sync_playwright() as p:
  b=p.chromium.launch()
  for w in (390,1440):
    pg=b.new_page(viewport={'width':w,'height':900})
    for lang in ('','/de'):
      for u in PAGES:
        pg.goto(f'http://localhost:{sys.argv[1]}{lang}{u}'); pg.wait_for_timeout(300)
        for k,(n,ch) in pg.evaluate(JS).items(): agg[k][0]+=n; agg[k][1]+=ch
  b.close()
for k,(n,ch) in sorted(agg.items(), key=lambda x:-x[1][0]): print(f'{"REDUNDANT" if ch==0 else "needed   "} {n:4} {ch:4}  {k[:90]}')
