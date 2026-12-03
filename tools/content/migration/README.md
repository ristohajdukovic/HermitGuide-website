# Task 03 migration scripts (already applied — kept for audit, do not run)

These one-off scripts turned the approved canvas pages and `src/i18n/de.json` into the content records and templates.
They show that every migrated value was copied from the approved site (German from the approved translations), with the
approved Section 5 corrections (C1–C9) applied explicitly in `migrate.py` and `templates.py`.

| Script | Produced |
|---|---|
| `migrate.py` | `next/content/` records, UI keys, media (SVG extracted byte-for-byte from the canvas) |
| `templates.py` | `next/templates/` (canvas pages with product data replaced by renderer directives) |
| `prune_de.py` | `next/i18n/de.json` (entries now produced from records removed) |
| `make_fixtures.py` | `fixtures/content/` (fictional dataset) |

They contain absolute paths of the build machine. After promotion the records are the only source; edit them directly.
