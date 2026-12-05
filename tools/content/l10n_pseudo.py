#!/usr/bin/env python3
"""Task 11: a third website language for tests only: pseudo-localization ("xx"), never published.

    python3 tools/content/l10n_pseudo.py CONTENT OUT [--drop KEY]

Copies a content directory to OUT and adds the locale "xx" to locales.json and to every localized text: the English
text with accented letters, about 50 % longer (German runs ~30 % longer than English) and marked ⟦…⟧, placeholders kept. It differs from English and German
in every way a real language can:
  plural rule   one_few_many_other (Polish-like: 1 / 2–4, 22–24 / 5–21, 25…), so count texts need three forms
  numbers       decimal comma, no-break-space thousands; dates "d.month.y"; units "{m}ʹ" style patterns
  word order    count texts put the number last ("⟦stöps⟧: 5")
  speech        pl-PL (the audio demo must use the page's language, not English)
Nothing about xx is in the rendering code: if the site builds in xx, a new language needs no code change.
--drop KEY removes xx from one ui/copy key (the missing-translation test).
"""
import argparse, json, re, shutil
from pathlib import Path

ACC = str.maketrans('aceinorsuyAEIOUCSZ', 'àçéîñöŕšûýÀÉÎÖÛÇŠŽ')
KEEP = re.compile(r'(\{\{[^}]*\}\}|\{[^{}]*\}|\[[a-z]+\]|%[a-z]+%|<[^>]+>|&[a-z#0-9]+;|https?://\S+|\S+@\S+)')


def pseudo(text, last_number=False):
    parts = KEEP.split(text)
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append(p)
        else:
            out.append(re.sub(r'([A-Za-z]+)', lambda m: m.group(1).translate(ACC) + ('~' * ((len(m.group(1)) + 1) // 2)), p))
    s = ''.join(out)
    if last_number and re.match(r'^\{n\}\s', s):              # different word order: the number at the end
        s = s.replace('{n} ', '', 1) + ': {n}'
    return '⟦' + s + '⟧' if s.strip() else s


def forms(d, counted):
    """xx plural forms from the English ones: one / few / many (+ zero when English has one)."""
    one, other = d.get('one', d.get('other')), d.get('other', d.get('one'))
    if not counted:                                          # a none/some switch keeps its shape
        return {k: pseudo(v) for k, v in d.items()}
    mark = lambda t, m: t[:-1] + m + '⟧' if t.endswith('⟧') else t       # which form was picked shows in the text
    out = {'one': pseudo(one, True), 'few': mark(pseudo(other, True), '₣'), 'many': mark(pseudo(other, True), '₥'), 'other': pseudo(other, True)}
    if 'zero' in d:
        out['zero'] = pseudo(d['zero'])
    return out


def extend(v):
    if isinstance(v, dict):
        en = v.get('en')
        localized = 'de' in v and (isinstance(en, (str, list)) or isinstance(en, dict) and all(isinstance(x, str) for x in en.values()))
        if localized and 'xx' not in v:
            if isinstance(en, str):
                v['xx'] = pseudo(en)
            elif isinstance(en, dict) and all(isinstance(x, str) for x in en.values()):
                counted = any(re.search(r'\{n[|}]|\[n\]', x) for x in en.values()) or set(en) <= {'zero', 'one', 'other'} and 'one' in en
                plural = set(en) <= {'zero', 'one', 'few', 'many', 'other'}
                v['xx'] = forms(en, counted) if plural else {k: pseudo(x) for k, x in en.items()}
            elif isinstance(en, list):
                v['xx'] = [pseudo(x) if isinstance(x, str) else x for x in en]
        for k, x in list(v.items()):
            if not localized or k not in ('en', 'de', 'xx'):
                extend(x)
    elif isinstance(v, list):
        for x in v:
            extend(x)


def locale_cfg(cfg):
    nb = ' '
    cfg['order'].append('xx')
    cfg['locales']['xx'] = {
        'name': 'Pseudo', 'native_name': 'Ψeudö', 'code': 'XX', 'prefix': '/xx', 'og_locale': 'xx_XX', 'speech': 'pl-PL',
        'decimal': ',', 'group': nb, 'list_and': ' ëť ', 'minutes_pattern': '{m}ʹ',
        'number_words': [pseudo(w)[1:-1] for w in cfg['locales']['en']['number_words']],
        'months': [pseudo(m)[1:-1] for m in cfg['locales']['en'].get('months', 'January February March April May June July August September October November December'.split())],
        'date_pattern': '{d}.{month}.{y}', 'plural_rule': 'one_few_many_other',
        'units': {'m': '{n}' + nb + 'ɱ', 'km': '{n}' + nb + 'ķɱ', 'min': '{m}ʹ', 'h': '{h}ʰ', 'hm': '{h}ʰ{m}ʹ', 's': '{s}ʺ',
                  'min_range': '{lo}ʹ…{hi}ʹ', 'range': '{lo} … {hi}', 'hm_open': '{h}ʰ{m}'},
    }
    return cfg


def make(content, out, drop=None):
    content, out = Path(content), Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(content, out)
    for f in sorted(out.rglob('*.json')):
        if 'media' in f.parts:
            continue
        d = json.loads(f.read_text(encoding='utf-8'))
        if f.name == 'locales.json' and 'locales' in d:
            d = locale_cfg(d)
        else:
            extend(d)
            if drop and isinstance(d, dict) and drop in d and isinstance(d[drop], dict):
                d[drop].pop('xx', None)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('content')
    ap.add_argument('out')
    ap.add_argument('--drop')
    a = ap.parse_args()
    print(make(a.content, a.out, a.drop))
