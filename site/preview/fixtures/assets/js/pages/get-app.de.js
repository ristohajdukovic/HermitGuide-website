import { DCLogic, mount } from '../dc.js';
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
const TOUR_CTX = {"tours": {"harbour-lights": {"title": "Harbour Lights (DE)", "href": "/preview/fixtures/de/tours/harbour-lights/"}, "long-shore-walk": {"title": "Der lange Uferweg (DE)", "href": "/preview/fixtures/de/tours/long-shore-walk/"}, "merchants-and-mints": {"title": "Merchants and Mints (DE)", "href": "/preview/fixtures/de/tours/merchants-and-mints/"}, "port-aster-after-dark": {"title": "Port Aster After Dark (DE)", "href": "/preview/fixtures/de/tours/port-aster-after-dark/"}, "long-title-walk": {"title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "href": "/preview/fixtures/de/tours/long-title-walk/"}, "elm-avenue": {"title": "Elm Avenue (DE)", "href": "/preview/fixtures/de/tours/elm-avenue/"}, "river-snow": {"title": "River Snow (DE)", "href": "/preview/fixtures/de/tours/river-snow/"}, "vellen-music-halls": {"title": "Vellen Music Halls (DE)", "href": "/preview/fixtures/de/tours/vellen-music-halls/"}, "old-town-vellen": {"title": "Old Town Vellen (DE)", "href": "/preview/fixtures/de/tours/old-town-vellen/"}, "cormorant-coast": {"title": "Cormorant Coast (DE)", "href": "/preview/fixtures/de/tours/cormorant-coast/"}, "aubrelle-markets": {"title": "Aubrelle Markets (DE)", "href": "/preview/fixtures/de/tours/aubrelle-markets/"}, "kiyora-temple-steps": {"title": "Kiyora Temple Steps (DE)", "href": "/preview/fixtures/de/tours/kiyora-temple-steps/"}, "kiyora-night-market": {"title": "Kiyora Night Market (DE)", "href": "/preview/fixtures/de/tours/kiyora-night-market/"}, "kiyora-gardens": {"title": "Kiyora Gardens (DE)", "href": "/preview/fixtures/de/tours/kiyora-gardens/"}}, "l": {"context": "Du holst dir die App für %title%.", "back": "Zurück zu %title%"}};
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
      hasTour: !!tc, tourCtx: tc ? TOUR_CTX.l.context.split('%title%').join(tc.title) : '', tourHref: tc ? tc.href : '#',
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
