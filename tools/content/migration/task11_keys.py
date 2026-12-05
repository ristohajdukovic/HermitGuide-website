#!/usr/bin/env python3
"""Task 11 one-off migration: static template text -> stable semantic translation keys (run once on next/).

Before Task 11, German template text was translated after rendering by exact English-string lookup (i18n/de.json,
tools/build.py translate_markup). Changing one English comma made the German disappear, and English text that also
existed in a content record was invisible to the untranslated-text report (/de/help/ showed "Companion listening").

This script walks every template, finds each whole text node, translatable attribute (aria-label, alt, placeholder,
title, data-offline, data-l), <title> and meta description, and replaces it with a directive:
  text      >[[hg:t:KEY]]<           attribute   ="[[hg:a:KEY]]"
The English text and the German text (from i18n/de.json) move to content/copy/<namespace>.json under a semantic key:
  common.<slug>                      text used by more than one template
  page.<template>.<slug>             one template's copy
  page.<template>.meta.<slug>        <title> / meta description
  page.<template>.a11y.<slug>        aria-label / alt / title attributes
An existing ui.json key with the same English *and* German text is reused (no duplicate record). Text that is the same
in every language (brand and proper names, legal citations, file formats; INVARIANT below) stays literal.

  python3 tools/content/migration/task11_keys.py [--root next] [--dry]

The report (JSON) lists migrated, reused, identical-in-German, untranslated, invariant and obsolete entries.
"""
import argparse, html, json, re, sys
from collections import OrderedDict, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATTRS = ('aria-label', 'alt', 'placeholder', 'title', 'data-offline', 'data-l')
A11Y = ('aria-label', 'alt', 'title')
# genuinely language-independent: names, legal references, formats, editorial placeholders that name a field
INVARIANT = {'App Store', 'Google Play', 'Facebook', 'Instagram', 'TikTok', 'HEX', 'JPG', 'SVG · PNG', 'FAQ', 'Deutsch',
             'Gewerbeordnung (GewO),', '[ATU00000000]', '[FN 000000x]', '[Handelsgericht Wien]', '[Name]', 'dsb.gv.at', 'ris.bka.gv.at',
             '§ 25 MedienG', '§ 5 ECG · § 14 UGB', '· App Store', '· Google Play', 'Caveat', 'Courier Prime',
             'Google Fonts', 'Hermit Guide', 'Impressum', 'WhatsApp', 'English'}
# English words that happen to be spelled the same in German: keys (another language needs its own text)
SAME_DE = {'Audio', 'Cookies', 'Organisation', 'Screenshots', 'Start', 'Support', 'Tickets'}
# template text that had no German at all before Task 11 (found by this migration)
NEW_DE = {'Companion listening': 'Gemeinsam hören'}
NS = {'pages/PM-Home.dc.html': 'home', 'pages/PM-Tours.dc.html': 'tours', 'pages/PM-Cities.dc.html': 'cities',
      'pages/PM-How.dc.html': 'how', 'pages/PM-Stories.dc.html': 'stories', 'pages/PM-FAQ.dc.html': 'help',
      'pages/PM-About.dc.html': 'about', 'pages/PM-Press.dc.html': 'press', 'pages/PM-Partner.dc.html': 'partners',
      'pages/PM-Contact.dc.html': 'contact', 'pages/PM-Privacy.dc.html': 'privacy', 'pages/PM-Terms.dc.html': 'terms',
      'pages/PM-Imprint.dc.html': 'imprint', 'pages/PM-GetApp.dc.html': 'getapp', 'tour.dc.html': 'tour',
      'destination.dc.html': 'destination', 'story.dc.html': 'story'}
STOP = {'a', 'an', 'the', 'and', 'or', 'of', 'to', 'in', 'on', 'for', 'with', 'is', 'are', 'it', 'you', 'your', 'we', 'our'}


def slug(text, n=5):
    words = re.findall(r'[a-z0-9]+', html.unescape(text).lower().replace('’', '').replace("'", ''))
    keep = [w for w in words if w not in STOP] or words or ['text']
    return '_'.join(keep[:n])


def candidates(tpl):
    """(kind, attr, core) for every translatable whole text node / attribute / title / meta description."""
    out = []
    parts = re.split(r'(<style.*?</style>|<script.*?</script>)', tpl, flags=re.S)
    for i in range(0, len(parts), 2):
        for m in re.finditer(r'>([^<>]+)<', parts[i]):
            out.append(('text', None, html.unescape(m.group(1)).strip()))
        for m in re.finditer(r'\s(%s)="([^"]*)"' % '|'.join(ATTRS), parts[i]):
            out.append(('attr', m.group(1), html.unescape(m.group(2))))
    m = re.search(r'<meta name="description" content="([^"]*)">', tpl)
    if m:
        out.append(('meta', 'description', html.unescape(m.group(1))))
    return out


def wanted(core):
    return bool(core) and '{{' not in core and '[[hg:' not in core and re.search(r'[A-Za-zÄÖÜäöüß]{2,}', core) and core not in INVARIANT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(ROOT / 'next'))
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    root = Path(a.root)
    de = json.loads((root / 'i18n/de.json').read_text(encoding='utf-8'))
    H = de['html']
    ui = json.loads((root / 'content/ui.json').read_text(encoding='utf-8'))
    pair = {}
    for k, v in ui.items():
        if isinstance(v, dict) and isinstance(v.get('en'), str) and isinstance(v.get('de'), str) and not v.get('claim'):
            pair.setdefault((v['en'], v['de']), k)
    tpls = {p.relative_to(root / 'templates').as_posix(): p.read_text(encoding='utf-8') for p in sorted((root / 'templates').rglob('*.dc.html'))}
    users = defaultdict(set)
    for name, t in tpls.items():
        for kind, attr, core in candidates(t):
            if wanted(core):
                users[core].add(name)
    report = {'migrated': {}, 'reused': {}, 'same_in_german': [], 'untranslated_before': [], 'en_conflicts': [],
              'invariant_kept': sorted(INVARIANT)}
    copy = defaultdict(OrderedDict)          # namespace file -> key -> {en, de}
    assigned = {}                           # (core, context) -> key
    taken = set(ui)

    def key_for(core, name, kind, attr):
        ctx = 'meta' if kind == 'meta' or (kind == 'text' and attr == 'title') else ('a11y' if attr in A11Y else '')
        if (core, ctx) in assigned:
            return assigned[(core, ctx)]
        if core in H:
            de_txt = H[core]
        elif core in SAME_DE:
            de_txt = core
            report['same_in_german'].append(core)
        elif core in NEW_DE:
            de_txt = NEW_DE[core]
            report['untranslated_before'].append({'en': core, 'de': de_txt, 'templates': sorted(users[core])})
        else:
            raise SystemExit(f'no German text for template text {core!r} in {name}: add it to NEW_DE or INVARIANT')
        if (core, de_txt) in pair:
            k = pair[(core, de_txt)]
            report['reused'][core] = k
        else:
            for (en, dd), kk in pair.items():
                if en == core and dd != de_txt:
                    report['en_conflicts'].append({'en': core, 'template_de': de_txt, 'ui_key': kk, 'ui_de': dd})
            shared = len(users[core]) > 1
            ns = 'common' if shared else NS[name]
            base = ('common' if shared else f'page.{ns}') + (f'.{ctx}' if ctx else '') + '.' + slug(core)
            k, i = base, 2
            while k in taken:
                k, i = f'{base}_{i}', i + 1
            taken.add(k)
            copy[ns][k] = {'en': core, 'de': de_txt}
            report['migrated'][k] = core
        assigned[(core, ctx)] = k
        return k

    for name, t in tpls.items():
        def text_node(m, name=name):
            raw = m.group(1)
            s = html.unescape(raw)
            core = s.strip()
            if not wanted(core):
                return m.group(0)
            ctx_title = m.string[max(0, m.start() - 7):m.start() + 1].endswith('<title>')
            k = key_for(core, name, 'text', 'title' if ctx_title else None)
            lead, trail = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
            return '>' + lead + f'[[hg:t:{k}]]' + trail + '<'

        def attr_node(m, name=name):
            core = html.unescape(m.group(2))
            if not wanted(core):
                return m.group(0)
            return f' {m.group(1)}="[[hg:a:{key_for(core, name, "attr", m.group(1))}]]"'
        parts = re.split(r'(<style.*?</style>|<script.*?</script>)', t, flags=re.S)
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(r'>([^<>]+)<', text_node, parts[i])
            parts[i] = re.sub(r'\s(%s)="([^"]*)"' % '|'.join(ATTRS), attr_node, parts[i])
        t = ''.join(parts)
        t = re.sub(r'<meta name="description" content="([^"]*)">',
                   lambda m: m.group(0) if not wanted(html.unescape(m.group(1))) else
                   f'<meta name="description" content="[[hg:a:{key_for(html.unescape(m.group(1)), name, "meta", "description")}]]">', t)
        tpls[name] = t
    used = set(report['migrated'].values()) | set(report['reused'])
    report['obsolete_de_json'] = sorted(k for k in H if k not in used)
    report['counts'] = {'de_json_html_before': len(H), 'de_json_js_before': len(de['js']),
                        'migrated_new_keys': len(report['migrated']), 'reused_ui_keys': len(report['reused']),
                        'same_in_german_keys': len(report['same_in_german']), 'untranslated_before': len(report['untranslated_before']),
                        'obsolete_de_json_html': len(report['obsolete_de_json'])}
    print(json.dumps(report['counts'], indent=1))
    if a.dry:
        return
    (root / 'content/copy').mkdir(exist_ok=True)
    doc = {'_doc': 'Task 11: page copy of the static templates under stable semantic keys (same format as ui.json). '
                   'Edit the English and German texts here; templates refer to them as [[hg:t:KEY]] (text) or [[hg:a:KEY]] (attribute).'}
    for ns, entries in copy.items():
        (root / f'content/copy/{ns}.json').write_text(json.dumps({**doc, **entries}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name, t in tpls.items():
        (root / 'templates' / name).write_text(t, encoding='utf-8')
    out = ROOT / 'reports/task11/migration.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('written', out)


if __name__ == '__main__':
    main()
