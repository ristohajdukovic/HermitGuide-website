# Design-system tooling (Task 01)

Run from a scratch folder; the JSON inputs are regenerated, not committed.

| Step | Script | Output |
|---|---|---|
| 1. Class universe from page markup and scripts | `universe.py` | `universe.json` |
| 2. Selector → element matches on every page and state (default, menu, search, no results) | `match.py`, `match_super.py`, `superset.py` | `matches*.json`, `dead.json` |
| 3. Build the stylesheet | `build_v2.py` | `site-v2.css`, `build_log.json` |
| 4. Computed-style diff old vs new (EN/DE, several widths) | `diff.py` | `diff*.json` |
| 5. Responsive QA at 320–2560px | `qa.py` | `qa_*.json` |
| 6. Rendered audit, contrast, touch targets | `audit_render.py` + `probe.js`, `targets.py` | console report |

Serve the current build on :8770 and the build with `site-v2.css` as `site.css` on :8771 for steps 2, 4–6. Needs `pip install tinycss2 playwright`.

**History.** These scripts produced the consolidated stylesheet in Task 01 / 01.1 (`build_v2.py` read the pre-consolidation stylesheet, tag `design-system-v1`). Since the promotion, `src/css/site.css` is edited by hand; `diff.py`, `qa2.py` (viewport sweep: overflow, clipping, overlapping controls), `a11y.py`, `fontcfg.py` and `wrapcheck.py` remain the regression checks for any CSS change.
