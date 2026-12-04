import { DCLogic, mount } from '../dc.js';
/* ---- Search text (components/catalogue/text.js), Task 07 ----
 * One normalisation for every search on the site: the Tours catalogue (HG_CAT) and the search suggestions (HG_SEARCH).
 */
const HG_TEXT = {
  // lower case, accents folded (Kraków → krakow, Ü → u), ß → ss, punctuation and runs of spaces → one space
  norm(s) {
    return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/[łŁ]/g, 'l').replace(/[øØ]/g, 'o')
      .replace(/[đĐ]/g, 'd').replace(/[æÆ]/g, 'ae').replace(/[œŒ]/g, 'oe').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  },
  // [name] placeholders in catalogue labels (literal replacement: a visitor's "$&" stays text)
  fill(str, map) { return String(str).replace(/\[(\w+)\]/g, (m, k) => (k in map ? String(map[k]) : m)); },
  // every word of the query must occur in the text (word starts or inside words)
  match(normText, normQuery) {
    if (!normQuery) return true;
    return normQuery.split(' ').every((w) => normText.indexOf(w) !== -1);
  }
};
/* ---- end Search text ---- */
const HG_CATDATA = {"tours": [{"id": "imperial-vienna", "slug": "imperial-vienna", "i": 0, "av": "available", "ord": 0, "title": "Kaiserliches Wien", "country": "austria", "city": "vienna", "themes": ["history"], "modes": [["short", 90], ["balanced", 120], ["full", 150]], "langs": ["en", "de"], "price": {"k": "announced", "cur": "EUR", "minor": 699}, "preview": true, "page": true, "text": "Kaiserliches Wien Hof, Kultur und Stadtleben Hof, Kultur und Stadtleben, von der Staatsoper zum Heldenplatz. Von der Staatsoper zum Heldenplatz, durch die Straßen, die der Hof, seine Musiker und seine Kaffeehäuser geprägt haben. Vienna Wien Wien Austria Österreich Geschichte History kaiserlich kaiserliches imperial geschichte history habsburg hofburg oper opera tour spaziergang walk wien vienna österreich austria stadt city"}, {"id": "smells-of-vienna", "slug": "smells-of-vienna", "i": 1, "av": "coming_soon", "ord": 1, "title": "Düfte Wiens", "country": "austria", "city": "vienna", "themes": ["food"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Düfte Wiens Märkte, Bäckereien und Gewürzläden, immer der Nase nach. Vienna Wien Wien Austria Österreich Essen & Trinken Food & drink wien vienna österreich austria stadt city"}, {"id": "dark-history-of-vienna", "slug": "dark-history-of-vienna", "i": 2, "av": "coming_soon", "ord": 2, "title": "Dunkle Geschichte Wiens", "country": "austria", "city": "vienna", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Dunkle Geschichte Wiens Pest, Grüfte und Hinrichtungen, nach Sonnenuntergang. Vienna Wien Wien Austria Österreich Geschichte History wien vienna österreich austria stadt city"}, {"id": "coffee-houses-of-vienna", "slug": "coffee-houses-of-vienna", "i": 3, "av": "coming_soon", "ord": 3, "title": "Wiener Kaffeehäuser", "country": "austria", "city": "vienna", "themes": ["food"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Wiener Kaffeehäuser Die Tische, an denen Schriftsteller, Spione und Revolutionäre saßen. Vienna Wien Wien Austria Österreich Essen & Trinken Food & drink wien vienna österreich austria stadt city"}, {"id": "gardens-and-parks-of-vienna", "slug": "gardens-and-parks-of-vienna", "i": 4, "av": "coming_soon", "ord": 4, "title": "Gärten & Parks in Wien", "country": "austria", "city": "vienna", "themes": ["nature"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Gärten & Parks in Wien Schlossgärten, Stadtparks und die Geschichten, die in ihnen wurzeln. Vienna Wien Wien Austria Österreich Natur Nature wien vienna österreich austria stadt city"}, {"id": "music-of-vienna", "slug": "music-of-vienna", "i": 5, "av": "coming_soon", "ord": 5, "title": "Musik in Wien", "country": "austria", "city": "vienna", "themes": ["music"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Musik in Wien Von Mozart bis Strauss, durch die Straßen, in denen sie spielten. Vienna Wien Wien Austria Österreich Music Musik wien vienna österreich austria stadt city"}], "fam": {"country": [{"id": "austria", "label": "Österreich"}], "city": [{"id": "vienna", "label": "Wien", "country": "austria"}], "theme": [{"id": "history", "label": "Geschichte"}, {"id": "food", "label": "Essen & Trinken"}, {"id": "nature", "label": "Natur"}, {"id": "music", "label": "Musik"}], "duration": [{"id": "under-60", "label": "Unter 1 Stunde", "min": 0, "max": 59}, {"id": "60-120", "label": "1 – 2 Stunden", "min": 60, "max": 120}, {"id": "over-120", "label": "Über 2 Stunden", "min": 121, "max": null}], "language": [{"id": "en", "label": "Englisch"}, {"id": "de", "label": "Deutsch"}], "price": [{"id": "preview", "label": "Mit kostenloser Vorschau", "kind": "preview"}, {"id": "unannounced", "label": "Preis noch nicht bekannt", "kind": "unannounced"}], "availability": [{"id": "available", "label": "Jetzt verfügbar"}, {"id": "coming-soon", "label": "Demnächst"}, {"id": "unavailable", "label": "Vorübergehend nicht verfügbar"}]}, "cur": {"EUR": {"label": "EUR (€)", "digits": 2, "bands": [{"id": "eur-lt10", "lo": 0, "hi": 1000, "label": "Unter 10 €"}, {"id": "eur-10-20", "lo": 1000, "hi": 2000, "label": "10 € – 19,99 €"}, {"id": "eur-gte20", "lo": 2000, "hi": null, "label": "20 € und mehr"}]}}, "modes": {"balanced": "Ausgewogen", "full": "Voll", "short": "Kurz"}, "labels": {"results.one": "[n] Tour", "results.other": "[n] Touren", "available": "[n] jetzt verfügbar", "soon": "[n] demnächst", "paused": "[n] vorübergehend nicht verfügbar", "none": "Keine passenden Touren", "search_for": "Touren zu „[q]“ anzeigen", "chip.remove": "[label] entfernen", "chip.search": "Suche: „[q]“", "chip.sort": "Sortierung: [label]", "clear_all": "Alle löschen", "clear_family": "Löschen", "empty.catalogue": "Noch gibt es keine Touren im Katalog. Wirf einen Blick auf die Städte, die wir vorbereiten.", "empty.search": "Keine Tour passt zu „[q]“.", "empty.filters": "Keine Tour passt zu diesen Filtern.", "invalid": "Einige Filter aus diesem Link gibt es nicht mehr; sie wurden weggelassen: [list].", "conflict": "[city] liegt nicht in [country], daher passt keine Tour zu beidem.", "remove": "[label] entfernen", "more": "[n] weitere anzeigen", "match": "Passt: [modes]", "match.join": " · ", "sort.needs_currency": "Wähle eine Währung, um nach Preis zu sortieren: Preise in verschiedenen Währungen lassen sich nicht vergleichen.", "apply.one": "1 Tour anzeigen", "apply.other": "[n] Touren anzeigen", "apply.none": "Keine passenden Touren", "summary.only_soon": "Mit dieser Auswahl ist gerade keine Tour verfügbar; [n] demnächst.", "active": "Aktive Filter", "cancel": "Abbrechen", "sort.cur_first": "[label] (zuerst unter Preis eine Währung wählen)", "themes_label": "Nach Thema stöbern", "clear_search": "Suche löschen", "clear_filters": "Filter löschen", "dismiss": "Ausblenden", "clear_family_aria": "[label] löschen", "cur_hint": "Wähle eine Währung, um Preisbereiche zu sehen."}, "fams": {"country": "Land", "city": "Stadt", "theme": "Thema", "duration": "Dauer", "language": "Sprache der Erzählung", "price": "Preis", "availability": "Verfügbarkeit", "currency": "Währung"}, "sorts": {"rec": "Empfohlen", "price-asc": "Preis: aufsteigend", "price-desc": "Preis: absteigend", "short": "Kürzeste zuerst", "long": "Längste zuerst"}, "minutes": {"90": "1 h 30", "120": "2 h", "150": "2 h 30"}, "page": 12, "soonPage": 6, "tours_href": "/preview/de/tours/", "cities_href": "/preview/de/cities/"};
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
const HG_INDEX = [{"badge": "IV", "title": "Kaiserliches Wien", "sub": "Tour · Wien · 1 h 30 – 2 h 30 · 6,99 €", "href": "/preview/de/tours/imperial-vienna/", "keys": "Kaiserliches Wien Hof, Kultur und Stadtleben Hof, Kultur und Stadtleben, von der Staatsoper zum Heldenplatz. Von der Staatsoper zum Heldenplatz, durch die Straßen, die der Hof, seine Musiker und seine Kaffeehäuser geprägt haben. Vienna Wien Wien Austria Österreich Geschichte History kaiserlich kaiserliches imperial geschichte history habsburg hofburg oper opera tour spaziergang walk wien vienna österreich austria stadt city", "soon": false}, {"badge": "SV", "title": "Düfte Wiens", "sub": "Tour · Wien · Demnächst", "href": "/preview/de/tours/?q=D%C3%BCfte%20Wiens#tour-smells-of-vienna", "keys": "Düfte Wiens Märkte, Bäckereien und Gewürzläden, immer der Nase nach. Vienna Wien Wien Austria Österreich Essen & Trinken Food & drink wien vienna österreich austria stadt city", "soon": true}, {"badge": "DH", "title": "Dunkle Geschichte Wiens", "sub": "Tour · Wien · Demnächst", "href": "/preview/de/tours/?q=Dunkle%20Geschichte%20Wiens#tour-dark-history-of-vienna", "keys": "Dunkle Geschichte Wiens Pest, Grüfte und Hinrichtungen, nach Sonnenuntergang. Vienna Wien Wien Austria Österreich Geschichte History wien vienna österreich austria stadt city", "soon": true}, {"badge": "CH", "title": "Wiener Kaffeehäuser", "sub": "Tour · Wien · Demnächst", "href": "/preview/de/tours/?q=Wiener%20Kaffeeh%C3%A4user#tour-coffee-houses-of-vienna", "keys": "Wiener Kaffeehäuser Die Tische, an denen Schriftsteller, Spione und Revolutionäre saßen. Vienna Wien Wien Austria Österreich Essen & Trinken Food & drink wien vienna österreich austria stadt city", "soon": true}, {"badge": "GP", "title": "Gärten & Parks in Wien", "sub": "Tour · Wien · Demnächst", "href": "/preview/de/tours/?q=G%C3%A4rten%20%26%20Parks%20in%20Wien#tour-gardens-and-parks-of-vienna", "keys": "Gärten & Parks in Wien Schlossgärten, Stadtparks und die Geschichten, die in ihnen wurzeln. Vienna Wien Wien Austria Österreich Natur Nature wien vienna österreich austria stadt city", "soon": true}, {"badge": "MV", "title": "Musik in Wien", "sub": "Tour · Wien · Demnächst", "href": "/preview/de/tours/?q=Musik%20in%20Wien#tour-music-of-vienna", "keys": "Musik in Wien Von Mozart bis Strauss, durch die Straßen, in denen sie spielten. Vienna Wien Wien Austria Österreich Music Musik wien vienna österreich austria stadt city", "soon": true}, {"badge": "VIE", "title": "Wien", "sub": "Stadt · Österreich · jetzt verfügbar", "href": "/preview/de/cities/vienna/", "keys": "Vienna Wien Wien Austria Österreich wien vienna österreich austria stadt city"}, {"badge": "PRG", "title": "Prag", "sub": "Stadt · Tschechien · demnächst", "href": "/preview/de/cities/#prague", "keys": "Prag Prague  Czechia Tschechien prag prague praha tschechien czech"}, {"badge": "BTS", "title": "Bratislava", "sub": "Stadt · Slowakei · demnächst", "href": "/preview/de/cities/#bratislava", "keys": "Bratislava  Slovakia Slowakei bratislava pressburg slowakei slovakia"}, {"badge": "BUD", "title": "Budapest", "sub": "Stadt · Ungarn · demnächst", "href": "/preview/de/cities/#budapest", "keys": "Budapest  Hungary Ungarn budapest ungarn hungary"}, {"badge": "LJU", "title": "Ljubljana", "sub": "Stadt · Slowenien · demnächst", "href": "/preview/de/cities/#ljubljana", "keys": "Ljubljana  Slovenia Slowenien ljubljana laibach slowenien slovenia"}, {"badge": "ZAG", "title": "Zagreb", "sub": "Stadt · Kroatien · demnächst", "href": "/preview/de/cities/#zagreb", "keys": "Zagreb  Croatia Kroatien zagreb agram kroatien croatia"}, {"badge": "KRK", "title": "Krakau", "sub": "Stadt · Polen · demnächst", "href": "/preview/de/cities/#krakow", "keys": "Krakau Kraków  Poland Polen krakau krakow kraków polen poland"}];
const HG_SEARCH = {
  labels: {"popular": "Gerade beliebt", "one": "{n} Ergebnis", "other": "{n} Ergebnisse", "all": "Touren zu „[q]“ anzeigen"},
  tours: "/preview/de/tours/",
  index: HG_INDEX.map((it) => ({ it: it, n: HG_TEXT.norm(it.title + ' ' + it.sub + ' ' + it.keys) })),
  vals(c) {
    const s = c.state, q = s.q || '', t = HG_TEXT.norm(q);
    const raw = t ? HG_SEARCH.index.filter((x) => HG_TEXT.match(x.n, t)).map((x) => x.it) : HG_INDEX.filter((x) => !x.soon).slice(0, 3);
    const close = () => { clearTimeout(c._bt); c.setState({ focus: false }); };
    const term = q.replace(/\s+/g, ' ').trim();
    const allHref = HG_SEARCH.tours + (term ? '?q=' + encodeURIComponent(term) : '') + (location.search.indexOf('font=one') !== -1 ? (term ? '&' : '?') + 'font=one' : '');
    // submit: the Tours page filters its catalogue in place (onSearch); any other page opens the catalogue
    const submit = () => { close(); if (typeof c.onSearch === 'function') c.onSearch(term); else location.href = allHref; };
    return {
      q: q,
      onQ: (e) => c.setState({ q: e.target.value, focus: true }),
      onFocus: () => { clearTimeout(c._bt); c.setState({ focus: true }); },
      onBlur: (e) => { const n = e && e.relatedTarget; if (n && n.closest && n.closest('.tsearch')) return; clearTimeout(c._bt); c._bt = setTimeout(() => c.setState({ focus: false }), 180); },
      onKey: (e) => { if (e.key === 'Escape' && c.state.focus) { e.preventDefault(); close(); } },
      onFormKey: (e) => { if (e.key === 'Enter' && e.target && e.target.id === 'q') { e.preventDefault(); submit(); } },
      onGo: (e) => { e.preventDefault(); submit(); },
      onAll: (e) => { if (typeof c.onSearch === 'function') { e.preventDefault(); submit(); } else close(); },
      closePop: close,
      showPop: s.focus,
      showPopStr: s.focus ? 'true' : 'false',
      popLabel: t ? HG_SEARCH.labels[raw.length === 1 ? 'one' : 'other'].replace('{n}', raw.length) : HG_SEARCH.labels.popular,
      results: raw.slice(0, 8).map((r) => ({ ...r, go: close })),
      noResults: !!t && raw.length === 0,
      hasTerm: !!t, allHref: allHref, allLabel: HG_TEXT.fill(HG_SEARCH.labels.all, { q: term }),
    };
  },
};
/* ---- Tours page (components/catalogue/tours-page.js), Task 07 ----
 * The Tours page's state and bindings on top of the catalogue engine (HG_CAT). No catalogue rule lives here: results,
 * counts, sorting, chips, conflicts and the URL format all come from HG_CAT. This file owns the interaction:
 *   - applied state (state.st) = the URL; committed actions push one history entry (never per keystroke);
 *   - the mobile filter sheet edits a pending copy (state.pend); Apply commits it, Cancel / Escape / close discard it;
 *   - "Show more" keeps its position in history.state, so Back from a tour page returns to the same list.
 * DESIGN.md "Catalogue" describes the layout and the states.
 */
const HG_TOURS = (function () {
  const C = HG_CAT, D = C.D;
  const lbl = {};
  Object.keys(D.labels).forEach((k) => { lbl[k.replace(/\./g, '_')] = D.labels[k]; });
  const fill = HG_TEXT.fill;
  const clone = (x) => JSON.parse(JSON.stringify(x));
  const plural = (base, n) => fill(D.labels[base + (n === 1 ? '.one' : '.other')], { n: n });
  // options that exist anywhere in the catalogue (an option no listed tour has is never offered)
  const present = {};
  C.FAMS.forEach((f) => {
    const ids = (D.fam[f] || []).map((o) => o.id);
    if (f === 'price') Object.keys(D.cur).forEach((cur) => D.cur[cur].bands.forEach((b) => ids.push(b.id)));
    ids.forEach((id) => {
      const st = C.empty(); st.f[f] = [id];
      present[f + ':' + id] = D.tours.filter((t) => C.matches(t, st)).length;
    });
  });
  const total = D.tours.length;
  const nCur = Object.keys(D.cur).length;

  function url(st) { return location.pathname + C.serialize(st, location.search); }
  function hs() { return history.state && typeof history.state === 'object' ? history.state : {}; }
  function focusLater(sel) {
    setTimeout(() => { const el = typeof sel === 'string' ? document.querySelector(sel) : sel(); if (el) el.focus({ preventScroll: false }); }, 30);
  }
  function lock(on) { document.documentElement.classList.toggle('cx-lock', !!on); }
  // Sorting sets each card's CSS order; the cards are then moved in the document too, so reading and Tab order follow
  // what is on screen (runs after the render, keeps the focused element focused)
  function reorder() {
    if (typeof document === 'undefined') return;
    document.querySelectorAll('.cx-grid').forEach((ul) => {
      const lis = Array.prototype.slice.call(ul.children);
      const want = lis.slice().sort((a, b) => (parseInt(a.style.order, 10) || 0) - (parseInt(b.style.order, 10) || 0));
      if (want.every((li, i) => li === lis[i])) return;
      const act = document.activeElement;
      want.forEach((li) => ul.appendChild(li));
      if (act && act !== document.activeElement && document.contains(act)) act.focus({ preventScroll: true });
    });
  }

  function commit(c, st) {
    const href = url(st);
    if (href !== location.pathname + location.search) history.pushState({ cxLim: D.page, cxSoon: D.soonPage }, '', href);
    c.setState({ st: st, q: st.q, lim: D.page, soonLim: D.soonPage, invalid: [] });
  }
  // a change from the filter controls: pending while the sheet is open, applied at once otherwise
  function change(c, st) {
    if (c.state.fOpen) c.setState({ pend: st });
    else commit(c, st);
  }
  function closeSheet(c, apply) {
    const st = c.state.pend;
    lock(false);
    c.setState({ fOpen: false, pend: null });
    if (apply && st) commit(c, st);
    focusLater('.fp-open');
  }

  function init(c) {
    const p = C.parse(location.search);
    const h = hs();
    Object.assign(c.state, { st: p.state, q: p.state.q, invalid: p.invalid, lim: h.cxLim || D.page, soonLim: h.cxSoon || D.soonPage,
      fOpen: false, pend: null, open: {} });
    // values a link names that do not exist (any more) are reported and dropped from the address
    if (p.invalid.length) history.replaceState(Object.assign({}, h), '', url(p.state) + location.hash);
    c.onSearch = (term) => commit(c, Object.assign(clone(c.state.st), { q: term }));
    window.addEventListener('popstate', () => {
      const q = C.parse(location.search), s = hs();
      lock(false);
      c.setState({ st: q.state, q: q.state.q, invalid: q.invalid, lim: s.cxLim || D.page, soonLim: s.cxSoon || D.soonPage, fOpen: false, pend: null });
    });
    if (window.matchMedia) {   // the sheet is a small-screen control: widening the window closes it without applying
      const mq = window.matchMedia('(min-width: 981px)');
      const on = (e) => { if (e.matches && c.state.fOpen) closeSheet(c, false); };
      if (mq.addEventListener) mq.addEventListener('change', on);
    }
  }

  function vals(c) {
    const s = c.state, st = s.st, ed = s.fOpen && s.pend ? s.pend : st;
    const r = C.results(st);
    const rEd = ed === st ? r : C.results(ed);
    const fac = C.facets(ed);
    const facA = ed === st ? fac : C.facets(st);
    const v = { lbl: lbl, fams: D.fams };
    if (typeof queueMicrotask === 'function') queueMicrotask(reorder);

    /* cards: one class/order/match binding per catalogue card (the markup is generated, never rebuilt) */
    const pos = {};
    r.available.forEach((t, i) => { pos[t.id] = [i, i < s.lim]; });
    r.paused.forEach((t, i) => { pos[t.id] = [i, true]; });
    r.soon.forEach((t, i) => { pos[t.id] = [i, i < s.soonLim]; });
    D.tours.forEach((t) => {
      const p = pos[t.id];
      v['c' + t.i] = p && p[1] ? 'lc-li' : 'lc-li is-off';
      v['o' + t.i] = 'order:' + (p ? p[0] : 0);
      const mm = C.matchedModes(t, st);
      v['m' + t.i] = mm.length ? fill(D.labels.match, { modes: mm.map((m) => (D.modes[m[0]] || m[0]) + ' ' + (D.minutes[m[1]] || m[1])).join(D.labels['match.join']) }) : '';
    });

    /* result summary (role=status) */
    const parts = [];
    if (r.total) {
      parts.push(plural('results', r.total));
      const kinds = [r.nAv && fill(D.labels.available, { n: r.nAv }), r.nPaused && fill(D.labels.paused, { n: r.nPaused }), r.nSoon && fill(D.labels.soon, { n: r.nSoon })].filter(Boolean);
      if (kinds.length > 1 || (kinds.length === 1 && r.nAv !== r.total)) parts.push(...kinds);
    }
    v.countLabel = r.total ? parts.join(' · ') : D.labels.none;
    v.nAv = r.nAv; v.nPaused = r.nPaused; v.nSoon = r.nSoon;
    v.hideAv = r.nAv === 0; v.hidePaused = r.nPaused === 0; v.hideSoon = r.nSoon === 0;
    v.moreAv = r.nAv > s.lim; v.moreAvLabel = fill(D.labels.more, { n: Math.min(D.page, r.nAv - s.lim) });
    v.moreSoon = r.nSoon > s.soonLim; v.moreSoonLabel = fill(D.labels.more, { n: Math.min(D.soonPage, r.nSoon - s.soonLim) });
    const more = (key, list, step) => () => {
      const from = s[key], to = from + step, first = list[from];
      const patch = {}; patch[key] = to;
      const keep = Object.assign({}, hs()); keep[key === 'lim' ? 'cxLim' : 'cxSoon'] = to;
      history.replaceState(keep, '');
      c.setState(patch);
      if (first) focusLater(() => { const li = document.getElementById('tour-' + first.slug); return li && li.querySelector('.lc'); });
    };
    v.showMoreAv = more('lim', r.available, D.page);
    v.showMoreSoon = more('soonLim', r.soon, D.soonPage);

    /* empty and exceptional states (the empty catalogue is static markup) */
    const filtersOn = C.FAMS.some((f) => st.f[f].length);
    v.showEmpty = total > 0 && r.total === 0;
    v.emptyText = st.q && !filtersOn ? fill(D.labels['empty.search'], { q: st.q }) : D.labels['empty.filters'];
    v.emptyActs = [];
    if (st.q) v.emptyActs.push({ label: D.labels.clear_search, go: () => commit(c, Object.assign(clone(st), { q: '' })) });
    if (filtersOn) v.emptyActs.push({ label: D.labels.clear_filters, go: () => { const n = C.empty(); n.q = st.q; n.sort = st.sort; commit(c, n); } });
    const onlySoonAsked = st.f.availability.length === 1 && st.f.availability[0] === 'coming-soon';
    v.soonOnly = C.active(st) && r.nAv === 0 && r.nPaused === 0 && r.nSoon > 0 && !onlySoonAsked;
    v.soonOnlyText = fill(D.labels['summary.only_soon'], { n: r.nSoon });

    /* chips (applied state) */
    v.chips = C.chips(st).map((ch) => {
      const fam = ch.kind === 'f' || ch.kind === 'cur' ? D.fams[ch.fam] : '';
      return { fam: fam, label: ch.label, aria: fill(D.labels['chip.remove'], { label: (fam ? fam + ': ' : '') + ch.label }), rm: () => commit(c, C.remove(st, ch)) };
    });
    v.hasChips = v.chips.length > 0;
    v.clearAll = () => commit(c, C.empty());
    v.fBadge = (() => { const n = C.FAMS.reduce((a, f) => a + st.f[f].length, 0); return n ? ' (' + n + ')' : ''; })();
    v.invalidText = s.invalid && s.invalid.length ? fill(D.labels.invalid, { list: s.invalid.join(', ') }) : '';
    v.dismissInvalid = () => c.setState({ invalid: [] });
    v.conflicts = C.conflicts(st).map((k) => {
      const country = st.f.country.map((x) => C.label('country', x)).join(' / ');
      const city = C.label('city', k.city);
      return { text: fill(D.labels.conflict, { city: city, country: country }),
               rmCity: () => commit(c, C.remove(st, { kind: 'f', fam: 'city', id: k.city })), rmCityL: fill(D.labels.remove, { label: city }),
               rmCountry: () => commit(c, C.clearFam(st, 'country')), rmCountryL: fill(D.labels.remove, { label: country }) };
    });

    /* sort: price only within one currency */
    const priceOk = C.priceSortable(st);
    // without a currency the price options stay in the list, disabled, and say what they need; the note under the
    // toolbar appears when a link asks for a price sort that cannot apply
    const needCur = nCur > 1 && !priceOk;
    v.sortOpts = C.SORTS.map((id) => {
      const off = id.indexOf('price') === 0 && !priceOk;
      return { id: id, label: off && needCur ? fill(D.labels['sort.cur_first'], { label: D.sorts[id] }) : D.sorts[id], on: st.sort === id, off: off && id !== st.sort };
    });
    v.sortNote = needCur && st.sort.indexOf('price') === 0;
    v.sortDesc = v.sortNote ? 'cx-sort-note' : false;
    v.onSort = (e) => commit(c, Object.assign(clone(st), { sort: e.target.value }));

    /* theme shortcuts: the theme filter itself, as links (they also work as plain links) */
    const th = facA.theme.filter((o) => present['theme:' + o.id] || o.on);
    v.hasThemes = th.length >= 2;
    v.themes = th.map((o) => {
      const next = C.toggle(st, 'theme', o.id);
      return { label: o.label, n: o.n, cls: 'cx-theme' + (o.on ? ' is-on' : '') + (o.n === 0 && !o.on ? ' is-zero' : ''), cur: o.on ? 'true' : false,
               href: url(next), go: (e) => { e.preventDefault(); commit(c, next); } };
    });

    /* filter panel groups (pending state while the sheet is open) */
    const groups = [];
    C.FAMS.forEach((f) => {
      const opts = fac[f].filter((o) => present[f + ':' + o.id] || o.on);
      const sel = ed.f[f].length;
      // a family appears when it can change the results (one option every tour has does not), or when it holds a selection
      if (!opts.length) return;
      if (f !== 'price' && opts.length === 1 && !sel && present[f + ':' + opts[0].id] === total) return;
      const g = { f: f, label: D.fams[f], pid: 'fg-' + f, nOn: sel ? String(sel) : '', hasOn: sel > 0,
                  clear: () => change(c, C.clearFam(ed, f)), clearAria: fill(D.labels.clear_family_aria, { label: D.fams[f] }) };
      g.opts = opts.map((o) => {
        const off = !o.on && o.n === 0;
        return { label: o.label, n: o.n, onStr: o.on ? 'true' : 'false', off: off, cls: 'fo' + (off ? ' is-zero' : ''),
                 tog: () => { if (!off) change(c, C.toggle(ed, f, o.id)); } };
      });
      g.hasCur = f === 'price' && nCur > 1;
      g.cur = g.hasCur ? fac.currency.map((o) => ({ label: o.label, n: o.n, onStr: o.on ? 'true' : 'false', cls: 'fo fo-radio', tog: () => change(c, C.toggle(ed, 'currency', o.id)) })) : [];
      g.curHint = g.hasCur && !C.scope(ed);
      groups.push(g);
    });
    groups.forEach((g, i) => {
      const open = g.f in s.open ? s.open[g.f] : (i < 5 || g.hasOn);
      g.openStr = open ? 'true' : 'false'; g.shut = !open;
      g.tog = () => { const o = Object.assign({}, c.state.open); o[g.f] = !open; c.setState({ open: o }); };
    });
    v.groups = groups;
    v.pendActive = C.FAMS.some((f) => ed.f[f].length) || (!!ed.cur && nCur > 1);
    v.clearPanel = () => { const n = C.empty(); n.q = ed.q; n.sort = ed.sort; change(c, n); };

    /* the small-screen sheet */
    v.fpCls = s.fOpen ? 'fp cx-fp is-open' : 'fp cx-fp';
    v.fOpenStr = s.fOpen ? 'true' : 'false';
    v.fpRole = s.fOpen ? 'dialog' : false;
    v.fpModal = s.fOpen ? 'true' : false;
    v.bgInert = !!s.fOpen;
    v.openF = () => { lock(true); c.setState({ fOpen: true, pend: clone(c.state.st) }); focusLater('#fp-h'); };
    v.cancelF = () => { if (c.state.fOpen) closeSheet(c, false); };
    v.applyF = () => closeSheet(c, true);
    v.fpKey = (e) => { if (e.key === 'Escape' && c.state.fOpen) { e.preventDefault(); closeSheet(c, false); } };
    v.applyLabel = rEd.total === 0 ? D.labels['apply.none'] : plural('apply', rEd.total);
    v.applyOff = false;
    return v;
  }
  return { init: init, vals: vals, commit: commit };
})();
/* ---- end Tours page ---- */
const HG_NAV = {
  labels: {"menu": "Menü", "close": "Schließen"},
  init(c) {
    c.setMenu = (open, refocus) => {
      c.setState({ menuOpen: open });
      if (typeof document === 'undefined') return;
      document.documentElement.classList.toggle('menu-open', open);
      setTimeout(() => {
        const t = open ? document.querySelector('#mnav a') : (refocus ? document.querySelector('.menu-btn') : null);
        if (t) t.focus({ preventScroll: true });   // the header is sticky: focus must not scroll the page to its static position
      }, 40);
    };
    if (typeof window === 'undefined') return;
    const shut = () => { if (c.state.menuOpen) c.setMenu(false); };
    window.addEventListener('pageshow', shut);
    try { window.matchMedia('(min-width: 981px)').addEventListener('change', (e) => { if (e.matches) shut(); }); } catch (e) {}
  },
  vals(c) {
    const open = !!c.state.menuOpen;
    return {
      menuOpen: open,
      menuOpenStr: open ? 'true' : 'false',
      menuLabel: open ? HG_NAV.labels.close : HG_NAV.labels.menu,
      toggleMenu: () => c.setMenu(!c.state.menuOpen),
      menuKey: (e) => { if (e.key === 'Escape' && c.state.menuOpen) c.setMenu(false, true); },
      menuPick: (e) => { if (c.state.menuOpen && e.target.closest && e.target.closest('a')) c.setMenu(false); },
    };
  },
};
class Component extends DCLogic {
  constructor(props) {
    super(props);
    HG_NAV.init(this);
    this.state = { menuOpen: false, q: '', focus: false };
    HG_TOURS.init(this);
  }
  renderVals() {
    return {
      ...HG_NAV.vals(this),
      ...HG_SEARCH.vals(this),
      ...HG_TOURS.vals(this),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
