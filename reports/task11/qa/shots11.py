"""Task 11 before/after screenshots (Chromium). Before = the approved site (port 8775, snapshot of the default build),
after = the review preview (port 8772/preview). Output: reports/task11/screens/<name>.png (before left, after right)."""
import asyncio
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright
OUT = Path('/home/claude/hermitguide-website/reports/task11/screens'); OUT.mkdir(parents=True, exist_ok=True)
B, A = 'http://localhost:8775', 'http://localhost:8772/preview'
ONLY = __import__('sys').argv[1:]
SHOTS = [  # name, path, width, selector
    ('de-tour-facts-1440', '/de/tours/imperial-vienna/', 1440, '.tp-facts'),
    ('de-tour-facts-390', '/de/tours/imperial-vienna/', 390, '.tp-facts'),
    ('en-tour-facts-390', '/tours/imperial-vienna/', 390, '.tp-facts'),
    ('de-tour-modes-1440', '/de/tours/imperial-vienna/', 1440, '.tp-modes'),
    ('de-tour-modes-320', '/de/tours/imperial-vienna/', 320, '.tp-modes'),
    ('de-itinerary-legend-390', '/de/tours/imperial-vienna/', 390, '.it-legend'),
    ('de-home-walk-1440', '/de/', 1440, '#ask'),
    ('de-home-compare-1440', '/de/', 1440, '#why'),
    ('de-home-compare-390', '/de/', 390, '#why'),
    ('de-help-topics-390', '/de/help/', 390, '.faqp-jump'),
    ('de-stories-lead-1440', '/de/stories/', 1440, '#all-stories .sbs-head, #all-stories p.lead'),
    ('de-catalogue-card-390', '/de/tours/', 390, '.cx-card'),
    ('en-catalogue-card-390', '/tours/', 390, '.cx-card'),
    ('de-how-features-1440', '/de/how-it-works/', 1440, '.hw-feats, .hw-feat'),
]


async def grab(pg, url, w, sel, path):
    await pg.set_viewport_size({'width': w, 'height': 900})
    await pg.goto(url, wait_until='load'); await pg.wait_for_timeout(500)
    el = pg.locator(sel).first
    if await el.count() == 0:
        return False
    await el.scroll_into_view_if_needed()
    await el.screenshot(path=str(path))
    return True


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        for name, path, w, sel in SHOTS:
            if ONLY and name not in ONLY: continue
            bf, af = OUT / f'_{name}_b.png', OUT / f'_{name}_a.png'
            okb = await grab(pg, B + path, w, sel, bf)
            oka = await grab(pg, A + path, w, sel, af)
            if not (okb and oka):
                print('skip', name, okb, oka); continue
            ib, ia = Image.open(bf), Image.open(af)
            pad, head = 24, 34
            im = Image.new('RGB', (ib.width + ia.width + pad * 3, max(ib.height, ia.height) + head + pad), 'white')
            d = ImageDraw.Draw(im)
            d.text((pad, 10), f'BEFORE (approved 04e7317)  {path} @ {w}px', fill='black')
            d.text((ib.width + pad * 2, 10), 'AFTER (Task 11 preview)', fill='black')
            im.paste(ib, (pad, head)); im.paste(ia, (ib.width + pad * 2, head))
            im.save(OUT / f'{name}.png', optimize=True)
            bf.unlink(); af.unlink()
            print('ok', name)
        await b.close()
asyncio.run(main())
