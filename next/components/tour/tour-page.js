/* ---- Tour page (next/components/tour/tour-page.js): Task 09 ----
 * TP (rendered from the tour record) = { bar, sample, dur, l: labels }.
 * - Phone conversion bar (≤980px): shown only after the purchase ticket has scrolled above the viewport, hidden again
 *   before the final action and the footer, while the menu is open, and for tours that cannot be bought (no bar markup).
 *   While hidden it is inert and aria-hidden, so it takes no focus.
 * - Recorded sample (when the record has one): native <audio>; one play/pause button whose name says what it does next,
 *   progress as a progressbar with time text, a polite status line (playing / paused / finished / error). A playing sample
 *   stops the device-voice demo (demo-player.js listens for media "play").
 * - Long itineraries: the story notes start collapsed once the script runs (without the script everything stays open).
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
      c.setState({ barOn: on });
      document.documentElement.classList.toggle('tp-bar-on', on);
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
  return {
    init(c) {
      Object.assign(c.state, { barOn: false, smpPlaying: false, smpT: 0, smpD: TP.dur || 0, smpStatus: '', smpLoading: false, smpErr: false,
                               notesOpen: true, notesReady: false });
      if (typeof window === 'undefined') return;
      let raf = 0;
      const tick = () => { if (raf) return; raf = requestAnimationFrame(() => { raf = 0; measure(c); }); };
      window.addEventListener('scroll', tick, { passive: true });
      window.addEventListener('resize', tick, { passive: true });
      window.addEventListener('pageshow', tick);
      setTimeout(() => { c.setState({ notesOpen: false, notesReady: true }); tick(); }, 0);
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
        smpTime: fmt(s.smpT) + ' / ' + fmt(d),
        smpText: sub(L.of, { a: fmt(s.smpT), b: fmt(d) }),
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
        itCls: 'it-wrap' + (TP.compact && s.notesReady && !s.notesOpen ? ' is-compact' : ''),
        notesOpenStr: (!s.notesReady || s.notesOpen) ? 'true' : 'false',
        notesLabel: (!s.notesReady || s.notesOpen) ? L.hide : L.show,
        toggleNotes: () => c.setState({ notesOpen: !c.state.notesOpen })
      };
    }
  };
})();
/* ---- end Tour page ---- */
