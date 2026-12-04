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
const HG_CATDATA = {"tours": [{"id": "harbour-lights", "slug": "harbour-lights", "i": 0, "av": "available", "ord": 0, "title": "Harbour Lights (DE)", "country": "northmark", "city": "port-aster", "themes": ["history", "nature"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en", "de"], "price": {"k": "announced", "cur": "EUR", "minor": 899}, "preview": true, "page": true, "text": "Harbour Lights (DE) Ships, Salt and Signal Fires (DE) Fiktive Demonstrationstour in Port Aster. A fictional walk from the Harbour Gate to Lantern Lane. (DE) Port Aster Port Aster Nordmark Northmark Geschichte History Natur Nature port aster port aster fixture"}, {"id": "merchants-and-mints", "slug": "merchants-and-mints", "i": 1, "av": "available", "ord": 1, "title": "Merchants and Mints (DE)", "country": "northmark", "city": "port-aster", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 799}, "preview": true, "page": true, "text": "Merchants and Mints (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History port aster port aster fixture"}, {"id": "port-aster-after-dark", "slug": "port-aster-after-dark", "i": 2, "av": "available", "ord": 2, "title": "Port Aster After Dark (DE)", "country": "northmark", "city": "port-aster", "themes": ["nightlife", "history"], "modes": [["short", 45], ["full", 95]], "langs": ["en", "fr", "it"], "price": {"k": "announced", "cur": "EUR", "minor": 1299}, "preview": false, "page": true, "text": "Port Aster After Dark (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Nachtleben Nightlife Geschichte History port aster port aster fixture"}, {"id": "long-title-walk", "slug": "long-title-walk", "i": 3, "av": "available", "ord": 3, "title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "country": "northmark", "city": "port-aster", "themes": ["history", "food"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 650}, "preview": true, "page": true, "text": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History Essen & Trinken Food & drink port aster port aster fixture"}, {"id": "fish-market-flavours", "slug": "fish-market-flavours", "i": 4, "av": "coming_soon", "ord": 4, "title": "Fish Market Flavours (DE)", "country": "northmark", "city": "port-aster", "themes": ["food"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Fish Market Flavours (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Essen & Trinken Food & drink port aster port aster fixture"}, {"id": "pier-sketches", "slug": "pier-sketches", "i": 5, "av": "coming_soon", "ord": 5, "title": "Pier Sketches (DE)", "country": "northmark", "city": "port-aster", "themes": ["art"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Pier Sketches (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Art Kunst port aster port aster fixture"}, {"id": "elm-avenue", "slug": "elm-avenue", "i": 6, "av": "available", "ord": 6, "title": "Elm Avenue (DE)", "country": "northmark", "city": "elmbridge", "themes": ["nature"], "modes": [["balanced", 50]], "langs": ["de"], "price": {"k": "announced", "cur": "EUR", "minor": 500}, "preview": true, "page": true, "text": "Elm Avenue (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Natur Nature elmbridge ulmenbrück fixture"}, {"id": "bridges-of-elmbridge", "slug": "bridges-of-elmbridge", "i": 7, "av": "temporarily_unavailable", "ord": 7, "title": "Bridges of Elmbridge (DE)", "country": "northmark", "city": "elmbridge", "themes": ["history", "art"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 990}, "preview": true, "page": true, "text": "Bridges of Elmbridge (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Geschichte History Art Kunst elmbridge ulmenbrück fixture"}, {"id": "oldmere-cellars", "slug": "oldmere-cellars", "i": 8, "av": "coming_soon", "ord": 8, "title": "Oldmere Cellars (DE)", "country": "northmark", "city": "oldmere", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Oldmere Cellars (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Geschichte History oldmere altmeer fixture"}, {"id": "oldmere-gardens", "slug": "oldmere-gardens", "i": 9, "av": "coming_soon", "ord": 9, "title": "Oldmere Gardens (DE)", "country": "northmark", "city": "oldmere", "themes": ["nature"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Oldmere Gardens (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Natur Nature oldmere altmeer fixture"}, {"id": "oldmere-songs", "slug": "oldmere-songs", "i": 10, "av": "coming_soon", "ord": 10, "title": "Oldmere Songs (DE)", "country": "northmark", "city": "oldmere", "themes": ["music"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Oldmere Songs (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Music Musik oldmere altmeer fixture"}, {"id": "river-snow", "slug": "river-snow", "i": 11, "av": "available", "ord": 11, "title": "River Snow (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["nature"], "modes": [["short", 120], ["balanced", 180], ["full", 240]], "langs": ["de", "fr"], "price": {"k": "announced", "cur": "CHF", "minor": 1490}, "preview": true, "page": true, "text": "River Snow (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture"}, {"id": "vellen-music-halls", "slug": "vellen-music-halls", "i": 12, "av": "available", "ord": 12, "title": "Vellen Music Halls (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["music"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en", "de"], "price": {"k": "announced", "cur": "CZK", "minor": 29000}, "preview": true, "page": true, "text": "Vellen Music Halls (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Music Musik vellenstadt vellenstadt fixture"}, {"id": "old-town-vellen", "slug": "old-town-vellen", "i": 13, "av": "available", "ord": 13, "title": "Old Town Vellen (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 999}, "preview": true, "page": true, "text": "Old Town Vellen (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Geschichte History vellenstadt vellenstadt fixture"}, {"id": "vellen-coming", "slug": "vellen-coming", "i": 14, "av": "coming_soon", "ord": 14, "title": "Vellen Lakeshore (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["nature"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Vellen Lakeshore (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture"}, {"id": "cormorant-coast", "slug": "cormorant-coast", "i": 15, "av": "available", "ord": 15, "title": "Cormorant Coast (DE)", "country": "vellen", "city": "saint-aubrelle", "themes": ["nature"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en", "fr"], "price": {"k": "announced", "cur": "EUR", "minor": 1100}, "preview": true, "page": true, "text": "Cormorant Coast (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Natur Nature saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"id": "aubrelle-markets", "slug": "aubrelle-markets", "i": 16, "av": "available", "ord": 16, "title": "Aubrelle Markets (DE)", "country": "vellen", "city": "saint-aubrelle", "themes": ["food"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 450}, "preview": true, "page": true, "text": "Aubrelle Markets (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Essen & Trinken Food & drink saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"id": "aubrelle-coming", "slug": "aubrelle-coming", "i": 17, "av": "coming_soon", "ord": 17, "title": "Aubrelle Bell Towers (DE)", "country": "vellen", "city": "saint-aubrelle", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Aubrelle Bell Towers (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Geschichte History saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"id": "kiyora-temple-steps", "slug": "kiyora-temple-steps", "i": 18, "av": "available", "ord": 18, "title": "Kiyora Temple Steps (DE)", "country": "asterra", "city": "kiyora", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "JPY", "minor": 1200}, "preview": true, "page": true, "text": "Kiyora Temple Steps (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture"}, {"id": "kiyora-night-market", "slug": "kiyora-night-market", "i": 19, "av": "available", "ord": 19, "title": "Kiyora Night Market (DE)", "country": "asterra", "city": "kiyora", "themes": ["food", "nightlife"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "JPY", "minor": 980}, "preview": true, "page": true, "text": "Kiyora Night Market (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Essen & Trinken Food & drink Nachtleben Nightlife kiyora kiyora fixture"}, {"id": "kiyora-gardens", "slug": "kiyora-gardens", "i": 20, "av": "available", "ord": 20, "title": "Kiyora Gardens (DE)", "country": "asterra", "city": "kiyora", "themes": ["nature"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "JPY", "minor": 1500}, "preview": true, "page": true, "text": "Kiyora Gardens (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Natur Nature kiyora kiyora fixture"}, {"id": "kiyora-coming", "slug": "kiyora-coming", "i": 21, "av": "coming_soon", "ord": 21, "title": "Kiyora Harbour Lights (DE)", "country": "asterra", "city": "kiyora", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Kiyora Harbour Lights (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture"}, {"id": "greywater-mills", "slug": "greywater-mills", "i": 22, "av": "temporarily_unavailable", "ord": 22, "title": "Greywater Mills (DE)", "country": "vellen", "city": "greywater", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 800}, "preview": true, "page": true, "text": "Greywater Mills (DE) Fiktive Demonstrationstour in Grauwasser. Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic Geschichte History greywater grauwasser fixture"}], "fam": {"country": [{"id": "northmark", "label": "Nordmark"}, {"id": "vellen", "label": "Republik Vellensee"}, {"id": "asterra", "label": "Asterra"}], "city": [{"id": "port-aster", "label": "Port Aster", "country": "northmark"}, {"id": "elmbridge", "label": "Ulmenbrück", "country": "northmark"}, {"id": "oldmere", "label": "Altmeer", "country": "northmark"}, {"id": "vellenstadt", "label": "Vellenstadt", "country": "vellen"}, {"id": "saint-aubrelle", "label": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "country": "vellen"}, {"id": "kiyora", "label": "Kiyora", "country": "asterra"}, {"id": "greywater", "label": "Grauwasser", "country": "vellen"}], "theme": [{"id": "history", "label": "Geschichte"}, {"id": "food", "label": "Essen & Trinken"}, {"id": "nature", "label": "Natur"}, {"id": "music", "label": "Musik"}, {"id": "art", "label": "Kunst"}, {"id": "nightlife", "label": "Nachtleben"}], "duration": [{"id": "under-60", "label": "Unter 1 Stunde", "min": 0, "max": 59}, {"id": "60-120", "label": "1 – 2 Stunden", "min": 60, "max": 120}, {"id": "over-120", "label": "Über 2 Stunden", "min": 121, "max": null}], "language": [{"id": "en", "label": "Englisch"}, {"id": "de", "label": "Deutsch"}, {"id": "fr", "label": "Französisch"}, {"id": "it", "label": "Italienisch"}], "price": [{"id": "preview", "label": "Mit kostenloser Vorschau", "kind": "preview"}, {"id": "unannounced", "label": "Preis noch nicht bekannt", "kind": "unannounced"}], "availability": [{"id": "available", "label": "Jetzt verfügbar"}, {"id": "coming-soon", "label": "Demnächst"}, {"id": "unavailable", "label": "Vorübergehend nicht verfügbar"}]}, "cur": {"EUR": {"label": "EUR (€)", "digits": 2, "bands": [{"id": "eur-lt10", "lo": 0, "hi": 1000, "label": "Unter 10 €"}, {"id": "eur-10-20", "lo": 1000, "hi": 2000, "label": "10 € – 19,99 €"}, {"id": "eur-gte20", "lo": 2000, "hi": null, "label": "20 € und mehr"}]}, "CZK": {"label": "CZK (Kč)", "digits": 2, "bands": [{"id": "czk-lt200", "lo": 0, "hi": 20000, "label": "Unter 200 Kč"}, {"id": "czk-200-500", "lo": 20000, "hi": 50000, "label": "200 Kč – 499,99 Kč"}, {"id": "czk-gte500", "lo": 50000, "hi": null, "label": "500 Kč und mehr"}]}, "CHF": {"label": "CHF (CHF)", "digits": 2, "bands": [{"id": "chf-lt10", "lo": 0, "hi": 1000, "label": "Unter 10 CHF"}, {"id": "chf-10-20", "lo": 1000, "hi": 2000, "label": "10 CHF – 19,99 CHF"}, {"id": "chf-gte20", "lo": 2000, "hi": null, "label": "20 CHF und mehr"}]}, "JPY": {"label": "JPY (¥)", "digits": 0, "bands": [{"id": "jpy-lt1000", "lo": 0, "hi": 1000, "label": "Unter 1.000 ¥"}, {"id": "jpy-1000-2000", "lo": 1000, "hi": 2000, "label": "1.000 ¥ – 1.999 ¥"}, {"id": "jpy-gte2000", "lo": 2000, "hi": null, "label": "2.000 ¥ und mehr"}]}}, "modes": {"balanced": "Ausgewogen", "full": "Voll", "short": "Kurz"}, "labels": {"results.one": "[n] Tour", "results.other": "[n] Touren", "available": "[n] jetzt verfügbar", "soon": "[n] demnächst", "paused": "[n] vorübergehend nicht verfügbar", "none": "Keine passenden Touren", "search_for": "Touren zu „[q]“ anzeigen", "chip.remove": "[label] entfernen", "chip.search": "Suche: „[q]“", "chip.sort": "Sortierung: [label]", "clear_all": "Alle löschen", "clear_family": "Löschen", "empty.catalogue": "Noch gibt es keine Touren im Katalog. Wirf einen Blick auf die Städte, die wir vorbereiten.", "empty.search": "Keine Tour passt zu „[q]“.", "empty.filters": "Keine Tour passt zu diesen Filtern.", "invalid": "Einige Filter aus diesem Link gibt es nicht mehr; sie wurden weggelassen: [list].", "conflict": "[city] liegt nicht in [country], daher passt keine Tour zu beidem.", "remove": "[label] entfernen", "more": "[n] weitere anzeigen", "match": "Passt: [modes]", "match.join": " · ", "sort.needs_currency": "Wähle eine Währung, um nach Preis zu sortieren: Preise in verschiedenen Währungen lassen sich nicht vergleichen.", "apply.one": "1 Tour anzeigen", "apply.other": "[n] Touren anzeigen", "apply.none": "Keine passenden Touren", "summary.only_soon": "Mit dieser Auswahl ist gerade keine Tour verfügbar; [n] demnächst.", "active": "Aktive Filter", "cancel": "Abbrechen", "sort.cur_first": "[label] (zuerst unter Preis eine Währung wählen)", "themes_label": "Nach Thema stöbern", "clear_search": "Suche löschen", "clear_filters": "Filter löschen", "dismiss": "Ausblenden", "clear_family_aria": "[label] löschen", "cur_hint": "Wähle eine Währung, um Preisbereiche zu sehen."}, "fams": {"country": "Land", "city": "Stadt", "theme": "Thema", "duration": "Dauer", "language": "Sprache der Erzählung", "price": "Preis", "availability": "Verfügbarkeit", "currency": "Währung"}, "sorts": {"rec": "Empfohlen", "price-asc": "Preis: aufsteigend", "price-desc": "Preis: absteigend", "short": "Kürzeste zuerst", "long": "Längste zuerst"}, "minutes": {"45": "45 Min.", "50": "50 Min.", "75": "1 h 15", "95": "1 h 35", "105": "1 h 45", "120": "2 h", "140": "2 h 20", "180": "3 h", "240": "4 h"}, "page": 12, "soonPage": 6, "tours_href": "/preview/fixtures/de/tours/", "cities_href": "/preview/fixtures/de/cities/"};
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
const HG_INDEX = [{"badge": "HL", "title": "Harbour Lights (DE)", "sub": "Tour · Port Aster · 1 h 15 – 2 h 20 · 8,99 €", "href": "/preview/fixtures/de/tours/harbour-lights/", "keys": "Harbour Lights (DE) Ships, Salt and Signal Fires (DE) Fiktive Demonstrationstour in Port Aster. A fictional walk from the Harbour Gate to Lantern Lane. (DE) Port Aster Port Aster Nordmark Northmark Geschichte History Natur Nature port aster port aster fixture", "soon": false}, {"badge": "MAM", "title": "Merchants and Mints (DE)", "sub": "Tour · Port Aster · 1 h 15 – 2 h 20 · 7,99 €", "href": "/preview/fixtures/de/tours/merchants-and-mints/", "keys": "Merchants and Mints (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History port aster port aster fixture", "soon": false}, {"badge": "PAA", "title": "Port Aster After Dark (DE)", "sub": "Tour · Port Aster · 45 Min. – 1 h 35 · 12,99 €", "href": "/preview/fixtures/de/tours/port-aster-after-dark/", "keys": "Port Aster After Dark (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Nachtleben Nightlife Geschichte History port aster port aster fixture", "soon": false}, {"badge": "LTW", "title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "sub": "Tour · Port Aster · 1 h 15 – 2 h 20 · 6,50 €", "href": "/preview/fixtures/de/tours/long-title-walk/", "keys": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History Essen & Trinken Food & drink port aster port aster fixture", "soon": false}, {"badge": "FMF", "title": "Fish Market Flavours (DE)", "sub": "Tour · Port Aster · Demnächst", "href": "/preview/fixtures/de/tours/?q=Fish%20Market%20Flavours%20%28DE%29#tour-fish-market-flavours", "keys": "Fish Market Flavours (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Essen & Trinken Food & drink port aster port aster fixture", "soon": true}, {"badge": "PS", "title": "Pier Sketches (DE)", "sub": "Tour · Port Aster · Demnächst", "href": "/preview/fixtures/de/tours/?q=Pier%20Sketches%20%28DE%29#tour-pier-sketches", "keys": "Pier Sketches (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Art Kunst port aster port aster fixture", "soon": true}, {"badge": "EA", "title": "Elm Avenue (DE)", "sub": "Tour · Ulmenbrück · 50 Min. · 5,00 €", "href": "/preview/fixtures/de/tours/elm-avenue/", "keys": "Elm Avenue (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Natur Nature elmbridge ulmenbrück fixture", "soon": false}, {"badge": "BOE", "title": "Bridges of Elmbridge (DE)", "sub": "Tour · Ulmenbrück · Vorübergehend nicht verfügbar", "href": "/preview/fixtures/de/tours/bridges-of-elmbridge/", "keys": "Bridges of Elmbridge (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Geschichte History Art Kunst elmbridge ulmenbrück fixture", "soon": false}, {"badge": "OC", "title": "Oldmere Cellars (DE)", "sub": "Tour · Altmeer · Demnächst", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Cellars%20%28DE%29#tour-oldmere-cellars", "keys": "Oldmere Cellars (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Geschichte History oldmere altmeer fixture", "soon": true}, {"badge": "OG", "title": "Oldmere Gardens (DE)", "sub": "Tour · Altmeer · Demnächst", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Gardens%20%28DE%29#tour-oldmere-gardens", "keys": "Oldmere Gardens (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Natur Nature oldmere altmeer fixture", "soon": true}, {"badge": "OS", "title": "Oldmere Songs (DE)", "sub": "Tour · Altmeer · Demnächst", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Songs%20%28DE%29#tour-oldmere-songs", "keys": "Oldmere Songs (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Music Musik oldmere altmeer fixture", "soon": true}, {"badge": "RS", "title": "River Snow (DE)", "sub": "Tour · Vellenstadt · 2 h – 4 h · 14,90 CHF", "href": "/preview/fixtures/de/tours/river-snow/", "keys": "River Snow (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture", "soon": false}, {"badge": "VMH", "title": "Vellen Music Halls (DE)", "sub": "Tour · Vellenstadt · 1 h 15 – 2 h 20 · 290,00 Kč", "href": "/preview/fixtures/de/tours/vellen-music-halls/", "keys": "Vellen Music Halls (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Music Musik vellenstadt vellenstadt fixture", "soon": false}, {"badge": "OTV", "title": "Old Town Vellen (DE)", "sub": "Tour · Vellenstadt · 1 h 15 – 2 h 20 · 9,99 €", "href": "/preview/fixtures/de/tours/old-town-vellen/", "keys": "Old Town Vellen (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Geschichte History vellenstadt vellenstadt fixture", "soon": false}, {"badge": "VC", "title": "Vellen Lakeshore (DE)", "sub": "Tour · Vellenstadt · Demnächst", "href": "/preview/fixtures/de/tours/?q=Vellen%20Lakeshore%20%28DE%29#tour-vellen-coming", "keys": "Vellen Lakeshore (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture", "soon": true}, {"badge": "CC", "title": "Cormorant Coast (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 h 15 – 2 h 20 · 11,00 €", "href": "/preview/fixtures/de/tours/cormorant-coast/", "keys": "Cormorant Coast (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Natur Nature saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": false}, {"badge": "AM", "title": "Aubrelle Markets (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 h 15 – 2 h 20 · 4,50 €", "href": "/preview/fixtures/de/tours/aubrelle-markets/", "keys": "Aubrelle Markets (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Essen & Trinken Food & drink saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": false}, {"badge": "AC", "title": "Aubrelle Bell Towers (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · Demnächst", "href": "/preview/fixtures/de/tours/?q=Aubrelle%20Bell%20Towers%20%28DE%29#tour-aubrelle-coming", "keys": "Aubrelle Bell Towers (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Geschichte History saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": true}, {"badge": "KTS", "title": "Kiyora Temple Steps (DE)", "sub": "Tour · Kiyora · 1 h 15 – 2 h 20 · 1.200 ¥", "href": "/preview/fixtures/de/tours/kiyora-temple-steps/", "keys": "Kiyora Temple Steps (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture", "soon": false}, {"badge": "KNM", "title": "Kiyora Night Market (DE)", "sub": "Tour · Kiyora · 1 h 15 – 2 h 20 · 980 ¥", "href": "/preview/fixtures/de/tours/kiyora-night-market/", "keys": "Kiyora Night Market (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Essen & Trinken Food & drink Nachtleben Nightlife kiyora kiyora fixture", "soon": false}, {"badge": "KG", "title": "Kiyora Gardens (DE)", "sub": "Tour · Kiyora · 1 h 15 – 2 h 20 · 1.500 ¥", "href": "/preview/fixtures/de/tours/kiyora-gardens/", "keys": "Kiyora Gardens (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Natur Nature kiyora kiyora fixture", "soon": false}, {"badge": "KC", "title": "Kiyora Harbour Lights (DE)", "sub": "Tour · Kiyora · Demnächst", "href": "/preview/fixtures/de/tours/?q=Kiyora%20Harbour%20Lights%20%28DE%29#tour-kiyora-coming", "keys": "Kiyora Harbour Lights (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture", "soon": true}, {"badge": "GM", "title": "Greywater Mills (DE)", "sub": "Tour · Grauwasser · Vorübergehend nicht verfügbar", "href": "/preview/fixtures/de/tours/greywater-mills/", "keys": "Greywater Mills (DE) Fiktive Demonstrationstour in Grauwasser. Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic Geschichte History greywater grauwasser fixture", "soon": false}, {"badge": "PAS", "title": "Port Aster", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/port-aster/", "keys": "Port Aster Port Aster Nordmark Northmark port aster port aster fixture"}, {"badge": "ELM", "title": "Ulmenbrück", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/elmbridge/", "keys": "Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark elmbridge ulmenbrück fixture"}, {"badge": "OLD", "title": "Altmeer", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/oldmere/", "keys": "Altmeer Oldmere Oldmere Nordmark Northmark oldmere altmeer fixture"}, {"badge": "VEL", "title": "Vellenstadt", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/vellenstadt/", "keys": "Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic vellenstadt vellenstadt fixture"}, {"badge": "SAB", "title": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/saint-aubrelle/", "keys": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"badge": "KIY", "title": "Kiyora", "sub": "Stadt · Asterra · jetzt verfügbar", "href": "/preview/fixtures/de/cities/kiyora/", "keys": "Kiyora Kiyora Asterra kiyora kiyora fixture"}, {"badge": "LAN", "title": "Laternenbucht", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/lantern-bay/", "keys": "Lantern Bay Laternenbucht Lantern Bay Nordmark Northmark lantern bay laternenbucht fixture"}, {"badge": "GRY", "title": "Grauwasser", "sub": "Stadt · Republik Vellensee · demnächst", "href": "/preview/fixtures/de/cities/greywater/", "keys": "Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic greywater grauwasser fixture"}];
const HG_SEARCH = {
  labels: {"popular": "Gerade beliebt", "one": "{n} Ergebnis", "other": "{n} Ergebnisse", "all": "Touren zu „[q]“ anzeigen"},
  tours: "/preview/fixtures/de/tours/",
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
