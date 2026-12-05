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
