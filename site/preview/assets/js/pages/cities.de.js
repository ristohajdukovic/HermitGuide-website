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
const HG_DESTDATA = {"dests": [{"i": 0, "id": "vienna", "slug": "vienna", "state": "available", "country": "austria", "g": -1, "text": "Vienna Wien Wien Austria Österreich AT VIE wien vienna austria city wien vienna österreich austria stadt city"}, {"i": 1, "id": "prague", "slug": "prague", "state": "announced", "country": "czechia", "g": -1, "text": "Prag Prague Czechia Tschechien CZ PRG prague praha czech prag prague praha tschechien czech"}, {"i": 2, "id": "bratislava", "slug": "bratislava", "state": "announced", "country": "slovakia", "g": -1, "text": "Bratislava Slovakia Slowakei SK BTS bratislava slovakia bratislava pressburg slowakei slovakia"}, {"i": 3, "id": "budapest", "slug": "budapest", "state": "announced", "country": "hungary", "g": -1, "text": "Budapest Hungary Ungarn HU BUD budapest hungary budapest ungarn hungary"}, {"i": 4, "id": "ljubljana", "slug": "ljubljana", "state": "announced", "country": "slovenia", "g": -1, "text": "Ljubljana Slovenia Slowenien SI LJU ljubljana slovenia ljubljana laibach slowenien slovenia"}, {"i": 5, "id": "zagreb", "slug": "zagreb", "state": "announced", "country": "croatia", "g": -1, "text": "Zagreb Croatia Kroatien HR ZAG zagreb croatia zagreb agram kroatien croatia"}, {"i": 6, "id": "krakow", "slug": "krakow", "state": "announced", "country": "poland", "g": -1, "text": "Krakau Kraków Poland Polen PL KRK krakow kraków poland krakau krakow kraków polen poland"}], "groups": 0, "avail": [{"id": "", "label": "Alle Reiseziele", "show": true}, {"id": "available", "label": "Jetzt verfügbar", "show": true}, {"id": "coming-soon", "label": "Demnächst verfügbar", "show": true}, {"id": "unavailable", "label": "Vorübergehend nicht verfügbar", "show": false}], "labels": {"count": {"one": "[n] Reiseziel", "other": "[n] Reiseziele", "zero": "Keine Reiseziele"}, "none_q": "Kein Reiseziel passt zu „[q]“.", "none_filter": "Kein Reiseziel passt zu dieser Auswahl.", "none_both": "Kein Reiseziel passt zu „[q]“ mit dieser Verfügbarkeit.", "none_av_available": "Kein Reiseziel hat gerade verfügbare Touren.", "none_av_coming_soon": "Kein Reiseziel ist demnächst geplant.", "none_av_unavailable": "Kein Reiseziel hat nur vorübergehend nicht verfügbare Touren.", "reset": "Suche löschen", "reset_all": "Alle Reiseziele anzeigen", "reset_filters": "Suche und Filter löschen", "filter_label": "Anzeigen", "placeholder": "Reiseziel oder Land"}};
/* ---- Destination directory (components/destinations/directory.js), Tasks 08 and 08.1 ----
 * Filters the generated destination cards by a search term (HG_TEXT: names in every website language, local names,
 * country names and codes, the records' search keywords; accent-, case- and whitespace-insensitive) and by
 * availability. Data: HG_DESTDATA (generated). URL: ?q=… (replaceState while typing) and ?availability=available|
 * coming-soon|unavailable (one history entry per choice); other parameters are kept. CONTENT.md "Destinations".
 * Availability (derived states, see the renderer): available = at least one tour available now; coming-soon = no tour
 * available, upcoming tours or an announced place; unavailable = only temporarily unavailable tours. Destinations with
 * a page and no tours appear under All only.
 */
const HG_DIR = (function () {
  const D = HG_DESTDATA, fill = HG_TEXT.fill, L = D.labels;
  const MAXQ = 120;
  const AVAIL = new Set(D.avail.map((o) => o.id).filter(Boolean));
  const MATCH = new Map([['available', ['available']], ['coming-soon', ['soon', 'announced']], ['unavailable', ['paused']]]);
  D.dests.forEach((d) => { d.n = HG_TEXT.norm(d.text); });
  const cleanQ = (s) => { const q = String(s == null ? '' : s).replace(/\s+/g, ' ').trim().slice(0, MAXQ).trim(); return HG_TEXT.norm(q) ? q : ''; };
  const inAvail = (d, av) => !av || (MATCH.has(av) && MATCH.get(av).indexOf(d.state) !== -1);
  function parse(search) {
    let p; try { p = new URLSearchParams(search || ''); } catch (e) { p = new URLSearchParams(''); }
    const av = p.get('availability') || '';
    return { q: cleanQ(p.get('q')), av: AVAIL.has(av) ? av : '' };
  }
  function serialize(st, search) {
    let p; try { p = new URLSearchParams(search || ''); } catch (e) { p = new URLSearchParams(''); }
    p.delete('q'); p.delete('availability');
    if (cleanQ(st.q)) p.set('q', cleanQ(st.q));
    if (st.av && AVAIL.has(st.av)) p.set('availability', st.av);
    const out = p.toString();
    return out ? '?' + out : '';
  }
  function matches(d, st) { return inAvail(d, st.av) && HG_TEXT.match(d.n, HG_TEXT.norm(st.q)); }
  function url(st) { return location.pathname + serialize(st, location.search) + location.hash; }
  function init(c) {
    const st = parse(location.search);
    Object.assign(c.state, { dq: st.q, av: st.av });
    const clean = url(st);
    if (clean !== location.pathname + location.search + location.hash) history.replaceState(history.state, '', clean);
    window.addEventListener('popstate', () => { const s = parse(location.search); c.setState({ dq: s.q, av: s.av }); });
  }
  function vals(c) {
    const s = c.state, st = { q: cleanQ(s.dq), av: s.av || '' };
    const hit = D.dests.filter((d) => matches(d, st));
    const set = new Set(hit.map((d) => d.id));
    const v = {};
    D.dests.forEach((d) => { v['d' + d.i] = set.has(d.id) ? 'lc-li' : 'lc-li is-off'; });
    for (let g = 0; g < D.groups; g++) {                  // a country heading only with visible destinations
      const n = hit.filter((d) => d.g === g).length;
      v['gh' + g] = n === 0; v['gn' + g] = String(n);
    }
    v.dirCount = fill(HG_RT.pick(L.count, hit.length), { n: HG_RT.num(hit.length) });   // Task 11: the locale's plural rule
    v.dirEmpty = hit.length === 0;
    // say which choice produced nothing: the search, the availability, or both together
    v.dirEmptyText = st.q && st.av ? fill(L.none_both, { q: st.q }) : st.q ? fill(L.none_q, { q: st.q })
      : st.av ? L['none_av_' + st.av.replace('-', '_')] : L.none_filter;
    v.dirQ = s.dq || '';
    v.hasQ = !!st.q;
    v.dirActive = !!(st.q || st.av);
    v.onDirQ = (e) => { const q = e.target.value; c.setState({ dq: q }); history.replaceState(history.state, '', url({ q: q, av: st.av })); };
    v.clearQ = () => { c.setState({ dq: '' }); history.replaceState(history.state, '', url({ q: '', av: st.av })); setTimeout(() => { const i = document.getElementById('dq'); if (i) i.focus(); }, 30); };
    v.onDirKey = (e) => { if (e.key === 'Enter') e.preventDefault(); if (e.key === 'Escape' && c.state.dq) { e.preventDefault(); v.clearQ(); } };
    v.resetAll = () => { c.setState({ dq: '', av: '' }); history.pushState(history.state, '', url({ q: '', av: '' })); };
    const opts = D.avail.filter((o) => o.show || (o.id && o.id === st.av) || (!o.id && st.av && !D.avail.find((x) => x.id === st.av).show));
    v.hasAvail = opts.length > 0;
    v.availOpts = opts.map((o) => ({ label: o.label, pressed: (st.av === o.id) ? 'true' : 'false', cls: 'dir-av' + (st.av === o.id ? ' is-on' : ''),
      go: () => { if (st.av === o.id) return; c.setState({ av: o.id }); history.pushState(history.state, '', url({ q: st.q, av: o.id })); } }));
    v.dirLabels = L;
    return v;
  }
  return { init: init, vals: vals, parse: parse, serialize: serialize, matches: matches, cleanQ: cleanQ };
})();
/* ---- end Destination directory ---- */
const HG_RT = {
  lang: "de", speech: "de-AT",
  rule: (n) => n === 1 ? 'one' : 'other',
  m: {"demo.fail": "Dein Browser kann die Demo nicht vorlesen. Unter „So funktioniert’s“ siehst du, was die App kann.", "demo.fail_how": "Dein Browser kann die Demo nicht vorlesen. Die Schritte auf dieser Seite zeigen, was die App kann.", "demo.idle": "Drück auf Play, um Station 1 zu hören.", "demo.pause": "Geschichte pausieren", "demo.position": "Satz {i} von {n}", "demo.resume": "Ab dem Anfang von Satz {i} weiterhören", "demo.status.ended": "Demo beendet.", "demo.status.novoice": "Dein Browser kann die Demo nicht vorlesen.", "demo.status.paused": "Demo pausiert. Weiter geht es am Anfang dieses Satzes.", "demo.status.playing": "Die Demo läuft."},
  num(n) { return String(Math.trunc(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, "."); },
  plural(n) { return this.rule(Math.abs(Math.trunc(Number(n) || 0))); },
  pick(forms, n) { if (typeof forms === 'string') return forms; if (Number(n) === 0 && 'zero' in forms) return forms.zero; const c = this.plural(n); if (c in forms) return forms[c]; console.error('[HG_RT] plural form ' + c + ' missing'); return forms.other || Object.values(forms)[0]; },
  t(k, v) { const s = this.m[k]; if (s == null) { console.error('[HG_RT] missing text ' + k); return ''; } return String(typeof s === 'object' ? this.pick(s, v && v.n) : s).replace(/\{(\w+)\}/g, (m, x) => (v && x in v ? String(v[x]) : m)); }
};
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
    this.state = { menuOpen: false, dq: '', av: '' };
    HG_DIR.init(this);
  }
  renderVals() {
    const d = HG_DIR.vals(this);
    return {
      ...HG_NAV.vals(this),
      ...d,
      noQ: !d.hasQ, dirPh: HG_DESTDATA.labels.placeholder,
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
