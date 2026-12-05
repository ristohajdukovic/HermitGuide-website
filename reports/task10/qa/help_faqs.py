"""Task 10 §8/§14: Help categories (placements help.*), consolidated and corrected FAQ answers, data-driven Vienna FAQ."""
import json
from pathlib import Path
R = Path('/home/claude/hermitguide-website/next/content')
H = json.loads((R / 'faqs/help.json').read_text(encoding='utf-8'))
by = {q['id']: q for q in H}
def setqa(i, qen=None, qde=None, aen=None, ade=None, note=None):
    q = by[i]
    if qen: q['q'] = {'en': qen, 'de': qde}
    if aen: q['a'] = {'en': aen, 'de': ade}
    if note: q['_task10'] = note
setqa('does-it-work-on-iphone-and-android', aen='Hermit Guide is an app for iPhone and Android. The Get the app page shows where to download it.',
      ade='Hermit Guide ist eine App für iPhone und Android. Die Seite „App herunterladen“ zeigt, wo du sie bekommst.',
      note='Store availability is not confirmed on the website (no store URLs configured): no “available” assurance.')
setqa('do-i-need-to-book-a-time', aen='No. There are no time slots, no group and no meeting point: start whenever you are ready.',
      ade='Nein. Es gibt keine Zeitfenster, keine Gruppe und keinen Treffpunkt: Du startest, wann du bereit bist.',
      note='Consolidates “Do I have to join a group?” (same answer), which Help no longer lists.')
setqa('do-i-need-tickets-for-the-sights', aen='Each tour page says whether you need any. {tour:imperial-vienna.title} stays outside, so you need none; going in is up to you.',
      ade='Jede Tourseite sagt, ob du welche brauchst. {tour:imperial-vienna.title} bleibt im Freien, du brauchst also keine; hineingehen kannst du, wenn du magst.',
      note='“The walk stays outside” held for one tour only: now scoped to it.')
setqa('how-much-does-a-tour-cost', aen='Each tour page shows its price. {tour:imperial-vienna.title} costs {tour:imperial-vienna.price}, {tour:imperial-vienna.devices_included}.',
      ade='Jede Tourseite zeigt ihren Preis. {tour:imperial-vienna.title} kostet {tour:imperial-vienna.price}, {tour:imperial-vienna.devices_included}.',
      note='“You buy it once and keep it” removed: lasting access is not a confirmed commercial term.')
setqa('can-i-walk-at-my-own-pace', aen='Yes. Stop for a coffee, pause the story and carry on when you are ready. Where a tour offers several lengths, you also choose how much of it to walk; the tour page shows its options.',
      ade=by['can-i-walk-at-my-own-pace']['a']['de'])
NEW = [
 {'id': 'does-every-tour-have-several-lengths', 'scope': {'type': 'global'},
  'q': {'en': 'Does every tour come in several lengths?', 'de': 'Gibt es jede Tour in mehreren Längen?'},
  'a': {'en': 'No. Some tours offer a shorter and a longer version of the same route; others have one length. Each tour page shows its options.',
        'de': 'Nein. Manche Touren gibt es in einer kürzeren und einer längeren Fassung derselben Route, andere in einer Länge. Jede Tourseite zeigt ihre Möglichkeiten.'},
  '_task10': 'Corrects the assurance that every tour has Short, Balanced and Full (Task 10 §8).'},
 {'id': 'can-i-take-detours', 'scope': {'type': 'global'},
  'q': {'en': 'Can I take detours?', 'de': 'Kann ich Abstecher machen?'},
  'a': {'en': 'Where a tour has optional detours, its tour page lists them. Not every tour has them.',
        'de': 'Wo eine Tour optionale Abstecher hat, listet ihre Tourseite sie auf. Nicht jede Tour hat welche.'}},
 {'id': 'which-phone-settings-does-the-app-need', 'scope': {'type': 'global'},
  'q': {'en': 'Which phone settings does the app need?', 'de': 'Welche Einstellungen braucht die App?'},
  'a': {'en': 'Keep location on, so stories start where they should. Mobile data can be off for the stories of a downloaded tour; questions to the guide, where a tour offers them, need a connection.',
        'de': 'Lass die Standortfreigabe an, damit die Geschichten am richtigen Ort starten. Mobile Daten kannst du für die Geschichten einer heruntergeladenen Tour ausschalten; Fragen an den Guide brauchen eine Verbindung, wo eine Tour sie anbietet.'}},
]
for q in NEW:
    if q['id'] not in by:
        H.append(q); by[q['id']] = q
(R / 'faqs/help.json').write_text(json.dumps(H, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
V = json.loads((R / 'faqs/vienna.json').read_text(encoding='utf-8'))
for q in V:
    if q['id'] == 'whats-the-best-self-guided-walk-for-a-first-visit':
        q['a'] = {'en': '{destination:vienna.walk_today}', 'de': '{destination:vienna.walk_today}'}
        q['_task10'] = 'Data-driven (Task 10 §14): 0, 1 or several tours on sale, coming-soon and paused tours, from the catalogue.'
(R / 'faqs/vienna.json').write_text(json.dumps(V, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
P = json.loads((R / 'placements.json').read_text(encoding='utf-8'))
for k in [k for k in P if k.startswith('help.')]:
    del P[k]
G = {
 'help.start': ['what-is-a-self-guided-audio-walking-tour', 'do-i-need-to-book-a-time', 'does-it-work-on-iphone-and-android'],
 'help.choosing': ['which-cities-can-i-walk', 'whats-the-best-self-guided-walk-for-a-first-visit', 'what-is-the-best-walking-tour-in-vienna-for-a-first-visit',
                   'can-i-do-a-self-guided-walking-tour-of-vienna', 'where-do-walking-tours-in-vienna-start', 'how-long-does-a-walk-take-2',
                   'how-long-does-it-take-to-see-viennas-old-town-on-foot'],
 'help.listening': ['how-does-the-audio-start', 'how-is-hermit-guide-different-from-other-audio-guide-apps', 'audio-tour-or-guided-tour-which-is-better',
                    'can-i-ask-the-guide-questions', 'can-i-listen-without-headphones'],
 'help.modes': ['can-i-walk-at-my-own-pace', 'does-every-tour-have-several-lengths', 'can-i-take-detours'],
 'help.companion': ['can-two-of-us-listen-together'],
 'help.pricing': ['can-i-try-it-for-free', 'how-much-does-a-tour-cost', 'are-there-free-walking-tours-in-vienna'],
 'help.offline': ['does-it-work-without-internet'],
 'help.access': ['is-the-route-step-free', 'which-languages-are-available', 'do-i-need-tickets-for-the-sights', 'can-i-walk-it-in-the-evening',
                 'when-is-the-best-time-for-a-walking-tour-in-vienna'],
 'help.technical': ['which-phone-settings-does-the-app-need'],
}
new = {}
for k, v in P.items():
    new[k] = v
    if k == 'home.faq':
        for g, ids in G.items():
            new[g] = {'kind': 'faq', 'ids': ids}
P = new
P['_help_doc'] = ('Task 10 §8: Help page categories, in page order. General answers first in each category; answers about one tour or '
                  'destination are tagged and linked on the page. Consolidated: “Do I have to join a group?” (into “Do I need to book a time?”), '
                  'the Imperial Vienna duration answer (the general one stays), “Do I need mobile data in Vienna?” (Vienna page only).')
(R / 'placements.json').write_text(json.dumps(P, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('ok', sum(len(v) for v in G.values()))
