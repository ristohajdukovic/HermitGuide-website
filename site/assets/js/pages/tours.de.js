import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [{"badge": "IV", "title": "Kaiserliches Wien", "sub": "Tour · Wien · 1 h 30 – 2 h 30 · 6,99 €", "href": "/de/tours/imperial-vienna/", "keys": "kaiserlich kaiserliches imperial geschichte history habsburg hofburg oper opera tour spaziergang walk"}, {"badge": "VIE", "title": "Wien", "sub": "Stadt · Österreich · jetzt verfügbar", "href": "/de/cities/vienna/", "keys": "wien vienna österreich austria stadt city"}, {"badge": "PRG", "title": "Prag", "sub": "Stadt · Tschechien · demnächst", "href": "/de/cities/#prague", "keys": "prag prague praha tschechien czech"}, {"badge": "BTS", "title": "Bratislava", "sub": "Stadt · Slowakei · demnächst", "href": "/de/cities/#bratislava", "keys": "bratislava pressburg slowakei slovakia"}, {"badge": "BUD", "title": "Budapest", "sub": "Stadt · Ungarn · demnächst", "href": "/de/cities/#budapest", "keys": "budapest ungarn hungary"}, {"badge": "LJU", "title": "Ljubljana", "sub": "Stadt · Slowenien · demnächst", "href": "/de/cities/#ljubljana", "keys": "ljubljana laibach slowenien slovenia"}, {"badge": "ZAG", "title": "Zagreb", "sub": "Stadt · Kroatien · demnächst", "href": "/de/cities/#zagreb", "keys": "zagreb agram kroatien croatia"}, {"badge": "KRK", "title": "Krakau", "sub": "Stadt · Polen · demnächst", "href": "/de/cities/#krakow", "keys": "krakau krakow kraków polen poland"}];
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
const SENT = ["Willkommen an der Wiener Staatsoper, der ersten Station von Kaiserliches Wien.", "Sie war der erste große Bau an der neuen Ringstraße und wurde im Mai 1869 mit Mozarts Don Giovanni eröffnet.", "Die Wiener waren nicht beeindruckt.", "Die Straße davor wurde nach Baubeginn angehoben, sodass das Haus zu versinken schien, und man verspottete es als versunkene Kiste.", "Jetzt dreh dich zum Ring. Auf dem Weg zur Secession hörst du, wie Mozart eigentlich seine Miete zahlte."];
const STARTS = []; (function () { let n = 0; SENT.forEach((s) => { STARTS.push(n); n += s.length + 1; }); })();
const TOTAL = SENT.join(' ').length;
const DUR = 38;
const fmt = (s) => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
const TOUR_F = [{"name": "Kaiserliches Wien", "live": true, "ct": ["austria"], "ci": ["vienna"], "th": ["history"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en", "de"]}, {"name": "Düfte Wiens", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["food"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Dunkle Geschichte Wiens", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["history"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Wiener Kaffeehäuser", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["food"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Gärten & Parks in Wien", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["nature"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Musik in Wien", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["music"], "av": ["soon"], "du": [], "pr": [], "la": []}];
const F_GROUPS = {"ct": ["austria"], "ci": ["vienna"], "th": ["history", "food", "nature", "music"], "av": ["now", "soon"], "du": ["d2", "d3"], "pr": ["free", "u10"], "la": ["en", "de"]};
const F_KEYS = {"ct": {"austria": "ct_austria"}, "ci": {"vienna": "ci_vienna"}, "th": {"history": "th_history", "food": "th_food", "nature": "th_nature", "music": "th_music"}, "av": {"now": "av_now", "soon": "av_soon"}, "du": {"d2": "du_d2", "d3": "du_d3"}, "pr": {"free": "pr_free", "u10": "pr_u10"}, "la": {"en": "la_en", "de": "la_de"}};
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
      playLabel: s.playing ? 'Geschichte pausieren' : "Geschichte von Station 1 abspielen, Wiener Staatsoper",
      togglePlay: () => { if (this.state.playing) { this.stopSpeech(); this.setState({ playing: false }); } else { const from = (this.state.sent < 0 || this.state.prog >= 1) ? 0 : this.state.sent; this.speakFrom(from); } },
      back: () => { const i = Math.max(0, cur - 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      fwd: () => { const i = Math.min(SENT.length - 1, cur + 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      progPct: Math.round(prog * 100),
      elapsed: fmt(prog * DUR),
      total: fmt(DUR),
      caption: s.sent >= 0 ? SENT[s.sent] : (prog >= 1 ? "Das war Station 1. In der App startet die Geschichte von Station 2, sobald du die Secession erreichst." : 'Drück auf Play, um Station 1 zu hören. Diese Vorschau liest die Stimme deines Geräts vor, die App spielt die aufgenommene Erzählung.'),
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
