import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [{"badge": "HL", "title": "Harbour Lights (DE)", "sub": "Tour · Port Aster · 1 h 15 – 2 h 20 · 8,99 €", "href": "/preview/fixtures/de/tours/harbour-lights/", "keys": "harbour lights (de) port aster geschichte natur"}, {"badge": "MAM", "title": "Merchants and Mints (DE)", "sub": "Tour · Port Aster · 1 h 15 – 2 h 20 · 7,99 €", "href": "/preview/fixtures/de/tours/merchants-and-mints/", "keys": "merchants and mints (de) port aster geschichte"}, {"badge": "PAA", "title": "Port Aster After Dark (DE)", "sub": "Tour · Port Aster · 45 Min. – 1 h 35 · 12,99 €", "href": "/preview/fixtures/de/tours/port-aster-after-dark/", "keys": "port aster after dark (de) port aster nachtleben geschichte"}, {"badge": "LTW", "title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "sub": "Tour · Port Aster · 1 h 15 – 2 h 20 · 6,50 €", "href": "/preview/fixtures/de/tours/long-title-walk/", "keys": "the extraordinarily long afternoon walk through the merchant quarters and forgotten harbour lanes of port aster (de) port aster geschichte essen & trinken"}, {"badge": "EA", "title": "Elm Avenue (DE)", "sub": "Tour · Ulmenbrück · 50 Min. · 5,00 €", "href": "/preview/fixtures/de/tours/elm-avenue/", "keys": "elm avenue (de) ulmenbrück natur"}, {"badge": "BOE", "title": "Bridges of Elmbridge (DE)", "sub": "Tour · Ulmenbrück · 1 h 15 – 2 h 20 · 9,90 €", "href": "/preview/fixtures/de/tours/bridges-of-elmbridge/", "keys": "bridges of elmbridge (de) ulmenbrück geschichte kunst"}, {"badge": "RS", "title": "River Snow (DE)", "sub": "Tour · Vellenstadt · 2 h – 4 h · 14,90 CHF", "href": "/preview/fixtures/de/tours/river-snow/", "keys": "river snow (de) vellenstadt natur"}, {"badge": "VMH", "title": "Vellen Music Halls (DE)", "sub": "Tour · Vellenstadt · 1 h 15 – 2 h 20 · 290,00 Kč", "href": "/preview/fixtures/de/tours/vellen-music-halls/", "keys": "vellen music halls (de) vellenstadt musik"}, {"badge": "OTV", "title": "Old Town Vellen (DE)", "sub": "Tour · Vellenstadt · 1 h 15 – 2 h 20 · 9,99 €", "href": "/preview/fixtures/de/tours/old-town-vellen/", "keys": "old town vellen (de) vellenstadt geschichte"}, {"badge": "CC", "title": "Cormorant Coast (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 h 15 – 2 h 20 · 11,00 €", "href": "/preview/fixtures/de/tours/cormorant-coast/", "keys": "cormorant coast (de) saint-aubrelle-sur-la-grande-rivière-des-cormorans natur"}, {"badge": "AM", "title": "Aubrelle Markets (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 h 15 – 2 h 20 · 4,50 €", "href": "/preview/fixtures/de/tours/aubrelle-markets/", "keys": "aubrelle markets (de) saint-aubrelle-sur-la-grande-rivière-des-cormorans essen & trinken"}, {"badge": "KTS", "title": "Kiyora Temple Steps (DE)", "sub": "Tour · Kiyora · 1 h 15 – 2 h 20 · 1.200 ¥", "href": "/preview/fixtures/de/tours/kiyora-temple-steps/", "keys": "kiyora temple steps (de) kiyora geschichte"}, {"badge": "KNM", "title": "Kiyora Night Market (DE)", "sub": "Tour · Kiyora · 1 h 15 – 2 h 20 · 980 ¥", "href": "/preview/fixtures/de/tours/kiyora-night-market/", "keys": "kiyora night market (de) kiyora essen & trinken nachtleben"}, {"badge": "KG", "title": "Kiyora Gardens (DE)", "sub": "Tour · Kiyora · 1 h 15 – 2 h 20 · 1.500 ¥", "href": "/preview/fixtures/de/tours/kiyora-gardens/", "keys": "kiyora gardens (de) kiyora natur"}, {"badge": "GM", "title": "Greywater Mills (DE)", "sub": "Tour · Grauwasser · 1 h 15 – 2 h 20 · 8,00 €", "href": "/preview/fixtures/de/tours/greywater-mills/", "keys": "greywater mills (de) grauwasser geschichte"}, {"badge": "PAS", "title": "Port Aster", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/port-aster/", "keys": "port aster port aster fixture"}, {"badge": "ELM", "title": "Ulmenbrück", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/elmbridge/", "keys": "elmbridge ulmenbrück fixture"}, {"badge": "OLD", "title": "Altmeer", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/oldmere/", "keys": "oldmere altmeer fixture"}, {"badge": "VEL", "title": "Vellenstadt", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/vellenstadt/", "keys": "vellenstadt vellenstadt fixture"}, {"badge": "SAB", "title": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/saint-aubrelle/", "keys": "saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"badge": "KIY", "title": "Kiyora", "sub": "Stadt · Asterra · jetzt verfügbar", "href": "/preview/fixtures/de/cities/kiyora/", "keys": "kiyora kiyora fixture"}, {"badge": "LAN", "title": "Laternenbucht", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/lantern-bay/", "keys": "lantern bay laternenbucht fixture"}, {"badge": "GRY", "title": "Grauwasser", "sub": "Stadt · Republik Vellensee · demnächst", "href": "/preview/fixtures/de/cities/greywater/", "keys": "greywater grauwasser fixture"}];
const HG_SEARCH = {
  labels: {"popular": "Gerade beliebt", "one": "{n} Ergebnis", "other": "{n} Ergebnisse"},
  vals(c) {
    const s = c.state, q = s.q || '', t = q.trim().toLowerCase();
    const raw = t ? HG_INDEX.filter((it) => t.split(/\s+/).every((w) => (it.title + ' ' + it.sub + ' ' + it.keys).toLowerCase().indexOf(w) !== -1)) : HG_INDEX.slice(0, 3);
    const close = () => { clearTimeout(c._bt); c.setState({ focus: false }); };
    return {
      q: q,
      onQ: (e) => c.setState({ q: e.target.value, focus: true }),
      onFocus: () => { clearTimeout(c._bt); c.setState({ focus: true }); },
      // focus moving inside the search (field, button, results) keeps the results open; leaving closes them
      onBlur: (e) => { const n = e && e.relatedTarget; if (n && n.closest && n.closest('.tsearch')) return; clearTimeout(c._bt); c._bt = setTimeout(() => c.setState({ focus: false }), 180); },
      onKey: (e) => { if (e.key === 'Escape' && c.state.focus) { e.preventDefault(); close(); } },
      closePop: close,
      showPop: s.focus,
      showPopStr: s.focus ? 'true' : 'false',
      popLabel: t ? HG_SEARCH.labels[raw.length === 1 ? 'one' : 'other'].replace('{n}', raw.length) : HG_SEARCH.labels.popular,
      results: raw.map((r) => ({ ...r, go: close })),
      noResults: !!t && raw.length === 0,
    };
  },
};
const SENT = ["Dies ist eine fiktive Demonstrationsstation.", "Nichts hier beschreibt einen echten Ort."];
const STARTS = []; (function () { let n = 0; SENT.forEach((s) => { STARTS.push(n); n += s.length + 1; }); })();
const TOTAL = SENT.join(' ').length;
const DUR = 38;
const fmt = (s) => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
const TOUR_F = [{"name": "Harbour Lights (DE)", "live": true, "ct": ["northmark"], "ci": ["port-aster"], "th": ["history", "nature"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en", "de"]}, {"name": "Merchants and Mints (DE)", "live": true, "ct": ["northmark"], "ci": ["port-aster"], "th": ["history"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en"]}, {"name": "Port Aster After Dark (DE)", "live": true, "ct": ["northmark"], "ci": ["port-aster"], "th": ["nightlife", "history"], "av": ["now"], "du": ["d2"], "pr": [], "la": ["en", "fr", "it"]}, {"name": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "live": true, "ct": ["northmark"], "ci": ["port-aster"], "th": ["history", "food"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en"]}, {"name": "Fish Market Flavours (DE)", "live": false, "ct": ["northmark"], "ci": ["port-aster"], "th": ["food"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Pier Sketches (DE)", "live": false, "ct": ["northmark"], "ci": ["port-aster"], "th": ["art"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Elm Avenue (DE)", "live": true, "ct": ["northmark"], "ci": ["elmbridge"], "th": ["nature"], "av": ["now"], "du": ["d1"], "pr": ["free", "u10"], "la": ["de"]}, {"name": "Bridges of Elmbridge (DE)", "live": false, "ct": ["northmark"], "ci": ["elmbridge"], "th": ["history", "art"], "av": [], "du": ["d2"], "pr": ["free", "u10"], "la": ["en"]}, {"name": "Oldmere Cellars (DE)", "live": false, "ct": ["northmark"], "ci": ["oldmere"], "th": ["history"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Oldmere Gardens (DE)", "live": false, "ct": ["northmark"], "ci": ["oldmere"], "th": ["nature"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Oldmere Songs (DE)", "live": false, "ct": ["northmark"], "ci": ["oldmere"], "th": ["music"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "River Snow (DE)", "live": true, "ct": ["vellen"], "ci": ["vellenstadt"], "th": ["nature"], "av": ["now"], "du": ["d3"], "pr": ["free"], "la": ["de", "fr"]}, {"name": "Vellen Music Halls (DE)", "live": true, "ct": ["vellen"], "ci": ["vellenstadt"], "th": ["music"], "av": ["now"], "du": ["d2"], "pr": ["free"], "la": ["en", "de"]}, {"name": "Old Town Vellen (DE)", "live": true, "ct": ["vellen"], "ci": ["vellenstadt"], "th": ["history"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en"]}, {"name": "Vellen Lakeshore (DE)", "live": false, "ct": ["vellen"], "ci": ["vellenstadt"], "th": ["nature"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Cormorant Coast (DE)", "live": true, "ct": ["vellen"], "ci": ["saint-aubrelle"], "th": ["nature"], "av": ["now"], "du": ["d2"], "pr": ["free"], "la": ["en", "fr"]}, {"name": "Aubrelle Markets (DE)", "live": true, "ct": ["vellen"], "ci": ["saint-aubrelle"], "th": ["food"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en"]}, {"name": "Aubrelle Bell Towers (DE)", "live": false, "ct": ["vellen"], "ci": ["saint-aubrelle"], "th": ["history"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Kiyora Temple Steps (DE)", "live": true, "ct": ["asterra"], "ci": ["kiyora"], "th": ["history"], "av": ["now"], "du": ["d2"], "pr": ["free"], "la": ["en"]}, {"name": "Kiyora Night Market (DE)", "live": true, "ct": ["asterra"], "ci": ["kiyora"], "th": ["food", "nightlife"], "av": ["now"], "du": ["d2"], "pr": ["free"], "la": ["en"]}, {"name": "Kiyora Gardens (DE)", "live": true, "ct": ["asterra"], "ci": ["kiyora"], "th": ["nature"], "av": ["now"], "du": ["d2"], "pr": ["free"], "la": ["en"]}, {"name": "Kiyora Harbour Lights (DE)", "live": false, "ct": ["asterra"], "ci": ["kiyora"], "th": ["history"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Greywater Mills (DE)", "live": false, "ct": ["vellen"], "ci": ["greywater"], "th": ["history"], "av": [], "du": ["d2"], "pr": ["free", "u10"], "la": ["en"]}];
const F_GROUPS = {"ct": ["northmark", "vellen", "asterra"], "ci": ["port-aster", "elmbridge", "oldmere", "vellenstadt", "saint-aubrelle", "kiyora", "greywater"], "th": ["history", "food", "nature", "music", "art", "nightlife"], "av": ["now", "soon"], "du": ["d1", "d2", "d3"], "pr": ["free", "u10"], "la": ["en", "de", "fr", "it"]};
const F_KEYS = {"ct": {"northmark": "ct_northmark", "vellen": "ct_vellen", "asterra": "ct_asterra"}, "ci": {"port-aster": "ci_port_aster", "elmbridge": "ci_elmbridge", "oldmere": "ci_oldmere", "vellenstadt": "ci_vellenstadt", "saint-aubrelle": "ci_saint_aubrelle", "kiyora": "ci_kiyora", "greywater": "ci_greywater"}, "th": {"history": "th_history", "food": "th_food", "nature": "th_nature", "music": "th_music", "art": "th_art", "nightlife": "th_nightlife"}, "av": {"now": "av_now", "soon": "av_soon"}, "du": {"d1": "du_d1", "d2": "du_d2", "d3": "du_d3"}, "pr": {"free": "pr_free", "u10": "pr_u10"}, "la": {"en": "la_en", "de": "la_de", "fr": "la_fr", "it": "la_it"}};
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
    this.state = { menuOpen: false, q: '', focus: false, playing: false, sent: -1, prog: 0, fth: 0, fav: 0, sel: {}, sort: 'rec', fOpen: false };
  }
  speakFrom(idx) {
    const synth = (typeof window !== 'undefined') ? window.speechSynthesis : null;
    this._u = null;
    if (!synth || typeof SpeechSynthesisUtterance === 'undefined') { this.setState({ playing: true, sent: idx, prog: STARTS[idx] / TOTAL }); return; }
    synth.cancel();
    const text = SENT.slice(idx).join(' ');
    const base = STARTS[idx];
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'de-AT'; u.rate = 0.96; u.pitch = 0.95;
    const voices = synth.getVoices() || [];
    const v = voices.find((x) => /^de/i.test(x.lang) && /natural|google|daniel|serena|arthur/i.test(x.name)) || voices.find((x) => /^de/i.test(x.lang)) || voices.find((x) => /^de/i.test(x.lang));
    if (v) u.voice = v;
    u.onboundary = (e) => {
      if (this._u !== u) return;
      const abs = base + (e.charIndex || 0);
      let si = 0;
      for (let k = 0; k < STARTS.length; k++) if (abs >= STARTS[k]) si = k;
      this.setState({ sent: si, prog: abs / TOTAL });
    };
    u.onend = () => { if (this._u !== u) return; this._u = null; this.setState({ playing: false, sent: -1, prog: 1 }); };
    this._u = u;
    this.setState({ playing: true, sent: idx, prog: base / TOTAL });
    synth.speak(u);
  }
  stopSpeech() {
    this._u = null;
    try { if (window.speechSynthesis) window.speechSynthesis.cancel(); } catch (e) {}
  }
  renderVals() {
    const s = this.state;
    const sel = s.sel || {};
    const active = Object.keys(sel).filter((k) => sel[k]);
    const show = TOUR_F.map((t) => Object.keys(F_GROUPS).every((g) => { const on = F_GROUPS[g].filter((v) => sel[F_KEYS[g][v]]); return on.length === 0 || on.some((v) => t[g].indexOf(v) !== -1); }));
    const shown = show.filter(Boolean).length;
    const nAvail = TOUR_F.filter((t, i) => show[i] && t.live).length;
    const nSoon = TOUR_F.filter((t, i) => show[i] && t.av.indexOf('soon') !== -1).length;
    const idx = TOUR_F.map((t, i) => i);
    if (s.sort === 'az') idx.sort((a, b) => TOUR_F[a].name.localeCompare(TOUR_F[b].name));
    if (s.sort === 'soon') idx.sort((a, b) => (TOUR_F[b].live - TOUR_F[a].live) || TOUR_F[a].name.localeCompare(TOUR_F[b].name));
    const ord = []; idx.forEach((ti, pos) => { ord[ti] = pos; });
    const cur = s.sent < 0 ? 0 : s.sent;
    const prog = Math.min(1, Math.max(0, s.prog || 0));
    const v = {
      ...HG_NAV.vals(this),
      ...HG_SEARCH.vals(this),
      playing: s.playing,
      paused: !s.playing,
      playLabel: s.playing ? 'Geschichte pausieren' : "Geschichte von Station 1 abspielen, Harbour Gate",
      togglePlay: () => { if (this.state.playing) { this.stopSpeech(); this.setState({ playing: false }); } else { const from = (this.state.sent < 0 || this.state.prog >= 1) ? 0 : this.state.sent; this.speakFrom(from); } },
      back: () => { const i = Math.max(0, cur - 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      fwd: () => { const i = Math.min(SENT.length - 1, cur + 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      progPct: Math.round(prog * 100),
      elapsed: fmt(prog * DUR),
      total: fmt(DUR),
      caption: s.sent >= 0 ? SENT[s.sent] : (prog >= 1 ? "Das war Station 1. In der App startet die Geschichte von Station 2, sobald du die Leuchtturmstufen erreichst." : 'Drück auf Play, um Station 1 zu hören. Diese Vorschau liest die Stimme deines Geräts vor, die App spielt die aufgenommene Erzählung.'),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews,
      tourCount: shown === 1 ? '1 Tour' : shown + ' Touren', noTours: shown === 0,
      showLabel: shown === 0 ? 'Keine Touren' : [nAvail ? nAvail + ' jetzt verfügbar' : '', nSoon ? nSoon + ' demnächst' : ''].filter(Boolean).join(' · '),
      nAvail: nAvail, nSoon: nSoon, bothKinds: nAvail > 0 && nSoon > 0,
      availLabel: nAvail + ' jetzt verfügbar', soonLabel: nSoon + ' demnächst', noneLabel: 'Keine Touren',
      fBadge: active.length ? ' (' + active.length + ')' : '',
      resetFilters: () => this.setState({ sel: {} }),
      onSort: (e) => this.setState({ sort: e.target.value }),
      fpCls: s.fOpen ? 'fp is-open' : 'fp', fOpenStr: s.fOpen ? 'true' : 'false',
      openF: () => this.setState({ fOpen: true }), closeF: () => this.setState({ fOpen: false })
    };
    // one checkbox binding per filter option and one class/order binding per catalogue card, generated from the content records
    Object.keys(F_KEYS).forEach((g) => Object.keys(F_KEYS[g]).forEach((o) => { const k = F_KEYS[g][o]; v['c_' + k] = sel[k] ? 'true' : 'false'; v['t_' + k] = () => this.setState({ sel: { ...this.state.sel, [k]: !this.state.sel[k] } }); }));
    TOUR_F.forEach((x, i) => { v['tc' + i] = show[i] ? 'lc-li' : 'lc-li is-off'; v['to' + i] = 'order:' + ord[i]; });
    return v;
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
