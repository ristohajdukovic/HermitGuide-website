import { DCLogic, mount } from '../dc.js';
const HG_RT = {
  lang: "en", speech: "en-GB",
  rule: (n) => n === 1 ? 'one' : 'other',
  m: {"demo.fail": "Your browser cannot read the demo aloud. How it works shows what the app does.", "demo.fail_how": "Your browser cannot read the demo aloud. The steps on this page show what the app does.", "demo.idle": "Press play to hear stop 1.", "demo.pause": "Pause the story", "demo.position": "Sentence {i} of {n}", "demo.resume": "Continue from the start of sentence {i}", "demo.status.ended": "Demo finished.", "demo.status.novoice": "Your browser cannot read the demo aloud.", "demo.status.paused": "Demo paused. Play continues from the start of this sentence.", "demo.status.playing": "Playing the demo."},
  num(n) { return String(Math.trunc(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ","); },
  plural(n) { return this.rule(Math.abs(Math.trunc(Number(n) || 0))); },
  pick(forms, n) { if (typeof forms === 'string') return forms; if (Number(n) === 0 && 'zero' in forms) return forms.zero; const c = this.plural(n); if (c in forms) return forms[c]; console.error('[HG_RT] plural form ' + c + ' missing'); return forms.other || Object.values(forms)[0]; },
  t(k, v) { const s = this.m[k]; if (s == null) { console.error('[HG_RT] missing text ' + k); return ''; } return String(typeof s === 'object' ? this.pick(s, v && v.n) : s).replace(/\{(\w+)\}/g, (m, x) => (v && x in v ? String(v[x]) : m)); }
};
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
const HG_ST = {
  labels: {"all": "39 stories", "port-aster": "13 stories from Port Aster", "elmbridge": "5 stories from Elmbridge", "saint-aubrelle": "5 stories from Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "vellenstadt": "5 stories from Vellenstadt", "kiyora": "6 stories from Kiyora", "oldmere": "5 stories from Oldmere"},
  keys: ["all", "port-aster", "elmbridge", "saint-aubrelle", "vellenstadt", "kiyora", "oldmere"],
  vals(c) {
    if (typeof document !== 'undefined') document.documentElement.classList.add('st-js');
    const f = c.state.stF || 'all';
    const v = { stF: f, stCountLabel: HG_ST.labels[f] || '',
};
    for (const k of HG_ST.keys) { const id = k.replace(/-/g, '_'); v['stOn_' + id] = f === k ? 'true' : 'false'; v['stPick_' + id] = () => c.setState({ stF: k }); }
    return v;
  },
};
class Component extends DCLogic {
  constructor(props) {
    super(props);
    HG_NAV.init(this);
    this.state = { menuOpen: false, stF: 'all' };
  }
  renderVals() {
    const s = this.state;
    return {
      ...HG_NAV.vals(this),
      ...HG_ST.vals(this),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
