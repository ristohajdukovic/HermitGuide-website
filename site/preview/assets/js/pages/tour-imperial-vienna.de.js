import { DCLogic, mount } from '../dc.js';
const SENT = ["Willkommen an der Wiener Staatsoper, der ersten Station von Kaiserliches Wien.", "Sie war der erste große Bau an der neuen Ringstraße und wurde im Mai 1869 mit Mozarts Don Giovanni eröffnet.", "Die Wiener waren nicht beeindruckt.", "Die Straße davor wurde nach Baubeginn angehoben, sodass das Haus zu versinken schien, und man verspottete es als versunkene Kiste.", "Jetzt dreh dich zum Ring. Auf dem Weg zur Secession hörst du, wie Mozart eigentlich seine Miete zahlte."];
/* ---- Demo player (src/components/demo-player/demo-player.js): the phone demos on Home, How it works and tour pages ----
 * Reads the demo sentences (SENT, rendered from the demo tour record) with the device's voice. One implementation for every phone:
 * - starts only on request (play button or "Try the audio demo"), never on load or scroll;
 * - one voice at a time: starting a demo stops any other demo, and a playing <audio>/<video> stops the demo;
 * - leaving the page (a link, the language switch, closing the tab) stops the voice (pagehide);
 * - a missing or failing voice ends with a message and the How it works link (noVoice);
 * - a polite status line announces play / pause / end / failure only; the caption itself is not a live region,
 *   so screen readers do not read each sentence over the device voice.
 * Task 11: every text comes from HG_RT (content/copy/runtime.json, the page's locale); the voice language is HG_RT.speech.
 * Usage in a page component: constructor → HG_DEMO.init(this); renderVals → ...HG_DEMO.vals(this, {play: '…', end: '…'}).
 */
const HG_DEMO = (function () {
  const live = [];
  const STARTS = []; (function () { let n = 0; SENT.forEach((s) => { STARTS.push(n); n += s.length + 1; }); })();
  const TOTAL = Math.max(1, SENT.join(' ').length);
  const synthOf = () => { try { return (typeof window !== 'undefined' && window.speechSynthesis) || null; } catch (e) { return null; } };
  function halt(c, status) { c._u = null; if (c.state.playing) c.setState({ playing: false, status: status || 'paused' }); }
  function stopAll(except) {
    live.forEach((c) => { if (c !== except) halt(c); });
    if (!except) { const s = synthOf(); try { if (s) s.cancel(); } catch (e) {} }
  }
  if (typeof window !== 'undefined') {
    window.addEventListener('pagehide', () => stopAll(null));
    // another sound on the page (a sample, a video) takes over: the demo pauses
    document.addEventListener('play', (e) => { if (e.target && /^(AUDIO|VIDEO)$/.test(e.target.tagName)) stopAll(null); }, true);
  }
  function speakFrom(c, idx) {
    const synth = synthOf();
    c._u = null;
    if (!synth || typeof SpeechSynthesisUtterance === 'undefined') { c.setState({ playing: false, noVoice: true, status: 'novoice', sent: idx, prog: STARTS[idx] / TOTAL }); return; }
    stopAll(c);
    synth.cancel();
    const text = SENT.slice(idx).join(' ');
    const base = STARTS[idx];
    const u = new SpeechSynthesisUtterance(text);
    u.lang = HG_RT.speech; u.rate = 0.96; u.pitch = 0.95;
    const voices = synth.getVoices() || [];
    // Task 11: the voice of the page language (locales.json "speech"): exact tag first, then any voice of that language
    const tag = HG_RT.speech.toLowerCase(), primary = tag.split('-')[0];
    const v = voices.find((x) => String(x.lang).toLowerCase().replace('_', '-') === tag && /natural|google|daniel|serena|arthur/i.test(x.name)) || voices.find((x) => String(x.lang).toLowerCase().replace('_', '-') === tag) || voices.find((x) => String(x.lang).toLowerCase().split(/[-_]/)[0] === primary);
    if (v) u.voice = v;
    u.onboundary = (e) => {
      if (c._u !== u) return;
      const abs = base + (e.charIndex || 0);
      let si = 0;
      for (let k = 0; k < STARTS.length; k++) if (abs >= STARTS[k]) si = k;
      if (si !== c.state.sent || Math.abs(abs / TOTAL - c.state.prog) > 0.004) c.setState({ sent: si, prog: abs / TOTAL });
    };
    u.onend = () => { if (c._u !== u) return; c._u = null; c.setState({ playing: false, status: 'ended', sent: -1, prog: 1 }); };
    // a voice that fails to play (no voices, blocked audio) ends the demo with a way on; a stop by the visitor is no failure
    u.onerror = (e) => { if (c._u !== u || (e && (e.error === 'interrupted' || e.error === 'canceled'))) return; c._u = null; c.setState({ playing: false, noVoice: true, status: 'novoice' }); };
    c._u = u;
    c.setState({ playing: true, status: 'playing', sent: idx, prog: base / TOTAL });
    synth.speak(u);
  }
  // Task 06.1: the device voice cannot reliably resume mid-sentence, so a pause goes back to the start of the sentence
  // and the controls say so (status line, button label); the bar shows that place too
  function stop(c) {
    c._u = null;
    const s = synthOf(); try { if (s) s.cancel(); } catch (e) {}
    const i = c.state.sent < 0 ? 0 : c.state.sent;
    c.setState({ playing: false, status: 'paused', prog: c.state.prog >= 1 ? 1 : STARTS[i] / TOTAL });
  }
  return {
    init(c) {
      Object.assign(c.state, { playing: false, sent: -1, prog: 0, status: '' });
      live.push(c);
    },
    speakFrom: speakFrom,
    stop: stop,
    from(c) { return (c.state.sent < 0 || c.state.prog >= 1) ? 0 : c.state.sent; },
    vals(c, t) {
      const s = c.state;
      const cur = s.sent < 0 ? 0 : s.sent;
      const prog = Math.min(1, Math.max(0, s.prog || 0));
      return {
        playing: s.playing,
        paused: !s.playing,
        playLabel: s.playing ? HG_RT.t('demo.pause') : (s.sent >= 0 && s.prog < 1 && !s.noVoice ? HG_RT.t('demo.resume', { i: cur + 1 }) : t.play),
        togglePlay: () => { if (c.state.playing) stop(c); else speakFrom(c, HG_DEMO.from(c)); },
        // previous / next sentence: while playing they jump and keep playing; while paused they only move the place
        back: () => { const i = Math.max(0, cur - 1); if (c.state.playing) speakFrom(c, i); else c.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
        fwd: () => { const i = Math.min(SENT.length - 1, cur + 1); if (c.state.playing) speakFrom(c, i); else c.setState({ sent: i, prog: STARTS[i] / TOTAL }); },
        progPct: Math.round(prog * 100),
        // where the story is: a sentence count, not a clock (the device voice sets the real length)
        posLabel: HG_RT.t('demo.position', { i: s.sent < 0 ? (prog >= 1 ? SENT.length : 1) : cur + 1, n: SENT.length }),
        noVoice: !!s.noVoice,
        caption: s.noVoice ? (t.fail || HG_RT.t('demo.fail')) : s.sent >= 0 ? SENT[s.sent] : (prog >= 1 ? t.end : HG_RT.t('demo.idle')),
        demoStatus: s.status ? HG_RT.t('demo.status.' + s.status) : ''
      };
    }
  };
})();
/* ---- end Demo player ---- */
const TP = {"bar": true, "sample": false, "dur": 0, "compact": true, "l": {"play": "Hörprobe abspielen: %name%", "pause": "Hörprobe pausieren: %name%", "resume": "Hörprobe fortsetzen: %name%", "playing": "Wird abgespielt", "paused": "Pausiert", "ended": "Beendet", "error": "Die Hörprobe konnte nicht abgespielt werden.", "loading": "Hörprobe wird geladen: %name%", "of": "%a% von %b%", "it_hide": "Kurzübersicht zeigen", "it_show": "Vollständige Route zeigen (12 Stationen)", "name": ""}};
/* ---- Tour page (next/components/tour/tour-page.js): Task 09 ----
 * TP (rendered from the tour record) = { bar, sample, dur, l: labels }.
 * - Phone conversion bar (≤980px): shown only after the purchase ticket has scrolled above the viewport, hidden again
 *   before the final action and the footer, while the menu is open, and for tours that cannot be bought (no bar markup).
 *   While hidden it is inert and aria-hidden, so it takes no focus.
 * - Recorded sample (when the record has one): native <audio>; one play/pause button whose name says what it does next,
 *   progress as a progressbar with time text, a polite status line (playing / paused / finished / error). A playing sample
 *   stops the device-voice demo (demo-player.js listens for media "play").
 * - Long itineraries (TP.compact): once the script runs, the list shows the overview entries (.it-rep + .it-more) and a
 *   "Show complete itinerary" button (aria-expanded). The state is kept in history.state (Back restores it). A URL or
 *   link targeting an entry inside the list opens it first. Without the script the whole list is shown.
 * - When the bar hides while one of its controls has focus, focus moves to the visible action of the same kind.
 * Usage: constructor → HG_TP.init(this); renderVals → ...HG_TP.vals(this).
 */
const HG_TP = (function () {
  const fmt = (s) => { s = Math.max(0, Math.round(s || 0)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
  const sub = (txt, map) => Object.keys(map).reduce((a, k) => a.split('%' + k + '%').join(map[k]), txt);
  function audio() { return typeof document !== 'undefined' ? document.getElementById('tp-audio') : null; }
  function measure(c) {
    if (!TP.bar || typeof window === 'undefined') return;
    const buy = document.getElementById('buy'), fin = document.getElementById('next-step');
    const narrow = window.matchMedia('(max-width: 980px)').matches;
    let on = false;
    if (narrow && buy && fin && !c.state.menuOpen) {
      const vh = window.innerHeight || document.documentElement.clientHeight;
      on = buy.getBoundingClientRect().bottom < 0 && fin.getBoundingClientRect().top > vh;
    }
    if (on !== c.state.barOn) {
      const bar = document.getElementById('tp-bar');
      const had = !on && bar && bar.contains(document.activeElement);
      c.setState({ barOn: on });
      document.documentElement.classList.toggle('tp-bar-on', on);
      if (had) {
        const vh = window.innerHeight || document.documentElement.clientHeight;
        const vis = [...document.querySelectorAll('#next-step [data-tp-cta], #buy [data-tp-cta]')].find((a) => { const r = a.getBoundingClientRect(); return r.bottom > 0 && r.top < vh; });
        if (vis) vis.focus({ preventScroll: true });
      }
    }
  }
  function wireAudio(c, tries) {
    const a = audio();
    if (!a) { if (tries < 40) setTimeout(() => wireAudio(c, tries + 1), 100); return; }
    if (a._tp) return;
    a._tp = true;
    a.addEventListener('timeupdate', () => c.setState({ smpT: a.currentTime }));
    a.addEventListener('loadedmetadata', () => { if (isFinite(a.duration)) c.setState({ smpD: a.duration }); });
    a.addEventListener('playing', () => c.setState({ smpPlaying: true, smpLoading: false, smpStatus: 'playing', smpErr: false }));
    a.addEventListener('waiting', () => c.setState({ smpLoading: true }));
    a.addEventListener('pause', () => { if (!a.ended) c.setState({ smpPlaying: false, smpStatus: 'paused' }); });
    a.addEventListener('ended', () => c.setState({ smpPlaying: false, smpStatus: 'ended', smpT: 0 }));
    a.addEventListener('error', () => c.setState({ smpPlaying: false, smpLoading: false, smpStatus: 'error', smpErr: true }));
  }
  function inList(hash) {
    try { const el = hash && hash.length > 1 && document.getElementById(decodeURIComponent(hash.slice(1))); return el && el.closest('#itinerary') ? el : null; } catch (e) { return null; }
  }
  function reveal(c) {
    const el = inList(location.hash);
    if (!el || !TP.compact) return;
    if (!c.state.itOpen) { c.setState({ itOpen: true }); remember(true); }
    setTimeout(() => el.scrollIntoView({ block: 'center' }), 30);
  }
  function remember(open) {
    try { history.replaceState(Object.assign({}, history.state || {}, { tpIt: open }), ''); } catch (e) {}
  }
  return {
    init(c) {
      Object.assign(c.state, { barOn: false, smpPlaying: false, smpT: 0, smpD: TP.dur || 0, smpStatus: '', smpLoading: false, smpErr: false,
                               itOpen: true, itReady: false });
      if (typeof window === 'undefined') return;
      document.documentElement.classList.add('tp-js');     // overview CSS applies only with the script running
      let raf = 0;
      const tick = () => { if (raf) return; raf = requestAnimationFrame(() => { raf = 0; measure(c); }); };
      window.addEventListener('scroll', tick, { passive: true });
      window.addEventListener('resize', tick, { passive: true });
      window.addEventListener('pageshow', tick);
      setTimeout(() => {
        const st = (history.state && typeof history.state.tpIt === 'boolean') ? history.state.tpIt : false;
        c.setState({ itOpen: st || !!inList(location.hash), itReady: true });
        tick();
      }, 0);
      window.addEventListener('hashchange', () => reveal(c));
      document.addEventListener('click', (e) => {       // same-page links to an entry (e.g. #stop-07) also open the list
        const a = e.target.closest && e.target.closest('a[href^="#"]');
        if (a && inList(a.getAttribute('href'))) setTimeout(() => reveal(c), 0);
      });
      if (TP.sample) wireAudio(c, 0);
      // the device-voice demo starting (speech) stops the sample too
      document.addEventListener('click', (e) => { const a = audio(); if (a && !a.paused && e.target.closest && e.target.closest('.np-ctrl .pl')) a.pause(); }, true);
    },
    vals(c) {
      const s = c.state, L = TP.l;
      const on = !!s.barOn && !s.menuOpen;
      const d = s.smpD || TP.dur || 0;
      const pct = d ? Math.min(100, Math.round((s.smpT / d) * 100)) : 0;
      const name = { name: L.name };
      const label = s.smpLoading ? L.loading : s.smpPlaying ? L.pause : (s.smpT > 0 ? L.resume : L.play);
      return {
        barCls: 'tp-bar' + (on ? ' is-on' : ''),
        barOff: !on,
        barHidden: on ? 'false' : 'true',
        smpPlaying: !!s.smpPlaying,
        smpPaused: !s.smpPlaying,
        smpLabel: sub(label, name),
        smpPct: pct,
        smpTime: d ? fmt(s.smpT) + ' / ' + fmt(d) : fmt(s.smpT),
        smpText: d ? sub(L.of, { a: fmt(s.smpT), b: fmt(d) }) : fmt(s.smpT),
        smpStatus: s.smpStatus === 'playing' ? L.playing : s.smpStatus === 'paused' ? L.paused : s.smpStatus === 'ended' ? L.ended : s.smpStatus === 'error' ? L.error : '',
        smpToggle: () => {
          const a = audio();
          if (!a) return;
          if (!a.paused) { a.pause(); return; }
          try { if (window.speechSynthesis) window.speechSynthesis.cancel(); } catch (e) {}
          c.setState({ smpLoading: a.readyState < 3 });
          const p = a.play();
          if (p && p.catch) p.catch(() => c.setState({ smpLoading: false, smpStatus: 'error', smpErr: true }));
        },
        itCls: 'it-wrap' + (TP.compact && s.itReady && !s.itOpen ? ' is-collapsed' : ''),
        itOpenStr: s.itOpen ? 'true' : 'false',
        itBtnHidden: !s.itReady,
        itLabel: s.itOpen ? L.it_hide : L.it_show,
        toggleIt: () => {
          const open = !c.state.itOpen;
          c.setState({ itOpen: open }); remember(open);
          if (!open) setTimeout(() => { const b = document.getElementById('it-toggle'); if (b) b.scrollIntoView({ block: 'nearest' }); }, 30);
        }
      };
    }
  };
})();
/* ---- end Tour page ---- */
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
    this.state = { menuOpen: false };
    HG_DEMO.init(this);
    HG_TP.init(this);
  }
  renderVals() {
    const s = this.state;
    return {
      ...HG_NAV.vals(this),
      ...HG_DEMO.vals(this, { play: "Geschichte von Station 1 abspielen, Wiener Staatsoper", end: "Das war Station 1. In der App startet die Geschichte von Station 2, sobald du die Secession erreichst." }),
      ...HG_TP.vals(this),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
