import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [
  { badge: 'IV', title: 'Imperial Vienna', sub: 'Tour · Vienna · 1 h 30 – 2 h 30 · €6.99', href: '/tours/imperial-vienna/', keys: 'imperial history habsburg hofburg opera tour walk' },
  { badge: 'VIE', title: 'Vienna', sub: 'City · Austria · available now', href: '/cities/vienna/', keys: 'wien vienna austria city' },
    { badge: 'PRG', title: 'Prague', sub: 'City · Czechia · coming soon', href: '/cities/#prague', keys: 'prague praha czech' },
  { badge: 'BUD', title: 'Budapest', sub: 'City · Hungary · coming soon', href: '/cities/#budapest', keys: 'budapest hungary' },
  { badge: 'BTS', title: 'Bratislava', sub: 'City · Slovakia · coming soon', href: '/cities/#bratislava', keys: 'bratislava slovakia' },
  { badge: 'LJU', title: 'Ljubljana', sub: 'City · Slovenia · coming soon', href: '/cities/#ljubljana', keys: 'ljubljana slovenia' },
  { badge: 'ZAG', title: 'Zagreb', sub: 'City · Croatia · coming soon', href: '/cities/#zagreb', keys: 'zagreb croatia' },
  { badge: 'KRK', title: 'Kraków', sub: 'City · Poland · coming soon', href: '/cities/#krakow', keys: 'krakow kraków poland' }
];
const SENT = [
  'Welcome to the Vienna State Opera, the first stop of Imperial Vienna.',
  'This was the first great building on the new Ringstrasse, and it opened in May 1869 with Mozart\'s Don Giovanni.',
  'The Viennese were not impressed.',
  'The street in front was raised after building began, so the house seemed to sink, and people mocked it as a sunken box.',
  'Now turn toward the Ring. On the way to the Secession, you\'ll hear how Mozart actually paid his rent.'
];
const STARTS = []; (function () { let n = 0; SENT.forEach((s) => { STARTS.push(n); n += s.length + 1; }); })();
const TOTAL = SENT.join(' ').length;
const DUR = 38;
const LEN = [
  { story: '13 min', finish: '1 h 30', stops: '8 of 12 stops', desc: 'Short: the highlights. The 8 key stops, with the essential story at each.' },
  { story: '23 min', finish: '2 h', stops: '10 of 12 stops', desc: 'Balanced: 10 stops, with the main story plus the best details.' },
  { story: '36 min', finish: '2 h 30', stops: 'All 12 stops', desc: 'Full: every stop, every story, every aside. For a slow, curious afternoon.' }
];
const DET = [
  { name: 'Mozarthaus, Domgasse', story: 'Where Mozart wrote Figaro', mins: '+15 min to your walk' },
  { name: 'Naschmarkt', story: "Vienna's belly, older than the Ring", mins: '+20 min to your walk' },
  { name: 'Postsparkasse', story: "Otto Wagner's bank of bolts and light", mins: '+12 min to your walk' }
];
const fmt = (s) => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
const TOUR_F = [
  { name: 'Imperial Vienna', live: true, ct: ['austria'], ci: ['vienna'], th: ['history'], av: ['now'], du: ['d2'], pr: ['free', 'u10'], la: ['en', 'de'] },
  { name: 'Smells of Vienna', live: false, ct: ['austria'], ci: ['vienna'], th: ['food'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Dark History of Vienna', live: false, ct: ['austria'], ci: ['vienna'], th: ['history'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Coffee Houses of Vienna', live: false, ct: ['austria'], ci: ['vienna'], th: ['food'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Gardens & Parks of Vienna', live: false, ct: ['austria'], ci: ['vienna'], th: ['nature'], av: ['soon'], du: [], pr: [], la: ['en'] },
  { name: 'Music of Vienna', live: false, ct: ['austria'], ci: ['vienna'], th: ['music'], av: ['soon'], du: [], pr: [], la: ['en'] }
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
    this.state = { menuOpen: false, q: '', focus: false, n: 1, playing: false, sent: -1, prog: 0, transcript: false, ft: 0, dt: 0, dtTaken: false, dtKept: false, fth: 0, fav: 0, sel: {}, sort: 'rec', fOpen: false };
  }
  speakFrom(idx) {
    const synth = (typeof window !== 'undefined') ? window.speechSynthesis : null;
    this._u = null;
    if (!synth || typeof SpeechSynthesisUtterance === 'undefined') { this.setState({ playing: true, sent: idx, prog: STARTS[idx] / TOTAL }); return; }
    synth.cancel();
    const text = SENT.slice(idx).join(' ');
    const base = STARTS[idx];
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'en-GB'; u.rate = 0.96; u.pitch = 0.95;
    const voices = synth.getVoices() || [];
    const v = voices.find((x) => /en-GB/i.test(x.lang) && /natural|google|daniel|serena|arthur/i.test(x.name)) || voices.find((x) => /en-GB/i.test(x.lang)) || voices.find((x) => /^en/i.test(x.lang));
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
    const wave = [];
    for (let i = 0; i < 48; i++) wave.push({ h: 6 + Math.round(26 * Math.abs(Math.sin(i * 1.73) * Math.cos(i * 0.41))), cls: s.playing && i < Math.round(prog * 48) ? 'on' : '' });
    const setN = (i) => () => this.setState({ n: i });
    const ft = s.ft || 0;
    const setFt = (i) => () => this.setState({ ft: i });
    return {
      ft0: ft === 0, ft1: ft === 1, ft2: ft === 2, ft3: ft === 3,
      fs0: ft === 0 ? 'true' : 'false', fs1: ft === 1 ? 'true' : 'false', fs2: ft === 2 ? 'true' : 'false', fs3: ft === 3 ? 'true' : 'false',
      setFt0: setFt(0), setFt1: setFt(1), setFt2: setFt(2), setFt3: setFt(3),
      ftLabel: 'ft-t' + ft,
      menuOpen: s.menuOpen,
      menuOpenStr: s.menuOpen ? 'true' : 'false',
      menuLabel: s.menuOpen ? 'Close' : 'Menu',
      toggleMenu: () => this.setMenu(!this.state.menuOpen),
      menuKey: (e) => { if (e.key === 'Escape' && this.state.menuOpen) this.setMenu(false, true); },
      q: q,
      onQ: (e) => this.setState({ q: e.target.value, focus: true }),
      onFocus: () => { clearTimeout(this._bt); this.setState({ focus: true }); },
      onBlur: () => { this._bt = setTimeout(() => this.setState({ focus: false }), 180); },
      showPop: s.focus,
      showPopStr: s.focus ? 'true' : 'false',
      popLabel: t ? (raw.length + (raw.length === 1 ? ' result' : ' results')) : 'Popular right now',
      results: results,
      noResults: !!t && raw.length === 0,
      playing: s.playing,
      paused: !s.playing,
      playLabel: s.playing ? 'Pause the story' : 'Play the story of stop 1, Vienna State Opera',
      togglePlay: () => { if (this.state.playing) { this.stopSpeech(); this.setState({ playing: false }); } else { const from = (this.state.sent < 0 || this.state.prog >= 1) ? 0 : this.state.sent; this.speakFrom(from); } },
      back: () => { const i = Math.max(0, cur - 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      fwd: () => { const i = Math.min(SENT.length - 1, cur + 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      progPct: Math.round(prog * 100),
      elapsed: fmt(prog * DUR),
      total: fmt(DUR),
      caption: s.sent >= 0 ? SENT[s.sent] : (prog >= 1 ? 'That was stop 1. In the app, the story of stop 2 starts when you reach the Secession.' : 'Press play to hear stop 1. This preview is read by your device\'s voice; the app plays the recorded narration.'),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews,
      n0: s.n === 0 ? 'true' : 'false', n1: s.n === 1 ? 'true' : 'false', n2: s.n === 2 ? 'true' : 'false',
      setN0: setN(0), setN1: setN(1), setN2: setN(2),
      nStory: LEN[s.n].story, nFinish: LEN[s.n].finish, nDesc: LEN[s.n].desc, nStops: LEN[s.n].stops, nBarCls: 'len-bar l' + s.n, nDotsCls: 'len-dots k' + s.n,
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
      tourCount: shown === 1 ? '1 tour' : shown + ' tours', noTours: shown === 0,
      showLabel: shown === 0 ? 'No tours' : [nAvail ? nAvail + ' available now' : '', nSoon ? nSoon + ' coming soon' : ''].filter(Boolean).join(' · '),
      nAvail: nAvail, nSoon: nSoon, bothKinds: nAvail > 0 && nSoon > 0,
      availLabel: nAvail + ' available now', soonLabel: nSoon + ' coming soon', noneLabel: 'No tours',
      fBadge: active.length ? ' (' + active.length + ')' : '',
      resetFilters: () => this.setState({ sel: {} }),
      onSort: (e) => this.setState({ sort: e.target.value }),
      fpCls: s.fOpen ? 'fp is-open' : 'fp', fOpenStr: s.fOpen ? 'true' : 'false',
      openF: () => this.setState({ fOpen: true }), closeF: () => this.setState({ fOpen: false }),
      dt0: s.dt === 0 ? 'true' : 'false', dt1: s.dt === 1 ? 'true' : 'false', dt2: s.dt === 2 ? 'true' : 'false',
      setDt0: () => this.setState({ dt: 0, dtTaken: false, dtKept: false }), setDt1: () => this.setState({ dt: 1, dtTaken: false, dtKept: false }), setDt2: () => this.setState({ dt: 2, dtTaken: false, dtKept: false }),
      dtName: DET[s.dt].name, dtStory: DET[s.dt].story, dtMins: DET[s.dt].mins,
      dtTakenStr: s.dtTaken ? 'true' : 'false', dtTakeLabel: s.dtTaken ? 'Added ✓' : 'Take the detour',
      dtStatus: s.dtTaken ? 'Added to your route. Your guide walks you there, tells the story, and brings you back.' : (s.dtKept ? 'No problem. Your route stays as it is.' : 'Imperial Vienna has 3 prepared detours. Ask for one any time.'),
      takeDetour: () => this.setState({ dtTaken: !this.state.dtTaken, dtKept: false }), keepWalking: () => this.setState({ dtTaken: false, dtKept: true }),
      timeLabel: s.playing ? fmt(prog * DUR) + ' / ' + fmt(DUR) : fmt(DUR),
      wave: wave,
      transcript: s.transcript,
      transcriptStr: s.transcript ? 'true' : 'false',
      transcriptLabel: s.transcript ? 'Hide transcript' : 'Read the transcript',
      toggleTranscript: () => this.setState({ transcript: !this.state.transcript })
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
