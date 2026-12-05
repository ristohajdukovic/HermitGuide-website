/* ---- Tours page (components/catalogue/tours-page.js), Tasks 07 and 07.1 ----
 * The Tours page's state and bindings on top of the catalogue engine (HG_CAT). No catalogue rule lives here: results,
 * counts, sorting, chips, conflicts and the URL format all come from HG_CAT. This file owns the interaction:
 *   - applied state (state.st) = the URL; committed actions push one history entry (never per keystroke);
 *   - the mobile filter sheet edits a pending copy (state.pend); Apply commits it, Cancel / Escape / close discard it;
 *   - each availability section has its own "Show more" extent (state.lim), kept in history.state, so Back from a
 *     tour page returns to the same list;
 *   - a link to #tour-<slug> (an upcoming tour found by search) reveals and scrolls to that card.
 * DESIGN.md "Catalogue" describes the layout and the states.
 */
const HG_TOURS = (function () {
  const C = HG_CAT, D = C.D, own = C.own;
  const lbl = {};
  Object.keys(D.labels).forEach((k) => { lbl[k.replace(/\./g, '_')] = D.labels[k]; });
  const fill = HG_TEXT.fill;
  const clone = (x) => JSON.parse(JSON.stringify(x));
  const plural = (base, n) => fill(HG_RT.pick(D.labels[base], n), { n: HG_RT.num(n) });   // Task 11: the locale's plural rule
  const SECS = ['av', 'paused', 'soon'];
  const PAGE = { av: D.page, paused: D.pausedPage, soon: D.soonPage };   // site.json → catalogue.*page_size
  const firstLim = () => ({ av: PAGE.av, paused: PAGE.paused, soon: PAGE.soon });
  // options that exist anywhere in the catalogue (an option no listed tour has is never offered)
  const present = new Map();
  C.FAMS.forEach((f) => {
    const ids = (own(D.fam, f) ? D.fam[f] : []).map((o) => o.id);
    if (f === 'price') Object.keys(D.cur).forEach((cur) => (D.cur[cur].bands || []).forEach((b) => ids.push(b.id)));
    ids.forEach((id) => {
      const st = C.empty(); st.f[f] = [id];
      present.set(f + ':' + id, D.tours.filter((t) => C.matches(t, st)).length);
    });
  });
  const total = D.tours.length;
  const nCur = Object.keys(D.cur).length;

  function url(st) { return location.pathname + C.serialize(st, location.search); }
  function hs() { return history.state && typeof history.state === 'object' ? history.state : {}; }
  function limFrom(h) {        // the extent kept in history.state, never smaller than one page per section
    const l = firstLim(), k = h && h.cxLim;
    if (k && typeof k === 'object') SECS.forEach((s) => { const v = parseInt(k[s], 10); if (v > l[s]) l[s] = v; });
    return l;
  }
  function focusLater(sel) {
    setTimeout(() => { const el = typeof sel === 'string' ? document.querySelector(sel) : sel(); if (el) el.focus({ preventScroll: false }); }, 30);
  }
  function lock(on) { document.documentElement.classList.toggle('cx-lock', !!on); }
  // Sorting sets each card's CSS order; the cards are then moved in the document too, so reading and Tab order follow
  // what is on screen (runs after the render, keeps the focused element focused)
  function reorder() {
    if (typeof document === 'undefined') return;
    document.querySelectorAll('.cx-grid').forEach((ul) => {
      const lis = Array.prototype.slice.call(ul.children);
      const want = lis.slice().sort((a, b) => (parseInt(a.style.order, 10) || 0) - (parseInt(b.style.order, 10) || 0));
      if (want.every((li, i) => li === lis[i])) return;
      const act = document.activeElement;
      want.forEach((li) => ul.appendChild(li));
      if (act && act !== document.activeElement && document.contains(act)) act.focus({ preventScroll: true });
    });
  }
  // #tour-<slug>: raise that section's extent so the card is shown, then bring it into view below the sticky header
  function reveal(c, slug) {
    const t = D.tours.find((x) => x.slug === slug);
    if (!t) return;
    const r = C.results(c.state.st);
    const sec = t.av === 'available' ? ['av', r.available] : t.av === 'coming_soon' ? ['soon', r.soon] : ['paused', r.paused];
    const i = sec[1].findIndex((x) => x.id === t.id);
    if (i === -1) return;
    if (i >= c.state.lim[sec[0]]) {
      const lim = Object.assign({}, c.state.lim);
      lim[sec[0]] = Math.ceil((i + 1) / PAGE[sec[0]]) * PAGE[sec[0]];
      history.replaceState(Object.assign({}, hs(), { cxLim: lim }), '');
      c.setState({ lim: lim });
    }
    setTimeout(() => {
      const li = document.getElementById('tour-' + slug), card = li && li.querySelector('.lc');
      if (!card) return;
      const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      li.scrollIntoView({ block: 'start', behavior: still ? 'auto' : 'smooth' });
      card.focus({ preventScroll: true });
    }, 60);
  }

  function commit(c, st) {
    const href = url(st);
    if (href !== location.pathname + location.search) history.pushState({ cxLim: firstLim() }, '', href);
    c.setState({ st: st, q: st.q, lim: firstLim(), invalid: [] });
  }
  // a change from the filter controls: pending while the sheet is open, applied at once otherwise
  function change(c, st) {
    if (c.state.fOpen) c.setState({ pend: st });
    else commit(c, st);
  }
  function closeSheet(c, apply, refocus) {
    const st = c.state.pend;
    lock(false);
    c.setState({ fOpen: false, pend: null });
    if (apply && st) commit(c, st);
    if (refocus !== false) focusLater('.fp-open');
  }

  function init(c) {
    const p = C.parse(location.search);
    Object.assign(c.state, { st: p.state, q: p.state.q, invalid: p.invalid, lim: limFrom(hs()), fOpen: false, pend: null, open: {} });
    // the address states the applied choices: unknown values (reported), empty values and duplicates are dropped
    const clean = url(p.state);
    if (clean !== location.pathname + location.search) history.replaceState(Object.assign({}, hs()), '', clean + location.hash);
    c.onSearch = (term) => commit(c, Object.assign(clone(c.state.st), { q: C.cleanQ(term) }));
    window.addEventListener('popstate', () => {
      const q = C.parse(location.search);
      lock(false);
      c.setState({ st: q.state, q: q.state.q, invalid: q.invalid, lim: limFrom(hs()), fOpen: false, pend: null });
    });
    // a page restored from the back/forward cache never comes back locked behind a sheet
    window.addEventListener('pageshow', (e) => { if (e.persisted && c.state.fOpen) closeSheet(c, false, false); else lock(false); });
    if (window.matchMedia) {   // the sheet is a small-screen control: widening the window closes it without applying
      const mq = window.matchMedia('(min-width: 981px)');
      const on = (e) => { if (e.matches && c.state.fOpen) closeSheet(c, false); };
      if (mq.addEventListener) mq.addEventListener('change', on);
    }
    const byHash = () => { const m = /^#tour-([a-z0-9-]+)$/.exec(location.hash || ''); if (m) setTimeout(() => reveal(c, m[1]), 0); };
    byHash();
    window.addEventListener('hashchange', byHash);
  }

  function vals(c) {
    const s = c.state, st = s.st, ed = s.fOpen && s.pend ? s.pend : st;
    const r = C.results(st);
    const rEd = ed === st ? r : C.results(ed);
    const fac = C.facets(ed);
    const facA = ed === st ? fac : C.facets(st);
    const v = { lbl: lbl, fams: D.fams };
    if (typeof queueMicrotask === 'function') queueMicrotask(reorder);

    /* cards: one class/order/match binding per catalogue card (the markup is generated, never rebuilt) */
    const pos = new Map();
    const lists = { av: r.available, paused: r.paused, soon: r.soon };
    SECS.forEach((sec) => lists[sec].forEach((t, i) => pos.set(t.id, [i, i < s.lim[sec]])));
    D.tours.forEach((t) => {
      const p = pos.get(t.id);
      v['c' + t.i] = p && p[1] ? 'lc-li' : 'lc-li is-off';
      v['o' + t.i] = 'order:' + (p ? p[0] : 0);
      const mm = C.matchedModes(t, st);
      v['m' + t.i] = mm.length ? fill(D.labels.match, { modes: mm.map((x) => (own(D.modes, x[0]) ? D.modes[x[0]] : x[0]) + ' ' + (own(D.minutes, String(x[1])) ? D.minutes[String(x[1])] : x[1])).join(D.labels['match.join']) }) : '';
    });

    /* result summary (role=status): the total, then how it splits by availability */
    const parts = [];
    if (r.total) {
      parts.push(plural('results', r.total));
      const kinds = [r.nAv && fill(D.labels.available, { n: r.nAv }), r.nPaused && fill(D.labels.paused, { n: r.nPaused }), r.nSoon && fill(D.labels.soon, { n: r.nSoon })].filter(Boolean);
      if (kinds.length > 1 || (kinds.length === 1 && r.nAv !== r.total)) parts.push(...kinds);
    }
    v.countLabel = r.total ? parts.join(' · ') : D.labels.none;
    v.nAv = r.nAv; v.nPaused = r.nPaused; v.nSoon = r.nSoon;
    v.hideAv = r.nAv === 0; v.hidePaused = r.nPaused === 0; v.hideSoon = r.nSoon === 0;
    // "Show more" per section: the same control, its own page size, focus to the first newly shown card
    const more = (sec) => () => {
      const from = s.lim[sec], first = lists[sec][from];
      const lim = Object.assign({}, s.lim); lim[sec] = from + PAGE[sec];
      history.replaceState(Object.assign({}, hs(), { cxLim: lim }), '');
      c.setState({ lim: lim });
      if (first) focusLater(() => { const li = document.getElementById('tour-' + first.slug); return li && li.querySelector('.lc'); });
    };
    [['Av', 'av', r.nAv], ['Paused', 'paused', r.nPaused], ['Soon', 'soon', r.nSoon]].forEach(([k, sec, n]) => {
      v['more' + k] = n > s.lim[sec];
      v['more' + k + 'Label'] = fill(D.labels.more, { n: Math.min(PAGE[sec], n - s.lim[sec]) });
      v['showMore' + k] = more(sec);
    });

    /* empty and exceptional states (the empty catalogue is static markup) */
    const filtersOn = C.FAMS.some((f) => st.f[f].length) || (!!st.cur && C.multi);
    v.showEmpty = total > 0 && r.total === 0;
    v.emptyText = st.q && !filtersOn ? fill(D.labels['empty.search'], { q: st.q }) : D.labels['empty.filters'];
    v.emptyActs = [];
    if (st.q) v.emptyActs.push({ label: D.labels.clear_search, go: () => commit(c, Object.assign(clone(st), { q: '' })) });
    if (filtersOn) v.emptyActs.push({ label: D.labels.clear_filters, go: () => { const n = C.empty(); n.q = st.q; n.sort = st.sort; commit(c, n); } });
    const onlySoonAsked = st.f.availability.length === 1 && st.f.availability[0] === 'coming-soon';
    v.soonOnly = C.active(st) && r.nAv === 0 && r.nPaused === 0 && r.nSoon > 0 && !onlySoonAsked;
    v.soonOnlyText = fill(D.labels['summary.only_soon'], { n: r.nSoon });

    /* chips (applied state) */
    v.chips = C.chips(st).map((ch) => {
      const fam = ch.kind === 'f' || ch.kind === 'cur' ? D.fams[ch.fam] : '';
      return { fam: fam, label: ch.label, aria: fill(D.labels['chip.remove'], { label: (fam ? fam + ': ' : '') + ch.label }), rm: () => commit(c, C.remove(st, ch)) };
    });
    v.hasChips = v.chips.length > 0;
    v.clearAll = () => commit(c, C.empty());
    v.fBadge = (() => { const n = C.FAMS.reduce((a, f) => a + st.f[f].length, 0) + (st.cur && C.multi ? 1 : 0); return n ? ' (' + n + ')' : ''; })();
    v.invalidText = s.invalid && s.invalid.length ? fill(D.labels.invalid, { list: s.invalid.slice(0, 6).join(', ') + (s.invalid.length > 6 ? ', …' : '') }) : '';
    v.dismissInvalid = () => c.setState({ invalid: [] });
    v.conflicts = C.conflicts(st).map((k) => {
      const country = st.f.country.map((x) => C.label('country', x)).join(' / ');
      const city = C.label('city', k.city);
      return { text: fill(D.labels.conflict, { city: city, country: country }),
               rmCity: () => commit(c, C.remove(st, { kind: 'f', fam: 'city', id: k.city })), rmCityL: fill(D.labels.remove, { label: city }),
               rmCountry: () => commit(c, C.clearFam(st, 'country')), rmCountryL: fill(D.labels.remove, { label: country }) };
    });

    /* sort: price only within one currency */
    // without a currency the price options stay in the list, disabled, and say what they need; the note under the
    // toolbar appears when a link asks for a price sort that cannot apply
    const priceOk = C.priceSortable(st);
    const needCur = nCur > 1 && !priceOk;
    v.sortOpts = C.SORTS.map((id) => {
      const off = id.indexOf('price') === 0 && !priceOk;
      return { id: id, label: off && needCur ? fill(D.labels['sort.cur_first'], { label: D.sorts[id] }) : D.sorts[id], on: st.sort === id, off: off && id !== st.sort };
    });
    v.sortNote = needCur && st.sort.indexOf('price') === 0;
    v.sortDesc = v.sortNote ? 'cx-sort-note' : false;
    v.onSort = (e) => { const val = e && e.target ? e.target.value : 'rec'; commit(c, Object.assign(clone(st), { sort: C.SORTS.indexOf(val) !== -1 ? val : 'rec' })); };

    /* theme shortcuts: the theme filter itself, as links (they also work as plain links) */
    const th = facA.theme.filter((o) => present.get('theme:' + o.id) || o.on);
    v.hasThemes = th.length >= 2;
    v.themes = th.map((o) => {
      const next = C.toggle(st, 'theme', o.id);
      return { label: o.label, n: o.n, cls: 'cx-theme' + (o.on ? ' is-on' : '') + (o.n === 0 && !o.on ? ' is-zero' : ''), cur: o.on ? 'true' : false,
               aria: o.label + ', ' + plural('results', o.n), href: url(next), go: (e) => { e.preventDefault(); commit(c, next); } };
    });

    /* filter panel groups (pending state while the sheet is open) */
    const groups = [];
    C.FAMS.forEach((f) => {
      const opts = fac[f].filter((o) => present.get(f + ':' + o.id) || o.on);
      const sel = ed.f[f].length;
      // a family appears when it can change the results (one option every tour has does not), or when it holds a selection
      if (!opts.length && !(f === 'price' && nCur > 1)) return;
      if (f !== 'price' && opts.length === 1 && !sel && present.get(f + ':' + opts[0].id) === total) return;
      const g = { f: f, label: D.fams[f], pid: 'fg-' + f, nOn: sel ? String(sel) : '', hasOn: sel > 0,
                  clear: () => change(c, C.clearFam(ed, f)), clearAria: fill(D.labels.clear_family_aria, { label: D.fams[f] }) };
      g.opts = opts.map((o) => {
        const off = !o.on && o.n === 0;
        return { label: o.label, n: o.n, aria: o.label + ', ' + plural('results', o.n), onStr: o.on ? 'true' : 'false', off: off,
                 cls: 'fo' + (off ? ' is-zero' : ''), tog: () => { if (!off) change(c, C.toggle(ed, f, o.id)); } };
      });
      g.hasCur = f === 'price' && nCur > 1;
      g.cur = [];
      if (g.hasCur) {
        const any = C.clearFam(ed, 'currency');
        g.cur.push({ label: D.labels.cur_any, n: C.results(any).total, onStr: ed.cur ? 'false' : 'true', cls: 'fo fo-radio', tog: () => change(c, any) });
        fac.currency.forEach((o) => g.cur.push({ label: o.label, n: o.n, onStr: o.on ? 'true' : 'false', cls: 'fo fo-radio',
          tog: () => { if (!o.on) change(c, C.toggle(ed, 'currency', o.id)); } }));
      }
      g.curHint = g.hasCur && !C.scope(ed);
      groups.push(g);
    });
    groups.forEach((g, i) => {
      const open = own(s.open, g.f) ? s.open[g.f] : (i < 5 || g.hasOn);
      g.openStr = open ? 'true' : 'false'; g.shut = !open;
      g.tog = () => { const o = Object.assign({}, c.state.open); o[g.f] = !open; c.setState({ open: o }); };
    });
    v.groups = groups;
    v.pendActive = C.FAMS.some((f) => ed.f[f].length) || (!!ed.cur && nCur > 1);
    v.clearPanel = () => { const n = C.empty(); n.q = ed.q; n.sort = ed.sort; change(c, n); };

    /* the small-screen sheet */
    v.fpCls = s.fOpen ? 'fp cx-fp is-open' : 'fp cx-fp';
    v.fOpenStr = s.fOpen ? 'true' : 'false';
    v.fpRole = s.fOpen ? 'dialog' : false;
    v.fpModal = s.fOpen ? 'true' : false;
    v.bgInert = !!s.fOpen;
    v.openF = () => { lock(true); c.setState({ fOpen: true, pend: clone(c.state.st) }); focusLater('#fp-h'); };
    v.cancelF = () => { if (c.state.fOpen) closeSheet(c, false); };
    v.applyF = () => closeSheet(c, true);
    v.fpKey = (e) => { if (e.key === 'Escape' && c.state.fOpen) { e.preventDefault(); closeSheet(c, false); } };
    v.applyLabel = rEd.total === 0 ? D.labels['apply.none'] : plural('apply', rEd.total);
    v.applyOff = false;
    return v;
  }
  return { init: init, vals: vals, commit: commit };
})();
/* ---- end Tours page ---- */
