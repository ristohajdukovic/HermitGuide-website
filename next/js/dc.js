/*
 * Hermit Guide — tiny page runtime.
 * Runs the page logic (class Component extends DCLogic) against the page template
 * (<template id="dc-tpl">) and patches the live DOM (#dc-root) with Idiomorph.
 * Template syntax: {{expr}} in text/attributes, <sc-if value>, <sc-for list as>,
 * onClick / onChange / onFocus / onBlur / onMouseDown handlers.
 */
import { Idiomorph } from './idiomorph.esm.js';
import './states.js';   // aria-disabled / aria-busy controls cannot be activated (DESIGN.md §14.2)
import './nav.js';      // language links keep the query and anchor (DESIGN.md §16.6)

export class DCLogic {
  constructor(props) { this.props = props || {}; this.state = {}; }
  setState(patch) {
    const p = typeof patch === 'function' ? patch(this.state, this.props) : patch;
    this.state = Object.assign({}, this.state, p);
    schedule();
  }
  renderVals() { return {}; }
}

let inst = null, root = null, tpl = null, queued = false, handlers = {}, hid = 0;
const EXPR = /\{\{\s*([^}]*?)\s*\}\}/g;
const EVT = { onclick: 'click', onchange: 'change', oninput: 'input', onmousedown: 'mousedown', onfocus: 'focus', onblur: 'blur', onkeydown: 'keydown', onsubmit: 'submit' };
const FORM_STATE = new Set(['value', 'checked', 'selected']);

function schedule() {
  if (queued || !inst) return;
  queued = true;
  queueMicrotask(() => { queued = false; render(); });
}

function lookup(expr, scope) {
  if (expr === 'true') return true;
  if (expr === 'false') return false;
  if (expr === 'null' || expr === '') return null;
  if (/^-?\d+(\.\d+)?$/.test(expr)) return Number(expr);
  if (/^'.*'$/.test(expr)) return expr.slice(1, -1);
  let v = scope;
  for (const k of expr.split('.')) { if (v == null) return undefined; v = v[k]; }
  return v;
}
function single(str) { const m = /^\s*\{\{\s*([^}]*?)\s*\}\}\s*$/.exec(str || ''); return m ? m[1] : null; }
function interp(str, scope) { return str.replace(EXPR, (_, e) => { const v = lookup(e, scope); return v == null ? '' : String(v); }); }

function proc(node, scope, out) {
  if (node.nodeType === 3) {
    const t = node.nodeValue;
    out.appendChild(document.createTextNode(t.indexOf('{{') !== -1 ? interp(t, scope) : t));
    return;
  }
  if (node.nodeType !== 1) { out.appendChild(document.importNode(node, false)); return; }
  const tag = node.localName;
  if (tag === 'sc-if') {
    if (lookup(single(node.getAttribute('value')) || '', scope)) for (const c of node.childNodes) proc(c, scope, out);
    return;
  }
  if (tag === 'sc-for') {
    const list = lookup(single(node.getAttribute('list')) || '', scope) || [];
    const as = node.getAttribute('as') || 'item';
    list.forEach((it, i) => {
      const s = Object.create(scope); s[as] = it; s.index = i;
      for (const c of node.childNodes) proc(c, s, out);
    });
    return;
  }
  const el = document.importNode(node, false);
  for (const a of Array.from(el.attributes)) {
    const n = a.name, v = a.value;
    if (n === 'hint-placeholder-val') { el.removeAttribute(n); continue; }
    if (v.indexOf('{{') === -1) continue;
    const ev = EVT[n.toLowerCase()];
    if (ev) {
      el.removeAttribute(n);
      const fn = lookup(single(v) || '', scope);
      if (typeof fn === 'function') { const id = 'h' + (hid++); handlers[id] = fn; el.setAttribute('data-on-' + ev, id); }
      continue;
    }
    if (FORM_STATE.has(n)) el.setAttribute('data-dc-bound', '');
    const e = single(v);
    if (e === null) { el.setAttribute(n, interp(v, scope)); continue; }
    const val = lookup(e, scope);
    if (n.startsWith('aria-') && typeof val === 'boolean') el.setAttribute(n, String(val));
    else if (val === false || val == null) el.removeAttribute(n);
    else if (val === true) el.setAttribute(n, '');
    else el.setAttribute(n, String(val));
  }
  for (const c of node.childNodes) proc(c, scope, el);
  out.appendChild(el);
}

function render() {
  hid = 0; handlers = {};
  const vals = inst.renderVals() || {};
  const frag = document.createElement('div');
  for (const c of tpl.content.childNodes) proc(c, vals, frag);
  Idiomorph.morph(root, Array.from(frag.childNodes), {
    morphStyle: 'innerHTML',
    restoreFocus: true,
    callbacks: {
      beforeAttributeUpdated: (attr, el) => {
        if (!FORM_STATE.has(attr)) return true;
        // Never wipe what a visitor typed or ticked in fields the logic doesn't own,
        if (!el.hasAttribute('data-dc-bound')) return false;
        // and never overwrite the text field someone is typing in right now.
        return !(attr === 'value' && el === document.activeElement && isText(el));
      },
    },
  });
}

function isText(el) {
  if (!el) return false;
  if (el.localName === 'textarea') return true;
  return el.localName === 'input' && !/^(checkbox|radio|submit|button|reset|file|range|color)$/.test(el.type);
}
function call(id, e) { const fn = handlers[id]; if (fn) fn(e); }
function dispatch(e, type) {
  const t = e.target;
  if (!t || !t.closest) return;
  if (type === 'input') { // React-style onChange on text fields fires on every keystroke
    const el = t.closest('[data-on-change]');
    if (el && isText(el)) call(el.getAttribute('data-on-change'), e);
    return;
  }
  if (type === 'change' && isText(t)) return;
  const el = t.closest('[data-on-' + type + ']');
  if (el && root.contains(el)) call(el.getAttribute('data-on-' + type), e);
}

function initForms() {
  document.addEventListener('submit', (e) => {
    const f = e.target;
    if (!f.matches || !f.matches('form[data-form]')) return;
    if (f.getAttribute('action')) return; // a form endpoint is configured: let it post
    e.preventDefault();
    const msg = f.querySelector('.cf-msg');
    if (msg) { msg.hidden = false; msg.textContent = msg.getAttribute('data-offline') || 'This form is not connected yet, so nothing was sent. Please try again later.'; }
  });
}

export function mount(Comp, props) {
  root = document.getElementById('dc-root');
  tpl = document.getElementById('dc-tpl');
  if (!root || !tpl) return;
  inst = new Comp(props || {});
  render();
  ['click', 'change', 'input', 'mousedown', 'keydown'].forEach((t) => root.addEventListener(t, (e) => dispatch(e, t)));
  root.addEventListener('focusin', (e) => dispatch(e, 'focus'));
  root.addEventListener('focusout', (e) => dispatch(e, 'blur'));
  initForms();
  document.documentElement.classList.add('js');
  window.__dcReady = true;
}
