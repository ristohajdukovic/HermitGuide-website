import sys, json, collections
from playwright.sync_api import sync_playwright
port = sys.argv[1]
pages = ['', 'tours/', 'tours/imperial-vienna/', 'cities/vienna/', 'help/', 'contact/', 'de/']
JS = """() => { const out=[]; document.querySelectorAll('a,button,summary,[role=button],input,select,label.fo').forEach(e=>{const r=e.getBoundingClientRect(); const c=getComputedStyle(e);
 if(!r.width||!r.height||c.visibility==='hidden'||e.closest('.sr')) return; const inText=e.tagName==='A'&&e.closest('p,li')&&!e.className; 
 out.push({t:e.tagName,cls:String(e.className).slice(0,32),w:Math.round(r.width),h:Math.round(r.height),inText, txt:(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,22)})}); return out }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844})
    c = collections.Counter(); ex = {}
    for path in pages:
        pg.goto(f'http://localhost:{port}/{path}'); pg.wait_for_timeout(300)
        for e in pg.evaluate(JS):
            if e['inText']: continue
            if e['h'] < 44 or e['w'] < 24:
                k = (e['t'], e['cls'], e['h'] if e['h'] < 44 else '', e['w'] if e['w'] < 24 else '')
                c[k] += 1; ex[k] = (path or 'home', e['txt'])
    for k, n in c.most_common(40): print(f'  h={k[2]!s:>3} w={k[3]!s:>3} {k[0]:<7} {k[1]:<32} x{n}  {ex[k]}')
    b.close()
