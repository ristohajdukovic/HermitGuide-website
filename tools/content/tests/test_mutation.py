#!/usr/bin/env python3
"""Mutation tests on a copy of the REAL catalogue: change one authoritative field, regenerate, and confirm that the old
value has disappeared from every page (EN and DE, markup and scripts) and the new value appears wherever the old one did.

  python3 tools/content/tests/test_mutation.py
"""
import json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
import generate  # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
TOUR = 'tours/imperial-vienna.json'


def render(content):
    out = Path(tempfile.mkdtemp())
    assert generate.generate(content, TEMPLATES, out, quiet=True)
    pages = {p.relative_to(out / 'canvas').as_posix(): p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')}
    shutil.rmtree(out)
    return pages


def count(pages, needle):
    # the narration sample (const SENT) is a transcript of recorded audio: it keeps the words that were recorded
    strip = lambda v: re.sub(r'const SENT = \[.*?\];', '', v, flags=re.S)
    return {k: strip(v).count(needle) for k, v in pages.items() if needle in strip(v)}


def mutate(name, change, olds_news):
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(CONTENT, tmp / 'c')
    before = render(tmp / 'c')
    change(tmp / 'c')
    after = render(tmp / 'c')
    shutil.rmtree(tmp)
    ok, notes = True, []
    for old, new in olds_news:
        b, a_old, a_new = count(before, old), count(after, old), count(after, new)
        if a_old:
            ok = False; notes.append(f'{old!r} still on {sorted(a_old)}')
        if a_new != b:
            ok = False; notes.append(f'{new!r} on {len(a_new)} pages / {sum(a_new.values())}× but {old!r} was on {len(b)} pages / {sum(b.values())}×')
        else:
            notes.append(f'{old!r} → {new!r}: {sum(b.values())}× on {len(b)} pages')
    print(f'{"PASS" if ok else "FAIL"}  {name}: ' + '; '.join(notes))
    return ok


def edit(path, fn):
    def run(c):
        d = json.loads((c / path).read_text(encoding='utf-8'))
        fn(d)
        (c / path).write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
    return run


results = [
    mutate('price', edit(TOUR, lambda t: t['commercial']['price'].update(amount_minor=749)), [('€6.99', '€7.49'), ('6,99 €', '7,49 €')]),
    mutate('reference price shown again (display: true)', edit(TOUR, lambda t: t['commercial']['reference_price'].update(display=True)),
           [('<b>€6.99</b><span class="tiny">', '<b>€6.99</b><s><span class="sr">Regular price: </span>€9.99</s><span class="tiny">')]),
    mutate('distance', edit(TOUR, lambda t: t['distance'].update(metres=5800)), [('6.1 km', '5.8 km'), ('6,1 km', '5,8 km')]),
    mutate('duration (full mode)', edit(TOUR, lambda t: t['durations']['modes'][2].update(experience_minutes=165)), [('Full 2 h 30', 'Full 2 h 45'), ('Voll 2 h 30', 'Voll 2 h 45'), ('1 h 30 – 2 h 30', '1 h 30 – 2 h 45')]),
    mutate('free preview', edit(TOUR, lambda t: t['preview'].update(stops=3)), [('First 2 stops free', 'First 3 stops free'), ('Erste 2 Stationen gratis', 'Erste 3 Stationen gratis')]),
    mutate('companion entitlement', edit(TOUR, lambda t: t['commercial']['entitlement'].update(devices=3)), [('2 phones included', '3 phones included'), ('2 Handys inklusive', '3 Handys inklusive')]),
    mutate('English title', edit(TOUR, lambda t: t['title'].update(en='Imperial Vienna Walk')), [('>Imperial Vienna<', '>Imperial Vienna Walk<')]),
    mutate('German title', edit(TOUR, lambda t: t['title'].update(de='Das kaiserliche Wien')), [('Kaiserliches Wien', 'Das kaiserliche Wien')]),
    mutate('destination name (DE)', edit('destinations/vienna.json', lambda d: d['name'].update(de='Wien (Test)')), [('Touren in Wien<', 'Touren in Wien (Test)<')]),
    mutate('country name', edit('countries.json', lambda cs: [c['name'].update(en='Republic of Austria') for c in cs if c['id'] == 'austria']), [('Vienna, Austria · History', 'Vienna, Republic of Austria · History')]),
    mutate('theme name', edit('themes.json', lambda ts: [t['name'].update(en='Past & present') for t in ts if t['id'] == 'history']), [('Vienna · History', 'Vienna · Past & present')]),
    mutate('narration languages', edit(TOUR, lambda t: t['narration'].update(languages=['en', 'de', 'it'])), [('English, German<', 'English, German, Italian<'), ('Englisch, Deutsch<', 'Englisch, Deutsch, Italienisch<')]),
]
print(f'{len(results)} mutations, {sum(results)} passed, {len(results) - sum(results)} failed')
sys.exit(0 if all(results) else 1)
