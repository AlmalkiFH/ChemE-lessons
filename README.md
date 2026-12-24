# ChE Mētis — practical judgment for chemical engineers

Phone-friendly archive of daily chemical-engineering lessons, served by GitHub Pages from the repository root.

Site: https://almalkifh.github.io/ChemE-lessons/

This file covers file layout, formats and build mechanics. What to write (topic and title wording, synopsis, Sharpen-note sources, PFD scope, podcast content) lives in the daily lesson and Thursday Thumb Rule scheduled tasks and is not repeated here.

## Layout

| Path | What |
|---|---|
| `src/LNN.meta.json` | Lesson number, `topic`, `place`, date (YYYY-MM-DD), filter tags, a `synopsis` and a `call`. Required. |
| `src/LNN.email.html` | The lesson's HTML email body, exactly as sent. Converted automatically. |
| `src/LNN.md` | Alternative source: Markdown with `::: eq NAME`, `::: result`, `::: note`, `::: challenge`, `::: sketch` blocks. |
| `src/eqs/LNN.tex` | The lesson's equations in LaTeX, typeset with KaTeX at build time. One block per equation box, in page order: a line `%% EQUATION NAME (n)` followed by the TeX. Top-level `\qquad` splits a block onto separate lines on phones. |
| `src/figs/LNN-attK.png` | Figures. `K` is the zero-based index used by `cid:attK` in the email. |
| `src/anim/LNN-attK.html` | An animated figure that replaces the still `LNN-attK` on the site (optional). |
| `tools/build.py` | Builds `index.html`, `lessons.html`, `lessons/LNN.html`, `lessons.json` and copies figures to `assets/figs/`. |
| `assets/` | Stylesheet, script, icons. |

## Podcast

Each lesson can have a two-voice episode (American English: host `af_heart`, engineer `am_michael`, Kokoro-82M on CPU).

Show name: **ChE Metis** (spoken "Chem-E MEE-tis"). Write it as `Chem-E Metis` in scripts; `render.py` respells it for the voice.

1. Write `src/podcast/LNN.txt`: one turn per line, `HOST: …` or `ENGINEER: …`; `HOST[1.1]: …` sets that turn's speed; `||` inserts a short pause.
2. `bash tools/podcast/get_model.sh` (fetches the model from npm with pinned SHA-256 hashes; cached in `~/.cache/ej-tts`). If it stops on a hash mismatch, skip the audio.
3. `python3 tools/podcast/render.py NN --budget 480` with a 10-minute timeout — repeat until it prints `DONE` (it resumes where it stopped; exit code 3 means run again). Writes `audio/LNN.mp3` and adds `audio` to `src/LNN.meta.json`.
4. Rebuild. The page gets a player.

Audio is ~0.35 MB per minute; GitHub Pages sites are limited to 1 GB, so move older audio elsewhere before `audio/` passes ~700 MB.

## Adding a lesson

1. Save the email body as `src/LNN.email.html` and each inline figure as `src/figs/LNN-attK.png`.
2. Write `src/LNN.meta.json`, e.g. `{"number": 9, "topic": "Cooling-Tower Performance", "place": "cooling", "date": "2026-12-05", "tags": ["Heat transfer", "Economics"], "synopsis": "…"}`.
   **Topic (required):** the lesson's title on the site, a plain subject name (wording rules are in the daily lesson task). The headline title from the email header becomes the subtitle shown under it (a leading "Topic:" part is dropped when it repeats the topic), and the email's one-line subtitle is kept as `dek` for link previews, the podcast feed and the lesson alert. The build warns if it is missing.
   **Synopsis (required):** shown under the title as "Synopsis.—" (wording rules are in the daily lesson task). The build warns if it is missing.
   **Place and call (required):** see "Home page: the plant" below.
   Reuse existing tag names where they fit so the filter chips stay short.
3. Write `src/eqs/LNN.tex` with one TeX block per equation box, same order and names as the email.
   The build stops if the count does not match or any TeX fails to compile; fix the .tex file, never the generated page.
4. Run `python3 tools/build.py` (needs Python `beautifulsoup4` and `markdown` — `pip install --break-system-packages` if missing — plus Node; KaTeX is installed from `tools/package-lock.json` on first run). Fix and rerun until it passes with no warnings; each warning names the source file to fix.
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
- `gloss`: 4–6 less familiar concepts or terms (abbreviations, named methods, jargon), each defined in one plain sentence. The term must appear verbatim in the lesson text; the build places the note beside the paragraph where it first appears (margin on wide screens; on phones, just after that paragraph) and warns if a term is not found.

## Sources consulted

Record every source actually read while researching and fact-checking (web pages, papers, standards, datasets — not search-result snippets), deduplicated by URL, in `src/sources/LNN.json` as `[{"title": ..., "url": ...}, ...]`, and set `"sources_consulted": <count>` in the meta file. The page header then reads "Compiled from N sources consulted · M cited sources · K for further reading", and a collapsed list sits at the end of the lesson. Never estimate or pad the count; if it was not recorded, omit the field.

## Fact-check flag

Lessons that went through the independent fact-check get `"fact_checked": true` in `src/LNN.meta.json`. The page then shows "Independently fact-checked" with the number of cited and further-reading sources under the masthead; older lessons show the source counts only.

## Figures for the site (required)

The email copies of charts are small 14-colour PNGs; never let those be the only version. For every chart or drawing, also save a full-quality **SVG** from the same plotting script as `src/figs/LNN-attK.svg` (same K as the email attachment). Use `tools/figstyle.py` (`import figstyle; figstyle.apply()` then `figstyle.save(fig, path)`) so text stays real text and colours match the site. The build serves the SVG on the site automatically and keeps the PNG for the email.

Do not show the author's name anywhere on the site.

## Animated figures (only when the lesson calls for one)

When a lesson gets one, and what it may show, is in the daily lesson task. Lesson 24's Figure 2 (`src/anim/L24-att1.html`) is the worked example: copy its structure.

- File: `src/anim/LNN-attK.html`, where `attK` is the figure's index in the source. The build puts it in place of the still image, inside the same figure and caption. Keep the still too: `src/figs/LNN-attK.png`, a screenshot of the key moment, is shown to readers without scripts and used in the email copy. Do not keep an SVG with the same name.
- One self-contained fragment: `<div class="anim" id="lNN-root">` holding its own `<style>`, controls, SVG and `<script>`. No libraries, no network calls. Every id starts with `lNN-`; every style rule starts with `.anim`.
- Colours and type come from the site: `var(--ink)`, `var(--ink-2)`, `var(--paper)`, `var(--faint)`, `var(--red)`, EB Garamond, and `light-dark()` for any extra tone, so both themes work.
- The script calculates the motion from the lesson's own numbers and draws any moment from its time value alone, so pausing and dragging always show the same picture.
- Controls: Play/Pause, a slider to move through time and, when there are two cases, two buttons. It runs only while on screen, starts paused for readers who ask for reduced motion, and hides its controls in print.
- The caption area keeps a fixed height, so the drawing never jumps between steps.
- Before publishing, look at it at 360 and 390 px wide, in both themes, at every step, and check that nothing overlaps.

## Basis of the Numbers

A lesson with a calculation may end with an unnumbered `<h2>Basis of the Numbers</h2>` section, after the last numbered section and before References. It needs no other markup.

## Process flow diagrams (required when a lesson has one)

Draw every PFD with the `anthropic-skills:pfd-generator` skill and save its SVG as the lesson's figure 0 (`src/figs/LNN-att0.svg`, with the PNG). Scope and drawing rules are in the daily lesson task. Lesson 09's CT-101 drawing is the reference example.

## Site design (switchable)
`src/site.json` picks the design the build uses: `"textbook"` (current) or `"classic"` (the original paper-and-grid design).
- **Textbook** (`tools/textbook.py` + `assets/textbook.css`, EB Garamond in `assets/fonts/`, OFL licence): chapter-style
  openers, § section marks, italic shoulder notes (glossary terms and equation names), equations numbered flush right,
  figures as engraved plates (inline SVG; readers can switch to colour), ruled tables, a Glossary (`terms.html`)
  built from every lesson's `src/side/LNN.json` glossary, `lessons.html` (every lesson by date) and the plant home page.
- **Classic**: built by `tools/build.py` alone, byte-for-byte the design as it was on 5 Dec 2026.
- To switch: GitHub → Actions → **Switch site design** → Run workflow → pick the design. Or edit `src/site.json` and run
  `python3 tools/build.py`. A frozen copy of the classic site is also kept on the `design-classic` branch.
- Daily lessons need nothing extra for either design. Glossary terms in `src/side/LNN.json` now also feed the Index of
  Terms, so keep each definition a self-contained sentence.

## Home page: the plant (`place` and `call` are required for every lesson)

`index.html` is one permanent drawing of a plant with twelve named places (`tools/plant.py`, `tools/home.py`,
`assets/plant.css`, `assets/plant.js`). Lessons are filed under a place, so a new lesson never needs a new drawing, and
the page keeps the same length however many lessons there are. Every lesson adds two things to `src/LNN.meta.json`:

**`place`**: exactly one of the names below. Pick the place where an engineer would be standing when the problem
happens. If nothing fits, use `control`. A missing or unknown place gives a build warning and falls back to `control`.

| `place` | What belongs there |
|---|---|
| `storage` | Tanks, spheres, cold and pressure storage, loading, static, boil-off |
| `piping` | Pumps, pipes, valves: head, surge, insulation, control valves, pipelines |
| `heat` | Fired heaters, shell-and-tube and air-cooled exchangers, fouling, hot hydrogen service |
| `reactors` | Fixed and fluid beds, stirred tanks, runaway, mixing, electrolysers and fuel cells |
| `distillation` | Columns, trays, packing, reboilers, condensers |
| `gas` | Absorbers, dryers, adsorbers, membranes, separators, carbon capture |
| `solids` | Dryers, filters, crystallisers, powders, dust |
| `compressors` | Compressors, blowers, refrigeration, ejectors, vacuum |
| `steam` | Boilers, turbines, steam traps, condensate, electrical power |
| `cooling` | Cooling towers, water treatment, effluent |
| `control` | Instruments, data, alarms, control strategy, economics, anything site-wide |
| `relief` | Relief valves, blowdown, flares |

**`call`**: the lesson's one judgment question, shown on the home page as "Your call" (one a day, from the newest 40).

```json
"call": {"q": "A plant situation, then: what do you do, or what happens?",
         "options": [{"text": "The tempting move.", "why": "Why it is wrong."},
                     {"text": "The better move.", "right": true, "why": "Why it is right."}]}
```

- Two or three options, exactly one with `"right": true`. Each `why` is one to three short sentences and works alone,
  because the reader sees only the one for the option tapped. The page shuffles the order.
- Ask about a situation, not a definition, and make the wrong option a mistake good engineers do make. The question holds
  every fact needed to answer it, at most about 40 words, and does not give the answer away.
- If acting on the advice has a safety limit (a trip, a high-high level, a carbon monoxide rise), say it in the `why`.
- Use only facts and numbers from the lesson. Write it at the end of the lesson draft, so the independent fact check
  covers it together with the lesson.

The close-up beside the question is chosen from the place, so it needs nothing. Redrawing or adding equipment is a design
change to `tools/plant.py`, made only when asked for. To go back to the previous home page, set `"home": "contents"` in
`src/site.json` and rebuild.

## Home page: how the scene works (only when changing the home page)

- The drawing is in three files: `tools/engrave.py` (pens: vessels, pipes, valves, shade), `tools/equipment.py` (every
  machine), `tools/plant.py` (where each stands, and the round close-ups `LENS`, `LENS_ART`). Draw a machine standing on
  y = 870. Moving parts go in a group from `move()`: they land on the light upper layer, so keep them few.
- One scale per stage, so sizes can be compared. Back stage: giants only, about 9 units to a metre, with people 16 units
  tall (`PEOPLE`). Front stage: machines you can walk up to, about 33 units to a metre, beside the two operators (62 units).
  Something too small even for the front stage goes under a loupe, like the steam trap. Check a new piece against a person.
- What is inside a pipe or vessel: liquid is tan with streaks (`pipe(…, True)`, `stream()`), gas and vapour are pale with loose
  dots (`pipe(…, "gas")`, `vapour()`), air has fine dashes. Never draw a gas in the liquid colour.
- The steam and rain of the cooling towers are small page layers over the drawing (`tools/steam.py`; its `CSS` is pasted into
  `assets/plant.css`). They move by transform and opacity only, so the engraving is never repainted.
- One scene in layers, back to front: sky and sun or moon, title, stars, plant. The title sets behind the plant on scroll.
- The sun follows the reader's clock; in dark mode the moon shows its real phase (`orb` in `assets/plant.js`).
- First visit of a session: a pencil copy of the plant is inked by one sweep (`.first`, `.wipe`, `.wi`, `.nib`). It moves two
  layers and repaints nothing. Keep it that way: animating every line at once dropped it to 15 frames a second on phones.
- From 1180 px wide, choosing a place magnifies the plant (`zoom`); below that the plant scrolls sideways.
- The pipe down the page (`#line`) is calculated from where the sections sit, so sections can change height freely.
  A new section needs nothing unless the pipe should turn at it (`build` in `assets/plant.js`).
- Readers who ask for reduced motion, have no JavaScript, or print get the finished picture without movement.

## Sharpen notes (left margin, required)

`src/side/LNN.json` holds `"brush": [{"anchor", "topic", "why", "title", "source", "url"}]`. Each note shows the word Sharpen, the topic (linked) and the publisher, and sits in the left margin beside the first paragraph containing `anchor` (the build warns if the anchor is not found). An earlier lesson is linked as `"url": "L01.html"`. Which sources qualify and how many notes a lesson gets are in the daily lesson task.

## Colophon (effort ledger, required fields when available)

The end of each lesson shows a Colophon counted from the lesson itself (equations, figures, terms, words) plus what the run recorded in `src/LNN.meta.json`:
- `"sources_consulted"`: entries in `src/sources/LNN.json`.
- `"fact_check": {"checked": N, "corrected": N, "removed": N}`: the tally from the independent fact-check.
- `"tokens": {"fact_check": N, "input": I, "output": O}`: `fact_check` is the verifier's token usage exactly as the system reports it when the verifier agent finishes (`subagent_tokens`). `input` and `output` are the whole run's totals as measured by the session itself, read by invoking the `explain-usage` skill just before the final build: `input` = input + cacheWrite + cacheRead, `output` = output, from its JSON. The Colophon combines them into one line, "40.4 M AI tokens for the whole run (40.3 M in, 90 k out, including 81,016 for the independent fact-check)"; the session's measurement includes the fact-check agent, so the figures are not added again. Never estimate a token count; leave a field out instead.

## Worked calculations (required for every lesson)

Set by the owner on 24 Dec 2026. Where the daily lesson task is looser (it says to work the numbers first and give the equation afterwards as their summary), this section replaces it.

**The rule: arithmetic never goes into sentences.** A reader should see a calculation, not listen to one. Any step where numbers are combined to give a new number (a product, a ratio, a power, a balance, a unit change, a payback) goes into a calculation block. This holds in every section except The Basics and The Puzzle, for rough estimates as much as for exact ones, and inside numbered lists.

- Order: one sentence on what is being worked out; the numbered equation when there is one; the calculation block, with the lesson's own numbers put into that equation; then one or two sentences on what the answer means. The sentences around a block never repeat its arithmetic.
- Prose may still quote inputs, a single result, a measured or cited value, or a comparison ("30 % slower"). A paragraph that needs two or more operators, or the words "times", "divided by" or "multiplying" between numbers, is a calculation: move it.
- Show every step a reader needs to repeat it: each line has a plain label, the numbers put in, the result and its unit. No jumps: a value that appears from nowhere gets its own line, or a label saying where it came from ("solved", "Eq. (7)", "from the map").
- One idea per block, normally two to eight lines. Split a longer one into cases with small headings.
- Example: Lesson 25, First Principles.

Format, in an HTML lesson (`src/LNN.email.html`), as a direct child beside the paragraphs, or inside an `<li>`:

    <div data-calc="L-201 in 10-inch pipe">
    Kinetic energy | \frac{\rho v^2}{2} = \frac{994 \times 2.184^2}{2} = 2{,}370\ \text{Pa}
    ## A small heading, to split cases
    * Pressure drop | 0.0148 \times 7{,}860 \times 2{,}370 \approx 275{,}000\ \text{Pa} = 2.75\ \text{bar}
    </div>

- One line per step: `label | TeX`. `* ` marks the answer, set in bold under a rule. In a Markdown lesson use `::: calc Title` … `:::` with the same lines. Write `&lt;` and `&amp;` in HTML.
- Units go in `\text{}` and may use plain characters: `\text{kg/m³}`, `\text{W/m²·K}`, `\text{°C}`, `\text{µC}`. Labels are plain text; `C_min` becomes a subscript.
- Keep each side of an equals sign short enough for a phone (about 30 characters); lines wrap only at `=`, `+`, `−` and `×`.
- `tools/calc.py` recomputes every line at build time and prints a WARNING when the two sides differ by more than 2 % (a unit change such as Pa to bar is allowed). Fix the number, or show one more digit; never loosen the check. Lines with symbols only are not checked, so put the numbers in.
- The block is not a numbered equation: do not add it to `src/eqs/LNN.tex`. Glossary terms and Sharpen anchors must sit in a paragraph, not in a block.
- Include the blocks in the text given to the independent fact-checker.

## Audience and examples (required for every lesson, Thumb Rule and podcast)

The site is for all chemical engineers, whatever industry they work in. Set by the owner on 24 Dec 2026; where a task's own wording is looser (such as "storage terminals are welcome sometimes"), this section replaces it.

- Do not use tank farms, storage terminals, marine loading, jetties or product storage as the topic, the case, the example, the puzzle, the scenario, the challenge or the field sign. The author's own job is not a source of examples and never shapes the choice of topic.
- Take examples from across the process industries: reactors, columns, exchangers, compressors, dryers, utilities; refining, petrochemicals, chemicals, polymers, pharmaceuticals, food, pulp and paper, power, water. Vary the industry from one piece to the next.
- A vessel or tank may appear as ordinary process equipment (a feed tank, a slurry tank, a reflux drum). A real incident at a storage site may be cited only when no process-plant case shows the point, and then in one sentence.
- Before publishing, search the text for: tank farm, terminal, jetty, berth, ship, marine, loading arm, tank gauging, bullet. Replace each one that is an example.

## Thumb Rules (Thursdays, required format; called Notes until 24 Dec 2026)

Thumb Rules are short pieces, one rule engineers use, what really decides it and where it breaks, published on Thursdays in place of the daily lesson, with their own page, the latest one on the home page, `notes.html` and their own phone alert. Readers see the name Thumb Rules everywhere; files, addresses, field names and code keep `note`, so old links and the alert service go on working. What a Thumb Rule contains and how it is written and fact-checked are in the Thursday task; `src/notes/N001.json` is the worked example.

- Source: `src/notes/NNN.json` (three-digit number, starting at `N001.json`). Fields: `number`, `date`, `title`, `rule` (required, see below), `subtitle` (not shown on the pages; used only for link previews and search results), `teaser` (the phone alert's one line, at most 70 characters; falls back to the subtitle's first clause), `tags`, `body` (Markdown, citations inline as `[1]`), `field` (Markdown, shown in the "On the Plant" box), `figure` (`{"file", "alt", "caption", "credit"}`, the file in `src/notes/`), `references` (`[{"text", "url"}]`, numbered in order), `sources_consulted`, `fact_check` `{checked, corrected, removed}`, `fact_checked`, and `tokens` `{fact_check, input, output}` as for lessons (never estimated; leave out what was not reported).
- `rule`: `{"text", "condition", "breaks", "scale"}`, shown as the card at the top of the page; the list shows `text` and the ruler, the home page shows the ruler. `text` is the rule in one sentence, `condition` the physical condition that really decides the outcome, and what the rule's number stands in for (the flash point stands in for a vapour mix between the LEL and the UEL), `breaks` when the number stops standing for that condition. Every statement and number in it must also be supported in the cited body, caption or field text.
- `rule.scale` draws the ruler: `{"label": "what is measured, with its unit", "min", "max", "marks": [the rule's one to three limits], "zones": [{"to", "kind", "label"}]}`. Zones run from `min` to `max` in order and the last one ends at `max` (the build stops otherwise). `kind`: `good` (solid: keep it here), `bad` (hatched: avoid), `mid` (blank: neither). Labels: at most three words (four in a wide zone). Choose `min` and `max` so that a tenth of the range is a round number, because the ruler has ten large divisions, or give `step` (the size of a large division). A mark can be `{"at", "note"}` to show under the number the real quantity it stands for (30 % glycol: −14 °C). Never label a zone in a way that promises safety the condition does not give. A zone under 18 % of the range has its label starting at its left edge, so leave room beside it.
- `revised` (date, shown beside the publication date) and `correction` (one plain paragraph shown after the references): add both when a published page is corrected.
- Figure: drawn with `tools/figstyle.py` as `src/notes/NNN-fig1.svg`, or a public-domain image saved in `src/notes/`.
- `python3 tools/build.py` writes `notes/NNN.html`, `notes.html`, `notes.json` and the home-page section. Reading time is computed from the text; the page shows sources, the fact-check tally and the token line.
- Alerts: the alert service reads `notes.json` and sends each new note once (title "Thumb Rule N · <subject>", the part of the title before a colon; body: the teaser and read time); its status shows `note.lastsend` and `note.delivery`.
