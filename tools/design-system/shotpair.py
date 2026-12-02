# side-by-side before/after screenshot of a region: shotpair.py out.png path width selector [height] [port_old port_new]
import sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
out, path, w, sel = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
h = int(sys.argv[5]) if len(sys.argv) > 5 else 900
ports = (sys.argv[6], sys.argv[7]) if len(sys.argv) > 7 else ('8770', '8771')
labels = ('BEFORE', 'AFTER')
imgs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for port in ports:
        pg = b.new_page(viewport={'width': w, 'height': h}); pg.goto(f'http://localhost:{port}{path}'); pg.wait_for_timeout(500)
        el = pg.locator(sel).first; el.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        bb = el.bounding_box(); pg.screenshot(path='/tmp/_s.png', full_page=True, clip={'x': 0, 'y': bb['y'] + pg.evaluate('scrollY'), 'width': w, 'height': min(bb['height'], 1400)})
        imgs.append(Image.open('/tmp/_s.png').convert('RGB')); pg.close()
    b.close()
W = sum(i.width for i in imgs) + 24; H = max(i.height for i in imgs) + 28
c = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(c); x = 0
for lab, im in zip(labels, imgs):
    d.text((x + 4, 6), f'{lab}  {path} @ {w}px', fill=(0, 0, 0)); c.paste(im, (x, 28)); x += im.width + 24
c.save(out)
print(out, c.size)
