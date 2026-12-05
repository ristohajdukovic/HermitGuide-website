#!/usr/bin/env python3
"""Canvas asset versions (Task 06 §15). The generated canvas pages load shared files (the stylesheet, the walk
illustration, the logo) from canvas uploads, /_blob/<id>. Matching page markup is not enough: an upload can be older
than the repository file it stands for (Task 05.1 found a stylesheet from before Task 04).

tools/canvas-assets.json records, for every upload the canvas pages use, which repository file it is and the sha256 of
that file when it was uploaded. Run `check` before and after a canvas promotion:

  python3 tools/canvas_assets.py check  [--canvas src/canvas] [--manifest tools/canvas-assets.json] [--served FILE]
      exit 1 when a page uses an upload the manifest does not know, when a repository file changed since its upload,
      when a page that runs a shared component does not carry the current component code (Task 06.1: the walk and the
      demo player are inlined into the page scripts), or (--served: the canvas's own asset list, list_assets JSON) when
      the canvas serves different bytes than the manifest records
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


COMPONENTS = {'function HermitWalk(section)': 'src/components/hermit-walk/hermit-walk.js',
              'const HG_DEMO = (function ()': 'src/components/demo-player/demo-player.js',
              'const HG_TEXT = {': 'src/components/catalogue/text.js',              # Task 07
              'const HG_CAT = (function ()': 'src/components/catalogue/catalogue.js',
              'const HG_TOURS = (function ()': 'src/components/catalogue/tours-page.js',
              'const HG_DIR = (function ()': 'src/components/destinations/directory.js',       # Task 08
              'const HG_TP = (function ()': 'src/components/tour/tour-page.js'}                # Task 09 (review copy in next/ until promotion)
REVIEW = False


def repo(f):
    """the repository file an asset stands for; with --review, the review copy in next/ when there is one"""
    if REVIEW and f.startswith('src/') and (ROOT / 'next' / f[4:]).exists():
        return ROOT / 'next' / f[4:]
    return ROOT / f


def check(canvas, manifest, served=None):
    man = json.loads(Path(manifest).read_text()) if Path(manifest).exists() else {'assets': {}}
    srv = {}
    if served:
        data = json.loads(Path(served).read_text())
        for a in data.get('assets', data if isinstance(data, list) else []):
            srv[a['opaque_id']] = a.get('source_sha256') or a.get('sha256')
    bad = 0
    for bid, pages in sorted(used(canvas).items()):
        rec = man['assets'].get(bid)
        if not rec:
            print(f'UNKNOWN  /_blob/{bid} (used by {len(pages)} pages): not in {manifest}'); bad += 1; continue
        cur = sha(repo(rec['file']))
        pending = REVIEW and cur != rec['sha256'] and repo(rec['file']) != ROOT / rec['file']
        state = 'ok      ' if cur == rec['sha256'] else ('PENDING ' if pending else 'STALE   ')
        bad += cur != rec['sha256'] and not pending
        if pending:
            print(f'         review copy {repo(rec["file"]).relative_to(ROOT)} differs from the upload: upload it and record it at promotion')
        line = f'{state} /_blob/{bid}  {rec["file"]}  uploaded {rec["sha256"][:12]}  repository {cur[:12]}  ({len(pages)} pages)'
        if served:
            s_ = srv.get(bid)
            if s_ != rec['sha256']:
                bad += 1; line += f'  SERVED {str(s_)[:12]} (differs)'
            else:
                line += '  served = uploaded'
        print(line)
    # inlined shared components: every page that runs one carries the current file
    for marker, f in COMPONENTS.items():
        code = repo(f).read_text(encoding='utf-8').rstrip('\n') if repo(f).exists() else None
        pages = [p for p in sorted(Path(canvas).rglob('*.dc.html')) if marker in p.read_text(encoding='utf-8')]
        if not pages:
            continue
        stale = [p.relative_to(canvas).as_posix() for p in pages if code is None or code not in p.read_text(encoding='utf-8')]
        bad += len(stale)
        print(f'{"ok      " if not stale else "STALE   "} inline {repo(f).relative_to(ROOT)} ({sha(repo(f))[:12] if code else "missing"})  in {len(pages)} pages' + (f'  stale: {stale[:4]}' if stale else ''))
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
    ap.add_argument('--served')
    ap.add_argument('--review', action='store_true', help='check review sources (src/ overlaid with next/) against the uploads')
    a = ap.parse_args()
    REVIEW = a.review
    if a.cmd == 'check':
        sys.exit(0 if check(a.canvas, a.manifest, a.served) else 1)
    if a.cmd == 'table':
        table(a.root or [ROOT / 'site', ROOT / 'site/preview'])
        sys.exit(0)
    bid, f = a.args
    man = json.loads(Path(a.manifest).read_text()) if Path(a.manifest).exists() else {'assets': {}}
    man['assets'][bid] = {'file': f, 'sha256': sha(ROOT / f)}
    Path(a.manifest).write_text(json.dumps(man, indent=1, sort_keys=True) + '\n')
    print('recorded', bid, f)
