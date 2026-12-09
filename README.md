# ChE Mētis — practical judgment for chemical engineers

Phone-friendly archive of daily chemical-engineering lessons, served by GitHub Pages from the repository root.

Site: https://almalkifh.github.io/ChemE-lessons/

## Layout

| Path | What |
|---|---|
| `src/LNN.meta.json` | Lesson number, `topic`, date (YYYY-MM-DD), filter tags and a `synopsis`. Required. |
| `src/LNN.email.html` | The lesson's HTML email body, exactly as sent. Converted automatically. |
| `src/LNN.md` | Alternative source: Markdown with `::: eq NAME`, `::: result`, `::: note`, `::: challenge`, `::: sketch` blocks. |
| `src/eqs/LNN.tex` | The lesson's equations in LaTeX, typeset with KaTeX at build time. One block per equation box, in page order: a line `%% EQUATION NAME (n)` followed by the TeX. Top-level `\qquad` splits a block onto separate lines on phones. |
| `src/figs/LNN-attK.png` | Figures. `K` is the zero-based index used by `cid:attK` in the email. |
| `tools/build.py` | Builds `index.html`, `lessons/LNN.html`, `lessons.json` and copies figures to `assets/figs/`. |
| `assets/` | Stylesheet, script, icons. |

## Podcast

Each lesson can have a two-voice episode (American English: host `af_heart`, engineer `am_michael`, Kokoro-82M on CPU).

Show name: **ChE Metis** (spoken "Chem-E MEE-tis"). Write it as `Chem-E Metis` in scripts; `render.py` respells it for the voice and also converts the old name "Daily Chem-E". Close with "See you in the next lesson." (no daily wording).

1. Write `src/podcast/LNN.txt`: one turn per line, `HOST: …` or `ENGINEER: …`; `HOST[1.1]: …` sets that turn's speed; `||` inserts a short pause.
2. `bash tools/podcast/get_model.sh` (fetches the model from npm with pinned SHA-256 hashes; cached in `~/.cache/ej-tts`).
3. `python3 tools/podcast/render.py NN --budget 500` — repeat until it prints `DONE` (it resumes where it stopped). Writes `audio/LNN.mp3` and adds `audio` to `src/LNN.meta.json`.
4. Rebuild. The page gets a player.

Audio is ~0.35 MB per minute; GitHub Pages sites are limited to 1 GB, so move older audio elsewhere before `audio/` passes ~700 MB.

## Adding a lesson

1. Save the email body as `src/LNN.email.html` and each inline figure as `src/figs/LNN-attK.png`.
2. Write `src/LNN.meta.json`, e.g. `{"number": 9, "topic": "Cooling-Tower Performance", "date": "2026-12-05", "tags": ["Heat transfer", "Economics"], "synopsis": "…"}`.
   **Topic (required):** the lesson's title on the site: a plain name for the subject, 2–6 words, specific to this lesson but not a statement or a hook (e.g. "High-Temperature Hydrogen Attack", "Control-Valve Stiction", "Thermal Runaway in Semi-Batch Reactors"). The headline title from the email header becomes the subtitle shown under it (a leading "Topic:" part is dropped when it repeats the topic), and the email's one-line subtitle is kept as `dek` for link previews, the podcast feed and the lesson alert.
   **Synopsis (required):** two sentences, 55–70 words, plain prose, no equations or symbols. Sentence 1 states the lesson's puzzle or central fact; sentence 2 says what the lesson builds, names the case, and gives its headline result in numbers. Do not list the section names. It is shown under the title as "Synopsis.—". Example (Lesson 06): "Two exchangers on the same crude run 0.8 m/s apart: one loses an eighth of its duty in a year, the other barely fouls. This lesson explains the fouling threshold, why the same deposit hurts a high-coefficient exchanger most, and how the square-root law sets a cleaning interval, which for a hot-end crude exchanger comes out at about every eight to nine months at an opportunity gas value."
   Reuse existing tag names where they fit so the filter chips stay short.
3. Write `src/eqs/LNN.tex` with one TeX block per equation box, same order and names as the email.
   The build stops if the count does not match or any TeX fails to compile; fix the .tex file, never the generated page.
4. Run `python3 tools/build.py` (needs Python `beautifulsoup4` and `markdown`, plus Node; KaTeX is installed from `tools/package-lock.json` on first run).
5. Commit everything (sources and built pages) and push to `main`.

Title, subtitle, kicker and read time are taken from the email header, then rearranged by `topic` as above; `subtitle`, `dek`, kicker and read time can be overridden in the meta file.

Content is public. Keep site-specific or confidential plant data out of the lessons.

## Changelog (required)

Every commit that makes a noticeable change to the site, podcast or how lessons are made must add a line to the changelog in the same commit: Site-wide changes only: never add entries about a single lesson (a new lesson, a redrawn figure in one lesson, an episode for one lesson).

    python3 tools/changelog.py "What changed, in one plain sentence." [--title "Short title"]

Entries group by date (Riyadh time); the page lists newest first. Daily lesson additions are NOT logged here (they appear on the home page). Routine fixes nobody would notice are not logged either.

## References must be linked

Every reference and Further Reading item needs a direct link (DOI, publisher, standard body or official PDF) in the email source.
The build adds a "Find source" Google Scholar search link to any item that has none, as a fallback only.
In-text citations like [3] are linked to the reference automatically.

## Equation definitions and margin glossary (required for each lesson)

Write `src/side/LNN.json`: `{"nom": [[TeX symbol, meaning, unit], ...], "gloss": [[term, definition], ...]}`.
- `nom`: every symbol used in the equations (KaTeX-compatible TeX; group related symbols as `"U,\\ U_c"`). The build places each symbol in a "where …" list inside the first equation box that uses it.
- `gloss`: 4–6 less familiar concepts or terms (abbreviations, named methods, jargon), each defined in one plain sentence. The term must appear verbatim in the lesson text; the build places the note beside the paragraph where it first appears (margin on wide screens, inline note on phones) and warns if a term is not found.

## Sources consulted

Record every source actually read while researching and fact-checking (web pages, papers, standards, datasets — not search-result snippets), deduplicated by URL, in `src/sources/LNN.json` as `[{"title": ..., "url": ...}, ...]`, and set `"sources_consulted": <count>` in the meta file. The page header then reads "Compiled from N sources consulted · M cited sources · K for further reading", and a collapsed list sits at the end of the lesson. Never estimate or pad the count; if it was not recorded, omit the field.

## Fact-check flag

Lessons that went through the independent fact-check get `"fact_checked": true` in `src/LNN.meta.json`. The page then shows "Independently fact-checked" with the number of cited and further-reading sources under the masthead; older lessons show the source counts only.

## Figures for the site (required)

The email copies of charts are small 14-colour PNGs; never let those be the only version. For every chart or drawing, also save a full-quality **SVG** from the same plotting script as `src/figs/LNN-attK.svg` (same K as the email attachment). Use `tools/figstyle.py` (`import figstyle; figstyle.apply()` then `figstyle.save(fig, path)`) so text stays real text and colours match the site. The build serves the SVG on the site automatically and keeps the PNG for the email.

Do not show the author's name anywhere on the site.

## Process flow diagrams (required when a lesson has one)

Draw every PFD with the `anthropic-skills:pfd-generator` skill and save its SVG as the lesson's figure 0. A lesson PFD is generic, so scope it to what the lesson needs:
- Show only the equipment, streams and instruments the text uses. Every tag in the text appears on the drawing, and every tag on the drawing is mentioned in the text.
- Show the internals that are the point of the main unit: the fill and spray distribution of a cooling tower, the trays or packing of a column, the tube bundle or passes of an exchanger, the bed of a reactor.
- Leave out level, analyser and other loops, relief, isolation, standby equipment, chemical dosing and line numbers unless the lesson discusses them, and say so in a one-line note on the sheet.
- No "NOT FOR CONSTRUCTION" stamp; mark vessel levels HH/H/L/LL rather than an NLL label.

Lesson 09's CT-101 drawing is the reference example.

## Site design (switchable)
`src/site.json` picks the design the build uses: `"textbook"` (current) or `"classic"` (the original paper-and-grid design).
- **Textbook** (`tools/textbook.py` + `assets/textbook.css`, EB Garamond in `assets/fonts/`, OFL licence): chapter-style
  openers, § section marks, italic shoulder notes (glossary terms and equation names), equations numbered flush right,
  figures as engraved plates (inline SVG; readers can switch to colour), ruled tables, a Glossary (`terms.html`)
  built from every lesson's `src/side/LNN.json` glossary, and a home page set as a table of contents.
- **Classic**: built by `tools/build.py` alone, byte-for-byte the design as it was on 5 Dec 2026.
- To switch: GitHub → Actions → **Switch site design** → Run workflow → pick the design. Or edit `src/site.json` and run
  `python3 tools/build.py`. A frozen copy of the classic site is also kept on the `design-classic` branch.
- Daily lessons need nothing extra for either design. Glossary terms in `src/side/LNN.json` now also feed the Index of
  Terms, so keep each definition a self-contained sentence.

## Sharpen notes (left margin, required)

`src/side/LNN.json` may hold `"brush": [{"anchor", "topic", "why", "title", "source", "url"}]`. Each note shows the word Sharpen, the topic (linked) and the publisher. It sits in the left margin beside the first paragraph containing `anchor`, and points to a short refresher on a prerequisite the lesson assumes. Use only high-quality, free sources: university course notes or open textbooks from universities, standards bodies, national labs or government agencies, or an earlier ChE Metis lesson (`"url": "L01.html"`). No blogs, vendor marketing or forums. Two to five per lesson (three to five for new lessons); every lesson has them. No Wikipedia or paywalled pages; open every link before adding it.

## Colophon (effort ledger, required fields when available)

The end of each lesson shows a Colophon counted from the lesson itself (equations, figures, terms, words) plus what the run recorded in `src/LNN.meta.json`:
- `"sources_consulted"`: entries in `src/sources/LNN.json`.
- `"fact_check": {"checked": N, "corrected": N, "removed": N}`: the tally from the independent fact-check.
- `"tokens": {"fact_check": N, "input": I, "output": O}`: `fact_check` is the verifier's token usage exactly as the system reports it when the verifier agent finishes (`subagent_tokens`). `input` and `output` are the whole run's totals as measured by the session itself, read by invoking the `explain-usage` skill just before the final build: `input` = input + cacheWrite + cacheRead, `output` = output, from its JSON. The Colophon combines them into one line, "40.4 M AI tokens for the whole run (40.3 M in, 90 k out, including 81,016 for the independent fact-check)"; the session's measurement includes the fact-check agent, so the figures are not added again. Never estimate a token count; leave a field out instead.

## Notes (Thursdays, required format)

Notes are short pieces published on Thursdays in place of the daily lesson: one quick concept, a 3–5 minute
read (about 400–550 words) carried by one figure, with its own page, a Notes list on the home page, `notes.html`, and its own
phone alert. A note is standalone (not tied to the week's lessons) and is fact-checked independently like a
lesson. It has no podcast and no equations, and exactly one figure (below).

- Source: `src/notes/NNN.json` (three-digit number, starting at `N001.json`). Fields:
  `number`, `date`, `title`, `subtitle` (one line: the question the note answers), `tags` (reuse lesson tags),
  `body` (Markdown: the plain explanation in short paragraphs, citations inline as `[1]`), `field` (Markdown:
  one field sign or practical rule, shown in the "On the Plant" box), `figure` (`{"file", "alt", "caption",
  "credit"}`, the file in `src/notes/`), `references` (`[{"text", "url"}]`,
  numbered in order), `sources_consulted`, `fact_check` `{checked, corrected, removed}`, `fact_checked`, and
  `tokens` `{fact_check, input, output}` as for lessons (never estimated; leave out what was not reported).
- `python3 tools/build.py` writes `notes/NNN.html`, `notes.html`, `notes.json` and the home-page section.
- Alerts: the alert service reads `notes.json` and sends each new note once (title "Note N · title"); its
  status shows `note.lastsend` and `note.delivery`.
- Reading time is computed from the text; the page shows sources, the fact-check tally and the token line.
- Figure (one per note, required): it carries the idea, and the caption explains how to read it. Either draw it
  for the note with `tools/figstyle.py` as `src/notes/NNN-fig1.svg` (about 5.4 × 4.6 in, text at least 12 pt so it
  reads on a phone), from data or definitions in a cited credible source, with a credit such as "Drawn for this
  note after <source> [n]"; or use a public-domain image from a government body (for example the US Chemical
  Safety Board, DOE, NIST or NASA), saved in `src/notes/` with a credit naming the agency. Never copy a
  copyrighted figure or photo.
