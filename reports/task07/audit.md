# Task 07 baseline audit (commit 4c99ff5 / 3663e95)

Current semantics (tools/content/render.py filter_model, PM-Tours script):
- Families ct (country), ci (city), th (theme), av (availability: now/soon), du (duration), pr (price), la (narration language).
- OR within a family, AND across families. No search term in the catalogue (search is quick navigation only).
- Counts: static, computed once at build from all listed tours, not contextual. Option count = available tours; a sub-line "N coming soon". Availability options count all.
- Duration: balanced mode only (or the middle mode); buckets ≤59 / 60–120 / ≥121 (site.json duration_buckets). Options enabled when any mode of any tour falls in the bucket.
- Price: "free" = has a free preview (not a free tour); numeric "Under €10" compares EUR only (JPY/CHF/CZK tours never match).
- Language: narration languages with status confirmed/provisional.
- Sort: Recommended (record order), A–Z, Coming soon last. Coming-soon cards mixed into the same grid.
- No URL state: ?city=vienna&theme=history is ignored; reload/back loses filters.
- All cards rendered once; hidden with a class; order via CSS order.

Confirmed problems (measured):
| Problem | Evidence |
|---|---|
| Duration uses the balanced mode only | Real: "Over 2 hours" → 0 tours although Imperial Vienna's full mode is 150 min. Fixtures: "Over 2 hours" → 1 tour (River Snow) although 13 tours have a 140-min mode |
| Counts do not match results | Fixtures "Free preview": count "12 available now", 14 cards shown (2 temporarily unavailable). "Under €10": "6 available now", 8 cards |
| Free preview labelled as a price | Price family's first option is "Free preview"/"First 2 stops free" — a paid tour with a free preview is listed as a price option |
| EUR-only prices | JPY, CHF, CZK tours can never match a price filter |
| Static counts | "Food & drink 0" (2 coming soon); counts never change with other selections |
| No catalogue search | Enter in the Tours search does nothing; typing never filters the grid; coming-soon tours are not in search; tour search keys lack country names; no accent folding beyond hand-written keywords |
| No URL state | Filtered URLs ignored; back/reload/share lose state |
| Collapsing groups | Selecting an option inside an opened Duration/Price/Language group closes the group on re-render (details open state reset) |
| Selected filters hidden | Only a "Filters (n)" badge on mobile; no chips; no per-family clear |
| Hierarchy | A large "Featured tour" block sits between search and results; results start ~1,300 px down at 1440×900 (below the first screen); wide sidebar listing every coming-soon country/city |
| Coming soon mixed with available | Coming-soon stamps interleave with purchasable tours in one grid |
| Large inventory | Fixture page 9,265 px for 21 tours (2 big stamps per row at 1440); no paging |
| Country/city conflict | No handling; contradictory selections give "No tours" silently |
| Mobile | Live filtering in the sheet: every tap re-filters behind it; "Show N" button only closes the sheet |
| Empty state | One line: "No tours match these filters yet. Clear filters" |
