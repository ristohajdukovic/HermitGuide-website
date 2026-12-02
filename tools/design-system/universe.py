"""All class names that can exist on the site: class attributes in the sources and build, plus class strings in scripts."""
import re, glob, json
from pathlib import Path
files = [f for f in glob.glob('/home/claude/srv/PM-*.dc.html') if 'before' not in f]
files += ['/home/claude/hermitguide-website/tools/build.py', '/home/claude/hermitguide-website/src/js/dc.js', '/home/claude/hermitguide-website/src/components/hermit-walk/hermit-walk.js']
U = set()
for f in files:
    s = Path(f).read_text()
    for m in re.finditer(r'class(?:Name)?\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|\\"([^"\\]*)\\")', s):
        v = next(g for g in m.groups() if g is not None)
        U |= {t for t in re.sub(r'\{\{[^}]*\}\}', ' ', v).split() if re.fullmatch(r'-?[a-zA-Z_][\w-]*', t)}
    # class lists built in page logic: fooCls: 'a b' + (x ? ' c' : '') ...
    for m in re.finditer(r'\w+(?:Cls|cls|Class)\s*[:=]\s*([^\n,;]+(?:\?[^\n;]+)?)', s):
        for q in re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(1)):
            U |= set((q[0] or q[1]).split())
    for m in re.finditer(r"\b(?:tc\d|[a-z]+Cls)\s*:\s*([^\n]+)", s):
        for q in re.findall(r"'([^']*)'", m.group(1)): U |= set(q.split())
    for m in re.finditer(r"classList\.(?:add|remove|toggle|contains)\(\s*'([\w-]+)'", s): U.add(m.group(1))
    for m in re.finditer(r"\btoggle\([^,]+,\s*'([\w-]+)'", s): U.add(m.group(1))
    for m in re.finditer(r"<(?:div|span|a|li|ul|ol|p|section|button|svg|g|path|i|b|nav|header|footer|small|em|strong|img|label|input|figure)[^>]*\bclass=\\?\"([^\"\\]+)", s):
        U |= set(re.sub(r'\$\{[^}]*\}', ' ', m.group(1)).split())
U = {u for u in U if u}
Path('/home/claude/ds/universe.json').write_text(json.dumps(sorted(U)))
print(len(U), 'class names;', 'store' in U, 'transcript' in U, 'soon' in U, 'sbadge' in U, 'is-open' in U, 'menu-open' in U, 'walk-js' in U, 'is-active' in U, 'o3' in U, 'is-off' in U)
