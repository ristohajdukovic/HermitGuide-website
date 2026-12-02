import sys, json
from playwright.sync_api import sync_playwright
BASE=sys.argv[1]
PAGES=['/','/tours/','/tours/imperial-vienna/','/cities/','/cities/vienna/','/how-it-works/','/stories/','/help/','/about/','/press/','/partners/','/contact/','/get-app/','/privacy/']
res={}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':900})
    for u in PAGES:
        pg.goto(BASE+u); pg.wait_for_timeout(300)
        n=pg.evaluate("document.querySelectorAll('a').length")
        for i in range(n):
            info=pg.evaluate("""i=>{const a=document.querySelectorAll('a')[i];const r=a.getBoundingClientRect();if(!r.width||getComputedStyle(a).visibility==='hidden'||a.closest('[hidden],.mnav'))return null;
              return {k:(a.className||a.parentElement.className||'').toString().split(' ').slice(0,2).join('.')+' < '+(a.parentElement.className||'').toString().split(' ')[0], c:getComputedStyle(a).color}}""", i)
            if not info or info['k'] in res: continue
            loc=pg.locator('a').nth(i)
            try: loc.hover(timeout=1500, force=True); pg.wait_for_timeout(220)
            except Exception: continue
            c2=loc.evaluate("a=>getComputedStyle(a).color")
            res[info['k']]=(info['c'],c2,u)
            pg.mouse.move(0,0)
    b.close()
ch={k:v for k,v in res.items() if v[0]!=v[1]}
print(len(res),'link kinds;',len(ch),'change colour on hover')
for k,v in ch.items(): print(' ',k,v)
