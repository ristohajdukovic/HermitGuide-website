#!/usr/bin/env python3
"""Canvas asset versions (Task 06 §15). The generated canvas pages load shared files (the stylesheet, the walk
illustration, the logo) from canvas uploads, /_blob/<id>. Matching page markup is not enough: an upload can be older
than the repository file it stands for (Task 05.1 found a stylesheet from before Task 04).

tools/canvas-assets.json records, for every upload the canvas pages use, which repository file it is and the sha256 of
that file when it was uploaded. Run `check` before and after a canvas promotion:

  python3 tools/canvas_assets.py check  [--canvas src/canvas] [--manifest tools/canvas-assets.json]
      exit 1 when a page uses an upload the manifest does not know, or when a repository file changed since its upload
  python3 tools/canvas_assets.py table  [--root DIR ...]
      the sha256 of the stylesheet, page scripts and walk illustration in a built site (for review records)
  python3 tools/canvas_assets.py record BLOB_ID REPO_FILE   (after uploading REPO_FILE as BLOB_ID)
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def used(canvas):
    ids = {}
    for f in sorted(Path(canvas).rglob('*.dc.html')):
        for m in re.findall(r'/_blob/([0-9a-f]{32})', f.read_text(encoding='utf-8')):
            ids.setdefault(m, set()).add(f.relative_to(canvas).as_posix())
    return ids


def check(canvas, manifest):
    man = json.loads(Path(manifest).read_text()) if Path(manifest).exists() else {'assets': {}}
    bad = 0
    for bid, pages in sorted(used(canvas).items()):
        rec = man['assets'].get(bid)
        if not rec:
            print(f'UNKNOWN  /_blob/{bid} (used by {len(pages)} pages): not in {manifest}'); bad += 1; continue
        cur = sha(ROOT / rec['file'])
        state = 'ok      ' if cur == rec['sha256'] else 'STALE   '
        bad += cur != rec['sha256']
        print(f'{state} /_blob/{bid}  {rec["file"]}  uploaded {rec["sha256"][:12]}  repository {cur[:12]}  ({len(pages)} pages)')
    print(f'canvas assets: {len(used(canvas))} uploads used, {bad} problem(s)')
    return bad == 0


def table(roots):
    for r in roots:
        r = Path(r)
        files = [r / 'assets/css/site.css', r / 'assets/img/hermit-walk.svg'] + sorted((r / 'assets/js/pages').glob('home*.js')) + sorted((r / 'assets/js/pages').glob('how-it-works*.js')) + sorted((r / 'assets/js/pages').glob('tour-*.js'))
        print(f'| {r} | file | bytes | sha256 |\n|---|---|---|---|')
        for f in files:
            if f.exists():
                print(f'| | {f.relative_to(r)} | {f.stat().st_size:,} | {sha(f)[:16]} |')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['check', 'table', 'record'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--canvas', default=str(ROOT / 'src/canvas'))
    ap.add_argument('--manifest', default=str(ROOT / 'tools/canvas-assets.json'))
    ap.add_argument('--root', action='append')
    a = ap.parse_args()
    if a.cmd == 'check':
        sys.exit(0 if check(a.canvas, a.manifest) else 1)
    if a.cmd == 'table':
        table(a.root or [ROOT / 'site', ROOT / 'site/preview'])
        sys.exit(0)
    bid, f = a.args
    man = json.loads(Path(a.manifest).read_text()) if Path(a.manifest).exists() else {'assets': {}}
    man['assets'][bid] = {'file': f, 'sha256': sha(ROOT / f)}
    Path(a.manifest).write_text(json.dumps(man, indent=1, sort_keys=True) + '\n')
    print('recorded', bid, f)
