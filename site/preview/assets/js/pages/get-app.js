import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [{"badge": "IV", "title": "Imperial Vienna", "sub": "Tour · Vienna · 1 h 30 – 2 h 30 · €6.99", "href": "/preview/tours/imperial-vienna/", "keys": "imperial history habsburg hofburg opera tour walk"}, {"badge": "VIE", "title": "Vienna", "sub": "City · Austria · available now", "href": "/preview/cities/vienna/", "keys": "wien vienna austria city"}, {"badge": "PRG", "title": "Prague", "sub": "City · Czechia · coming soon", "href": "/preview/cities/#prague", "keys": "prague praha czech"}, {"badge": "BTS", "title": "Bratislava", "sub": "City · Slovakia · coming soon", "href": "/preview/cities/#bratislava", "keys": "bratislava slovakia"}, {"badge": "BUD", "title": "Budapest", "sub": "City · Hungary · coming soon", "href": "/preview/cities/#budapest", "keys": "budapest hungary"}, {"badge": "LJU", "title": "Ljubljana", "sub": "City · Slovenia · coming soon", "href": "/preview/cities/#ljubljana", "keys": "ljubljana slovenia"}, {"badge": "ZAG", "title": "Zagreb", "sub": "City · Croatia · coming soon", "href": "/preview/cities/#zagreb", "keys": "zagreb croatia"}, {"badge": "KRK", "title": "Kraków", "sub": "City · Poland · coming soon", "href": "/preview/cities/#krakow", "keys": "krakow kraków poland"}];
const SENT = ["Welcome to the Vienna State Opera, the first stop of Imperial Vienna.", "This was the first great building on the new Ringstrasse, and it opened in May 1869 with Mozart's Don Giovanni.", "The Viennese were not impressed.", "The street in front was raised after building began, so the house seemed to sink, and people mocked it as a sunken box.", "Now turn toward the Ring. On the way to the Secession, you'll hear how Mozart actually paid his rent."];
const STARTS = []; (function () { let n = 0; SENT.forEach((s) => { STARTS.push(n); n += s.length + 1; }); })();
const TOTAL = SENT.join(' ').length;
const DUR = 38;
const fmt = (s) => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
const HG_NAV = {
  labels: {"menu": "Menu", "close": "Close"},
  init(c) {
    c.setMenu = (open, refocus) => {
      c.setState({ menuOpen: open });
      if (typeof document === 'undefined') return;
      document.documentElement.classList.toggle('menu-open', open);
      setTimeout(() => {
        ['top', 'site-footer'].forEach((id) => { const el = document.getElementById(id); if (el) el.inert = open; });
        const t = open ? document.querySelector('#mnav a') : (refocus ? document.querySelector('.menu-btn') : null);
        if (t) t.focus();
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
    this.state = { menuOpen: false, q: '', focus: false, playing: false, sent: -1, prog: 0 };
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
    return {
      devIOS: devIOS, devAndroid: devAndroid,
      iosCls: 'box ga-card' + (devIOS ? ' is-you' : ''),
      andCls: 'box ga-card' + (devAndroid ? ' is-you' : ''),
      qrCls: 'box ga-card ga-qrcard' + (devIOS || devAndroid ? ' is-phone' : ''),
      ...HG_NAV.vals(this),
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
      playLabel: s.playing ? 'Pause the story' : "Play the story of stop 1, Vienna State Opera",
      togglePlay: () => { if (this.state.playing) { this.stopSpeech(); this.setState({ playing: false }); } else { const from = (this.state.sent < 0 || this.state.prog >= 1) ? 0 : this.state.sent; this.speakFrom(from); } },
      back: () => { const i = Math.max(0, cur - 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      fwd: () => { const i = Math.min(SENT.length - 1, cur + 1); if (this.state.playing) this.speakFrom(i); else this.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
      progPct: Math.round(prog * 100),
      elapsed: fmt(prog * DUR),
      total: fmt(DUR),
      caption: s.sent >= 0 ? SENT[s.sent] : (prog >= 1 ? "That was stop 1. In the app, the story of stop 2 starts when you reach the Secession." : 'Press play to hear stop 1. This preview is read by your device\'s voice; the app plays the recorded narration.'),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
