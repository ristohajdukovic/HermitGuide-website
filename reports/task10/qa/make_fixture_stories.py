"""Task 10 §18: fictional stories for the fixture dataset (fixtures/content). Never copied into the real catalogue.
Brings the fixture catalogue to 41 stories: editorial pages (with and without article data), drafts, a private story,
excerpt-only cards, locale-only stories, long titles, stories in several tours and in an archived tour, audio kinds."""
import json
from pathlib import Path
F = Path('/home/claude/hermitguide-website/fixtures/content')
S = json.loads((F / 'stories/fixture.json').read_text(encoding='utf-8'))
S = [s for s in S if not s.get('_task10')]          # idempotent: drop what this script added before
by = {s['id']: s for s in S}
FIC = 'Fictional fixture text. '
def body(lang, topic, n=4):
    if lang == 'en':
        return [f'{FIC}Paragraph {i} of a story about {topic}. It exists to test the story page: how paragraphs wrap, how long text '
                f'reads on a phone and how a page holds up when a story runs to several hundred words, as an approved article must. '
                f'None of it describes a real place, person or event, and none of it may be copied into the real catalogue.' for i in range(1, n + 1)]
    return [f'Fiktiver Testtext. Absatz {i} einer Geschichte über {topic}. Er prüft die Geschichtenseite: wie Absätze umbrechen, wie '
            f'langer Text auf dem Handy wirkt und wie eine Seite mit mehreren hundert Wörtern aussieht, wie sie ein freigegebener Artikel '
            f'braucht. Nichts davon beschreibt einen echten Ort, eine echte Person oder ein echtes Ereignis.' for i in range(1, n + 1)]
SRC = [{'title': 'Fictional source: Port Aster harbour ledger (fixture)', 'url': 'https://example.org/fixture-ledger'},
       {'title': 'Fictional source without a link (fixture)'}]
SMP = lambda kind: {'status': 'provisional', 'kind': kind, 'src': 'audio/long-shore-sample.wav', 'duration_seconds': 3, 'language': 'en',
                    'title': {'en': 'Fixture sample', 'de': 'Fixture-Hörprobe'},
                    'transcript': {'en': 'Fictional transcript of a fixture sample.', 'de': 'Fiktives Transkript einer Fixture-Hörprobe.'}}
# 1. editorial stories with pages
L = by['the-lighthouse-keepers-ledger']
L.update({'visibility': 'editorial', 'slug': 'the-lighthouse-keepers-ledger', 'audio_sample': SMP('representative'),
          'article': {'status': 'approved', 'kind': 'history', 'body': {'en': body('en', 'a lighthouse keeper'), 'de': body('de', 'einen Leuchtturmwärter', 6)},
                      'sources': SRC, 'author': 'Fixture Editor', 'published': '2026-11-01', 'reviewed': '2026-11-20'}})
N = by['nets-and-knots']
N.update({'visibility': 'editorial', 'slug': 'nets-and-knots', 'audio_sample': SMP('test'),
          'article': {'status': 'approved', 'kind': 'legend', 'body': {'en': body('en', 'net makers'), 'de': body('de', 'Netzmacher', 6)}, 'sources': SRC[1:]}})
for k in ('the-lighthouse-keepers-ledger', 'nets-and-knots'):
    by[k]['_task10_edit'] = 'Task 10: editorial article (fixture)'
NEW = []
def add(**kw):
    kw.setdefault('publication', 'published'); kw.setdefault('availability', 'available'); kw['_task10'] = True; kw['fixture'] = True
    NEW.append(kw)
add(id='the-weavers-strike', destination='vellenstadt', visibility='editorial', slug='the-weavers-strike', locales=['en'],
    title={'en': 'The weavers’ strike (English only)'}, excerpt={'en': 'Fictional: an English-only editorial story with no tour.'},
    article={'status': 'approved', 'kind': 'mixed', 'body': {'en': body('en', 'a strike')}, 'sources': SRC})
add(id='die-glocke-von-kiyora', destination='kiyora', locales=['de'], title={'de': 'Die Glocke von Kiyora (nur Deutsch)'},
    excerpt={'de': 'Fiktiv: eine Geschichte nur auf Deutsch, ohne Seite.'})
add(id='a-chronicle-under-review', destination='port-aster', visibility='editorial', slug='a-chronicle-under-review',
    title={'en': 'A chronicle under review', 'de': 'Eine Chronik in Prüfung'}, excerpt={'en': 'Fictional: a draft article, so no page yet.', 'de': 'Fiktiv: ein Artikelentwurf, daher noch keine Seite.'},
    article={'status': 'draft', 'kind': 'history'})
add(id='the-narrators-private-script', destination='port-aster', visibility='private',
    title={'en': 'Private narration (never on the website)', 'de': 'Private Erzählung (nie auf der Website)'})
add(id='the-elm-that-fell', destination='elmbridge', title={'en': 'The elm that fell', 'de': 'Die Ulme, die fiel'},
    excerpt={'en': 'Fictional: told only on an archived tour.', 'de': 'Fiktiv: nur auf einer archivierten Tour erzählt.'})
add(id='a-very-long-story-title', destination='saint-aubrelle',
    title={'en': 'The cartographer who drew every lane of Saint-Aubrelle twice because the first map was eaten by a goat in the market square',
           'de': 'Der Kartograf, der jede Gasse von Saint-Aubrelle zweimal zeichnete, weil eine Ziege auf dem Marktplatz die erste Karte gefressen hatte'}),
add(id='an-excerpt-with-sample', destination='kiyora', title={'en': 'Lanterns over the canal', 'de': 'Laternen über dem Kanal'},
    excerpt={'en': 'Fictional: an excerpt card with a listening sample and no page.', 'de': 'Fiktiv: eine Auszugskarte mit Hörprobe, ohne Seite.'},
    audio_sample=SMP('representative'), art='cards/prague.svg')
places = ['port-aster', 'kiyora', 'vellenstadt', 'saint-aubrelle', 'elmbridge', 'oldmere']
for i in range(1, 20):
    d = places[i % len(places)]
    add(id=f'fixture-story-{i:02d}', destination=d, title={'en': f'Fixture story {i:02d}', 'de': f'Fixture-Geschichte {i:02d}'},
        **({'availability': 'coming_soon'} if i % 7 == 0 else {}), **({'art': 'cards/vienna.svg'} if i % 5 == 0 else {}))
S = S + NEW
(F / 'stories/fixture.json').write_text(json.dumps(S, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
# routes: a story told on two tours, and one told only on an archived tour
def put(tour, story, wid, after='s01'):
    p = F / f'tours/{tour}.json'; t = json.loads(p.read_text(encoding='utf-8'))
    ents = t['route']['entries']
    if not any(e.get('story') == story for e in ents):
        i = next(n for n, e in enumerate(ents) if e.get('id') == after)
        ents.insert(i + 1, {'id': wid, 'story': story})
    p.write_text(json.dumps(t, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
put('aubrelle-markets', 'the-cormorant-census', 'w01')
put('cormorant-coast', 'the-cormorant-census', 'w10')
put('elmbridge-retired-walk', 'the-elm-that-fell', 'w01')
print(len(S), 'stories')
