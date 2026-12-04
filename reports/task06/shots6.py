"""Walk-section screenshots per viewport: one frame in the middle of each step's scroll range.
Usage: python3 shots6.py BASE OUTDIR [lang]  -> OUTDIR/walk_{w}x{h}_{k}.png and a contact sheet row per viewport"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image

BASE, OUT = sys.argv[1], sys.argv[2]
LANG = sys.argv[3] if len(sys.argv) > 3 else ''
VIEWS = [(1440, 900), (1440, 700), (1180, 800), (768, 1024), (390, 844), (360, 640), (844, 390)]
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h in VIEWS:
        pg = br.new_page(viewport={'width': w, 'height': h})
        pg.goto(BASE + LANG + '/', wait_until='networkidle'); pg.wait_for_timeout(400)
        top = pg.evaluate("document.getElementById('ask').getBoundingClientRect().top + scrollY")
        hgt = pg.evaluate("document.getElementById('ask').offsetHeight")
        ranges = {}
        y = int(top - h)
        while y < top + hgt:
            pg.evaluate(f"scrollTo(0,{y})"); pg.wait_for_timeout(40)
            a = pg.evaluate("[...document.querySelectorAll('#ask .walk-step')].findIndex(s => s.classList.contains('is-active'))")
            if a >= 0:
                ranges.setdefault(a, [y, y])[1] = y
            y += 30
        frames = []
        for k in range(4):
            if k not in ranges:
                continue
            a, b = ranges[k]
            pg.evaluate(f"scrollTo(0,{(a + b) // 2})"); pg.wait_for_timeout(1800)
            f = f'{OUT}/walk{LANG.replace("/", "_")}_{w}x{h}_{k}.png'
            pg.screenshot(path=f); frames.append(f)
        pg.close()
        ims = [Image.open(f) for f in frames]
        sc = 360 / h
        ims = [i.resize((int(i.width * sc), int(i.height * sc))) for i in ims]
        sheet = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), 360), 'white')
        x = 0
        for i in ims:
            sheet.paste(i, (x, 0)); x += i.width + 8
        sheet.save(f'{OUT}/row{LANG.replace("/", "_")}_{w}x{h}.jpg', quality=82)
        print(w, h, {k: v for k, v in ranges.items()})
    br.close()
