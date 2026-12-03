"""Compare two built sites page by page (HTML text + page scripts), normalising only the generated JS data blocks and board flap letters."""
import sys,difflib,re,json
from pathlib import Path
A,B=Path(sys.argv[1]),Path(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 20
def norm_html(s):
    s=re.sub(r'<span class="depb-row".*?</a>','<BOARD/>',s,flags=re.S)
    s=re.sub(r'(<svg class="art[\s\S]*?</svg>)',lambda m:'<ART:%d>'%len(m.group(1)),s)
    s=re.sub(r'<svg class="stico[\s\S]*?</svg>','<ICON/>',s)
    return re.sub(r'>(?=<)','>\n',s).split('\n')
tot=0
pages=sorted(p.relative_to(A) for p in A.rglob('*.html'))
for rel in pages:
    a=(A/rel).read_text(); b=(B/rel).read_text() if (B/rel).exists() else ''
    if a==b: continue
    d=[l for l in difflib.unified_diff(norm_html(a),norm_html(b),lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
    if d:
        tot+=1; print('HTML',rel,len(d))
        for l in d[:N]: print('   ',l[:240])
extra=sorted(set(p.relative_to(B) for p in B.rglob('*.html'))-set(pages))
if extra: print('ONLY IN B:',extra)
print('pages with differences:',tot)
