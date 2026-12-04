"""Build board test variants of the fixture catalogue: 0, 2, 5 and 20 available destinations (+ many upcoming).
Output: /tmp/hgvar/v{N}/ (served at http://localhost:8774/v{N}/). Uses the preview sources (src + next)."""
import json, re, shutil, sys
from pathlib import Path

ROOT = Path('/home/claude/hermitguide-website')
sys.path.insert(0, str(ROOT / 'tools'))
import build_preview as bp   # noqa: E402

FIX = ROOT / 'fixtures/content'
OUT = Path('/tmp/hgvar')
NAMES = ['Aldermoor', 'Bréval', 'Cliffhaven', 'Dunmarrow', 'Esterhaz-über-dem-Wald', 'Fennwick', 'Gaurì', 'Holloway Quay', 'Isleworth Green',
         'Jöhstadt', 'Kestrel Point', 'Lindqvist', 'Marrowgate', 'Nørrebakke', 'Oakhollow', 'Pellinore', 'Quillan', 'Rookwood', 'Sablière', 'Tiverne',
         'Upperfold', 'Valcourt', 'Wrenbury', 'Yarrow Cross', 'Zelená Hora']


def write(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1))


def tours_of(c, dest):
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text())
        if t['destination'] == dest:
            yield f, t


def set_status(c, dests, availability):
    for d in dests:
        for f, t in tours_of(c, d):
            t['availability'] = availability; write(f, t)


def clone(c, i, name, availability):
    did = f'var-{i:02d}'
    src = json.loads((c / 'destinations/kiyora.json').read_text())
    txt = json.dumps(src, ensure_ascii=False).replace('kiyora', did).replace('Kiyora', name)
    d = json.loads(txt)
    d['code'] = 'V' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i // 26] + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i % 26]; d['order'] = 900 + i; d['name'] = {'en': name, 'de': name}; d['local_name'] = name
    write(c / f'destinations/{did}.json', d)
    stops = json.loads(json.dumps(json.loads((c / 'stops/kiyora.json').read_text()), ensure_ascii=False).replace('kiyora', did).replace('Kiyora', name))
    write(c / f'stops/{did}.json', stops)
    f, t = next((f, t) for f, t in tours_of(c, 'kiyora') if t['id'] == 'kiyora-gardens')
    t2 = json.loads(json.dumps(t, ensure_ascii=False).replace('kiyora', did).replace('Kiyora', name))
    t2['id'] = t2['slug'] = f'{did}-walk'; t2['code'] = 'W' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i // 26] + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i % 26]; t2['order'] = 2000 + i; t2['availability'] = availability
    t2['title'] = {'en': f'{name} Walk', 'de': f'{name} Spaziergang'}
    write(c / f'tours/{did}-walk.json', t2)
    return did


def variant(n):
    tmp = Path(f'/tmp/hgvar-src-{n}')
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(FIX, tmp)
    pl = json.loads((tmp / 'placements.json').read_text())
    avail = ['port-aster', 'saint-aubrelle', 'elmbridge', 'kiyora', 'vellenstadt']
    if n in (0, 2):   # archived tours redirect to tours that are no longer on sale here
        for f in (tmp / 'tours').glob('*.json'):
            if json.loads(f.read_text()).get('publication') == 'archived':
                f.unlink()
    if n == 0:
        set_status(tmp, avail, 'coming_soon'); live = []
    elif n == 2:
        set_status(tmp, ['saint-aubrelle', 'elmbridge', 'vellenstadt'], 'coming_soon'); live = ['port-aster', 'kiyora']
    elif n == 5:
        live = avail
    else:
        extra = [clone(tmp, i, NAMES[i], 'available') for i in range(15)]
        for i in range(15, 25):
            clone(tmp, i, NAMES[i], 'coming_soon')
        live = avail + extra[:3]
    pl['board.live']['ids'] = live
    if n == 0:   # nothing on sale: placements of tours on sale would only warn; leave them
        pass
    write(tmp / 'placements.json', pl)
    dest = OUT / f'v{n}'
    shutil.rmtree(dest, ignore_errors=True)
    bp.build_variant(f'/v{n}', Path(f'/tmp/hgvar-build-src-{n}'), Path(f'/tmp/hgvar-build-out-{n}'), tmp)
    shutil.copytree(Path(f'/tmp/hgvar-build-out-{n}'), dest)
    print('built', dest)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for n in [int(x) for x in (sys.argv[1:] or ['0', '2', '5', '20'])]:
        variant(n)
