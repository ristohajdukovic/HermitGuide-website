import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [
  { badge: 'IV', title: 'Kaiserliches Wien', sub: 'Tour · Wien · 1 h 30 – 2 h 30 · €6,99', href: '/preview/de/tours/imperial-vienna/', keys: 'kaiserlich kaiserliches imperial geschichte history habsburg hofburg oper opera tour spaziergang walk' },
  { badge: 'VIE', title: 'Wien', sub: 'Stadt · Österreich · jetzt verfügbar', href: '/preview/de/cities/vienna/', keys: 'wien vienna österreich austria stadt city' },
    { badge: 'PRG', title: 'Prag', sub: 'Stadt · Tschechien · demnächst', href: '/preview/de/cities/#prague', keys: 'prag prague praha tschechien czech' },
  { badge: 'BUD', title: 'Budapest', sub: 'Stadt · Ungarn · demnächst', href: '/preview/de/cities/#budapest', keys: 'budapest ungarn hungary' },
  { badge: 'BTS', title: 'Bratislava', sub: 'Stadt · Slowakei · demnächst', href: '/preview/de/cities/#bratislava', keys: 'bratislava pressburg slowakei slovakia' },
  { badge: 'LJU', title: 'Ljubljana', sub: 'Stadt · Slowenien · demnächst', href: '/preview/de/cities/#ljubljana', keys: 'ljubljana laibach slowenien slovenia' },
  { badge: 'ZAG', title: 'Zagreb', sub: 'Stadt · Kroatien · demnächst', href: '/preview/de/cities/#zagreb', keys: 'zagreb agram kroatien croatia' },
  { badge: 'KRK', title: 'Krakau', sub: 'Stadt · Polen · demnächst', href: '/preview/de/cities/#krakow', keys: 'krakau krakow kraków polen poland' }
];
const SENT = [
  'Willkommen an der Wiener Staatsoper, der ersten Station von Kaiserliches Wien.',
  'Sie war der erste große Bau an der neuen Ringstraße und wurde im Mai 1869 mit Mozarts Don Giovanni eröffnet.',
  'Die Wiener waren nicht beeindruckt.',
  'Die Straße davor wurde nach Baubeginn angehoben, sodass das Haus zu versinken schien, und man verspottete es als versunkene Kiste.',
  'Jetzt dreh dich zum Ring. Auf dem Weg zur Secession hörst du, wie Mozart eigentlich seine Miete zahlte.'
];
const STARTS = []; (function () { let n = 0; SENT.forEach((s) => { STARTS.push(n); n += s.length + 1; }); })();
const TOTAL = SENT.join(' ').length;
const DUR = 38;
const fmt = (s) => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
const TOUR_F = [
  { name: 'Kaiserliches Wien', live: true, ct: ['austria'], ci: ['vienna'], th: ['history'], av: ['now'], du: ['d2'], pr: ['free', 'u10'], la: ['en', 'de'] },
  { name: 'Düfte Wiens', live: false, ct: ['austria'], ci: ['vienna'], th: ['food'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Dunkle Geschichte Wiens', live: false, ct: ['austria'], ci: ['vienna'], th: ['history'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Wiener Kaffeehäuser', live: false, ct: ['austria'], ci: ['vienna'], th: ['food'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Gärten & Parks in Wien', live: false, ct: ['austria'], ci: ['vienna'], th: ['nature'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Musik in Wien', live: false, ct: ['austria'], ci: ['vienna'], th: ['music'], av: ['soon'], du: [], pr: [], la: ['en'] }
];
const F_GROUPS = {"ct": ["austria"], "ci": ["vienna"], "th": ["history", "food", "nature", "music"], "av": ["now", "soon"], "du": ["d2", "d3"], "pr": ["free", "u10"], "la": ["en", "de"]};
const TOUR_META = [{ th: 'history', live: true }, { th: 'food', live: false }, { th: 'history', live: false }, { th: 'food', live: false }, { th: 'nature', live: false }, { th: 'music', live: false }];
const TH_KEYS = ['all', 'history', 'food', 'nature', 'music'];
class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.setMenu = (open, refocus) => {
      this.setState({ menuOpen: open });
      if (typeof document === 'undefined') return;
      document.documentElement.classList.toggle('menu-open', open);
      setTimeout(() => {
        ['top', 'site-footer'].forEach((id) => { const el = document.getElementById(id); if (el) el.inert = open; });
        const t = open ? document.querySelector('#mnav a') : (refocus ? document.querySelector('.menu-btn') : null);
        if (t) t.focus();
      }, 40);
    };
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
    const show = TOUR_F.map((t) => Object.keys(F_GROUPS).every((g) => { const on = F_GROUPS[g].filter((v) => sel[g + '_' + v]); return on.length === 0 || on.some((v) => t[g].indexOf(v) !== -1); }));
    const shown = show.filter(Boolean).length;
    const nAvail = TOUR_F.filter((t, i) => show[i] && t.live).length;
    const nSoon = TOUR_F.filter((t, i) => show[i] && !t.live).length;
    const idx = TOUR_F.map((t, i) => i);
    if (s.sort === 'az') idx.sort((a, b) => TOUR_F[a].name.localeCompare(TOUR_F[b].name));
    if (s.sort === 'soon') idx.sort((a, b) => (TOUR_F[b].live - TOUR_F[a].live) || TOUR_F[a].name.localeCompare(TOUR_F[b].name));
    const ord = []; idx.forEach((ti, pos) => { ord[ti] = pos; });
    const q = s.q || '';
    const t = q.trim().toLowerCase();
    const raw = t ? HG_INDEX.filter((it) => t.split(/\s+/).every((w) => (it.title + ' ' + it.sub + ' ' + it.keys).toLowerCase().indexOf(w) !== -1)) : HG_INDEX.slice(0, 3);
    const results = raw.map((r) => ({ ...r, go: () => this.setState({ focus: false }) }));
    const cur = s.sent < 0 ? 0 : s.sent;
    const prog = Math.min(1, Math.max(0, s.prog || 0));
    return {
      menuOpen: s.menuOpen,
      menuOpenStr: s.menuOpen ? 'true' : 'false',
      menuLabel: s.menuOpen ? 'Schließen' : 'Menü',
      toggleMenu: () => this.setMenu(!this.state.menuOpen),
      menuKey: (e) => { if (e.key === 'Escape' && this.state.menuOpen) this.setMenu(false, true); },
      q: q,
      onQ: (e) => this.setState({ q: e.target.value, focus: true }),
      onFocus: () => { clearTimeout(this._bt); this.setState({ focus: true }); },
      onBlur: () => { this._bt = setTimeout(() => this.setState({ focus: false }), 180); },
      showPop: s.focus,
      showPopStr: s.focus ? 'true' : 'false',
      popLabel: t ? (raw.length + (raw.length === 1 ? ' Ergebnis' : ' Ergebnisse')) : 'Gerade beliebt',
      results: results,
      noResults: !!t && raw.length === 0,
      playing: s.playing,
      paused: !s.playing,
      playLabel: s.playing ? 'Geschichte pausieren' : 'Geschichte von Station 1 abspielen, Wiener Staatsoper',
      togglePlay: () => { if (this.state.playing) { this.stopSpeech(); this.setState({ playing: false }); } else { const from = (this.state.sent < 0 || this.state.prog >= 1) ? 0 : this.state.sent; this.speakFrom(from); } },
      back: () => { const i = Math.max(0, cur - 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      fwd: () => { const i = Math.min(SENT.length - 1, cur + 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      progPct: Math.round(prog * 100),
      elapsed: fmt(prog * DUR),
      total: fmt(DUR),
      caption: s.sent >= 0 ? SENT[s.sent] : (prog >= 1 ? 'Das war Station 1. In der App startet die Geschichte von Station 2, sobald du die Secession erreichst.' : 'Drück auf Play, um Station 1 zu hören. Diese Vorschau liest die Stimme deines Geräts vor, die App spielt die aufgenommene Erzählung.'),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews,
      c_ct_austria: sel['ct_austria'] ? 'true' : 'false', t_ct_austria: () => this.setState({ sel: { ...this.state.sel, 'ct_austria': !this.state.sel['ct_austria'] } }),
      c_ci_vienna: sel['ci_vienna'] ? 'true' : 'false', t_ci_vienna: () => this.setState({ sel: { ...this.state.sel, 'ci_vienna': !this.state.sel['ci_vienna'] } }),
      c_th_history: sel['th_history'] ? 'true' : 'false', t_th_history: () => this.setState({ sel: { ...this.state.sel, 'th_history': !this.state.sel['th_history'] } }),
      c_th_food: sel['th_food'] ? 'true' : 'false', t_th_food: () => this.setState({ sel: { ...this.state.sel, 'th_food': !this.state.sel['th_food'] } }),
      c_th_nature: sel['th_nature'] ? 'true' : 'false', t_th_nature: () => this.setState({ sel: { ...this.state.sel, 'th_nature': !this.state.sel['th_nature'] } }),
      c_th_music: sel['th_music'] ? 'true' : 'false', t_th_music: () => this.setState({ sel: { ...this.state.sel, 'th_music': !this.state.sel['th_music'] } }),
      c_av_now: sel['av_now'] ? 'true' : 'false', t_av_now: () => this.setState({ sel: { ...this.state.sel, 'av_now': !this.state.sel['av_now'] } }),
      c_av_soon: sel['av_soon'] ? 'true' : 'false', t_av_soon: () => this.setState({ sel: { ...this.state.sel, 'av_soon': !this.state.sel['av_soon'] } }),
      c_du_d2: sel['du_d2'] ? 'true' : 'false', t_du_d2: () => this.setState({ sel: { ...this.state.sel, 'du_d2': !this.state.sel['du_d2'] } }),
      c_du_d3: sel['du_d3'] ? 'true' : 'false', t_du_d3: () => this.setState({ sel: { ...this.state.sel, 'du_d3': !this.state.sel['du_d3'] } }),
      c_pr_free: sel['pr_free'] ? 'true' : 'false', t_pr_free: () => this.setState({ sel: { ...this.state.sel, 'pr_free': !this.state.sel['pr_free'] } }),
      c_pr_u10: sel['pr_u10'] ? 'true' : 'false', t_pr_u10: () => this.setState({ sel: { ...this.state.sel, 'pr_u10': !this.state.sel['pr_u10'] } }),
      c_la_en: sel['la_en'] ? 'true' : 'false', t_la_en: () => this.setState({ sel: { ...this.state.sel, 'la_en': !this.state.sel['la_en'] } }),
      c_la_de: sel['la_de'] ? 'true' : 'false', t_la_de: () => this.setState({ sel: { ...this.state.sel, 'la_de': !this.state.sel['la_de'] } }),
      tc0: (show[0] ? 'lc-li' : 'lc-li is-off') + ' o' + ord[0],
      tc1: (show[1] ? 'lc-li' : 'lc-li is-off') + ' o' + ord[1],
      tc2: (show[2] ? 'lc-li' : 'lc-li is-off') + ' o' + ord[2],
      tc3: (show[3] ? 'lc-li' : 'lc-li is-off') + ' o' + ord[3],
      tc4: (show[4] ? 'lc-li' : 'lc-li is-off') + ' o' + ord[4],
      tc5: (show[5] ? 'lc-li' : 'lc-li is-off') + ' o' + ord[5],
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
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
