"""Dump visible text by section from a built page: python3 dump.py site/about/index.html"""
import sys, re
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.skip=0; s.buf=''; s.inmain=False
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='main' and not getattr(s,'done',0): s.inmain=True
        if t in('script','style','svg','header','footer','nav'): s.skip+=1
        if t=='section' and s.inmain: s.flush(); s.out.append(f"\n## section#{a.get('id','')} .{a.get('class','')}")
        if t in('h1','h2','h3','p','li','summary','dt','dd','label','button','a','span') : s.flush()
        if t=='a' and s.inmain and not s.skip: s.buf+=f" [→{a.get('href','')}] "
    def handle_endtag(s,t):
        if t in('script','style','svg','header','footer','nav'): s.skip-=1
        if t in('h1','h2','h3','p','li','summary','dd','a'): s.flush(t)
        if t=='main': s.inmain=False; s.done=1
    def handle_data(s,d):
        if s.inmain and not s.skip: s.buf+=d
    def flush(s,t=''):
        b=re.sub(r'\s+',' ',s.buf).strip()
        if b and not re.fullmatch(r'\[→[^\]]*\]',b): s.out.append((t+': ' if t in('h1','h2','h3') else '')+b)
        s.buf=''
for f in sys.argv[1:]:
    p=P(); p.feed(open(f,encoding='utf-8').read()); p.flush()
    print('=====',f); print('\n'.join(p.out))
