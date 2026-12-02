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
    this.state = { menuOpen: false, q: '', focus: false, n: 1, playing: false, sent: -1, prog: 0, transcript: false, ft: 0, dt: 0, dtTaken: false, dtKept: false };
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
    const ua = (typeof navigator !== 'undefined' && navigator.userAgent) || '';
    const devIOS = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && typeof navigator !== 'undefined' && navigator.maxTouchPoints > 1);
    const devAndroid = !devIOS && /Android/i.test(ua);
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
      devIOS: devIOS, devAndroid: devAndroid,
      iosCls: 'box ga-card' + (devIOS ? ' is-you' : ''),
      andCls: 'box ga-card' + (devAndroid ? ' is-you' : ''),
      qrCls: 'box ga-card ga-qrcard' + (devIOS || devAndroid ? ' is-phone' : ''),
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
