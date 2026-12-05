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
const TOUR_CTX = {"tours": {"harbour-lights": {"title": "Harbour Lights", "href": "/preview/fixtures/tours/harbour-lights/", "facts": "First 2 stops free · Narration in English and German"}, "long-shore-walk": {"title": "The Long Shore Walk", "href": "/preview/fixtures/tours/long-shore-walk/", "facts": "First 3 stops free · Narration in English, German, French and Italian"}, "merchants-and-mints": {"title": "Merchants and Mints", "href": "/preview/fixtures/tours/merchants-and-mints/", "facts": "First 2 stops free · Narration in English"}, "port-aster-after-dark": {"title": "Port Aster After Dark", "href": "/preview/fixtures/tours/port-aster-after-dark/", "facts": "Narration in English, French and Italian"}, "long-title-walk": {"title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster", "href": "/preview/fixtures/tours/long-title-walk/", "facts": "First 2 stops free · Narration in English"}, "elm-avenue": {"title": "Elm Avenue", "href": "/preview/fixtures/tours/elm-avenue/", "facts": "First stop free · Narration in German"}, "river-snow": {"title": "River Snow", "href": "/preview/fixtures/tours/river-snow/", "facts": "First 2 stops free · Narration in German and French"}, "vellen-music-halls": {"title": "Vellen Music Halls", "href": "/preview/fixtures/tours/vellen-music-halls/", "facts": "First 2 stops free · Narration in English and German"}, "old-town-vellen": {"title": "Old Town Vellen", "href": "/preview/fixtures/tours/old-town-vellen/", "facts": "First 2 stops free · Narration in English"}, "cormorant-coast": {"title": "Cormorant Coast", "href": "/preview/fixtures/tours/cormorant-coast/", "facts": "First 2 stops free · Narration in English and French"}, "aubrelle-markets": {"title": "Aubrelle Markets", "href": "/preview/fixtures/tours/aubrelle-markets/", "facts": "First 2 stops free · Narration in English"}, "kiyora-temple-steps": {"title": "Kiyora Temple Steps", "href": "/preview/fixtures/tours/kiyora-temple-steps/", "facts": "First 2 stops free · Narration in English"}, "kiyora-night-market": {"title": "Kiyora Night Market", "href": "/preview/fixtures/tours/kiyora-night-market/", "facts": "First 2 stops free · Narration in English"}, "kiyora-gardens": {"title": "Kiyora Gardens", "href": "/preview/fixtures/tours/kiyora-gardens/", "facts": "First 3 stops free · Narration in English"}}, "l": {"context": "You are getting the app for %title%.", "back": "Back to %title%"}};
class Component extends DCLogic {
  constructor(props) {
    super(props);
    HG_NAV.init(this);
    this.state = { menuOpen: false };
  }
  renderVals() {
    const s = this.state;
    const ua = (typeof navigator !== 'undefined' && navigator.userAgent) || '';
    const devIOS = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && typeof navigator !== 'undefined' && navigator.maxTouchPoints > 1);
    const devAndroid = !devIOS && /Android/i.test(ua);
    // Task 09: ?tour=<website slug> from a tour page; only a published tour with a page is named (anything else: nothing)
    let tc = null;
    try { const m = /[?&]tour=([a-z0-9-]{1,80})(?:&|$)/.exec((typeof location !== 'undefined' && location.search) || ''); tc = m && Object.prototype.hasOwnProperty.call(TOUR_CTX.tours, m[1]) ? TOUR_CTX.tours[m[1]] : null; } catch (e) { tc = null; }
    return {
      hasTour: !!tc, noTour: !tc, tourTitle: tc ? tc.title : '', tourFacts: tc ? tc.facts : '', tourCtx: tc ? TOUR_CTX.l.context.split('%title%').join(tc.title) : '', tourHref: tc ? tc.href : '#',
      tourBack: tc ? TOUR_CTX.l.back.split('%title%').join(tc.title) : '',
      devIOS: devIOS, devAndroid: devAndroid,
      iosCls: 'box ga-card' + (devIOS ? ' is-you' : ''),
      andCls: 'box ga-card' + (devAndroid ? ' is-you' : ''),
      qrCls: 'box ga-card ga-qrcard' + (devIOS || devAndroid ? ' is-phone' : ''),
      ...HG_NAV.vals(this),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
