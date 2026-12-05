#!/usr/bin/env python3
"""Task 07: Tours catalogue, search, filtering and discovery.

Part 1 runs the catalogue engine (components/catalogue/*.js) on a synthetic data set built for the rules: OR within a
family, AND across families and with the search term, contextual facet counts, duration boundaries 59/60/120/121,
narration languages, currencies, sorting, availability sections, the URL contract, conflicts and chips.
Part 2 generates the real and the fixture catalogue and checks the data and the markup the page carries.
Part 3 builds catalogues of 0, 1, 6, 24 and 80 tours from the fixtures and checks results and counts.

  python3 tools/content/tests/test_task07.py
"""
import copy, json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/content'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402
import catalogue_engine as ce  # noqa: E402

CONTENT = ROOT / ('next/content' if (ROOT / 'next/content').exists() else 'src/content')
TEMPLATES = ROOT / ('next/templates' if (ROOT / 'next/templates').exists() else 'src/templates')
FIX = ROOT / 'fixtures/content'
res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), str(detail)[:160]))


# ------------------------------------------------------------------------------------------------ 1. engine rules
def tour(i, tid, av='available', city='vienna', country='austria', themes=('history',), modes=(), langs=(), price=None, preview=False, text=''):
    return {'id': tid, 'slug': tid, 'i': i, 'av': av, 'ord': i, 'title': tid, 'country': country, 'city': city, 'themes': list(themes),
            'modes': [list(m) for m in modes], 'langs': list(langs), 'price': price or {'k': 'unannounced'}, 'preview': preview,
            'page': av != 'coming_soon', 'text': text or tid}


EUR = lambda m: {'k': 'announced', 'cur': 'EUR', 'minor': m}
SYN_TOURS = [
    tour(0, 'a', modes=[('short', 59)], langs=['en'], price=EUR(699), preview=True, text='Alpha Wien Vienna Austria Österreich History'),
    tour(1, 'b', themes=('history', 'food'), modes=[('short', 60)], langs=['en', 'de'], price=EUR(1500), text='Bravo café Vienna'),
    tour(2, 'c', themes=('food',), modes=[('balanced', 120)], text='Charlie Kraków market'),
    tour(3, 'd', city='zurich', country='switzerland', themes=('music',), modes=[('full', 121)], langs=['en', 'de', 'fr', 'it'],
         price={'k': 'announced', 'cur': 'CHF', 'minor': 1490}, text='Delta Zürich Switzerland Schweiz'),
    tour(4, 'e', themes=('food',), price={'k': 'free', 'cur': 'EUR', 'minor': 0}, text='Echo free walk'),
    tour(5, 'f', av='coming_soon', themes=('history',), text='Foxtrot upcoming'),
    tour(6, 'g', av='temporarily_unavailable', modes=[('short', 90), ('balanced', 120), ('full', 150)], langs=['en', 'de'], price=EUR(699),
         preview=True, text='Golf Imperial Vienna'),
    tour(7, 'h', city='kyoto', country='japan', themes=('history',), modes=[('short', 45), ('balanced', 95)], langs=['en'],
         price={'k': 'announced', 'cur': 'JPY', 'minor': 980}, text='Hotel Kyoto Japan'),
]
SYN = {
    'tours': SYN_TOURS,
    'fam': {
        'country': [{'id': x, 'label': x.title()} for x in ('austria', 'switzerland', 'japan')],
        'city': [{'id': 'vienna', 'label': 'Vienna', 'country': 'austria'}, {'id': 'zurich', 'label': 'Zürich', 'country': 'switzerland'},
                 {'id': 'kyoto', 'label': 'Kyoto', 'country': 'japan'}],
        'theme': [{'id': x, 'label': x.title()} for x in ('history', 'food', 'music')],
        'duration': [{'id': 'under-60', 'label': '<1h', 'min': 0, 'max': 59}, {'id': '60-120', 'label': '1-2h', 'min': 60, 'max': 120},
                     {'id': 'over-120', 'label': '>2h', 'min': 121, 'max': None}],
        'language': [{'id': x, 'label': x} for x in ('en', 'de', 'fr', 'it')],
        'price': [{'id': 'free', 'label': 'Free'}, {'id': 'preview', 'label': 'Preview'}, {'id': 'unannounced', 'label': 'TBA'}],
        'availability': [{'id': 'available', 'label': 'Available'}, {'id': 'coming-soon', 'label': 'Soon'}, {'id': 'unavailable', 'label': 'Paused'}],
    },
    'cur': {
        'EUR': {'label': 'EUR', 'digits': 2, 'bands': [{'id': 'eur-lt10', 'lo': 0, 'hi': 1000, 'label': '<10'}, {'id': 'eur-10-20', 'lo': 1000, 'hi': 2000, 'label': '10-20'},
                                                       {'id': 'eur-gte20', 'lo': 2000, 'hi': None, 'label': '>=20'}]},
        'CHF': {'label': 'CHF', 'digits': 2, 'bands': [{'id': 'chf-lt10', 'lo': 0, 'hi': 1000, 'label': '<10'}, {'id': 'chf-10-20', 'lo': 1000, 'hi': 2000, 'label': '10-20'},
                                                       {'id': 'chf-gte20', 'lo': 2000, 'hi': None, 'label': '>=20'}]},
        'JPY': {'label': 'JPY', 'digits': 0, 'bands': [{'id': 'jpy-lt1000', 'lo': 0, 'hi': 1000, 'label': '<1000'}, {'id': 'jpy-gte1000', 'lo': 1000, 'hi': None, 'label': '>=1000'}]},
    },
    'modes': {'short': 'Short', 'balanced': 'Balanced', 'full': 'Full'}, 'minutes': {},
    'labels': {'chip.search': 'Search: “[q]”', 'chip.sort': 'Sort: [label]'},
    'fams': {}, 'sorts': {'rec': 'Rec', 'price-asc': 'P+', 'price-desc': 'P-', 'short': 'S', 'long': 'L'}, 'page': 12, 'soonPage': 6,
}

ENGINE_TESTS = r'''
const C = HG_CAT, R = [];
const ok = (name, cond, detail) => R.push([name, !!cond, detail === undefined ? '' : JSON.stringify(detail)]);
const st = (o) => { const s = C.empty(); Object.keys(o || {}).forEach((k) => { if (k in s.f) s.f[k] = o[k]; else s[k] = o[k]; }); return s; };
const ids = (s) => D.tours.filter((t) => C.matches(t, s)).map((t) => t.id).sort().join('');
const D = HG_CATDATA;
// duration: any mode in range, boundaries 59/60/120/121, unknown never
ok('duration under-60 = modes 45 and 59', ids(st({ duration: ['under-60'] })) === 'ah', ids(st({ duration: ['under-60'] })));
ok('duration 60-120 includes 60 and 120 (and 90/95)', ids(st({ duration: ['60-120'] })) === 'bcgh', ids(st({ duration: ['60-120'] })));
ok('duration over-120 starts at 121 (and 150)', ids(st({ duration: ['over-120'] })) === 'dg', ids(st({ duration: ['over-120'] })));
ok('unknown duration never matches a range', ['under-60', '60-120', 'over-120'].every((d) => ids(st({ duration: [d] })).indexOf('e') === -1 && ids(st({ duration: [d] })).indexOf('f') === -1));
const g = D.tours.find((t) => t.id === 'g');
ok('a tour with 90/120/150 matches 60-120 and over-120 but not under-60', C.matches(g, st({ duration: ['60-120'] })) && C.matches(g, st({ duration: ['over-120'] })) && !C.matches(g, st({ duration: ['under-60'] })));
ok('two duration ranges: OR, the tour counted once', C.results(st({ duration: ['60-120', 'over-120'] })).total === 5);
ok('matching modes shown for the active range', JSON.stringify(C.matchedModes(g, st({ duration: ['60-120'] }))) === JSON.stringify([['short', 90], ['balanced', 120]]), C.matchedModes(g, st({ duration: ['60-120'] })));
ok('no matching-mode hint without a duration filter', C.matchedModes(g, st({})).length === 0);
// narration language
ok('language: one language (fr)', ids(st({ language: ['fr'] })) === 'd');
ok('language: tour with two languages matches each', ids(st({ language: ['de'] })) === 'bdg');
ok('language: several selected = OR', ids(st({ language: ['fr', 'de'] })) === 'bdg');
ok('language: unknown narration never matches', ['en', 'de', 'fr', 'it'].every((l) => !/[cef]/.test(ids(st({ language: [l] })))));
// theme OR, family AND, search AND
ok('theme OR (history, food); a multi-theme tour appears once', C.results(st({ theme: ['history', 'food'] })).total === 7 && ids(st({ theme: ['history', 'food'] })) === 'abcefgh');
ok('AND across families (food + language de)', ids(st({ theme: ['food'], language: ['de'] })) === 'b');
ok('search restricts further (history + "vienna")', ids(st({ theme: ['history'], q: 'vienna' })) === 'abg');
ok('search: accents, case and spaces ignored ("  ZURICH ")', ids(st({ q: '  ZURICH ' })) === 'd');
ok('search: "krakow" finds Kraków, "cafe" finds café', ids(st({ q: 'krakow' })) === 'c' && ids(st({ q: 'CAFE' })) === 'b');
ok('search: every word must match', ids(st({ q: 'imperial vienna' })) === 'g' && ids(st({ q: 'imperial kyoto' })) === '');
ok('search: German names (Österreich, oesterreich-free)', ids(st({ q: 'osterreich' })) === 'a');
// facets = the same matching as the results; no double counting
const states = [st({}), st({ theme: ['history'] }), st({ language: ['en'], q: 'vienna' }), st({ duration: ['60-120'], availability: ['available'] }),
                st({ city: ['vienna', 'kyoto'], price: ['preview'] }), st({ cur: 'EUR', price: ['eur-lt10', 'free'] }), st({ q: 'zz-nothing' })];
let facetOk = true, bad = [];
states.forEach((s) => {
  const fac = C.facets(s);
  C.FAMS.forEach((f) => fac[f].forEach((o) => {
    const alt = JSON.parse(JSON.stringify(s)); alt.f[f] = [o.id];
    const n = C.results(alt).total;
    if (n !== o.n) { facetOk = false; bad.push([f, o.id, o.n, n]); }
  }));
});
ok('every facet count equals the results that option would give (7 states)', facetOk, bad.slice(0, 3));
ok('results count each tour once (theme facet sum > total, results = unique)', C.facets(st({})).theme.reduce((a, o) => a + o.n, 0) === 9 && C.results(st({})).total === 8);
const r0 = C.results(st({}));
ok('total / available / temporarily unavailable / coming soon', r0.total === 8 && r0.nAv === 6 && r0.nPaused === 1 && r0.nSoon === 1, [r0.total, r0.nAv, r0.nPaused, r0.nSoon]);
ok('coming soon and paused kept out of the available section', r0.available.every((t) => t.av === 'available') && r0.soon[0].id === 'f' && r0.paused[0].id === 'g');
// price
ok('free = explicitly free tours only', ids(st({ price: ['free'] })) === 'e');
ok('free preview = paid tours with a preview (not free tours)', ids(st({ price: ['preview'] })) === 'ag');
ok('price not announced', ids(st({ price: ['unannounced'] })) === 'cf');
ok('EUR under 10 (699 twice), never another currency', ids(st({ price: ['eur-lt10'] })) === 'ag');
ok('CHF 14.90 in the CHF 10–20 band, not in EUR 10–20', ids(st({ price: ['chf-10-20'] })) === 'd' && ids(st({ price: ['eur-10-20'] })) === 'b');
ok('JPY 980 under ¥1,000 (no minor units)', ids(st({ price: ['jpy-lt1000'] })) === 'h');
ok('several currencies: no scope until one is chosen', C.scope(st({})) === '' && !C.priceSortable(st({})) && C.scope(st({ cur: 'CHF' })) === 'CHF');
ok('facets: price bands only of the chosen currency', C.facets(st({ cur: 'JPY' })).price.filter((o) => o.band).map((o) => o.id).join() === 'jpy-lt1000,jpy-gte1000');
ok('choosing another currency removes ranges of the old one', JSON.stringify(C.toggle(st({ cur: 'EUR', price: ['eur-lt10', 'free'] }), 'currency', 'CHF').f.price) === '["free"]');
ok('currency facet = what the catalogue shows after choosing it (free and unpriced tours stay)', JSON.stringify(C.facets(st({})).currency.map((o) => [o.id, o.n])) === JSON.stringify([['EUR', 6], ['CHF', 4], ['JPY', 4]]), C.facets(st({})).currency.map((o) => [o.id, o.n]));
// sorting
const order = (s) => C.results(s).available.map((t) => t.id).join('');
ok('recommended = editorial order', order(st({})) === 'abcdeh');
ok('price sort without a currency keeps the editorial order', order(st({ sort: 'price-asc' })) === 'abcdeh');
ok('price low→high in EUR: free first, unannounced last, other currencies left out', order(st({ sort: 'price-asc', cur: 'EUR' })) === 'eabc', order(st({ sort: 'price-asc', cur: 'EUR' })));
ok('price high→low in EUR: unannounced still last', order(st({ sort: 'price-desc', cur: 'EUR' })) === 'baec', order(st({ sort: 'price-desc', cur: 'EUR' })));
ok('shortest: by shortest mode, unknown last', order(st({ sort: 'short' })) === 'habcde', order(st({ sort: 'short' })));
ok('longest: by longest mode, unknown last', order(st({ sort: 'long' })) === 'dchbae', order(st({ sort: 'long' })));
ok('ties keep the editorial order (stable)', (() => { const x = st({ sort: 'price-asc', cur: 'EUR' }); return C.sortList(D.tours.filter((t) => t.price.minor === 699), x).map((t) => t.id).join('') === 'ag'; })());
// URL contract
const p = C.parse('?city=vienna,kyoto,vienna&theme=history&q=%20%20Z%C3%BCrich%20%20&sort=price-asc&currency=eur&foo=1&font=one&city=x');
ok('parse: comma lists, duplicates dropped, term trimmed, currency upper case', JSON.stringify(p.state.f.city) === '["vienna","kyoto"]' && p.state.q === 'Zürich' && p.state.cur === 'EUR' && p.state.sort === 'price-asc', p.state);
const inv = C.parse('?city=atlantis&duration=over-2h&sort=newest&currency=XYZ&price=gbp-lt10&language=xx');
ok('invalid values reported, never applied', inv.invalid.length === 6 && !C.active(inv.state) && inv.state.sort === 'rec', inv.invalid);
const ser = C.serialize(p.state, '?foo=1&font=one&city=old');
ok('serialize keeps unrelated parameters (font=one) and drops defaults', ser === '?foo=1&font=one&q=Z%C3%BCrich&city=vienna,kyoto&theme=history&currency=EUR&sort=price-asc', ser);
ok('round trip: parse(serialize(state)) = state', JSON.stringify(C.parse(ser).state) === JSON.stringify(p.state));
ok('empty state = no catalogue parameters', C.serialize(C.empty(), '?font=one') === '?font=one' && C.serialize(C.empty(), '') === '');
ok('direct links: ?city=vienna and ?city=vienna&language=en', ids(C.parse('?city=vienna').state) === 'abcefg' && ids(C.parse('?city=vienna&language=en').state) === 'abg');
// conflicts, chips, toggles
ok('country/city conflict is reported (Japan + Vienna)', JSON.stringify(C.conflicts(st({ country: ['japan'], city: ['vienna'] }))) === JSON.stringify([{ city: 'vienna', country: 'japan' }]));
ok('no conflict when the city is in a selected country', C.conflicts(st({ country: ['japan', 'austria'], city: ['vienna'] })).length === 0);
const cs = st({ q: 'x', theme: ['history', 'food'], cur: 'EUR', sort: 'long' });
const chips = C.chips(cs);
ok('chips: search, each value, currency, sort', chips.map((c) => c.kind + ':' + c.id).join() === 'q:x,f:history,f:food,cur:EUR,sort:long', chips.map((c) => c.kind + ':' + c.id));
ok('remove one chip keeps the rest', JSON.stringify(C.remove(cs, chips[1]).f.theme) === '["food"]' && C.remove(cs, chips[0]).q === '' && C.remove(cs, chips[4]).sort === 'rec');
ok('clear a family', C.clearFam(cs, 'theme').f.theme.length === 0 && C.clearFam(cs, 'currency').cur === '');
ok('toggle adds and removes', JSON.stringify(C.toggle(C.toggle(st({}), 'city', 'kyoto'), 'city', 'kyoto').f.city) === '[]');

// ---- Task 07.1: malformed URL values never match, never throw, are reported and removed
const evil = C.parse('?city=constructor&theme=toString&language=__proto__&price=hasOwnProperty&duration=valueOf&availability=constructor&country=__proto__&sort=constructor&currency=__proto__');
ok('inherited names are unknown values (7 families, sort, currency)', evil.invalid.length === 9 && !C.active(evil.state) && evil.state.sort === 'rec', evil.invalid);
ok('inherited names create no match and no state', C.results(evil.state).total === 8 && C.serialize(evil.state, '') === '');
ok('toggle/label ignore unknown families and values', JSON.stringify(C.toggle(st({}), 'city', 'constructor')) === JSON.stringify(st({})) && JSON.stringify(C.toggle(st({}), '__proto__', 'x')) === JSON.stringify(st({})) && C.label('city', 'constructor') === '' && C.label('currency', 'toString') === '');
ok('currency=TOSTRING / constructor rejected', C.parse('?currency=toString').invalid.length === 1 && C.parse('?currency=toString').state.cur === '');
ok('empty values and empty lists ignored silently', C.parse('?city=&theme=,,&q=').invalid.length === 0 && !C.active(C.parse('?city=&theme=,,').state));
ok('repeated parameters merge, duplicates dropped', JSON.stringify(C.parse('?city=vienna&city=kyoto&city=vienna').state.f.city) === '["vienna","kyoto"]');
ok('encoded commas split values; encoded punctuation in the term is text', JSON.stringify(C.parse('?city=vienna%2Ckyoto').state.f.city) === '["vienna","kyoto"]' && C.parse('?q=caf%C3%A9%21%3F').state.q === 'café!?' && ids(C.parse('?q=caf%C3%A9%21%3F').state) === 'b');
ok('obsolete ids reported (d3, architecture, over-2h)', C.parse('?duration=d3,over-2h&theme=architecture').invalid.length === 3);
ok('valid values survive next to invalid ones', JSON.stringify(C.parse('?city=atlantis,vienna&theme=toString,history').state.f) === JSON.stringify(st({ city: ['vienna'], theme: ['history'] }).f));
ok('long invalid values are shortened in the notice', C.parse('?city=' + 'x'.repeat(300)).invalid[0].length <= 46, C.parse('?city=' + 'x'.repeat(300)).invalid[0].length);
const long = 'imperial ' + 'vienna '.repeat(40);
const sub = C.cleanQ(long), viaUrl = C.parse(C.serialize(Object.assign(st({}), { q: long }), '')).state.q;
ok('long terms: the same 120-character term when submitted and after reload', sub.length <= C.MAXQ && sub === viaUrl && ids(st({ q: sub })) === ids(C.parse('?q=' + encodeURIComponent(long)).state), [sub.length, viaUrl.length]);
ok('punctuation-only and blank terms are no term', C.parse('?q=%21%21%21').state.q === '' && C.cleanQ('  ?! ') === '' && C.cleanQ('  zurich  ') === 'zurich');
ok('whitespace in the URL term collapses', C.parse('?q=%20%20imperial%20%20%20vienna%20').state.q === 'imperial vienna');
// ---- currency contract
ok('currency restricts paid tours; free and unannounced stay (CHF)', ids(st({ cur: 'CHF' })) === 'cdef', ids(st({ cur: 'CHF' })));
ok('currency + free / unannounced options stay distinct', ids(st({ cur: 'CHF', price: ['free'] })) === 'e' && ids(st({ cur: 'CHF', price: ['unannounced'] })) === 'cf');
ok('clearing the currency removes its ranges and restores every currency', JSON.stringify(C.clearFam(st({ cur: 'EUR', price: ['eur-lt10', 'free'] }), 'currency').f.price) === '["free"]' && C.results(C.clearFam(st({ cur: 'EUR' }), 'currency')).total === 8);
ok('removing the currency chip does the same', (() => { const s0 = st({ cur: 'EUR', price: ['eur-lt10'] }); const ch = C.chips(s0).find((x) => x.kind === 'cur'); const n = C.remove(s0, ch); return n.cur === '' && n.f.price.length === 0; })());
ok('a range link without a currency implies its currency', C.parse('?price=eur-lt10').state.cur === 'EUR' && C.parse('?price=eur-lt10').invalid.length === 0);
ok('a range of another currency than the link\'s currency is reported and dropped', (() => { const p = C.parse('?currency=CHF&price=eur-lt10,chf-10-20'); return p.state.cur === 'CHF' && JSON.stringify(p.state.f.price) === '["chf-10-20"]' && p.invalid.join() === 'price=eur-lt10'; })());
ok('ranges of two currencies: the first currency wins, the rest reported', (() => { const p = C.parse('?price=jpy-lt1000,eur-lt10'); return p.state.cur === 'JPY' && JSON.stringify(p.state.f.price) === '["jpy-lt1000"]' && p.invalid.length === 1; })());
ok('two different currency parameters: the first applies, the second is reported', C.parse('?currency=EUR&currency=CHF').state.cur === 'EUR' && C.parse('?currency=EUR&currency=CHF').invalid.join() === 'currency=CHF');
ok('facets show ranges of the chosen currency only', C.facets(st({ cur: 'CHF' })).price.filter((o) => o.band).every((o) => o.id.indexOf('chf-') === 0) && C.facets(st({})).price.filter((o) => o.band).length === 0);
let curOk = true;
[st({}), st({ theme: ['history'] }), st({ cur: 'EUR', price: ['eur-lt10'] }), st({ q: 'vienna', cur: 'JPY' })].forEach((s0) => C.facets(s0).currency.forEach((o) => {
  if (o.n !== C.results(o.on ? s0 : C.toggle(s0, 'currency', o.id)).total) curOk = false; }));
ok('currency counts equal the results of choosing that currency (4 states)', curOk);
ok('chips and URL follow the currency', C.serialize(st({ cur: 'JPY' }), '') === '?currency=JPY' && C.chips(st({ cur: 'JPY' })).some((x) => x.kind === 'cur' && x.label === 'JPY'));
console.log(JSON.stringify(R));
'''


def engine_part():
    for name, ok, detail in ce.run_data(SYN, ENGINE_TESTS):
        check('engine: ' + name, ok, detail)
    empty = copy.deepcopy(SYN)
    empty['tours'] = []
    r = ce.run_data(empty, 'const r = HG_CAT.results(HG_CAT.empty()); console.log(JSON.stringify([r.total, HG_CAT.facets(HG_CAT.empty()).theme.map((o) => o.n)]));')
    check('engine: empty catalogue gives 0 results and 0 counts', r == [0, [0, 0, 0]], r)

    one = copy.deepcopy(SYN)
    one['tours'] = [t for t in one['tours'] if t['price'].get('cur') in (None, 'EUR')]
    one['cur'] = {'EUR': SYN['cur']['EUR']}
    r = ce.run_data(one, r'''
const C = HG_CAT, s = (q) => C.parse(q).state;
console.log(JSON.stringify({ scope: C.scope(C.empty()), sortable: C.priceSortable(C.empty()), bands: C.facets(C.empty()).price.filter((o) => o.band).map((o) => o.id),
  cur: C.parse('?currency=EUR'), curFacet: C.facets(C.empty()).currency.length, order: C.results(s('?sort=price-asc')).available.map((t) => t.id).join(''),
  band: C.results(s('?price=eur-lt10')).available.map((t) => t.id).join('') }));''')
    check('one currency: price ranges and sorting work without choosing a currency', r['scope'] == 'EUR' and r['sortable'] and r['bands'] == ['eur-lt10', 'eur-10-20', 'eur-gte20'] and r['curFacet'] == 0, r)
    check('one currency: ?currency=EUR is implied (not an error, not repeated in the URL)', r['cur']['invalid'] == [] and r['cur']['state']['cur'] == '', r['cur'])
    check('one currency: price sort and range filter', r['order'] == 'eabc' and r['band'] == 'a', r)
    nob = copy.deepcopy(SYN)
    nob['cur']['JPY']['bands'] = []
    r = ce.run_data(nob, r'''
const C = HG_CAT, s = C.parse('?currency=JPY').state;
console.log(JSON.stringify({ ids: C.results(s).available.map((t) => t.id).join(''), bands: C.facets(s).price.filter((o) => o.band).length, cur: C.facets(C.empty()).currency.map((o) => o.id), sortable: C.priceSortable(s) }));''')
    check('a currency without configured ranges is still listed, chosen and sorted', r['ids'] == 'ceh' and r['bands'] == 0 and 'JPY' in r['cur'] and r['sortable'], r)


# ------------------------------------------------------------------------------------------------ 2. generated pages
def gen(content, base=None):
    out = Path(tempfile.mkdtemp())
    cat = generate.generate(content, TEMPLATES, out, quiet=True, base=base)
    assert cat, 'generation failed'
    pages = {p.relative_to(out / 'canvas').as_posix().replace('.dc.html', ''): p.read_text(encoding='utf-8') for p in (out / 'canvas').rglob('*.dc.html')}
    shutil.rmtree(out)
    return cat[0], pages


def cards(html):
    m = re.search(r'<x-dc>(.*)</x-dc>', html, re.S)
    return re.findall(r'<li class="\{\{c(\d+)\}\}" style="\{\{o\d+\}\}" id="tour-([\w-]+)">(.*?)</li>(?=<li class="\{\{c|</ul>)', m.group(1), re.S)


def page_part():
    cat, P = gen(CONTENT)
    en, de = ce.data(P['PM-Tours']), ce.data(P['de/PM-Tours'])
    iv = next(t for t in en['tours'] if t['id'] == 'imperial-vienna')
    check('real: Imperial Vienna keeps 90 / 120 / 150 minutes', iv['modes'] == [['short', 90], ['balanced', 120], ['full', 150]], iv['modes'])
    check('real: narration en, de (provisional, unchanged)', iv['langs'] == ['en', 'de'])
    check('real: €6.99 announced, free preview, not free', iv['price'] == {'k': 'announced', 'cur': 'EUR', 'minor': 699} and iv['preview'])
    soon = [t for t in en['tours'] if t['av'] == 'coming_soon']
    check('real: 5 coming-soon tours, nothing invented (no durations, languages or prices)', len(soon) == 5 and all(not t['modes'] and not t['langs'] and t['price'] == {'k': 'unannounced'} for t in soon))
    check('real: one currency (EUR), so price sorting needs no choice', list(en['cur']) == ['EUR'])
    r = ce.run(P['PM-Tours'], r'''
const s = (q) => HG_CAT.parse(q).state, ids = (q) => HG_CATDATA.tours.filter((t) => HG_CAT.matches(t, s(q))).map((t) => t.id);
console.log(JSON.stringify({ d1: ids('?duration=under-60'), d2: ids('?duration=60-120'), d3: ids('?duration=over-120'), city: ids('?city=vienna').length,
  hist: ids('?theme=history'), sortable: HG_CAT.priceSortable(s('')), en: ids('?language=en'), q: ids('?q=WIEN%20oper'), qde: ids('?q=osterreich').length }));''')
    check('real: Imperial Vienna in 1–2 h and over 2 h, not under 1 h', r['d1'] == [] and r['d2'] == ['imperial-vienna'] and r['d3'] == ['imperial-vienna'], r)
    check('real: ?city=vienna lists all six tours', r['city'] == 6, r)
    check('real: ?theme=history = Imperial Vienna + Dark History', r['hist'] == ['imperial-vienna', 'dark-history-of-vienna'], r)
    check('real: ?language=en = only the tour whose narration is announced', r['en'] == ['imperial-vienna'], r)
    check('real: search in either language ("WIEN oper", "osterreich")', r['q'] == ['imperial-vienna'] and r['qde'] == 6, r)
    check('real: price sorting available (single currency)', r['sortable'])
    check('EN and DE pages use the same ids (shared links work after a language change)',
          all([o['id'] for o in en['fam'][f]] == [o['id'] for o in de['fam'][f]] for f in en['fam']) and [t['id'] for t in en['tours']] == [t['id'] for t in de['tours']])
    check('DE: language names in the site language, not narration codes', [o['label'] for o in de['fam']['language']] == ['Englisch', 'Deutsch'], de['fam']['language'])
    check('DE: German labels for families and sorting', de['fams']['duration'] == 'Dauer' and de['sorts']['rec'] == 'Empfohlen')
    cs = cards(P['PM-Tours'])
    check('real: one card per catalogue row, in the right section', len(cs) == len(en['tours']) and [int(i) for i, _, _ in cs] == list(range(len(en['tours']))), len(cs))
    ivc = next(b for _, s, b in cs if s == 'imperial-vienna')
    check('real card: €6.99, no struck reference price, preview line, languages, durations',
          '<b>€6.99</b>' in ivc and '<s>' not in ivc and 'First 2 stops free' in ivc and 'Audio: English, German' in ivc and (
          # Task 11: locale units ("1 h 30 – 2 h 30 min", no-break spaces); same range, now with its unit
          '1\u00a0h\u00a030 – 2\u00a0h\u00a030\u00a0min' if (CONTENT / 'copy').is_dir() else '1 h 30 – 2 h 30') in ivc, ivc[-600:])
    ivd = next(b for _, s, b in cards(P['de/PM-Tours']) if s == 'imperial-vienna')
    check('real card DE: 6,99 €, no €9.99', '6,99 €' in ivd and '9,99' not in ivd and '9.99' not in ivd)
    soonc = [b for _, s, b in cs if s != 'imperial-vienna']
    check('coming-soon cards: no link, no price, no "View tour"', all('href=' not in b and 'class="price"' not in b and 'View tour' not in b for b in soonc))
    check('cards: no nested interactive elements', all(len(re.findall(r'<(a|button)\b', b)) <= 1 for _, _, b in cs))
    check('cards: the title is never truncated in markup (full title present)', all(f'>{t["title"]}</h3>' in b for t, (_, _, b) in zip(en['tours'], cs)))
    home = P['PM-Home']
    check('home search submits to the Tours catalogue (?q=)', 'action="PM-Tours.dc.html" method="get"' in home and 'name="q"' in home)
    check('home: Explore-by-interest stays hidden with one theme on sale', 'int-all' not in re.sub(r'<style>.*?</style>', '', home, flags=re.S) or 'int-card' not in home)

    fcat, F = gen(FIX, CONTENT)
    fd = ce.data(F['PM-Tours'])
    raw = [json.loads(p.read_text()) for p in (FIX / 'tours').glob('*.json')]
    listed = {t['id'] for t in raw if t.get('publication') == 'published'}
    check('fixtures: drafts and archived tours are not in the catalogue', {t['id'] for t in fd['tours']} == {t['id'] for t in fcat.listed_tours if t['_dest']['publication'] == 'published'}
          and not ({t['id'] for t in raw} - listed) & {t['id'] for t in fd['tours']}, len(fd['tours']))
    check('fixtures: temporarily unavailable tours are listed', sum(t['av'] == 'temporarily_unavailable' for t in fd['tours']) == 2)
    check('fixtures: four currencies, each with its own bands', sorted(fd['cur']) == ['CHF', 'CZK', 'EUR', 'JPY'] and fd['cur']['JPY']['bands'][0]['id'] == 'jpy-lt1000', sorted(fd['cur']))
    fr = ce.run(F['PM-Tours'], r'''
const C = HG_CAT, D = HG_CATDATA, R = {};
const fac = C.facets(C.empty());
R.facetOk = C.FAMS.every((f) => fac[f].every((o) => { const s = C.empty(); s.f[f] = [o.id]; return C.results(s).total === o.n; }));
R.mixedSort = C.priceSortable(C.empty());
R.planned = D.tours.filter((t) => t.id === 'pier-sketches').map((t) => t.langs);
R.multi = C.results(C.parse('?theme=history,food').state).available.map((t) => t.id).length === new Set(C.results(C.parse('?theme=history,food').state).available.map((t) => t.id)).size;
console.log(JSON.stringify(R));''')
    check('fixtures: facet counts equal the results of each option', fr['facetOk'])
    check('fixtures: mixed currencies disable price sorting until a currency is chosen', fr['mixedSort'] is False)
    check('fixtures: planned narration languages never match a language filter', fr['planned'] in ([[]], []), fr['planned'])
    check('fixtures: multi-theme tours appear once', fr['multi'])
    check('fixtures: homepage "Explore by interest" links to the filtered catalogue', '?theme=' in F['PM-Home'] and 'class="int-all"' in F['PM-Home'])


# ------------------------------------------------------------------------------------------------ 3. catalogue sizes
def sized(n):
    tmp = Path(tempfile.mkdtemp())
    content = tmp / 'content'
    shutil.copytree(FIX, content)
    tours = [json.loads(p.read_text()) for p in sorted((content / 'tours').glob('*.json'))]
    sell = sorted([t for t in tours if t.get('publication') == 'published' and t.get('availability') == 'available'], key=lambda t: t['id'] != 'harbour-lights')
    for p in (content / 'tours').glob('*.json'):
        p.unlink()
    for i in range(n):
        t = copy.deepcopy(sell[i % len(sell)])
        if i >= len(sell):
            t['id'] = t['slug'] = f'{t["id"]}-{i}'
            t['code'] = 'Z' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i // 26 % 26] + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i % 26]
            t['title'] = {k: f'{v} {i}' for k, v in t['title'].items()}
            t['order'] = 1000 + i
        (content / 'tours' / f'{t["id"]}.json').write_text(json.dumps(t, ensure_ascii=False), encoding='utf-8')
    kept = [json.loads(f.read_text())['id'] for f in sorted((content / 'tours').glob('*.json'))]
    kept.sort(key=lambda x: x != 'harbour-lights')
    faqs = json.loads((content / 'faqs/fixture.json').read_text())
    gone = {q['id'] for q in faqs if q['scope'].get('type') == 'tour' and q['scope'].get('id') not in kept}
    (content / 'faqs/fixture.json').write_text(json.dumps([q for q in faqs if q['id'] not in gone], ensure_ascii=False), encoding='utf-8')
    pl = json.loads((content / 'placements.json').read_text())
    for k, v in pl.items():          # placements keep pointing at records that exist in this catalogue
        if not isinstance(v, dict):
            continue
        if v.get('kind') == 'tour':
            ids = [x for x in v.get('ids', [v.get('id')]) if x in kept] or kept[:1]
            v.update({'ids': ids} if 'ids' in v else {'id': ids[0]})
        if v.get('kind') == 'faq' and 'ids' in v:
            v['ids'] = [x for x in v['ids'] if x not in gone] or ['fixture-what-is-this']
    (content / 'placements.json').write_text(json.dumps(pl, ensure_ascii=False), encoding='utf-8')
    try:
        cat, P = gen(content, CONTENT)
    finally:
        shutil.rmtree(tmp)
    return P


def size_part():
    for n in (1, 6, 24, 80):
        P = sized(n)
        d = ce.data(P['PM-Tours'])
        r = ce.run(P['PM-Tours'], 'const r = HG_CAT.results(HG_CAT.empty()); console.log(JSON.stringify([r.total, r.nAv, HG_CATDATA.page]));')
        check(f'{n} tours: every tour listed once, one card each', r[0] == n and r[1] == n and len(cards(P['PM-Tours'])) == n, (r, len(cards(P['PM-Tours']))))
        check(f'{n} tours: "Show more" only beyond {r[2]} results', (n > r[2]) == (r[1] > r[2]))


def empty_part():
    """0 listed tours: the content model always needs a demo tour, so the empty catalogue is rendered with the
    listing emptied after loading (the page logic and the engine see exactly what an empty catalogue gives them)."""
    from render import Renderer
    cat, fmt = generate.load(FIX, CONTENT)
    pages, _ = generate.registry(cat)
    cat.links = {(p['kind'], p['id']): f'{n}.dc.html' for n, p in pages.items() if p['kind'] != 'static'}
    cat.static_link = lambda name: f'{name}.dc.html'
    import render as _render
    _render.COMPONENTS = TEMPLATES.parent / 'components'
    cat.listed_tours = []
    html = Renderer(cat, fmt, 'en', {'kind': 'static', 'rec': None, 'name': 'PM-Tours'}).render((TEMPLATES / 'pages/PM-Tours.dc.html').read_text(encoding='utf-8'))
    d = ce.data(html)
    r = ce.run(html, 'const r = HG_CAT.results(HG_CAT.empty()); console.log(JSON.stringify([r.total, HG_CATDATA.fam.theme.length]));')
    check('0 tours: empty catalogue message with a link to the cities, no cards', 'There are no tours in the catalogue yet' in html and 'PM-Cities.dc.html' in html and not cards(html), len(cards(html)))
    check('0 tours: no data, no options, 0 results', d['tours'] == [] and r == [0, 0], r)


if __name__ == '__main__':
    engine_part()
    page_part()
    empty_part()
    size_part()
    w = max(len(n) for n, _, _ in res)
    for n, ok, d in res:
        print(f'{"PASS" if ok else "FAIL"}  {n.ljust(w)}  {d if not ok else ""}')
    failed = sum(not ok for _, ok, _ in res)
    print(f'{len(res)} checks, {len(res) - failed} passed, {failed} failed')
    sys.exit(1 if failed else 0)
