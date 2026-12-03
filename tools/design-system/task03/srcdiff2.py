import sys,difflib,re
from pathlib import Path
A,B=Path(sys.argv[1]),Path(sys.argv[2])
def norm(s):
    s=re.sub(r'const (HG_INDEX|SENT) = \[.*?\];','',s,flags=re.S)
    s=re.sub(r'\[\[hg:js:\w+\]\]','',s)
    s=re.sub(r'const HG_INDEX = \[.*?\];|const SENT = \[.*?\];','',s,flags=re.S)
    s=re.sub(r'<span class="depb-row".*?</a>','<BOARD/>',s,flags=re.S)
    s=re.sub(r'(<svg class="art[\s\S]*?</svg>)',lambda m:'<ART:%d>'%len(m.group(1)),s)
    s=re.sub(r'<svg class="stico[\s\S]*?</svg>','<ICON/>',s)
    return re.sub(r'>(?=<)','>\n',s).split('\n')
for f in sorted(A.glob('*.dc.html')):
    g=B/f.name; a,b=norm(f.read_text()),norm(g.read_text())
    s=f.read_text()
    a=[x for x in a if not x.startswith('const SENT') ]
    d=[l for l in difflib.unified_diff(a,b,lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
    d=[l for l in d if not re.match(r"^[-+]\s*('|\]|\{ badge|const HG_INDEX|const SENT|const TOUR_F|const F_GROUPS|const F_KEYS)",l)]
    if d:
        print('DIFF',f.name,len(d))
        for l in d[:int(sys.argv[3])]: print('   ',l[:260])
