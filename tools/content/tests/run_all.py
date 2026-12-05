#!/usr/bin/env python3
"""Run every content test that needs no browser: validation of the real and fixture data, invalid-record rejection,
the add/change/unpublish workflow, deterministic output, and (when a build exists) fixture isolation.

  python3 tools/content/tests/run_all.py        (npm run test:content)
"""
import filecmp, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
GEN = [sys.executable, str(ROOT / 'tools/content/generate.py')]
results = []


def run(name, cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or ['']
    results.append((name, r.returncode == 0, tail[0][:110]))


run('real catalogue validates', GEN + ['validate', '--content', str(CONTENT)])
run('fixture catalogue validates (warnings expected)', GEN + ['validate', '--content', str(ROOT / 'fixtures/content'), '--base', str(CONTENT)])
run('invalid records are rejected (unit tests)', [sys.executable, str(ROOT / 'tools/content/tests/test_validation.py')])
run('add / change / unpublish workflow', [sys.executable, str(ROOT / 'tools/content/tests/test_workflow.py')])
run('mutations of the real catalogue', [sys.executable, str(ROOT / 'tools/content/tests/test_mutation.py')])
run('mixed catalogues and destination pages', [sys.executable, str(ROOT / 'tools/content/tests/test_catalogue_states.py')])
run('shared navigation for any catalogue', [sys.executable, str(ROOT / 'tools/content/tests/test_navigation.py')])
run('website languages from locales.json (hypothetical third locale)', [sys.executable, str(ROOT / 'tools/content/tests/test_locales.py')])
run('homepage adapts to any catalogue', [sys.executable, str(ROOT / 'tools/content/tests/test_homepage.py')])
run('Task 06: walk, departure board, phone demo', [sys.executable, str(ROOT / 'tools/content/tests/test_task06.py')])
run('Task 07: catalogue engine, data and sizes', [sys.executable, str(ROOT / 'tools/content/tests/test_task07.py')])
run('Task 08: destination directory and pages', [sys.executable, str(ROOT / 'tools/content/tests/test_task08.py')])
run('Task 09: tour page (purchase, route, itinerary, FAQs, handoff demo)', [sys.executable, str(ROOT / 'tools/content/tests/test_task09.py')])
run('Task 10: stories, story page, informational pages, verified copy', [sys.executable, str(ROOT / 'tools/content/tests/test_task10.py')])
run('Task 10.1: verification states, story privacy and length, listenable counts, registers', [sys.executable, str(ROOT / 'tools/content/tests/test_task10_1.py')])
run('Task 11: terminology, translation keys, plurals, formats, third locale', [sys.executable, str(ROOT / 'tools/content/tests/test_task11.py')])
run('counts and currency formats', [sys.executable, str(ROOT / 'tools/content/tests/test_counts.py')])
with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
    for d in (a, b):
        subprocess.run(GEN + ['generate', '--content', str(CONTENT), '--templates', str(TEMPLATES), '--out', d], capture_output=True, check=True)
    cmp = filecmp.dircmp(Path(a) / 'canvas', Path(b) / 'canvas')
    same = not cmp.diff_files and not cmp.left_only and not cmp.right_only and all(
        not cmp.subdirs[s].diff_files for s in cmp.subdirs)
    results.append(('deterministic output (two generations identical)', same, f'{len(cmp.same_files)} files compared'))
if (ROOT / 'site/preview/fixtures').exists():
    run('fixture isolation in the built site', [sys.executable, str(ROOT / 'tools/content/tests/test_isolation.py')])
w = max(len(n) for n, _, _ in results)
for n, ok, d in results:
    print(f'{"PASS" if ok else "FAIL"}  {n.ljust(w)}  {d}')
bad = sum(not ok for _, ok, _ in results)
print(f'{len(results)} suites, {len(results) - bad} passed, {bad} failed')
sys.exit(1 if bad else 0)
