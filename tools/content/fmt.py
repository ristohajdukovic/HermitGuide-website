"""Locale-aware formatting for content values (prices, distances, durations, lists, plurals, number words).

All formats are configured in content/locales.json and content/currencies.json; nothing here knows a product fact.
"""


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
        words = self.L(loc)['number_words']
        w = words[n] if 0 <= n < len(words) else self.number(n, loc)
        return w[:1].upper() + w[1:] if cap else w

    def plural(self, n, forms, loc):
        """forms: {'one': ..., 'other': ...} (CLDR categories; en and de use one/other)."""
        cat = 'one' if n == 1 else 'other'
        return forms.get(cat, forms.get('other'))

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
