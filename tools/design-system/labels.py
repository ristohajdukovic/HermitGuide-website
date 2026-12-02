# inventory of small text (<=14px) with own text, grouped by class signature; old vs v2
import json, sys
from playwright.sync_api import sync_playwright
PAGES=['/','/tours/','/tours/imperial-vienna/','/cities/','/cities/vienna/','/how-it-works/','/stories/','/help/','/about/','/press/','/partners/','/contact/','/get-app/','/privacy/']
JS=r"""()=>{const out=[];for(const e of document.querySelectorAll('.pm *')){
 if(e.closest('svg')||e.closest('.phone')||e.closest('[hidden]'))continue;
 let t='';for(const n of e.childNodes)if(n.nodeType===3)t+=n.textContent;t=t.trim();if(!t)continue;
 const cs=getComputedStyle(e);const r=e.getBoundingClientRect();if(!r.width||cs.visibility=='hidden')continue;
 const fs=parseFloat(cs.fontSize);if(fs>14)continue;
 const fam=cs.fontFamily.includes('Courier')?'mono':cs.fontFamily.includes('Caveat')?'hand':'sans';
 const sig=(e.tagName.toLowerCase()+'.'+[...e.classList].join('.'))+' < '+(e.parentElement.className||e.parentElement.tagName.toLowerCase()).toString().split(' ').slice(0,2).join('.');
 out.push({sig,fs,fam,w:cs.fontWeight,ls:cs.letterSpacing,tt:cs.textTransform,t:t.slice(0,40)});}return out}"""
port=int(sys.argv[1]); res={}
with sync_playwright() as p:
  b=p.chromium.launch()
  for w in (1440,390):
    pg=b.new_page(viewport={'width':w,'height':900})
    for lang in ('','/de'):
      for u in PAGES:
        pg.goto(f'http://localhost:{port}{lang}{u}');pg.wait_for_timeout(250)
        for o in pg.evaluate(JS):
          k=o['sig'];d=res.setdefault(k,{'sizes':set(),'fam':o['fam'],'tt':o['tt'],'w':o['w'],'ls':set(),'ex':set(),'pages':set()})
          d['sizes'].add(o['fs']);d['ls'].add(o['ls']);d['pages'].add(u)
          if len(d['ex'])<3:d['ex'].add(o['t'])
  b.close()
json.dump({k:{kk:(sorted(vv) if isinstance(vv,set) else vv) for kk,vv in v.items()} for k,v in res.items()},open(f'labels_{port}.json','w'),indent=0)
print(len(res))
