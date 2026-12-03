/* Shared navigation behaviour outside the page component (DESIGN.md §16.6).
   Language links keep the visitor's place: a switch to the other language carries the current query
   (e.g. the ?font=one review switch) and the anchor (#section) over to the corresponding localized page.
   The link is completed at the moment it is used (pointer, keyboard focus or click), so a middle-click or
   "copy link" gets the same address. Without JavaScript the link goes to the localized page itself. */
function carry(e) {
  const a = e.target && e.target.closest ? e.target.closest('[data-ls] a[hreflang]') : null;
  if (!a || a.getAttribute('aria-current') === 'true') return;
  try {
    const url = new URL(a.getAttribute('href'), location.href);
    url.search = location.search;
    url.hash = location.hash;
    a.setAttribute('href', url.pathname + url.search + url.hash);
  } catch (err) { /* keep the plain localized link */ }
}
['pointerdown', 'focusin', 'click'].forEach((t) => document.addEventListener(t, carry, true));
