"""Task 10 UI strings for next/content/ui.json (run once; re-running overwrites the same keys)."""
import json, sys
from pathlib import Path
P = Path('/home/claude/hermitguide-website/next/content/ui.json')
u = json.loads(P.read_text(encoding='utf-8'))
CAP_EN = "This demonstration uses your device's voice to illustrate the listening experience. It is not the finished narration."
CAP_DE = "Diese Demonstration nutzt die Stimme deines Geräts, um das Hörerlebnis zu veranschaulichen. Sie ist nicht die fertige Erzählung."
S = {
 'demo.caption': (CAP_EN, CAP_DE),
 'tp.listen.lead.device': (CAP_EN, CAP_DE),
 # stories index and story page
 'st.act.read': ('Read the story', 'Geschichte lesen'),
 'st.act.listen': ('Listen to a sample', 'Hörprobe anhören'),
 'st.act.tour': ('Discover the associated tour', 'Die Tour dazu entdecken'),
 'st.act.tours': ({'one': 'Told on 1 tour', 'other': 'Told on {n} tours'}, {'one': 'Erzählt auf 1 Tour', 'other': 'Erzählt auf {n} Touren'}),
 'st.listen.kind.recorded': ('Recorded narration from this story', 'Aufgenommene Erzählung dieser Geschichte'),
 'st.listen.kind.representative': ('Representative recording, not from this story', 'Beispielaufnahme, nicht aus dieser Geschichte'),
 'st.listen.kind.test': ('Technical test audio (fictional data)', 'Technisches Testaudio (fiktive Daten)'),
 'st.filter.all': ('All', 'Alle'),
 'st.filter.label': ('Show stories from', 'Geschichten zeigen aus'),
 'st.count': ({'one': '1 story', 'other': '{n} stories'}, {'one': '1 Geschichte', 'other': '{n} Geschichten'}),
 'st.count.in': ({'one': '1 story from {name}', 'other': '{n} stories from {name}'}, {'one': '1 Geschichte aus {name}', 'other': '{n} Geschichten aus {name}'}),
 'st.index.lead': ({'one': 'One story from {places}, told on the walk.', 'other': '{n|Word} stories from {places}, told on the walk.'},
                   {'one': 'Eine Geschichte aus {places}, erzählt unterwegs.', 'other': '{n|Word} Geschichten aus {places}, erzählt unterwegs.'}),
 'st.index.lead.none': ('Stories appear here as tours are published.', 'Geschichten erscheinen hier, sobald Touren veröffentlicht sind.'),
 'st.index.none': ('No stories to show yet.', 'Noch keine Geschichten.'),
 'st.kind.history': ('History, checked against the sources at the end of this page.', 'Geschichte, geprüft anhand der Quellen am Ende dieser Seite.'),
 'st.kind.legend': ('A legend, told as a legend: not established history.', 'Eine Legende, als Legende erzählt: keine belegte Geschichte.'),
 'st.kind.mixed': ('History and legend: the story says which part is which.', 'Geschichte und Legende: Die Erzählung sagt, was was ist.'),
 'st.kicker.history': ('History', 'Geschichte'),
 'st.kicker.legend': ('Legend', 'Legende'),
 'st.kicker.mixed': ('History and legend', 'Geschichte und Legende'),
 'st.where.k': ('Where you hear it', 'Wo du sie hörst'),
 'st.where.h': ('On the walk', 'Unterwegs'),
 'st.where.none': ('This story is not part of a tour you can walk today.', 'Diese Geschichte gehört zu keiner Tour, die du heute gehen kannst.'),
 'st.where.between': ('Between stops {a} and {b}', 'Zwischen Station {a} und {b}'),
 'st.listen.k': ('Listen', 'Hören'),
 'st.listen.h': ('A sample', 'Eine Hörprobe'),
 'st.sources.k': ('Sources', 'Quellen'),
 'st.sources.h': ('What we checked', 'Was wir geprüft haben'),
 'st.related.k': ('More stories', 'Mehr Geschichten'),
 'st.related.h': ('From the same city', 'Aus derselben Stadt'),
 'st.meta.title': ('{title}: a story from {destination} — Hermit Guide', '{title}: eine Geschichte aus {destination} — Hermit Guide'),
 'st.final.dest': ('Explore {name}', '{name} entdecken'),
 'st.final.tours': ('See all tours', 'Alle Touren ansehen'),
 'st.final.all': ('All stories', 'Alle Geschichten'),
 'st.hero.k': ('A story on the way', 'Eine Geschichte unterwegs'),
 # Vienna FAQ "which tour can I walk today" (Task 10 §14): from the catalogue state
 'dest.today.one': ('Today you can walk {tour}: {summary}', 'Heute kannst du {tour} gehen: {summary}'),
 'dest.today.many': ('Today you can walk {n|word} tours: {tours}.', 'Heute kannst du {n|word} Touren gehen: {tours}.'),
 'dest.today.soon': ({'one': 'One more tour is marked “Coming soon” on this page: it cannot be walked yet.',
                      'other': '{n|Word} more tours are marked “Coming soon” on this page: they cannot be walked yet.'},
                     {'one': 'Eine weitere Tour ist auf dieser Seite mit „Demnächst“ markiert: Sie ist noch nicht verfügbar.',
                      'other': '{n|Word} weitere Touren sind auf dieser Seite mit „Demnächst“ markiert: Sie sind noch nicht verfügbar.'}),
 'dest.today.soon_only': ({'one': 'None yet. One tour is coming soon, without a confirmed date.',
                           'other': 'None yet. {n|Word} tours are coming soon, without confirmed dates.'},
                          {'one': 'Noch keine. Eine Tour kommt bald, ohne festes Datum.',
                           'other': 'Noch keine. {n|Word} Touren kommen bald, ohne feste Daten.'}),
 'dest.today.paused': ({'one': '{tours} is paused for now.', 'other': '{tours} are paused for now.'},
                       {'one': '{tours} ist vorübergehend nicht verfügbar.', 'other': '{tours} sind vorübergehend nicht verfügbar.'}),
 'dest.today.none_now': ('None right now.', 'Gerade keine.'),
 'dest.today.none': ('No {name} tour is on sale yet. Tours appear on this page as they are announced.',
                     'Noch gibt es keine Tour in {name}. Touren erscheinen auf dieser Seite, sobald sie angekündigt sind.'),
 # How it works: features that depend on the tour (Task 10 §6)
 'how.f.qa.t': ('Questions to the guide', 'Fragen an den Guide'),
 'how.f.qa.d': ('Ask about the place in front of you. Asking needs a connection.', 'Frag nach dem Ort vor dir. Dafür brauchst du eine Verbindung.'),
 'how.f.modes.t': ('A choice of lengths', 'Verschiedene Längen'),
 'how.f.modes.d': ('Walk a shorter or a longer version of the same route.', 'Geh eine kürzere oder längere Fassung derselben Route.'),
 'how.f.detours.t': ('Optional detours', 'Optionale Abstecher'),
 'how.f.detours.d': ('Extra stops off the main route, if you want them.', 'Zusätzliche Stationen abseits der Hauptroute, wenn du willst.'),
 'how.f.companion.t': ('Companion listening', 'Gemeinsam hören'),
 'how.f.companion.d': ('One purchase covers a second phone, so a companion listens on their own.', 'Ein Kauf gilt für ein zweites Handy, so hört deine Begleitung auf dem eigenen mit.'),
 'how.f.preview.t': ('Free preview stops', 'Kostenlose Vorschau'),
 'how.f.preview.d': ('The first stops play before you buy.', 'Die ersten Stationen hörst du vor dem Kauf.'),
 'how.f.offline.t': ('Offline listening', 'Offline hören'),
 'how.f.offline.d': ('Once downloaded, the stories play without a connection.', 'Einmal heruntergeladen, laufen die Geschichten ohne Verbindung.'),
 'how.f.on': ('On {tours}', 'Bei {tours}'),
 'how.f.on_all': ('On every tour on sale today', 'Bei jeder Tour, die es heute gibt'),
 'how.f.off': ('Not confirmed for the tours on sale today', 'Für die heute erhältlichen Touren nicht bestätigt'),
 'how.f.nothing': ('Each tour page will show whether it has this.', 'Jede Tourseite zeigt, ob es das gibt.'),
 'how.j.try': {'claim': 'preview',
               'en': {'single': '{all.tour}: {all.preview}. Every tour page shows whether it has a free preview.',
                      'uniform': 'Every tour on sale today has free preview stops. Its tour page shows how many.',
                      'all': 'Every tour on sale today has free preview stops. Its tour page shows how many.',
                      'some': 'Some tours have free preview stops. Each tour page shows whether it has one.',
                      'none': 'Each tour page shows whether it has a free preview.'},
               'de': {'single': '{all.tour}: {all.preview}. Jede Tourseite zeigt, ob es eine kostenlose Vorschau gibt.',
                      'uniform': 'Jede Tour, die es heute gibt, hat kostenlose Vorschau-Stationen. Ihre Tourseite zeigt, wie viele.',
                      'all': 'Jede Tour, die es heute gibt, hat kostenlose Vorschau-Stationen. Ihre Tourseite zeigt, wie viele.',
                      'some': 'Manche Touren haben kostenlose Vorschau-Stationen. Jede Tourseite zeigt, ob es eine gibt.',
                      'none': 'Jede Tourseite zeigt, ob es eine kostenlose Vorschau gibt.'}},
 # Get the app (Task 10 §9)
 'ga.ctx.back': ('Back to {tour}', 'Zurück zu {tour}'),
}
# "single" forms: one tour on sale names it, never "every tour" (Task 10 §8)
SINGLE = {
 'claim.every_tour_devices': ('{all.tour}: {all.devices_included}. Each tour page shows how many phones one purchase covers.',
                              '{all.tour}: {all.devices_included}. Jede Tourseite zeigt, für wie viele Handys ein Kauf gilt.'),
 'how.bring': ('{all.tour}: {all.devices_included}. Your companion listens on their own phone.',
               '{all.tour}: {all.devices_included}. Deine Begleitung hört auf dem eigenen Handy mit.'),
 'how.step1': ('{all.tour}: {all.preview}. Buy the tour when you are hooked, and download it on wifi before you go.',
               '{all.tour}: {all.preview}. Kauf die Tour, wenn sie dich gepackt hat, und lade sie vorher im WLAN herunter.'),
 'getapp.lead': ('Free to download. {all.tour}: {all.preview}.', 'Kostenlos herunterladen. {all.tour}: {all.preview}.'),
 'getapp.meta': ('Download Hermit Guide for iPhone or Android: self-guided GPS audio walking tours. {all.tour}: {all.preview}.',
                 'Lade Hermit Guide für iPhone oder Android: selbstgeführte GPS-Audio-Stadtspaziergänge. {all.tour}: {all.preview}.'),
 'press.price_lead': ('{all.preview}, then', '{all.preview}, dann'),
}
for k, v in S.items():
    if isinstance(v, dict):
        u[k] = v
    else:
        u[k] = {'en': v[0], 'de': v[1]}
for k, (en, de) in SINGLE.items():
    u[k]['en']['single'] = en
    u[k]['de']['single'] = de
P.write_text(json.dumps(u, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(len(S), len(SINGLE))
