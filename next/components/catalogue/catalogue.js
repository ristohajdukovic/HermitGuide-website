/* ---- Catalogue engine (components/catalogue/catalogue.js), Tasks 07 and 07.1 ----
 * One implementation of the Tours catalogue rules, used for the result cards, the result and facet counts, the sort
 * order, the URL state and (HG_TEXT) the search suggestions. Data: HG_CATDATA, generated from the content records.
 * The contract is documented in CONTENT.md "Catalogue"; this file is its only implementation.
 * Needs HG_TEXT (components/catalogue/text.js) before it.
 *
 * Families: country, city, theme, duration, language, price, availability; plus the currency choice.
 *   - several selections in one family: OR; selections in different families: AND; a submitted search term: AND.
 *   - duration: a tour matches a range when at least one of its experience modes lies in it (unknown durations never match).
 *   - language: narration languages shown on the website (confirmed or provisional); unknown or planned never match.
 *   - price: free (a free tour), preview (a paid tour with a free preview), unannounced, and ranges of ONE currency
 *     (ids carry the currency, e.g. eur-lt10). Amounts of different currencies are never compared.
 *   - currency (several currencies only): a restriction. Paid tours with an announced price in another currency are
 *     left out; free tours and tours without an announced price stay. Price ranges always belong to it.
 *   - availability: available, coming-soon, unavailable (temporarily). No selection = all three.
 * Facet count of an option = tours the catalogue would show after that action (each tour once).
 *
 * Every lookup of a visitor-supplied value goes through a Map or Set built from the data (never a plain object), so
 * names such as "constructor", "__proto__" or "toString" are unknown values, not matches.
 */
const HG_CAT = (function () {
  const D = HG_CATDATA;
  const FAMS = ['country', 'city', 'theme', 'duration', 'language', 'price', 'availability'];
  const FAMSET = new Set(FAMS);
  const AV = new Map([['available', 'available'], ['coming-soon', 'coming_soon'], ['unavailable', 'temporarily_unavailable']]);
  const SORTS = ['rec', 'price-asc', 'price-desc', 'short', 'long'];
  const SORTSET = new Set(SORTS);
  const KINDS = new Set(['free', 'preview', 'unannounced']);
  const MAXQ = 120;          // longest search term, the same for typing, submitting and reading a URL
  const own = (o, k) => o != null && Object.prototype.hasOwnProperty.call(o, k);
  D.tours.forEach((t) => { t.n = HG_TEXT.norm(t.text); });
  const OPT = new Map();
  FAMS.forEach((f) => { const m = new Map(); (own(D.fam, f) ? D.fam[f] : []).forEach((o) => m.set(String(o.id), o)); OPT.set(f, m); });
  const CUR = new Map();      // currency code → { label, digits, bands }
  const BANDS = new Map();    // price band id → { cur, lo, hi, label }
  Object.keys(D.cur).forEach((c) => {
    CUR.set(c, D.cur[c]);
    (D.cur[c].bands || []).forEach((b) => BANDS.set(b.id, { cur: c, lo: b.lo, hi: b.hi, label: b.label }));
  });
  const currencies = Array.from(CUR.keys());
  const multi = currencies.length > 1;

  function empty() {
    const f = {}; FAMS.forEach((k) => { f[k] = []; });
    return { q: '', f: f, cur: '', sort: 'rec' };
  }
  function copy(st) { return JSON.parse(JSON.stringify(st)); }
  // search terms: runs of spaces → one, trimmed, at most MAXQ characters; a term with no letters or digits is no term
  function cleanQ(s) {
    const q = String(s == null ? '' : s).replace(/\s+/g, ' ').trim().slice(0, MAXQ).trim();
    return HG_TEXT.norm(q) ? q : '';
  }
  // the currency that price ranges and price sorting refer to: the only one in the catalogue, or the visitor's choice
  function scope(st) { return multi ? (st.cur && CUR.has(st.cur) ? st.cur : '') : (currencies[0] || ''); }
  function valid(f, v) {
    if (f === 'price') return KINDS.has(v) ? OPT.get('price').has(v) : BANDS.has(v);
    return OPT.has(f) && OPT.get(f).has(v);
  }
  function label(fam, id) {
    if (fam === 'price' && BANDS.has(id)) return BANDS.get(id).label;
    if (fam === 'currency') return CUR.has(id) ? CUR.get(id).label : '';
    return OPT.has(fam) && OPT.get(fam).has(id) ? OPT.get(fam).get(id).label : '';
  }
  // price ranges of other currencies than the chosen one are dropped (switching currency, or a link mixing them)
  function keepBands(st) {
    const sc = scope(st);
    st.f.price = st.f.price.filter((v) => !BANDS.has(v) || BANDS.get(v).cur === sc);
    return st;
  }

  /* ---------------------------------------------------------------- URL contract (CONTENT.md) */
  // ?q=… &country=a,b &city=… &theme=… &duration=… &language=… &price=… &currency=EUR &availability=… &sort=…
  // Values are record ids / slugs (never translated names); several values comma-separated or repeated parameters;
  // empty values and duplicates are ignored; unknown values are reported; unknown parameters are kept.
  const PARAMS = ['q', 'country', 'city', 'theme', 'duration', 'language', 'price', 'currency', 'availability', 'sort'];
  const show = (s) => (s.length > 40 ? s.slice(0, 39) + '…' : s);
  function parse(search) {
    let p;
    try { p = new URLSearchParams(search || ''); } catch (e) { p = new URLSearchParams(''); }
    const st = empty(), invalid = [];
    st.q = cleanQ(p.getAll('q').find((x) => cleanQ(x)) || '');
    FAMS.forEach((f) => {
      p.getAll(f).forEach((raw) => String(raw).split(',').map((x) => x.trim()).filter(Boolean).forEach((v) => {
        if (valid(f, v)) { if (st.f[f].indexOf(v) === -1) st.f[f].push(v); }
        else invalid.push(f + '=' + show(v));
      }));
    });
    const curs = p.getAll('currency').map((x) => String(x).trim().toUpperCase()).filter(Boolean);
    curs.forEach((c) => {
      if (!CUR.has(c)) invalid.push('currency=' + show(c));
      else if (!multi) { /* one currency: implied, nothing to choose */ }
      else if (!st.cur) st.cur = c;
      else if (st.cur !== c) invalid.push('currency=' + c);
    });
    // price ranges belong to one currency: without a currency in the link, the first range's currency is meant
    const bandCurs = st.f.price.filter((v) => BANDS.has(v)).map((v) => BANDS.get(v).cur);
    if (multi && !st.cur && bandCurs.length) st.cur = bandCurs[0];
    const before = st.f.price.slice();
    keepBands(st);
    before.filter((v) => st.f.price.indexOf(v) === -1).forEach((v) => invalid.push('price=' + v));
    const sorts = p.getAll('sort').filter(Boolean);
    sorts.forEach((s) => { if (!SORTSET.has(s)) invalid.push('sort=' + show(s)); });
    st.sort = sorts.find((s) => SORTSET.has(s)) || 'rec';
    return { state: st, invalid: invalid };
  }
  function serialize(st, search) {
    let p;
    try { p = new URLSearchParams(search || ''); } catch (e) { p = new URLSearchParams(''); }
    PARAMS.forEach((k) => p.delete(k));
    const q = cleanQ(st.q);
    if (q) p.set('q', q);
    FAMS.forEach((f) => { if (st.f[f].length) p.set(f, st.f[f].join(',')); });
    if (st.cur && multi) p.set('currency', st.cur);
    if (st.sort && st.sort !== 'rec') p.set('sort', st.sort);
    const out = p.toString().replace(/%2C/g, ',');
    return out ? '?' + out : '';
  }

  /* ---------------------------------------------------------------- matching */
  function modesIn(t, durId) {
    const b = OPT.get('duration').get(durId);
    if (!b) return [];
    return t.modes.filter((m) => m[1] >= (b.min || 0) && (b.max === null || b.max === undefined || m[1] <= b.max));
  }
  function inFam(t, f, vals) {
    if (!vals.length) return true;
    switch (f) {
      case 'country': return vals.indexOf(t.country) !== -1;
      case 'city': return vals.indexOf(t.city) !== -1;
      case 'theme': return t.themes.some((x) => vals.indexOf(x) !== -1);
      case 'language': return t.langs.some((x) => vals.indexOf(x) !== -1);
      case 'availability': return vals.some((v) => AV.get(v) === t.av);
      case 'duration': return vals.some((v) => modesIn(t, v).length > 0);
      case 'price': return vals.some((v) => {
        if (v === 'free') return t.price.k === 'free';
        if (v === 'preview') return t.price.k === 'announced' && t.preview;
        if (v === 'unannounced') return t.price.k === 'unannounced';
        const b = BANDS.get(v);
        return !!b && t.price.k === 'announced' && t.price.cur === b.cur && t.price.minor >= b.lo && (b.hi === null || t.price.minor < b.hi);
      });
    }
    return true;
  }
  // currency choice: paid tours priced in another currency are left out; free and not-yet-priced tours stay
  function inCurrency(t, st) {
    return !(multi && st.cur && t.price.k === 'announced' && t.price.cur !== st.cur);
  }
  function matches(t, st, skip) {
    if (st.q && !HG_TEXT.match(t.n, HG_TEXT.norm(st.q))) return false;
    if (skip !== 'currency' && !inCurrency(t, st)) return false;
    for (let i = 0; i < FAMS.length; i++) if (FAMS[i] !== skip && !inFam(t, FAMS[i], st.f[FAMS[i]])) return false;
    return true;
  }

  /* ---------------------------------------------------------------- sorting */
  // Recommended = editorial order (record "order", then id). Price: within the currency scope, unknown prices after.
  // Shortest: by the shortest mode, ascending. Longest: by the longest mode, descending. Ties keep the editorial order.
  function key(t, st) {
    const sc = scope(st);
    switch (st.sort) {
      case 'price-asc': case 'price-desc':
        if (!sc) return null;
        if (t.price.k === 'free') return 0;
        return t.price.k === 'announced' && t.price.cur === sc ? t.price.minor : null;
      case 'short': return t.modes.length ? Math.min.apply(null, t.modes.map((m) => m[1])) : null;
      case 'long': return t.modes.length ? Math.max.apply(null, t.modes.map((m) => m[1])) : null;
    }
    return null;
  }
  function sortList(list, st) {
    const desc = st.sort === 'price-desc' || st.sort === 'long';
    if (st.sort === 'rec' || ((st.sort === 'price-asc' || st.sort === 'price-desc') && !scope(st))) return list.slice().sort((a, b) => a.ord - b.ord);
    return list.slice().sort((a, b) => {
      const ka = key(a, st), kb = key(b, st);
      if (ka === null && kb !== null) return 1;
      if (kb === null && ka !== null) return -1;
      if (ka !== null && kb !== null && ka !== kb) return desc ? kb - ka : ka - kb;
      return a.ord - b.ord;
    });
  }

  /* ---------------------------------------------------------------- results and counts */
  function results(st) {
    const hit = D.tours.filter((t) => matches(t, st));
    const by = (av) => sortList(hit.filter((t) => t.av === av), st);
    const r = { available: by('available'), paused: by('temporarily_unavailable'), soon: by('coming_soon') };
    r.total = hit.length; r.nAv = r.available.length; r.nPaused = r.paused.length; r.nSoon = r.soon.length;
    r.hit = new Set(hit.map((t) => t.id));
    return r;
  }
  // contextual: each option counts the tours the catalogue would show with it, keeping every other choice
  function facets(st) {
    const out = {};
    FAMS.forEach((f) => {
      const base = D.tours.filter((t) => matches(t, st, f));
      out[f] = (own(D.fam, f) ? D.fam[f] : []).map((o) => ({ id: o.id, label: o.label, n: base.filter((t) => inFam(t, f, [o.id])).length, on: st.f[f].indexOf(o.id) !== -1 }));
      if (f === 'price') {
        const sc = scope(st);
        BANDS.forEach((b, id) => {
          if (b.cur === sc) out.price.push({ id: id, label: b.label, n: base.filter((t) => inFam(t, 'price', [id])).length, on: st.f.price.indexOf(id) !== -1, band: true });
        });
      }
    });
    // currency: what the catalogue shows after choosing it (ranges of another currency are dropped by the choice)
    out.currency = multi ? currencies.map((c) => ({ id: c, label: CUR.get(c).label, on: st.cur === c,
      n: results(st.cur === c ? st : toggle(st, 'currency', c)).total })) : [];
    return out;
  }
  // a selected city outside every selected country: say so, with both ways out (Task 07 §6)
  function conflicts(st) {
    if (!st.f.country.length || !st.f.city.length) return [];
    return st.f.city.filter((c) => OPT.get('city').has(c) && st.f.country.indexOf(OPT.get('city').get(c).country) === -1)
      .map((c) => ({ city: c, country: st.f.country.join(',') }));
  }
  function chips(st) {
    const out = [];
    if (st.q) out.push({ kind: 'q', fam: 'q', id: st.q, label: HG_TEXT.fill(D.labels['chip.search'], { q: st.q }) });
    FAMS.forEach((f) => st.f[f].forEach((id) => out.push({ kind: 'f', fam: f, id: id, label: label(f, id) })));
    if (st.cur && multi) out.push({ kind: 'cur', fam: 'currency', id: st.cur, label: label('currency', st.cur) });
    if (st.sort !== 'rec') out.push({ kind: 'sort', fam: 'sort', id: st.sort, label: HG_TEXT.fill(D.labels['chip.sort'], { label: D.sorts[st.sort] }) });
    return out;
  }
  function toggle(st, fam, id) {
    const n = copy(st);
    if (fam === 'currency') {        // one currency at a time; choosing or clearing it drops ranges of other currencies
      if (!multi || !CUR.has(id)) return n;
      n.cur = n.cur === id ? '' : id;
      return keepBands(n);
    }
    if (!FAMSET.has(fam) || !valid(fam, id)) return n;
    const i = n.f[fam].indexOf(id);
    if (i === -1) n.f[fam].push(id); else n.f[fam].splice(i, 1);
    return keepBands(n);
  }
  function clearFam(st, fam) {
    const n = copy(st);
    if (fam === 'currency') { n.cur = ''; return keepBands(n); }
    if (FAMSET.has(fam)) n.f[fam] = [];
    return n;
  }
  function remove(st, chip) {
    const n = copy(st);
    if (chip.kind === 'q') { n.q = ''; return n; }
    if (chip.kind === 'cur') return clearFam(n, 'currency');
    if (chip.kind === 'sort') { n.sort = 'rec'; return n; }
    if (FAMSET.has(chip.fam)) n.f[chip.fam] = n.f[chip.fam].filter((x) => x !== chip.id);
    return n;
  }
  function active(st) { return !!st.q || FAMS.some((f) => st.f[f].length) || (!!st.cur && multi); }
  // the modes that make a tour match the selected duration ranges (shown on the card while a duration filter is on)
  function matchedModes(t, st) {
    if (!st.f.duration.length) return [];
    const seen = new Set();
    st.f.duration.forEach((d) => modesIn(t, d).forEach((m) => seen.add(m[0])));
    return t.modes.filter((m) => seen.has(m[0]));
  }
  function priceSortable(st) { return !!scope(st); }
  return { D: D, FAMS: FAMS, SORTS: SORTS, MAXQ: MAXQ, multi: multi, empty: empty, cleanQ: cleanQ, parse: parse, serialize: serialize,
           matches: matches, results: results, facets: facets, conflicts: conflicts, chips: chips, toggle: toggle, remove: remove,
           clearFam: clearFam, active: active, scope: scope, matchedModes: matchedModes, priceSortable: priceSortable, label: label,
           sortList: sortList, modesIn: modesIn, own: own };
})();
/* ---- end Catalogue engine ---- */
