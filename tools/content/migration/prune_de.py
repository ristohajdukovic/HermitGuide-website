"""Find de.json entries the content-driven build no longer uses, and entries that still carry product facts."""
import json, re, html, sys
from pathlib import Path
sys.path.insert(0, 'tools')
SRC = Path('/tmp/psrc')
DE = json.loads(Path('src/i18n/de.json').read_text(encoding='utf-8'))
ATTRS = ('aria-label', 'alt', 'placeholder', 'title', 'data-offline', 'data-l')
used_h, used_j = set(), set()
import build
for f in sorted((SRC / 'canvas' / 'de').glob('*.dc.html')):
    raw = f.read_text(encoding='utf-8')
    body = re.search(r'<x-dc>(.*)</x-dc>', raw, re.S).group(1)
    title = html.unescape(re.search(r'<title>(.*?)</title>', raw, re.S).group(1))
    m = re.search(r'<meta name="description" content="([^"]*)">', raw)
    cands = {title, html.unescape(m.group(1)) if m else ''}
    if f.stem.replace('.dc', '') in build.TITLES:
        cands |= set(build.TITLES[f.stem.replace('.dc', '')])
    parts = re.split(r'(<style.*?</style>|<script.*?</script>)', body, flags=re.S)
    for i in range(0, len(parts), 2):
        cands |= {html.unescape(x).strip() for x in re.findall(r'>([^<>]+)<', parts[i])}
        cands |= {html.unescape(x) for _, x in re.findall(r'\s(%s)="([^"]*)"' % '|'.join(ATTRS), parts[i])}
    cands |= {'Previous price:'}
    used_h |= {c for c in cands if c in DE['html']}
    js = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', raw, re.S).group(1)
    used_j |= {k for k in DE['js'] if ("'" + k.replace("'", "\\'") + "'") in js or ('"' + k + '"') in js or ("'" + k + "'") in js}
# strings of the 404 page and the real-form message (tools/build.py)
src_build = Path('tools/build.py').read_text()
used_h |= {k for k in DE['html'] if ('"' + k + '"') in src_build or ("'" + k + "'") in src_build}
dead_h = sorted(set(DE['html']) - used_h)
dead_j = sorted(set(DE['js']) - used_j)
FACT = re.compile(r'€|\d[.,]\d km|\b\d+ (stops|Stationen|phones|Handys)\b|Imperial Vienna|Kaiserliches Wien|1 h 30|2 h 30')
print('html keys', len(DE['html']), 'unused', len(dead_h), '| js keys', len(DE['js']), 'unused', len(dead_j))
live_facts = [k for k in used_h if FACT.search(k) or FACT.search(DE['html'][k])]
print('LIVE keys with product facts:', live_facts)
print('UNUSED sample:', [k[:50] for k in dead_h[:12]])
out = {'html': {k: v for k, v in DE['html'].items() if k in used_h}, 'js': {k: v for k, v in DE['js'].items() if k in used_j}}
Path('next/i18n').mkdir(exist_ok=True)
Path('next/i18n/de.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
json.dump({'html': dead_h, 'js': dead_j}, open('/home/claude/t3/de_removed.json', 'w'), ensure_ascii=False, indent=1)
