#!/usr/bin/env python3
"""Task 11 wording pass on next/content: terminology from content/glossary.json, applied as reviewed edits.

Two kinds of edit, both on parsed JSON values (never on generated pages):
  KEYS   one key, new English and/or German text (reviewed one by one)
  TERMS  a pattern replaced inside the English or German texts of every record and key, for a term the glossary
         replaces everywhere (e.g. "Umweg" -> "Abstecher"), each with the grammatical forms it needs
The provisional tour record tours/imperial-vienna.json is never edited (Task 11 §14); its texts are listed as
exceptions in reports/task11/wording.json. Run once:  python3 tools/content/migration/task11_wording.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
C = ROOT / 'next/content'
FROZEN = {'tours/imperial-vienna.json'}

# --- terms replaced wherever they occur (German / English), (pattern, replacement) -------------------------------
TERMS = {
    'de': [
        (r'\bAudio-Stadtspaziergang\b', 'Audio-Spaziergang'), (r'\bAudio-Stadtspaziergänge\b', 'Audio-Spaziergänge'),
        (r'\bAudio-Stadtspaziergängen\b', 'Audio-Spaziergängen'),
        (r'Hermit-Guide-Audio-Spaziergänge', 'Audio-Spaziergänge von Hermit Guide'),
        (r'\beinen Umweg\b', 'einen Abstecher'), (r'\bOptionale Umwege\b', 'Optionale Abstecher'), (r'\bUmwege\b', 'Abstecher'),
        (r'\bkurzer Halt\b', 'kurzer Zwischenstopp'), (r'\bKurzer Halt\b', 'Kurzer Zwischenstopp'),
        (r'\bkurzem Halt\b', 'kurzem Zwischenstopp'), (r'\bkurze Halte\b', 'kurze Zwischenstopps'), (r'\bkurzen Halten\b', 'kurzen Zwischenstopps'),
        (r'\bGeschätzte Dauer\b', 'Voraussichtliche Dauer'),
        (r'\bLänge der Erzählung\b', 'Hördauer'),
        (r'\bBegleitfunktion\b', 'gemeinsamem Hören'),
    ],
    'en': [
        (r'\bself-guided walking audio tours\b', 'self-guided audio walking tours'),
        (r'\bself-guided walking audio tour\b', 'self-guided audio walking tour'),
        (r'\bGPS self-guided walking audio tours\b', 'self-guided GPS audio walking tours'),
        (r'\bGPS self-guided walking audio tour\b', 'self-guided GPS audio walking tour'),
        (r'\bcompanion listening\b', 'listening together'),
    ],
}

# --- reviewed key edits: key -> {'en': ..., 'de': ...} (only the languages given change) -------------------------
KEYS = {
    # narration modes and listening time (glossary: narration mode / Erzählvariante; listening time / Hördauer)
    'tp.modes.h': {'en': 'Choose your narration mode', 'de': 'Wähle deine Erzählvariante'},
    'tp.modes.col.mode': {'en': 'Narration mode', 'de': 'Erzählvariante'},
    'tp.modes.col.audio': {'en': 'Listening time', 'de': 'Hördauer'},
    'tp.modes.note.audio': {'en': 'Listening time is measured audio, not walking time.', 'de': 'Die Hördauer ist gemessene Audiozeit, keine Gehzeit.'},
    'tp.fact.time': {'en': 'Estimated duration'},
    'tp.modes.col.time': {'en': 'Estimated duration'},
    'tp.modes.note.total': {'en': 'Estimated duration of the whole experience: {time}.'},
    'page.home.story_length': {'en': 'Narration modes', 'de': 'Erzählvarianten'},
    'page.home.narration_lengths_vary_by_tour': {'en': 'Narration modes vary by tour: on supported tours they range from the essentials to the complete experience.',
                                                 'de': 'Die Erzählvarianten hängen von der Tour ab: Bei unterstützten Touren reichen sie vom Wesentlichen bis zum ganzen Erlebnis.'},
    'page.home.several_lengths_supported_tours': {'en': 'Several narration modes on supported tours', 'de': 'Mehrere Erzählvarianten bei unterstützten Touren'},
    # walking stories, brief stops
    'tp.it.key.story': {'en': 'Walking story', 'de': 'Geschichte unterwegs'},
    'sample.kind.story': {'en': 'Walking story', 'de': 'Geschichte unterwegs'},
    # detours
    'page.home.take_detour': {'en': 'Take an optional detour', 'de': 'Mach einen Abstecher'},
    'page.home.detours': {'en': 'Optional detours', 'de': 'Optionale Abstecher'},
    # ask your guide (one name for the conversational-questions feature; "Ask the city" was a second name for it)
    'page.home.ask_city': {'en': 'Ask your guide', 'de': 'Frag deinen Guide'},
    'page.home.ask_guide': {'en': 'Ask the guide in person', 'de': 'Den Guide direkt fragen'},   # comparison table: a human guide, not the feature
    'page.home.ask_city_planned_online_only': {'en': 'Ask your guide: planned · online only', 'de': 'Frag deinen Guide: geplant · nur online'},
    # listen together
    'page.home.listening_together': {'en': 'Listen together'},
    'page.home.tours_companion_listening': {'en': 'On tours that support listening together', 'de': 'Bei Touren, die gemeinsames Hören unterstützen'},
    'how.f.companion.t': {'en': 'Listen together'},
    'fact.companion': {'en': 'Listen together', 'de': 'Gemeinsam hören'},
    'home.bring': None,   # claim forms: handled by TERMS ("Begleitfunktion"); listed so the report shows it was reviewed
    # availability (glossary: Available now / Coming soon / Temporarily unavailable)
    'status.coming_soon': {'de': 'Demnächst verfügbar'},
    'dir.filter.soon': {'de': 'Demnächst verfügbar'},
    'cat.soon': {'de': '[n] demnächst verfügbar'},
    'sample.play_soon': {'de': 'Hörprobe abspielen: {name} (demnächst verfügbar)'},
    # stories index: one sentence pattern per inventory state, no counts in the text (Task 11 §7)
    'st.index.lead': {'en': {'one': 'Discover one story on a tour available now in {places}.',
                             'other': 'Discover {n|word} stories on tours available now in {places}.'},
                      'de': {'one': 'Entdecke eine Geschichte auf einer verfügbaren Tour in {places}.',
                             'other': 'Entdecke {n|word} Geschichten auf verfügbaren Touren in {places}.'}},
    'st.index.lead.upcoming': {'en': {'one': 'One more is waiting on a future tour.', 'other': '{n|Word} more are waiting on future tours.'},
                               'de': {'one': 'Eine weitere erwartet dich auf einer zukünftigen Tour.',
                                      'other': '{n|Word} weitere erwarten dich auf zukünftigen Touren.'}},
    'st.index.lead.other': {'en': {'one': 'One more is not yet on a tour available now.', 'other': '{n|Word} more are not yet on a tour available now.'},
                            'de': {'one': 'Eine weitere gehört noch zu keiner verfügbaren Tour.',
                                   'other': '{n|Word} weitere gehören noch zu keiner verfügbaren Tour.'}},
    'st.index.lead.nolisten': {'en': 'No story is on a tour available now yet.', 'de': 'Noch gehört keine Geschichte zu einer verfügbaren Tour.'},
    'st.act.upcoming': {'en': 'On a future tour', 'de': 'Auf einer zukünftigen Tour'},
    # action labels: short, with a clear destination (Task 11 §6)
    'card.explore': {'en': 'Explore this tour', 'de': 'Diese Tour entdecken'},
    'cat.card.view': {'en': 'Explore this tour', 'de': 'Diese Tour entdecken'},
    'st.final.tours': {'en': 'Browse all tours'},
    'system.404.tours': {'en': 'Explore tours', 'de': 'Touren entdecken'},
    'footer.download': {'en': 'Get the app'},
    'tp.listen.h.recorded': {'en': 'Listen to an audio sample', 'de': 'Hörprobe anhören'},
    'tp.listen.h.representative': {'en': 'Listen to an audio sample', 'de': 'Hörprobe anhören'},
    'page.how.listen_as_walk': {'de': 'Beim Gehen hören'},
    'page.how.get_app': {'de': 'Hol sie dir in der App'},
    'st.filter.label': {'de': 'Geschichten anzeigen aus'},
    # German idiom
    'page.home.make_walk_own_stop_carry': {'de': 'Mach den Spaziergang zu deinem: Bleib stehen und geh weiter, wann du willst.'},
}


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    report = {'keys': {}, 'terms': [], 'frozen_matches': []}
    files = sorted(p for p in C.rglob('*.json') if 'media' not in p.parts)
    found = set()
    for p in files:
        rel = p.relative_to(C).as_posix()
        data, changed = load(p), False

        def sub(text, loc, where):
            nonlocal changed
            new = text
            for pat, rep in TERMS.get(loc, []):
                new = re.sub(pat, rep, new)
            if new != text:
                if rel in FROZEN:
                    report['frozen_matches'].append({'file': rel, 'at': where, 'loc': loc, 'text': text})
                    return text
                report['terms'].append({'file': rel, 'at': where, 'loc': loc, 'before': text, 'after': new})
                changed = True
            return new

        def walk(v, where):
            if isinstance(v, dict):
                for k in list(v):
                    if k in ('en', 'de') and isinstance(v[k], str):
                        v[k] = sub(v[k], k, where)
                    elif k in ('en', 'de') and isinstance(v[k], dict) and all(isinstance(x, str) for x in v[k].values()):
                        v[k] = {f: sub(t, k, f'{where}.{k}.{f}') for f, t in v[k].items()}
                    else:
                        walk(v[k], f'{where}.{k}')
            elif isinstance(v, list):
                for i, x in enumerate(v):
                    walk(x, f'{where}[{i}]')
        walk(data, '')
        if rel == 'ui.json' or rel.startswith('copy/'):
            for key, edit in KEYS.items():
                if key in data and edit:
                    found.add(key)
                    before = {l: data[key].get(l) for l in edit}
                    data[key].update(edit)
                    report['keys'][key] = {'file': rel, 'before': before, 'after': edit}
                    changed = True
                elif key in data:
                    found.add(key)
        if changed:
            p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    missing = sorted(set(KEYS) - found)
    if missing:
        sys.exit(f'keys not found: {missing}')
    out = ROOT / 'reports/task11/wording.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f"{len(report['keys'])} key edits, {len(report['terms'])} term replacements, {len(report['frozen_matches'])} in the frozen tour record (unchanged)")


if __name__ == '__main__':
    main()
