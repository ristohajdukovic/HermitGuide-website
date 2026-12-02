/* Shared control states (DESIGN.md §14.2).
   aria-disabled and aria-busy only describe a state; this makes them behave:
   a control that is aria-disabled or busy cannot be activated by mouse, touch, Enter or Space,
   and a form cannot be submitted from a busy or aria-disabled submit button.
   Native `disabled` needs nothing: the browser already blocks it. */
const BLOCKED = 'a[aria-disabled="true"], button[aria-disabled="true"], [role="button"][aria-disabled="true"], [aria-busy="true"]';
function blocked(t) {
  const el = t && t.closest ? t.closest(BLOCKED) : null;
  return el && (el.matches('a, button, [role="button"], input, select, textarea') || el.querySelector('a, button'));
}
document.addEventListener('click', (e) => {
  if (blocked(e.target)) { e.preventDefault(); e.stopImmediatePropagation(); }
}, true);
document.addEventListener('submit', (e) => {
  const s = e.submitter;
  if (s && (s.getAttribute('aria-disabled') === 'true' || s.getAttribute('aria-busy') === 'true')) { e.preventDefault(); e.stopImmediatePropagation(); }
}, true);
