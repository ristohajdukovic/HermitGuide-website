"""Task 06 browser QA: walk, departure board, phone demo. Chromium (Playwright).
Usage: python3 qa6.py BASE OUT.json      e.g. http://localhost:8772/preview"""
import json, sys
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else 'ABCDE'
FX = BASE + ('/fixtures' if BASE.endswith('/preview') else '/preview/fixtures')
res = []


def check(name, ok, detail=''):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail if not ok else ''})
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  {str(detail)[:300]}'), flush=True)


COUNT = """window.__raf = 0; const _r = window.requestAnimationFrame.bind(window);
window.requestAnimationFrame = (f) => { window.__raf++; return _r(f); };
window.__ls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__ls += e.value; }).observe({type: 'layout-shift', buffered: true});"""
SPY = """window.__speak = 0; window.__cancel = +(sessionStorage.getItem('cancel') || 0);
if (window.speechSynthesis) { const ss = window.speechSynthesis;
  ss.speak = (u) => { window.__speak++; window.__u = u; window.__inflight = (window.__inflight || 0) + 1; };
  ss.cancel = () => { window.__cancel++; sessionStorage.setItem('cancel', window.__cancel); window.__inflight = 0; }; }"""
STATE = """() => { const h = document.querySelector('#ask .walk-art'), w = h && h.__hw;
  const steps = [...document.querySelectorAll('#ask .walk-step')];
  const act = steps.findIndex(s => s.classList.contains('is-active'));
  const on = [...document.querySelectorAll('#ask .walk-prog-c')].findIndex(c => c.classList.contains('is-on'));
  return { pos: w && w.hermit ? +w.hermit.pos.toFixed(4) : null, target: w ? +(+w.target).toFixed(4) : null, active: act, progOn: on,
           cur: steps.findIndex(s => s.getAttribute('aria-current') === 'step'), raf: w ? w.raf : null }; }"""


def sec(pg):
    return pg.evaluate("[document.getElementById('ask').getBoundingClientRect().top + scrollY, document.getElementById('ask').offsetHeight]")


def settle(pg, ms=1600):
    pg.wait_for_timeout(ms)
    return pg.evaluate(STATE)


with sync_playwright() as p:
    br = p.chromium.launch()
    if 'F' in ONLY:   # the one-font review configuration (persists in sessionStorage, as ?font=one sets it)
        _nc = br.new_context
        def _ctx(**kw):
            c = _nc(**kw); c.add_init_script("sessionStorage.setItem('hg-font', 'one')"); return c
        br.new_context = _ctx
        _c = br.new_context(); _p = _c.new_page(); _p.goto(BASE + '/', wait_until='domcontentloaded')
        check('F0 one-font configuration active', _p.evaluate("document.documentElement.classList.contains('one-font')") or _p.evaluate("!!document.querySelector('.one-font')"))
        _c.close()
    # ------------------------------------------------------------------ A. walk: scroll behaviour across viewports
    VIEWS = [(320, 640), (360, 640), (390, 844), (430, 932), (560, 900), (561, 900), (720, 900), (721, 900), (768, 1024), (980, 900), (981, 900),
             (1180, 800), (1181, 800), (1440, 900), (1440, 700), (1920, 1080), (2560, 1440), (844, 390), (667, 375)]
    for lang in (('', '/de') if 'A' in ONLY else ()) if 'L' not in ONLY else ('/de',):
        for w, h in (VIEWS if 'V' not in ONLY else [(1440, 900), (390, 844)]):
            ctx = br.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script(COUNT); pg = ctx.new_page()
            pg.goto(BASE + lang + '/', wait_until='networkidle'); pg.wait_for_timeout(300)
            top, hgt = sec(pg)
            tag = f'{lang or "en"} {w}x{h}'
            # forward: each step becomes active in order; its heading is on screen (not under the pinned art) when it does
            seen, hidden, mism, y = [], [], [], int(top - h)
            while y < top + hgt + 40:
                pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(35)
                st = pg.evaluate("""() => { const steps = [...document.querySelectorAll('#ask .walk-step')]; const a = steps.findIndex(s => s.classList.contains('is-active'));
                    const stage = document.querySelector('#ask .walk-stage').getBoundingClientRect();
                    const t = a >= 0 ? steps[a].querySelector('.walk-t').getBoundingClientRect() : null;
                    const covered = t && stage.width > innerWidth * .8 && t.top < stage.bottom - 2 && t.bottom > stage.top;
                    const on = [...document.querySelectorAll('#ask .walk-prog-c')].findIndex(c => c.classList.contains('is-on'));
                    return { a, covered: !!covered, onscreen: t ? (t.bottom > 0 && t.top < innerHeight) : true, on }; }""")
                if st['a'] >= 0 and (not seen or seen[-1] != st['a']):
                    seen.append(st['a'])
                    if st['covered'] or not st['onscreen']:
                        hidden.append((st['a'], y - int(top)))
                if st['a'] != st['on'] and st['a'] >= 0:
                    mism.append((y - int(top), st['a'], st['on']))
                y += 24
            check(f'A1 {tag}: steps activate in order 1-4 while scrolling forward', seen == [0, 1, 2, 3], seen)
            check(f'A2 {tag}: an activated step\'s heading is visible, not under the pinned art', not hidden, hidden)
            check(f'A3 {tag}: route progress marks the active step', not mism, mism[:4])
            # reverse
            seen = []
            y = int(top + hgt)
            while y > top - h:
                pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(35)
                a = pg.evaluate("[...document.querySelectorAll('#ask .walk-step')].findIndex(s => s.classList.contains('is-active'))")
                if a >= 0 and (not seen or seen[-1] != a):
                    seen.append(a)
                y -= 24
            check(f'A4 {tag}: reverse scrolling runs the steps back 4-1', seen == [3, 2, 1, 0], seen)
            # rapid jump past and back: settles where the page is
            pg.evaluate(f'scrollTo(0,{top + hgt + 600})'); pg.wait_for_timeout(30)
            pg.evaluate(f'scrollTo(0,{top + hgt * .45})')
            s1 = settle(pg, 3500)   # a long jump is walked, then the walkers stop
            check(f'A5 {tag}: rapid scrolling past and back settles on the scroll position', s1['pos'] == s1['target'] and s1['active'] == s1['cur'] and s1['raf'] == 0, s1)
            # idle in view: no frames
            pg.evaluate('window.__raf = 0'); pg.wait_for_timeout(1500)
            check(f'A6 {tag}: a settled scene costs no frames', pg.evaluate('window.__raf') == 0, pg.evaluate('window.__raf'))
            # no horizontal overflow, no layout shift
            check(f'A7 {tag}: no horizontal overflow; no layout shift', pg.evaluate('document.documentElement.scrollWidth <= innerWidth') and pg.evaluate('window.__ls') < 0.01,
                  [pg.evaluate('document.documentElement.scrollWidth'), pg.evaluate('window.__ls')])
            ctx.close()

    # ------------------------------------------------------------------ B. walk: reload inside, back, resize, orientation, reduced-motion switch, focus
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + '/', wait_until='networkidle'); top, hgt = sec(pg)
    pg.evaluate(f'scrollTo(0,{top + hgt * .55})'); a0 = settle(pg)
    pg.reload(wait_until='networkidle'); a1 = settle(pg, 2000)
    check('B1 reload inside the section: same scene as before', a1['active'] == a0['active'] and abs((a1['pos'] or 0) - (a0['pos'] or 0)) < .01, [a0, a1])
    pg.click('a.cta, #ask .walk-cta a') if pg.query_selector('#ask .walk-cta a') else None
    pg.wait_for_load_state('networkidle'); pg.go_back(wait_until='networkidle'); a2 = settle(pg, 2000)
    check('B2 browser back to the section: the scene matches the scroll position', a2['pos'] == a2['target'] and a2['active'] >= 0, a2)
    for (w, h) in ((390, 844), (844, 390), (1180, 800), (1440, 900)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(200)
        top, hgt = sec(pg); pg.evaluate(f'scrollTo(0,{top + hgt * .5})'); st = settle(pg)
        check(f'B3 resize / orientation to {w}x{h}: the scene re-measures and settles', st['pos'] == st['target'] and st['active'] >= 0 and pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), st)
    pg.set_viewport_size({'width': 1440, 'height': 900}); top, hgt = sec(pg)
    pg.evaluate(f'scrollTo(0,{top + hgt * .35})'); settle(pg)
    pg.emulate_media(reduced_motion='reduce'); pg.evaluate(f'scrollTo(0,{top + hgt * .36})'); st = settle(pg, 600)
    stills = pg.evaluate("[...document.querySelector('#ask .walk-art').shadowRoot.querySelectorAll('.hw-cp')].map(c => +c.getAttribute('data-still'))")
    check('B4 reduced motion switched on while open: the step shows its still at once, no walk cycle', st['pos'] in stills and st['raf'] == 0 and
          pg.evaluate("document.querySelector('#ask .walk-art').__hw.hermit.amp") == 0, [st, stills])
    pg.emulate_media(reduced_motion='no-preference')
    # scrolling never moves focus
    pg.goto(BASE + '/', wait_until='networkidle'); pg.focus('#q'); top, hgt = sec(pg)
    for f in (0, .3, .6, .9):
        pg.evaluate(f'scrollTo(0,{top + hgt * f})'); pg.wait_for_timeout(200)
    check('B5 scrolling through the walk never moves focus', pg.evaluate('document.activeElement.id') == 'q')
    # keyboard: nothing in the walk is focusable except the CTA (progress is decorative)
    foc = pg.evaluate("[...document.querySelectorAll('#ask a, #ask button, #ask [tabindex]')].map(e => e.className || e.tagName)")
    check('B6 the walk has no focusable decoration (progress is aria-hidden; only the How it works link)', foc == ['btn btn-line'], foc)
    ctx.close()
    # reduced motion from the start, EN and DE, mobile + desktop: stills per step, readable steps
    for lang in ('', '/de'):
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={'width': w, 'height': h}, reduced_motion='reduce'); ctx.add_init_script(COUNT); pg = ctx.new_page()
            pg.goto(BASE + lang + '/', wait_until='networkidle'); top, hgt = sec(pg)
            got = {}
            y = int(top - h)
            while y < top + hgt:
                pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(60)
                s = pg.evaluate(STATE)
                if s['active'] >= 0:
                    got.setdefault(s['active'], set()).add(s['pos'])
                y += 40
            stills = pg.evaluate("[...document.querySelector('#ask .walk-art').shadowRoot.querySelectorAll('.hw-cp')].map(c => +c.getAttribute('data-still'))")
            ok = all(got.get(k) and got[k] <= {stills[k], 0.0} | ({1.0} if k == 3 else set()) for k in range(4))
            check(f'B7 reduced motion {lang or "en"} {w}: each step shows one still (no in-between positions)', ok, {k: sorted(v) for k, v in got.items()})
            check(f'B8 reduced motion {lang or "en"} {w}: no running animations in the page', pg.evaluate("document.getAnimations().filter(a => a.playState === 'running').length") == 0)
            ctx.close()
    # no JavaScript
    for lang in ('', '/de'):
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, java_script_enabled=False); pg = ctx.new_page()
        pg.goto(BASE + lang + '/', wait_until='load')
        d = pg.evaluate("""() => ({ steps: [...document.querySelectorAll('#ask .walk-step')].map(s => [s.querySelector('h3').textContent, getComputedStyle(s).opacity, s.querySelector('.walk-av').textContent.length > 10]),
            prog: getComputedStyle(document.querySelector('#ask .walk-prog')).display,
            board: [...document.querySelectorAll('.depb a')].map(a => [a.getAttribute('aria-label'), a.getAttribute('href')]),
            tiles: [...document.querySelectorAll('.depb .fx')].every(t => t.querySelector('.h.t b').textContent.trim().length === 1) })""")
        check(f'C1 no JavaScript {lang or "en"}: four steps with availability lines at full opacity, no progress line, board links and names',
              len(d['steps']) == 4 and all(o == '1' and av for _, o, av in d['steps']) and d['prog'] == 'none' and len(d['board']) >= 2 and d['tiles'], d)
        ctx.close()

    # ------------------------------------------------------------------ D. departure board
    for base, name in ((BASE, 'real'), (FX, 'fixtures')):
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
            pg.goto(base + '/', wait_until='domcontentloaded')
            pg.wait_for_selector('.depb-v2')
            if name == 'real' and w == 390:   # below the fold on phones: nothing flips until it is seen
                pg.wait_for_timeout(1200)
                check('D1 phone: the board does not flip before it is in view', not pg.evaluate("document.documentElement.classList.contains('depb-go')"))
                pg.evaluate("document.querySelector('.depb-v2').scrollIntoView({block: 'center'})")
            pg.evaluate("document.querySelector('.depb-v2').scrollIntoView({block: 'center'})")
            pg.wait_for_timeout(250)
            go = pg.evaluate("document.documentElement.classList.contains('depb-go')")
            t0 = pg.evaluate('performance.now()')
            pg.wait_for_function("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf1') && a.playState === 'running').length === 0", timeout=5000)
            dur = pg.evaluate('performance.now()') - t0
            fin = pg.evaluate("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf1')).length")
            check(f'D2 {name} {w}: the flip runs once in view and settles within 1.5 s', go and dur < 1500, [go, round(dur)])
            pg.wait_for_timeout(3000)
            check(f'D3 {name} {w}: nothing repeats afterwards', pg.evaluate("document.getAnimations().filter(a => a.playState === 'running').length") == 0)
            info = pg.evaluate("""() => [...document.querySelectorAll('.depb-v2 a.depb-e')].filter(a => getComputedStyle(a).display !== 'none').map(a => { const r = a.getBoundingClientRect(), n = a.querySelector('.depb-name');
                const tiles = [...a.querySelectorAll('.sf')].map(t => t.getBoundingClientRect());
                return { label: a.getAttribute('aria-label'), live: a.classList.contains('live'), href: a.getAttribute('href'), h: Math.round(r.height),
                         inside: tiles.every(t => t.left >= -1 && t.right <= innerWidth + 1), hidden: !!a.querySelector('[aria-hidden="true"]') || !a.classList.contains('live') }; })""")
            check(f'D4 {name} {w}: every tile on screen (long names wrap), links at least 44 px tall, tiles hidden from screen readers',
                  all(i['inside'] and i['h'] >= 44 and i['hidden'] for i in info), info)
            live = [i for i in info if i['live']]
            check(f'D5 {name} {w}: live links go to destination pages; upcoming to the city list, labelled coming soon',
                  all('/cities/' in i['href'] and i['href'].rstrip('/').split('/')[-1] != 'cities' for i in live) and all(i['href'].rstrip('/').endswith('cities') and ('oming soon' in i['label'] or 'emnächst' in i['label'] or 'Bald' in i['label']) for i in info if not i['live']),
                  info)
            if name == 'fixtures':
                check(f'D6 fixtures {w}: {4 if w > 720 else 2} live destinations shown (incl. the long accented name) and All destinations', len(live) == (4 if w > 720 else 2) and any('Saint-Aubrelle' in i['label'] for i in live) and pg.evaluate("[...document.querySelectorAll('.depb a.depb-all')].some(a => getComputedStyle(a).display !== 'none')"), [i['label'] for i in live])
            ctx.close()
    # activation during the flip
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + '/', wait_until='domcontentloaded'); pg.wait_for_selector('html.depb-go', state='attached', timeout=5000); pg.wait_for_timeout(120)
    running = pg.evaluate("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf1') && a.playState === 'running').length")
    with pg.expect_navigation():
        pg.click('.depb-v2 a.live')
    check('D7 a live destination can be opened while its flaps are still turning', running > 0 and '/cities/' in pg.url, [running, pg.url])
    ctx.close()
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce'); pg = ctx.new_page()
    pg.goto(BASE + '/', wait_until='networkidle'); pg.wait_for_timeout(800)
    check('D8 reduced motion: final names at once, no flip', pg.evaluate("document.getAnimations().filter(a => a.animationName && a.animationName.startsWith('sf')).length") == 0)
    ctx.close()

    # ------------------------------------------------------------------ E. phone demo
    for lang in ('', '/de'):
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script(SPY); pg = ctx.new_page()
            pg.goto(BASE + lang + '/', wait_until='networkidle'); pg.wait_for_timeout(300)
            tag = f'{lang or "en"} {w}'
            pl = '.hero-ph .pl'
            lab = lambda: pg.evaluate(f"document.querySelector('{pl}').getAttribute('aria-label')")
            status = lambda: pg.evaluate("document.querySelector('.hero-ph [role=status]').textContent")
            check(f'E1 {tag}: no speech on load', pg.evaluate('window.__speak') == 0 and status() == '')
            pg.click(pl); pg.wait_for_timeout(200)
            check(f'E2 {tag}: play starts the voice once; the button and the status line say so', pg.evaluate('window.__speak') == 1 and lab() in ('Pause the story', 'Geschichte pausieren') and status() in ('Playing the demo.', 'Die Demo läuft.'), [lab(), status()])
            pg.click('.hero-ph .sk >> nth=1'); pg.wait_for_timeout(150)
            nxt = pg.evaluate("document.querySelector('.hero-ph .np-cap').textContent")
            check(f'E3 {tag}: next while playing jumps to the next sentence and keeps playing (old voice cancelled first)', pg.evaluate('window.__speak') == 2 and pg.evaluate('window.__inflight') == 1 and lab() in ('Pause the story', 'Geschichte pausieren'), [pg.evaluate('window.__speak'), pg.evaluate('window.__inflight')])
            for _ in range(8):
                pg.evaluate("document.querySelector('.hero-ph .sk').click(); document.querySelectorAll('.hero-ph .sk')[1].click()")
            pg.wait_for_timeout(200)
            check(f'E4 {tag}: rapid previous/next: never more than one utterance in flight', pg.evaluate('window.__inflight') <= 1, pg.evaluate('window.__inflight'))
            pg.click(pl); pg.wait_for_timeout(150)
            check(f'E5 {tag}: pause stops the voice; status says paused and where play continues', pg.evaluate('window.__inflight') == 0 and status() in ('Demo paused. Play continues from the start of this sentence.', 'Demo pausiert. Weiter geht es am Anfang dieses Satzes.'), status())
            pv = pg.evaluate("[document.querySelector('.hero-ph .pl').getAttribute('aria-label'), document.querySelector('.hero-ph .np-bar').getAttribute('aria-valuetext'), +document.querySelector('.hero-ph .np-bar').getAttribute('aria-valuenow')]")
            check(f'E5b {tag}: paused mid-story: the button says it continues from the start of the sentence; progress names the sentence', (pv[0].startswith('Continue from the start of sentence') or pv[0].startswith('Ab dem Anfang von Satz')) and (pv[1].startswith('Sentence ') or pv[1].startswith('Satz ')), pv)
            cap0 = pg.evaluate("document.querySelector('.hero-ph .np-cap').textContent")
            pg.click('.hero-ph .sk >> nth=0'); pg.wait_for_timeout(120)
            check(f'E6 {tag}: previous while paused moves the place without speaking', pg.evaluate('window.__inflight') == 0 and pg.evaluate("document.querySelector('.hero-ph .np-cap').textContent") != cap0)
            pg.click(pl); pg.wait_for_timeout(120)
            pg.evaluate("window.__u.onend && window.__u.onend({})"); pg.wait_for_timeout(150)
            check(f'E7 {tag}: the end of the story: status finished, play offered again', status() in ('Demo finished.', 'Demo beendet.') and lab() not in ('Pause the story', 'Geschichte pausieren'), [status(), lab()])
            # another sound takes over
            pg.click(pl); pg.wait_for_timeout(120)
            pg.evaluate("const a = document.createElement('audio'); document.body.appendChild(a); a.dispatchEvent(new Event('play'))"); pg.wait_for_timeout(150)
            check(f'E8 {tag}: another audio element starting pauses the demo', lab() not in ('Pause the story', 'Geschichte pausieren') and pg.evaluate('window.__inflight') == 0)
            # keyboard
            pg.focus(pl); pg.keyboard.press('Enter'); pg.wait_for_timeout(120)
            k1 = lab(); pg.keyboard.press('Space'); pg.wait_for_timeout(120)
            check(f'E9 {tag}: keyboard Enter plays, Space pauses', k1 in ('Pause the story', 'Geschichte pausieren') and lab() not in ('Pause the story', 'Geschichte pausieren'), [k1, lab()])
            # hit areas (buttons are inside a scaled phone; the ::after extends them by 4 px each side)
            hit = pg.evaluate("""() => [...document.querySelectorAll('.hero-ph .np-ctrl button')].map(b => { const r = b.getBoundingClientRect(); const k = r.width / b.offsetWidth; return Math.round(Math.min(r.width, r.height) + 8 * k); })""")
            check(f'E10 {tag}: control hit areas at least 44 px', min(hit) >= 44, hit)
            # leaving the page: the language switch
            pg.click(pl); pg.wait_for_timeout(100)
            c0 = pg.evaluate('window.__cancel')
            link = pg.query_selector('a[hreflang="de"], a[lang="de"]') if not lang else pg.query_selector('a[hreflang="en"], a[lang="en"]')
            if link:
                with pg.expect_navigation():
                    pg.evaluate("(a) => a.click()", link)
                pg.wait_for_timeout(300)
                c1 = int(pg.evaluate("sessionStorage.getItem('cancel') || 0"))
                check(f'E11 {tag}: switching language stops the voice (pagehide)', c1 > c0, [c0, c1])
            else:
                check(f'E11 {tag}: language link found', False)
            ctx.close()
    # unsupported speech synthesis, EN + DE, Home + tour
    for path in ('/', '/de/', '/tours/imperial-vienna/', '/how-it-works/'):
        ctx = br.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try { delete window.speechSynthesis; } catch (e) {} window.speechSynthesis = undefined;"); pg = ctx.new_page()
        pg.goto(BASE + path, wait_until='networkidle'); pg.click('.hero-ph .pl'); pg.wait_for_timeout(250)
        d = pg.evaluate("[document.querySelector('.hero-ph .np-cap').textContent, document.querySelector('.hero-ph [role=status]').textContent, !!document.querySelector('.hero-ph .np-how'), document.querySelector('.hero-ph .pl').getAttribute('aria-label')]")
        want_link = path != '/how-it-works/'
        check(f'E12 {path}: no speech synthesis: message, status, How it works link where useful, not "playing"',
              ('cannot' in d[0] or 'nicht' in d[0]) and d[1] and d[2] == want_link and d[3] not in ('Pause the story', 'Geschichte pausieren'), d)
        ctx.close()
    br.close()

json.dump(res, open(OUT, 'w'), indent=1)
print(f'{sum(r["ok"] for r in res)}/{len(res)} checks passed')
