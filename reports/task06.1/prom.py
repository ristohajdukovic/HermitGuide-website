"""Character prominence and text/scene sync on the walk.
Usage: python3 prom.py BASE OUT.json [lang]
For each viewport: walker heights (px and share of the stage), sky share above the first roofline, and per step the scroll
interval in which (a) the step is active, (b) its heading and availability line are fully readable (not under header or
pinned art), and (c) its story pop is shown in the stage: the overlap of (b) and (c) is the 'together' interval."""
import json, sys
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1], sys.argv[2]
LANG = sys.argv[3] if len(sys.argv) > 3 else ''
POPS = ['join', 'pace', 'detour', 'ask-a']
VIEWS = [(1440, 900), (1440, 700), (1180, 800), (768, 1024), (390, 844), (360, 640), (844, 390)]
R = {}
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h in VIEWS:
        pg = br.new_page(viewport={'width': w, 'height': h})
        pg.goto(BASE + LANG + '/', wait_until='networkidle'); pg.wait_for_timeout(400)
        top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
        hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
        rows, y = [], int(top - h)
        while y < top + hgt:
            pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(45)
            s = pg.evaluate("""(pops) => { const sec = document.getElementById('ask'), host = sec.querySelector('.walk-art'), w = host.__hw;
              if (w && w.readScroll) { w.target = w.readScroll(); w.hermit.pos = w.target; if (w.mate) w.mate.pos = w.mateTarget(w.target); w.story(); }
              const stage = sec.querySelector('.walk-stage').getBoundingClientRect();
              const hdr = document.querySelector('header, .hdr, #site-header'); const hb = hdr ? hdr.getBoundingClientRect().bottom : 0;
              const pinned = stage.width > innerWidth * .8;
              const steps = [...sec.querySelectorAll('.walk-step')];
              const act = steps.findIndex(x => x.classList.contains('is-active'));
              const readable = steps.map(st => { const a = st.querySelector('.walk-t').getBoundingClientRect(), b = st.querySelector('.walk-av').getBoundingClientRect();
                 const topLimit = pinned ? Math.max(hb, stage.bottom) : hb; return a.top >= topLimit - 1 && b.bottom <= innerHeight + 1; });
              const sr = host.shadowRoot; const shown = pops.map(k => { const e = sr && sr.querySelector('.hw-poi-' + k); return !!(e && e.classList.contains('is-near')); });
              return { act, readable, shown }; }""", POPS)
            rows.append((y - int(top), s))
            y += 10
        # intervals per step
        st = {}
        for k in range(4):
            active = [r for r, s in rows if s['act'] == k]
            together = [r for r, s in rows if s['act'] == k and s['readable'][k] and s['shown'][k]]
            readable_active = [r for r, s in rows if s['act'] == k and s['readable'][k]]
            st[k + 1] = {'active_px': len(active) * 10, 'readable_while_active_px': len(readable_active) * 10, 'together_px': len(together) * 10}
        # walkers' size in the middle of step 2 (café stop)
        mid2 = [r for r, s in rows if s['act'] == 1]
        if mid2:
            pg.evaluate(f'scrollTo(0,{int(top) + mid2[len(mid2) // 3]})'); pg.wait_for_timeout(2200)
        size = pg.evaluate("""() => { const host = document.querySelector('#ask .walk-art'), sr = host.shadowRoot, st = host.getBoundingClientRect();
            const hb = sr.querySelector('.hw-hermit .hw-h-body').getBoundingClientRect(), mb = sr.querySelector('.hw-companion .hw-h-body').getBoundingClientRect();
            const svg = sr.querySelector('svg').getBoundingClientRect(), w = host.__hw;
            const skyTop = Math.max(0, svg.top - st.top + 0);   // art y=0 position in the stage
            return { stage: [Math.round(st.width), Math.round(st.height)], hermit_px: Math.round(hb.height), companion_px: Math.round(mb.height),
                     hermit_share: +(hb.height / st.height).toFixed(3), zoom: +w.zoom.toFixed(3),
                     visible_art_y: [Math.round(w.cam.y - w.vh / 2), Math.round(w.cam.y + w.vh / 2)] }; }""")
        pg.screenshot(path=OUT.replace('.json', f'_{w}x{h}.png'))
        R[f'{w}x{h}'] = {'section_h': hgt, 'size': size, 'steps': st}
        print(w, h, hgt, size, st, flush=True)
        pg.close()
    br.close()
json.dump(R, open(OUT, 'w'), indent=1)
