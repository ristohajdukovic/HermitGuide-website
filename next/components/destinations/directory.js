/* ---- Destination directory (components/destinations/directory.js), Task 08 ----
 * Filters the generated destination cards by a search term (HG_TEXT: names in every website language, local names,
 * country names and codes, the records' search keywords; accent-, case- and whitespace-insensitive) and by
 * availability. Data: HG_DESTDATA (generated). URL: ?q=… (replaceState while typing) and ?availability=available|
 * coming-soon (one history entry per choice); other parameters are kept. CONTENT.md "Destinations" documents it.
 */
const HG_DIR = (function () {
  const D = HG_DESTDATA, fill = HG_TEXT.fill;
  const MAXQ = 120;
  const AVAIL = new Set(D.avail.map((o) => o.id).filter(Boolean));
  D.dests.forEach((d) => { d.n = HG_TEXT.norm(d.text); });
  const cleanQ = (s) => { const q = String(s == null ? '' : s).replace(/\s+/g, ' ').trim().slice(0, MAXQ).trim(); return HG_TEXT.norm(q) ? q : ''; };
  // "available" = tours on sale; "coming-soon" = no tours on sale yet but upcoming tours or an announced place
  const inAvail = (d, av) => !av || (av === 'available' ? d.state === 'available' : (d.state === 'soon' || d.state === 'announced'));
  function parse(search) {
    let p; try { p = new URLSearchParams(search || ''); } catch (e) { p = new URLSearchParams(''); }
    const av = p.get('availability') || '';
    return { q: cleanQ(p.get('q')), av: AVAIL.has(av) ? av : '' };
  }
  function serialize(st, search) {
    let p; try { p = new URLSearchParams(search || ''); } catch (e) { p = new URLSearchParams(''); }
    p.delete('q'); p.delete('availability');
    if (cleanQ(st.q)) p.set('q', cleanQ(st.q));
    if (st.av) p.set('availability', st.av);
    const out = p.toString();
    return out ? '?' + out : '';
  }
  function matches(d, st) { return inAvail(d, st.av) && HG_TEXT.match(d.n, HG_TEXT.norm(st.q)); }
  function url(st) { return location.pathname + serialize(st, location.search) + location.hash; }
  function init(c) {
    const st = parse(location.search);
    Object.assign(c.state, { dq: st.q, av: st.av });
    const clean = url(st);
    if (clean !== location.pathname + location.search + location.hash) history.replaceState(history.state, '', clean);
    window.addEventListener('popstate', () => { const s = parse(location.search); c.setState({ dq: s.q, av: s.av }); });
  }
  function vals(c) {
    const s = c.state, st = { q: s.dq || '', av: s.av || '' };
    const hit = D.dests.filter((d) => matches(d, st));
    const set = new Set(hit.map((d) => d.id));
    const v = {};
    D.dests.forEach((d) => { v['d' + d.i] = set.has(d.id) ? 'lc-li' : 'lc-li is-off'; });
    for (let g = 0; g < D.groups; g++) {
      const n = hit.filter((d) => d.g === g).length;
      v['gh' + g] = n === 0; v['gn' + g] = String(n);
    }
    v.dirCount = fill(D.labels[hit.length === 1 ? 'count_one' : 'count_other'], { n: hit.length });
    v.dirEmpty = hit.length === 0;
    v.dirEmptyText = st.q ? fill(D.labels.none_q, { q: cleanQ(st.q) }) : D.labels.none_filter;
    v.dirQ = s.dq || '';
    v.hasQ = !!cleanQ(st.q);
    v.onDirQ = (e) => { const q = e.target.value; c.setState({ dq: q }); history.replaceState(history.state, '', url({ q: q, av: st.av })); };
    v.onDirKey = (e) => { if (e.key === 'Enter') e.preventDefault(); if (e.key === 'Escape' && c.state.dq) { e.preventDefault(); v.clearQ(); } };
    v.clearQ = () => { c.setState({ dq: '' }); history.replaceState(history.state, '', url({ q: '', av: st.av })); setTimeout(() => { const i = document.getElementById('dq'); if (i) i.focus(); }, 30); };
    v.resetAll = () => { c.setState({ dq: '', av: '' }); history.pushState(history.state, '', url({ q: '', av: '' })); };
    v.hasAvail = D.avail.length > 0;
    v.availOpts = D.avail.map((o) => ({ label: o.label, pressed: (st.av === o.id) ? 'true' : 'false', cls: 'dir-av' + (st.av === o.id ? ' is-on' : ''),
      go: () => { if (st.av === o.id) return; c.setState({ av: o.id }); history.pushState(history.state, '', url({ q: st.q, av: o.id })); } }));
    v.dirLabels = D.labels;
    return v;
  }
  return { init: init, vals: vals, parse: parse, serialize: serialize, matches: matches, cleanQ: cleanQ };
})();
/* ---- end Destination directory ---- */
