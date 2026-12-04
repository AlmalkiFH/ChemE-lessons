# Engineering Judgment — daily ChemE lessons

Phone-friendly archive of Fahad Almalki's daily chemical-engineering lessons, served by GitHub Pages from the repository root.

Site: https://fahad9022.github.io/ChemE-lessons/

## Layout

| Path | What |
|---|---|
| `src/LNN.meta.json` | Lesson number, date (YYYY-MM-DD) and filter tags. Required. |
| `src/LNN.email.html` | The lesson's HTML email body, exactly as sent. Converted automatically. |
| `src/LNN.md` | Alternative source: Markdown with `::: eq NAME`, `::: result`, `::: note`, `::: challenge`, `::: sketch` blocks. |
| `src/figs/LNN-attK.png` | Figures. `K` is the zero-based index used by `cid:attK` in the email. |
| `tools/build.py` | Builds `index.html`, `lessons/LNN.html`, `lessons.json` and copies figures to `assets/figs/`. |
| `assets/` | Stylesheet, script, icons. |

## Adding a lesson

1. Save the email body as `src/LNN.email.html` and each inline figure as `src/figs/LNN-attK.png`.
2. Write `src/LNN.meta.json`, e.g. `{"number": 9, "date": "2026-12-05", "tags": ["Heat transfer", "Economics"]}`.
   Reuse existing tag names where they fit so the filter chips stay short.
3. Run `python3 tools/build.py` (needs `beautifulsoup4` and `markdown`).
4. Commit everything (sources and built pages) and push to `main`.

Title, subtitle, kicker and read time are taken from the email header; any of them can be overridden in the meta file.

Content is public. Keep site-specific or confidential plant data out of the lessons.
