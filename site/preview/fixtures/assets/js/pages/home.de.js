import { DCLogic, mount } from '../dc.js';
/* ---- Hermit Walk component (components/hermit-walk/hermit-walk.js) ---- */
/* Hermit Walk — scroll-linked story walk along an illustrated street. Self-contained, no dependencies.
 *
 * Markup (works without JS: a still illustration plus the steps as plain content):
 *   <section data-hermit-walk>
 *     <div class="walk-stage">
 *       <div class="walk-art"><img src="/preview/fixtures/assets/img/hermit-walk.svg" alt="…" width="3400" height="600"></div>
 *       <div class="walk-prog" aria-hidden="true">…</div>          (optional: route-style progress, decorative)
 *     </div>
 *     <ol class="walk-steps"><li class="walk-step">…</li> ×4</ol>
 *     <span class="walk-l" data-k="short" hidden>Short</span>      (optional: translated labels for texts inside the art)
 *   </section>
 *
 * With JS the image is replaced (inside a shadow root, so page re-renders never touch it) by the same SVG, inline and
 * animated: the Hermit (and a companion) follows #hw-route as the steps pass the reading line. Step n runs from
 * checkpoint n to checkpoint n+1 (the art's .hw-cp markers), the last step to the route's end.
 *
 * Task 06:
 * - Native scrolling only: nothing listens to wheel/touch, nothing calls scrollTo, no scroll snapping.
 * - No layout reads while scrolling: positions are measured on load, on resize and when the page or section changes
 *   size (ResizeObserver); each frame only reads scrollY.
 * - Frames run only while something moves; a settled scene costs nothing. Out of view: no frames, no scroll work.
 * - Reduced motion: no walk cycle, no camera glide; each step shows its moment as a still (.hw-cp[data-still]).
 */
(function (root) {
  'use strict';
  if (typeof document === 'undefined') return;

  var STRIDE = 30;               // art px per full walk cycle (two steps)
  var cache = {};                // svg text by url

  var SHADOW_CSS = [
    ':host{display:block;position:relative;width:100%;height:100%;overflow:hidden;contain:layout paint}',
    'svg{display:block;position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}',
    // outline rules repeated here: some hosts strip <style> from uploaded SVG files
    '.l{stroke:#1B2440;stroke-opacity:.62;stroke-width:1px;stroke-linejoin:round}',
    '.hw-cp ellipse{transition:fill .3s}.hw-cp text{transition:fill .3s}',
    '.hw-cp.is-done ellipse{fill:#C13F29}.hw-cp.is-done text{fill:#FBF6EC}',
    'text[data-label]{font-family:"Courier Prime","Courier New",monospace}',
    // the page's one-font version reaches into the art too
    '.one-font text{font-family:"Plus Jakarta Sans",ui-sans-serif,system-ui,sans-serif!important}',
    '.hw-poi .hw-pop{opacity:0;transform:translateY(8px) scale(.9);transform-box:fill-box;transform-origin:50% 100%;transition:opacity .3s ease,transform .4s cubic-bezier(.2,1.3,.4,1)}',
    '.hw-poi.is-near .hw-pop{opacity:1;transform:none}',
    '.hw-poi.is-past .hw-pop{opacity:0;transform:none}',
    // the planned line stays faint as the road not taken
    '.hw-poi-planned .hw-pop{transform:none;transition:opacity .5s ease}',
    '.hw-poi-planned.is-past .hw-pop{opacity:.35}',
    // headphone waves: still while standing, a gentle pulse only while walking
    '.hw-waves path{opacity:0}',
    '.is-listening .hw-waves path{opacity:.8}',
    '.is-walking .is-listening .hw-waves path{animation:hw-wave 1.6s ease-out infinite}',
    '.is-walking .is-listening .hw-waves .w2{animation-delay:.25s}.is-walking .is-listening .hw-waves .w3{animation-delay:.5s}',
    '@keyframes hw-wave{0%{opacity:0}25%{opacity:.95}100%{opacity:0}}',
    '.hw-cup{transition:opacity .3s}',
    '@media (prefers-reduced-motion:reduce){.is-walking .is-listening .hw-waves path{animation:none}.hw-poi .hw-pop,.hw-cp ellipse,.hw-cp text,.hw-cup{transition:none}}'
  ].join('\n');

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function ease(t) { return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function rot(a, x, y) { return 'rotate(' + a.toFixed(2) + ' ' + x + ' ' + y + ')'; }
  function setAttr(el, name, val) { if (el && el.getAttribute(name) !== val) el.setAttribute(name, val); }
  function toggle(el, cls, on) { if (el && el.classList.contains(cls) !== on) el.classList.toggle(cls, on); }
  function docTop(el) { var r = el.getBoundingClientRect(); return r.top + (window.pageYOffset || 0); }

  /* one walking figure: the Hermit or the companion. Same skeleton, joints rotated by attribute. */
  function Actor(g, scale) {
    var q = function (s) { return g.querySelectorAll(s); };
    var legs = q('.hw-leg'), arms = q('.hw-arm');
    this.g = g; this.scale = scale;
    this.body = g.querySelector('.hw-h-body');
    this.legB = legs[0]; this.legF = legs[1];
    this.shinB = this.legB.querySelector('.hw-shin'); this.shinF = this.legF.querySelector('.hw-shin');
    this.armB = arms[0]; this.armF = arms[1];
    this.foreB = this.armB.querySelector('.hw-fore'); this.foreF = this.armF.querySelector('.hw-fore');
    this.head = g.querySelector('.hw-head'); this.phones = g.querySelector('.hw-phones'); this.cup = g.querySelector('.hw-cup');
    this.pos = 0; this.phase = 0; this.amp = 0; this.face = 1; this.faceShown = 1; this.slot = -1; this.y = 0;
    g.removeAttribute('transform');
  }

  /* pose: a = walk amplitude, p = gestures {up, point, back, wave, put, phones, cup, t}; k = perspective scale */
  Actor.prototype.draw = function (pt, p, a, k) {
    var s = Math.sin(this.phase);
    var fs = Math.abs(this.faceShown) < 0.12 ? 0.12 * (this.faceShown < 0 ? -1 : 1) : this.faceShown;
    var bob = -Math.abs(Math.cos(this.phase)) * 1.4 * a + 0.7 * a;
    var sc = this.scale * (k || 1);
    setAttr(this.g, 'transform', 'translate(' + pt.x.toFixed(1) + ' ' + pt.y.toFixed(1) + ') scale(' + (sc * fs).toFixed(3) + ' ' + sc.toFixed(3) + ')');
    setAttr(this.body, 'transform', 'translate(0 ' + bob.toFixed(2) + ') ' + rot(4 * a, 0, 0));
    var kneeF = (s < 0 ? 34 * -s : 6 * s) * a, kneeB = (s > 0 ? 34 * s : 6 * -s) * a;
    setAttr(this.legF, 'transform', rot(-26 * s * a, 0, -26));
    setAttr(this.legB, 'transform', rot(26 * s * a, 0, -26));
    setAttr(this.shinF, 'transform', rot(kneeF, 0, -13.6));
    setAttr(this.shinB, 'transform', rot(kneeB, 0, -13.6));
    var shF = 24 * s * a, shB = -22 * s * a, elF = -14 * a - 6, elB = -10 * a - 4;
    var reach = Math.max(p.point || 0, p.put || 0);
    if (reach > 0) { shF = lerp(shF, (p.put || 0) > (p.point || 0) ? -160 : -112, reach); elF = lerp(elF, (p.put || 0) > (p.point || 0) ? -40 : -12, reach); }
    if (p.wave > 0) { shF = lerp(shF, -150 + 14 * Math.sin(p.t * 9), p.wave); elF = lerp(elF, -20, p.wave); }
    setAttr(this.armF, 'transform', rot(shF, 0, -45));
    setAttr(this.armB, 'transform', rot(shB, 0, -45));
    setAttr(this.foreF, 'transform', rot(elF, 0, -35.5));
    setAttr(this.foreB, 'transform', rot(elB, 0, -35.5));
    var tilt = -13 * (p.up || 0);
    var headT = rot(tilt, 0, -48.5);
    if ((p.back || 0) > 0.5) headT = 'translate(1.6 0) scale(-1 1) ' + headT;
    setAttr(this.head, 'transform', headT);
    if (this.phones && p.phones !== undefined) {
      var ph = 1 - p.phones;
      setAttr(this.phones, 'transform', 'translate(' + (-1.2 * ph).toFixed(2) + ' ' + (11.5 * ph).toFixed(2) + ') ' + rot(-18 * ph, 1, -58));
    }
    if (this.cup) setAttr(this.cup, 'opacity', (p.cup || 0) > 0.5 && a < 0.2 ? '1' : '0');
    toggle(this.g, 'is-listening', p.phones === undefined || p.phones > 0.95);
  };

  /* advance along the route; returns the ground point */
  Actor.prototype.walk = function (w, target, dt, reduce, rate) {
    var prev = this.pos;
    if (reduce) this.pos = target;
    else {
      this.pos += (target - this.pos) * Math.min(1, dt * rate);
      if (Math.abs(target - this.pos) < 0.0004) this.pos = target;
    }
    var dPos = this.pos - prev, dist = dPos * w.len;
    var moving = !reduce && Math.abs(dist) > 0.05;
    this.phase += Math.abs(dist) / STRIDE * Math.PI * 2;
    this.amp = reduce ? 0 : lerp(this.amp, moving ? 1 : 0, Math.min(1, dt * (moving ? 8 : 6)));
    if (this.amp < 0.002) this.amp = 0;
    var L = this.pos * w.len;
    var pt = w.route.getPointAtLength(L);
    var a = w.route.getPointAtLength(Math.min(w.len, L + 2)), b = w.route.getPointAtLength(Math.max(0, L - 2));
    var dx = a.x - b.x;
    if (moving && Math.abs(dx) > 0.2) this.face = (dx * (dPos > 0 ? 1 : -1)) > 0 ? 1 : -1;
    this.moving = moving;
    return pt;
  };

  Actor.prototype.turn = function (dt, reduce) {
    this.faceShown = reduce ? this.face : lerp(this.faceShown, this.face, Math.min(1, dt * 12));
    if (Math.abs(this.faceShown - this.face) < 0.002) this.faceShown = this.face;
  };

  function HermitWalk(section) {
    this.section = section;
    this.host = section.querySelector('.walk-art');
    this.stageEl = this.host && this.host.parentNode;
    this.prog = section.querySelector('.walk-prog');
    this.progCps = this.prog ? Array.prototype.slice.call(this.prog.querySelectorAll('.walk-prog-c')) : [];
    this.steps = Array.prototype.slice.call(section.querySelectorAll('.walk-step'));
    this.mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
    this.target = 0; this.prep = 0; this.prepShown = 0; this.activeStep = -1;
    this.cam = null; this.clock = 0;
    this.visible = false; this.raf = 0; this.last = 0; this.ready = false;
    this.gest = { up: 0, point: 0, back: 0, put: 0, phones: 0, cup: 0 };
    var self = this;
    this.tick = function (t) { self.frame(t); };
    this.onScroll = function () { if (self.visible) self.wake(); };
    this.build();
  }

  HermitWalk.prototype.build = function () {
    var self = this, img = this.host && this.host.querySelector('img');
    if (!img) return;
    var url = img.getAttribute('src');
    this.host.__hw = this;
    var go = function (txt) {
      if (!self.host.isConnected || self.host.__hw !== self) return;
      var doc = new DOMParser().parseFromString(txt, 'image/svg+xml');
      var svg = doc.documentElement;
      if (!svg || svg.nodeName.toLowerCase() !== 'svg') return;
      var sr = self.host.shadowRoot || self.host.attachShadow({ mode: 'open' });
      sr.innerHTML = '';
      var st = document.createElement('style'); st.textContent = SHADOW_CSS; sr.appendChild(st);
      svg = document.importNode(svg, true);
      var t = svg.querySelector('title'); if (t) t.remove();
      svg.removeAttribute('aria-labelledby');
      svg.setAttribute('aria-label', img.getAttribute('alt') || '');
      sr.appendChild(svg);
      self.wire(svg);
    };
    if (cache[url]) return go(cache[url]);
    fetch(url).then(function (r) { return r.ok ? r.text() : Promise.reject(r.status); })
      .then(function (txt) { cache[url] = txt; go(txt); })
      .catch(function () { /* keep the still image */ });
  };

  HermitWalk.prototype.wire = function (svg) {
    var q = function (s) { return svg.querySelector(s); };
    this.svg = svg;
    this.W = +svg.getAttribute('data-w'); this.H = +svg.getAttribute('data-h');
    this.ground = +svg.getAttribute('data-ground') || 0; this.persp = +svg.getAttribute('data-persp') || 0;
    this.route = q('#hw-route');
    this.len = this.route.getTotalLength();
    this.progLine = q('.hw-progress');
    this.progLine.style.strokeDasharray = this.len + ' ' + (this.len + 10);
    this.objects = q('.hw-objects');
    this.hermit = new Actor(q('.hw-hermit'), 1.22);   // Task 06.1: walkers ~9% larger
    var cg = q('.hw-companion');
    this.mate = cg ? new Actor(cg, 1.16) : null;
    this.joinAt = cg ? +cg.getAttribute('data-join') || 0 : 0;
    if (this.mate) { this.mate.pos = this.joinAt; this.mate.face = -1; this.mate.faceShown = -1; }
    this.actors = this.mate ? [this.hermit, this.mate] : [this.hermit];
    this.cps = Array.prototype.slice.call(svg.querySelectorAll('.hw-cp')).sort(function (a, b) { return +a.getAttribute('data-at') - +b.getAttribute('data-at'); });
    var n = this.steps.length;
    this.stages = this.cps.map(function (c) { return +c.getAttribute('data-at'); });
    this.stills = this.cps.map(function (c) { return c.hasAttribute('data-still') ? +c.getAttribute('data-still') : +c.getAttribute('data-at'); });
    this.holds = this.cps.map(function (c) { return +c.getAttribute('data-hold') || 0; });
    while (this.stages.length < n) { this.stages.push(this.stages.length / n); this.stills.push(this.stages[this.stages.length - 1]); this.holds.push(0); }
    this.stages = this.stages.slice(0, n).concat([1]);
    this.pois = Array.prototype.slice.call(svg.querySelectorAll('.hw-poi')).map(function (el) {
      return { el: el, at: +el.getAttribute('data-at'), span: +el.getAttribute('data-span'), act: (el.getAttribute('data-act') || '').split(' '),
               x: el.hasAttribute('data-x') ? +el.getAttribute('data-x') : null };
    });
    // texts inside the art, in the page's language
    var labels = this.section.querySelectorAll('.walk-l[data-k]');
    for (var i = 0; i < labels.length; i++) {
      var tx = svg.querySelectorAll('[data-label="' + labels[i].getAttribute('data-k') + '"]');
      for (var j = 0; j < tx.length; j++) tx[j].textContent = labels[i].textContent.trim().toUpperCase();
    }
    // depth list of everything the walkers can stand behind or in front of
    var movers = this.actors.map(function (a) { return a.g; });
    this.depthKids = Array.prototype.slice.call(this.objects.children).filter(function (nd) { return movers.indexOf(nd) < 0; });
    this.depths = this.depthKids.map(function (nd) { return +nd.getAttribute('data-d') || 0; });
    this.ready = true;
    document.documentElement.classList.add('walk-js');
    this.measure();
    this.target = this.readScroll();
    this.hermit.pos = this.target;
    if (this.mate) this.mate.pos = this.mateTarget(this.target);
    this.prepShown = this.prep;
    this.observe();
    this.wake();
  };

  HermitWalk.prototype.observe = function () {
    var self = this;
    if ('IntersectionObserver' in window) {
      this.io = new IntersectionObserver(function (es) {
        self.visible = es[es.length - 1].isIntersecting;
        if (self.visible) { self.measure(); self.wake(); }
      }, { rootMargin: '120px 0px' });
      this.io.observe(this.section);
    } else { this.visible = true; }
    window.addEventListener('scroll', this.onScroll, { passive: true });
    this.onResize = function () { self.measure(); self.wake(); };
    window.addEventListener('resize', this.onResize, { passive: true });
    if ('ResizeObserver' in window) {   // content above or inside the section changed size: positions moved
      var pending = 0;
      this.ro = new ResizeObserver(function () { if (pending) return; pending = requestAnimationFrame(function () { pending = 0; self.measure(); self.wake(); }); });
      this.ro.observe(this.section); this.ro.observe(document.documentElement);
    }
    // the page runtime re-renders the section from its template (state classes go): put them back, once per frame
    if ('MutationObserver' in window) {
      var again = 0;
      this.mo = new MutationObserver(function () {
        if (again) return;
        again = requestAnimationFrame(function () { again = 0; self._pf = null; self.story(); });
      });
      this.steps.concat(this.prog ? [this.prog] : []).concat(this.progCps).forEach(function (el) { self.mo.observe(el, { attributes: true, attributeFilter: ['class', 'style', 'aria-current'] }); });
    }
    // reduced motion can change while the page is open
    this.onMotion = function () { self.cam = null; self.measure(); self.wake(); };
    if (this.mq.addEventListener) this.mq.addEventListener('change', this.onMotion);
    else if (this.mq.addListener) this.mq.addListener(this.onMotion);
  };

  /* layout is read here only: on load, resize, size changes and when the section comes into view */
  HermitWalk.prototype.measure = function () {
    var r = this.host.getBoundingClientRect();
    this.cw = Math.max(1, r.width); this.ch = Math.max(1, r.height);
    // the street fills the stage height on large stages, less the empty sky the art allows to crop (data-sky);
    // small stages zoom in so the walkers stay the subject (Task 06.1)
    var fill = this.ch / (this.H - (+this.svg.getAttribute('data-sky') || 0));
    var min = this.cw < 600 ? 0.76 : 0.9;
    this.zoom = Math.max(fill, min);
    this.vw = this.cw / this.zoom; this.vh = this.ch / this.zoom;
    if (this.svg) {
      this.svg.setAttribute('viewBox', '0 0 ' + this.W + ' ' + this.H);
      this.svg.setAttribute('preserveAspectRatio', 'none');
      this.svg.style.width = (this.W * this.zoom).toFixed(1) + 'px';
      this.svg.style.height = (this.H * this.zoom).toFixed(1) + 'px';
    }
    var cs = getComputedStyle(this.stageEl);
    var y0 = window.pageYOffset || 0;
    this.m = {
      sticky: cs.position === 'sticky',
      phone: cs.position === 'sticky' && r.width > (window.innerWidth * 0.8),   // art pinned above the steps
      stickyTop: parseFloat(cs.top) || 0,
      stageH: this.stageEl.offsetHeight,
      stageTop: this.stageEl.getBoundingClientRect().top + y0,
      // where the stage rests in the flow: the top of its grid (sticky elements report their stuck position instead)
      flowTop: this.stageEl.parentNode.getBoundingClientRect().top + y0,
      gridBottom: this.stageEl.parentNode.getBoundingClientRect().bottom + y0,
      steps: this.steps.map(function (s) { var b = s.getBoundingClientRect(); return { top: b.top + y0, h: b.height }; }),
      listBottom: this.steps.length ? this.steps[0].parentNode.getBoundingClientRect().bottom + y0 : 0
    };
    this.camKey = '';
  };

  /* scroll -> route progress from cached positions and scrollY only. Knots: each step (checkpoints 01..04), then the end. */
  HermitWalk.prototype.readScroll = function () {
    var m = this.m, vh = window.innerHeight || 800, y = window.pageYOffset || 0;
    if (!m || !m.steps.length) return 0;
    // the stage's bottom edge on screen (pinned or not)
    var top = m.sticky ? Math.min(Math.max(m.flowTop - y, m.stickyTop), m.gridBottom - m.stageH - y) : m.stageTop - y;
    var stageBottom = top + m.stageH;
    // phones: the middle of the room under the art, never below the bottom of the window (before the art is pinned)
    var line = m.phone ? Math.min(stageBottom + (vh - stageBottom) * 0.5, vh * 0.85) : vh * 0.5;
    // desktop: a scene starts when its step reaches the middle; phones: as the step comes into view under the art
    var knots = m.steps.map(function (s) { return (m.phone ? s.top + s.h * 0.15 : s.top + s.h * 0.35) - y; });
    var pinBottom = m.stickyTop + m.stageH;
    var listBottom = m.listBottom - y;
    var end = listBottom - (m.phone ? Math.max(0, pinBottom - line) : 0) - 24;
    // Task 06.1: the last scene completes while its text is still in the reading room (then holds), never after
    end = Math.min(end, knots[knots.length - 1] + (m.phone ? Math.max(130, vh * 0.17) : vh * (vh < 560 ? 0.22 : 0.38)));
    knots.push(Math.max(knots[knots.length - 1] + 40, end));
    this.prep = clamp((line - (knots[0] - vh * 0.35)) / (vh * 0.35), 0, 1);
    var k = -1;
    for (var i = 0; i < knots.length; i++) if (line >= knots[i]) k = i;
    var n = this.steps.length;
    // desktop highlights the first step a little early; phones wait until its heading is in the reading room
    this.activeStep = k < 0 ? (!m.phone && this.prep > 0.3 ? 0 : -1) : Math.min(k, n - 1);
    this.stepT = 0;
    if (k < 0) return 0;
    if (k >= knots.length - 1) { this.stepT = 1; return this.mq.matches ? this.stills[n - 1] : 1; }
    var t = clamp((line - knots[k]) / Math.max(1, knots[k + 1] - knots[k]), 0, 1);
    this.stepT = t;
    if (this.mq.matches) return this.stills[k];       // reduced motion: each step shows its moment, still
    var h = this.holds[k] || 0;                        // a stop: stand at the checkpoint for the first part of the step
    t = h > 0 ? (t < h ? 0 : (t - h) / (1 - h)) : t;
    return lerp(this.stages[k], this.stages[k + 1], t);
  };

  /* the companion waits at her spot until the Hermit reaches her, then walks a little behind him */
  HermitWalk.prototype.mateTarget = function (p) {
    var lag = 34 / this.len;
    return p < this.joinAt ? this.joinAt : Math.max(this.joinAt, p - lag);
  };

  HermitWalk.prototype.stop = function () {
    if (this.io) this.io.disconnect();
    if (this.ro) this.ro.disconnect();
    if (this.mo) this.mo.disconnect();
    if (this.raf) cancelAnimationFrame(this.raf);
    this.raf = 0;
    window.removeEventListener('scroll', this.onScroll);
    window.removeEventListener('resize', this.onResize);
    if (this.mq.removeEventListener) this.mq.removeEventListener('change', this.onMotion);
    else if (this.mq.removeListener) this.mq.removeListener(this.onMotion);
    var i = live.indexOf(this); if (i >= 0) live.splice(i, 1);
  };

  HermitWalk.prototype.wake = function () {
    if (!this.ready || this.raf) return;
    this.last = 0;
    this.raf = requestAnimationFrame(this.tick);
  };

  HermitWalk.prototype.frame = function (now) {
    this.raf = 0;
    if (this.host.__hw !== this) return this.stop();
    if (!this.host.isConnected) return HermitWalk.remount(this);
    if (!this.host.shadowRoot || !this.host.shadowRoot.contains(this.svg)) { this.ready = false; return this.build(); }
    var dt = this.last ? Math.min(0.05, (now - this.last) / 1000) : 0.016;
    this.last = now; this.clock += dt;
    var reduce = this.mq.matches;
    toggle(this.svg, 'one-font', !!this.host.closest('.one-font'));
    this.target = this.readScroll();
    this.prepShown = reduce ? this.prep : lerp(this.prepShown, this.prep, Math.min(1, dt * 6));
    if (Math.abs(this.prepShown - this.prep) < 0.002) this.prepShown = this.prep;

    var H = this.hermit, M = this.mate;
    var pt = H.walk(this, this.target, dt, reduce, 5.5);
    if (H.pos === 0 && !H.moving) H.face = 1;
    H.turn(dt, reduce);
    var mp = null;
    if (M) {
      var waiting = H.pos < this.joinAt - 0.002;
      mp = M.walk(this, this.mateTarget(H.pos), dt, reduce, 6.5);
      if (waiting && !M.moving) M.face = pt.x >= mp.x ? 1 : -1;   // turn to face the Hermit while waiting
      M.turn(dt, reduce);
      if (!waiting) mp = { x: mp.x, y: mp.y + 6 };                // beside him, half a step towards the viewer
      this.mateWaiting = waiting;
    }

    this.gestures(dt, reduce);
    var g = this.gest;
    H.draw(pt, { up: g.up, point: g.point, back: g.back, put: g.put, phones: g.phones, cup: g.cup }, H.amp, this.k(pt.y));
    if (M) {
      // she waves while he walks up to her; nothing moves once the visitor stops scrolling
      var wave = this.mateWaiting && !reduce ? clamp(1 - (this.joinAt - H.pos) / 0.08, 0, 1) * H.amp : 0;
      M.draw(mp, { up: g.up, wave: wave, t: this.clock }, M.amp, this.k(mp.y));
      M.y = mp.y;
    }
    H.y = pt.y;
    toggle(this.svg, 'is-walking', !reduce && (H.amp > 0.05 || (M && M.amp > 0.05)));
    this.depth();
    this.story();
    this.camera(pt, dt, reduce);

    var settled = H.pos === this.target && H.amp === 0 && H.faceShown === H.face && this.camSettled && this.prepShown === this.prep && this.gestSettled &&
      (!M || (M.amp === 0 && M.faceShown === M.face && M.pos === this.mateTarget(H.pos)));
    if (!settled && this.visible && !document.hidden) this.raf = requestAnimationFrame(this.tick);
  };

  /* perspective: walkers further up the picture (the park path) are a little smaller */
  HermitWalk.prototype.k = function (y) { return this.persp ? 1 - (this.ground - y) * this.persp : 1; };

  HermitWalk.prototype.gestures = function (dt, reduce) {
    var near = { up: 0, point: 0, back: 0, cup: 0 };
    var p = this.hermit.pos;
    this.pois.forEach(function (o) {
      var d = Math.abs(p - o.at), w = clamp(1 - d / o.span, 0, 1);
      if (w <= 0) return;
      w = ease(w);
      o.act.forEach(function (a) {
        if (a === 'look-up') near.up = Math.max(near.up, w);
        if (a === 'point') near.point = Math.max(near.point, w);
        if (a === 'look-back') near.back = Math.max(near.back, w);
        if (a === 'cup') near.cup = Math.max(near.cup, w > 0.6 ? 1 : 0);
      });
    });
    var k = reduce ? 1 : Math.min(1, dt * 7), g = this.gest;
    var before = g.up + g.point + g.back;
    g.up = lerp(g.up, near.up, k); g.point = lerp(g.point, near.point, k);
    g.back = reduce ? near.back : lerp(g.back, near.back, Math.min(1, dt * 10));
    ['up', 'point', 'back'].forEach(function (x) { if (Math.abs(g[x] - near[x]) < 0.002) g[x] = near[x]; });
    g.cup = near.cup;
    var put = this.prepShown;      // 0 = headphones round the neck, 1 = on the ears
    g.put = (put > 0.02 && put < 0.98) ? Math.sin(Math.PI * put) : 0;
    g.phones = put;
    this.gestSettled = g.up === near.up && g.point === near.point && g.back === near.back;
    return before;
  };

  /* painter's order: each walker sits between the objects whose ground line is behind / in front of its feet */
  HermitWalk.prototype.depth = function () {
    var d = this.depths, kids = this.depthKids, objects = this.objects;
    var order = this.actors.slice().sort(function (a, b) { return a.y - b.y; });   // back to front
    var key = order.map(function (a) {
      var lo = 0, hi = d.length;
      while (lo < hi) { var m = (lo + hi) >> 1; if (d[m] <= a.y) lo = m + 1; else hi = m; }
      a.slot = lo;
      return lo + (a === this.hermit ? 'h' : 'm');
    }, this).join(',');
    if (key === this.depthKey) return;
    this.depthKey = key;
    order.forEach(function (a) { objects.insertBefore(a.g, kids[a.slot] || null); });
  };

  HermitWalk.prototype.story = function () {
    var p = this.hermit.pos, n = this.steps.length;
    this.setProgress(p);
    var prep = this.prepShown;
    for (var i = 0; i < this.cps.length; i++) toggle(this.cps[i], 'is-done', p >= +this.cps[i].getAttribute('data-at') - 0.001 && prep > 0.5);
    this.pois.forEach(function (o) {
      toggle(o.el, 'is-near', Math.abs(p - o.at) < o.span);
      toggle(o.el, 'is-past', p >= o.at + o.span);
    });
    for (var j = 0; j < n; j++) {
      toggle(this.steps[j], 'is-active', j === this.activeStep);
      toggle(this.steps[j], 'is-done', j < this.activeStep);
      if (j === this.activeStep) setAttr(this.steps[j], 'aria-current', 'step');
      else if (this.steps[j].hasAttribute('aria-current')) this.steps[j].removeAttribute('aria-current');
    }
    // route-style progress under the art: where the Hermit is between the four stops and the end
    if (this.prog) {
      var idx = 0;
      for (var s = 0; s < n; s++) if (p >= this.stages[s] - 0.0005) idx = s + clamp((p - this.stages[s]) / Math.max(1e-6, this.stages[s + 1] - this.stages[s]), 0, 1);
      var f = (prep > 0.3 ? idx / n : 0).toFixed(3);
      // nothing is written while the line is empty and unset (keeps prerendered HTML free of runtime state)
      if (this._pf !== f && !(f === '0.000' && !this.prog.style.getPropertyValue('--p'))) { this._pf = f; this.prog.style.setProperty('--p', f); }
      for (var c = 0; c < this.progCps.length; c++) {
        toggle(this.progCps[c], 'is-on', c === this.activeStep);
        toggle(this.progCps[c], 'is-done', c < this.activeStep);
      }
    }
  };

  HermitWalk.prototype.setProgress = function (p) {
    var off = (this.len * (1 - p)).toFixed(1);
    if (this._off !== off) { this._off = off; this.progLine.style.strokeDashoffset = off; }
  };

  HermitWalk.prototype.camera = function (pt, dt, reduce) {
    var vw = this.vw, vh = this.vh, W = this.W, H = this.H;
    // look a little ahead in the walking direction; keep the street level in view on small stages
    var tx = pt.x + vw * 0.06 * this.hermit.face, ty = pt.y - vh * 0.18;
    // Task 06.1: a story card that is showing stays in the picture with the walkers (halfway between, walkers kept
    // within the middle 70% of the stage)
    var p = this.hermit.pos, best = null;
    for (var i = 0; i < this.pois.length; i++) {
      var o = this.pois[i];
      if (o.x !== null && Math.abs(p - o.at) < o.span && Math.abs(o.x - pt.x) < vw && (!best || Math.abs(o.x - pt.x) < Math.abs(best.x - pt.x))) best = o;
    }
    if (best) tx = clamp((pt.x + best.x) / 2, pt.x - vw * 0.35, pt.x + vw * 0.35);
    tx = vw >= W ? W / 2 : clamp(tx, vw / 2, W - vw / 2);
    ty = vh >= H ? H / 2 : clamp(ty, vh / 2, H - vh / 2);
    if (!this.cam || reduce) this.cam = { x: tx, y: ty };
    else { var k = Math.min(1, dt * 4); this.cam.x += (tx - this.cam.x) * k; this.cam.y += (ty - this.cam.y) * k; }
    if (Math.abs(tx - this.cam.x) < 0.3 && Math.abs(ty - this.cam.y) < 0.3) { this.cam.x = tx; this.cam.y = ty; }
    this.camSettled = this.cam.x === tx && this.cam.y === ty;
    var z = this.zoom;
    var key = 'translate3d(' + (this.cw / 2 - this.cam.x * z).toFixed(1) + 'px,' + (this.ch / 2 - this.cam.y * z).toFixed(1) + 'px,0)';
    if (key !== this.camKey) { this.camKey = key; this.svg.style.transform = key; }
  };

  /* ------------------------------------------------------------ mounting */
  var live = [];
  HermitWalk.remount = function (old) {
    old.stop();
    HermitWalk.init();
  };
  HermitWalk.init = function () {
    var els = document.querySelectorAll('[data-hermit-walk]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i], has = false;
      for (var j = 0; j < live.length; j++) if (live[j].section === el) has = true;
      var host = el.querySelector('.walk-art');
      if (!has && host && host.querySelector('img') && !(host.__hw && live.indexOf(host.__hw) >= 0)) live.push(new HermitWalk(el));
    }
    return live;
  };
  /* For runtimes that render the page after load (and may re-create the section): retry a few times. */
  HermitWalk.autoInit = function () {
    var n = 0;
    (function again() {
      if (!HermitWalk.init().length && n++ < 40) setTimeout(again, 150);
    })();
  };
  root.HermitWalk = HermitWalk;
  if (!root.__hwNoAuto) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', HermitWalk.autoInit);
    else HermitWalk.autoInit();
  }
})(typeof window !== 'undefined' ? window : this);
/* ---- end Hermit Walk ---- */
/* ---- Search text (components/catalogue/text.js), Task 07 ----
 * One normalisation for every search on the site: the Tours catalogue (HG_CAT) and the search suggestions (HG_SEARCH).
 */
const HG_TEXT = {
  // lower case, accents folded (Kraków → krakow, Ü → u), ß → ss, punctuation and runs of spaces → one space
  norm(s) {
    return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/[łŁ]/g, 'l').replace(/[øØ]/g, 'o')
      .replace(/[đĐ]/g, 'd').replace(/[æÆ]/g, 'ae').replace(/[œŒ]/g, 'oe').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  },
  // [name] placeholders in catalogue labels (literal replacement: a visitor's "$&" stays text)
  fill(str, map) { return String(str).replace(/\[(\w+)\]/g, (m, k) => (k in map ? String(map[k]) : m)); },
  // every word of the query must occur in the text (word starts or inside words)
  match(normText, normQuery) {
    if (!normQuery) return true;
    return normQuery.split(' ').every((w) => normText.indexOf(w) !== -1);
  }
};
/* ---- end Search text ---- */
const HG_INDEX = [{"badge": "HL", "title": "Harbour Lights (DE)", "sub": "Tour · Port Aster · 1 Std. 15 – 2 Std. 20 Min. · 8,99 €", "href": "/preview/fixtures/de/tours/harbour-lights/", "keys": "Harbour Lights (DE) Ships, Salt and Signal Fires (DE) Fiktive Demonstrationstour in Port Aster. A fictional walk from the Harbour Gate to Lantern Lane. (DE) Port Aster Port Aster Nordmark Northmark Geschichte History Natur Nature port aster port aster fixture", "soon": false}, {"badge": "LSW", "title": "Der lange Uferweg (DE)", "sub": "Tour · Port Aster · 2 Std. 30 Min. – 4 Std. · 14,90 CHF", "href": "/preview/fixtures/de/tours/long-shore-walk/", "keys": "Der lange Uferweg (DE) Fiktiver Rundweg mit dreißig Stationen in Port Aster. Eine fiktive Runde am ganzen Ufer, gebaut zum Testen einer langen Route, eigener Modi und einer Hörprobe. Port Aster Port Aster Nordmark Northmark Natur Nature port aster port aster fixture", "soon": false}, {"badge": "MAM", "title": "Merchants and Mints (DE)", "sub": "Tour · Port Aster · 1 Std. 15 – 2 Std. 20 Min. · 7,99 €", "href": "/preview/fixtures/de/tours/merchants-and-mints/", "keys": "Merchants and Mints (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History port aster port aster fixture", "soon": false}, {"badge": "PAA", "title": "Port Aster After Dark (DE)", "sub": "Tour · Port Aster · 45 Min. – 1 Std. 35 Min. · 12,99 €", "href": "/preview/fixtures/de/tours/port-aster-after-dark/", "keys": "Port Aster After Dark (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Nachtleben Nightlife Geschichte History port aster port aster fixture", "soon": false}, {"badge": "LTW", "title": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE)", "sub": "Tour · Port Aster · 1 Std. 15 – 2 Std. 20 Min. · 6,50 €", "href": "/preview/fixtures/de/tours/long-title-walk/", "keys": "The Extraordinarily Long Afternoon Walk Through the Merchant Quarters and Forgotten Harbour Lanes of Port Aster (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Geschichte History Essen & Trinken Food & drink port aster port aster fixture", "soon": false}, {"badge": "FMF", "title": "Fish Market Flavours (DE)", "sub": "Tour · Port Aster · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Fish%20Market%20Flavours%20%28DE%29#tour-fish-market-flavours", "keys": "Fish Market Flavours (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Essen & Trinken Food & drink port aster port aster fixture", "soon": true}, {"badge": "PS", "title": "Pier Sketches (DE)", "sub": "Tour · Port Aster · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Pier%20Sketches%20%28DE%29#tour-pier-sketches", "keys": "Pier Sketches (DE) Fiktive Demonstrationstour in Port Aster. Port Aster Port Aster Nordmark Northmark Art Kunst port aster port aster fixture", "soon": true}, {"badge": "EA", "title": "Elm Avenue (DE)", "sub": "Tour · Ulmenbrück · 50 Min. · 5,00 €", "href": "/preview/fixtures/de/tours/elm-avenue/", "keys": "Elm Avenue (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Natur Nature elmbridge ulmenbrück fixture", "soon": false}, {"badge": "BOE", "title": "Bridges of Elmbridge (DE)", "sub": "Tour · Ulmenbrück · Vorübergehend nicht verfügbar", "href": "/preview/fixtures/de/tours/bridges-of-elmbridge/", "keys": "Bridges of Elmbridge (DE) Fiktive Demonstrationstour in Ulmenbrück. Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark Geschichte History Art Kunst elmbridge ulmenbrück fixture", "soon": false}, {"badge": "OC", "title": "Oldmere Cellars (DE)", "sub": "Tour · Altmeer · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Cellars%20%28DE%29#tour-oldmere-cellars", "keys": "Oldmere Cellars (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Geschichte History oldmere altmeer fixture", "soon": true}, {"badge": "OG", "title": "Oldmere Gardens (DE)", "sub": "Tour · Altmeer · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Gardens%20%28DE%29#tour-oldmere-gardens", "keys": "Oldmere Gardens (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Natur Nature oldmere altmeer fixture", "soon": true}, {"badge": "OS", "title": "Oldmere Songs (DE)", "sub": "Tour · Altmeer · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Oldmere%20Songs%20%28DE%29#tour-oldmere-songs", "keys": "Oldmere Songs (DE) Fiktive Demonstrationstour in Altmeer. Altmeer Oldmere Oldmere Nordmark Northmark Music Musik oldmere altmeer fixture", "soon": true}, {"badge": "RS", "title": "River Snow (DE)", "sub": "Tour · Vellenstadt · 2 Std. – 4 Std. · 14,90 CHF", "href": "/preview/fixtures/de/tours/river-snow/", "keys": "River Snow (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture", "soon": false}, {"badge": "VMH", "title": "Vellen Music Halls (DE)", "sub": "Tour · Vellenstadt · 1 Std. 15 – 2 Std. 20 Min. · 290,00 Kč", "href": "/preview/fixtures/de/tours/vellen-music-halls/", "keys": "Vellen Music Halls (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Music Musik vellenstadt vellenstadt fixture", "soon": false}, {"badge": "OTV", "title": "Old Town Vellen (DE)", "sub": "Tour · Vellenstadt · 1 Std. 15 – 2 Std. 20 Min. · 9,99 €", "href": "/preview/fixtures/de/tours/old-town-vellen/", "keys": "Old Town Vellen (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Geschichte History vellenstadt vellenstadt fixture", "soon": false}, {"badge": "VC", "title": "Vellen Lakeshore (DE)", "sub": "Tour · Vellenstadt · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Vellen%20Lakeshore%20%28DE%29#tour-vellen-coming", "keys": "Vellen Lakeshore (DE) Fiktive Demonstrationstour in Vellenstadt. Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic Natur Nature vellenstadt vellenstadt fixture", "soon": true}, {"badge": "CC", "title": "Cormorant Coast (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 Std. 15 – 2 Std. 20 Min. · 11,00 €", "href": "/preview/fixtures/de/tours/cormorant-coast/", "keys": "Cormorant Coast (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Natur Nature saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": false}, {"badge": "AM", "title": "Aubrelle Markets (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · 1 Std. 15 – 2 Std. 20 Min. · 4,50 €", "href": "/preview/fixtures/de/tours/aubrelle-markets/", "keys": "Aubrelle Markets (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Essen & Trinken Food & drink saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": false}, {"badge": "AC", "title": "Aubrelle Bell Towers (DE)", "sub": "Tour · Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Aubrelle%20Bell%20Towers%20%28DE%29#tour-aubrelle-coming", "keys": "Aubrelle Bell Towers (DE) Fiktive Demonstrationstour in Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans. Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic Geschichte History saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture", "soon": true}, {"badge": "KTS", "title": "Kiyora Temple Steps (DE)", "sub": "Tour · Kiyora · 1 Std. 15 – 2 Std. 20 Min. · 1.200 ¥", "href": "/preview/fixtures/de/tours/kiyora-temple-steps/", "keys": "Kiyora Temple Steps (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture", "soon": false}, {"badge": "KNM", "title": "Kiyora Night Market (DE)", "sub": "Tour · Kiyora · 1 Std. 15 – 2 Std. 20 Min. · 980 ¥", "href": "/preview/fixtures/de/tours/kiyora-night-market/", "keys": "Kiyora Night Market (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Essen & Trinken Food & drink Nachtleben Nightlife kiyora kiyora fixture", "soon": false}, {"badge": "KG", "title": "Kiyora Gardens (DE)", "sub": "Tour · Kiyora · 1 Std. 15 – 2 Std. 20 Min. · 1.500 ¥", "href": "/preview/fixtures/de/tours/kiyora-gardens/", "keys": "Kiyora Gardens (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Natur Nature kiyora kiyora fixture", "soon": false}, {"badge": "KC", "title": "Kiyora Harbour Lights (DE)", "sub": "Tour · Kiyora · Demnächst verfügbar", "href": "/preview/fixtures/de/tours/?q=Kiyora%20Harbour%20Lights%20%28DE%29#tour-kiyora-coming", "keys": "Kiyora Harbour Lights (DE) Fiktive Demonstrationstour in Kiyora. Kiyora Kiyora Asterra Geschichte History kiyora kiyora fixture", "soon": true}, {"badge": "GM", "title": "Greywater Mills (DE)", "sub": "Tour · Grauwasser · Vorübergehend nicht verfügbar", "href": "/preview/fixtures/de/tours/greywater-mills/", "keys": "Greywater Mills (DE) Fiktive Demonstrationstour in Grauwasser. Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic Geschichte History greywater grauwasser fixture", "soon": false}, {"badge": "PAS", "title": "Port Aster", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/port-aster/", "keys": "Port Aster Port Aster Nordmark Northmark port aster port aster fixture"}, {"badge": "ELM", "title": "Ulmenbrück", "sub": "Stadt · Nordmark · jetzt verfügbar", "href": "/preview/fixtures/de/cities/elmbridge/", "keys": "Elmbridge Ulmenbrück Ulmenbrück Nordmark Northmark elmbridge ulmenbrück fixture"}, {"badge": "OLD", "title": "Altmeer", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/oldmere/", "keys": "Altmeer Oldmere Oldmere Nordmark Northmark oldmere altmeer fixture"}, {"badge": "VEL", "title": "Vellenstadt", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/vellenstadt/", "keys": "Vellenstadt Vellenstadt Republik Vellensee Vellen Lake Republic vellenstadt vellenstadt fixture"}, {"badge": "SAB", "title": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans", "sub": "Stadt · Republik Vellensee · jetzt verfügbar", "href": "/preview/fixtures/de/cities/saint-aubrelle/", "keys": "Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Saint-Aubrelle-sur-la-Grande-Rivière-des-Cormorans Republik Vellensee Vellen Lake Republic saint aubrelle saint-aubrelle-sur-la-grande-rivière-des-cormorans fixture"}, {"badge": "KIY", "title": "Kiyora", "sub": "Stadt · Asterra · jetzt verfügbar", "href": "/preview/fixtures/de/cities/kiyora/", "keys": "Kiyora Kiyora Asterra kiyora kiyora fixture"}, {"badge": "LAN", "title": "Laternenbucht", "sub": "Stadt · Nordmark · demnächst", "href": "/preview/fixtures/de/cities/lantern-bay/", "keys": "Lantern Bay Laternenbucht Lantern Bay Nordmark Northmark lantern bay laternenbucht fixture"}, {"badge": "GRY", "title": "Grauwasser", "sub": "Stadt · Republik Vellensee · demnächst", "href": "/preview/fixtures/de/cities/greywater/", "keys": "Grauwasser Greywater Greywater Republik Vellensee Vellen Lake Republic greywater grauwasser fixture"}];
const HG_SEARCH = {
  labels: {"popular": "Gerade beliebt", "results": {"one": "{n} Ergebnis", "other": "{n} Ergebnisse", "zero": "Keine Ergebnisse"}, "all": "Touren zu „[q]“ anzeigen"},
  tours: "/preview/fixtures/de/tours/",
  index: HG_INDEX.map((it) => ({ it: it, n: HG_TEXT.norm(it.title + ' ' + it.sub + ' ' + it.keys) })),
  vals(c) {
    const s = c.state, q = s.q || '', t = HG_TEXT.norm(q);
    const raw = t ? HG_SEARCH.index.filter((x) => HG_TEXT.match(x.n, t)).map((x) => x.it) : HG_INDEX.filter((x) => !x.soon).slice(0, 3);
    const close = () => { clearTimeout(c._bt); c.setState({ focus: false }); };
    const term = q.replace(/\s+/g, ' ').trim();
    const allHref = HG_SEARCH.tours + (term ? '?q=' + encodeURIComponent(term) : '') + (location.search.indexOf('font=one') !== -1 ? (term ? '&' : '?') + 'font=one' : '');
    // submit: the Tours page filters its catalogue in place (onSearch); any other page opens the catalogue
    const submit = () => { close(); if (typeof c.onSearch === 'function') c.onSearch(term); else location.href = allHref; };
    return {
      q: q,
      onQ: (e) => c.setState({ q: e.target.value, focus: true }),
      onFocus: () => { clearTimeout(c._bt); c.setState({ focus: true }); },
      onBlur: (e) => { const n = e && e.relatedTarget; if (n && n.closest && n.closest('.tsearch')) return; clearTimeout(c._bt); c._bt = setTimeout(() => c.setState({ focus: false }), 180); },
      onKey: (e) => { if (e.key === 'Escape' && c.state.focus) { e.preventDefault(); close(); } },
      onFormKey: (e) => { if (e.key === 'Enter' && e.target && e.target.id === 'q') { e.preventDefault(); submit(); } },
      onGo: (e) => { e.preventDefault(); submit(); },
      onAll: (e) => { if (typeof c.onSearch === 'function') { e.preventDefault(); submit(); } else close(); },
      closePop: close,
      showPop: s.focus,
      showPopStr: s.focus ? 'true' : 'false',
      popLabel: t ? HG_RT.pick(HG_SEARCH.labels.results, raw.length).replace('{n}', HG_RT.num(raw.length)) : HG_SEARCH.labels.popular,
      results: raw.slice(0, 8).map((r) => ({ ...r, go: close })),
      noResults: !!t && raw.length === 0,
      hasTerm: !!t, allHref: allHref, allLabel: HG_TEXT.fill(HG_SEARCH.labels.all, { q: term }),
    };
  },
};
const SENT = ["Dies ist eine fiktive Demonstrationsstation.", "Nichts hier beschreibt einen echten Ort."];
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
/* departure board: the flaps turn once, when the board comes into view (a class on <html>, outside the re-rendered
   page, so neither a re-render nor the prerendered HTML carries it); without JS (or with reduced motion) the names
   simply stand there. Nothing loops, and the links work from the first moment. */
(function () {
  if (typeof document === 'undefined' || !('IntersectionObserver' in window)) return;
  let n = 0;
  (function arm() {
    const b = document.querySelector('.depb-v2');
    if (!b) { if (n++ < 40) setTimeout(arm, 150); return; }
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); document.documentElement.classList.add('depb-go'); } }, { threshold: 0.25 });
    io.observe(b);
  })();
})();
class Component extends DCLogic {
  constructor(props) {
    super(props);
    HG_NAV.init(this);
    this.state = { menuOpen: false, q: '', focus: false };
    HG_DEMO.init(this);
  }
  renderVals() {
    const s = this.state;
    return {
      ...HG_NAV.vals(this),
      ...HG_SEARCH.vals(this),
      // "Hear a story": start the phone demo (stop 1, read by the device voice and labelled as such) and bring the phone
      // into view on narrow screens, where it sits below the hero text
      hearStory: () => {   // "Try the audio demo": one press starts the demo once (a press while it plays does not restart it)
        if (!this.state.playing) HG_DEMO.speakFrom(this, HG_DEMO.from(this));
        if (typeof document === 'undefined') return;
        const ph = document.querySelector('.hero-ph'), pl = ph && ph.querySelector('.pl');
        if (!ph) return;
        const r = ph.getBoundingClientRect();
        if (r.top < 0 || r.bottom > window.innerHeight) {
          const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
          ph.scrollIntoView({ block: 'center', behavior: still ? 'auto' : 'smooth' });
        }
        if (pl) setTimeout(() => pl.focus({ preventScroll: true }), 60);
      },
      ...HG_DEMO.vals(this, { play: "Geschichte von Station 1 abspielen, Harbour Gate", end: "Das war Station 1. In der App startet die Geschichte von Station 2, sobald du die Leuchtturmstufen erreichst." }),
      askPlanned: !!this.props.askPlanned, pmCls: this.props.oneFont ? 'pm one-font' : 'pm',
      showReviews: !!this.props.showReviews
    };
  }
}

mount(Component, {"askPlanned": false, "showReviews": false, "oneFont": false});
