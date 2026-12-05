#!/usr/bin/env python3
"""Counts and currency formatting in every locale: 0, 1, 2, 20, 21, 100, 500 never fail and never print a missing word.

  python3 tools/content/tests/test_counts.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
from model import Catalog          # noqa: E402
from fmt import Formatter, PLURAL_RULES  # noqa: E402
from render import Renderer        # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
cat = Catalog(CONTENT)
fmt = Formatter(cat.locales['locales'], cat.currencies, cat.languages)
cat.links, cat.static_link = {}, (lambda n: n)
res = []
COUNTS = (0, 1, 2, 20, 21, 100, 500)
KEYS = ('count.stops', 'count.stories', 'count.tours', 'count.coming', 'count.detours', 'dest.lead.available', 'dest.lead.soon',
        'dest.lead.soon_only', 'dest.stories_lead', 'route.heading.most', 'entitlement.devices_included', 'preview.first_stops')
expect = {('en', 21, 'dest.lead.soon_only'): '21 tours on the way.', ('de', 21, 'dest.lead.soon_only'): '21 Touren folgen.',
          ('en', 500, 'count.stops'): '500 stops', ('de', 500, 'count.stops'): '500 Stationen',
          # Task 11 wording: "available now" / "jetzt verfügbar" (glossary); same count word, same check
          ('en', 20, 'dest.lead.available'): 'Twenty tours available now' if (CONTENT / 'copy').is_dir() else 'Twenty tours today',
          ('de', 20, 'dest.lead.available'): 'Zwanzig Touren jetzt verfügbar' if (CONTENT / 'copy').is_dir() else 'Zwanzig Touren heute',
          ('en', 100, 'dest.stories_lead'): '100 of the stories you hear on the way, between the landmarks.',
          ('en', 1, 'count.stops'): '1 stop', ('de', 1, 'count.tours'): '1 Tour', ('en', 0, 'count.tours'): '0 tours'}
for loc in cat.locs:
    r = Renderer(cat, fmt, loc, {})
    for n in COUNTS:
        for key in KEYS:
            try:
                out = r.ui(key, n=n, stops='', stories='')
                ok = str(n) in out or fmt.word(n, loc) in out.lower() or (n == 1 and re.search(r'\b(one|eine?|erste station|first stop|1)\b', out.lower()))
                ok = ok and '{' not in out and 'None' not in out
                if (loc, n, key) in expect:
                    ok = ok and out == expect[(loc, n, key)]
                res.append((f'{loc} {key} n={n}', bool(ok), out))
            except Exception as e:      # noqa: BLE001
                res.append((f'{loc} {key} n={n}', False, repr(e)))
    for n in COUNTS:
        w = fmt.word(n, loc, cap=True)
        res.append((f'{loc} number word fallback n={n}', (n > 20 and w == fmt.number(n, loc)) or (n <= 20 and w.isalpha()), w))
money = [('en', 699, 'EUR', '€6.99'), ('de', 699, 'EUR', '6,99 €'), ('en', 1000, 'EUR', '€10.00'), ('de', 123456, 'EUR', '1.234,56 €'),
         ('en', 1200, 'JPY', '¥1,200'), ('de', 1200, 'JPY', '1.200 ¥'), ('en', 29000, 'CZK', '290.00 Kč'), ('de', 29000, 'CZK', '290,00 Kč'),
         ('en', 1490, 'CHF', 'CHF 14.90'), ('de', 1490, 'CHF', '14,90 CHF')]
for loc, amt, cur, want in money:
    got = fmt.money(amt, cur, loc)
    res.append((f'money {loc} {cur} {amt}', got == want, got))
res.append(('under-filter label trims zero cents (de)', fmt.money(1000, 'EUR', 'de', trim=True) == '10 €', fmt.money(1000, 'EUR', 'de', trim=True)))
bcs = [PLURAL_RULES['one_few_other'](n) for n in (1, 2, 5, 11, 21, 22, 25, 101, 500)]
res.append(('example rule one/few/other (for a future BCS locale)', bcs == ['one', 'few', 'other', 'other', 'one', 'few', 'other', 'one', 'other'], str(bcs)))
w = max(len(n) for n, _, _ in res)
bad = [(n, o) for n, ok, o in res if not ok]
for n, o in bad:
    print(f'FAIL  {n.ljust(w)}  {o}')
print(f'{len(res)} checks, {len(res) - len(bad)} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)
