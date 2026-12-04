"""Composited text contrast in the walk section and the phone demo, measured from screenshots (what is on screen after
opacity, overlays and the art underneath): background = the most common colour in the element's box, text = the colour
at the 98th percentile of contrast against it (anti-aliasing ignored). Every step state (1–4 active) at 1440 and 390,
EN and DE, default and one-font; the progress labels over the art; the phone caption, note and fallback message.
Usage: python3 contrast6.py BASE OUT.json"""
import io, json, sys
from collections import Counter
from PIL import Image
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1], sys.argv[2]


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def measure(png):
    im = Image.open(io.BytesIO(png)).convert('RGB')
    px = list(im.getdata())
    bg = Counter(px).most_common(1)[0][0]
    rs = sorted(ratio(p, bg) for p in px)
    fg_r = rs[int(len(rs) * 0.98) - 1] if rs else 1
    return round(fg_r, 2), bg


def shot(pg, e):
    """the text's own box (a Range over its text, padded 3 px), not the element's: small labels in large boxes"""
    b = e.evaluate("""e => { const r = document.createRange(); r.selectNodeContents(e); const q = r.getBoundingClientRect();
        return { x: Math.max(0, q.left - 3), y: Math.max(0, q.top - 3), width: q.width + 6, height: q.height + 6 }; }""")
    try:
        if b['width'] > 2 and b['height'] > 2:
            return pg.screenshot(clip=b)
    except Exception:
        pass
    return e.screenshot()


rows = []
with sync_playwright() as p:
    br = p.chromium.launch()
    for font in ('', 'one'):
        for lang in ('', '/de'):
            for w, h in ((1440, 900), (390, 844)):
                ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2)
                if font:
                    ctx.add_init_script("sessionStorage.setItem('hg-font', 'one')")
                pg = ctx.new_page(); pg.goto(BASE + lang + '/', wait_until='networkidle'); pg.wait_for_timeout(300)
                top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
                hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
                seen = set(); y = int(top - h)
                while y < top + hgt and len(seen) < 4:
                    pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(40)
                    a = pg.evaluate("[...document.querySelectorAll('#ask .walk-step')].findIndex(s => s.classList.contains('is-active'))")
                    if a >= 0 and a not in seen:
                        seen.add(a)
                        pg.evaluate(f'scrollTo(0,{y + 60})'); pg.wait_for_timeout(900)
                        els = pg.query_selector_all('#ask .walk-step .walk-t, #ask .walk-step p, #ask .walk-step .walk-n, #ask .walk-prog-c')
                        for e in els:
                            box = e.bounding_box()
                            if not box or box['y'] < 0 or box['y'] + box['height'] > h or box['height'] < 4:
                                continue
                            info = e.evaluate("""e => { const s = e.closest('.walk-step'); const cs = getComputedStyle(e);
                                return { cls: e.className, text: e.textContent.trim().slice(0, 28), size: parseFloat(cs.fontSize), weight: +cs.fontWeight,
                                         state: s ? (s.classList.contains('is-active') ? 'active' : s.classList.contains('is-done') ? 'done' : 'inactive') : (e.classList.contains('is-on') ? 'on' : e.classList.contains('is-done') ? 'done' : 'todo') }; }""")
                            # covered by the pinned art (phones)? then it is not being read now: skip
                            covered = pg.evaluate("""(b) => { const s = document.querySelector('#ask .walk-stage').getBoundingClientRect();
                                return s.width > innerWidth * .8 && b.y < s.bottom && b.y + b.height > s.top; }""", box)
                            if covered and 'walk-prog' not in info['cls']:
                                continue
                            r, bg = measure(shot(pg, e))
                            large = info['size'] >= 24 or (info['size'] >= 18.66 and info['weight'] >= 700)
                            rows.append({'font': font or 'default', 'lang': lang or 'en', 'w': w, 'active_step': a + 1, **info, 'ratio': r, 'bg': bg,
                                         'need': 3.0 if large else 4.5, 'pass': r >= (3.0 if large else 4.5)})
                    y += 30
                # phone: note, caption, fallback message
                pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(200)
                for sel in ('.hero-note', '.hero-ph .np-cap', '.hero-ph .np-bar + div .mono'):
                    e = pg.query_selector(sel)
                    if e and e.bounding_box():
                        r, bg = measure(shot(pg, e))
                        cs = e.evaluate("e => [parseFloat(getComputedStyle(e).fontSize), e.textContent.trim().slice(0, 28)]")
                        rows.append({'font': font or 'default', 'lang': lang or 'en', 'w': w, 'cls': sel, 'text': cs[1], 'size': cs[0], 'state': 'phone', 'ratio': r, 'bg': bg, 'need': 4.5, 'pass': r >= 4.5})
                ctx.close()
                # fallback message without speech synthesis
                ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2)
                ctx.add_init_script("try { delete window.speechSynthesis; } catch (e) {} window.speechSynthesis = undefined;" + ("sessionStorage.setItem('hg-font', 'one');" if font else ''))
                pg = ctx.new_page(); pg.goto(BASE + lang + '/', wait_until='networkidle')
                pg.click('.hero-ph .pl'); pg.wait_for_timeout(500)
                for sel in ('.hero-ph .np-cap', '.hero-ph .np-how'):
                    e = pg.query_selector(sel)
                    if e:
                        r, bg = measure(shot(pg, e))
                        rows.append({'font': font or 'default', 'lang': lang or 'en', 'w': w, 'cls': sel, 'text': e.text_content().strip()[:28], 'state': 'fallback', 'ratio': r, 'bg': bg, 'need': 4.5, 'pass': r >= 4.5})
                ctx.close()
    br.close()
json.dump(rows, open(OUT, 'w'), indent=1)
fails = [r for r in rows if not r['pass']]
from collections import defaultdict
mins = defaultdict(lambda: 99)
for r in rows:
    k = (r['cls'].split()[0] if r['cls'] else '?', r['state'])
    mins[k] = min(mins[k], r['ratio'])
for k, v in sorted(mins.items()):
    print(f'{k[0]:<24} {k[1]:<9} min {v}')
print(f'{len(rows)} samples, {len(fails)} below the threshold')
for f in fails[:12]:
    print('  FAIL', f)
