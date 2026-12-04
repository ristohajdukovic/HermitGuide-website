import { DCLogic, mount } from '../dc.js';
const HG_INDEX = [{"badge": "IV", "title": "Imperial Vienna", "sub": "Tour · Vienna · 1 h 30 – 2 h 30 · €6.99", "href": "/preview/tours/imperial-vienna/", "keys": "imperial history habsburg hofburg opera tour walk"}, {"badge": "VIE", "title": "Vienna", "sub": "City · Austria · available now", "href": "/preview/cities/vienna/", "keys": "wien vienna austria city"}, {"badge": "PRG", "title": "Prague", "sub": "City · Czechia · coming soon", "href": "/preview/cities/#prague", "keys": "prague praha czech"}, {"badge": "BTS", "title": "Bratislava", "sub": "City · Slovakia · coming soon", "href": "/preview/cities/#bratislava", "keys": "bratislava slovakia"}, {"badge": "BUD", "title": "Budapest", "sub": "City · Hungary · coming soon", "href": "/preview/cities/#budapest", "keys": "budapest hungary"}, {"badge": "LJU", "title": "Ljubljana", "sub": "City · Slovenia · coming soon", "href": "/preview/cities/#ljubljana", "keys": "ljubljana slovenia"}, {"badge": "ZAG", "title": "Zagreb", "sub": "City · Croatia · coming soon", "href": "/preview/cities/#zagreb", "keys": "zagreb croatia"}, {"badge": "KRK", "title": "Kraków", "sub": "City · Poland · coming soon", "href": "/preview/cities/#krakow", "keys": "krakow kraków poland"}];
const HG_SEARCH = {
  labels: {"popular": "Popular right now", "one": "{n} result", "other": "{n} results"},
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
const TOUR_F = [{"name": "Imperial Vienna", "live": true, "ct": ["austria"], "ci": ["vienna"], "th": ["history"], "av": ["now"], "du": ["d2"], "pr": ["free", "u10"], "la": ["en", "de"]}, {"name": "Smells of Vienna", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["food"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Dark History of Vienna", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["history"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Coffee Houses of Vienna", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["food"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Gardens & Parks of Vienna", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["nature"], "av": ["soon"], "du": [], "pr": [], "la": []}, {"name": "Music of Vienna", "live": false, "ct": ["austria"], "ci": ["vienna"], "th": ["music"], "av": ["soon"], "du": [], "pr": [], "la": []}];
const F_GROUPS = {"ct": ["austria"], "ci": ["vienna"], "th": ["history", "food", "nature", "music"], "av": ["now", "soon"], "du": ["d2", "d3"], "pr": ["free", "u10"], "la": ["en", "de"]};
const F_KEYS = {"ct": {"austria": "ct_austria"}, "ci": {"vienna": "ci_vienna"}, "th": {"history": "th_history", "food": "th_food", "nature": "th_nature", "music": "th_music"}, "av": {"now": "av_now", "soon": "av_soon"}, "du": {"d2": "du_d2", "d3": "du_d3"}, "pr": {"free": "pr_free", "u10": "pr_u10"}, "la": {"en": "la_en", "de": "la_de"}};
const HG_NAV = {
  labels: {"menu": "Menu", "close": "Close"},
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
    const v = {
      ...HG_NAV.vals(this),
      ...HG_SEARCH.vals(this),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews,
      tourCount: shown === 1 ? '1 tour' : shown + ' tours', noTours: shown === 0,
      showLabel: shown === 0 ? 'No tours' : [nAvail ? nAvail + ' available now' : '', nSoon ? nSoon + ' coming soon' : ''].filter(Boolean).join(' · '),
      nAvail: nAvail, nSoon: nSoon, bothKinds: nAvail > 0 && nSoon > 0,
      availLabel: nAvail + ' available now', soonLabel: nSoon + ' coming soon', noneLabel: 'No tours',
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
