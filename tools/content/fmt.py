"""Locale-aware formatting for content values (prices, distances, durations, lists, plurals, number words).

All formats are configured in content/locales.json and content/currencies.json; nothing here knows a product fact.
"""


# CLDR-style plural categories per rule (integers only; the site has no fractional counts)
PLURAL_RULES = {
    'one_other': lambda n: 'one' if n == 1 else 'other',                        # English, German
    'one_few_other': lambda n: ('one' if n % 10 == 1 and n % 100 != 11 else     # e.g. Montenegrin, Croatian, Serbian
                                'few' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'other'),
}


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
    def distance(self, metres, loc):
        if metres < 1000:
            return f'{self.number(metres, loc)} m'
        return f'{self.number(metres / 1000, loc, 1)} km'

    def minutes(self, m, loc):
        h, mm = divmod(m, 60)
        if not h:
            return self.L(loc)['minutes_pattern'].format(m=mm)
        return f'{h} h {mm:02d}' if mm else f'{h} h'

    def minutes_range(self, lo, hi, loc):
        return self.minutes(lo, loc) if lo == hi else f'{self.minutes(lo, loc)} – {self.minutes(hi, loc)}'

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
