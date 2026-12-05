"""Task 11 localization checks (used by generate.py for sources that keep their text under keys: content/copy/).

validate(cat)          -> errors for the key store: a text missing in a configured locale, placeholders that differ
                          between languages, plural forms the locale's rule needs, keys defined twice.
gate(cat, pages)       -> errors for rendered pages: text that is identical to the default-language page although no
                          content record or key declares it identical (English produced by code on a translated page).
usage(used, cat)       -> keys never read while rendering (report only: some keys belong to catalogue states that the
                          current content does not reach).
"""
import html, re
from fmt import PLURAL_CATEGORIES

PLACEHOLDER = re.compile(r'\{\{[A-Za-z_]\w*\}\}|(?<!\{)\{[a-z][^{}]*\}(?!\})')
BRACKET = re.compile(r'\[[a-z]+\]')          # catalogue/directory browser texts use [n], [q], [label]… (fill() in JS)
BRACKET_KEYS = ('cat.', 'dir.')
COUNT_TOKEN = re.compile(r'\{n[|}]|\[n\]')
# text that is the same in every language and may sit on a translated page without a record or key saying so
INVARIANT = re.compile(r'^[\W\d_]*$')         # numbers and punctuation only; named exceptions live in content/l10n.json


def is_v2(cat):
    return any(f.startswith('copy/') for f in getattr(cat, 'ui_files', {}).values())


def placeholders(text, key=''):
    vals = text.values() if isinstance(text, dict) else [text]
    found = {p for v in vals for p in PLACEHOLDER.findall(v) if not p.startswith('{ui:')}
    if key.startswith(BRACKET_KEYS):
        found |= {p for v in vals for p in BRACKET.findall(v)}
    return sorted(found - {'{n}', '[n]'})


def validate(cat):
    errs = []
    locs, default = cat.locs, cat.default_loc
    for k, f, first in getattr(cat, '_copy_dupes', []):
        errs.append(f'[ERROR] {f}: key {k!r} is already defined in {first}: one key, one record')
    items = []
    for key, entry in cat.ui.items():
        if not isinstance(entry, dict) or key.startswith('_'):
            continue
        if not any(l in entry for l in locs) and all(isinstance(v, dict) for v in entry.values()):
            items += [(f'{key}.{sub}', v) for sub, v in entry.items()]      # e.g. price.promotion.launch
        else:
            items.append((key, entry))
    for key, entry in items:
        where = cat.ui_files.get(key, cat.ui_files.get(key.rsplit('.', 1)[0], 'ui.json'))
        for loc in locs:
            if loc not in entry:
                errs.append(f'[ERROR] {where}: {key!r} has no {loc} text (every configured language needs its own)')
        if entry.get('claim'):
            continue
        ref = entry.get(default)
        for loc in locs:
            val = entry.get(loc)
            if val is None or ref is None:
                continue
            if placeholders(val, key) != placeholders(ref, key):
                errs.append(f'[ERROR] {where}: {key!r} {loc} placeholders {placeholders(val, key)} differ from {default} {placeholders(ref, key)}')
            if isinstance(val, dict):
                # a count text shows the number and needs every form of the rule; a text without the number only switches
                # between "none" and "some" (zero / other), e.g. press.cities
                counted = any(COUNT_TOKEN.search(v) for v in val.values())
                rule = cat.locales['locales'][loc].get('plural_rule', 'one_other')
                need = set(PLURAL_CATEGORIES[rule]) if counted else {'other'}
                allowed = set(PLURAL_CATEGORIES[rule]) | {'zero', 'other'}
                missing, extra = need - set(val), set(val) - allowed
                if missing:
                    errs.append(f'[ERROR] {where}: {key!r} {loc} needs plural forms {sorted(missing)} ({rule})')
                if extra:
                    errs.append(f'[ERROR] {where}: {key!r} {loc} has forms {sorted(extra)} that {rule} never selects')
    return errs


def _nodes(page):
    # decorative graphics hidden from assistive technology (the "AIR MAIL" postmark) are brand artwork, not copy
    page = re.sub(r'<script.*?</script>|<style.*?</style>|<svg class="mn-pm".*?</svg>', '', page, flags=re.S)
    out = [html.unescape(m).strip() for m in re.findall(r'>([^<>]+)<', page)]
    out += [html.unescape(m) for m in re.findall(r'\s(?:aria-label|alt|placeholder|title|data-offline)="([^"]*)"', page)]
    return [t for t in out if t and '{{' not in t]


def invariants(cat):
    """content/l10n.json "invariant": text that is the same in every language (names, legal citations, endonyms)."""
    import json
    for d in (cat.root, getattr(cat, 'base', None)):
        if d and (d / 'l10n.json').exists():
            return set(json.loads((d / 'l10n.json').read_text(encoding='utf-8')).get('invariant', []))
    return set()


def _declared_same(cat):
    """Texts a record or key gives identically in several languages (names, titles kept in the original)."""
    same, seen = set(), set()

    def walk(v):
        if isinstance(v, (dict, list)):
            if id(v) in seen:                  # derived fields (_tours, _page…) point back into other records
                return
            seen.add(id(v))
        if isinstance(v, dict):
            vals = [v[l] for l in cat.locs if isinstance(v.get(l), str)]
            if len(vals) > 1 and len(set(vals)) == 1:
                same.add(vals[0].strip())
            for k, x in v.items():
                if not str(k).startswith('_'):
                    walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str):
            same.add(v.strip())               # a record field without languages is a name (Staatsoper, Heldenplatz)
    for name, coll in vars(cat).items():          # every record collection, the UI texts and the language list
        if not name.startswith('_') and isinstance(coll, (dict, list)):
            walk(coll)
    return same | {t.upper() for t in same}      # postmark stamps print names in capitals (WIEN)


def gate(cat, rendered):
    """rendered: {page name: {loc: html}}. Errors for code-made text left in the default language."""
    errs, same = [], _declared_same(cat) | invariants(cat)

    def measure(t, loc):
        """Only numbers and the locale's own unit words ("1 h 30 min", "6.1 km"): a format, not untranslated text."""
        units = cat.locales['locales'][loc].get('units') or {}
        words = {w for pat in units.values() for w in re.sub(r'\{[^}]*\}', ' ', pat).replace('\u00a0', ' ').split()}
        rest = re.sub(r'[\d.,\s\u00a0–\-…]+', ' ', t).split()
        return bool(words) and all(w in words for w in rest)
    for name, by_loc in rendered.items():
        base = set(_nodes(by_loc.get(cat.default_loc, '')))
        for loc, page in by_loc.items():
            if loc == cat.default_loc:
                continue
            for t in sorted(set(_nodes(page)) & base):
                core = re.sub(r'^[\d\W_]+|[\d\W_]+$', '', t)        # "02 Lighthouse Steps": a numbered name
                parts = [x for x in re.split(r'\s*[,—–·:|/()]\s*', t) if x.strip()]   # "Kiyora, Asterra — Hermit Guide"
                if parts and all(x in same or x.upper() in same or not re.search(r'[A-Za-zÀ-ÿ]{2}', x) for x in parts):
                    continue
                if INVARIANT.match(t) or t in same or core in same or measure(t, loc) or not (re.search(r'[A-Za-zÀ-ÿ]{2}', t) or re.match(r'^[A-Za-z]\.\s?\d+$', t)):   # words, or "Q.05"
                    continue
                errs.append(f'[ERROR] {name} ({loc}): {t[:70]!r} is the {cat.default_loc} text: give it a key or a record translation')
    return errs


def usage(used, cat):
    return sorted(k for k, v in cat.ui.items() if isinstance(v, dict) and not k.startswith('_') and k not in used)
