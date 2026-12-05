#!/usr/bin/env python3
"""Task 10.1: editorial final refinement.

Checks product-claim verification states (single and several tours, provisional vs confirmed), unverified app behaviour
kept out of the copy, private-story labels and exposure, the article length guideline, listenable vs upcoming story
counts, verification evidence levels, the homepage corrections, form and press states, and the launch-readiness register.

  python3 tools/content/tests/test_task10_1.py
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate  # noqa: E402
from model import Catalog  # noqa: E402

NEXT = (ROOT / 'next/content').exists()
BASE = ROOT / ('next' if NEXT else 'src')
CONTENT, TEMPLATES = BASE / 'content', BASE / 'templates'
# Task 11 glossary wording (see test_task10.py): T11_W(new, old) follows the content under test
T11_W = lambda new, old: new if (CONTENT / 'copy').is_dir() else old
FIX = ROOT / 'fixtures/content'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), str(detail)[:240]))


def gen(content, base=None):
    out = Path(tempfile.mkdtemp())
    r = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
    assert r, f'generation failed for {content}'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')}
    shutil.rmtree(out)
    return r[0], pages


def body(html):
    m = re.search(r'<x-dc>(.*)</x-dc>', html, re.S)
    return m.group(1) if m else html


def rd(c, rel):
    return json.loads((c / rel).read_text(encoding='utf-8'))


def wr(c, rel, v):
    (c / rel).write_text(json.dumps(v, ensure_ascii=False), encoding='utf-8')


def mutated(fn, src):
    tmp = Path(tempfile.mkdtemp())
    c = tmp / 'content'
    shutil.copytree(src, c)
    fn(c)
    return tmp, c


def text(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body(html)))


# ================================================================================================ 1. verification states
cat, P = gen(CONTENT)
H, G = P['PM-How'], P['PM-GetApp']
check('states: production claims are provisional (single tour does not confirm anything)',
      all(cat.claims[k]['confirmed'] is False for k in ('preview', 'devices', 'qa')), {k: cat.claims[k]['confirmed'] for k in cat.claims})
feats = dict(re.findall(r'data-feature="(\w+)".*?<p class="mono hw-feat-on">(.*?)</p>', H, re.S))
check('states: How it works says "Planned for Imperial Vienna · not yet confirmed" for every provisional feature',
      all('Planned for' in feats[k] and 'not yet confirmed' in feats[k] for k in ('preview', 'companion', 'modes', 'qa', 'offline')), feats)
check('states: Q&A is never presented as confirmed (the proposed handoff disables it)', 'On <a' not in feats['qa'] and 'Planned for' in feats['qa'])
check('states: unknown detours stay "not confirmed"', T11_W('Not yet confirmed', 'Not confirmed') in feats['detours'])
check('states: no "every tour on sale today" while the records are provisional', 'every tour on sale today' not in (text(H) + text(G)).lower())
check('states: Get the app lead is conditional, benefit first', 'Free to download. Where a tour offers free preview stops, try them before you buy.' in G)
check('states: provisional prices and commercial presentation preserved on the tour page (€6.99 / 6,99 €, no struck price)',
      '<b>€6.99</b>' in P['PM-Tour-Imperial-Vienna'] and re.search('<b>6,99(&nbsp;|\xa0| )€</b>', P['de/PM-Tour-Imperial-Vienna']) and '<s>' not in body(P['PM-Tour-Imperial-Vienna'])
      and '9.99' not in P['PM-Tour-Imperial-Vienna'])


def confirm(c):
    t = rd(c, 'tours/imperial-vienna.json')
    for k in ('preview', 'qa', 'durations'):
        t[k]['status'] = 'confirmed'
    t['commercial']['status'] = 'confirmed'
    for f in t.get('features', []):
        f['status'] = 'confirmed'
    wr(c, 'tours/imperial-vienna.json', t)
tmp, c = mutated(confirm, CONTENT)
try:
    ccat, CP = gen(c)
    cf = dict(re.findall(r'data-feature="(\w+)".*?<p class="mono hw-feat-on">(.*?)</p>', CP['PM-How'], re.S))
    check('states (mutation, confirmed record): single-tour forms name the tour as available', 'Imperial Vienna: First 2 stops free.' in CP['PM-How']
          and 'On <a' in cf['qa'] and 'Planned' not in cf['qa'], cf.get('qa'))
    check('states (mutation, confirmed record): still never "every tour" with one tour', 'every tour on sale today' not in text(CP['PM-GetApp']).lower())
finally:
    shutil.rmtree(tmp)


def several_confirmed(c):
    for p in (c / 'tours').glob('*.json'):
        t = rd(c, 'tours/' + p.name)
        if t.get('availability') == 'available' and t.get('publication') == 'published':
            for k in ('preview', 'qa', 'durations'):
                if isinstance(t.get(k), dict) and t[k].get('status') in ('provisional', 'proposed'):
                    t[k]['status'] = 'confirmed'
            t['commercial']['status'] = 'confirmed'
            wr(c, 'tours/' + p.name, t)
tmp, c = mutated(several_confirmed, FIX)
try:
    fcat2, FP2 = gen(c, CONTENT)
    dv = fcat2.claims['devices']
    ga = text(FP2['PM-GetApp']).lower()
    check('states (several tours, all confirmed): "every tour on sale today" appears exactly when every tour on sale has it confirmed',
          ('every tour on sale today' in ga) == (dv['state'] in ('uniform', 'all') and dv['confirmed']), (dv['state'], dv['confirmed']))
finally:
    shutil.rmtree(tmp)
fcat, FP = gen(FIX, CONTENT)
check('states (several tours, provisional): no "every tour on sale today" anywhere in the fixture pages',
      not any('every tour on sale today' in text(v).lower() for k, v in FP.items() if 'Terms' not in k))

# ================================================================================================ 2. app behaviour
BAN = ['starts playing', 'play again', 'within range', 'Once downloaded', 'Mobile data can be off', 'pause the story', 'Pause any time',
       'finish another day', 'a few minutes', 'timed to fit', 'Location must stay on', 'pause and continue', 'pause whenever', 'You can pause']
BAN_DE = ['halte die Geschichte an', 'an einem anderen Tag', 'ein paar Minuten über', 'pausierst du und gehst weiter', 'Du kannst pausieren']
hits = [(k, b) for k, v in P.items() if not k.endswith('Terms') for b in BAN + BAN_DE if b in text(v)]
check('behaviour: no unverified GPS-trigger, replay, pause/resume, story-length or offline assurances (EN, DE)', not hits, hits[:6])
check('behaviour: the intended concept is kept (GPS audio walking tour, stories belong to places)', 'GPS audio walking tour' in text(H) and 'belongs to' in text(H))
check('behaviour: device-voice demonstration and its disclaimer preserved',
      "This demonstration uses your device&#x27;s voice to illustrate the listening experience. It is not the finished narration." in P['PM-Home']
      or "This demonstration uses your device's voice to illustrate the listening experience. It is not the finished narration." in P['PM-Home'])

# ================================================================================================ 3. stories
FS = FP['PM-Stories']
TOUR_AM = FP['PM-Tour-Aubrelle-Markets']
TOUR_CC = FP['PM-Tour-Cormorant-Coast']
check('private: a private story without a public label shows a neutral label in its route, never its title',
      'Private narration (never on the website)' not in TOUR_CC and 'A story on the way' in TOUR_CC)
check('private: an explicitly permitted public label is shown in the route only', 'Permitted public label (fixture)' in TOUR_AM
      and 'Permitted public label' not in FS and 'Permitted public label' not in FP['PM-Home'])
leak = [k for k, v in FP.items() if 'Private narration' in v]
check('private: no generated page holds the unlabelled private title', not leak, leak)


def story(sid, **kw):
    def f(c):
        st = rd(c, 'stories/fixture.json')
        for s in st:
            if s['id'] == sid:
                for k, v in kw.items():
                    if v is None:
                        s.pop(k, None)
                    else:
                        s[k] = v
        wr(c, 'stories/fixture.json', st)
    return f


def errs(fn):
    tmp, c = mutated(fn, FIX)
    try:
        return Catalog(c, CONTENT).errors()
    finally:
        shutil.rmtree(tmp)


hit = lambda e, sid, field: any(x.id == sid and x.field.startswith(field) for x in e)
check('private: label_public is refused on a public story', hit(errs(story('salt-and-silver', label_public=True)), 'salt-and-silver', 'label_public'))
check('private: a private story cannot carry art, a slug or an excerpt', hit(errs(story('the-narrators-private-script', art='cards/vienna.svg')), 'the-narrators-private-script', 'art'))
short = ['Fictional fixture text, approved as a short article. ' * 6] * 2
check('length: a short approved article without an approved exception is refused',
      hit(errs(story('nets-and-knots', article={'status': 'approved', 'kind': 'legend', 'body': {'en': short, 'de': short}, 'sources': [{'title': 'x'}]})), 'nets-and-knots', 'article.body'))
ok_short = story('nets-and-knots', article={'status': 'approved', 'kind': 'legend', 'body': {'en': short, 'de': short}, 'sources': [{'title': 'x'}],
                                            'length_exception': 'Fixture editor approved a two-paragraph article (fictional test).'})
check('length: an explicitly approved shorter article with sources is accepted', not [x for x in errs(ok_short) if x.id == 'nets-and-knots'])
tmp, c = mutated(ok_short, FIX)
try:
    _, SP = gen(c, CONTENT)
    check('length: the approved shorter article gets its page', 'PM-Story-Nets-And-Knots' in SP and SP['PM-Story-Nets-And-Knots'].count('Fictional fixture text, approved as a short article.') >= 2)
finally:
    shutil.rmtree(tmp)
tiny = ['Too short.']
check('length: below the floor nothing is published, even with an exception',
      hit(errs(story('nets-and-knots', article={'status': 'approved', 'kind': 'legend', 'body': {'en': tiny, 'de': tiny}, 'sources': [{'title': 'x'}], 'length_exception': 'x'})), 'nets-and-knots', 'article.body'))
check('length: an empty article is refused', hit(errs(story('nets-and-knots', article={'status': 'approved', 'kind': 'legend', 'body': {'en': [], 'de': []}, 'sources': [{'title': 'x'}], 'length_exception': 'x'})), 'nets-and-knots', 'article.body'))
check('length: the guideline is configuration (site.json story_page), not code', all(k in cat.site['story_page'] for k in ('min_words', 'min_paragraphs', 'floor_words')))

up = re.search(r'aria-labelledby="stc-a-story-on-an-upcoming-tour">.*?</article>', FS, re.S)
check('upcoming: a story told only on a coming-soon tour is labelled and links to no tour',
      up and T11_W('On a future tour', 'Coming with an upcoming tour') in up.group(0) and 'href=' not in up.group(0), up.group(0)[:200] if up else 'missing')
check('upcoming: no page links a story to a coming-soon tour', not any(re.search(r'href="PM-Tour-Oldmere-Gardens\.dc\.html#story', v) for v in FP.values()))
lead = re.search(r'<p class="lead">([^<]*stories on tours ' + T11_W('available now', 'you can walk today') + r'[^<]*)</p>', FS)
check('stories lead (fixtures): listenable, upcoming and other stories counted separately',
      lead and T11_W('are waiting on future tours', 'come with upcoming tours') in lead.group(1) and T11_W('not yet on a tour available now', 'not part of a tour you can walk today') in lead.group(1), lead.group(1) if lead else '')
r = __import__('render').Renderer(fcat, generate.load(FIX, CONTENT)[1], 'en', {})
L, U_, O = r.st_groups()
check('stories counts: listenable stories are available and on a walkable tour; upcoming ones never counted as listenable',
      all(s.get('availability', 'available') == 'available' and r.st_tours(s) for s in L) and not set(map(id, L)) & set(map(id, U_)), (len(L), len(U_), len(O)))

# ================================================================================================ 4. copy and registers
V, Vd = P['PM-City-Vienna'], P['de/PM-City-Vienna']
check('market tip: verification date and official link', 'Checked 5 December 2026' in V and 'https://www.wien.gv.at/freizeit/einkaufen/maerkte/flohmarkt/' in V
      and 'Geprüft am 5. Dezember 2026' in Vd)
HO = P['PM-Home']
check('homepage: corrected hero line (EN) and no "most visitors"', 'From famous landmarks to the little things you might otherwise walk past.' in HO and 'most visitors' not in body(HO))
# Task 11: German template text lives under keys in content/copy (the exact-English map i18n/de.json is retired there);
# the check still asserts that the natural German line is recorded, now in the rendered German homepage itself.
if (BASE / 'i18n/de.json').exists() and not (CONTENT / 'copy').is_dir():
    de_map = json.loads((BASE / 'i18n/de.json').read_text(encoding='utf-8'))['html']
    check('homepage: natural German equivalent recorded', any('an denen du sonst vielleicht vorbeigehst' in v for v in de_map.values()))
else:
    check('homepage: natural German equivalent recorded', 'an denen du sonst vielleicht vorbeigehst' in P['de/PM-Home'])
check('homepage: Ask the city wording is conditional, section kept', 'On tours that offer it, ask your guide about the place in front of you.' in HO and 'id="ask"' in HO)
R = json.loads((CONTENT / 'editorial/verification.json').read_text(encoding='utf-8'))
check('verification: 14 original claims, 16 entries, each with an outcome', len(R['entries']) == 16 and all(e.get('outcome') for e in R['entries']))
check('verification: nothing unsupported, outdated or unresolved is marked verified',
      all(e['status'] != 'verified' or e['outcome'] in ('Verified', 'Verified with qualification') for e in R['entries']))
LR = json.loads((CONTENT / 'editorial/launch-readiness.json').read_text(encoding='utf-8'))
cats = {c['category']: [i['item'] for i in c['items']] for c in LR['categories']}
need = {'Product verification': ['GPS-trigger behaviour', 'Purchase restoration', 'Conversational questions (Q&A)', 'Companion functionality', 'Offline behaviour'],
        'Commercial and operational': ['Store URLs', 'Customer-support channels and hours', 'Refund procedures', 'Partner commercial terms', 'Legal documentation'],
        'Brand and editorial': ['Founder and team details', 'Press contact', 'Approved public editorial articles', 'Font licensing for press use']}
check('launch register: three categories with the required items, all open', all(all(x in cats.get(k, []) for x in v) for k, v in need.items())
      and all(i['status'] == 'open' for c in LR['categories'] for i in c['items']))
check('launch register: never calls anything launch-ready', 'launch-ready' not in json.dumps(LR).replace('launch-ready from this file', ''))
CR = json.loads((CONTENT / 'editorial/claims-register.json').read_text(encoding='utf-8'))
check('claims register: Terms companion entitlement recorded for commercial and legal review', any('Terms' in e['pages'] and 'legal review' in e['correction'] for e in CR['entries']))
PR = P['PM-Press']
check('press: no font files offered and no unrestricted licence claim', not re.search(r'\.(woff2?|ttf|otf)"', PR) and 'open licence' not in PR and 'check each typeface’s licence' in PR)

# ================================================================================================ 5. built preview (when present)
SITE = ROOT / 'site'
pv, RP = (SITE / 'preview', '/preview') if (SITE / 'preview/contact/index.html').exists() else (SITE, '')   # after promotion: the default site
if (pv / 'contact/index.html').exists() and (SITE / 'preview/fixtures').exists():
    for page in ('contact', 'partners'):
        h = (pv / page / 'index.html').read_text()
        check(f'forms: {page} form never claims success; offline message says nothing was sent',
              'data-offline="This form is not connected yet, so nothing was sent. Please try again later."' in h and 'by email' not in h.split('data-offline=')[1][:120])
    hd = (pv / 'de/contact/index.html').read_text()
    check('forms: German offline message', 'daher wurde nichts gesendet' in hd)
    fx = SITE / 'preview/fixtures'
    blobs = {f: f.read_text(errors='ignore') for f in fx.rglob('*') if f.is_file() and f.suffix in ('.html', '.js', '.json', '.xml', '.txt')}
    leak = [str(f.relative_to(SITE)) for f, t in blobs.items() if 'Private narration (never on the website)' in t or 'Privat Erzählung' in t]
    check('private exposure: unlabelled private title in no HTML, JavaScript, JSON or XML file of the built fixture site', not leak, leak[:5])
    lab = [str(f.relative_to(SITE)) for f, t in blobs.items() if 'Permitted public label (fixture)' in t]
    check('private exposure: a permitted label appears only on its tour page (HTML and its page script)',
          lab and all('aubrelle-markets' in x for x in lab), lab)
    meta = [str(f.relative_to(SITE)) for f, t in blobs.items() if re.search(r'(og:title|og:description|application/ld\+json)[^>]*Permitted public label', t)]
    check('private exposure: never in social metadata or structured data', not meta, meta)
    sm = ''.join(t for f, t in blobs.items() if f.suffix == '.xml')
    check('private exposure: no private story in any sitemap', 'narrators-private' not in sm and 'private-story' not in sm)
    prod = ''.join(f.read_text(errors='ignore') for f in SITE.rglob('*') if f.is_file() and 'preview' not in f.parts and f.suffix in ('.html', '.js', '.json', '.xml'))
    check('production: no private narration, permitted label or fixture story text outside /preview/', not any(x in prod for x in ('Private narration', 'Permitted public label', 'Fictional fixture text')))
    for a in re.findall(r'href="(' + RP + r'/assets/img/[^"]+)" download', (pv / 'press/index.html').read_text()):
        check(f'press: download {a.rsplit("/", 1)[-1]} resolves in the built preview', (SITE / a.lstrip('/')).exists(), a)

w = max(len(n) for n, _, _ in res)
for n, ok, d in res:
    print(('PASS  ' if ok else 'FAIL  ') + n.ljust(w) + ('' if ok else '  ' + d))
f = sum(1 for _, ok, _ in res if not ok)
print(f'{len(res)} checks, {len(res) - f} passed, {f} failed')
sys.exit(1 if f else 0)
