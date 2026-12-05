import { DCLogic, mount } from '../dc.js';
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
const TOUR_CTX = {"tours": {"harbour-lights": {"title": "Harbour Lights (DE)", "href": "/preview/fixtures/de/tours/harbour-lights/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch und Deutsch"}, "long-shore-walk": {"title": "Der lange Uferweg (DE)", "href": "/preview/fixtures/de/tours/long-shore-walk/", "facts": "Die ersten 3 Stationen kostenlos · Erzählt auf Englisch, Deutsch, Französisch und Italienisch"}, "merchants-and-mints": {"title": "Merchants and Mints (DE)", "href": "/preview/fixtures/de/tours/merchants-and-mints/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch"}, "port-aster-after-dark": {"title": "Port Aster After Dark (DE)", "href": "/preview/fixtures/de/tours/port-aster-after-dark/", "facts": "Erzählt auf Englisch, Französisch und Italienisch"}, "long-title-walk": {"title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "href": "/preview/fixtures/de/tours/long-title-walk/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch"}, "elm-avenue": {"title": "Elm Avenue (DE)", "href": "/preview/fixtures/de/tours/elm-avenue/", "facts": "Erste Station kostenlos · Erzählt auf Deutsch"}, "river-snow": {"title": "River Snow (DE)", "href": "/preview/fixtures/de/tours/river-snow/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Deutsch und Französisch"}, "vellen-music-halls": {"title": "Vellen Music Halls (DE)", "href": "/preview/fixtures/de/tours/vellen-music-halls/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch und Deutsch"}, "old-town-vellen": {"title": "Old Town Vellen (DE)", "href": "/preview/fixtures/de/tours/old-town-vellen/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch"}, "cormorant-coast": {"title": "Cormorant Coast (DE)", "href": "/preview/fixtures/de/tours/cormorant-coast/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch und Französisch"}, "aubrelle-markets": {"title": "Aubrelle Markets (DE)", "href": "/preview/fixtures/de/tours/aubrelle-markets/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch"}, "kiyora-temple-steps": {"title": "Kiyora Temple Steps (DE)", "href": "/preview/fixtures/de/tours/kiyora-temple-steps/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch"}, "kiyora-night-market": {"title": "Kiyora Night Market (DE)", "href": "/preview/fixtures/de/tours/kiyora-night-market/", "facts": "Die ersten 2 Stationen kostenlos · Erzählt auf Englisch"}, "kiyora-gardens": {"title": "Kiyora Gardens (DE)", "href": "/preview/fixtures/de/tours/kiyora-gardens/", "facts": "Die ersten 3 Stationen kostenlos · Erzählt auf Englisch"}}, "l": {"context": "Du holst dir die App für %title%.", "back": "Zurück zu %title%"}};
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
