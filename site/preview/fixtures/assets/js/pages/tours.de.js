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
const HG_CATDATA = {"tours": [{"id": "harbour-lights", "slug": "harbour-lights", "i": 0, "av": "available", "ord": 0, "title": "Harbour Lights (DE)", "country": "northmark", "city": "port-aster", "themes": ["history", "nature"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en", "de"], "price": {"k": "announced", "cur": "EUR", "minor": 899}, "preview": true, "page": true, "text": "Harbour Lights (DE) Ships, Salt and Signal Fires (DE) Fiktive Demonstrationstour in Port Aster. A fictional walk from the Harbour Gate to Lantern Lane. (DE) Port Aster Port Aster Nordmark Northmark Geschichte History Natur Nature port aster port aster fixture"}, {"id": "long-shore-walk", "slug": "long-shore-walk", "i": 1, "av": "available", "ord": 1, "title": "Der lange Uferweg (DE)", "country": "northmark", "city": "port-aster", "themes": ["nature"], "modes": [["quick-look", 150], ["deep-dive", 240]], "langs": ["en", "de", "fr", "it"], "price": {"k": "announced", "cur": "CHF", "minor": 1490}, "preview": true, "page": true, "text": "Der lange Uferweg (DE) Fiktiver Rundweg mit dreißig Stationen in Port Aster. Eine fiktive Runde am ganzen Ufer, gebaut zum Testen einer langen Route, eigener Modi und einer Hörprobe. Port Aster Port Aster Nordmark Northmark Natur Nature port aster port aster fixture"}, {"id": "merchants-and-mints", "slug": "merchants-and-mints", "i": 2, "av": "available", "ord": 2, "title": "Merchants and Mints (DE)", "country": "northmark", "city": "port-aster", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 799}, "preview": true, "page": true, "text": "Merchants and Mints (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History port aster port aster fixture"}, {"id": "port-aster-after-dark", "slug": "port-aster-after-dark", "i": 3, "av": "available", "ord": 3, "title": "Port Aster After Dark (DE)", "country": "northmark", "city": "port-aster", "themes": ["nightlife", "history"], "modes": [["short", 45], ["full", 95]], "langs": ["en", "fr", "it"], "price": {"k": "announced", "cur": "EUR", "minor": 1299}, "preview": false, "page": true, "text": "Port Aster After Dark (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Nachtleben Nightlife Geschichte History port aster port aster fixture"}, {"id": "long-title-walk", "slug": "long-title-walk", "i": 4, "av": "available", "ord": 4, "title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "country": "northmark", "city": "port-aster", "themes": ["history", "food"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 650}, "preview": true, "page": true, "text": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History Essen & Trinken Food & drink port aster port aster fixture"}, {"id": "fish-market-flavours", "slug": "fish-market-flavours", "i": 5, "av": "coming_soon", "ord": 5, "title": "Fish Market Flavours (DE)", "country": "northmark", "city": "port-aster", "themes": ["food"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Fish Market Flavours (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Essen & Trinken Food & drink port aster port aster fixture"}, {"id": "pier-sketches", "slug": "pier-sketches", "i": 6, "av": "coming_soon", "ord": 6, "title": "Pier Sketches (DE)", "country": "northmark", "city": "port-aster", "themes": ["art"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Pier Sketches (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Art Kunst port aster port aster fixture"}, {"id": "elm-avenue", "slug": "elm-avenue", "i": 7, "av": "available", "ord": 7, "title": "Elm Avenue (DE)", "country": "northmark", "city": "elmbridge", "themes": ["nature"], "modes": [["balanced", 50]], "langs": ["de"], "price": {"k": "announced", "cur": "EUR", "minor": 500}, "preview": true, "page": true, "text": "Elm Avenue (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Natur Nature elmbridge ulmenbrück fixture"}, {"id": "bridges-of-elmbridge", "slug": "bridges-of-elmbridge", "i": 8, "av": "temporarily_unavailable", "ord": 8, "title": "Bridges of Elmbridge (DE)", "country": "northmark", "city": "elmbridge", "themes": ["history", "art"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 990}, "preview": true, "page": true, "text": "Bridges of Elmbridge (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Geschichte History Art Kunst elmbridge ulmenbrück fixture"}, {"id": "oldmere-cellars", "slug": "oldmere-cellars", "i": 9, "av": "coming_soon", "ord": 9, "title": "Oldmere Cellars (DE)", "country": "northmark", "city": "oldmere", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Oldmere Cellars (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Geschichte History oldmere altmeer fixture"}, {"id": "oldmere-gardens", "slug": "oldmere-gardens", "i": 10, "av": "coming_soon", "ord": 10, "title": "Oldmere Gardens (DE)", "country": "northmark", "city": "oldmere", "themes": ["nature"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Oldmere Gardens (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Natur Nature oldmere altmeer fixture"}, {"id": "oldmere-songs", "slug": "oldmere-songs", "i": 11, "av": "coming_soon", "ord": 11, "title": "Oldmere Songs (DE)", "country": "northmark", "city": "oldmere", "themes": ["music"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Oldmere Songs (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Music Musik oldmere altmeer fixture"}, {"id": "river-snow", "slug": "river-snow", "i": 12, "av": "available", "ord": 12, "title": "River Snow (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["nature"], "modes": [["short", 120], ["balanced", 180], ["full", 240]], "langs": ["de", "fr"], "price": {"k": "announced", "cur": "CHF", "minor": 1490}, "preview": true, "page": true, "text": "River Snow (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture"}, {"id": "vellen-music-halls", "slug": "vellen-music-halls", "i": 13, "av": "available", "ord": 13, "title": "Vellen Music Halls (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["music"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en", "de"], "price": {"k": "announced", "cur": "CZK", "minor": 29000}, "preview": true, "page": true, "text": "Vellen Music Halls (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Music Musik vellenstadt vellenstadt fixture"}, {"id": "old-town-vellen", "slug": "old-town-vellen", "i": 14, "av": "available", "ord": 14, "title": "Old Town Vellen (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 999}, "preview": true, "page": true, "text": "Old Town Vellen (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Geschichte History vellenstadt vellenstadt fixture"}, {"id": "vellen-coming", "slug": "vellen-coming", "i": 15, "av": "coming_soon", "ord": 15, "title": "Vellen Lakeshore (DE)", "country": "vellen", "city": "vellenstadt", "themes": ["nature"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Vellen Lakeshore (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture"}, {"id": "cormorant-coast", "slug": "cormorant-coast", "i": 16, "av": "available", "ord": 16, "title": "Cormorant Coast (DE)", "country": "vellen", "city": "saint-aubrelle", "themes": ["nature"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en", "fr"], "price": {"k": "announced", "cur": "EUR", "minor": 1100}, "preview": true, "page": true, "text": "Cormorant Coast (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Natur Nature saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"id": "aubrelle-markets", "slug": "aubrelle-markets", "i": 17, "av": "available", "ord": 17, "title": "Aubrelle Markets (DE)", "country": "vellen", "city": "saint-aubrelle", "themes": ["food"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 450}, "preview": true, "page": true, "text": "Aubrelle Markets (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Essen & Trinken Food & drink saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"id": "aubrelle-coming", "slug": "aubrelle-coming", "i": 18, "av": "coming_soon", "ord": 18, "title": "Aubrelle Bell Towers (DE)", "country": "vellen", "city": "saint-aubrelle", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Aubrelle Bell Towers (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Geschichte History saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"id": "kiyora-temple-steps", "slug": "kiyora-temple-steps", "i": 19, "av": "available", "ord": 19, "title": "Kiyora Temple Steps (DE)", "country": "asterra", "city": "kiyora", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "JPY", "minor": 1200}, "preview": true, "page": true, "text": "Kiyora Temple Steps (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture"}, {"id": "kiyora-night-market", "slug": "kiyora-night-market", "i": 20, "av": "available", "ord": 20, "title": "Kiyora Night Market (DE)", "country": "asterra", "city": "kiyora", "themes": ["food", "nightlife"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "JPY", "minor": 980}, "preview": true, "page": true, "text": "Kiyora Night Market (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Essen & Trinken Food & drink Nachtleben Nightlife kiyora kiyora fixture"}, {"id": "kiyora-gardens", "slug": "kiyora-gardens", "i": 21, "av": "available", "ord": 21, "title": "Kiyora Gardens (DE)", "country": "asterra", "city": "kiyora", "themes": ["nature"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "JPY", "minor": 1500}, "preview": true, "page": true, "text": "Kiyora Gardens (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Natur Nature kiyora kiyora fixture"}, {"id": "kiyora-coming", "slug": "kiyora-coming", "i": 22, "av": "coming_soon", "ord": 22, "title": "Kiyora Harbour Lights (DE)", "country": "asterra", "city": "kiyora", "themes": ["history"], "modes": [], "langs": [], "price": {"k": "unannounced"}, "preview": false, "page": false, "text": "Kiyora Harbour Lights (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture"}, {"id": "greywater-mills", "slug": "greywater-mills", "i": 23, "av": "temporarily_unavailable", "ord": 23, "title": "Greywater Mills (DE)", "country": "vellen", "city": "greywater", "themes": ["history"], "modes": [["short", 75], ["balanced", 105], ["full", 140]], "langs": ["en"], "price": {"k": "announced", "cur": "EUR", "minor": 800}, "preview": true, "page": true, "text": "Greywater Mills (DE) Fiktive Demonstrationstour in Grauwasser. Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic Geschichte History greywater grauwasser fixture"}], "fam": {"country": [{"id": "northmark", "label": "Nordmark"}, {"id": "vellen", "label": "Republik Vellensee"}, {"id": "asterra", "label": "Asterra"}], "city": [{"id": "port-aster", "label": "Port Aster", "country": "northmark"}, {"id": "elmbridge", "label": "Ulmenbrück", "country": "northmark"}, {"id": "oldmere", "label": "Altmeer", "country": "northmark"}, {"id": "vellenstadt", "label": "Vellenstadt", "country": "vellen"}, {"id": "saint-aubrelle", "label": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "country": "vellen"}, {"id": "kiyora", "label": "Kiyora", "country": "asterra"}, {"id": "greywater", "label": "Grauwasser", "country": "vellen"}], "theme": [{"id": "history", "label": "Geschichte"}, {"id": "food", "label": "Essen & Trinken"}, {"id": "nature", "label": "Natur"}, {"id": "music", "label": "Musik"}, {"id": "art", "label": "Kunst"}, {"id": "nightlife", "label": "Nachtleben"}], "duration": [{"id": "under-60", "label": "Unter 1 Stunde", "min": 0, "max": 59}, {"id": "60-120", "label": "1 – 2 Stunden", "min": 60, "max": 120}, {"id": "over-120", "label": "Über 2 Stunden", "min": 121, "max": null}], "language": [{"id": "en", "label": "Englisch"}, {"id": "de", "label": "Deutsch"}, {"id": "fr", "label": "Französisch"}, {"id": "it", "label": "Italienisch"}], "price": [{"id": "preview", "label": "Mit kostenloser Vorschau", "kind": "preview"}, {"id": "unannounced", "label": "Preis noch nicht bekannt", "kind": "unannounced"}], "availability": [{"id": "available", "label": "Jetzt verfügbar"}, {"id": "coming-soon", "label": "Demnächst verfügbar"}, {"id": "unavailable", "label": "Vorübergehend nicht verfügbar"}]}, "cur": {"EUR": {"label": "EUR (€)", "digits": 2, "bands": [{"id": "eur-lt10", "lo": 0, "hi": 1000, "label": "Unter 10 €"}, {"id": "eur-10-20", "lo": 1000, "hi": 2000, "label": "10,00 € – 19,99 €"}, {"id": "eur-gte20", "lo": 2000, "hi": null, "label": "20 € und mehr"}]}, "CZK": {"label": "CZK (Kč)", "digits": 2, "bands": [{"id": "czk-lt200", "lo": 0, "hi": 20000, "label": "Unter 200 Kč"}, {"id": "czk-200-500", "lo": 20000, "hi": 50000, "label": "200,00 Kč – 499,99 Kč"}, {"id": "czk-gte500", "lo": 50000, "hi": null, "label": "500 Kč und mehr"}]}, "CHF": {"label": "CHF", "digits": 2, "bands": [{"id": "chf-lt10", "lo": 0, "hi": 1000, "label": "Unter 10 CHF"}, {"id": "chf-10-20", "lo": 1000, "hi": 2000, "label": "10,00 CHF – 19,99 CHF"}, {"id": "chf-gte20", "lo": 2000, "hi": null, "label": "20 CHF und mehr"}]}, "JPY": {"label": "JPY (¥)", "digits": 0, "bands": [{"id": "jpy-lt1000", "lo": 0, "hi": 1000, "label": "Unter 1.000 ¥"}, {"id": "jpy-1000-2000", "lo": 1000, "hi": 2000, "label": "1.000 ¥ – 1.999 ¥"}, {"id": "jpy-gte2000", "lo": 2000, "hi": null, "label": "2.000 ¥ und mehr"}]}}, "modes": {"balanced": "Ausgewogen", "full": "Vollständig", "short": "Kurz", "quick-look": "Kurzer Blick", "deep-dive": "Ausführlich"}, "labels": {"results": {"one": "[n] Tour", "other": "[n] Touren", "zero": "Keine Touren"}, "available": "[n] jetzt verfügbar", "soon": "[n] demnächst verfügbar", "paused": "[n] vorübergehend nicht verfügbar", "none": "Keine passenden Touren", "search_for": "Touren zu „[q]“ anzeigen", "chip.remove": "[label] entfernen", "chip.search": "Suche: „[q]“", "chip.sort": "Sortierung: [label]", "clear_all": "Alle löschen", "clear_family": "Löschen", "empty.catalogue": "Noch gibt es keine Touren im Katalog. Wirf einen Blick auf die Städte, die wir vorbereiten.", "empty.search": "Keine Tour passt zu „[q]“.", "empty.filters": "Keine Tour passt zu diesen Filtern.", "invalid": "Einige Filter aus diesem Link gibt es nicht mehr; sie wurden weggelassen: [list].", "conflict": "[city] liegt nicht in [country], daher passt keine Tour zu beidem.", "remove": "[label] entfernen", "more": "[n] weitere anzeigen", "match": "Passt: [modes]", "match.join": " · ", "sort.needs_currency": "Wähle eine Währung, um nach Preis zu sortieren: Preise in verschiedenen Währungen lassen sich nicht vergleichen.", "apply": {"one": "1 Tour anzeigen", "other": "[n] Touren anzeigen"}, "apply.none": "Keine passenden Touren", "summary.only_soon": "Mit dieser Auswahl ist gerade keine Tour verfügbar; [n] demnächst.", "active": "Aktive Filter", "cancel": "Abbrechen", "sort.cur_first": "[label] (zuerst unter Preis eine Währung wählen)", "or_hint": "Mehrere Häkchen in einer Gruppe zeigen Touren, die zu einem davon passen.", "cur_any": "Alle Währungen", "themes_label": "Nach Thema stöbern", "clear_search": "Suche löschen", "clear_filters": "Filter löschen", "dismiss": "Ausblenden", "clear_family_aria": "[label] löschen", "cur_hint": "Wähle eine Währung, um Preisbereiche zu sehen."}, "fams": {"country": "Land", "city": "Stadt", "theme": "Thema", "duration": "Dauer", "language": "Sprache der Erzählung", "price": "Preis", "availability": "Verfügbarkeit", "currency": "Währung"}, "sorts": {"rec": "Empfohlen", "price-asc": "Preis: aufsteigend", "price-desc": "Preis: absteigend", "short": "Kürzeste zuerst", "long": "Längste zuerst"}, "minutes": {"45": "45 Min.", "50": "50 Min.", "75": "1 Std. 15 Min.", "95": "1 Std. 35 Min.", "105": "1 Std. 45 Min.", "120": "2 Std.", "140": "2 Std. 20 Min.", "150": "2 Std. 30 Min.", "180": "3 Std.", "240": "4 Std."}, "page": 12, "soonPage": 6, "pausedPage": 6, "tours_href": "/preview/fixtures/de/tours/", "cities_href": "/preview/fixtures/de/cities/"};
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
const HG_INDEX = [{"badge": "HL", "title": "Harbour Lights (DE)", "sub": "Tour · Port Aster · 1 Std. 15 – 2 Std. 20 Min. · 8,99 €", "href": "/preview/fixtures/de/tours/harbour-lights/", "keys": "Harbour Lights (DE) Ships, Salt and Signal Fires (DE) Fiktive Demonstrationstour in Port Aster. A fictional walk from the Harbour Gate to Lantern Lane. (DE) Port Aster Port Aster Nordmark Northmark Geschichte History Natur Nature port aster port aster fixture", "soon": false}, {"badge": "LSW", "title": "Der lange Uferweg (DE)", "sub": "Tour · Port Aster · 2 Std. 30 Min. – 4 Std. · 14,90 CHF", "href": "/preview/fixtures/de/tours/long-shore-walk/", "keys": "Der lange Uferweg (DE) Fiktiver Rundweg mit dreißig Stationen in Port Aster. Eine fiktive Runde am ganzen Ufer, gebaut zum Testen einer langen Route, eigener Modi und einer Hörprobe. Port Aster Port Aster Nordmark Northmark Natur Nature port aster port aster fixture", "soon": false}, {"badge": "MAM", "title": "Merchants and Mints (DE)", "sub": "Tour · Port Aster · 1 Std. 15 – 2 Std. 20 Min. · 7,99 €", "href": "/preview/fixtures/de/tours/merchants-and-mints/", "keys": "Merchants and Mints (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History port aster port aster fixture", "soon": false}, {"badge": "PAA", "title": "Port Aster After Dark (DE)", "sub": "Tour · Port Aster · 45 Min. – 1 Std. 35 Min. · 12,99 €", "href": "/preview/fixtures/de/tours/port-aster-after-dark/", "keys": "Port Aster After Dark (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Nachtleben Nightlife Geschichte History port aster port aster fixture", "soon": false}, {"badge": "LTW", "title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "sub": "Tour · Port Aster · 1 Std. 15 – 2 Std. 20 Min. · 6,50 €", "href": "/preview/fixtures/de/tours/long-title-walk/", "keys": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History Essen & Trinken Food & drink port aster port aster fixture", "soon": false}, {"badge": "FMF", "title": "Fish Market Flavours (DE)", "sub": "Tour · Port Aster · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Fish%20Market%20Flavours%20%28DE%29#tour-fish-market-flavours", "keys": "Fish Market Flavours (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Essen & Trinken Food & drink port aster port aster fixture", "soon": true}, {"badge": "PS", "title": "Pier Sketches (DE)", "sub": "Tour · Port Aster · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Pier%20Sketches%20%28DE%29#tour-pier-sketches", "keys": "Pier Sketches (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Art Kunst port aster port aster fixture", "soon": true}, {"badge": "EA", "title": "Elm Avenue (DE)", "sub": "Tour · Ulmenbrück · 50 Min. · 5,00 €", "href": "/preview/fixtures/de/tours/elm-avenue/", "keys": "Elm Avenue (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Natur Nature elmbridge ulmenbrück fixture", "soon": false}, {"badge": "BOE", "title": "Bridges of Elmbridge (DE)", "sub": "Tour · Ulmenbrück · Vorübergehend nicht verfügbar", "href": "/preview/fixtures/de/tours/bridges-of-elmbridge/", "keys": "Bridges of Elmbridge (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Geschichte History Art Kunst elmbridge ulmenbrück fixture", "soon": false}, {"badge": "OC", "title": "Oldmere Cellars (DE)", "sub": "Tour · Altmeer · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Cellars%20%28DE%29#tour-oldmere-cellars", "keys": "Oldmere Cellars (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Geschichte History oldmere altmeer fixture", "soon": true}, {"badge": "OG", "title": "Oldmere Gardens (DE)", "sub": "Tour · Altmeer · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Gardens%20%28DE%29#tour-oldmere-gardens", "keys": "Oldmere Gardens (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Natur Nature oldmere altmeer fixture", "soon": true}, {"badge": "OS", "title": "Oldmere Songs (DE)", "sub": "Tour · Altmeer · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Songs%20%28DE%29#tour-oldmere-songs", "keys": "Oldmere Songs (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Music Musik oldmere altmeer fixture", "soon": true}, {"badge": "RS", "title": "River Snow (DE)", "sub": "Tour · Vellenstadt · 2 Std. – 4 Std. · 14,90 CHF", "href": "/preview/fixtures/de/tours/river-snow/", "keys": "River Snow (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture", "soon": false}, {"badge": "VMH", "title": "Vellen Music Halls (DE)", "sub": "Tour · Vellenstadt · 1 Std. 15 – 2 Std. 20 Min. · 290,00 Kč", "href": "/preview/fixtures/de/tours/vellen-music-halls/", "keys": "Vellen Music Halls (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Music Musik vellenstadt vellenstadt fixture", "soon": false}, {"badge": "OTV", "title": "Old Town Vellen (DE)", "sub": "Tour · Vellenstadt · 1 Std. 15 – 2 Std. 20 Min. · 9,99 €", "href": "/preview/fixtures/de/tours/old-town-vellen/", "keys": "Old Town Vellen (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Geschichte History vellenstadt vellenstadt fixture", "soon": false}, {"badge": "VC", "title": "Vellen Lakeshore (DE)", "sub": "Tour · Vellenstadt · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Vellen%20Lakeshore%20%28DE%29#tour-vellen-coming", "keys": "Vellen Lakeshore (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture", "soon": true}, {"badge": "CC", "title": "Cormorant Coast (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 Std. 15 – 2 Std. 20 Min. · 11,00 €", "href": "/preview/fixtures/de/tours/cormorant-coast/", "keys": "Cormorant Coast (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Natur Nature saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": false}, {"badge": "AM", "title": "Aubrelle Markets (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 Std. 15 – 2 Std. 20 Min. · 4,50 €", "href": "/preview/fixtures/de/tours/aubrelle-markets/", "keys": "Aubrelle Markets (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Essen & Trinken Food & drink saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": false}, {"badge": "AC", "title": "Aubrelle Bell Towers (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Aubrelle%20Bell%20Towers%20%28DE%29#tour-aubrelle-coming", "keys": "Aubrelle Bell Towers (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Geschichte History saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": true}, {"badge": "KTS", "title": "Kiyora Temple Steps (DE)", "sub": "Tour · Kiyora · 1 Std. 15 – 2 Std. 20 Min. · 1.200 ¥", "href": "/preview/fixtures/de/tours/kiyora-temple-steps/", "keys": "Kiyora Temple Steps (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture", "soon": false}, {"badge": "KNM", "title": "Kiyora Night Market (DE)", "sub": "Tour · Kiyora · 1 Std. 15 – 2 Std. 20 Min. · 980 ¥", "href": "/preview/fixtures/de/tours/kiyora-night-market/", "keys": "Kiyora Night Market (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Essen & Trinken Food & drink Nachtleben Nightlife kiyora kiyora fixture", "soon": false}, {"badge": "KG", "title": "Kiyora Gardens (DE)", "sub": "Tour · Kiyora · 1 Std. 15 – 2 Std. 20 Min. · 1.500 ¥", "href": "/preview/fixtures/de/tours/kiyora-gardens/", "keys": "Kiyora Gardens (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Natur Nature kiyora kiyora fixture", "soon": false}, {"badge": "KC", "title": "Kiyora Harbour Lights (DE)", "sub": "Tour · Kiyora · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Kiyora%20Harbour%20Lights%20%28DE%29#tour-kiyora-coming", "keys": "Kiyora Harbour Lights (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture", "soon": true}, {"badge": "GM", "title": "Greywater Mills (DE)", "sub": "Tour · Grauwasser · Vorübergehend nicht verfügbar", "href": "/preview/fixtures/de/tours/greywater-mills/", "keys": "Greywater Mills (DE) Fiktive Demonstrationstour in Grauwasser. Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic Geschichte History greywater grauwasser fixture", "soon": false}, {"badge": "PAS", "title": "Port Aster", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/port-aster/", "keys": "Port Aster Port Aster Nordmark Northmark port aster port aster fixture"}, {"badge": "ELM", "title": "Ulmenbrück", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/elmbridge/", "keys": "Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark elmbridge ulmenbrück fixture"}, {"badge": "OLD", "title": "Altmeer", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/oldmere/", "keys": "Altmeer Oldmere Oldmere Nordmark Northmark oldmere altmeer fixture"}, {"badge": "VEL", "title": "Vellenstadt", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/vellenstadt/", "keys": "Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic vellenstadt vellenstadt fixture"}, {"badge": "SAB", "title": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/saint-aubrelle/", "keys": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"badge": "KIY", "title": "Kiyora", "sub": "Stadt · Asterra · jetzt verfügbar", "href": "/preview/fixtures/de/cities/kiyora/", "keys": "Kiyora Kiyora Asterra kiyora kiyora fixture"}, {"badge": "LAN", "title": "Laternenbucht", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/lantern-bay/", "keys": "Lantern Bay Laternenbucht Lantern Bay Nordmark Northmark lantern bay laternenbucht fixture"}, {"badge": "GRY", "title": "Grauwasser", "sub": "Stadt · Republik Vellensee · demnächst", "href": "/preview/fixtures/de/cities/greywater/", "keys": "Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic greywater grauwasser fixture"}];
const HG_SEARCH = {
  labels: {"popular": "Gerade beliebt", "results": {"one": "{n} Ergebnis", "other": "{n} Ergebnisse", "zero": "Keine Ergebnisse"}, "all": "Touren zu „[q]“ anzeigen"},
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
      popLabel: t ? HG_RT.pick(HG_SEARCH.labels.results, raw.length).replace('{n}', HG_RT.num(raw.length)) : HG_SEARCH.labels.popular,
      results: raw.slice(0, 8).map((r) => ({ ...r, go: close })),
      noResults: !!t && raw.length === 0,
      hasTerm: !!t, allHref: allHref, allLabel: HG_TEXT.fill(HG_SEARCH.labels.all, { q: term }),
    };
  },
};
/* ---- Tours page (components/catalogue/tours-page.js), Tasks 07 and 07.1 ----
 * The Tours page's state and bindings on top of the catalogue engine (HG_CAT). No catalogue rule lives here: results,
 * counts, sorting, chips, conflicts and the URL format all come from HG_CAT. This file owns the interaction:
 *   - applied state (state.st) = the URL; committed actions push one history entry (never per keystroke);
 *   - the mobile filter sheet edits a pending copy (state.pend); Apply commits it, Cancel / Escape / close discard it;
 *   - each availability section has its own "Show more" extent (state.lim), kept in history.state, so Back from a
 *     tour page returns to the same list;
 *   - a link to #tour-<slug> (an upcoming tour found by search) reveals and scrolls to that card.
 * DESIGN.md "Catalogue" describes the layout and the states.
 */
const HG_TOURS = (function () {
  const C = HG_CAT, D = C.D, own = C.own;
  const lbl = {};
  Object.keys(D.labels).forEach((k) => { lbl[k.replace(/\./g, '_')] = D.labels[k]; });
  const fill = HG_TEXT.fill;
  const clone = (x) => JSON.parse(JSON.stringify(x));
  const plural = (base, n) => fill(HG_RT.pick(D.labels[base], n), { n: HG_RT.num(n) });   // Task 11: the locale's plural rule
  const SECS = ['av', 'paused', 'soon'];
  const PAGE = { av: D.page, paused: D.pausedPage, soon: D.soonPage };   // site.json → catalogue.*page_size
  const firstLim = () => ({ av: PAGE.av, paused: PAGE.paused, soon: PAGE.soon });
  // options that exist anywhere in the catalogue (an option no listed tour has is never offered)
  const present = new Map();
  C.FAMS.forEach((f) => {
    const ids = (own(D.fam, f) ? D.fam[f] : []).map((o) => o.id);
    if (f === 'price') Object.keys(D.cur).forEach((cur) => (D.cur[cur].bands || []).forEach((b) => ids.push(b.id)));
    ids.forEach((id) => {
      const st = C.empty(); st.f[f] = [id];
      present.set(f + ':' + id, D.tours.filter((t) => C.matches(t, st)).length);
    });
  });
  const total = D.tours.length;
  const nCur = Object.keys(D.cur).length;

  function url(st) { return location.pathname + C.serialize(st, location.search); }
  function hs() { return history.state && typeof history.state === 'object' ? history.state : {}; }
  function limFrom(h) {        // the extent kept in history.state, never smaller than one page per section
    const l = firstLim(), k = h && h.cxLim;
    if (k && typeof k === 'object') SECS.forEach((s) => { const v = parseInt(k[s], 10); if (v > l[s]) l[s] = v; });
    return l;
  }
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
  // #tour-<slug>: raise that section's extent so the card is shown, then bring it into view below the sticky header
  function reveal(c, slug) {
    const t = D.tours.find((x) => x.slug === slug);
    if (!t) return;
    const r = C.results(c.state.st);
    const sec = t.av === 'available' ? ['av', r.available] : t.av === 'coming_soon' ? ['soon', r.soon] : ['paused', r.paused];
    const i = sec[1].findIndex((x) => x.id === t.id);
    if (i === -1) return;
    if (i >= c.state.lim[sec[0]]) {
      const lim = Object.assign({}, c.state.lim);
      lim[sec[0]] = Math.ceil((i + 1) / PAGE[sec[0]]) * PAGE[sec[0]];
      history.replaceState(Object.assign({}, hs(), { cxLim: lim }), '');
      c.setState({ lim: lim });
    }
    setTimeout(() => {
      const li = document.getElementById('tour-' + slug), card = li && li.querySelector('.lc');
      if (!card) return;
      const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      li.scrollIntoView({ block: 'start', behavior: still ? 'auto' : 'smooth' });
      card.focus({ preventScroll: true });
    }, 60);
  }

  function commit(c, st) {
    const href = url(st);
    if (href !== location.pathname + location.search) history.pushState({ cxLim: firstLim() }, '', href);
    c.setState({ st: st, q: st.q, lim: firstLim(), invalid: [] });
  }
  // a change from the filter controls: pending while the sheet is open, applied at once otherwise
  function change(c, st) {
    if (c.state.fOpen) c.setState({ pend: st });
    else commit(c, st);
  }
  function closeSheet(c, apply, refocus) {
    const st = c.state.pend;
    lock(false);
    c.setState({ fOpen: false, pend: null });
    if (apply && st) commit(c, st);
    if (refocus !== false) focusLater('.fp-open');
  }

  function init(c) {
    const p = C.parse(location.search);
    Object.assign(c.state, { st: p.state, q: p.state.q, invalid: p.invalid, lim: limFrom(hs()), fOpen: false, pend: null, open: {} });
    // the address states the applied choices: unknown values (reported), empty values and duplicates are dropped
    const clean = url(p.state);
    if (clean !== location.pathname + location.search) history.replaceState(Object.assign({}, hs()), '', clean + location.hash);
    c.onSearch = (term) => commit(c, Object.assign(clone(c.state.st), { q: C.cleanQ(term) }));
    window.addEventListener('popstate', () => {
      const q = C.parse(location.search);
      lock(false);
      c.setState({ st: q.state, q: q.state.q, invalid: q.invalid, lim: limFrom(hs()), fOpen: false, pend: null });
    });
    // a page restored from the back/forward cache never comes back locked behind a sheet
    window.addEventListener('pageshow', (e) => { if (e.persisted && c.state.fOpen) closeSheet(c, false, false); else lock(false); });
    if (window.matchMedia) {   // the sheet is a small-screen control: widening the window closes it without applying
      const mq = window.matchMedia('(min-width: 981px)');
      const on = (e) => { if (e.matches && c.state.fOpen) closeSheet(c, false); };
      if (mq.addEventListener) mq.addEventListener('change', on);
    }
    const byHash = () => { const m = /^#tour-([a-z0-9-]+)$/.exec(location.hash || ''); if (m) setTimeout(() => reveal(c, m[1]), 0); };
    byHash();
    window.addEventListener('hashchange', byHash);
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
    const pos = new Map();
    const lists = { av: r.available, paused: r.paused, soon: r.soon };
    SECS.forEach((sec) => lists[sec].forEach((t, i) => pos.set(t.id, [i, i < s.lim[sec]])));
    D.tours.forEach((t) => {
      const p = pos.get(t.id);
      v['c' + t.i] = p && p[1] ? 'lc-li' : 'lc-li is-off';
      v['o' + t.i] = 'order:' + (p ? p[0] : 0);
      const mm = C.matchedModes(t, st);
      v['m' + t.i] = mm.length ? fill(D.labels.match, { modes: mm.map((x) => (own(D.modes, x[0]) ? D.modes[x[0]] : x[0]) + ' ' + (own(D.minutes, String(x[1])) ? D.minutes[String(x[1])] : x[1])).join(D.labels['match.join']) }) : '';
    });

    /* result summary (role=status): the total, then how it splits by availability */
    const parts = [];
    if (r.total) {
      parts.push(plural('results', r.total));
      const kinds = [r.nAv && fill(D.labels.available, { n: r.nAv }), r.nPaused && fill(D.labels.paused, { n: r.nPaused }), r.nSoon && fill(D.labels.soon, { n: r.nSoon })].filter(Boolean);
      if (kinds.length > 1 || (kinds.length === 1 && r.nAv !== r.total)) parts.push(...kinds);
    }
    v.countLabel = r.total ? parts.join(' · ') : D.labels.none;
    v.nAv = r.nAv; v.nPaused = r.nPaused; v.nSoon = r.nSoon;
    v.hideAv = r.nAv === 0; v.hidePaused = r.nPaused === 0; v.hideSoon = r.nSoon === 0;
    // "Show more" per section: the same control, its own page size, focus to the first newly shown card
    const more = (sec) => () => {
      const from = s.lim[sec], first = lists[sec][from];
      const lim = Object.assign({}, s.lim); lim[sec] = from + PAGE[sec];
      history.replaceState(Object.assign({}, hs(), { cxLim: lim }), '');
      c.setState({ lim: lim });
      if (first) focusLater(() => { const li = document.getElementById('tour-' + first.slug); return li && li.querySelector('.lc'); });
    };
    [['Av', 'av', r.nAv], ['Paused', 'paused', r.nPaused], ['Soon', 'soon', r.nSoon]].forEach(([k, sec, n]) => {
      v['more' + k] = n > s.lim[sec];
      v['more' + k + 'Label'] = fill(D.labels.more, { n: Math.min(PAGE[sec], n - s.lim[sec]) });
      v['showMore' + k] = more(sec);
    });

    /* empty and exceptional states (the empty catalogue is static markup) */
    const filtersOn = C.FAMS.some((f) => st.f[f].length) || (!!st.cur && C.multi);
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
    v.fBadge = (() => { const n = C.FAMS.reduce((a, f) => a + st.f[f].length, 0) + (st.cur && C.multi ? 1 : 0); return n ? ' (' + n + ')' : ''; })();
    v.invalidText = s.invalid && s.invalid.length ? fill(D.labels.invalid, { list: s.invalid.slice(0, 6).join(', ') + (s.invalid.length > 6 ? ', …' : '') }) : '';
    v.dismissInvalid = () => c.setState({ invalid: [] });
    v.conflicts = C.conflicts(st).map((k) => {
      const country = st.f.country.map((x) => C.label('country', x)).join(' / ');
      const city = C.label('city', k.city);
      return { text: fill(D.labels.conflict, { city: city, country: country }),
               rmCity: () => commit(c, C.remove(st, { kind: 'f', fam: 'city', id: k.city })), rmCityL: fill(D.labels.remove, { label: city }),
               rmCountry: () => commit(c, C.clearFam(st, 'country')), rmCountryL: fill(D.labels.remove, { label: country }) };
    });

    /* sort: price only within one currency */
    // without a currency the price options stay in the list, disabled, and say what they need; the note under the
    // toolbar appears when a link asks for a price sort that cannot apply
    const priceOk = C.priceSortable(st);
    const needCur = nCur > 1 && !priceOk;
    v.sortOpts = C.SORTS.map((id) => {
      const off = id.indexOf('price') === 0 && !priceOk;
      return { id: id, label: off && needCur ? fill(D.labels['sort.cur_first'], { label: D.sorts[id] }) : D.sorts[id], on: st.sort === id, off: off && id !== st.sort };
    });
    v.sortNote = needCur && st.sort.indexOf('price') === 0;
    v.sortDesc = v.sortNote ? 'cx-sort-note' : false;
    v.onSort = (e) => { const val = e && e.target ? e.target.value : 'rec'; commit(c, Object.assign(clone(st), { sort: C.SORTS.indexOf(val) !== -1 ? val : 'rec' })); };

    /* theme shortcuts: the theme filter itself, as links (they also work as plain links) */
    const th = facA.theme.filter((o) => present.get('theme:' + o.id) || o.on);
    v.hasThemes = th.length >= 2;
    v.themes = th.map((o) => {
      const next = C.toggle(st, 'theme', o.id);
      return { label: o.label, n: o.n, cls: 'cx-theme' + (o.on ? ' is-on' : '') + (o.n === 0 && !o.on ? ' is-zero' : ''), cur: o.on ? 'true' : false,
               aria: o.label + ', ' + plural('results', o.n), href: url(next), go: (e) => { e.preventDefault(); commit(c, next); } };
    });

    /* filter panel groups (pending state while the sheet is open) */
    const groups = [];
    C.FAMS.forEach((f) => {
      const opts = fac[f].filter((o) => present.get(f + ':' + o.id) || o.on);
      const sel = ed.f[f].length;
      // a family appears when it can change the results (one option every tour has does not), or when it holds a selection
      if (!opts.length && !(f === 'price' && nCur > 1)) return;
      if (f !== 'price' && opts.length === 1 && !sel && present.get(f + ':' + opts[0].id) === total) return;
      const g = { f: f, label: D.fams[f], pid: 'fg-' + f, nOn: sel ? String(sel) : '', hasOn: sel > 0,
                  clear: () => change(c, C.clearFam(ed, f)), clearAria: fill(D.labels.clear_family_aria, { label: D.fams[f] }) };
      g.opts = opts.map((o) => {
        const off = !o.on && o.n === 0;
        return { label: o.label, n: o.n, aria: o.label + ', ' + plural('results', o.n), onStr: o.on ? 'true' : 'false', off: off,
                 cls: 'fo' + (off ? ' is-zero' : ''), tog: () => { if (!off) change(c, C.toggle(ed, f, o.id)); } };
      });
      g.hasCur = f === 'price' && nCur > 1;
      g.cur = [];
      if (g.hasCur) {
        const any = C.clearFam(ed, 'currency');
        g.cur.push({ label: D.labels.cur_any, n: C.results(any).total, onStr: ed.cur ? 'false' : 'true', cls: 'fo fo-radio', tog: () => change(c, any) });
        fac.currency.forEach((o) => g.cur.push({ label: o.label, n: o.n, onStr: o.on ? 'true' : 'false', cls: 'fo fo-radio',
          tog: () => { if (!o.on) change(c, C.toggle(ed, 'currency', o.id)); } }));
      }
      g.curHint = g.hasCur && !C.scope(ed);
      groups.push(g);
    });
    groups.forEach((g, i) => {
      const open = own(s.open, g.f) ? s.open[g.f] : (i < 5 || g.hasOn);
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
