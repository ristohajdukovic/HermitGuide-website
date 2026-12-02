// Runs in the page: collects computed styles for components and a text-contrast scan.
() => {
  const cs = (e) => getComputedStyle(e);
  const pick = (e, props) => { const c = cs(e); const o = {}; props.forEach(p => o[p] = c.getPropertyValue(p)); const r = e.getBoundingClientRect(); o._w = Math.round(r.width); o._h = Math.round(r.height); o._x = Math.round(r.left); return o; };
  const visible = (e) => { const r = e.getBoundingClientRect(); const c = cs(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > 0.05; };
  const txt = ['font-family','font-size','font-weight','line-height','letter-spacing','text-transform','color','margin-top','margin-bottom'];
  const out = { h1: [], h2: [], h3: [], btn: [], sec: [], wrap: [], mono: [], card: [], pill: [], low: [] };
  document.querySelectorAll('h1').forEach(e => visible(e) && out.h1.push(Object.assign({cls: e.className}, pick(e, txt))));
  document.querySelectorAll('h2').forEach(e => visible(e) && out.h2.push(Object.assign({cls: e.className}, pick(e, txt))));
  document.querySelectorAll('h3').forEach(e => visible(e) && out.h3.push(Object.assign({cls: e.className}, pick(e, txt))));
  document.querySelectorAll('.btn').forEach(e => visible(e) && out.btn.push(Object.assign({cls: e.className}, pick(e, ['height','padding-left','padding-right','border-radius','font-size','font-weight','line-height','letter-spacing','border-top-width','background-color','color']))));
  document.querySelectorAll('section, .sec').forEach(e => visible(e) && out.sec.push(Object.assign({cls: e.className, id: e.id}, pick(e, ['padding-top','padding-bottom']))));
  document.querySelectorAll('.wrap').forEach(e => visible(e) && out.wrap.push(Object.assign({cls: e.parentElement.className}, pick(e, ['max-width','padding-left','padding-right']))));
  document.querySelectorAll('.mono').forEach(e => visible(e) && out.mono.push(Object.assign({cls: e.className}, pick(e, ['font-size','letter-spacing','font-weight','color','text-transform']))));
  document.querySelectorAll('[class*="card"], .stamp, .tourcard, .lc').forEach(e => visible(e) && out.card.push(Object.assign({cls: String(e.className)}, pick(e, ['border-radius','border-top-width','border-top-color','padding-top','padding-left','background-color','box-shadow']))));
  document.querySelectorAll('.pill, [class*="badge"], [class*="tag"]').forEach(e => visible(e) && out.pill.push(Object.assign({cls: String(e.className)}, pick(e, ['font-size','border-radius','padding-top','padding-left','border-top-width','height']))));
  // contrast: text nodes against the nearest solid background
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const lum = (c) => { const f = v => { v/=255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); }; return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b); };
  const blend = (top, bot) => ({ r: top.r*top.a + bot.r*(1-top.a), g: top.g*top.a + bot.g*(1-top.a), b: top.b*top.a + bot.b*(1-top.a), a: 1 });
  const bgOf = (e) => { const stack = []; for (let n = e; n; n = n.parentElement) { const b = parse(cs(n).backgroundColor); if (b && b.a > 0) { stack.push(b); if (b.a >= 1) break; } } let base = {r:243,g:232,b:212,a:1}; for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base); return base; };
  const seen = new Set();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const t = w.currentNode; const e = t.parentElement; if (!e || seen.has(e) || !t.textContent.trim()) continue; seen.add(e);
    if (!visible(e) || e.closest('svg') || e.closest('.sr') ) continue;
    const c = cs(e); let fg = parse(c.color); if (!fg) continue;
    const bg = bgOf(e); let op = 1; for (let n = e; n; n = n.parentElement) op *= +cs(n).opacity;
    fg = blend({...fg, a: fg.a * op}, bg);
    const L1 = lum(fg), L2 = lum(bg); const ratio = (Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
    const size = parseFloat(c.fontSize), bold = +c.fontWeight >= 700; const large = size >= 24 || (size >= 18.66 && bold);
    const need = large ? 3 : 4.5;
    if (ratio < need) out.low.push({ text: t.textContent.trim().slice(0, 40), cls: String(e.className).slice(0, 40), ratio: +ratio.toFixed(2), need, size, color: c.color });
  }
  return out;
}
