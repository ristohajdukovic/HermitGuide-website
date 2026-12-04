"""Fixture variant: Kiyora without card or stamp artwork (in preparation), Greywater with no card art → /tmp/hgvar/art."""
import json, shutil, sys
from pathlib import Path
ROOT = Path('/home/claude/hermitguide-website'); sys.path.insert(0, str(ROOT / 'tools'))
import build_preview as bp
tmp = Path('/tmp/hgvar-src-art'); shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(ROOT / 'fixtures/content', tmp)
k = json.loads((tmp / 'destinations/kiyora.json').read_text()); k['card_art'] = {'status': 'in_preparation'}; k['stamp']['art'] = {'status': 'none'}
(tmp / 'destinations/kiyora.json').write_text(json.dumps(k, ensure_ascii=False))
g = json.loads((tmp / 'destinations/greywater.json').read_text()); g.pop('card_art', None)
(tmp / 'destinations/greywater.json').write_text(json.dumps(g, ensure_ascii=False))
for f in (tmp / 'tours').glob('*.json'):
    t = json.loads(f.read_text())
    if t.get('publication') == 'archived': f.unlink()
dest = Path('/tmp/hgvar/art'); shutil.rmtree(dest, ignore_errors=True)
bp.build_variant('/art', Path('/tmp/hgvar-build-src-art'), Path('/tmp/hgvar-build-out-art'), tmp)
shutil.copytree(Path('/tmp/hgvar-build-out-art'), dest); print('built', dest)
