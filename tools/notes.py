"""Thumb Rules (called Notes until 24 Dec 2026; files, URLs and code keep that name): short Thursday pieces,
one rule engineers use, what really decides it and where it breaks, published beside the lessons.

Source: src/notes/NNN.json (three-digit number), one file per note:
  {
    "number": 1, "date": "YYYY-MM-DD",
    "title": "...", "subtitle": "one line; not shown on the site, used for link previews",
    "rule": {"text": "the rule in one sentence", "condition": "the physical condition that really decides it, and what the rule's number stands in for", "breaks": "when that number stops standing for it",
             "scale": {"label": "what is measured, unit", "min": 0, "max": 100, "marks": [30, 60],
                       "zones": [{"to": 30, "kind": "bad|mid|good", "label": "too little"}, ...]}},   # drawn as the ruler
    "tags": ["Fluid mechanics"],
    "body": "Markdown. The plain explanation, in short paragraphs; cite sources inline as [1], [2].",
    "field": "Markdown. One field sign or practical rule to notice or apply on a plant.",
    "figure": {"file": "N001-fig1.svg", "alt": "...", "caption": "Markdown, may cite [n]", "credit": "Drawn after ... [2]"},
    "references": [{"text": "Author/publisher. Title. Year.", "url": "https://..."}],
    "sources_consulted": 7,
    "fact_check": {"checked": 12, "corrected": 1, "removed": 0},
    "fact_checked": true,
    "tokens": {"fact_check": 40000, "input": 0, "output": 0}
  }
Output: notes/NNN.html, notes.html (all thumb rules), notes.json (for the alert service), and the Notes
section on the home page (see textbook.home_page).
"""
import json
import re

import markdown

import textbook as TB

e = TB.e
WPM = 230


def load(B):
    d = B.SRC / "notes"
    out = []
    for f in sorted(d.glob("N[0-9][0-9][0-9].json")) if d.exists() else []:
        n = json.loads(f.read_text())
        words = len(re.findall(r"\w+", " ".join([n.get("body", ""), n.get("field", ""), (n.get("figure") or {}).get("caption", "")])))
        n["read_min"] = max(2, round(words / WPM))
        n["date_human"] = B.human_date(n["date"])
        rule = n.get("rule") or {}
        if not all(rule.get(k) for k in ("text", "condition", "breaks", "scale")):
            raise SystemExit(f'{f.name}: "rule" needs text, condition, breaks and scale (see README, Thumb Rules)')
        n["href"] = f"notes/N{n['number']:03d}.html"
        out.append(n)
    return sorted(out, key=lambda n: n["number"])


def md(text, refs):
    h = markdown.markdown(text or "", extensions=["extra", "sane_lists"])
    def cite(m):
        k = int(m.group(1))
        return f'<a class="cite" href="#nref-{k}">{k}</a>' if 1 <= k <= refs else m.group(0)
    h = re.sub(r"\[(\d+)\]", cite, h)
    return h.replace('</a><a class="cite"', '</a><span class="cite-sep">,</span><a class="cite"')


def figure_html(n, B, refs):
    """One figure: an SVG drawn for the note (inlined as a plate, like lesson figures) or a credited image file."""
    f = n.get("figure")
    if not f or not f.get("file"):
        return ""
    src = B.SRC / "notes" / f["file"]
    if not src.exists():
        raise SystemExit(f"Note {n['number']}: figure file {src} not found")
    if src.suffix == ".svg":
        svg = src.read_text()
        svg = re.sub(r"<\?xml[^>]*>|<!DOCTYPE[^>]*>|<!--.*?-->", "", svg, flags=re.S)
        p = f"N{n['number']}f-"
        svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', svg)
        svg = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", svg)
        svg = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', svg)
        svg = re.sub(r"<svg\b", f'<svg role="img" aria-label="{e(f.get("alt", ""))}"', svg, count=1)
        art = f'<div class="plate" tabindex="0">{svg}</div>'
    else:
        out = B.ROOT / "assets" / "notes"
        out.mkdir(parents=True, exist_ok=True)
        (out / src.name).write_bytes(src.read_bytes())
        art = f'<div class="plate"><img src="../assets/notes/{e(src.name)}" alt="{e(f.get("alt", ""))}" loading="lazy"></div>'
    cap = re.sub(r"^<p>|</p>$", "", md(f.get("caption", ""), refs).strip())
    credit = re.sub(r"^<p>|</p>$", "", md(f.get("credit", ""), refs).strip())
    return (f'<figure>{art}<figcaption><span class="figno">Fig. 1.</span>—{cap}'
            + (f' <span class="fig-credit">{credit}</span>' if credit else "") + "</figcaption></figure>")


def nb(t):
    """Escape, and keep a number with its unit."""
    return re.sub(r"(\d) (%|°C)", "\\1\u00a0\\2", e(t))


def ruler(n):
    """The rule drawn on a ruler: one scale, the safe stretch solid, the bad one hatched, the limits numbered."""
    s = n["rule"]["scale"]
    lo, hi = s["min"], s["max"]
    pc = lambda v: round((v - lo) / (hi - lo) * 100, 2)
    num = lambda v: f"{v:g}".replace("-", "\u2212")
    a, zones, words = lo, "", []
    for z in s["zones"]:
        if z["kind"] not in ("good", "mid", "bad") or z["to"] <= a:
            raise SystemExit(f"Thumb Rule {n['number']}: bad ruler zone {z}")
        w = pc(z["to"]) - pc(a)
        zones += (f'<span class="rz {z["kind"]}{" slim" if w < 18 else ""}" style="left:{pc(a)}%;width:{w:.2f}%">'
                  f'<b>{e(z["label"])}</b><i></i></span>')
        words.append(f"{num(a)} to {num(z['to'])}: {z['label']}")
        a = z["to"]
    if a != hi:
        raise SystemExit(f"Thumb Rule {n['number']}: the ruler's zones must end at its max")
    M = [m if isinstance(m, dict) else {"at": m} for m in s["marks"]]
    marks = "".join(f'<span class="rm" style="left:{pc(m["at"])}%">{num(m["at"])}' + (f'<small>{e(m["note"])}</small>' if m.get("note") else "") + "</span>" for m in M)
    noted = any(m.get("note") for m in M)
    words += [f"{num(m['at'])}: {m['note']}" for m in M if m.get("note")]
    major = (s.get("step") or (hi - lo) / 10) / (hi - lo) * 100          # large divisions; five small ones in each
    return (f'<span class="ruler" role="img" aria-label="{e(s["label"])}. {e("; ".join(words))}.">'
            f'<span class="rb">{zones}<span class="rt" style="--maj:{major:.3f}%"></span></span><span class="rn{" noted" if noted else ""}">{marks}</span>'
            f'<span class="rl">{e(s["label"])}</span></span>')


def rule_card(n):
    r = n["rule"]
    return (f'<section class="rule-card" aria-label="The rule"><p class="rc-label">The Rule</p><p class="rc-text">{nb(r["text"])}</p>{ruler(n)}'
            f'<dl><div><dt>What really decides it</dt><dd>{nb(r["condition"])}</dd></div><div><dt>Where it breaks</dt><dd>{nb(r["breaks"])}</dd></div></dl></section>')


def note_page(n, prev_n, next_n, B):
    refs = n.get("references") or []
    body = md(n.get("body"), len(refs))
    fig = figure_html(n, B, len(refs))
    if fig:                                   # after the paragraph that first mentions the figure, else after the body
        m = re.search(r"<p>(?:(?!</p>).)*Figure 1(?:(?!</p>).)*</p>", body, flags=re.S)
        body = body[:m.end()] + fig + body[m.end():] if m else body + fig
    body = re.sub(r"<p>", '<p class="opening">', body, count=1)
    field = md(n.get("field"), len(refs))
    ref_html = "".join(
        f'<p id="nref-{i}">[{i}] {e(r["text"])} <a href="{e(r["url"])}" target="_blank" rel="noopener noreferrer">{e(r["url"])}</a></p>'
        for i, r in enumerate(refs, 1))
    fc = n.get("fact_check") or {}
    tok = n.get("tokens") or {}
    bits = []
    if n.get("sources_consulted"):
        bits.append(f'<span class="num">{n["sources_consulted"]}</span> sources read')
    if refs:
        bits.append(f'<span class="num">{len(refs)}</span> cited')
    if fc.get("checked"):
        extra = [f'<span class="num">{fc[k]}</span> {k}' for k in ("corrected", "removed") if fc.get(k)]
        bits.append(f'<span class="num">{fc["checked"]}</span> claims fact-checked' + (" (" + ", ".join(extra) + ")" if extra else ""))
    if tok.get("input") and tok.get("output"):
        def short(v):
            return f"{v / 1e6:.1f} M" if v >= 1e6 else f"{v / 1e3:.0f} k" if v >= 1e4 else f"{v:,}"
        t = (f'<span class="num">{short(tok["input"] + tok["output"])}</span> AI tokens for the whole run (<span class="num">{short(tok["input"])}</span> in, '
             f'<span class="num">{short(tok["output"])}</span> out')
        t += f', including <span class="num">{tok["fact_check"]:,}</span> for the independent fact-check)' if tok.get("fact_check") else ")"
        bits.append(t)
    elif tok.get("fact_check"):
        bits.append(f'<span class="num">{tok["fact_check"]:,}</span> AI tokens spent on the independent fact-check')
    prov = ('<span class="pv-check">Independently fact-checked</span><span class="pv-sep">·</span>' if n.get("fact_checked") else "") + \
        f'{n["date_human"]}{", revised " + B.human_date(n["revised"]) if n.get("revised") and n["revised"] != n["date"] else ""} · About {n["read_min"]} minutes to read'
    nav = ""
    if prev_n or next_n:
        nav = '<nav class="prevnext">' + (
            f'<a class="pn prev" href="N{prev_n["number"]:03d}.html"><small>Previous rule</small>{e(prev_n["title"])}</a>' if prev_n else "<span></span>") + (
            f'<a class="pn next" href="N{next_n["number"]:03d}.html"><small>Next rule</small>{e(next_n["title"])}</a>' if next_n else "<span></span>") + "</nav>"
    desc = n.get("subtitle") or n["title"]
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Thumb Rule {n['number']}: {e(n['title'])} — {B.SITE_TITLE}</title>
<meta name="description" content="{e(desc)}">
{TB.og(f"Thumb Rule {n['number']}: {n['title']}", desc, n['href'], B)}
{TB.HEAD_LINKS.format(r='../')}
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/textbook.css">
</head>
<body class="page note" data-note="{n['number']}">
{TB.topbar('../index.html', '', f"Thumb Rule {n['number']}", current='notes.html')}
<article class="book">
<header class="opener"><p class="lesson-no">Thumb Rule {n['number']}</p><h1>{e(n['title'])}</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="provenance">{prov}</p>
{TB.PDF_BTN}</header>
{rule_card(n)}
<main class="prose note-body">{body}
<aside class="box field"><div class="box-label">On the Plant</div>{field}</aside>
<h2 id="references"><span class="sectitle">References</span></h2>{ref_html}
{f'<p class="correction"><b>Correction.</b> {nb(n["correction"])}</p>' if n.get("correction") else ""}
<p class="colophon"><b>Colophon</b><br>{" · ".join(bits)}</p>
</main>
{nav}
<footer class="site-foot"><a href="../lessons.html">Lessons</a> · <a href="../notes.html">All Thumb Rules</a> · <a href="../terms.html">Glossary</a> · <a href="../about.html">About</a><br>Not engineering advice for a specific plant.</footer>
</article>
<script src="../assets/app.js" defer></script>
</body>
</html>
"""


def row(n, root=""):
    return (f'<li class="rule-row"><a href="{root}{n["href"]}"><span class="rr-no" aria-hidden="true">{n["number"]}</span>'
            f'<span class="rr-body"><span class="rr-title">{e(alert_title(n["title"]))}</span>'
            f'<span class="rr-text">{nb(n["rule"]["text"])}</span>{ruler(n)}'
            f'<span class="rr-meta">{e(n["date_human"].rsplit(" ", 1)[0])} · {n["read_min"]} min read</span></span></a></li>')


def home_section(notes, k=3):
    if not notes:
        return ""
    latest = sorted(notes, key=lambda n: -n["number"])[:k]
    more = f'<p class="notes-more"><a href="notes.html">All {len(notes)} Thumb Rules</a></p>' if len(notes) > k else ""
    return ('<section class="home-notes" aria-label="Thumb Rules"><div class="toc-head"><h2>Thumb Rules</h2></div>'
            f'<ul class="rule-list">{"".join(row(n) for n in latest)}</ul>{more}</section>')


def index_page(notes, B):
    rows = "".join(row(n) for n in sorted(notes, key=lambda n: -n["number"]))
    desc = "One rule engineers use, what really decides it, and where it breaks. A new one every Thursday."
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Thumb Rules — {B.SITE_TITLE}</title>
<meta name="description" content="{e(desc)}">
{TB.og("Thumb Rules — ChE Mētis", desc, "notes.html", B)}
{TB.HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="page notes-index">
{TB.topbar('index.html', '', 'Thumb Rules', current='notes.html')}
<article class="book">
<header class="opener"><p class="lesson-no">Thursdays</p><h1>Thumb Rules</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">{e(desc)}</p></header>
<main class="prose"><ul class="rule-list">{rows}</ul></main>
<footer class="site-foot"><a href="lessons.html">Lessons</a> · <a href="terms.html">Glossary</a> · <a href="about.html">About</a> · <a href="changelog.html">Changelog</a></footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


def alert_title(title, limit=40):
    """Phone-alert title: the subject before the colon ("Flash Point"), or the whole title when it is short."""
    head = title.split(":", 1)[0].strip()
    return head if ":" in title and len(head) <= limit else title


def alert_teaser(sub, limit=70):
    """Fallback alert line when a note has no "teaser": the subtitle's first clause, cut at a word."""
    t = re.split(r"(?<=[.!?])\s|[,;]\s", (sub or "").strip())[0].rstrip(" .;:,")
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return t + ("" if t.endswith(("?", "!", "…")) else ".")


def build(B, ROOT):
    """Write every note page, notes.html and notes.json. Returns the notes (for the home page and sitemap)."""
    notes = load(B)
    out = ROOT / "notes"
    out.mkdir(exist_ok=True)
    for i, n in enumerate(notes):
        (out / f"N{n['number']:03d}.html").write_text(
            note_page(n, notes[i - 1] if i else None, notes[i + 1] if i + 1 < len(notes) else None, B))
    (ROOT / "notes.html").write_text(index_page(notes, B))
    (ROOT / "notes.json").write_text(json.dumps(
        [{**{k: n.get(k) for k in ("number", "date", "date_human", "title", "subtitle", "read_min", "tags")},
          "rule": n["rule"], "alert_title": alert_title(n["title"]), "teaser": n.get("teaser") or alert_teaser(n.get("subtitle", ""))}
         for n in notes],
        ensure_ascii=False, indent=1))
    return notes
