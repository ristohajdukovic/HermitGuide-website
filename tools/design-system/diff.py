"""Computed-style diff: every element (and ::before/::after) of every page, old site vs new site, at several widths."""
import json, sys
from collections import defaultdict, Counter
from pathlib import Path
from playwright.sync_api import sync_playwright
OLD, NEW = sys.argv[1], sys.argv[2]
widths = [int(w) for w in sys.argv[3].split(',')]
site = Path('/home/claude/ds/baseline-site')
langs = sys.argv[4] if len(sys.argv) > 4 else 'en'
pages = sorted(str(p.relative_to(site).parent) for p in site.rglob('index.html'))
if langs == 'en': pages = [p for p in pages if not p.startswith('de')]
elif langs == 'de': pages = [p for p in pages if p.startswith('de')]
PROPS = ['display','position','top','left','right','bottom','z-index','float','width','height','min-height','max-width','margin-top','margin-right','margin-bottom','margin-left',
 'padding-top','padding-right','padding-bottom','padding-left','border-top-width','border-right-width','border-bottom-width','border-left-width','border-top-style','border-top-color','border-bottom-color',
 'border-top-left-radius','border-top-right-radius','border-bottom-left-radius','border-bottom-right-radius','color','background-color','background-image','font-size','font-weight','font-style','line-height',
 'letter-spacing','text-transform','text-align','text-decoration-line','white-space','opacity','transform','box-shadow','outline-style','gap','row-gap','grid-template-columns','flex-direction','flex-wrap',
 'justify-content','align-items','overflow-x','overflow-y','visibility','cursor','object-fit','fill','stroke','list-style-type','content']
JS = """(props) => { const out = []; const all = document.querySelectorAll('body *');
  for (const e of all) { const row = []; for (const pe of [null, '::before', '::after']) { const c = getComputedStyle(e, pe);
      if (pe && (c.content === 'none' || c.content === 'normal')) { row.push(null); continue; }
      const v = props.map(p => p === 'font-family' ? c.fontFamily.split(',')[0] : c.getPropertyValue(p)); row.push(v); }
    const r = e.getBoundingClientRect(); row.push([Math.round(r.x), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height)]);
    out.push([e.tagName + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\\s+/).slice(0,3).join('.') : ''), row]); }
  return out; }"""
summary = Counter(); examples = defaultdict(list); geo = Counter(); geo_ex = defaultdict(list)
def load(pg, url):
    pg.goto(url); pg.wait_for_timeout(350)
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(100)
    return pg.evaluate(JS, PROPS)
with sync_playwright() as p:
    b = p.chromium.launch(); po = b.new_page(); pn = b.new_page()
    for w in widths:
        for pgx in (po, pn): pgx.set_viewport_size({'width': w, 'height': 900})
        for rel in pages:
            path = '' if rel == '.' else rel + '/'
            a = load(po, f'http://localhost:{OLD}/{path}'); c = load(pn, f'http://localhost:{NEW}/{path}')
            if len(a) != len(c): summary[('DOM size differs', rel)] += 1; continue
            for (tag, ra), (_, rc) in zip(a, c):
                for k, pe in enumerate(('', '::before', '::after')):
                    x, y = ra[k], rc[k]
                    if x == y: continue
                    if x is None or y is None:
                        key = (tag.split('.')[0] + '.' + '.'.join(tag.split('.')[1:2]), pe, 'pseudo present', '', '')
                        summary[key] += 1; continue
                    for i, prop in enumerate(PROPS):
                        if x[i] != y[i] and prop not in ('width', 'height', 'top', 'left', 'right', 'bottom'):
                            key = ('.'.join(tag.split('.')[:3]), pe, prop, x[i][:40], y[i][:40]); summary[key] += 1
                            if len(examples[key]) < 3: examples[key].append(f'{rel}@{w}')
                if ra[3] != rc[3]:
                    gkey = '.'.join(tag.split('.')[:3]); geo[gkey] += 1
                    if len(geo_ex[gkey]) < 2: geo_ex[gkey].append(f'{rel}@{w} {ra[3]} -> {rc[3]}')
    b.close()
res = {'style': [[list(k), n, examples[k]] for k, n in summary.most_common()], 'geometry': [[k, n, geo_ex[k]] for k, n in geo.most_common()]}
Path(sys.argv[5] if len(sys.argv) > 5 else '/home/claude/ds/diff.json').write_text(json.dumps(res, indent=0))
print('style differences:', len(summary), 'kinds,', sum(summary.values()), 'instances; elements moved/resized:', sum(geo.values()))
for k, n, ex in res['style'][:60]: print(f'  {n:>5}  {k[0][:42]:<42} {k[1]:<8} {k[2]:<22} {k[3]!r:>26} -> {k[4]!r:<26} {ex[:2]}')
