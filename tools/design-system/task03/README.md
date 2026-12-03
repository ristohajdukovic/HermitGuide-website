# Task 03 comparison tools

| Script | Use |
|---|---|
| `sitediff.py A B [N]` | page-by-page HTML diff of two built sites (board flaps and art normalised) |
| `jsdiff.js A B` | evaluates the data constants of every page script (HG_INDEX, SENT, TOUR_F, F_GROUPS) and compares values |
| `srcdiff2.py A B N` | canvas source diff with the generated script data normalised |
| `wrapcheck3.py PAGES BASE1,BASE2` | label wrapping/overflow, old vs new (needs `site` served) |
| `fontcfg3.py OUT ROOT,PAGESROOT` / `fontcfg3fx.py` | font configuration and navigation persistence on the preview / fixtures |
| `shots.py BASE PAGES WIDTH TAG` | full-page screenshots |

Content tests live in `tools/content/tests/` (`npm run test:content`, plus `catalogue_ui.py` for the browser comparison).
