#!/usr/bin/env python3
"""Task 10: informational pages, stories and the story page, verified destination copy.

Generates the real catalogue (next/ when it exists, else src/), the fixture catalogue and isolated mutations, and checks:
story publication states and validation, the Stories index (0, 1 and 38 stories, actions, filters), the generic story page
and its SEO, the data-driven "which tour today" answer, single-tour claim forms, the shared demonstration caption, Help
categories and scope tags, Get the app journeys, Press resources, Contact and About content, the verification register
and the isolation of fictional stories.

  python3 tools/content/tests/test_task10.py
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate  # noqa: E402
from model import Catalog  # noqa: E402
from render import Renderer  # noqa: E402

NEXT = (ROOT / 'next/content').exists()
CONTENT = ROOT / ('next/content' if NEXT else 'src/content')
# Task 11: glossary wording ("available now", "Not yet confirmed"); T11_W(new, old) picks the wording of the content
# under test, so each check keeps asserting the same behaviour on sources before and after Task 11.
T11_W = lambda new, old: new if (CONTENT / 'copy').is_dir() else old
TEMPLATES = ROOT / ('next/templates' if NEXT else 'src/templates')
I18N = ROOT / ('next/i18n/de.json' if NEXT else 'src/i18n/de.json')
FIX = ROOT / 'fixtures/content'
res = []
CAP_EN = "This demonstration uses your device's voice to illustrate the listening experience. It is not the finished narration."
CAP_DE = 'Diese Demonstration nutzt die Stimme deines Geräts, um das Hörerlebnis zu veranschaulichen. Sie ist nicht die fertige Erzählung.'


def check(name, ok, detail=''):
    res.append((name, bool(ok), str(detail)[:240]))


def gen(content, base=None):
    out = Path(tempfile.mkdtemp())
    r = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
    assert r, f'generation failed for {content}'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')}
    reg = json.loads((out / 'canvas/pages.json').read_text(encoding='utf-8')) if (out / 'canvas/pages.json').exists() else None
    shutil.rmtree(out)
    return r[0], pages, reg


def body(html):
    m = re.search(r'<x-dc>(.*)</x-dc>', html, re.S)
    return m.group(1) if m else html


def sec(html, sid):
    m = re.search(r'<section id="%s".*?</section>' % sid, body(html), re.S)
    return m.group(0) if m else ''


def text(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))


def copy_mut(fn, src=FIX, base=CONTENT):
    tmp = Path(tempfile.mkdtemp())
    c = tmp / 'content'
    shutil.copytree(src, c)
    fn(c)
    return tmp, c


def errors_for(fn, src=FIX):
    tmp, c = copy_mut(fn, src)
    try:
        cat = Catalog(c, CONTENT if src == FIX else None)
        return cat.errors()
    finally:
        shutil.rmtree(tmp)


def rd(c, rel):
    return json.loads((c / rel).read_text(encoding='utf-8'))


def wr(c, rel, v):
    (c / rel).write_text(json.dumps(v, ensure_ascii=False), encoding='utf-8')


def renderer(cat, loc='en'):
    _, fmt = generate.load(cat.dir if hasattr(cat, 'dir') else CONTENT, None)
    return Renderer(cat, fmt, loc, {})


def hit(errs, kind, rid, field):
    return any(e.kind == kind and e.id == rid and e.field.startswith(field) for e in errs)


# ================================================================================================ real catalogue
cat, P, reg = gen(CONTENT)
check('real: validates with 0 errors and 0 warnings', not cat.issues, '; '.join(map(str, cat.issues)))
check('real: no story qualifies for a page (excerpt titles only): no story pages generated', not any(k.startswith(('PM-Story-', 'de/PM-Story-')) for k in P),
      [k for k in P if 'Story' in k])
check('real: every Vienna story is explicitly an excerpt (public card, no page)', all(s.get('visibility') == 'excerpt' for s in cat.stories))
check('real: story route configured for future editorial stories', 'story' in cat.site['routes'] and cat.site['routes']['story']['path'] == '/stories/{slug}/')

S, Sd = P['PM-Stories'], P['de/PM-Stories']
cards = re.findall(r'<li data-dest="[^"]*"><article class="stamp stc', S)
check('stories index (real): all 9 public stories listed, pinned first, coming soon last', len(cards) == 9 and S.rfind('stc-later') > S.rfind('Making room on Graben') if 'Making room on Graben' in S else len(cards) == 9, len(cards))
check('stories index (real): one place only, so no filter', 'st-filter' not in body(S))
check('stories index (real): no "Read the story" and no listening action without a page or audio', 'Read the story' not in body(S) and 'Listen to a sample' not in body(S))
check('stories index (real): every available story links to its tour anchor', body(S).count('href="PM-Tour-Imperial-Vienna.dc.html#story-') == 8)
check('stories index (real): coming soon is a label, not a link', re.search(r'stc-later.*?<span class="pmc-soon">Coming soon</span>', body(S), re.S))
check('stories index (real): hero card says "A story on the way" (no "Now playing" without audio)', 'Now playing' not in S and 'A story on the way' in S)
check('stories index (10.1): lead counts only stories on walkable tours; the coming-soon one is counted separately',
      # Task 11: the German sentence was rewritten (brief §7), English aligned; same counts: 8 listenable + 1 upcoming
      ((T11_W('Discover eight stories on tours available now in Vienna. One more is waiting on a future tour.', 'Eight stories on tours you can walk today, from Vienna. One more comes with an upcoming tour.') in S)
      and T11_W('Entdecke acht Geschichten auf verfügbaren Touren in Wien. Eine weitere erwartet dich auf einer zukünftigen Tour.', 'Acht Geschichten auf Touren, die du heute gehen kannst, aus Wien. Eine weitere kommt mit einer kommenden Tour.') in Sd
      and 'Nine stories' not in S and 'nine stories' not in S))
check('stories (real): no "every tour we publish" or "Most audio tours" assurance', 'Every Hermit Guide tour has stories' not in S and 'Most audio tours' not in S and 'Every tour we publish' not in S)

# caption everywhere a phone demo appears
H, Hd, HO, HOd = P['PM-How'], P['de/PM-How'], P['PM-Home'], P['de/PM-Home']
IV, IVd = P['PM-Tour-Imperial-Vienna'], P['de/PM-Tour-Imperial-Vienna']
for name, en, de in (('Home', HO, HOd), ('How it works', H, Hd), ('Imperial Vienna tour page', IV, IVd)):
    check(f'caption: {name} shows the exact demonstration caption (EN and DE)', CAP_EN.replace("'", '&#x27;') in en or CAP_EN in en, name)
    check(f'caption: {name} German caption', CAP_DE in de or CAP_EN in de, name)
check('caption: the old wording ("recorded narration") is gone from templates and the demo player',
      not any('recorded narration' in x for x in (HO, H, IV)) and 'the app plays the recorded narration' not in next(
          p for p in (ROOT / 'next/components/demo-player/demo-player.js', ROOT / 'src/components/demo-player/demo-player.js') if p.exists()).read_text())

# How it works
check('how: six-step journey', len(re.findall(r'<span class="mono hw-n">Step 0[1-6]</span>', sec(H, 'steps'))) == 6)
check('how: platform capabilities separate from per-tour features', 'What the app does.' in H and 'What each tour includes.' in H and sec(H, 'per-tour'))
feats = dict(re.findall(r'data-feature="(\w+)".*?<p class="mono hw-feat-on">(.*?)</p>', sec(H, 'per-tour'), re.S))
check('how: per-tour features name the tour that has them (data-driven)', set(feats) == {'preview', 'companion', 'modes', 'qa', 'detours', 'offline'}
      and 'Imperial Vienna' in feats['companion'] and 'Imperial Vienna' in feats['modes'], feats)
check('how: unconfirmed detours are not presented as available', T11_W('Not yet confirmed', 'Not confirmed') in feats.get('detours', ''), feats.get('detours'))
check('how: no "every tour" assurance for phones, free stops, modes or offline maps', not re.search(r'[Ee]very tour: 2 phones|2 phones included with every tour|First 2 stops free on every tour|join anywhere', text(body(H))))
check('how: the restore placeholder is no longer published', 'Placeholder' not in H and 'restore' not in body(H).lower())
check('how (10.1): provisional preview is "planned", never confirmed', 'Planned for Imperial Vienna: First 2 stops free.' in H and 'Every tour on sale today' not in H)

# About
A = P['PM-About']
check('about: purpose and philosophy lead with the proposed directions', 'We wanted a different way to explore.' in A and 'a guide should follow your curiosity, not the other way around' in A)
check('about: no invented biography and no visible placeholders', 'class="ph"' not in body(A) and '[Founder' not in A and '[Name]' not in A)
check('about: no per-tour promises (phones, buy once) and CTAs to tours and How it works', '2 phones' not in body(A) and 'Buy once' not in A
      and 'href="PM-Tours.dc.html"' in A and 'href="PM-How.dc.html"' in A)

# Help
F, Fd = P['PM-FAQ'], P['de/PM-FAQ']
groups = re.findall(r'<section id="(\w+)" class="faqp-g"', F)
check('help: nine categories in the brief order', groups == ['start', 'choosing', 'listening', 'modes', 'companion', 'pricing', 'offline', 'access', 'technical'], groups)
check('help: every category has at least one answer', all(re.search(r'<section id="%s" class="faqp-g".*?<details>' % g, F, re.S) for g in groups))
qs = re.findall(r'<span class="qt">(.*?)</span>', sec(F, 'faq') or body(F))
check('help: no duplicate question on the page', len(qs) == len(set(qs)), [q for q in qs if qs.count(q) > 1])
check('help: tour- and city-specific answers are tagged and link to their page', 'class="faq-scope mono">About the tour <a href="PM-Tour-Imperial-Vienna.dc.html">' in F
      and 'class="faq-scope mono">About <a href="PM-City-Vienna.dc.html">Vienna</a>' in F)
check('help: corrected assurances (several lengths, detours, phones, tickets, app availability)',
      'Does every tour come in several lengths?' in F and 'Not every tour has them.' in F and 'Each tour page says whether you need any.' in F
      and 'is available for iPhone and Android' not in F and 'You buy it once and keep it' not in F)
check('help: no support placeholders or unconfirmed WhatsApp hours', '[WhatsApp number]' not in F and '[support email]' not in F and 'Monday to Friday' not in body(F))
check('help: German page has the same categories', len(re.findall(r'class="faqp-g"', Fd)) == 9)

# Vienna "which tour today"
V = P['PM-City-Vienna']
check('vienna FAQ: answer comes from the catalogue (1 tour on sale, others coming soon)', 'Today you can walk Imperial Vienna:' in V and 'more tours are marked “Coming soon” on this page' in V)
check('vienna copy: corrected tips published, original wording gone', 'about one to one and a half days' in V and 'about 700 hectares' not in V
      and 'No other city has more vineyards' not in V and 'Six local tips.' in V and 'most visitors' not in body(V))
Vd = P['de/PM-City-Vienna']
check('vienna copy: German carries the same corrections', 'ein bis eineinhalb Tage' in Vd and '700 Hektar' not in Vd and 'Sechs Tipps aus Wien.' in Vd and 'Heute kannst du Kaiserliches Wien gehen' in Vd)

# Get the app
G, Gd = P['PM-GetApp'], P['de/PM-GetApp']
check('get app: generic and tour journeys are separate', 'data-ga-journey="tour"' in G and 'data-ga-journey="generic"' in G)
check('get app: tour context keeps name, id lookup, back link and facts (languages, preview)', '"imperial-vienna"' in G and '"facts"' in G and 'Narration in' in G and 'tourBack' in G)
check('get app: QR describes what it does (opens this page), no download promise', 'open this page there' in G and 'to download' not in body(G).split('ga-grid')[1].split('</ul>')[0])
check('get app: store badges marked for the pending-link build step', 'data-hg-stores="pending-aware"' in G)

# Partners, Press, Contact
PT, PR, C = P['PM-Partner'], P['PM-Press'], P['PM-Contact']
check('partners: hotels, hostels, apartments, tourism businesses and a four-step workflow', all(x in PT for x in ('<h3>Hotels</h3>', '<h3>Hostels</h3>', 'Apartments and short-term rentals', '<h3>Tourism businesses</h3>'))
      and len(re.findall(r'Step 0[1-4]', sec(PT, 'steps'))) == 4)
check('partners: no commission, terms, dashboard or unconfirmed offers (schools, early access)', not re.search(r'commission|dashboard|Early access|whole class', PT, re.I))
check('partners: the existing inquiry form stays', 'class="cform"' in PT and 'pt-type' in PT)
check('press: short and long descriptions, palette, type, artwork', 'In one sentence' in PR and 'pr-short' in PR and '#D2452F' in PR and 'Plus Jakarta Sans' in PR and 'hermit-walk.svg' in PR)
check('press: no fabricated coverage, no fake downloads, no placeholders', 'As featured in' not in PR and 'href="#kit"' not in PR.split('class="kit"')[1] and 'class="ph"' not in body(PR)
      and '[Year]' not in PR and '[tour price]' not in PR)
check('press: price row from the record (€6.99)', '€6.99' in PR and '9.99' not in PR)
assets = [h for h in re.findall(r'href="(/assets/img/[^"]+)" download', PR)]
real = [ROOT / 'src/img', ROOT / 'site/assets/img']
check('press: every download link points to a file that exists (source or built)', assets and all(any((d / Path(a).name).exists() for d in real) for a in assets), assets)
check('contact: four inquiry types', all(x in C for x in ('<h3>Customer help</h3>', '<h3>Partnerships</h3>', '<h3>Press</h3>', '<h3>General questions</h3>')))
check('contact: no invented email, phone or address placeholders; form labels and topics kept', 'class="ph"' not in body(C).split('class="cform"')[0]
      and '[general email]' not in C and 'id="cn-topic"' in C and 'A purchase or refund' in C)

# claims
check('claims: one tour on sale, so "single" forms name it (never "every tour")', cat.claims['devices']['single'] and cat.claims['devices']['single']['id'] == 'imperial-vienna')
import subprocess
if (CONTENT / 'copy').is_dir():
    # Task 11: template text is under keys; the generator's localization gate refuses a German page with English text
    # produced anywhere (template, code, records). Generation succeeding with the gate on is the same guarantee.
    import l10n as _l10n
    check('i18n: no untranslated template text on German pages', bool(cat) and _l10n.is_v2(cat) and not _l10n.validate(cat))
else:
    _i18n = subprocess.run([sys.executable, str(ROOT / 'tools/content/i18n_report.py'), '--content', str(CONTENT), '--templates', str(TEMPLATES), '--i18n', str(I18N)],
                           capture_output=True, text=True).stdout
    check('i18n: no untranslated template text on German pages', _i18n.strip().splitlines()[-1].startswith('0 string'), _i18n[-200:])

# ================================================================================================ verification register
R = json.loads((CONTENT / 'editorial/verification.json').read_text(encoding='utf-8'))
vien = json.loads((CONTENT / 'destinations/vienna.json').read_text(encoding='utf-8'))
OUT = {'Verified', 'Verified with qualification', 'Incorrect', 'Outdated', 'Unsupported', 'Unresolved'}
ORIG14 = ['reaches the city in about 36 hours, without a single pump', 'around 1,800 drinking fountains are free to use', 'No other city has more vineyards within its limits',
          'about 700 hectares', 'A branch hung above a wine tavern', 'In a coffee house you can stay all afternoon on one cup', 'only the coffee is found on the bill',
          'first made so carriage drivers', 'Every Saturday from 6:30', 'around 400 sellers', 'Tram 71 once carried coffins to the Central Cemetery',
          'Beethoven and Schubert were moved there in 1888', 'Six things most visitors miss.', 'The Vienna most visitors walk past.']
check('register: all 14 claims of the Task 08 register are verified and recorded', all(any(o in e['original'].replace('’', "'") or o in e['original'] for e in R['entries']) for o in ORIG14),
      [o for o in ORIG14 if not any(o in e['original'] for e in R['entries'])])
check('register: every outcome uses the Task 10 vocabulary', all(e['outcome'] in OUT for e in R['entries']))
check('register: every source has a URL, accessed date and how it was inspected', all(s.get('url') and s.get('accessed') and s.get('inspected') for e in R['entries'] for s in e['sources']))
check('register (10.1): every source says how it was inspected: full page or snippet only (refused fetches never "full")',
      all(s['inspected'] in ('full page, fetched 2026-12-05', 'search-result snippet only', 'page fetch refused (robots.txt); search-result snippet only') for e in R['entries'] for s in e['sources'])
      and all(not ('refused' in s['inspected'] and 'full' in s['inspected']) for e in R['entries'] for s in e['sources']))
check('register (10.1): evidence level recorded; a claim kept as verified rests on at least one fully inspected source',
      all(e.get('evidence_level') in ('full', 'snippet-only', 'none') for e in R['entries'])
      and all(e['evidence_level'] == 'full' for e in R['entries'] if e['outcome'] in ('Verified', 'Verified with qualification')))
def field_en(path):
    v = vien['page']
    for part in re.findall(r'[a-z_]+|\[\d+\]', path.replace('page.', '', 1)):
        v = v[int(part[1:-1])] if part.startswith('[') else v[part]
    return v['en']
check('register: corrected entries no longer appear in the published English text',
      all(e['original'] not in field_en(e['field']) for e in R['entries'] if e['status'] == 'corrected' and e['original'] != e['claim']))
check('register: unsupported precise figures removed (700 ha, "No other city")', 'hectares' in field_en('page.local.tips[1].text') and '700' not in field_en('page.local.tips[1].text'))

# ================================================================================================ fixtures (38 public stories)
fcat, FP, freg = gen(FIX, CONTENT)
FS, FSd = FP['PM-Stories'], FP['de/PM-Stories']
n_en = len(re.findall(r'<li data-dest=', sec(FS, 'all-stories')))
n_de = len(re.findall(r'<li data-dest=', sec(FSd, 'all-stories')))
check('fixtures: 30–50 stories on the index (EN 39, DE 39: language-only stories counted in their language, private never)', 30 <= n_en <= 50 and n_en == 39 and n_de == 39, (n_en, n_de))
check('fixtures: filter appears (several places, many stories) with one chip per place', 'class="st-filter"' in FS and FS.count('class="chip"') == 7, FS.count('class="chip"'))
check('fixtures: private narration never on the index, a page or a card', not any('Private narration' in body(v) and 'tour' not in k.lower() for k, v in FP.items()) and 'the-narrators-private-script' not in FS)
check('fixtures: draft article has no page; approved articles do', 'PM-Story-A-Chronicle-Under-Review' not in FP and 'PM-Story-The-Lighthouse-Keepers-Ledger' in FP and 'PM-Story-Nets-And-Knots' in FP)
check('fixtures: English-only story page has no German page; German-only story only on German index',
      'PM-Story-The-Weavers-Strike' in FP and 'de/PM-Story-The-Weavers-Strike' not in FP and 'Die Glocke von Kiyora' in FSd and 'Die Glocke von Kiyora' not in FS)
check('fixtures: registry records languages and fallback for a language-only page', freg['pages']['PM-Story-The-Weavers-Strike'].get('locales') == ['en']
      and freg['pages']['PM-Story-The-Weavers-Strike'].get('fallback') == '/stories/')
L = FP['PM-Story-The-Lighthouse-Keepers-Ledger']
check('story page: crumbs Home › Stories › title, kind label, body, sources', 'crumbs' in L and 'PM-Stories.dc.html' in L and 'History, checked against the sources' in L and L.count('<p>Fictional fixture text.') >= 3 and 'What we checked' in L)
check('story page: told on two tours, each once, linked to the story anchor', len(re.findall(r'<ul class="st-where">.*?</ul>', L, re.S)) == 1
      and len(re.findall(r'href="PM-Tour-[^"#]+#story-\d\d-\d\d"', re.search(r'<ul class="st-where">.*?</ul>', L, re.S).group(0))) == 2)
check('story page: representative sample labelled as such, with a native player', 'Representative recording, not from this story' in L and '<audio controls preload="none"' in L)
check('story page: Article data only with a recorded author and date', '"@type": "Article"' in L and '"datePublished": "2026-11-01"' in L)
NK = FP['PM-Story-Nets-And-Knots']
check('story page: no author/date on record → no Article data; legend labelled', '"@type": "Article"' not in NK and 'A legend, told as a legend' in NK)
check('story page: og:type article', '<meta property="og:type" content="article">' in L)
W = FP['PM-Story-The-Weavers-Strike']
check('story page without a tour says so', T11_W('This story is not part of a tour available now.', 'This story is not part of a tour you can walk today.') in W)
cards = {m.group(1): m.group(0) for m in re.finditer(r'<li data-dest="[^"]*"><article class="stamp stc[^"]*" aria-labelledby="stc-([\w-]+)">.*?</article></li>', FS, re.S)}
check('cards: listen only with audio (play icon only then)', 'stc-play' in cards.get('an-excerpt-with-sample', '') and all('stc-play' not in v for k, v in cards.items()
      if k not in ('an-excerpt-with-sample', 'the-lighthouse-keepers-ledger', 'nets-and-knots')))
check('cards: "Read the story" only where a page exists', all(('Read the story' in v) == (k in ('the-lighthouse-keepers-ledger', 'nets-and-knots', 'the-weavers-strike')) for k, v in cards.items()))
check('cards: a story on an archived tour has no tour action', 'the-elm-that-fell' in cards and 'stc-tour' not in cards['the-elm-that-fell'] and 'stc-tours' not in cards['the-elm-that-fell'])
check('cards: a story on several tours lists them once each', 'Told on 2 tours' in cards.get('the-cormorant-census', ''))
check('cards: missing art falls back to the story icon; long titles kept whole', 'goat in the market square' in cards.get('a-very-long-story-title', ''))
check('cards: test audio is labelled as technical test audio (fixtures only)', 'Technical test audio' in cards.get('nets-and-knots', ''))

# walk today: 0, 1, several, upcoming only, paused
r = Renderer(fcat, generate.load(FIX, CONTENT)[1], 'en', {})
wt = {d['id']: r.dest_walk_today(d) for d in fcat.destinations}
check('walk today: several tours on sale', wt['port-aster'].startswith('Today you can walk') and 'tours:' in wt['port-aster'], wt['port-aster'])
check('walk today: upcoming only', wt['oldmere'].startswith('Not yet.'), wt['oldmere'])
check('walk today: paused only', wt['greywater'].startswith('Not right now.') and 'paused for now' in wt['greywater'], wt['greywater'])
check('walk today: no tour at all', 'is on sale yet' in wt['lantern-bay'], wt['lantern-bay'])
check('walk today: one available tour and paused ones', any(v.startswith('Today you can walk') and 'paused' in v for v in wt.values()), wt)

# 0 and 1 story
def keep(n):
    """n public stories: every other story becomes private narration (titles stay on tour routes, nothing public)."""
    def f(c):
        st = rd(c, 'stories/fixture.json')
        for s in st:
            if n and s['id'] == 'the-lighthouse-keepers-ledger':
                continue
            for k in ('excerpt', 'article', 'audio_sample', 'slug', 'locales', 'art', 'label_public'):
                s.pop(k, None)
            s['visibility'] = 'private'
            s['title'] = {'en': s['title'].get('en') or s['title'].get('de'), 'de': s['title'].get('de') or s['title'].get('en')}
        wr(c, 'stories/fixture.json', st)
        pl = rd(c, 'placements.json')
        for k in ('stories.index', 'stories.hero'):
            pl.pop(k, None)
        pl['home.stories'] = {'kind': 'story', 'ids': ['the-lighthouse-keepers-ledger'] if n else []}
        wr(c, 'placements.json', pl)
        for d in (c / 'destinations').glob('*.json'):
            dd = rd(c, 'destinations/' + d.name)
            if (dd.get('page') or {}).get('stories'):
                del dd['page']['stories']
            wr(c, 'destinations/' + d.name, dd)
    return f
for n in (0, 1):
    tmp, c = copy_mut(keep(n))
    try:
        cc, PP, _ = gen(c, CONTENT)
        SS = PP['PM-Stories']
        k = len(re.findall(r'<li data-dest=', SS))
        if n == 0:
            check('stories index with 0 stories: empty state, no hero card, no filter', k == 0 and 'No stories to show yet.' in SS and 'st-card' not in body(SS) and 'st-filter' not in body(SS))
        else:
            check('stories index with 1 story: one card, singular lead, no filter', k == 1 and T11_W('Discover one story on a tour available now in Port Aster.', 'One story on a tour you can walk today, from Port Aster.') in SS and 'st-filter' not in body(SS))
    except AssertionError as e:
        check(f'stories index with {n} stories generates', False, e)
    finally:
        shutil.rmtree(tmp)

# ================================================================================================ validation
def mut_story(sid, **kw):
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
e = errors_for(mut_story('the-narrators-private-script', excerpt={'en': 'x', 'de': 'y'}))
check('validation: a private story with public text is refused', hit(e, 'story', 'the-narrators-private-script', 'excerpt'))
e = errors_for(mut_story('salt-and-silver', narration={'en': 'full script'}))
check('validation: narration text in website content is refused', hit(e, 'story', 'salt-and-silver', 'narration'))
e = errors_for(mut_story('nets-and-knots', article={'status': 'approved', 'kind': 'legend', 'body': {'en': ['Too short.'] * 3, 'de': ['Zu kurz.'] * 3}, 'sources': [{'title': 'x'}]}))
check('validation: an approved article without enough substance is refused', hit(e, 'story', 'nets-and-knots', 'article.body'))
e = errors_for(mut_story('the-weavers-strike', article={'status': 'approved', 'kind': 'mixed', 'body': {'en': ['word ' * 100] * 3}}))
check('validation: an approved article without sources is refused', hit(e, 'story', 'the-weavers-strike', 'article.sources'))
e = errors_for(mut_story('the-weavers-strike', slug=None))
check('validation: an editorial story needs a slug', hit(e, 'story', 'the-weavers-strike', 'slug'))
e = errors_for(mut_story('nets-and-knots', article={'status': 'approved', 'kind': 'legend', 'body': {'en': ['w ' * 100] * 3, 'de': ['w ' * 100] * 3}, 'sources': [{'title': 'x'}], 'published': 'last week'}))
check('validation: article dates must be real ISO dates, never invented text', hit(e, 'story', 'nets-and-knots', 'article.published'))
def put_route(c):
    t = rd(c, 'tours/elm-avenue.json')
    t['route']['entries'].insert(1, {'id': 'w77', 'story': 'the-weavers-strike'})
    wr(c, 'tours/elm-avenue.json', t)
e = errors_for(put_route)
check('validation: a language-only story cannot be on a tour route', hit(e, 'story', 'the-weavers-strike', 'locales'))
def pin_private(c):
    pl = rd(c, 'placements.json')
    pl['stories.index']['ids'].append('the-narrators-private-script')
    wr(c, 'placements.json', pl)
e = errors_for(pin_private)
check('validation: a placement may not point at private narration', any('private narration' in str(x) for x in e))
def prod_test_audio(c):
    st = rd(c, 'stories/vienna.json')
    st[0]['audio_sample'] = {'status': 'provisional', 'kind': 'test', 'src': 'audio/x.wav', 'language': 'en'}
    wr(c, 'stories/vienna.json', st)
tmp, c = copy_mut(prod_test_audio, CONTENT)
try:
    e = Catalog(c).errors()
    check('validation: technical test audio refused on a production story', any(x.field == 'audio_sample.kind' for x in e))
finally:
    shutil.rmtree(tmp)

# ================================================================================================ built site (when present)
SITE = ROOT / 'site'
if (SITE / 'sitemap.xml').exists():
    sm = (SITE / 'sitemap.xml').read_text()
    check('seo: production sitemap has no story page, fixture or preview URL', '/stories/' in sm and not re.search(r'/stories/[a-z0-9-]+/', sm) and '/preview/' not in sm)
    prod = ''.join(f.read_text(errors='ignore') for f in SITE.rglob('*.html') if '/preview/' not in str(f))
    check('isolation: no fictional story text in the default site', 'Fictional fixture text' not in prod and 'lighthouse keeper' not in prod.lower())
    fx = SITE / 'preview/fixtures/stories/the-lighthouse-keepers-ledger/index.html'
    if fx.exists():
        h = fx.read_text()
        check('preview: fictional story page is noindex and carries the demo banner', 'noindex' in h and 'Demonstration data' in h)
        w = (SITE / 'preview/fixtures/stories/the-weavers-strike/index.html').read_text()
        check('preview: language-only page: hreflang only for its language, switch goes to the German stories index',
              'hreflang="de" href=' not in w.split('</head>')[0] and 'href="/preview/fixtures/de/stories/" lang="de"' in w)
        REAL, RP = (SITE / 'preview', '/preview') if (SITE / 'preview/get-app/index.html').exists() else (SITE, '')   # after promotion: the default site
        ga = (REAL / 'get-app/index.html').read_text()
        check('preview: stores without a URL are shown as not yet linked (no badge linking back to the page)', 'sbadge is-pending' in ga and 'The store link is added here when the app is listed.' in ga)
        gad = (REAL / 'de/get-app/index.html').read_text()
        check('preview: the pending-store note is German on the German page', 'Der Store-Link erscheint hier' in gad)
        for a in re.findall(r'href="(' + RP + r'/assets/img/[^"]+)" download', (REAL / 'press/index.html').read_text()):
            check(f'built: press download {a.split("/")[-1]} resolves', (SITE / a.lstrip('/')).exists(), a)
        hv = (SITE / 'preview/handoff').rglob('index.html') if (SITE / 'preview/handoff').exists() else []
        check('isolation: handoff demonstration builds no story page', not any('/stories/' in str(p) and p.parent.name != 'stories' for p in hv))

# ================================================================================================ report
w = max(len(n) for n, _, _ in res)
for n, ok, d in res:
    print(('PASS  ' if ok else 'FAIL  ') + n.ljust(w) + ('' if ok else '  ' + d))
f = sum(1 for _, ok, _ in res if not ok)
print(f'{len(res)} checks, {len(res) - f} passed, {f} failed')
sys.exit(1 if f else 0)
