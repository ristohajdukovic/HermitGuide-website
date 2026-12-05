"""Locale-aware formatting for content values (prices, distances, durations, lists, plurals, number words).

All formats are configured in content/locales.json and content/currencies.json; nothing here knows a product fact.
"""


# CLDR-style plural categories per rule (integers only; the site has no fractional counts). Each rule has a JavaScript twin
# (PLURAL_RULES_JS, used by the runtime strings of every page, render.py js_runtime); a test checks they agree for 0–1000.
PLURAL_RULES = {
    'one_other': lambda n: 'one' if n == 1 else 'other',                        # English, German, Dutch, Swedish, Italian…
    'one_few_other': lambda n: ('one' if n % 10 == 1 and n % 100 != 11 else     # e.g. Montenegrin, Croatian, Serbian
                                'few' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'other'),
    'one_few_many_other': lambda n: ('one' if n == 1 else                       # e.g. Polish (integers: "other" is unused)
                                     'few' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'many'),
    'zero_one_two_few_many_other': lambda n: ('zero' if n == 0 else 'one' if n == 1 else 'two' if n == 2 else   # e.g. Arabic
                                              'few' if 3 <= n % 100 <= 10 else 'many' if 11 <= n % 100 <= 99 else 'other'),
}
PLURAL_RULES_JS = {
    'one_other': "(n) => n === 1 ? 'one' : 'other'",
    'one_few_other': "(n) => n % 10 === 1 && n % 100 !== 11 ? 'one' : [2, 3, 4].includes(n % 10) && ![12, 13, 14].includes(n % 100) ? 'few' : 'other'",
    'one_few_many_other': "(n) => n === 1 ? 'one' : [2, 3, 4].includes(n % 10) && ![12, 13, 14].includes(n % 100) ? 'few' : 'many'",
    'zero_one_two_few_many_other': "(n) => n === 0 ? 'zero' : n === 1 ? 'one' : n === 2 ? 'two' : n % 100 >= 3 && n % 100 <= 10 ? 'few' : n % 100 >= 11 && n % 100 <= 99 ? 'many' : 'other'",
}
# the categories a count text must provide in a language with that rule (integers 0–1000 reach exactly these)
PLURAL_CATEGORIES = {r: sorted({f(n) for n in range(0, 1001)}) for r, f in PLURAL_RULES.items()}


class Formatter:
    def __init__(self, locales, currencies, languages):
        self.locales = locales          # {'en': {...}, 'de': {...}}
        self.currencies = currencies    # {'EUR': {'symbol': '€', 'minor_digits': 2, 'pattern': '{symbol}{amount}'}}
        self.languages = languages      # narration-language vocabulary

    def L(self, loc):
        return self.locales[loc]

    # numbers -------------------------------------------------------------------------------------------------------
    def number(self, value, loc, decimals=0):
        cfg = self.L(loc)
        s = f'{value:,.{decimals}f}'
        return s.replace(',', '\x00').replace('.', cfg['decimal']).replace('\x00', cfg['group'])

    def word(self, n, loc, cap=False):
        """Number word for small counts ("five"); any count without a word falls back to digits (21, 100, 500)."""
        words = self.L(loc)['number_words']
        w = words[n] if 0 <= n < len(words) else self.number(n, loc)
        return w[:1].upper() + w[1:] if cap else w

    def plural(self, n, forms, loc):
        """Pick a plural form. forms: {'zero'?, 'one', 'few'?, 'many'?, 'other'}. The locale's "plural_rule" names a rule in
        PLURAL_RULES; a new language with more categories adds its rule there and the extra forms in ui.json."""
        if n == 0 and 'zero' in forms:          # optional explicit wording for an empty count, in any language
            return forms['zero']
        cat = PLURAL_RULES[self.L(loc).get('plural_rule', 'one_other')](n if n is not None else 0)
        # Task 11: validation (model.py) requires every category of the rule in Task 11 sources; older sources fall back
        return forms.get(cat, forms['other'])

    # money ---------------------------------------------------------------------------------------------------------
    def money(self, amount_minor, currency, loc, trim=False):
        c = self.currencies[currency]
        digits = c['minor_digits']
        value = amount_minor / (10 ** digits) if digits else amount_minor
        if trim and digits and amount_minor % (10 ** digits) == 0:
            digits = 0
        amount = self.number(value, loc, digits)
        pattern = c.get('pattern_by_locale', {}).get(loc, c['pattern'])
        return pattern.format(symbol=c['symbol'], amount=amount)

    # distance and duration -----------------------------------------------------------------------------------------
    # Task 11: a locale with "units" (locales.json) formats every measure from its own patterns, with a no-break space
    # between number and unit; older sources keep the earlier built-in output.
    def U(self, loc):
        return self.L(loc).get('units')

    def distance(self, metres, loc):
        u = self.U(loc)
        if metres < 1000:
            return u['m'].format(n=self.number(metres, loc)) if u else f'{self.number(metres, loc)} m'
        return u['km'].format(n=self.number(metres / 1000, loc, 1)) if u else f'{self.number(metres / 1000, loc, 1)} km'

    def minutes(self, m, loc):
        """Estimated time of a walk ("1 h 30 min" / "1 Std. 30 Min."). The stored minutes never change."""
        h, mm = divmod(m, 60)
        u = self.U(loc)
        if u:
            return u['hm'].format(h=h, m=mm) if h and mm else u['h'].format(h=h) if h else u['min'].format(m=mm)
        if not h:
            return self.L(loc)['minutes_pattern'].format(m=mm)
        return f'{h} h {mm:02d}' if mm else f'{h} h'

    def minutes_range(self, lo, hi, loc):
        u = self.U(loc)
        if lo == hi:
            return self.minutes(lo, loc)
        if u and hi <= 60:                # both within the hour: one unit ("45–60 min" / "45–60 Min.")
            return u['min_range'].format(lo=lo, hi=hi)
        if u and lo % 60 and hi % 60 and lo >= 60 and 'hm_open' in u:    # "1 h 30 – 2 h 30 min": the unit once, at the end
            return u['range'].format(lo=u['hm_open'].format(h=lo // 60, m=lo % 60), hi=self.minutes(hi, loc))
        return u['range'].format(lo=self.minutes(lo, loc), hi=self.minutes(hi, loc)) if u else f'{self.minutes(lo, loc)} – {self.minutes(hi, loc)}'

    def audio(self, seconds, loc):
        """Measured playing time of a recording ("54 min 8 s" / "54 Min. 8 Sek."): never mixed up with a walk's time,
        the label next to it names which one it is (glossary: estimated duration / listening time)."""
        u = self.U(loc)
        m, s = divmod(seconds, 60)
        h, mm = divmod(m, 60)
        parts = ([u['h'].format(h=h)] if h else []) + ([u['min'].format(m=mm)] if mm or h else []) + ([u['s'].format(s=s)] if s else [])
        return ' '.join(parts)

    def date(self, iso, loc):
        """A calendar date from an ISO date ("5 December 2026" / "5. Dezember 2026"), from the locale's month names."""
        from datetime import date as _d
        d = _d.fromisoformat(iso)
        cfg = self.L(loc)
        return cfg['date_pattern'].format(d=d.day, month=cfg['months'][d.month - 1], y=d.year)

    # lists ---------------------------------------------------------------------------------------------------------
    def join(self, items, loc, style='and'):
        items = list(items)
        if style == 'comma':
            return ', '.join(items)
        if style == 'dot':
            return ' · '.join(items)
        if len(items) <= 1:
            return ''.join(items)
        return ', '.join(items[:-1]) + self.L(loc)['list_and'] + items[-1]

    def language(self, lang_id, loc):
        return self.languages[lang_id]['name'][loc]
