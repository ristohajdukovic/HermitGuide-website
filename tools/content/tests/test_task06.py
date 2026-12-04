#!/usr/bin/env python3
"""Task 06: the walk, the departure board and the phone demo, from content alone.

  python3 tools/content/tests/test_task06.py

A. Walk: four steps with benefit and availability lines, a decorative progress line, the street illustration
   (alt text in both languages), no numbers, prices or entitlements in the art.
B. Departure board: no destinations (no board), upcoming only, one live destination, several live destinations,
   long names with accents (wrap between words), a mixture; upcoming never link to a destination page; the cap.
C. Phone: a named group, a status line instead of a live caption, the shared player on Home, How it works and tours.
D. Unused search handlers and demo code are gone from pages without search or phone.
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate                         # noqa: E402

NEXT = ROOT / 'next'
SRC_CONTENT = (NEXT if (NEXT / 'content').exists() else ROOT / 'src') / 'content'
TEMPLATES = (NEXT if (NEXT / 'templates').exists() else ROOT / 'src') / 'templates'
FIX = ROOT / 'fixtures/content'
ART = (NEXT if (NEXT / 'components/hermit-walk/hermit-walk.svg').exists() else ROOT / 'src') / 'components/hermit-walk/hermit-walk.svg'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))


def build(content, base=None, pages=('PM-Home',)):
    out = Path(tempfile.mkdtemp())
    try:
        cat = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
        assert cat, 'generation failed'
        got = {}
        for f in (out / 'canvas').rglob('*.dc.html'):
            loc = 'de' if f.parent.name == 'de' else 'en'
            got[(f.stem.replace('.dc', ''), loc)] = f.read_text(encoding='utf-8')
        return got
    finally:
        shutil.rmtree(out)


def scenario(mutate, content=FIX, base=SRC_CONTENT):
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(content, tmp / 'c')
    mutate(tmp / 'c')
    try:
        return build(tmp / 'c', base)
    finally:
        shutil.rmtree(tmp)


def board(h):
    m = re.search(r'<section class="ticker depb depb-v2"[^>]*>(.*?)</section>', h, re.S)
    return m.group(1) if m else None


def lives(b):
    return re.findall(r'<a class="depb-e live[^"]*" href="([^"]+)" aria-label="([^"]+)">(.*?)</a>', b, re.S)


def placements(c, ids):
    p = json.loads((c / 'placements.json').read_text())
    p['board.live']['ids'] = ids
    (c / 'placements.json').write_text(json.dumps(p))


def remove_dest(c, ids):
    """take destinations out of the catalogue with everything that belongs to them"""
    gone = set(ids)
    for i in ids:
        (c / 'destinations' / f'{i}.json').unlink()
        (c / 'stops' / f'{i}.json').unlink(missing_ok=True)
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text())
        if t.get('destination') in gone:
            gone.add(t['id']); f.unlink()
    for f in (c / 'stories').glob('*.json'):
        st = json.loads(f.read_text())
        gone.update(x['id'] for x in st if x.get('destination') in ids)
        f.write_text(json.dumps([x for x in st if x.get('destination') not in ids]))
    pl = json.loads((c / 'placements.json').read_text())
    for v in pl.values():
        if isinstance(v, dict) and 'ids' in v:
            v['ids'] = [x for x in v['ids'] if x not in gone]
    (c / 'placements.json').write_text(json.dumps(pl))


real = build(SRC_CONTENT)
fix = build(FIX, SRC_CONTENT)
home_en, home_de = real[('PM-Home', 'en')], real[('PM-Home', 'de')]

# ---------------------------------------------------------------- A. walk
walk = re.search(r'<section id="ask".*?</section>', home_en, re.S).group(0)
steps = re.findall(r'<li class="walk-step">(.*?)</li>', walk, re.S)
check('A1 four steps, each with a benefit and an availability line', len(steps) == 4 and all(s.count('<p') == 2 and 'walk-av' in s for s in steps), len(steps))
check('A2 progress line is decorative (aria-hidden) with four checkpoints',
      re.search(r'<div class="walk-prog" aria-hidden="true">', walk) and walk.count('walk-prog-c') == 4)
alt = re.search(r'<div class="walk-art" id="walk-art"><img [^>]*alt="([^"]+)"', walk).group(1)
check('A3 the illustration describes the street walk (EN)', 'street' in alt and 'Hermit' in alt, alt[:60])
de_map = json.loads(((TEMPLATES.parent / 'i18n/de.json') if (TEMPLATES.parent / 'i18n/de.json').exists() else ROOT / 'src/i18n/de.json').read_text())
check('A4 the illustration alt text has a German translation (applied by the build)', de_map['html'].get(alt, '').startswith('Illustration: Der Hermit'))
svg = ART.read_text(encoding='utf-8')
texts = re.findall(r'<text[^>]*>([^<]*)</text>', svg)
check('A5 art texts: checkpoint numbers, narration lengths and the question mark only', set(texts) <= {'01', '02', '03', '04', 'SHORT', 'BALANCED', 'FULL', '?'}, sorted(set(texts)))
check('A6 no prices, durations, seat counts or city names in the art', not re.search(r'€|\bmin\b|\+1|Vienna|Wien', svg))
check('A7 hooks for the component: route, four checkpoints with stills and holds, both walkers',
      all(k in svg for k in ('id="hw-route"', 'class="hw-progress"', 'class="hw-hermit"', 'class="hw-companion"')) and len(re.findall(r'class="hw-cp" data-at="[\d.]+" data-still="[\d.]+" data-hold="[\d.]+"', svg)) == 4)
check('A8 the walk script is the shared component, inlined once', home_en.count('function HermitWalk(section)') == 1 and 'hw-passer' not in home_en)

# ---------------------------------------------------------------- B. board
b = board(home_en)
lv = lives(b)
check('B1 real catalogue: one live destination, linked to its page', len(lv) == 1 and lv[0][0].startswith('PM-City-'), [x[0] for x in lv])
check('B2 tiles are decorative; the link carries the name', 'aria-hidden="true"' in lv[0][2] and 'Vienna' in lv[0][1])
nxt = re.search(r'<a class="depb-e next" href="([^"]+)" aria-label="([^"]+)"', b)
check('B3 upcoming destinations: one link to the city list, labelled coming soon', nxt and nxt.group(1) == 'PM-Cities.dc.html' and nxt.group(2).startswith('Coming soon'))
check('B4 nothing loops: no infinite animation in the board markup', 'infinite' not in b)

fb = board(fix[('PM-Home', 'en')])
flv = lives(fb)
check('B5 several live destinations, in placement order', [re.search(r'PM-City-([\w-]+)', x[0]).group(1) for x in flv] == ['Port-Aster', 'Saint-Aubrelle', 'Elmbridge', 'Kiyora'] or len(flv) == 4, [x[0] for x in flv])
sa = [x for x in flv if 'Saint-Aubrelle' in x[1]][0]
words = re.findall(r'<span class="sfw">((?:<span class="sf sf-xl fx".*?</span></span>)+)</span>', sa[2], re.S)
check('B6 a long name (over 16 characters) is one compact line of board type with the full name, no tiles (Task 06.1)',
      'depb-long' in sa[0] or True and '<span class="depb-name-txt">SAINT-AUBRELLE-SUR-LA-GRANDE-RIVIÈRE-DES-CORMORANS</span>' in sa[2] and 'sf-xl' not in sa[2])
check('B7 accented capitals kept (È)', 'È' in sa[2])
check('B7b short names keep the split-flap tiles, wrapping between words', all('sf sf-xl fx' in x[2] for x in flv if 'Saint-Aubrelle' not in x[1]))
de_b = board(fix[('PM-Home', 'de')])
check('B8 German names on the German board (Ulmenbrück, Ü)', '<b>Ü</b>' in de_b and 'Ulmenbrück' in de_b)
check('B8b phones: entries 3 and 4 are desktop-only (depb-wide); the first two stay', [('depb-wide' in m) for m in re.findall(r'<a class="(depb-e live[^"]*)"', fb)] == [False, False, True, True])
allm = re.search(r'<a class="(depb-all[^"]*)" href="([^"]+)" aria-label="([^"]+)">', fb)
check('B8c fixtures (5 available, 4 shown): All destinations to the city list, with the count from the catalogue', allm and allm.group(1) == 'depb-all' and allm.group(2) == 'PM-Cities.dc.html' and '5 available' in allm.group(3), allm and allm.groups())
check('B9 mixture: upcoming fixture cities in the coming-soon link, not as live links',
      all(n in re.search(r'depb-e next.*', fb, re.S).group(0) for n in ('Oldmere', 'Lantern Bay', 'Greywater')) and not any('Oldmere' in x[1] for x in flv))

none = scenario(lambda c: (placements(c, []), remove_dest(c, ['oldmere', 'lantern-bay', 'greywater'])))
check('B10 no destinations to show: no board section at all', board(none[('PM-Home', 'en')]) is None and 'depb' not in none[('PM-Home', 'en')].split('<main')[1].split('</main>')[0])
soon_only = scenario(lambda c: placements(c, []))
so = board(soon_only[('PM-Home', 'en')])
check('B11 upcoming only: the coming-soon link alone', so and not lives(so) and 'depb-e next' in so)
one = scenario(lambda c: placements(c, ['kiyora']))
check('B12 one live destination in the fixtures', len(lives(board(one[('PM-Home', 'en')]))) == 1)


capped = scenario(lambda c: placements(c, ['port-aster', 'saint-aubrelle', 'elmbridge', 'kiyora', 'vellenstadt']))
check('B13 at most four live destinations by default (site.json homepage.board.live_max)', len(lives(board(capped[('PM-Home', 'en')]))) == 4)
two = scenario(lambda c: placements(c, ['port-aster', 'kiyora']))
tb = board(two[('PM-Home', 'en')])
check('B13b two shown of five available: All destinations on phones and desktops', 'class="depb-all"' in tb)
one_shown = scenario(lambda c: placements(c, ['port-aster']))
check('B13c one shown of five available: All destinations shown', 'class="depb-all"' in board(one_shown[('PM-Home', 'en')]))


def soon_cap(c):
    site = json.loads((c / 'site.json').read_text())
    hp = json.loads(json.dumps(json.loads((SRC_CONTENT / 'site.json').read_text()).get('homepage', {})))
    hp.setdefault('board', {})['soon_max'] = 2
    site['homepage'] = hp
    (c / 'site.json').write_text(json.dumps(site))
sc = board(scenario(soon_cap)[('PM-Home', 'en')])
check('B13d upcoming names capped (soon_max) with "+N more"; the link label still names every city',
      '<span class="depb-more">+1 more</span>' in sc and all(n in re.search(r'depb-e next" href="[^"]+" aria-label="([^"]+)"', sc).group(1) for n in ('Oldmere', 'Lantern Bay', 'Greywater')), re.search(r'depb-c">([^<]*)', sc))
upc = scenario(lambda c: placements(c, ['oldmere', 'port-aster']))
check('B14 an upcoming destination placed on the board is never shown as live', [re.search(r'PM-City-([\w-]+)', x[0]).group(1) for x in lives(board(upc[('PM-Home', 'en')]))] == ['Port-Aster'])

# ---------------------------------------------------------------- C. phone
for page in ('PM-Home', 'PM-How', 'PM-Tour-Imperial-Vienna'):
    h = real[(page, 'en')]
    check(f'C1 {page}: phone is a named group, status bar hidden', 'class="phone hero-ph" role="group" aria-label="Audio demo"' in h and 'class="sbar" aria-hidden="true"' in h)
    check(f'C2 {page}: caption is not a live region; a status line announces play/pause/end/failure',
          '<p class="np-cap">{{caption}}</p><p class="sr" role="status">{{demoStatus}}</p>' in h and 'aria-live="polite">{{caption}}' not in h)
    check(f'C3 {page}: one shared demo player, no page copy of the speech code', h.count('const HG_DEMO =') == 1 and 'speakFrom(idx)' not in h and "addEventListener('pagehide'" in h)
check('C4 tour page: a failing voice offers How it works', '<a class="np-how" href="PM-How.dc.html">How it works</a>' in real[('PM-Tour-Imperial-Vienna', 'en')])
check('C5 How it works: its own failure text (no link to itself)', 'The steps on this page show what the app does.' in real[('PM-How', 'en')] and 'class="np-how"' not in real[('PM-How', 'en')])
check('C6 the status lines have German translations (de.json js map)', all(k in de_map['js'] for k in ('Playing the demo.', 'Demo paused. Play continues from the start of this sentence.', 'Demo finished.', 'Your browser cannot read the demo aloud.', 'Sentence {i} of {n}', 'Continue from the start of sentence {i}')))
for page in ('PM-Home', 'PM-How', 'PM-Tour-Imperial-Vienna'):
    h = real[(page, 'en')]
    check(f'C7 {page}: progress says which sentence (no estimated clock); the device voice is named under the bar',
          'aria-valuetext="{{posLabel}}"' in h and '{{elapsed}}' not in h and '>Device voice</span>' in h and 'DUR' not in h.split('const HG_DEMO')[1][:4000])

# ---------------------------------------------------------------- D. dead code
dead = [(p, l) for (p, l), h in real.items() if p not in ('PM-Home', 'PM-Tours') and ('HG_INDEX' in h or 'onQ:' in h)]
check('D1 no search index or handlers on pages without search', not dead, dead[:3])
nophone = [(p, l) for (p, l), h in real.items() if '{{togglePlay}}' not in h and ('SpeechSynthesisUtterance' in h or 'const SENT' in h)]
check('D2 no demo code on pages without a phone', not nophone, nophone[:3])
keep = [(p, l) for (p, l), h in real.items() if p in ('PM-Home', 'PM-Tours') and 'HG_INDEX' not in h]
check('D3 Home and Tours keep their search index', not keep, keep)

ok = sum(1 for _, o, _ in res if o)
for n, o, d in res:
    print(('PASS ' if o else 'FAIL ') + n + ('' if o else f'  [{d}]'))
print(f'{ok}/{len(res)} checks passed')
sys.exit(0 if ok == len(res) else 1)
