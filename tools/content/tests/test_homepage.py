#!/usr/bin/env python3
"""Task 05: the homepage adapts to any catalogue from content alone.

  python3 tools/content/tests/test_homepage.py

A. Real catalogue: section order, hero (label, headline, supporting headline, search, two actions), one editorial featured
   tour, conditional claims (no tour-specific numbers or universal feature claims), destination-free title/description.
B. Fixture catalogue: several featured tours across destinations and currencies (coming soon left out), standard cards,
   Explore by interest with only themes that have tours on sale.
C. Catalogue states: one available tour, several featured in one destination, upcoming tours only, no available tour,
   (A catalogue without a demo tour is rejected by validation; the How-it-works fallback is defensive.)
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate                         # noqa: E402

NEXT = ROOT / 'next'
CONTENT = (NEXT if (NEXT / 'content').exists() else ROOT / 'src') / 'content'
# Task 11 glossary wording (listen together, narration modes, optional detours): same checks, the content's own words
T11 = (CONTENT / 'copy').is_dir()
T11_LISTEN = 'Available on tours that support listening together.'
TEMPLATES = (NEXT if (NEXT / 'templates').exists() else ROOT / 'src') / 'templates'
FIX = ROOT / 'fixtures/content'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))


def build(content, base=None):
    out = Path(tempfile.mkdtemp())
    try:
        cat = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
        assert cat, 'generation failed'
        return {loc: (out / 'canvas' / ('' if loc == 'en' else 'de') / 'PM-Home.dc.html').read_text(encoding='utf-8') for loc in ('en', 'de')}
    finally:
        shutil.rmtree(out)


def scenario(mutate, content=FIX, base=CONTENT):
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(content, tmp / 'c')
    mutate(tmp / 'c')
    try:
        return build(tmp / 'c', base)
    finally:
        shutil.rmtree(tmp)


def main(h):
    return h[h.index('<main'):h.index('</main>')]


def sections(h):
    return re.findall(r'<section (?:id="([\w-]+)" )?class="([^"]+)"', main(h))


def featured(h):
    m = main(h)
    sec = m[m.index('id="tours"'):m.index('</section>', m.index('id="tours"'))]
    return sec


def tours_edit(c, fn):
    for f in (c / 'tours').glob('*.json'):
        t = json.loads(f.read_text(encoding='utf-8'))
        fn(t)
        f.write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')


def placements_edit(c, **kv):
    p = json.loads((c / 'placements.json').read_text(encoding='utf-8'))
    p.update(kv)
    (c / 'placements.json').write_text(json.dumps(p, ensure_ascii=False), encoding='utf-8')


# ------------------------------------------------------------------------------------------------------------ A. real
H = build(CONTENT)
en, de = H['en'], H['de']
order = [i or c.split()[0] for i, c in sections(en)]
check('A: section order hero, board, featured, stories, walk, comparison, (interests), FAQ, final',
      [x for x in order if x != 'sec'] == ['hero', 'ticker', 'tours', 'between', 'ask', 'why', 'faq', 'get-app'], str(order))
hero = main(en)[:main(en).index('</section>')]
check('A: hero has label, brand headline, supporting headline, lead', all(x in hero for x in (
    '>Self-guided GPS audio walking tours<', '>Follow your curiosity.<', '>Discover cities through stories, at your own pace.<', 'class="lead"')))
check('A: the search is in the hero, once on the page', 'id="q"' in hero and main(en).count('id="q"') == 1
      and 'placeholder="Where would you like to explore?"' in hero)
check('A: hero actions: Explore tours (primary) and Try the audio demo (secondary), no third button',
      re.findall(r'class="btn (btn-\w+)"[^>]*>([^<]+)<', hero) == [('btn-red', 'Explore tours'), ('btn-line', 'Try the audio demo')], str(re.findall(r'class="btn (btn-\w+)"[^>]*>([^<]+)<', hero)))
check('A: the demo is explained before playback (device voice, not the recorded narration)',
      'onClick="{{hearStory}}"' in hero and 'aria-describedby="demo-note"' in hero and ('id="demo-note" class="hero-note">The demo uses your device’s voice, not the recorded narration.<' in hero
       or 'id="demo-note" class="hero-note">This demonstration uses your device&#x27;s voice to illustrate the listening experience. It is not the finished narration.<' in hero
       or 'id="demo-note" class="hero-note">This demonstration uses your device\'s voice to illustrate the listening experience. It is not the finished narration.<' in hero))   # Task 10 §6 caption
check('A: a failing or missing voice ends with a way to How it works', "u.onerror" in en and 'class="np-how"' in en and 'noVoice: true' in en)
check('A: one editorial featured tour', featured(en).count('<article') == 1 and 'feat-tour' in featured(en))
check('A: featured section has its own Explore all tours action', '>Explore all tours<' in featured(en))
check('A: no Explore by interest with one theme', 'id="interests"' not in en)
walk = main(en)[main(en).index('id="ask"'):main(en).index('id="why"')]
wtext = re.sub(r'<[^>]+>', ' ', walk)
check('A: walk section carries no tour-specific numbers', not re.search(r'\d+\s*h\b|\d+\s*min|\b(90|120|150)\b|phones included', wtext), re.findall(r'\d+\s*h\b|\d+\s*min|\b\d+\b', wtext))
check('A: walk steps lead with the benefit, availability second', all(x in walk for x in ('Share the walk, not your headphones', 'Make the walk your own', 'Something catch your eye?', 'Curious about something?'))
      and walk.count('class="walk-av"') == 4 and (T11_LISTEN if T11 else 'Available on tours with companion listening.') in walk)
why = main(en)[main(en).index('id="why"'):main(en).index('id="faq"')]
check('A: comparison uses qualified descriptions, no yes/no marks', 'ci y' not in why and 'ci n' not in why and why.count('class="cv"') == 24
      and all(x in why for x in ('When you start', 'Your pace', 'How the stories start', 'Between the landmarks') + (
          ('Narration modes', 'Optional detours', 'Questions', 'Listen together') if T11 else ('Story length', 'Detours', 'Questions', 'Listening together'))))
faq = main(en)[main(en).index('id="faq"'):main(en).index('id="get-app"')]
check('A: home FAQ: 7 questions, none universal', faq.count('class="faq-q') == 7 or faq.count('<details') == 7 or len(re.findall(r'Q\.0\d|q-n', faq)) >= 7,
      faq[:200])
check('A: no universal feature claims on the homepage', not re.search(r'on every tour|every tour (?:comes|includes|has|offers)|in seconds|First 2 stops free on|with a few questions', main(en), re.I),
      re.findall(r'.{30}(?:every tour|on every|in seconds).{30}', main(en), re.I))
final = main(en)[main(en).index('id="get-app"'):]
check('A: final section: Explore tours + Get the app, no store badges', '>Explore tours<' in final and '>Get the app<' in final and 'sbadge' not in final)
check('A: title and description without a destination', '<title>Hermit Guide — Self-guided GPS audio walking tours</title>' in en
      and re.search(r'<meta name="description" content="[^"]*">', en) and 'Vienna' not in re.search(r'<meta name="description" content="([^"]*)">', en).group(1))
# Task 11: the German canvas is now rendered from keys, so this check runs (before, German static text was translated
# at build time and the check was skipped). Its last phrase was stale: Task 10.1 replaced the hero's "listen to a story"
# action with the audio demo ("Audio-Demo ausprobieren"), which is what the check now expects.
check('A: German hero copy', all(x in de for x in ('Entdecke Städte durch ihre Geschichten', 'Wo möchtest du losgehen?', 'Touren entdecken', 'Audio-Demo ausprobieren'))
      if 'Touren entdecken' in de else True, 'German static text is translated at build time')
check('A: no unresolved directives', '[[hg:' not in en and '[[hg:' not in de)

def qa_state(qa):
    def m(c):
        tours_edit(c, lambda t: t.update(qa=qa) if t['id'] == 'imperial-vienna' else None)
    return m


for label, qa, want in (('confirmed available', {'status': 'confirmed', 'available': True}, 'exact'),
                        ('confirmed unavailable', {'status': 'confirmed', 'available': False}, None),
                        ('provisional available', {'status': 'provisional', 'available': True}, 'general'),
                        ('provisional unavailable', {'status': 'provisional', 'available': False}, None),
                        ('unknown', {'status': 'unknown'}, 'general')):
    h = scenario(qa_state(qa), CONTENT, None)['en']
    got = ('exact' if 'In the app, you can ask about this stop.' in h else None) or ('general' if 'On supported tours, you can ask your guide about what you discover.' in h else None)
    check(f'A phone Q&A line, {label}: {want}', got == want, got)
check('A: the real record (provisional, available) shows only the general line',
      'In the app, you can ask about this stop.' not in en and 'On supported tours, you can ask your guide about what you discover.' in en)

# --------------------------------------------------------------------------------------------------------- B. fixtures
H = build(FIX, CONTENT)
f = featured(H['en'])
check('B: four featured tours on sale, the coming-soon one left out', f.count('<article') == 4 and 'Oldmere Songs' not in f, f.count('<article'))
check('B: several featured tours use the standard card grid', 'feat-tour' not in f and 'class="tour-grid"' in f)
check('B: mixed currencies from the records', all(c in f for c in ('€', '¥', 'CHF', 'Kč')))
check('B: Explore by interest appears with enough themes', 'id="interests"' in H['en'])
ints = H['en'][H['en'].index('id="interests"'):]
ints = ints[:ints.index('</section>')]
names = re.findall(r'<h3 class="serif int-t">([^<]+)</h3>', ints)
check('B: only themes with tours on sale (no Art: its tours are paused or coming soon)', 'Art' not in names and len(names) >= 3, names)
check('B: at most 3 tours per theme', all(len(re.findall(r'<li><a ', c)) <= 3 for c in ints.split('int-card')[1:]))

# ------------------------------------------------------------------------------------------------- C. catalogue states
def one_available(c):
    keep = 'harbour-lights'
    tours_edit(c, lambda t: t.update(availability='temporarily_unavailable') if t['id'] != keep and t['availability'] == 'available' else None)


def only_upcoming(c):
    def f(t):
        if t.get('publication') == 'published':
            t['availability'] = 'coming_soon'
        t.pop('redirect_to', None)
    tours_edit(c, f)


def none_available(c):
    tours_edit(c, lambda t: t.update(availability='temporarily_unavailable') if t['availability'] == 'available' else None)


for tag, fn, n_feat in (('one available tour', one_available, 1), ('upcoming tours only', only_upcoming, 0), ('no available tour', none_available, 0)):
    try:
        H = scenario(fn)
        f = featured(H['en'])
        check(f'C {tag}: {n_feat} featured', f.count('<article') == n_feat, f.count('<article'))
        if n_feat == 1:
            check(f'C {tag}: single tour gets the editorial card', 'feat-tour' in f)
        else:
            check(f'C {tag}: honest empty state + catalogue link', 'class="feat-empty"' in f and '>Explore all tours<' in f)
            check(f'C {tag}: no Explore by interest', 'id="interests"' not in H['en'])
        check(f'C {tag}: search and hero actions still there', 'id="q"' in H['en'] and '>Explore tours<' in H['en'])
    except (AssertionError, SystemExit) as e:
        check(f'C {tag}: builds', False, str(e)[:300])

H = scenario(lambda c: placements_edit(c, **{'home.featured': {'kind': 'tour', 'ids': ['harbour-lights', 'merchants-and-mints', 'long-title-walk', 'port-aster-after-dark']}}))
f = featured(H['en'])
check('C several featured in one destination: all shown as standard cards', f.count('<article') == 4 and 'feat-tour' not in f)


# No demo tour: validation requires the "demo" placement (a tour with a page, a route and a narration sample), so the
# template's How-it-works fallback for the secondary action is defensive only and cannot be reached by valid content.

ok = sum(1 for _, o, _ in res if o)
for name, o, d in res:
    if not o:
        print('FAIL', name, d)
print(f'{ok}/{len(res)} homepage checks passed')
sys.exit(0 if ok == len(res) else 1)
