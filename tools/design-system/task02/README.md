# Task 02 scripts (record)

| Script | What it did |
|---|---|
| `inventory.py` | Rendered component inventory (styles, variants, targets, names) for any base URL; run against the site and `/preview` |
| `patch_css.py` | The Task 02 stylesheet edits, applied in place to `next/css/site.css` (from the approved `src/css/site.css`) |
| `patch_markup.py` | The Task 02 markup edits on `next/canvas/*.dc.html` and the German string for "Previous price:" |

The preview is built by `tools/build_preview.py` (src overlaid with next/) and the showcase by `tools/build_showcase.py`.
