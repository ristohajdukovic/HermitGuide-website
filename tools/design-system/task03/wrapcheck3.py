# do functional labels wrap or overflow? old (8770) vs v2 (8771), EN+DE, many widths
import sys as _s
BASES=_s.argv[2].split(',')
import sys, json
from playwright.sync_api import sync_playwright
SEL='.fo-s,.pmc-soon,.rt-free,.hw-soon,.stamp-badge,.pmc-tag,.sw .mono,.pill,.lc-soon,.lc-len,.lc-tags,.tc-kick .mono,.depb-k,.walk-t,.stamp-iss,.tc-facts dt'
PAGES=sys.argv[1].split(',') if len(sys.argv)>1 else ['/','/tours/','/tours/imperial-vienna/','/cities/','/cities/vienna/','/stories/','/press/','/how-it-works/','/contact/']
W=[320,340,360,375,390,414,430,480,520,560,600,640,680,720,760,800,860,900,980,1024,1080,1180,1280,1440]
JS="""(sel)=>[...document.querySelectorAll(sel)].filter(e=>e.getBoundingClientRect().width&&!e.closest('[hidden]')).map(e=>{const cs=getComputedStyle(e);const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.25;
 const r=document.createRange();r.selectNodeContents(e);const lines=new Set([...r.getClientRects()].filter(x=>x.width>1).map(x=>Math.round(x.top))).size;
 const p=e.parentElement.getBoundingClientRect(),b=e.getBoundingClientRect();return [e.className.toString().split(' ')[0]||e.tagName,e.textContent.trim().slice(0,30),lines,b.right>p.right+1||b.right>innerWidth]})"""
res={}
with sync_playwright() as p:
  b=p.chromium.launch()
  for port in BASES:
    pg=b.new_page()
    for w in W:
      pg.set_viewport_size({'width':w,'height':900})
      for lang in ('','/de'):
        for u in PAGES:
          pg.goto(f'{port}{lang}{u}');pg.wait_for_timeout(120)
          for cls,t,lines,over in pg.evaluate(JS,SEL):
            k=(lang+u,w,cls,t); res.setdefault(k,{})[port]=(lines,over)
  b.close()
O,N=BASES[0],BASES[-1]
bad=[(k,v) for k,v in res.items() if N in v and (v[N][1] or (len(BASES)>1 and v[N][0]>v.get(O,(9,0))[0]))]
for k,v in sorted(bad): print(k,v)
print('checked',len(res),'label instances; worse in v2:',len(bad))
