import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
port, outname = sys.argv[1], sys.argv[2]
site = Path(sys.argv[3])
pages = sorted(str(p.relative_to(site).parent) for p in site.rglob('index.html'))
probe = Path('/home/claude/ds/probe.js').read_text()
res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        for rel in pages:
            pg.goto(f'http://localhost:{port}/' + ('' if rel == '.' else rel + '/')); pg.wait_for_timeout(250)
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            res[f'{w}:{rel}'] = pg.evaluate(probe)
        pg.close()
    b.close()
Path(outname).write_text(json.dumps(res))
print(len(res), 'renders')
