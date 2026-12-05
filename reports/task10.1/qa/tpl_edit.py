"""Task 10.1 template wording (next/templates) with German entries in next/i18n/de.json."""
import json
from pathlib import Path
R = Path('/home/claude/hermitguide-website/next')
D = json.loads((R / 'i18n/de.json').read_text(encoding='utf-8'))
E = [
 # page, old EN, new EN, new DE
 ('PM-How', 'Download a tour, walk to the first stop and let the city talk. Your phone does the rest.', 'Choose a tour, walk to where it starts and let the city talk.', 'Wähl eine Tour, geh zu ihrem Start und lass die Stadt erzählen.'),
 ('PM-How', 'Buy the tour in the Hermit Guide app, then download it on wifi before you go.', 'Buy the tour in the Hermit Guide app. Before you set off, its tour page shows what to prepare.', 'Kauf die Tour in der Hermit-Guide-App. Was du vorbereiten solltest, zeigt ihre Tourseite.'),
 ('PM-How', 'Stories start as you reach the places they are about, and the stories between the stops play on the way.', 'Hermit Guide is built around your location: each story belongs to a place on the route, including the walk between the stops.', 'Hermit Guide ist auf deinen Standort ausgelegt: Jede Geschichte gehört zu einem Ort der Route, auch auf dem Weg zwischen den Stationen.'),
 ('PM-How', '<h3>Pause when you like</h3><p>Stop for a coffee or a photo, pause the story and carry on when you are ready.</p>', '<h3>Take your time</h3><p>Stop for a coffee or a photo whenever you like. There is no group to keep up with.</p>', None),
 ('PM-How', '<h3>Stories play where they happened</h3><p>The app uses your phone’s location to start each story at the place it is about.</p>', '<h3>Stories where they happened</h3><p>A GPS audio walking tour: each story belongs to the place it is about.</p>', None),
 ('PM-How', 'Start when you are ready, walk at your own pace and pause whenever you like.', 'Start when you are ready, walk at your own pace and stop whenever you like.', 'Starte, wann du bereit bist, geh in deinem Tempo und halt an, wann du willst.'),
 ('PM-How', '<h3>Download on wifi</h3><p>Get the tour on hotel or home wifi before you go. Its page shows what works without a connection.</p>', '<h3>Prepare on wifi</h3><p>Open the tour on hotel or home wifi before you go. Its page shows what works without a connection.</p>', None),
 ('PM-How', '<h3>Keep location on</h3><p>Mobile data can be off. Location must stay on so stories start where they should.</p>', '<h3>Keep location on</h3><p>Hermit Guide is built around where you are, so keep location services on during the walk.</p>', None),
 ('PM-How', '<p>Not for the stories of a downloaded tour. What works without a connection depends on the tour: its page shows it. Questions to the guide, where a tour offers them, need a connection.</p>', '<p>What works without a connection depends on the tour: its page shows it. Questions to the guide, where a tour offers them, need a connection.</p>', None),
 ('PM-How', '<p>It uses your phone’s location. When you come within range of a stop or a story, it starts playing.</p>', '<p>It uses your phone’s location. The tours are designed so that each story belongs to a place on the route.</p>', None),
 ('PM-How', '<p>Wander off as you like. The stories are tied to places: they play again when you are back near them.</p>', '<p>Wander off as you like: there is no group waiting for you. The stories belong to places on the route.</p>', None),
 ('PM-GetApp', '<li>Download the tour on wifi before you walk.</li>', '<li>Before you walk, check the tour page for what to prepare.</li>', None),
 ('PM-GetApp', '<h3>Download before you go</h3><p>Download the tour on wifi. What works without a connection depends on the tour: its page shows what is included.</p>', '<h3>Prepare before you go</h3><p>What works without a connection depends on the tour: its page shows what is included.</p>', None),
 ('PM-Stories', '<p>Stories between the stops are timed to fit the walk from one stop to the next.</p>', '<p>It depends on the story and the stretch of the walk it belongs to.</p>', None),
 ('PM-Home', 'From famous landmarks to the little things most visitors walk past.', 'From famous landmarks to the little things you might otherwise walk past.', 'Von berühmten Sehenswürdigkeiten bis zu den kleinen Dingen, an denen du sonst vielleicht vorbeigehst.'),
 ('PM-Home', 'a few minutes about a forgotten character', 'short stories about a forgotten character', None),
 ('PM-Home', 'Make the walk your own: stop, pause and carry on whenever you like.', 'Make the walk your own: stop and carry on whenever you like.', 'Mach den Spaziergang zu deinem: Halt an und geh weiter, wann du willst.'),
 ('PM-Home', 'Curious about something? Ask your guide about the place in front of you.', 'Curious about something? On tours that offer it, ask your guide about the place in front of you.', 'Neugierig? Bei Touren, die das anbieten, fragst du deinen Guide nach dem Ort vor dir.'),
]
DE_TEXT = {
 '<h3>Take your time</h3>': ('Take your time', 'Lass dir Zeit'),
 'Stop for a coffee or a photo whenever you like. There is no group to keep up with.': 'Halt für einen Kaffee oder ein Foto an, wann du willst. Es gibt keine Gruppe, mit der du Schritt halten musst.',
 'Stories where they happened': 'Geschichten dort, wo sie passiert sind',
 'A GPS audio walking tour: each story belongs to the place it is about.': 'Ein GPS-Audio-Stadtspaziergang: Jede Geschichte gehört zu ihrem Ort.',
 'Prepare on wifi': 'Im WLAN vorbereiten',
 'Open the tour on hotel or home wifi before you go. Its page shows what works without a connection.': 'Öffne die Tour vorher im WLAN im Hotel oder zu Hause. Ihre Seite zeigt, was ohne Verbindung funktioniert.',
 'Hermit Guide is built around where you are, so keep location services on during the walk.': 'Hermit Guide ist darauf ausgelegt, wo du bist: Lass die Standortfreigabe während des Spaziergangs an.',
 'What works without a connection depends on the tour: its page shows it. Questions to the guide, where a tour offers them, need a connection.': 'Was ohne Verbindung funktioniert, hängt von der Tour ab: Ihre Seite zeigt es. Fragen an den Guide brauchen eine Verbindung, wo eine Tour sie anbietet.',
 'It uses your phone’s location. The tours are designed so that each story belongs to a place on the route.': 'Sie nutzt den Standort deines Handys. Die Touren sind so angelegt, dass jede Geschichte zu einem Ort der Route gehört.',
 'Wander off as you like: there is no group waiting for you. The stories belong to places on the route.': 'Weich ab, so viel du willst: Niemand wartet auf dich. Die Geschichten gehören zu Orten der Route.',
 'Before you walk, check the tour page for what to prepare.': 'Schau vor dem Spaziergang auf der Tourseite, was du vorbereiten solltest.',
 'Prepare before you go': 'Vorher vorbereiten',
 'What works without a connection depends on the tour: its page shows what is included.': 'Was ohne Verbindung funktioniert, hängt von der Tour ab: Ihre Seite zeigt, was enthalten ist.',
 'It depends on the story and the stretch of the walk it belongs to.': 'Das hängt von der Geschichte und dem Wegstück ab, zu dem sie gehört.',
}
for page, old, new, de in E:
    p = R / 'templates/pages' / f'{page}.dc.html'
    s = p.read_text(encoding='utf-8')
    if old not in s:
        print('NOT FOUND', page, old[:60]); continue
    s = s.replace(old, new)
    p.write_text(s, encoding='utf-8')
    if de:
        D['html'][new] = de
for k, v in DE_TEXT.items():
    if isinstance(v, tuple):
        D['html'][v[0]] = v[1]
    else:
        D['html'][k] = v
(R / 'i18n/de.json').write_text(json.dumps(D, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
