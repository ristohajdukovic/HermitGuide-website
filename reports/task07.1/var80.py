"""80-tour fictional catalogue: 40 available, 20 temporarily unavailable, 20 coming soon → /tmp/hgvar/c80 (port 8774)."""
import json, copy, shutil, sys
from pathlib import Path
ROOT = Path('/home/claude/hermitguide-website')
sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT / 'tools/content/tests'))
import build_preview as bp
FIX = ROOT / 'fixtures/content'
tmp = Path('/tmp/hgvar-src-c80'); shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(FIX, tmp)
tours = [json.loads(p.read_text()) for p in sorted((tmp / 'tours').glob('*.json'))]
sell = sorted([t for t in tours if t.get('publication') == 'published' and t.get('availability') == 'available'], key=lambda t: t['id'] != 'harbour-lights')
for p in (tmp / 'tours').glob('*.json'):
    t = json.loads(p.read_text())
    if t.get('publication') == 'archived': p.unlink()
L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
for i in range(80 - len(tours)):
    t = copy.deepcopy(sell[i % len(sell)])
    t['id'] = t['slug'] = f'{t["id"]}-x{i}'; t['code'] = 'X' + L[i // 26] + L[i % 26]
    t['title'] = {k: f'{v} {i}' for k, v in t['title'].items()}; t['order'] = 1000 + i
    t['availability'] = 'available' if i < 25 else ('temporarily_unavailable' if i < 43 else 'coming_soon')
    if t['availability'] == 'coming_soon':
        t['commercial'] = {**t['commercial'], 'price_status': 'unannounced'}; t['commercial'].pop('price', None); t['commercial'].pop('reference_price', None)
    (tmp / 'tours' / f'{t["id"]}.json').write_text(json.dumps(t, ensure_ascii=False))
dest = Path('/tmp/hgvar/c80'); shutil.rmtree(dest, ignore_errors=True)
bp.build_variant('/c80', Path('/tmp/hgvar-build-src-c80'), Path('/tmp/hgvar-build-out-c80'), tmp)
shutil.copytree(Path('/tmp/hgvar-build-out-c80'), dest); print('built', dest)
