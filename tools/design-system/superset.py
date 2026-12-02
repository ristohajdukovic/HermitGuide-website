"""For selectors that matched nothing (states that appear after interaction), match a safe superset:
the subject compound without the state classes and pseudo-classes. Ancestors can only narrow a match."""
import json, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/claude/ds')
from cssparse import parse
from selx import split_list, for_matching
M = json.loads(Path('matches.json').read_text())
R = [r for r in parse(Path('/home/claude/pm/assets/pm.css').read_text()) if not r['sel'].startswith('@')]
corpus_classes = set()
for q, v in M.items():
    if v and v != 'ERR': corpus_classes |= set(re.findall(r'\.([\w-]+)', q))
need = {}
for r in R:
    for p in split_list(r['sel']):
        q, _ = for_matching(p)
        if M.get(q): continue
        subj = re.split(r'\s*[>+~]\s*|\s+', re.sub(r'\([^()]*\)', '', q).strip())[-1]
        tag = re.match(r'^[a-zA-Z][\w-]*', subj); tag = tag.group(0) if tag else ''
        classes = [c for c in re.findall(r'\.([\w-]+)', subj) if c in corpus_classes]
        attrs = re.findall(r'\[[^\]]+\]', subj)
        sup = tag + ''.join('.' + c for c in classes) or '*'
        need[q] = sup
Path('superset_map.json').write_text(json.dumps(need))
sups = sorted(set(need.values()))
print(len(need), 'unmatched parts ->', len(sups), 'superset selectors')
