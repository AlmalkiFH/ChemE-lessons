"""Textbook design for ChE Mētis (src/site.json: {"design": "textbook"}).

Renders lesson, home, changelog and index-of-terms pages in the style of a traditional engineering
textbook: EB Garamond type, chapter-style openers, section marks, italic shoulder notes, equations numbered
flush right, engraved plates, ruled tables. It reuses build.py's data and helpers and keeps every
element the site script relies on (topbar ids, contents links for the section spy, player, alert bell,
card data attributes for search and filters), so all site features work in both designs.
The classic design is untouched: set "design": "classic" and rebuild to return to it.
"""
import html
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

e = html.escape
HEAD_LINKS = """<meta name="theme-color" content="#F5EFDF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1C1813" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="{r}manifest.webmanifest">
<link rel="icon" href="{r}assets/favicon-64.png">
<link rel="apple-touch-icon" href="{r}assets/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="ChE Mētis">
<link rel="preload" href="{r}assets/fonts/eb-garamond.woff2" as="font" type="font/woff2" crossorigin>"""


def roman(n):
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
                 (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s
            n -= v
    return out


def og(title, desc, url, B):
    return (f'<meta property="og:type" content="article"><meta property="og:site_name" content="ChE Mētis">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{e(B.SITE_URL + url)}">'
            f'<meta property="og:image" content="{e(B.SITE_URL)}assets/icon-512.png">'
            f'<meta name="twitter:card" content="summary">')


PUSH = {}  # set by build.py: worker_url, vapid_public

BELL = ('<svg width="17" height="17" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round">'
        '<path class="bell-body" d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.6 1.8H4.4z"/><path d="M10 20.6a2.1 2.1 0 0 0 4 0" stroke-linecap="round"/>'
        '<path class="bell-slash" d="M4 4l16 16" stroke-linecap="round"/></svg>')


def bell():
    if not (PUSH.get("worker_url") and PUSH.get("vapid_public")):
        return ""
    return (f'<span class="bell-wrap"><button id="bell" class="tb-btn bell" type="button" hidden aria-haspopup="dialog" aria-expanded="false" '
            f'aria-label="Lesson alerts" data-url="{e(PUSH["worker_url"])}" data-key="{e(PUSH["vapid_public"])}">{BELL}</button>'
            '<span id="bell-pop" class="bell-pop" role="dialog" aria-label="Lesson alerts" hidden></span></span>')


def greek_safe(html_text):
    return re.sub(r"([\u0370-\u03FF]+)", r'<span class="nt">\1</span>', html_text)


def topbar(home, tag, sec, extra="", pct=False):
    return (f'<nav class="topbar"><a href="{home}" class="brand" aria-label="ChE Mētis home"><span class="mini-tiles" aria-hidden="true">'
            f'<span class="mt mt-c">C</span><span class="mt mt-he">He</span></span><span>ChE Mētis</span></a>'
            f'<span class="tb-no">' + (f'<span class="tb-tag">{tag}</span>' if tag else '') + f'<span class="tb-sec" id="tb-sec">{greek_safe(sec)}</span></span>'
            + ('<span class="tb-pct" id="tb-pct" aria-hidden="true">0%</span>' if pct else "")
            + extra + bell() +
            '<button id="theme" class="tb-btn" aria-label="Toggle dark mode"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">'
            '<circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/>'
            '</svg></button></nav>')


def colophon(meta, body):
    """The work behind the lesson, counted from the lesson itself and from what the run recorded in meta.json.
    Nothing here is estimated: a figure that was not recorded is simply left out."""
    from bs4 import BeautifulSoup as BS
    soup = BS(body, "html.parser")
    prose = BS(body, "html.parser")
    for x in prose.select("aside, .eq, figure, table, h2, h3"):
        x.decompose()
    words = len(prose.get_text(" ").split())
    eqs = len(soup.select("div.eq"))
    figs = len(soup.select("figure"))
    terms = len(soup.select("aside.gloss:not(.eqnote)"))
    refs, further, _ = meta.get("_sources", (0, 0, None))
    fc = meta.get("fact_check") or {}
    tok = meta.get("tokens") or {}
    n = lambda v: f'<span class="num">{v:,}</span>'
    bits = []
    if meta.get("sources_consulted"):
        bits.append(f"{n(meta['sources_consulted'])} sources read")
    if refs:
        bits.append(f"{n(refs)} cited")
    if fc.get("checked"):
        t = f"{n(fc['checked'])} claims fact-checked"
        extra = [f"{n(fc[k])} {w}" for k, w in (("corrected", "corrected"), ("removed", "removed")) if fc.get(k)]
        bits.append(t + (" (" + ", ".join(extra) + ")" if extra else ""))
    bits += [f"{n(eqs)} equations", f"{n(figs)} figures", f"{n(terms)} terms defined", f"{n(words)} words"]
    if tok.get("total"):
        bits.append(f"{n(tok['total'])} AI tokens to research, write and check")
    elif tok.get("fact_check"):
        bits.append(f"{n(tok['fact_check'])} AI tokens spent on the independent fact-check")
    return f'<p class="colophon"><b>Colophon</b><br>{" · ".join(bits)}</p>'


def tb_player(meta, B):
    """A one-line episode player: play button, 'Listen', a hairline progress rule, time, speed."""
    a = meta.get("audio")
    if not a:
        return ""
    return (f'<div class="ep" role="group" aria-label="Listen to this lesson">'
            '<button class="ep-play" type="button" aria-label="Play the episode">'
            '<svg viewBox="0 0 12 12" aria-hidden="true"><path class="i-play" d="M3 1.6v8.8L10.2 6z"/>'
            '<path class="i-pause" d="M2.6 1.8h2.4v8.4H2.6zM7 1.8h2.4v8.4H7z"/></svg></button>'
            '<span class="ep-label">Listen</span>'
            '<span class="ep-bar" role="slider" tabindex="0" aria-label="Position in the episode" aria-valuemin="0" '
            f'aria-valuemax="{int(a["seconds"])}" aria-valuenow="0"><span class="ep-fill"></span></span>'
            f'<span class="ep-time">{B.mmss(a["seconds"])}</span>'
            '<button class="rate" type="button" aria-label="Playback speed">1×</button>'
            f'<audio id="ep" preload="none" src="../{a["file"]}"></audio></div>')


# ------------------------------------------------------------------ lesson body
def transform_body(body, num, ROOT):
    """Section marks, equation numbers and shoulder notes, engraved plates, roman table numbers,
    textbook box names, prose 'where' lists, citation superscripts, drop cap."""
    s = BeautifulSoup(body, "html.parser")
    contents = []
    for h in s.find_all("h2"):
        raw = h.get_text(" ", strip=True)
        m = re.match(r"^\s*(\d+)[.)]?\s*(?:·\s*)?(.*)$", raw)
        no, txt = (m.group(1), m.group(2)) if m else (None, raw)
        h.clear()
        if no:
            t = s.new_tag("span", attrs={"class": "secno"}); t.string = f"§ {no}"; h.append(t)
        t = s.new_tag("span", attrs={"class": "sectitle"}); t.string = txt; h.append(t)
        contents.append((h.get("id"), txt, no))

    for name in s.select("div.eq-name"):
        raw = name.get_text(" ", strip=True)
        m = re.match(r"^(.*?)\s*\((\d+[a-z]?)\)\s*$", raw)
        label, no = (m.group(1), m.group(2)) if m else (raw, None)
        eq = name.find_next_sibling("div", class_="eq")
        note = s.new_tag("aside", attrs={"class": "gloss eqnote"})
        # capitalise each word's first letter only (str.title() would turn "Poisson's" into "Poisson'S")
        words = " ".join(w[:1].upper() + w[1:] for w in label.lower().split())
        for w in (" Of ", " And ", " The ", " In ", " To ", " At ", " For ", " Vs "):
            words = words.replace(w, w.lower())
        note.string = words
        name.replace_with(note)
        if eq is not None and no:
            first = eq.select_one(".eq-line")
            t = s.new_tag("span", attrs={"class": "eqno"}); t.string = f"({no})"
            (first or eq).append(t)

    for w in s.select(".where"):
        rows = w.select(".w-row")
        for k, r in enumerate(rows):
            sym, dfn, unit = r.select_one(".w-sym"), r.select_one(".w-def"), r.select_one(".w-unit")
            u = unit.extract().get_text(" ", strip=True) if unit else ""
            u = u[1:-1].strip() if u.startswith("[") and u.endswith("]") else u.strip()  # drop only the wrapping [ ], keep brackets inside the unit
            if sym:
                sym.append(" = ")
            if dfn:
                dfn.string = dfn.get_text(" ", strip=True).rstrip(" ,;.")
            if u and u not in ("-", "–", "—", "1"):
                t = s.new_tag("span", attrs={"class": "w-unit"}); t.string = ", " + u
                if dfn:
                    dfn.insert_after(t)
                else:
                    r.append(t)
            r.append("." if k == len(rows) - 1 else ";")

    for k, fig in enumerate(s.find_all("figure")):
        img = fig.find("img")
        if img is not None:
            rel = re.sub(r"\?.*$", "", img.get("src", "")).replace("../", "")
            name = Path(rel).name
            svgp = next((p for p in (ROOT / "src/figs" / re.sub(r"\.png$", ".svg", name),
                                      ROOT / re.sub(r"\.png$", ".svg", rel)) if p.exists()), None)
            if svgp is not None:
                svg = svgp.read_text()
                svg = re.sub(r"<\?xml[^>]*>|<!DOCTYPE[^>]*>|<!--.*?-->", "", svg, flags=re.S)
                p = f"L{num}f{k}-"
                svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', svg)
                svg = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", svg)
                svg = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', svg)
                svg = re.sub(r"<svg\b", f'<svg role="img" aria-label="{e(img.get("alt", ""))}"', svg, count=1)
                img.replace_with(BeautifulSoup(f'<div class="plate" tabindex="0">{svg}</div>', "html.parser"))
            else:
                wrap = s.new_tag("div", attrs={"class": "plate"})
                img.wrap(wrap)
        cap = fig.find("figcaption")
        if cap is not None:
            t = cap.get_text(" ", strip=True)
            m = re.match(r"^\s*FIG(?:URE)?\.?\s+(\d+)\s*[.:—–-]?\s*(.*)$", t, re.I)
            if m:
                cap.clear()
                b = s.new_tag("span", attrs={"class": "figno"}); b.string = f"Fig. {m.group(1)}."
                cap.append(b); cap.append("—" + m.group(2))

    for tc in s.select("p.table-caption"):
        t = tc.get_text(" ", strip=True)
        m = re.match(r"^\s*Table\s+(\d+)\s*[.:—–-]?\s*(.*)$", t, re.I)
        if m:
            tc.clear()
            b = s.new_tag("span", attrs={"class": "tabno"}); b.string = f"Table {roman(int(m.group(1)))}."
            tc.append(b); tc.append(" " + m.group(2))

    for box in s.select("aside.box"):
        lab = box.select_one(".box-label")
        kind = [c for c in box.get("class", []) if c != "box"]
        if lab is not None and kind:
            lab.string = {"result": "Result", "note": "Note", "challenge": "Exercise for the Reader"}.get(kind[0], lab.get_text())

    h = s.find("h2")
    if h is not None:
        p = h.find_next_sibling("p")
        if p is not None:
            p["class"] = p.get("class", []) + ["opening"]

    out = str(s)
    out = re.sub(r'\[(<a class="cite"[^>]*>[^<]+</a>)\]', r"\1", out)
    out = re.sub(r"(</a>)\s*(?=<a class=\"cite\")", r'\1<span class="cite-sep">,</span>', out)
    return out, contents


# ------------------------------------------------------------------ lesson page
def lesson_page(meta, body, prev_l, next_l, B):
    body, toc = B.add_ids_and_toc(body)
    n = meta["number"]
    body, contents = transform_body(body, n, B.ROOT)
    kicker = re.sub(r"\s*·\s*lesson\s*\d+\s*$", "", meta.get("kicker", ""), flags=re.I)
    area = kicker.split("·")[0].strip().title() if kicker else ""
    area = area.replace(" And ", " and ").replace(" Of ", " of ").replace(" & ", " & ")
    toc_spy = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    contents_html = "".join(f'<li><a href="#{i}">{("§ " + no + " ") if no else ""}{e(t)}</a></li>' for i, t, no in contents)
    prov = B.provenance(meta)
    facts = [f'Published {e(meta["date_human"])}', f'About {meta.get("read_min", 14)} minutes to read']
    nav = []
    if prev_l:
        nav.append(f'<a class="pn prev" href="L{prev_l["number"]:02d}.html"><span>← Lesson {roman(prev_l["number"])}</span>{e(prev_l["title"])}</a>')
    else:
        nav.append("<span></span>")
    if next_l:
        nav.append(f'<a class="pn next" href="L{next_l["number"]:02d}.html"><span>Lesson {roman(next_l["number"])} →</span>{e(next_l["title"])}</a>')
    else:
        nav.append("<span></span>")
    syn = (meta.get("synopsis") or "").strip()
    synopsis_html = f'<p class="synopsis"><b>Synopsis.</b>—{e(syn)}</p>\n' if syn else ""
    plates = '<button id="plates" class="tb-btn plates-btn" type="button" aria-pressed="true" title="Show figures engraved or in colour">Plates</button>'
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Lesson {n:02d} — {e(meta['title'])}</title>
<meta name="description" content="{e(meta.get('subtitle', ''))}">
{og(f"Lesson {n:02d} — {meta['title']}", meta.get('subtitle', ''), f"lessons/L{n:02d}.html", B)}
{HEAD_LINKS.format(r='../')}
<link rel="stylesheet" href="../assets/katex/katex.min.css">
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/textbook.css">
</head>
<body class="lesson ink" data-lesson="{n}">
<div id="pipe" aria-hidden="true"><div id="progress" class="fluid"></div></div>
{topbar('../index.html', f'L{n:02d}', e(meta['title']), plates, pct=True)}
<article class="book">
<header class="opener">
<p class="lesson-no">Lesson {roman(n)}</p>
<p class="area">{e(area)}</p>
<h1>{e(meta['title'])}</h1>
<p class="dek-sub">{e(meta.get('subtitle', ''))}</p>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
{synopsis_html}<p class="facts">{" · ".join(facts)}</p>
{prov}
{tb_player(meta, B)}
</header>
<details class="contents" open><summary>Contents</summary><ol>{contents_html}</ol></details>
<main class="prose">
<details class="toc" hidden><summary>Contents</summary><ol>{toc_spy}</ol></details>
{body}
</main>
{B.consulted_list(meta)}
{colophon(meta, body)}
<nav class="prevnext">{''.join(nav)}</nav>
<footer class="site-foot"><a href="../index.html">Contents of all lessons</a> · <a href="../terms.html">Index of terms</a> · <a href="../about.html">About</a> · <a href="../changelog.html">Changelog</a></footer>
</article>
<script src="../assets/app.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ home: title page + table of contents
def home_page(index, B):
    tags = sorted({t for m in index for t in (m.get("tags") or [])})
    chips = "".join(f'<button class="chip" data-tag="{e(t)}">{e(t)}</button>' for t in tags)
    terms = gloss_terms(B)
    by_n = {}
    for t in terms:
        by_n.setdefault(t["n"], []).append(t["term"].lower())
    rows, month = [], None
    for m in sorted(index, key=lambda x: -x["number"]):
        mo = B.human_date(m["date"]).split(" ", 1)[1]
        if mo != month:
            month = mo
            rows.append(f'<li class="month" aria-hidden="true">{e(mo)}</li>')
        a = m.get("audio")
        text = " ".join([m["title"], m.get("subtitle") or "", m.get("kicker") or "", " ".join(m.get("tags") or []),
                         " ".join(by_n.get(m["number"], []))]).lower()
        rows.append(
            f'<li class="card" data-n="{m["number"]}" data-tags="{e("|".join(m.get("tags") or []))}" data-text="{e(text)}">'
            f'<a href="lessons/L{m["number"]:02d}.html"><span class="cno">{roman(m["number"])}.</span>'
            f'<span class="ctitle">{e(m["title"])}<span class="read-mark"> read</span></span>'
            f'<span class="lead" aria-hidden="true"></span>'
            f'<span class="cmeta">{e(m["date_human"].rsplit(" ", 1)[0])} · {m.get("read_min") or 14} min read</span>'
            '</a></li>')
    n = len(index)
    eps = sum(1 for m in index if m.get("audio"))
    latest = max(index, key=lambda m: m["number"]) if index else None
    desc = "Practical judgment for chemical engineers, one real problem at a time: first principles, the numbers, the money and the judgment calls."
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{B.SITE_TITLE}</title>
<meta name="description" content="{e(desc)}">
{og(B.SITE_TITLE, desc, "", B)}
{HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="home">
{topbar('index.html', '', f'<span class="tb-ed" id="tb-ed"></span>')}
<article class="book">
<header class="titlepage">
<div class="el-tiles" role="img" aria-label="ChE spelled with two periodic-table tiles: carbon, atomic number 6, atomic weight 12.011; helium, atomic number 2, atomic weight 4.0026"><div class="el el-c" title="Carbon · group 14, period 2 · [He] 2s² 2p²"><span class="z">6</span><span class="sym">C</span><span class="nm">Carbon</span><span class="aw">12.011</span></div><div class="el el-he" title="Helium · group 18, period 1 · 1s²"><span class="z">2</span><span class="sym">He</span><span class="nm">Helium</span><span class="aw">4.0026</span></div></div>
<h1>ChE Mētis</h1>
<p class="tp-greek" lang="grc" title="mētis: practical wisdom, the skill that comes from experience">μῆτις</p>
<p class="tp-sub">Practical Judgment for Chemical Engineers</p>
<p class="tp-about"><a href="about.html">About this site</a></p>
</header>
<main class="home-main">
<div class="toc-head"><h2>Contents</h2><input id="q" type="search" placeholder="Search lessons and terms" aria-label="Search lessons and terms" autocomplete="off"></div>
<div class="chips"><button class="chip on" data-tag="">All</button>{chips}</div>
<ol class="cards" reversed>{''.join(rows)}</ol>
<p id="empty" class="empty" hidden>No lessons match.</p>
</main>
<footer class="site-foot"><a href="about.html">About</a> · <a href="terms.html">Index of terms</a> · <a href="changelog.html">Changelog</a><br>Case-study data in the lessons are illustrative unless a source is cited. Not engineering advice for a specific plant.</footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ index of terms (back matter)
def gloss_terms(B):
    out = []
    for f in sorted((B.SRC / "side").glob("L*.json")):
        n = int(re.sub(r"\D", "", f.stem))
        if not (B.OUT_LESSONS / f"L{n:02d}.html").exists() and not any((B.SRC / f"L{n:02d}.{x}").exists() for x in ("md", "email.html")):
            continue
        for item in json.loads(f.read_text()).get("gloss", []):
            if len(item) >= 2:
                out.append({"term": item[0], "def": item[1], "n": n})
    out.sort(key=lambda t: re.sub(r"[^a-z0-9 ]", "", t["term"].lower()))
    return out


def terms_page(index, B):
    titles = {m["number"]: m["title"] for m in index}
    terms = [t for t in gloss_terms(B) if t["n"] in titles]
    groups, letter = [], None
    for t in terms:
        L = (re.sub(r"[^A-Za-z]", "", t["term"])[:1] or "#").upper()
        if L != letter:
            if letter is not None:
                groups.append("</dl></section>")
            letter = L
            groups.append(f'<section class="letter" id="t-{L}"><h2>{L}</h2><dl>')
        groups.append(f'<div class="term" data-text="{e((t["term"] + " " + t["def"]).lower())}"><dt>{e(t["term"])}</dt>'
                      f'<dd>{e(t["def"])} <a href="lessons/L{t["n"]:02d}.html">Lesson {roman(t["n"])}</a></dd></div>')
    if letter is not None:
        groups.append("</dl></section>")
    letters = sorted({(re.sub(r"[^A-Za-z]", "", t["term"])[:1] or "#").upper() for t in terms})
    az = "".join(f'<a href="#t-{L}">{L}</a>' for L in letters)
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Index of Terms — {B.SITE_TITLE}</title>
<meta name="description" content="Every term defined in the ChE Mētis lessons, A to Z, with the lesson that explains it.">
{og("Index of Terms — ChE Mētis", "Every term defined in the ChE Mētis lessons, A to Z.", "terms.html", B)}
{HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="page terms">
{topbar('index.html', 'IDX', 'Index of Terms')}
<article class="book">
<header class="opener"><p class="lesson-no">Back Matter</p><h1>Index of Terms</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">{len(terms)} terms defined in the margins of the lessons, with the lesson that explains each one.</p>
<input id="tq" type="search" placeholder="Find a term" aria-label="Find a term" autocomplete="off"></header>
<nav class="az" aria-label="Letters">{az}</nav>
<main class="prose index-terms">{''.join(groups)}<p id="tempty" class="empty" hidden>No terms match.</p></main>
<footer class="site-foot"><a href="index.html">Contents</a> · <a href="about.html">About</a> · <a href="changelog.html">Changelog</a></footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ changelog
def changelog_page(index, B):
    log = json.loads((B.SRC / "changelog.json").read_text())
    log.sort(key=lambda x: x["date"], reverse=True)
    entries = "".join(
        f'<section class="cl-entry"><h2><span class="secno">{e(B.human_date(x["date"]))}</span>'
        f'<span class="sectitle">{e(x.get("title", ""))}</span></h2><ul>' + "".join(f"<li>{e(i)}</li>" for i in x["items"]) + "</ul></section>"
        for x in log)
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Changelog — {B.SITE_TITLE}</title>
{HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="page">
{topbar('index.html', 'LOG', 'Changelog')}
<article class="book">
<header class="opener"><p class="lesson-no">Notes on this Edition</p><h1>Changelog</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">Changes to the site, the podcast and how each lesson is made. The lessons themselves are listed in the contents.</p></header>
<main class="prose changelog">{entries}</main>
<footer class="site-foot"><a href="index.html">Contents</a> · <a href="about.html">About</a> · <a href="terms.html">Index of terms</a></footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ about (front matter)
def about_page(index, B):
    n = len(index)
    eps = sum(1 for m in index if m.get("audio"))
    terms = len([t for t in gloss_terms(B) if t["n"] in {m["number"] for m in index}])
    mins = sum((m.get("read_min") or 14) for m in index)
    by_date = sorted(index, key=lambda m: (m["date"], m["number"]))
    first = by_date[0]["date_human"] if index else ""
    latest = by_date[-1]["date_human"] if index else ""

    def sec(no, title, html):
        return (f'<section id="s{no}"><h2><span class="secno">§ {no}</span><span class="sectitle">{title}</span></h2>{html}</section>')

    body = "".join([
        sec(1, "What This Is", """
<p><b>ChE Mētis</b> is a set of short working lessons for chemical engineers. Each one is built around a single real industrial problem, explained from first principles, worked through with real numbers, priced in money, and finished with the judgment call an experienced engineer would make.</p>
<p>The name comes from the Greek <i>mē·tis</i> (μῆτις): the kind of intelligence that comes only from experience. It is the knowledge of the helmsman who reads the water, or the operator who hears a pump before the alarm does: knowing how a real plant will behave, not just what the textbook says. That is the skill these lessons try to build.</p>"""),
        sec(2, "Why", """
<p>University teaches the equations. Plants reward something else: knowing which number matters, what a decision costs, and whether an answer makes sense before anyone acts on it. That judgment usually takes years on the job to build, and how fast it comes depends a great deal on luck: which unit you land in, which senior engineer happens to explain things, and how often your daily work asks you to think rather than to fill in a form.</p>
<p>These lessons are a way to practise that judgment on purpose instead of waiting for it. One problem at a time, each one a small repetition of the same habit: start from physics, put a number on it, put a price on it, then decide.</p>"""),
        sec(3, "How a Lesson Is Built", """
<p>Every lesson follows the same path, from plain language to the full analysis, so nothing is used before it has been introduced:</p>
<ol class="about-steps">
<li><b>How It Works.</b> The working principle in plain words, with an everyday analogy and no equations.</li>
<li><b>The Concept.</b> Opens with a puzzle taken from the lesson's own case: two things that look the same but behave very differently.</li>
<li><b>Fundamental Principle.</b> The physics and the governing equations, each one numbered and named in the margin.</li>
<li><b>Engineering Intuition.</b> What the equations mean in practice, and the rules of thumb that follow from them.</li>
<li><b>Case Study.</b> A worked industrial example with a calibrated model and a stated result.</li>
<li><b>Economics.</b> What the decision is worth in money, and when the answer changes.</li>
<li><b>Cross-Disciplinary.</b> Where mechanical, electrical, instrument or materials engineering changes the picture.</li>
<li><b>Judgment.</b> A realistic situation with incomplete information, and how to reason through it.</li>
<li><b>Takeaways.</b> The few things worth remembering.</li>
<li><b>Exercise for the Reader.</b> A challenge question. Try it before you look anything up.</li>
</ol>"""),
        sec(4, "How Lessons Are Made", """
<p>Lessons are drafted with the help of an AI model and then checked by a second, independent reviewer against the sources before they are published. Every number in a case study comes from a calculation in that lesson's own model, and every figure is drawn from that model rather than copied from elsewhere. Sources are listed at the end of each lesson, split into references cited in the text and further reading.</p>
<p>The audio version of each lesson is a two-voice conversation generated from the checked lesson, with no new facts added.</p>"""),
        sec(5, "Reading the Pages", """
<ul class="about-list">
<li><b>Margin notes</b> define each new term where it first appears; all of them are collected in the <a href="terms.html">Index of Terms</a>.</li>
<li><b>Equations</b> are numbered on the right and named in the margin, the way a textbook does it.</li>
<li><b>Plates</b> switches the figures between clean charts and an engraved, printed look.</li>
<li><b>The pipe</b> at the top of a lesson fills as you read, and flows with your scrolling.</li>
<li><b>Notify me</b> on the contents page sends a phone or browser alert when a new lesson is published.</li>
<li><b>Dark mode</b> is the half-filled circle in the top bar.</li>
</ul>"""),
        sec(6, "By the Numbers", f"""
<table class="data about-nums"><tbody>
<tr><td>Lessons published</td><td>{n}</td></tr>
<tr><td>With an audio episode</td><td>{eps}</td></tr>
<tr><td>Terms indexed</td><td>{terms}</td></tr>
<tr><td>Total reading time</td><td>about {round(mins / 60, 1):g} hours</td></tr>
<tr><td>First lesson</td><td>{e(first)}</td></tr>
<tr><td>Latest lesson</td><td>{e(latest)}</td></tr>
</tbody></table>"""),
        sec(7, "Fine Print", """
<p>Case-study data are illustrative unless a source is cited. The lessons teach reasoning; they are not engineering advice for a specific plant, and no confidential or site-specific data from any company is used.</p>
<p>The site has no analytics and no tracking. Reading progress and settings are kept only on your own device. If you turn on alerts, the only thing stored is the anonymous address your browser gives for delivering them, and turning alerts off deletes it.</p>
<p>Changes to the site are listed in the <a href="changelog.html">Changelog</a>.</p>"""),
    ])
    desc = "What ChE Mētis is, why it exists, and how each lesson is built and checked."
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>About — {B.SITE_TITLE}</title>
<meta name="description" content="{e(desc)}">
{og("About — ChE Mētis", desc, "about.html", B)}
{HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="page about">
{topbar('index.html', 'PREF', 'About')}
<article class="book">
<header class="opener"><p class="lesson-no">Front Matter</p><h1>About</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">What this is, why it exists, and how each lesson is built.</p></header>
<main class="prose">{body}</main>
<footer class="site-foot"><a href="index.html">Contents</a> · <a href="terms.html">Index of terms</a> · <a href="changelog.html">Changelog</a></footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""
