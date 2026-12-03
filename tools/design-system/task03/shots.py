import sys
from playwright.sync_api import sync_playwright
base=sys.argv[1]; pages=sys.argv[2].split(','); w=int(sys.argv[3]); tag=sys.argv[4]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':w,'height':900})
    errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    for u in pages:
        pg.goto(base+u, wait_until='networkidle'); pg.wait_for_timeout(400)
        name=tag+'_'+(u.strip('/').replace('/','_') or 'home')+f'_{w}.png'
        pg.screenshot(path='/home/claude/t3/shots/'+name, full_page=True)
        sw=pg.evaluate('document.documentElement.scrollWidth')
        print(name, 'scrollWidth', sw, 'errors', errs); errs.clear()
    b.close()
