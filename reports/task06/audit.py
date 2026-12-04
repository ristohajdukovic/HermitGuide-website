"""Task 06 audit of the walk section, departure board and phone demo.
Usage: python3 audit.py BASE OUTDIR   (BASE e.g. http://localhost:8772 or http://localhost:8772/preview)"""
import json, sys, time
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1], sys.argv[2]
R = {}

COUNT_RAF = """
window.__raf = 0; const _r = window.requestAnimationFrame.bind(window);
window.requestAnimationFrame = (f) => { window.__raf++; return _r(f); };
window.__ls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__ls += e.value; }).observe({type: 'layout-shift', buffered: true});
"""

def walk_state(pg):
    return pg.evaluate("""() => { const h = document.querySelector('#ask .walk-art'); const w = h && h.__hw;
      const steps = [...document.querySelectorAll('#ask .walk-step')];
      return { pos: w && w.hermit ? +w.hermit.pos.toFixed(4) : null, target: w ? +(+w.target).toFixed(4) : null,
               active: steps.findIndex(s => s.classList.contains('is-active')),
               stageTop: Math.round(document.querySelector('#ask .walk-stage').getBoundingClientRect().top) }; }""")

def metrics(cdp):
    m = {x['name']: x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    return {k: m[k] for k in ('LayoutCount', 'RecalcStyleCount', 'ScriptDuration', 'TaskDuration', 'LayoutDuration', 'RecalcStyleDuration', 'Nodes', 'JSEventListeners')}

def diff(a, b):
    return {k: round(b[k] - a[k], 3) for k in a}

with sync_playwright() as p:
    br = p.chromium.launch()
    # ---- heights
    H = {}
    for lang in ('', '/de'):
        for w, h in ((1440, 900), (1440, 700), (1180, 800), (980, 800), (768, 1024), (430, 932), (390, 844), (360, 640), (844, 390)):
            pg = br.new_page(viewport={'width': w, 'height': h})
            pg.goto(BASE + lang + '/', wait_until='networkidle'); pg.wait_for_timeout(300)
            H[f'{lang or "en"} {w}x{h}'] = pg.evaluate("[document.getElementById('ask').offsetHeight, document.documentElement.scrollHeight]")
            pg.close()
    R['heights'] = H

    # ---- scroll mapping: where each step becomes active, stage pinning, hermit progress (EN)
    S = {}
    for w, h in ((1440, 900), (768, 1024), (390, 844), (844, 390)):
        ctx = br.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
        pg.goto(BASE + '/', wait_until='networkidle'); pg.wait_for_timeout(400)
        top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
        hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
        rows, last = [], None
        y = int(top - h)
        while y < top + hgt + 50:
            pg.evaluate(f"scrollTo(0,{y})"); pg.wait_for_timeout(60)
            st = pg.evaluate("""() => { const h = document.querySelector('#ask .walk-art'); const w = h && h.__hw; if (w && w.readScroll) w.target = w.readScroll();
               const steps = [...document.querySelectorAll('#ask .walk-step')];
               return { t: w ? +(+w.target).toFixed(3) : null, a: w && w.activeStep !== undefined ? w.activeStep : steps.findIndex(s => s.classList.contains('is-active')),
                        st: Math.round(document.querySelector('#ask .walk-stage').getBoundingClientRect().top) }; }""")
            key = st['a']
            if key != last:
                rows.append({'scroll_from_section_top': y - int(top), 'active': key, 'target': st['t'], 'stage_top': st['st']})
                last = key
            y += 20
        S[f'{w}x{h}'] = {'section_top': int(top), 'section_h': hgt, 'changes': rows}
        ctx.close()
    R['scroll_map'] = S

    # ---- runtime cost: idle in view, idle out of view, a scroll through the section, rapid scroll, reverse
    P = {}
    for w, h in ((1440, 900), (390, 844)):
        ctx = br.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script(COUNT_RAF); pg = ctx.new_page()
        cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
        pg.goto(BASE + '/', wait_until='networkidle'); pg.wait_for_timeout(800)
        top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
        hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
        out = {}
        # idle at the top of the page (section out of view)
        pg.evaluate('window.__raf = 0'); a = metrics(cdp); pg.wait_for_timeout(3000)
        out['idle_out_of_view_3s'] = dict(diff(a, metrics(cdp)), raf=pg.evaluate('window.__raf'))
        # idle in view (mid-section)
        pg.evaluate(f"scrollTo(0,{top + hgt * 0.4})"); pg.wait_for_timeout(2500)
        pg.evaluate('window.__raf = 0'); a = metrics(cdp); pg.wait_for_timeout(3000)
        out['idle_in_view_3s'] = dict(diff(a, metrics(cdp)), raf=pg.evaluate('window.__raf'))
        # scripted scroll through the section, frame times recorded
        pg.evaluate(f"scrollTo(0,{top - h})"); pg.wait_for_timeout(1500)
        a = metrics(cdp)
        fr = pg.evaluate(f"""async () => {{ const ts = []; let y = {top - h}; const end = {top + hgt};
            const r0 = window.requestAnimationFrame;
            await new Promise(res => {{ function f(t) {{ ts.push(t); y += 18; scrollTo(0, y); if (y < end) r0(f); else res(); }} r0(f); }});
            await new Promise(res => setTimeout(res, 1200));
            const d = ts.slice(1).map((t, i) => t - ts[i]); d.sort((x, y) => x - y);
            return {{ frames: d.length, p50: d[Math.floor(d.length * .5)], p95: d[Math.floor(d.length * .95)], max: d[d.length - 1], over33: d.filter(x => x > 33.4).length }}; }}""")
        out['scroll_through'] = dict(diff(a, metrics(cdp)), **fr)
        # rapid jump past the section and back; settled state must match the scroll position
        pg.evaluate(f"scrollTo(0,{top + hgt + 400})"); pg.wait_for_timeout(50)
        pg.evaluate(f"scrollTo(0,{top + hgt * 0.55})"); pg.wait_for_timeout(2500)
        s1 = walk_state(pg)
        pg.evaluate(f"scrollTo(0,{top + hgt * 0.15})"); pg.wait_for_timeout(2500)
        s2 = walk_state(pg)
        out['rapid_then_reverse'] = {'mid': s1, 'back_to_15pct': s2, 'settled': abs((s1['pos'] or 0) - (s1['target'] or 0)) < .002 and abs((s2['pos'] or 0) - (s2['target'] or 0)) < .002}
        out['cls_total'] = round(pg.evaluate('window.__ls'), 4)
        out['dom_nodes_light'] = pg.evaluate("document.getElementsByTagName('*').length")
        out['dom_nodes_walk_shadow'] = pg.evaluate("(() => { const h = document.querySelector('#ask .walk-art'); return h && h.shadowRoot ? h.shadowRoot.querySelectorAll('*').length : 0; })()")
        out['running_animations'] = pg.evaluate("document.getAnimations().filter(a => a.playState === 'running').length")
        out['listeners_window'] = cdp.send('Runtime.evaluate', {'expression': 'window', 'objectGroup': 'x'})['result']['objectId']
        lw = cdp.send('DOMDebugger.getEventListeners', {'objectId': out['listeners_window']})['listeners']
        out['listeners_window'] = sorted(f"{l['type']}{'(passive)' if l.get('passive') else ''}" for l in lw)
        P[f'{w}x{h}'] = out
        ctx.close()
    R['runtime'] = P

    # ---- load positioned inside the section (reload while scrolled) and reduced motion
    L = {}
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + '/', wait_until='networkidle')
    top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY"); hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
    pg.evaluate(f"scrollTo(0,{top + hgt * 0.6})"); pg.wait_for_timeout(500)
    pg.reload(wait_until='networkidle'); pg.wait_for_timeout(1500)
    L['reload_inside'] = dict(walk_state(pg), scrollY=pg.evaluate('scrollY'))
    pg.screenshot(path=f'{OUT}/reload_inside_1440.png')
    ctx.close()
    for w, h in ((1440, 900), (390, 844)):
        ctx = br.new_context(viewport={'width': w, 'height': h}, reduced_motion='reduce'); ctx.add_init_script(COUNT_RAF); pg = ctx.new_page()
        pg.goto(BASE + '/', wait_until='networkidle')
        top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY"); hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
        for i, f in enumerate((0.2, 0.5)):
            pg.evaluate(f"scrollTo(0,{top + hgt * f})"); pg.wait_for_timeout(1200)
            pg.screenshot(path=f'{OUT}/reduced_{w}_{i}.png')
        pg.evaluate('window.__raf = 0'); pg.wait_for_timeout(3000)
        L[f'reduced_{w}'] = {'raf_3s_idle_in_view': pg.evaluate('window.__raf'), 'running_animations': pg.evaluate("document.getAnimations().filter(a => a.playState === 'running').length"), 'state': walk_state(pg)}
        ctx.close()
    # no JavaScript
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}, java_script_enabled=False); pg = ctx.new_page()
    pg.goto(BASE + '/', wait_until='load')
    L['nojs'] = pg.evaluate("""() => ({ steps: [...document.querySelectorAll('#ask .walk-step')].map(s => s.innerText.split('\\n')[1]),
        img: !!document.querySelector('#ask .walk-art img'), board_links: [...document.querySelectorAll('.depb a')].map(a => a.getAttribute('aria-label')) })""")
    el = pg.query_selector('#ask'); el.screenshot(path=f'{OUT}/nojs_walk_1440.png')
    ctx.close()
    R['load_states'] = L

    # ---- departure board: animation lifetime and readiness
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + '/', wait_until='networkidle')
    B = {}
    B['flip_anims_t0'] = pg.evaluate("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf-')).length")
    B['flip_iterations'] = pg.evaluate("(() => { const a = document.getAnimations().find(a => a.animationName === 'sf-top'); return a ? [a.effect.getTiming().iterations, a.effect.getTiming().duration, a.effect.getTiming().delay] : null; })()")
    pg.wait_for_timeout(30000)
    B['flip_anims_running_after_30s'] = pg.evaluate("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf-') && a.playState === 'running').length")
    B['live_link'] = pg.evaluate("[...document.querySelectorAll('.depb a.live')].map(a => [a.getAttribute('aria-label'), a.getAttribute('href'), Math.round(a.getBoundingClientRect().height)])")
    B['tiles'] = pg.evaluate("document.querySelectorAll('.depb .sf').length")
    B['nodes'] = pg.evaluate("document.querySelectorAll('.depb *').length")
    pg.locator('.depb').screenshot(path=f'{OUT}/board_1440.png')
    ctx.close()
    R['board'] = B

    # ---- phone: control sizes, names, live regions
    Ph = {}
    for w, h in ((1440, 900), (390, 844)):
        pg = br.new_page(viewport={'width': w, 'height': h}); pg.goto(BASE + '/', wait_until='networkidle')
        Ph[f'{w}'] = pg.evaluate("""() => [...document.querySelectorAll('.hero-ph button, .hero-ph a')].map(b => { const r = b.getBoundingClientRect(); return [b.getAttribute('aria-label') || b.textContent.trim(), Math.round(r.width), Math.round(r.height)]; })""")
        Ph['live_regions'] = pg.evaluate("[...document.querySelectorAll('.hero-ph [aria-live]')].map(e => [e.className, e.getAttribute('aria-live')])")
        pg.close()
    R['phone'] = Ph

    # ---- network: requests and bytes for the homepage
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    reqs = []
    pg.on('requestfinished', lambda r: reqs.append((r.url, r.sizes()['responseBodySize'], r.resource_type)))
    pg.goto(BASE + '/', wait_until='networkidle')
    top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
    pg.evaluate(f"scrollTo(0,{top})"); pg.wait_for_timeout(1500)
    R['network'] = {'requests': len(reqs), 'bytes': sum(s for _, s, _ in reqs),
                    'by_type': {t: sum(s for _, s, tt in reqs if tt == t) for t in set(t for _, _, t in reqs)},
                    'walk_assets': [(u.split('/')[-1], s) for u, s, _ in reqs if 'hermit' in u or 'pages/home' in u or 'site.css' in u]}
    ctx.close()
    br.close()

json.dump(R, open(f'{OUT}/audit.json', 'w'), indent=1)
print(json.dumps({k: R[k] for k in ('heights', 'board', 'phone', 'network')}, indent=1)[:4000])
