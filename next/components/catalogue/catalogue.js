/* ---- Catalogue engine (components/catalogue/catalogue.js), Task 07 ----
 * One implementation of the Tours catalogue rules, used for the result cards, the result and facet counts, the sort
 * order, the URL state and (HG_TEXT) the search suggestions. Data: HG_CATDATA, generated from the content records.
 * The contract is documented in CONTENT.md "Catalogue"; this file is its only implementation.
 *
 * Needs HG_TEXT (components/catalogue/text.js) before it.
 *
 * Families: country, city, theme, duration, language, price, availability.
 *   - several selections in one family: OR; selections in different families: AND; a submitted search term: AND.
 *   - duration: a tour matches a range when at least one of its experience modes lies in it (unknown durations never match).
 *   - language: narration languages shown on the website (confirmed or provisional); unknown or planned never match.
 *   - price: free (a free tour), preview (a paid tour with a free preview), unannounced, and per-currency ranges
 *     (ids carry the currency, e.g. eur-lt10). Amounts of different currencies are never compared.
 *   - availability: available, coming-soon, unavailable (temporarily). No selection = all three.
 * Facet count of an option = tours matching every other family, the search term and that option (each tour once).
 */
const HG_CAT = (function () {
  const D = HG_CATDATA;
  const FAMS = ['country', 'city', 'theme', 'duration', 'language', 'price', 'availability'];
  const AV = { available: 'available', 'coming-soon': 'coming_soon', unavailable: 'temporarily_unavailable' };
  const SORTS = ['rec', 'price-asc', 'price-desc', 'short', 'long'];
  D.tours.forEach((t) => { t.n = HG_TEXT.norm(t.text); });
  const opt = {};
  FAMS.forEach((f) => { opt[f] = {}; (D.fam[f] || []).forEach((o) => { opt[f][o.id] = o; }); });
  const bands = {};   // price band id → {cur, lo, hi, label}
  Object.keys(D.cur).forEach((c) => D.cur[c].bands.forEach((b) => { bands[b.id] = { cur: c, lo: b.lo, hi: b.hi, label: b.label }; }));
  const currencies = Object.keys(D.cur);

  function empty() {
    const f = {}; FAMS.forEach((k) => { f[k] = []; });
    return { q: '', f: f, cur: '', sort: 'rec' };
  }
  // the currency that price ranges and price sorting refer to: the only one in the catalogue, or the visitor's choice
  function scope(st) { return currencies.length === 1 ? currencies[0] : (st.cur && D.cur[st.cur] ? st.cur : ''); }
  function validPrice(id) { return !!(opt.price[id] || bands[id]); }
  function label(fam, id) {
    if (fam === 'price' && bands[id]) return bands[id].label;
    if (fam === 'currency') return D.cur[id] ? D.cur[id].label : id;
    return opt[fam] && opt[fam][id] ? opt[fam][id].label : id;
  }

  /* ---------------------------------------------------------------- URL contract (CONTENT.md) */
  // ?q=… &country=a,b &city=… &theme=… &duration=… &language=… &price=… &currency=EUR &availability=… &sort=…
  // Values are record ids / slugs (never translated names); several values comma-separated; unknown parameters are kept.
  const PARAMS = ['q', 'country', 'city', 'theme', 'duration', 'language', 'price', 'currency', 'availability', 'sort'];
  function parse(search) {
    const p = new URLSearchParams(search || ''), st = empty(), invalid = [];
    st.q = (p.get('q') || '').replace(/\s+/g, ' ').trim().slice(0, 120);
    FAMS.forEach((f) => {
      const raw = (p.get(f) || '').split(',').map((x) => x.trim()).filter(Boolean);
      raw.forEach((v) => {
        const ok = f === 'price' ? validPrice(v) : !!opt[f][v];
        if (ok && st.f[f].indexOf(v) === -1) st.f[f].push(v);
        else if (!ok) invalid.push(f + '=' + v);
      });
    });
    const cur = (p.get('currency') || '').toUpperCase();
    if (cur && D.cur[cur]) st.cur = cur; else if (cur) invalid.push('currency=' + cur);
    const s = p.get('sort') || 'rec';
    if (SORTS.indexOf(s) !== -1) st.sort = s; else invalid.push('sort=' + s);
    return { state: st, invalid: invalid };
  }
  function serialize(st, search) {
    const p = new URLSearchParams(search || '');
    PARAMS.forEach((k) => p.delete(k));
    if (st.q) p.set('q', st.q);
    FAMS.forEach((f) => { if (st.f[f].length) p.set(f, st.f[f].join(',')); });
    if (st.cur && currencies.length > 1) p.set('currency', st.cur);
    if (st.sort && st.sort !== 'rec') p.set('sort', st.sort);
    const out = p.toString().replace(/%2C/g, ',');
    return out ? '?' + out : '';
  }

  /* ---------------------------------------------------------------- matching */
  function inFam(t, f, vals) {
    if (!vals.length) return true;
    switch (f) {
      case 'country': return vals.indexOf(t.country) !== -1;
      case 'city': return vals.indexOf(t.city) !== -1;
      case 'theme': return t.themes.some((x) => vals.indexOf(x) !== -1);
      case 'language': return t.langs.some((x) => vals.indexOf(x) !== -1);
      case 'availability': return vals.some((v) => AV[v] === t.av);
      case 'duration': return vals.some((v) => modesIn(t, v).length > 0);
      case 'price': return vals.some((v) => {
        if (v === 'free') return t.price.k === 'free';
        if (v === 'preview') return t.preview;
        if (v === 'unannounced') return t.price.k === 'unannounced';
        const b = bands[v];
        return !!b && t.price.k === 'announced' && t.price.cur === b.cur && t.price.minor >= b.lo && (b.hi === null || t.price.minor < b.hi);
      });
    }
    return true;
  }
  function modesIn(t, durId) {
    const b = opt.duration[durId];
    if (!b) return [];
    return t.modes.filter((m) => m[1] >= (b.min || 0) && (b.max === null || b.max === undefined || m[1] <= b.max));
  }
  function matches(t, st, skip) {
    if (st.q && !HG_TEXT.match(t.n, HG_TEXT.norm(st.q))) return false;
    for (let i = 0; i < FAMS.length; i++) if (FAMS[i] !== skip && !inFam(t, FAMS[i], st.f[FAMS[i]])) return false;
    return true;
  }

  /* ---------------------------------------------------------------- sorting */
  // Recommended = editorial order (record "order", then id). Price: within the currency scope, unknown or other
  // currencies after the priced ones. Shortest: by the shortest mode, ascending. Longest: by the longest mode, descending.
  // Ties keep the editorial order, so results never jump.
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
    r.hit = {}; hit.forEach((t) => { r.hit[t.id] = true; });
    return r;
  }
  // contextual: each option counts the tours that would match with it, keeping every other family (each tour once)
  function facets(st) {
    const out = {};
    FAMS.forEach((f) => {
      const base = D.tours.filter((t) => matches(t, st, f));
      out[f] = (D.fam[f] || []).map((o) => ({ id: o.id, label: o.label, n: base.filter((t) => inFam(t, f, [o.id])).length, on: st.f[f].indexOf(o.id) !== -1 }));
      if (f === 'price') {
        const sc = scope(st);
        const ids = Object.keys(bands).filter((id) => bands[id].cur === sc || st.f.price.indexOf(id) !== -1);
        ids.forEach((id) => out.price.push({ id: id, label: bands[id].label, n: base.filter((t) => inFam(t, 'price', [id])).length, on: st.f.price.indexOf(id) !== -1, band: true }));
      }
    });
    // currency (a scope for price ranges and price sorting): tours priced in it, given all other choices
    const base = D.tours.filter((t) => matches(t, st));
    out.currency = currencies.length > 1 ? currencies.map((c) => ({ id: c, label: D.cur[c].label, n: base.filter((t) => t.price.k === 'announced' && t.price.cur === c).length, on: st.cur === c })) : [];
    return out;
  }
  // a selected city outside every selected country: say so, with both ways out (Task 07 §6)
  function conflicts(st) {
    if (!st.f.country.length || !st.f.city.length) return [];
    return st.f.city.filter((c) => opt.city[c] && st.f.country.indexOf(opt.city[c].country) === -1)
      .map((c) => ({ city: c, country: st.f.country.length === 1 ? st.f.country[0] : st.f.country.join(',') }));
  }
  function chips(st) {
    const out = [];
    if (st.q) out.push({ kind: 'q', fam: 'q', id: st.q, label: HG_TEXT.fill(D.labels['chip.search'], { q: st.q }) });
    FAMS.forEach((f) => st.f[f].forEach((id) => out.push({ kind: 'f', fam: f, id: id, label: label(f, id) })));
    if (st.cur && currencies.length > 1) out.push({ kind: 'cur', fam: 'currency', id: st.cur, label: label('currency', st.cur) });
    if (st.sort !== 'rec') out.push({ kind: 'sort', fam: 'sort', id: st.sort, label: HG_TEXT.fill(D.labels['chip.sort'], { label: D.sorts[st.sort] }) });
    return out;
  }
  function toggle(st, fam, id) {
    const n = JSON.parse(JSON.stringify(st));
    if (fam === 'currency') {        // one currency at a time; its ranges stay selectable, other currencies' ranges stay too
      n.cur = n.cur === id ? '' : id;
      return n;
    }
    const i = n.f[fam].indexOf(id);
    if (i === -1) n.f[fam].push(id); else n.f[fam].splice(i, 1);
    return n;
  }
  function remove(st, chip) {
    const n = JSON.parse(JSON.stringify(st));
    if (chip.kind === 'q') n.q = '';
    else if (chip.kind === 'cur') n.cur = '';
    else if (chip.kind === 'sort') n.sort = 'rec';
    else n.f[chip.fam] = n.f[chip.fam].filter((x) => x !== chip.id);
    return n;
  }
  function clearFam(st, fam) { const n = JSON.parse(JSON.stringify(st)); if (fam === 'currency') n.cur = ''; else n.f[fam] = []; return n; }
  function active(st) { return !!st.q || FAMS.some((f) => st.f[f].length) || (!!st.cur && currencies.length > 1); }
  // the modes that make a tour match the selected duration ranges (shown on the card while a duration filter is on)
  function matchedModes(t, st) {
    if (!st.f.duration.length) return [];
    const seen = {};
    st.f.duration.forEach((d) => modesIn(t, d).forEach((m) => { seen[m[0]] = m; }));
    return t.modes.filter((m) => seen[m[0]]);
  }
  function priceSortable(st) { return !!scope(st); }
  return { D: D, FAMS: FAMS, SORTS: SORTS, empty: empty, parse: parse, serialize: serialize, matches: matches, results: results, facets: facets,
           conflicts: conflicts, chips: chips, toggle: toggle, remove: remove, clearFam: clearFam, active: active, scope: scope,
           matchedModes: matchedModes, priceSortable: priceSortable, label: label, sortList: sortList, modesIn: modesIn };
})();
/* ---- end Catalogue engine ---- */
