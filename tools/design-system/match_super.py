"""For every selector part in the stylesheet, record which elements (and pseudo-element) it matches on every built page."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/claude/ds')
from cssparse import parse
from selx import split_list, for_matching

css = Path(sys.argv[1]).read_text(); site = Path(sys.argv[2]); port = sys.argv[3]
R = [r for r in parse(css) if not r['sel'].startswith('@')]
parts = sorted(set(json.loads(Path('/home/claude/ds/superset_map.json').read_text()).values()))
pages = sorted(str(p.relative_to(site).parent) for p in site.rglob('index.html') if not str(p.relative_to(site)).startswith('de'))
JS = """(sels) => { const all = [...document.querySelectorAll('*')]; const idx = new Map(all.map((e, i) => [e, i]));
  const out = {}; for (const s of sels) { try { const m = document.querySelectorAll(s); if (m.length) out[s] = [...m].map(e => idx.get(e)); } catch (e) { out[s] = 'ERR'; } } return out; }"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1440, 'height': 900})
    for rel in pages:
        for state in ('', 'menu', 'search', 'nores'):
            pg.goto(f'http://localhost:{port}/' + ('' if rel == '.' else rel + '/')); pg.wait_for_timeout(250)
            if state in ('search', 'nores'):   # search popup open, with results and without
                if not pg.query_selector('#q'): continue
                pg.fill('#q', 'vi' if state == 'search' else 'zzqx'); pg.wait_for_timeout(300)
                if state == 'nores':
                    try: pg.click('#tours, .tl-bar', timeout=600)
                    except Exception: pass
            if state == 'menu':   # a second snapshot with the open states that only exist after interaction
                pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(150)
                try: pg.click('.menu-btn', timeout=1500); pg.wait_for_timeout(200)
                except Exception: pass
                try: pg.click('.fp-open', timeout=800); pg.wait_for_timeout(150)
                except Exception: pass
                pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            m = pg.evaluate(JS, parts)
            for s, ids in m.items():
                if ids == 'ERR': res.setdefault(s, 'ERR'); continue
                res.setdefault(s, [])
                if res[s] != 'ERR': res[s] += [f'{rel}|{state}|{i}' for i in ids]
            pg.set_viewport_size({'width': 1440, 'height': 900})
    b.close()
Path('/home/claude/ds/matches_super.json').write_text(json.dumps(res))
print(len(parts), 'selector parts;', sum(1 for v in res.values() if v and v != 'ERR'), 'match something;', sum(1 for v in res.values() if v == 'ERR'), 'invalid')
