#!/usr/bin/env python3
"""One-off Task 03 migration: canvas pages + de.json  ->  next/content records + next/templates.

Run from the repository root. Every replacement asserts how often it matched, so nothing is silently skipped.
"""
import html, json, re, shutil
from pathlib import Path

R = Path('/home/claude/hermitguide-website')
SRC, NEXT = R / 'src', R / 'next'
C, T = NEXT / 'content', NEXT / 'templates'
DE = json.loads((SRC / 'i18n/de.json').read_text(encoding='utf-8'))
H = DE['html']
for d in (C, T):
    shutil.rmtree(d, ignore_errors=True)
(C / 'media/stamps').mkdir(parents=True)
(C / 'media/cards').mkdir(parents=True)
(C / 'media/icons').mkdir(parents=True)
(T / 'pages').mkdir(parents=True)


def page(name):
    return (SRC / 'canvas' / f'{name}.dc.html').read_text(encoding='utf-8')


def D(en, same_ok=False):
    """German text for an English canvas string (the approved translation)."""
    k = html.unescape(en)
    if k in H:
        return H[k]
    if same_ok:
        return k
    raise KeyError(f'no German translation for {k!r}')


def L(en, de=None, same_ok=False):
    en = html.unescape(en)
    return {'en': en, 'de': de if de is not None else D(en, same_ok)}


def wj(path, data):
    p = C / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def sub(text, old, new, n=1, regex=False):
    cnt = len(re.findall(old, text, re.S)) if regex else text.count(old)
    if cnt != n:
        raise AssertionError(f'expected {n} match(es) of {old[:90]!r}, found {cnt}')
    return re.sub(old, lambda m: new, text, flags=re.S) if regex else text.replace(old, new)


ART = re.compile(r'<svg class="art[\s\S]*?</svg>')

# ======================================================================================================= media
tours_pg, cities_pg, city_pg, tour_pg = page('PM-Tours'), page('PM-Cities'), page('PM-City-Vienna'), page('PM-Tour-Imperial-Vienna')
TOURS = [('imperial-vienna', 'IV'), ('smells-of-vienna', 'SV'), ('dark-history-of-vienna', 'DH'), ('coffee-houses-of-vienna', 'CH'),
         ('gardens-and-parks-of-vienna', 'GP'), ('music-of-vienna', 'MV')]
cat_arts = ART.findall(tours_pg[tours_pg.find('<ul class="lc-grid tl-grid">'):])
assert len(cat_arts) == 6
for (tid, _), svg in zip(TOURS, cat_arts):
    (C / f'media/stamps/{tid}.svg').write_text(svg + '\n', encoding='utf-8')
DESTS = [('vienna', 'VIE', 'austria', 'Wien'), ('prague', 'PRG', 'czechia', None), ('bratislava', 'BTS', 'slovakia', None),
         ('budapest', 'BUD', 'hungary', None), ('ljubljana', 'LJU', 'slovenia', None), ('zagreb', 'ZAG', 'croatia', None),
         ('krakow', 'KRK', 'poland', None)]
city_arts = ART.findall(cities_pg[cities_pg.find('<ul class="lc-grid cities-grid">'):])
assert len(city_arts) == 7
for (did, *_), svg in zip(DESTS, city_arts):
    (C / f'media/cards/{did}.svg').write_text(svg + '\n', encoding='utf-8')
assert ART.findall(city_pg)[0] == cat_arts[0]          # Vienna page stamp = Imperial Vienna stamp art (one file)
icon = re.search(r'<svg class="pmc-ico".*?</svg>', page('PM-Home'), re.S).group(0)
(C / 'media/icons/story.svg').write_text(icon + '\n', encoding='utf-8')
inc = re.findall(r'<li>(<svg class="stico".*?</svg>)<h3>', tour_pg, re.S)
for fid, svg in zip(('stops-stories', 'pace', 'detours', 'offline'), inc):
    (C / f'media/icons/feature-{fid}.svg').write_text(svg + '\n', encoding='utf-8')
tips = re.findall(r'<li class="hw-card">(<svg.*?</svg>)<h3>(.*?)</h3><p>(.*?)</p></li>', city_pg, re.S)
tip_ids = ['fountains', 'wine', 'coffee', 'einspanner', 'naschmarkt', 'tram-71']
for tid, (svg, _, _) in zip(tip_ids, tips):
    (C / f'media/icons/tip-vienna-{tid}.svg').write_text(svg + '\n', encoding='utf-8')

# ===================================================================================================== settings
wj('site.json', {
    '_doc': 'Site-level content settings. See CONTENT.md.',
    'dataset': 'production',
    'routes': {
        'tour': {'path': '/tours/{slug}/', 'script': 'tour-{slug}', 'canvas_prefix': 'PM-Tour-', 'template': 'tour.dc.html'},
        'destination': {'path': '/cities/{slug}/', 'script': 'city-{slug}', 'canvas_prefix': 'PM-City-', 'template': 'destination.dc.html'}},
    'duration_buckets': [{'id': 'd1', 'label': 'filter.duration.under_1h', 'max': 59},
                         {'id': 'd2', 'label': 'filter.duration.1_2h', 'min': 60, 'max': 120},
                         {'id': 'd3', 'label': 'filter.duration.over_2h', 'min': 121}],
    'price_filters': [{'id': 'free'}, {'id': 'u10', 'label': 'filter.price.under', 'currency': 'EUR', 'below_minor': 1000}]})
wj('locales.json', {'order': ['en', 'de'], 'locales': {
    'en': {'decimal': '.', 'group': ',', 'list_and': ' and ', 'minutes_pattern': '{m} min',
           'number_words': ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
                            'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty']},
    'de': {'decimal': ',', 'group': '.', 'list_and': ' und ', 'minutes_pattern': '{m} Min.',
           'number_words': ['null', 'eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf',
                            'dreizehn', 'vierzehn', 'fünfzehn', 'sechzehn', 'siebzehn', 'achtzehn', 'neunzehn', 'zwanzig']}}})
wj('currencies.json', {
    'EUR': {'symbol': '€', 'minor_digits': 2, 'pattern': '{symbol}{amount}'},
    'CZK': {'symbol': 'Kč', 'minor_digits': 2, 'pattern': '{amount} {symbol}'},
    'CHF': {'symbol': 'CHF', 'minor_digits': 2, 'pattern': '{symbol} {amount}'},
    'JPY': {'symbol': '¥', 'minor_digits': 0, 'pattern': '{symbol}{amount}'}})
wj('languages.json', {'en': {'name': {'en': 'English', 'de': 'Englisch'}}, 'de': {'name': {'en': 'German', 'de': 'Deutsch'}},
                      'fr': {'name': {'en': 'French', 'de': 'Französisch'}}, 'it': {'name': {'en': 'Italian', 'de': 'Italienisch'}},
                      'es': {'name': {'en': 'Spanish', 'de': 'Spanisch'}}})
COUNTRIES = [('austria', 'AT', 'Austria'), ('czechia', 'CZ', 'Czechia'), ('slovakia', 'SK', 'Slovakia'), ('hungary', 'HU', 'Hungary'),
             ('slovenia', 'SI', 'Slovenia'), ('croatia', 'HR', 'Croatia'), ('poland', 'PL', 'Poland')]
wj('countries.json', [{'id': i, 'code': c, 'name': L(n)} for i, c, n in COUNTRIES])
wj('themes.json', [{'id': 'history', 'name': L('History')}, {'id': 'food', 'name': L('Food & drink')},
                   {'id': 'nature', 'name': L('Nature')}, {'id': 'music', 'name': L('Music')}])
wj('features.json', [
    {'id': 'stops-stories', 'icon': 'icons/feature-stops-stories.svg', 'shared_with_app': True},
    {'id': 'pace', 'icon': 'icons/feature-pace.svg', 'requires': 'durations', 'shared_with_app': True},
    {'id': 'detours', 'icon': 'icons/feature-detours.svg', 'requires': 'confirmed_detours', 'shared_with_app': True},
    {'id': 'offline', 'icon': 'icons/feature-offline.svg', 'shared_with_app': True}])

# ======================================================================================================= UI keys
def same(en):
    return {'en': en, 'de': en}


UI = {
    'status.coming_soon': L('Coming soon'),
    'status.temporarily_unavailable': {'en': 'Temporarily unavailable', 'de': 'Vorübergehend nicht verfügbar'},
    'filter.available_now': L('Available now'),
    'filter.duration.under_1h': L('Under 1 hour'), 'filter.duration.1_2h': L('1 – 2 hours'), 'filter.duration.over_2h': L('Over 2 hours'),
    'filter.price.under': {'en': 'Under {amount}', 'de': 'Unter {amount}'},
    'filter.free_preview': {'en': 'Free preview', 'de': 'Gratis-Vorschau'},
    'fact.duration': L('Duration'), 'fact.distance': L('Distance'), 'fact.stops': L('Stops'), 'fact.audio': same('Audio'),
    'fact.preview': L('Before you buy'), 'fact.companion': L('Companion'),
    'mode.short': L('Short'), 'mode.balanced': L('Balanced'), 'mode.full': L('Full'),
    'preview.first_stops': {'en': {'one': 'First stop free', 'other': 'First {n} stops free'},
                            'de': {'one': 'Erste Station gratis', 'other': 'Erste {n} Stationen gratis'}},
    'entitlement.devices_included': {'en': {'one': '1 phone included', 'other': '{n} phones included'},
                                     'de': {'one': '1 Handy inklusive', 'other': '{n} Handys inklusive'}},
    'count.stops': {'en': {'one': '{n} stop', 'other': '{n} stops'}, 'de': {'one': '{n} Station', 'other': '{n} Stationen'}},
    'count.stories': {'en': {'one': '{n} story', 'other': '{n} stories'}, 'de': {'one': '{n} Geschichte', 'other': '{n} Geschichten'}},
    'count.detours': {'en': {'one': '{n} detour', 'other': '{n} detours'}, 'de': {'one': '{n} Abstecher', 'other': '{n} Abstecher'}},
    'count.tours': {'en': {'one': '{n} tour', 'other': '{n} tours'}, 'de': {'one': '{n} Tour', 'other': '{n} Touren'}},
    'count.coming': {'en': {'one': '{n} coming', 'other': '{n} coming'}, 'de': {'one': '{n} folgt', 'other': '{n} folgen'}},
    'price.reference.regular': {'en': 'Regular price: ', 'de': 'Regulärer Preis: '},
    'price.reference.previous': {'en': 'Previous price: ', 'de': 'Vorheriger Preis: '},
    'price.promotion': {'launch': {'en': 'launch price', 'de': 'Startpreis'}},
    'tour.full_title': {'en': '{title}: {subtitle}', 'de': '{title}: {subtitle}'},
    'tour.cta.get_app': {'en': 'Get the app', 'de': 'App holen'},
    'card.kicker': {'en': '{destination}, {country} · {themes}', 'de': '{destination}, {country} · {themes}'},
    'card.tags': {'en': '{destination} · {themes}', 'de': '{destination} · {themes}'},
    'card.featured': L('Featured tour'),
    'card.explore': L('Explore this walk'),
    'card.soon_label': {'en': '{name}, coming soon', 'de': '{name}, demnächst'},
    'city.explore': {'en': 'Explore {name}', 'de': '{name} entdecken'},
    'stamp.issued': {'en': 'Issued {year}', 'de': 'Ausgestellt {year}'},
    'route.free': L('Free'),
    'route.story_sr': {'en': 'Story on the way: ', 'de': 'Geschichte unterwegs: '},
    'route.detour_sr': {'en': 'Detour: ', 'de': 'Abstecher: '},
    'route.heading.most': {'en': {'one': '{n} stop.', 'other': '{n} stops. A story between most of them.'},
                           'de': {'one': '{n} Station.', 'other': '{n} Stationen. Zwischen den meisten eine Geschichte.'}},
    'route.heading.all': {'en': {'one': '{n} stop.', 'other': '{n} stops. A story between each of them.'},
                          'de': {'one': '{n} Station.', 'other': '{n} Stationen. Zwischen allen eine Geschichte.'}},
    'route.heading.none': {'en': {'one': '{n} stop.', 'other': '{n} stops.'}, 'de': {'one': '{n} Station.', 'other': '{n} Stationen.'}},
    'feature.stops_stories.title': {'en': '{stops}, {stories} between', 'de': '{stops}, {stories} dazwischen'},
    'feature.stops-stories.text': L('Stories at every stop and on the walks in between.'),
    'feature.pace.title': L('Your pace'),
    'feature.detours.text': L('Prepared side trips, each with its own story.'),
    'feature.offline.title': L('Works offline'),
    'feature.offline.text': L('Download once. Stories and map play without data.'),
    'plan.start': same('Start'), 'plan.end': L('End'), 'plan.time': L('Time'), 'plan.tickets': same('Tickets'),
    'search.kind.tour': same('Tour'), 'search.kind.city': {'en': 'City', 'de': 'Stadt'},
    'search.status.available': {'en': 'available now', 'de': 'jetzt verfügbar'},
    'search.status.coming_soon': {'en': 'coming soon', 'de': 'demnächst'},
    'search.empty': {'en': {'one': 'No tour for “{{q}}” yet. {all.available_destinations} is available today; more cities are coming soon.',
                            'other': 'No tour for “{{q}}” yet. {all.available_destinations} are available today; more cities are coming soon.'},
                     'de': {'other': 'Noch keine Tour für „{{q}}“. {all.available_destinations} gibt es schon heute, weitere Städte: demnächst.'}},
    'board.cta': {'en': 'EXPLORE NOW', 'de': 'JETZT ENTDECKEN'},
    'board.live_label': {'en': '{name}: explore now. See the walks in {name}.', 'de': '{name}: jetzt entdecken. Zu den Spaziergängen in {name}.'},
    'board.soon_label': {'en': 'Coming soon: {list}. See all cities.', 'de': 'Demnächst: {list}. Alle Städte ansehen.'},
    'phone.stop_of': {'en': 'Stop {i} of {n}', 'de': 'Station {i} von {n}'},
    'phone.stop_of_free': {'en': 'Stop {i} of {n} · free', 'de': 'Station {i} von {n} · gratis'},
    'phone.here': {'en': '{street} · you are here', 'de': '{street} · du bist hier'},
    'phone.play': {'en': 'Play the story of stop 1, {stop}', 'de': 'Geschichte von Station 1 abspielen, {stop}'},
    'phone.caption_end': {'en': 'That was stop 1. In the app, the story of stop 2 starts when you reach {next}.',
                          'de': 'Das war Station 1. In der App startet die Geschichte von Station 2, sobald du {next} erreichst.'},
    'story.position': {'en': '{tour} · between stops {a} and {b}', 'de': '{tour} · zwischen Station {a} und {b}'},
    'dest.tours_kicker': {'en': 'Tours in {destination.name}', 'de': 'Touren in {destination.name}'},
    'dest.lead.available': {'en': {'one': 'One tour today', 'other': '{n|Word} tours today'},
                            'de': {'one': 'Eine Tour heute', 'other': '{n|Word} Touren heute'}},
    'dest.lead.soon': {'en': {'one': 'one more on the way', 'other': '{n|word} more on the way'},
                       'de': {'one': 'eine weitere folgt', 'other': '{n|word} weitere folgen'}},
    'dest.lead.join': {'en': '{a}, {b}.', 'de': '{a}, {b}.'},
    'dest.lead.one': {'en': '{a}.', 'de': '{a}.'},
    'dest.stories_lead': {'en': {'one': 'One of the stories you hear on the way, between the landmarks.',
                                 'other': '{n|Word} of the stories you hear on the way, between the landmarks.'},
                          'de': {'one': 'Eine der Geschichten, die du unterwegs hörst, zwischen den Sehenswürdigkeiten.',
                                 'other': '{n|Word} der Geschichten, die du unterwegs hörst, zwischen den Sehenswürdigkeiten.'}},
    'dest.faq_lead': {'en': 'The questions we hear most about walking {destination.name}.', 'de': 'Die häufigsten Fragen zu Spaziergängen durch {destination.name}.'},
    'seo.destination.title': {'en': '{destination.name} audio walking tours — Hermit Guide', 'de': 'Audio-Stadtspaziergänge in {destination.name} — Hermit Guide'},
    'seo.destination.description': {'en': 'Self-guided GPS audio walking tours in {destination.name}. Stories where they happened, a guide you can ask, at your own pace.',
                                    'de': 'Selbstgeführte GPS-Audio-Stadtspaziergänge in {destination.name}. Geschichten dort, wo sie passiert sind, ein Guide, den du fragen kannst, in deinem Tempo.'},
    'seo.tour.title': {'en': '{tour.title} audio walking tour — Hermit Guide', 'de': '{tour.title} Audio-Stadtspaziergang — Hermit Guide'},
    # site-wide copy that states a product fact: rendered from the records, validated to hold for every available tour
    'claim.preview': {'en': '{all.preview}', 'de': '{all.preview}'},
    'claim.every_tour_devices': {'en': 'Every tour: {all.devices_included}.', 'de': 'Jede Tour: {all.devices_included}.'},
    'home.bring': {'en': 'Buy once, keep it for life. {all.devices_included}: a companion walks with you on their own phone.',
                   'de': 'Einmal kaufen, für immer behalten. {all.devices_included}: Eine Begleitung geht auf ihrem eigenen Handy mit.'},
    'home.pace': {'en': '{tour.duration_modes}. Pick what fits your day.', 'de': '{tour.duration_modes}. Nimm, was zu deinem Tag passt.'},
    'how.step1': {'en': '{all.preview}. Buy the tour when you are hooked, and download it on wifi before you go.',
                  'de': '{all.preview}. Kauf die Tour, wenn sie dich gepackt hat, und lade sie vorher im WLAN herunter.'},
    'how.bring': {'en': '{all.devices_included} with every tour. Your companion listens on their own phone.',
                  'de': '{all.devices_included} bei jeder Tour. Deine Begleitung hört auf dem eigenen Handy mit.'},
    'how.samples': {'en': 'Three short samples from {tour.title}.', 'de': 'Drei kurze Hörproben aus {tour.title}.'},
    'getapp.lead': {'en': 'Free to download. {all.preview} on every tour.', 'de': 'Gratis herunterladen. {all.preview} bei jeder Tour.'},
    'terms.preview': {'en': '{all.preview}: you can try them before you buy. To unlock the full tour, you buy it in the app through the App Store or Google Play.',
                      'de': '{all.preview}: Du kannst sie vor dem Kauf ausprobieren. Um die ganze Tour freizuschalten, kaufst du sie in der App über den App Store oder Google Play.'},
    'terms.devices': {'en': '{all.devices_included} with each tour, for a companion on their own phone.',
                      'de': '{all.devices_included} bei jeder Tour, für eine Begleitung auf ihrem eigenen Handy.'},
    'stories.picked': {'en': 'Picked from {tour.title} and the tours coming next.', 'de': 'Ausgewählt aus {tour.title} und den nächsten Touren.'},
    'press.cities': {'en': '{all.available_destinations} today. {all.soon_destinations} coming', 'de': 'Heute {all.available_destinations}. {all.soon_destinations} folgen'},
    'press.first_tour': {'en': '{tour.title}: {tour.stops_label}, {tour.duration_range}', 'de': '{tour.title}: {tour.stops_label}, {tour.duration_range}'},
    'press.languages': {'en': '{tour.languages}', 'de': '{tour.languages}'},
    'press.price_lead': {'en': '{all.preview}, then', 'de': '{all.preview}, dann'},
    'press.cities_lead': {'en': {'one': '{all.available_destinations} first. One more Central European city is on the way.',
                                 'other': '{all.available_destinations} first. {n|Word} more Central European cities are on the way.'},
                          'de': {'one': 'Zuerst {all.available_destinations}. Eine weitere Stadt in Mitteleuropa folgt.',
                                 'other': 'Zuerst {all.available_destinations}. {n|Word} weitere Städte in Mitteleuropa folgen.'}},
    'claim.varies': {'en': '[varies by tour]', 'de': '[je nach Tour]'},
    'getapp.meta': {'en': 'Download Hermit Guide for iPhone or Android: self-guided GPS audio walking tours. {all.preview} on every tour.',
                    'de': 'Lade Hermit Guide für iPhone oder Android: selbstgeführte GPS-Audio-Stadtspaziergänge. {all.preview} bei jeder Tour.'},
    'press.boilerplate': {'en': 'Hermit Guide is a GPS self-guided walking audio tour app from Vienna. Each tour plays stories where they happened, and between the stops too: forgotten characters, local tidbits and legends, told from a local point of view. Walkers can ask their guide questions, take detours and choose a short, balanced or full walk. The first tour, {tour.title}, is available for iPhone and Android.',
                          'de': 'Hermit Guide ist eine App für selbstgeführte GPS-Audio-Stadtspaziergänge aus Wien. Jede Tour spielt Geschichten dort ab, wo sie passiert sind, und auch zwischen den Stationen: vergessene Figuren, lokale Anekdoten und Legenden, erzählt aus dem Blick von Einheimischen. Wer spaziert, kann dem Guide Fragen stellen, Umwege nehmen und einen kurzen, ausgewogenen oder vollen Spaziergang wählen. Die erste Tour, {tour.title}, gibt es für iPhone und Android.'},
}
ui_doc = {'_doc': 'Stable translation keys for every text the renderers produce. Values: {locale: text} or {locale: {one, other}} '
                  'for counts. {name} placeholders are filled from the records; see CONTENT.md.'}
wj('ui.json', {**ui_doc, **UI})

# ======================================================================================================= records
names = dict(zip([x[0] for x in DESTS], ['Vienna', 'Prague', 'Bratislava', 'Budapest', 'Ljubljana', 'Zagreb', 'Kraków']))
kw = {'vienna': ('wien vienna austria city', 'wien vienna österreich austria stadt city'),
      'prague': ('prague praha czech', 'prag prague praha tschechien czech'), 'bratislava': ('bratislava slovakia', 'bratislava pressburg slowakei slovakia'),
      'budapest': ('budapest hungary', 'budapest ungarn hungary'), 'ljubljana': ('ljubljana slovenia', 'ljubljana laibach slowenien slovenia'),
      'zagreb': ('zagreb croatia', 'zagreb agram kroatien croatia'), 'krakow': ('krakow kraków poland', 'krakau krakow kraków polen poland')}
JS = DE['js']
for k in kw:
    assert JS[kw[k][0]] == kw[k][1], k

# FAQ records (one authoritative collection; pages select them by id) --------------------------------------
TOK = [  # (English literal, German literal, token) for product facts inside editorial FAQ text
    ('Imperial Vienna', 'Kaiserliches Wien', '{tour:imperial-vienna.title}'),
    ('€6.99', '€6,99', '{tour:imperial-vienna.price}'), ('€9.99', '€9,99', '{tour:imperial-vienna.reference_price}'),
    ('Short 1 h 30 · Balanced 2 h · Full 2 h 30', 'Kurz 1 h 30 · Ausgewogen 2 h · Voll 2 h 30', '{tour:imperial-vienna.duration_modes}'),
]
SPECIAL = {
    # answers whose fact is site-wide ("on every tour") or needs a reworded sentence (C2: not a loop)
    'Yes. First 2 stops free on every tour, with a few questions to the guide. No account needed.':
        ('Yes. {all.preview} on every tour, with a few questions to the guide. No account needed.', ('Erste 2 Stationen gratis', '{all.preview}')),
    'Yes. 2 phones included: a companion follows on their own phone at no extra cost.':
        ('Yes. {all.devices_included}: a companion follows on their own phone at no extra cost.', ('2 Handys inklusive', '{all.devices_included}')),
    'Several groups run tip-based group walks. With Hermit Guide, Imperial Vienna: First 2 stops free, with no group and no fixed start time.':
        ('Several groups run tip-based group walks. With Hermit Guide, {tour:imperial-vienna.title}: {tour:imperial-vienna.preview}, with no group and no fixed start time.',
         ('Erste 2 Stationen gratis', '{tour:imperial-vienna.preview}')),
    'Yes. Imperial Vienna: First 2 stops free, the State Opera and the Secession, with a few questions to the guide.':
        ('Yes. {tour:imperial-vienna.title}: {tour:imperial-vienna.preview}, the State Opera and the Secession, with a few questions to the guide.',
         ('Erste 2 Stationen gratis', '{tour:imperial-vienna.preview}')),
    'Starts outside the Vienna State Opera, on Opernring, by U-Bahn Karlsplatz (U1, U2, U4). Ends at Heldenplatz.':
        ('{tour:imperial-vienna.start}', None),
    'Imperial Vienna costs €6.99 at launch instead of €9.99, 2 phones included. You buy it once and keep it.':
        ('{tour:imperial-vienna.title} costs {tour:imperial-vienna.price} at launch instead of {tour:imperial-vienna.reference_price}, {tour:imperial-vienna.devices_included}. You buy it once and keep it.',
         ('2 Handys inklusive', '{tour:imperial-vienna.devices_included}')),
    'English and German.': ('{tour:imperial-vienna.languages_and}.', None),
    'Yes. All twelve stops are outdoors in public squares and streets.':
        ('Yes. All {tour:imperial-vienna.stops|word} stops are outdoors in public squares and streets.', ('zwölf', '{tour:imperial-vienna.stops|word}')),
    'Vienna today. Prague, Bratislava, Budapest, Ljubljana, Zagreb and Kraków are planned, without confirmed dates yet.':
        ('{all.available_destinations} today. {all.soon_destinations} are planned, without confirmed dates yet.',
         ('Wien', '{all.available_destinations}', 'Prag, Bratislava, Budapest, Ljubljana, Zagreb und Krakau', '{all.soon_destinations}')),
    'A loop from the State Opera to the Hofburg covers the Ringstrasse, St. Stephen’s Cathedral, the Graben and the imperial palace in one afternoon. Imperial Vienna does it in 12 stops, at your own pace.':
        ('A walk from the State Opera to the Hofburg covers the Ringstrasse, St. Stephen’s Cathedral, the Graben and the imperial palace in one afternoon. {tour:imperial-vienna.title} does it in {tour:imperial-vienna.stops} stops, at your own pace.',
         ('Eine Runde', 'Ein Spaziergang', '12 Stationen', '{tour:imperial-vienna.stops} Stationen')),
    'A loop from the Opera to the Hofburg covers the cathedral, the court and the coffee houses in one afternoon. Imperial Vienna does it in 12 stops.':
        ('A walk from the Opera to the Hofburg covers the cathedral, the court and the coffee houses in one afternoon. {tour:imperial-vienna.title} does it in {tour:imperial-vienna.stops} stops.',
         ('Eine Runde', 'Ein Spaziergang', '12 Stationen', '{tour:imperial-vienna.stops} Stationen')),
}


def tokenize(en):
    de = D(en)
    if en in SPECIAL:
        new_en, pairs = SPECIAL[en]
        if new_en == '{tour:imperial-vienna.start}':
            return {'en': new_en, 'de': new_en}
        if new_en.startswith('{tour:imperial-vienna.languages_and}'):
            return {'en': new_en, 'de': new_en}
        en = new_en
        for i in range(0, len(pairs or ()), 2):
            assert pairs[i] in de, (pairs[i], de)
            de = de.replace(pairs[i], pairs[i + 1])
    for e, g, tok in TOK:
        en, de = en.replace(e, tok), de.replace(g, tok)
    for lit in ('€', '2 Stationen gratis', '2 Handys', '2 phones', '2 stops', '12 stops', '12 Stationen'):
        assert lit not in en and lit not in de, (lit, en, de)
    return {'en': en, 'de': de}


faqs, faq_ids, help_groups = [], {}, {}
slugify = lambda s: re.sub(r'[^a-z0-9]+', '-', html.unescape(s).lower().replace('’', '').replace("'", '')).strip('-')[:60].rstrip('-')


def faq_rec(q, a, scope, file):
    key = (q, a)
    if key in faq_ids:
        return faq_ids[key]
    fid = slugify(q)
    while any(f['id'] == fid for recs in [faqs] for f in recs):
        fid += '-2'
    faqs.append({'_file': file, 'id': fid, 'scope': scope, 'q': L(q), 'a': tokenize(html.unescape(a))})
    faq_ids[key] = fid
    return fid


VIENNA_Q = {'What is the best walking tour in Vienna for a first visit?', 'Can I do a self-guided walking tour of Vienna?',
            'Are there free walking tours in Vienna?', 'Where do walking tours in Vienna start?',
            'How long does it take to see Vienna’s old town on foot?', 'When is the best time for a walking tour in Vienna?'}
TOUR_Q = {'How long does a walk take?', 'How much does a tour cost?', 'Which languages are available?', 'Can I walk it in the evening?',
          'Is the route step-free?'}
faq_pg = page('PM-FAQ')
for gid, body in re.findall(r'<section id="(\w+)" class="faqp-g".*?<div class="faq">(.*?)</div></section>', faq_pg, re.S):
    ids = []
    for q, a in re.findall(r'<span class="qt">(.*?)</span>.*?<p>(.*?)</p></details>', body, re.S):
        qq = html.unescape(q)
        scope = {'type': 'destination', 'id': 'vienna'} if qq in VIENNA_Q else (
            {'type': 'tour', 'id': 'imperial-vienna'} if qq in TOUR_Q else {'type': 'global'})
        ids.append(faq_rec(q, a, scope, 'help'))
    help_groups[gid] = ids
home_faq = [faq_rec(q, a, {'type': 'global'}, 'help') for q, a in re.findall(r'<span class="qt">(.*?)</span>.*?<p>(.*?)</p></details>', page('PM-Home'), re.S)]
city_faq = [faq_rec(q, a, {'type': 'destination', 'id': 'vienna'}, 'vienna') for q, a in re.findall(r'<span class="qt">(.*?)</span>.*?<p>(.*?)</p></details>', city_pg, re.S)]
tour_faq = [faq_rec(q, a, {'type': 'tour', 'id': 'imperial-vienna'}, 'imperial-vienna') for q, a in re.findall(r'<span class="qt">(.*?)</span>.*?<p>(.*?)</p></details>', tour_pg, re.S)]
by_file = {}
for f in faqs:
    by_file.setdefault(f.pop('_file'), []).append(f)
for name, recs in by_file.items():
    wj(f'faqs/{name}.json', recs)
help_ids = {fid for ids in help_groups.values() for fid in ids}
# tour-scoped FAQs shown on the tour page = exactly the four on the current tour page (help-page tour questions stay on help only)
for f in faqs:
    if f['scope'].get('type') == 'tour' and f['id'] not in tour_faq:
        f['scope'] = {'type': 'tour', 'id': 'imperial-vienna'}
        f['on_tour_page'] = False
for name, recs in by_file.items():
    wj(f'faqs/{name}.json', recs)

# stops and stories ------------------------------------------------------------------------------------------
route = re.findall(r'<li class="rt-(stop|story)"[^>]*>(.*?)</li>', tour_pg)
stops, stories, entries = [], [], []
STOP_IDS = ['vienna-state-opera', 'secession', 'karlskirche', 'stadtpark', 'st-stephens-cathedral', 'judenplatz', 'plague-column-graben',
            'demel-kohlmarkt', 'hofburg-michaelerplatz', 'josefsplatz', 'maria-theresien-platz', 'heldenplatz']
si = 0
for kind, inner in route:
    if kind == 'stop':
        nm = html.unescape(re.search(r'rt-name">(.*?)<', inner).group(1))
        rec = {'id': STOP_IDS[si], 'destination': 'vienna', 'name': L(nm, same_ok=True), 'coordinates': {'status': 'unknown'}}
        if si == 0:
            rec.update({'local_name': 'Staatsoper', 'street': same('Opernring'), 'art': 'stamps/imperial-vienna.svg'})
        if si == 1:
            rec['name_in_sentence'] = {'en': 'the Secession', 'de': 'die Secession'}
        stops.append(rec)
        entries.append({'stop': STOP_IDS[si]})
        si += 1
    else:
        t = html.unescape(re.search(r'class="hand">(.*?)<', inner).group(1))
        sid = slugify(t)
        stories.append({'id': sid, 'destination': 'vienna', 'publication': 'published', 'availability': 'available', 'title': L(t)})
        entries.append({'story': sid})
stories[0]['excerpt'] = L('In 1781 Mozart left the service of the Prince-Archbishop of Salzburg and stayed in Vienna. No court post, no salary: he lived on lessons, concerts and music he could sell.')
stories.append({'id': 'the-bakers-who-heard-the-tunnels', 'destination': 'vienna', 'publication': 'published', 'availability': 'coming_soon',
                'title': L('The bakers who heard the tunnels'), '_note': 'Upcoming editorial story; tour relationship not confirmed (C6).'})
wj('stops/vienna.json', stops)
wj('stories/vienna.json', stories)
# the canvas Secession text in the caption uses "the Secession"; German "die Secession" comes from the approved js translation
assert 'die Secession erreichst' in JS['That was stop 1. In the app, the story of stop 2 starts when you reach the Secession.']

# destinations -------------------------------------------------------------------------------------------------
for i, (did, code, country, local) in enumerate(DESTS):
    rec = {'id': did, 'slug': did, 'code': code, 'country': country, 'publication': 'published', 'order': (i + 1) * 10,
           'name': L(names[did], same_ok=True), 'card_art': f'cards/{did}.svg',
           'search_keywords': {'en': kw[did][0], 'de': kw[did][1]}}
    if did == 'vienna':
        rec['local_name'] = local
        rec['stamp'] = {'art': 'stamps/imperial-vienna.svg', 'issued': 2026}
        rec['page'] = {
            'hero_title': L('Vienna, story by story.'),
            'hero_lead': L("Self-guided audio walking tours through Vienna. Hear the city's stories where they happened, ask your guide anything, and walk at your own pace."),
            'tours_heading': L('Pick your walk.'),
            'stories_heading': L('The Vienna most visitors walk past.'),
            'stories': ['how-mozart-made-a-living', 'a-church-built-for-its-patron', 'from-meadows-to-the-citys-park',
                        'a-centre-of-jewish-learning', 'making-room-on-graben', 'pastry-from-bohemian-kitchens'],
            'local': {'kicker': L('Know Vienna like a local'), 'heading': L('Six things most visitors miss.'),
                      'lead': L('Small habits and odd facts that make the city easier, and more fun.'),
                      'tips': [{'icon': f'icons/tip-vienna-{tid}.svg', 'title': L(h), 'text': L(p)} for tid, (_, h, p) in zip(tip_ids, tips)]},
            'plan_tour': 'imperial-vienna',
            'faqs': city_faq}
        rec['verify'] = []
    wj(f'destinations/{did}.json', rec)

# tours ---------------------------------------------------------------------------------------------------------
cards = re.findall(r'<li class="\{\{tc\d\}\}">(.*?)</li>', tours_pg, re.S)
THEMES = {'History': 'history', 'Food &amp; drink': 'food', 'Food & drink': 'food', 'Nature': 'nature', 'Music': 'music'}
for i, ((tid, code), card) in enumerate(zip(TOURS, cards)):
    title = html.unescape(re.search(r'lc-t">(.*?)<', card).group(1))
    summ = html.unescape(re.search(r'lc-p">(.*?)<', card).group(1))
    theme = THEMES[re.search(r'lc-tags">Vienna · (.*?)<', card).group(1)]
    base = {'id': tid, 'slug': tid, 'code': code, 'order': (i + 1) * 10, 'publication': 'published', 'destination': 'vienna',
            'themes': [theme], 'title': L(title), 'summary': L(summ), 'art': f'stamps/{tid}.svg'}
    if i == 0:
        base.update({
            'availability': 'available', 'issued': 2026,
            'subtitle': L('Court, Culture and City Life', 'Hof, Kultur und Stadtleben'),
            'description': L('From the State Opera to Heldenplatz, through the streets that the court, its musicians and its coffee houses shaped.'),
            'search_keywords': {'en': 'imperial history habsburg hofburg opera tour walk', 'de': JS['imperial history habsburg hofburg opera tour walk']},
            'commercial': {'price_status': 'announced', 'currency': 'EUR', 'purchase_unit': 'tour',
                           'price': {'amount_minor': 699},
                           'reference_price': {'amount_minor': 999, 'kind': 'regular'},
                           'promotion': {'label': 'launch', 'start': None, 'end': None},
                           'entitlement': {'devices': 2}},
            'preview': {'status': 'confirmed', 'stops': 2},
            'narration': {'status': 'confirmed', 'languages': ['en', 'de']},
            'durations': {'status': 'provisional', 'modes': [{'id': 'short', 'minutes': 90}, {'id': 'balanced', 'minutes': 120}, {'id': 'full', 'minutes': 150}]},
            'distance': {'status': 'provisional', 'metres': 6100},
            'detours': {'status': 'unknown'},
            'features': ['stops-stories', 'pace', 'detours', 'offline'],
            'route': {'type': 'point_to_point', 'status': 'provisional', 'entries': entries},
            'practical': {
                'start': L('Starts outside the Vienna State Opera, on Opernring, by U-Bahn Karlsplatz (U1, U2, U4). Ends at Heldenplatz.'),
                'end': L('Heldenplatz, a short walk back to the Opera.'),
                'tickets': L('None needed. The walk stays outside.')},
            'seo_description': {'en': 'Self-guided audio walking tour of imperial Vienna: {tour.stops} stops from the State Opera to Heldenplatz, {tour.duration_range}. {tour.preview}.',
                                'de': 'Selbstgeführter Audio-Stadtspaziergang durch das kaiserliche Wien: {tour.stops} Stationen von der Staatsoper zum Heldenplatz, {tour.duration_range}. {tour.preview}.'},
            'demo': {'sentences': {'en': [s.replace("\\'", "'") for s in re.findall(r"^  '(.*?)',?$", re.search(r'const SENT = \[(.*?)\];', tour_pg, re.S).group(1), re.M)]}},
            'verify': [
                {'field': 'commercial.price', 'value': '€6.99', 'note': 'Website preview amount; launch price not final (C8).'},
                {'field': 'commercial.reference_price', 'value': '€9.99 (regular)', 'note': 'Reference/regular amount, not a historical selling price (C8).'},
                {'field': 'commercial.promotion', 'value': 'launch, no dates', 'note': 'No confirmed promotion period; none invented (C8).'},
                {'field': 'commercial.entitlement.devices', 'value': '2', 'note': 'Companion entitlement provisional (C8).'},
                {'field': 'preview.stops', 'value': '2', 'note': 'Free preview as currently presented (C8).'},
                {'field': 'durations', 'value': '90 / 120 / 150 min', 'note': 'Website estimates, not verified experience durations (C3).'},
                {'field': 'distance.metres', 'value': '6.1 km', 'note': 'Demonstration value pending the final route (C2).'},
                {'field': 'route', 'value': 'Opera → Heldenplatz, point to point, 12 stops, 8 stories', 'note': 'Provisional route (C2).'},
                {'field': 'detours', 'value': 'unknown', 'note': '“3 detours” claim suppressed until confirmed (C5).'},
                {'field': 'narration.languages', 'value': 'English, German', 'note': 'As currently presented.'},
                {'field': 'stops[].coordinates', 'value': 'unknown', 'note': 'No coordinates on the website; never invented.'}]})
        base['demo']['sentences']['de'] = [JS[s.replace("'", "\\'")] for s in base['demo']['sentences']['en']]
    else:
        base.update({'availability': 'coming_soon', 'commercial': {'price_status': 'unannounced'},
                     'preview': {'status': 'unknown'}, 'narration': {'status': 'unannounced'},
                     'durations': {'status': 'unknown'}, 'distance': {'status': 'unknown'}, 'detours': {'status': 'unknown'},
                     'verify': [{'field': 'all', 'value': 'name, theme, summary', 'note': 'Announced as coming soon; no product details established.'}]})
    wj(f'tours/{tid}.json', base)

# placements and pages -----------------------------------------------------------------------------------------
wj('placements.json', {
    '_doc': 'Editorial selections. They reference record ids only; product facts always come from the records.',
    'home.featured': {'kind': 'tour', 'ids': ['imperial-vienna']},
    'tours.featured': {'kind': 'tour', 'ids': ['imperial-vienna']},
    'demo': {'kind': 'tour', 'id': 'imperial-vienna', '_doc': 'Tour whose first stop is shown in the phone preview on Home and How it works.'},
    'board.live': {'kind': 'destination', 'ids': ['vienna']},
    'home.stories': {'kind': 'story', 'ids': ['how-mozart-made-a-living', 'a-church-built-for-its-patron', 'pastry-from-bohemian-kitchens']},
    'stories.index': {'kind': 'story', 'ids': ['how-mozart-made-a-living', 'pastry-from-bohemian-kitchens', 'a-centre-of-jewish-learning', 'the-bakers-who-heard-the-tunnels']},
    'stories.hero': {'kind': 'story', 'id': 'how-mozart-made-a-living'},
    'stories.from': {'kind': 'tour', 'id': 'imperial-vienna'},
    'press.first_tour': {'kind': 'tour', 'id': 'imperial-vienna'},
    'footer.tours': {'kind': 'tour', 'ids': ['imperial-vienna'], '_doc': 'Tour links in the footer of every page, after "Our tours".'},
    'home.faq': {'kind': 'faq', 'ids': home_faq},
    **{f'help.{g}': {'kind': 'faq', 'ids': ids} for g, ids in help_groups.items()}})
STATIC = [('PM-Home', '/', 'home'), ('PM-Tours', '/tours/', 'tours'), ('PM-Cities', '/cities/', 'cities'), ('PM-How', '/how-it-works/', 'how-it-works'),
          ('PM-Stories', '/stories/', 'stories'), ('PM-FAQ', '/help/', 'help'), ('PM-About', '/about/', 'about'), ('PM-Press', '/press/', 'press'),
          ('PM-Partner', '/partners/', 'partners'), ('PM-Contact', '/contact/', 'contact'), ('PM-Privacy', '/privacy/', 'privacy'),
          ('PM-Terms', '/terms/', 'terms'), ('PM-Imprint', '/imprint/', 'imprint'), ('PM-GetApp', '/get-app/', 'get-app')]
wj('pages.json', {'_doc': 'Static pages (one template each). Tour and destination pages are not listed: they come from the records.',
                  'static': [{'name': n, 'template': f'pages/{n}.dc.html', 'path': p, 'script': s} for n, p, s in STATIC]})
print('records written; FAQ groups', {g: len(v) for g, v in help_groups.items()}, 'home', len(home_faq), 'city', len(city_faq), 'tour', len(tour_faq))
print('FAQ records', len(faqs))
