"""Task 10 §13: corrected Vienna tips (next/content/destinations/vienna.json) and the extended verification register."""
import json
from pathlib import Path
ROOT = Path('/home/claude/hermitguide-website/next/content')
ACC = '2026-12-05'
V = json.loads((ROOT / 'destinations/vienna.json').read_text(encoding='utf-8'))
tips = V['page']['local']['tips']
T = {
 0: ({'en': 'Vienna’s tap water is Alpine spring water. It runs to the city downhill all the way, without a single pump, and takes about one to one and a half days to arrive. Around 1,800 public drinking fountains are free to use; some are turned off in winter.',
      'de': 'Wiens Leitungswasser ist Quellwasser aus den Alpen. Es fließt im natürlichen Gefälle, ohne eine einzige Pumpe, in die Stadt und ist rund ein bis eineinhalb Tage unterwegs. Rund 1.800 öffentliche Trinkbrunnen sind gratis; einige sind im Winter abgestellt.'}, None),
 1: ({'en': 'Unusually for a big city, Vienna grows wine inside its own limits, on several hundred hectares of vineyards. A bundle of pine branches over a wine tavern’s door, often with a sign saying “Ausg’steckt”, means it is open.',
      'de': 'Ungewöhnlich für eine Großstadt: Wien baut innerhalb der Stadtgrenzen Wein an, auf mehreren hundert Hektar. Hängt ein Föhrenbuschen über der Tür eines Heurigen, oft mit dem Schild „Ausg’steckt“, hat er geöffnet.'}, None),
 2: ({'en': 'In a traditional coffee house you are welcome to linger over one cup, and a glass of water usually comes with it. Austria’s UNESCO inventory describes it as a place where time and space are consumed, “but only the coffee is listed on the bill”.',
      'de': 'Im klassischen Kaffeehaus darfst du lange bei einer Tasse sitzen, und meist kommt ein Glas Wasser dazu. Das österreichische UNESCO-Verzeichnis beschreibt es als Ort, an dem Zeit und Raum konsumiert werden, „aber nur der Kaffee auf der Rechnung steht“.'},
     {'en': 'Take your time', 'de': 'Lass dir Zeit'}),
 3: ({'en': 'A mokka under a cap of whipped cream. The usual story says it was made for carriage drivers, whose coffee had to stay warm on the coach box.',
      'de': 'Ein Mokka unter einer Haube aus Schlagobers. Der Überlieferung nach war er für Kutscher gedacht, deren Kaffee auf dem Kutschbock warm bleiben sollte.'}, None),
 5: ({'en': 'From 1918, tram 71 also carried coffins to the Central Cemetery for some years, which is why older Viennese may say someone who has died “has taken the 71”. Beethoven and Schubert were reburied there in 1888.',
      'de': 'Ab 1918 brachte die Straßenbahnlinie 71 einige Jahre lang auch Särge zum Zentralfriedhof. Deshalb sagen ältere Wiener über jemanden, der gestorben ist, mitunter: „Er hat den 71er genommen.“ Beethoven und Schubert wurden 1888 dorthin umgebettet.'}, None),
}
ORIG = {i: tips[i]['text']['en'] for i in range(6)}
for i, (text, title) in T.items():
    tips[i]['text'] = text
    if title:
        tips[i]['title'] = title
V['page']['local']['heading'] = {'en': 'Six local tips.', 'de': 'Sechs Tipps aus Wien.'}
V['page']['stories_heading'] = {'en': 'The Vienna you might walk past.', 'de': 'Das Wien, an dem du vielleicht vorbeigehst.'}
(ROOT / 'destinations/vienna.json').write_text(json.dumps(V, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

FULL = 'full page, fetched 2026-12-05'
SNIP = 'search-result snippet only'
REF = 'page fetch refused (robots.txt); search-result snippet only'

def src(title, url, publisher, published, evidence, inspected=FULL):
    return {'title': title, 'url': url, 'publisher': publisher, 'published': published, 'accessed': ACC, 'inspected': inspected, 'evidence': evidence}

WW = src('[wien.gv.at page on the route of the water]', 'https://www.wien.gv.at/wienwasser/versorgung/weg/', 'Stadt Wien – Wiener Wasser (MA 31)', None,
         'Water from the springs reaches Vienna “im freien Gefälle ohne eine einzige Pumpe”.', REF)
KQ = src('[wien.gv.at page on the Kläfferquelle]', 'https://www.wien.gv.at/wienwasser/versorgung/klaefferquelle/', 'Stadt Wien – Wiener Wasser (MA 31)', None,
         'Water of the II. Wiener Hochquellenleitung needs about 36 hours to Vienna.', REF)
VID = src('[wien.gv.at video on the spring-water pipelines]', 'https://www.wien.gv.at/video/116520', 'Stadt Wien', None,
          'The I. Hochquellenleitung takes about 24 hours, the II. about 36 hours.', REF)
WINFO_W = src('Wiener Wasser: Quellwasser aus den Alpen', 'https://www.wien.info/de/lebenswertes-wien/wasser-in-wien/wiener-wasser-434182', 'WienTourismus', None,
              '“Das Wasser kann alleine durch das Gefälle ohne eine einzige Pumpe bis nach Wien fließen”; 24 hours via the I. line, “bis zu 36 Stunden” via the second.')
VS = src('[wien.gv.at page on the water supply]', 'https://www.wien.gv.at/wienwasser/versorgung/', 'Stadt Wien – Wiener Wasser (MA 31)', None,
         '“Rund 1.800 Trinkbrunnen sowie 55 Monumental- und Denkmalbrunnen”.', REF)
ORF = src('EU-Spitzenfeld: Wien hat 1.800 Trinkbrunnen', 'https://wien.orf.at/stories/3349606/', 'ORF Wien', '2026-04-12',
          '“In Wien gibt es mittlerweile 1.800 öffentliche Trinkbrunnen” (75 of them mobile).')
WP = src('[wien.gv.at page on the fountains’ winter break]', 'https://www.wien.gv.at/umwelt/brunnen-winterpause', 'Stadt Wien', None,
         'Many public fountains are switched off over the winter.', REF)
WEIN = src('Wiener Wein', 'https://www.wien.gv.at/freizeit/essen/wein/', 'Stadt Wien', None,
           'Vienna has, “für Großstädte sonst eher ungewöhnlich”, significant viticulture; the page gives 700 hectares.', REF)
WINFO = src('Wiener Stadtlandwirtschaft', 'https://www.wien.info/de/lebenswertes-wien/nachhaltiges-wien/stadtlandwirtschaft-425384', 'WienTourismus', None,
            '“Rund 600 Hektar werden bewirtschaftet, durch 166 Weinbaubetriebe.”')
LKO = src('Weinbau in Wien', 'https://austria-forum.org/af/AustriaWiki/Weinbau_in_Wien', 'Austria-Forum', None, 'Vineyard area given as 588 hectares; no data year (page revised 15.04.2025).')
AT = src('Bürgermeister-Weinlese am Schwarzenbergplatz', 'https://wien.lko.at/bürgermeister-weinlese-am-schwarzenbergplatz-stolz-auf-unseren-weinbau+2400+4089043', 'Landwirtschaftskammer Wien', None,
         'Quotes the claim that Vienna holds the only wine region lying entirely within a metropolis: a promotional statement, not a comparison of vineyard areas.', SNIP)
ORF2 = src('Weinlese in kleinstem Weingarten der Stadt', 'https://wien.orf.at/stories/3175957/', 'ORF Wien', '2022-09-30', '“Insgesamt werden in Wien mehr als 650 Hektar Rebfläche bewirtschaftet.”')
HEUR = src('[wien.info page on Viennese wine and Heurige]', 'https://www.wien.info/de/essen-trinken/wiener-wein-heurige/beschreibung-341182', 'WienTourismus', None,
           'A real Heuriger is recognised by the “Föhrenbuschen”; a board with “Ausg’steckt” also shows when it is open.')
HEUR2 = src('[wien.gv.at English page on wine taverns]', 'https://www.wien.gv.at/en/leisure/wine-tavern', 'Stadt Wien', None,
            'Explains the Heuriger tradition and how open taverns are marked.', REF)
KH = src('Das Wiener Kaffeehaus (press article)', 'https://b2b.wien.info/resource/blob/321960/b607e8b4ec04693ee9e0e73646eab06d/artikel-db-kaffeehaus-de-de-data.docx', 'WienTourismus', None,
         'The small glass of water served free with the coffee is a tradition of the classic coffee house. Describes custom, not a rule for every café.', SNIP)
KH2 = src('[wien.info: fun facts about the Viennese coffee house] (glass of water)', 'https://www.wien.info/de/essen-trinken/cafes/wiener-kaffeehaus-fun-facts-433154', 'WienTourismus', None,
          'The glass of water with the coffee is a coffee-house custom (originally for the spoon; later to show clean spring water).')
UNESCO = src('Viennese coffee house culture', 'https://www.unesco.at/en/culture/intangible-cultural-heritage/inventory/element/article/viennese-coffee-house-culture',
             'Österreichische UNESCO-Kommission', '2011 (inscription in the national inventory)',
             'Describes the coffee house as a place “in which time and space are consumed, but only the coffee is listed on the bill”; inscribed 2011.')
EINS = src('[wien.info: fun facts about the Viennese coffee house]', 'https://www.wien.info/de/essen-trinken/cafes/wiener-kaffeehaus-fun-facts-433154', 'WienTourismus', None,
           'Says the name goes back to a one-horse carriage and that the coachman’s coffee was meant to stay warm on the coach box: told as the origin story, without historical sources.')
FLOH = src('Flohmarkt beim Naschmarkt', 'https://www.wien.gv.at/freizeit/einkaufen/maerkte/flohmarkt/', 'Stadt Wien', '2026-06-30 (last update shown on the page)',
           'Saturday 6.30 to 15.00 at most, with holiday exceptions; “Rund 400 Privatpersonen sowie professionelle Händler*innen”.', REF)
FLOH2 = src('Flohmarkt beim Naschmarkt', 'https://www.wien.info/de/sehen-erleben/shopping/antik-maerkte-339122', 'WienTourismus', None,
            '“Jeden Samstag bieten hier von 6.30 bis 14 Uhr etwa 400 Verkäufer:innen ihre Waren an.”')
GEH = src('Geh-Café Zentralfriedhof (map)', 'https://www.wienzufuss.at/wp-content/uploads/sites/3/2025/11/251030_Geh-Cafe_Zentralfriedhof_Karte.pdf',
          'Mobilitätsagentur Wien (wienzufuss.at)', '2025-10-30',
          '“Ab 1918 fuhr die Straßenbahnlinie 71 als Transportlinie, die sogenannte „Leichenbim“”; mentions what “den 71er zu nehmen” means without explaining it.')
STD = src('Die letzte Fahrt (photo story on the Bestattungsmuseum)', 'https://www.derstandard.at/story/3188235/schene-leichen-ein-gang-durchs-bestattungsmuseum', 'Der Standard', None,
          '“Zwischen 1918 und 1928 gab es ein besonderes Service: die Leichen-Tramway.” (article body not retrievable on fetch)', SNIP)
SPOT = src('Central Cemetery Vienna', 'https://www.spottedbylocals.com/vienna/central-cemetery', 'Spotted by Locals', None,
           '“‘er hat den 71er genommen’ (he’s taken the 71) is the same as saying ‘he’s passed away’”, as used by older Viennese.')
FALTER = src('Das Ende ist nah', 'https://www.falter.at/zeitung/20251021/das-ende-ist-nah', 'Falter', '2025-10-21',
             'The saying was used “noch eine Zeitlang”, i.e. it is not presented as current everyday usage.', 'page fetch refused (robots.txt); search-result snippet only')
GWB = src('Ludwig van Beethoven', 'https://www.geschichtewiki.wien.gv.at/Ludwig_van_Beethoven', 'Wien Geschichte Wiki (Stadt Wien)', None,
          '“1888 überführte man seine Gebeine in ein Ehrengrab auf den Zentralfriedhof.” (Gruppe 32A, Nr. 29)')
GWS = src('Franz Schubert', 'https://www.geschichtewiki.wien.gv.at/Franz_Schubert', 'Wien Geschichte Wiki (Stadt Wien)', None,
          '“Nach der Auflassung des Währinger Ortsfriedhofes im September 1888 wurde Schubert in ein Ehrengrab auf den Zentralfriedhof überführt.”')
BH = src('Beethovens Grabstätte auf dem Wiener Zentralfriedhof (photograph, B 709)', 'https://www.beethoven.de/en/media/view/6703741243752448/scan/0',
         'Beethoven-Haus Bonn', None, 'Shows the honorary grave erected in 1888 at the Zentralfriedhof.', SNIP)
F = 'page.local.tips[{}].text'
E = [
 # (field, current claim, original claim, kind, outcome, status, sources, corrected note, review)
 (F.format(0), 'without a single pump', 'reaches the city in about 36 hours, without a single pump', 'figure', 'Verified with qualification', 'corrected', [WINFO_W, WW, KQ, VID],
  'About 36 hours is the II. Hochquellenleitung; the I. takes about 24 hours. Rewritten as “about one to one and a half days”.'),
 (F.format(0), 'takes about one to one and a half days to arrive', 'reaches the city in about 36 hours, without a single pump', 'figure', 'Verified with qualification', 'corrected', [WINFO_W, KQ, VID],
  'Range covers both spring-water pipelines.'),
 (F.format(0), 'Around 1,800 public drinking fountains are free to use; some are turned off in winter', 'around 1,800 drinking fountains are free to use', 'figure', 'Verified with qualification', 'corrected', [VS, ORF, WP],
  'Figure from ORF (April 2026, full page) and the city (snippet); it changes over time. The winter note rests on a city page seen as a snippet only, so it says “some”. Recheck yearly.'),
 (F.format(1), 'Unusually for a big city, Vienna grows wine inside its own limits', 'No other city has more vineyards within its limits', 'superlative', 'Unsupported', 'corrected', [WINFO, WEIN, AT],
  'No independent comparison of cities found; the official sources say “unusual for a big city”. Superlative removed.'),
 (F.format(1), 'on several hundred hectares of vineyards', 'about 700 hectares', 'figure', 'Outdated', 'corrected', [WEIN, WINFO, LKO, ORF2],
  'Sources disagree (700 ha on wien.gv.at; about 600 ha in more recent tourism-board and chamber figures). Precise figure removed.'),
 (F.format(1), 'A bundle of pine branches over a wine tavern’s door, often with a sign saying “Ausg’steckt”, means it is open', 'A branch hung above a wine tavern’s door means it is open', 'custom', 'Verified with qualification', 'corrected', [HEUR, HEUR2],
  'The custom is a bundle of pine branches (Föhrenbuschen), usually with the “Ausg’steckt” sign, at a Heuriger or Buschenschank.'),
 (F.format(2), 'you are welcome to linger over one cup, and a glass of water usually comes with it', 'In a coffee house you can stay all afternoon on one cup. The water comes free.', 'custom', 'Unsupported', 'corrected', [KH2, KH],
  'Custom, not a rule for every café: “all afternoon” and the unconditional free water removed. Tip title changed from “One coffee, three hours”.'),
 (F.format(2), 'Austria’s UNESCO inventory describes it as a place where time and space are consumed, “but only the coffee is listed on the bill”', 'UNESCO calls it a place where “only the coffee is found on the bill”', 'quotation', 'Verified with qualification', 'corrected', [UNESCO],
  'Quotation corrected to the published English wording and attributed to the Austrian national inventory of intangible heritage (inscribed 2011), not to UNESCO as such.'),
 (F.format(3), 'The usual story says it was made for carriage drivers', 'first made so carriage drivers’ coffee stayed warm on the coach box', 'origin story', 'Unsupported', 'corrected', [EINS],
  'Only popular accounts found, no historical evidence: presented as the usual story, not as fact.'),
 (F.format(4), 'Every Saturday from 6:30', 'Every Saturday from 6:30', 'schedule', 'Verified', 'verified', [FLOH, FLOH2],
  'Opening hours can change: link editors to the Marktamt page and recheck before each season.'),
 (F.format(4), 'around 400 sellers', 'around 400 sellers', 'figure', 'Verified with qualification', 'verified', [FLOH2],
  'Tourist-board figure (“etwa 400”); the number varies week to week. Kept as “around”.'),
 (F.format(5), 'From 1918, tram 71 also carried coffins to the Central Cemetery for some years', 'Tram 71 once carried coffins to the Central Cemetery', 'history', 'Verified with qualification', 'corrected', [GEH, STD],
  'Corpse transport by tram from 1918 (Der Standard: 1918–1928). Dates added.'),
 (F.format(5), 'older Viennese may say someone who has died “has taken the 71”', 'so locals still say it of someone who has died', 'custom', 'Outdated', 'corrected', [SPOT, FALTER, GEH],
  'Sources describe the saying as older or historical usage, not as what locals “still” say.'),
 (F.format(5), 'Beethoven and Schubert were reburied there in 1888', 'Beethoven and Schubert were moved there in 1888', 'date', 'Verified', 'corrected', [GWB, GWS, BH],
  'Year verified for both (Schubert after the Währing cemetery closed in September 1888). Wording: “reburied”.'),
 ('page.local.heading', 'Six local tips.', 'Six things most visitors miss.', 'generalisation', 'Unsupported', 'corrected', [],
  'No data on what most visitors notice. Heading rewritten without the claim.'),
 ('page.stories_heading', 'The Vienna you might walk past.', 'The Vienna most visitors walk past.', 'generalisation', 'Unsupported', 'corrected', [],
  'No data on visitor behaviour. Heading rewritten without the claim.'),
]
reg_p = ROOT / 'editorial/verification.json'
reg = json.loads(reg_p.read_text(encoding='utf-8'))
reg['_doc'] = ('Editorial verification register (CONTENT.md “Editorial verification”). One entry per checked claim in destination copy. '
               'claim: the wording now published, verbatim in the English text of the field (tests check this); original: the wording that was checked; '
               'outcome: Verified | Verified with qualification | Incorrect | Outdated | Unsupported | Unresolved (Task 10 §13); '
               'evidence_level: full (at least one source fetched and read in full) | snippet-only (search-result snippets only: limited support, never a fully inspected source) | none; '
               'status: unverified | verified | corrected | suppressed (verified = published wording unchanged, corrected = rewritten). '
               'sources: what was consulted, with the date accessed and how it was inspected (a page that could not be opened is never reported as read). '
               'The German text carries the same correction. Listed in the content report (npm run content:report).')
reg['checked'] = ACC
def level(ss):
    if not ss:
        return 'none'
    return 'full' if any(x['inspected'] == FULL for x in ss) else 'snippet-only'
reg['entries'] = [{'evidence_level': level(ss), 'destination': 'vienna', 'record': 'destinations/vienna.json', 'field': f, 'claim': c, 'original': o, 'kind': k,
                   'outcome': out, 'status': st, 'sources': ss, 'review': note,
                   'source': next((x['url'] for x in ss if x['inspected'] == FULL), ss[0]['url']) if ss else None} for f, c, o, k, out, st, ss, note in E]
reg_p.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(len(E), 'entries')
