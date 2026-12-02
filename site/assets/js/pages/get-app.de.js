import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [
  { badge: 'IV', title: 'Kaiserliches Wien', sub: 'Tour · Wien · 1 h 30 – 2 h 30 · €6,99', href: '/de/tours/imperial-vienna/', keys: 'kaiserlich kaiserliches imperial geschichte history habsburg hofburg oper opera tour spaziergang walk' },
  { badge: 'VIE', title: 'Wien', sub: 'Stadt · Österreich · jetzt verfügbar', href: '/de/cities/vienna/', keys: 'wien vienna österreich austria stadt city' },
    { badge: 'PRG', title: 'Prag', sub: 'Stadt · Tschechien · demnächst', href: '/de/cities/#prague', keys: 'prag prague praha tschechien czech' },
  { badge: 'BUD', title: 'Budapest', sub: 'Stadt · Ungarn · demnächst', href: '/de/cities/#budapest', keys: 'budapest ungarn hungary' },
  { badge: 'BTS', title: 'Bratislava', sub: 'Stadt · Slowakei · demnächst', href: '/de/cities/#bratislava', keys: 'bratislava pressburg slowakei slovakia' },
  { badge: 'LJU', title: 'Ljubljana', sub: 'Stadt · Slowenien · demnächst', href: '/de/cities/#ljubljana', keys: 'ljubljana laibach slowenien slovenia' },
  { badge: 'ZAG', title: 'Zagreb', sub: 'Stadt · Kroatien · demnächst', href: '/de/cities/#zagreb', keys: 'zagreb agram kroatien croatia' },
  { badge: 'KRK', title: 'Krakau', sub: 'Stadt · Polen · demnächst', href: '/de/cities/#krakow', keys: 'krakau krakow kraków polen poland' }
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
const LEN = [
  { story: '13 min', finish: '1 h 30', stops: '8 von 12 Stationen', desc: 'Kurz: die Highlights. Die 8 wichtigsten Stationen, jeweils mit der wesentlichen Geschichte.' },
  { story: '23 min', finish: '2 h', stops: '10 von 12 Stationen', desc: 'Ausgewogen: 10 Stationen, mit der Hauptgeschichte und den besten Details.' },
  { story: '36 min', finish: '2 h 30', stops: 'Alle 12 Stationen', desc: 'Voll: jede Station, jede Geschichte, jede Randbemerkung. Für einen langsamen, neugierigen Nachmittag.' }
];
const DET = [
  { name: 'Mozarthaus, Domgasse', story: 'Wo Mozart den Figaro schrieb', mins: '+15 min für deinen Spaziergang' },
  { name: 'Naschmarkt', story: "Wiens Bauch, älter als der Ring", mins: '+20 min für deinen Spaziergang' },
  { name: 'Postsparkasse', story: "Otto Wagners Bank aus Bolzen und Licht", mins: '+12 min für deinen Spaziergang' }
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
      n0: s.n === 0 ? 'true' : 'false', n1: s.n === 1 ? 'true' : 'false', n2: s.n === 2 ? 'true' : 'false',
      setN0: setN(0), setN1: setN(1), setN2: setN(2),
      nStory: LEN[s.n].story, nFinish: LEN[s.n].finish, nDesc: LEN[s.n].desc, nStops: LEN[s.n].stops, nBarCls: 'len-bar l' + s.n, nDotsCls: 'len-dots k' + s.n,
      dt0: s.dt === 0 ? 'true' : 'false', dt1: s.dt === 1 ? 'true' : 'false', dt2: s.dt === 2 ? 'true' : 'false',
      setDt0: () => this.setState({ dt: 0, dtTaken: false, dtKept: false }), setDt1: () => this.setState({ dt: 1, dtTaken: false, dtKept: false }), setDt2: () => this.setState({ dt: 2, dtTaken: false, dtKept: false }),
      dtName: DET[s.dt].name, dtStory: DET[s.dt].story, dtMins: DET[s.dt].mins,
      dtTakenStr: s.dtTaken ? 'true' : 'false', dtTakeLabel: s.dtTaken ? 'Hinzugefügt ✓' : 'Umweg nehmen',
      dtStatus: s.dtTaken ? 'Zu deiner Route hinzugefügt. Dein Guide führt dich hin, erzählt die Geschichte und bringt dich zurück.' : (s.dtKept ? 'Kein Problem. Deine Route bleibt, wie sie ist.' : 'Kaiserliches Wien hat 3 vorbereitete Umwege. Frag jederzeit nach einem.'),
      takeDetour: () => this.setState({ dtTaken: !this.state.dtTaken, dtKept: false }), keepWalking: () => this.setState({ dtTaken: false, dtKept: true }),
      timeLabel: s.playing ? fmt(prog * DUR) + ' / ' + fmt(DUR) : fmt(DUR),
      wave: wave,
      transcript: s.transcript,
      transcriptStr: s.transcript ? 'true' : 'false',
      transcriptLabel: s.transcript ? 'Transkript ausblenden' : 'Transkript lesen',
      toggleTranscript: () => this.setState({ transcript: !this.state.transcript })
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
