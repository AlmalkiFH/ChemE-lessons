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
<link rel="icon" type="image/svg+xml" href="{r}assets/favicon.svg">
<link rel="alternate icon" type="image/png" href="{r}assets/favicon-64.png">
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


PDF_BTN = ('<p class="save-pdf"><button type="button" class="pdf-btn" data-print aria-label="Save this page as a PDF">'
           '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M5 19h14"/></svg>Save as PDF</button></p>')


def bell():
    if not (PUSH.get("worker_url") and PUSH.get("vapid_public")):
        return ""
    return (f'<span class="bell-wrap"><button id="bell" class="tb-btn bell" type="button" hidden aria-haspopup="dialog" aria-expanded="false" '
            f'aria-label="Lesson alerts" data-url="{e(PUSH["worker_url"])}" data-key="{e(PUSH["vapid_public"])}">{BELL}</button>'
            '<span id="bell-pop" class="bell-pop" role="dialog" aria-label="Lesson alerts" hidden></span></span>')


def greek_safe(html_text):
    return re.sub(r"([\u0370-\u03FF]+)", r'<span class="nt">\1</span>', html_text)


def topbar(home, tag, sec, extra="", pct=False, current=""):
    """The same bar on every page: logo, section links, bell, theme. `current` is the section shown in red."""
    root = home[:-len("index.html")]
    return (f'<nav class="topbar"><a href="{home}" class="brand" aria-label="ChE Mētis home"><span class="mini-tiles" aria-hidden="true">'
            f'<span class="mt mt-c">C</span><span class="mt mt-he">He</span></span><span>ChE Mētis</span></a>'
            f'<span class="tb-no">' + (f'<span class="tb-tag">{tag}</span>' if tag else '') + f'<span class="tb-sec" id="tb-sec">{greek_safe(sec)}</span></span>' + nav(current, root)
            + ('<span class="tb-pct" id="tb-pct" aria-hidden="true">0%</span>' if pct else "")
            + extra + bell() +
            '<button id="theme" class="tb-btn" aria-label="Toggle dark mode"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">'
            '<circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/>'
            '</svg></button></nav>')


def nav(current="", root=""):
    """Section links in the top bar."""
    items = (("lessons.html", "Lessons"), ("notes.html", "Thumb Rules"), ("terms.html", "Glossary"), ("about.html", "About"), ("changelog.html", "Changelog"))
    return ('<span class="hb-nav" aria-label="Sections">'
            + "".join(f'<a href="{root}{u}"' + (' aria-current="page"' if u == current else "") + f">{t}</a>" for u, t in items) + "</span>")


def colophon(meta, body):
    """The work behind the lesson, counted from the lesson itself and from what the run recorded in meta.json.
    Nothing here is estimated: a figure that was not recorded is simply left out."""
    from bs4 import BeautifulSoup as BS
    soup = BS(body, "html.parser")
    prose = BS(body, "html.parser")
    for x in prose.select("aside, .eq, .calc, figure, table, h2, h3"):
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
    calcs = len(soup.select("div.calc"))
    bits += [f"{n(eqs)} equations"] + ([f"{n(calcs)} worked calculation{'s' if calcs > 1 else ''}"] if calcs else []) + [f"{n(figs)} figures", f"{n(terms)} terms defined", f"{n(words)} words"]
    def short(v):                                   # 40,266,964 -> 40.3 M; 90,306 -> 90 k
        return (f"{v / 1e6:.1f} M" if v >= 1e6 else f"{v / 1e3:.0f} k" if v >= 1e4 else f"{v:,}")
    if tok.get("input") and tok.get("output"):       # whole run, as measured by the session; the fact-check agent is part of it
        t = (f'<span class="num">{short(tok["input"] + tok["output"])}</span> AI tokens for the whole run '
             f'(<span class="num">{short(tok["input"])}</span> in, <span class="num">{short(tok["output"])}</span> out')
        t += f', including {n(tok["fact_check"])} for the independent fact-check)' if tok.get("fact_check") else ")"
        bits.append(t)
    elif tok.get("fact_check"):
        bits.append(f"{n(tok['fact_check'])} AI tokens spent on the independent fact-check")
    return f'<p class="colophon"><b>Colophon</b><br>{" · ".join(bits)}</p>'


SKIP_BACK = '<button class="ep-skip" type="button" data-skip="-15" aria-label="Back 15 seconds"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="arc" d="M12 4A8 8 0 1 1 5.07 8"/><path class="hd" d="M12.7 1.5L9.2 4l3.5 2.5z"/><text x="12" y="15.3" text-anchor="middle">15</text></svg></button>'
SKIP_FWD = '<button class="ep-skip" type="button" data-skip="15" aria-label="Forward 15 seconds"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="arc" d="M12 4A8 8 0 1 0 18.93 8"/><path class="hd" d="M11.3 1.5L14.8 4l-3.5 2.5z"/><text x="12" y="15.3" text-anchor="middle">15</text></svg></button>'


def tb_player(meta, B, root="../"):
    """Episode player: a framed panel with a large play button, progress track, elapsed and remaining time,
    15-second skips and playback speed."""
    a = meta.get("audio")
    if not a:
        return ""
    total = B.mmss(a["seconds"])
    mins = round(a["seconds"] / 60)
    return (f'<div class="ep" role="group" aria-label="Listen to this lesson">'
            '<button class="ep-play" type="button" aria-label="Play the episode">'
            '<svg viewBox="0 0 12 12" aria-hidden="true"><path class="i-play" d="M3.2 1.5v9L10.4 6z"/>'
            '<path class="i-pause" d="M2.7 1.8h2.4v8.4H2.7zM6.9 1.8h2.4v8.4H6.9z"/></svg><span class="ep-spin" aria-hidden="true"></span></button>'
            '<div class="ep-main">'
            f'<div class="ep-top"><span class="ep-label">Listen to the episode</span><span class="ep-dur">{mins} min</span></div>'
            '<span class="ep-bar" role="slider" tabindex="0" aria-label="Position in the episode" aria-valuemin="0" '
            f'aria-valuemax="{int(a["seconds"])}" aria-valuenow="0" aria-valuetext="0:00 of {total}">'
            '<span class="ep-buf"></span><span class="ep-fill"></span></span>'
            '<div class="ep-bot"><span class="ep-cur">0:00</span><span class="ep-ctl">'
            + SKIP_BACK +
            '<button class="rate" type="button" aria-label="Playback speed">1×</button>'
            + SKIP_FWD +
            f'</span><span class="ep-left">−{total}</span></div></div>'
            f'<audio id="ep" preload="none" src="{root}{a["file"]}"></audio></div>')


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
        anim = None
        if img is not None:  # an animated figure replaces the still, which stays for readers without scripts
            anim = ROOT / "src/anim" / re.sub(r"\.\w+(\?.*)?$", ".html", Path(img["src"]).name)
        if anim is not None and anim.exists():
            still = str(img)
            img.replace_with(BeautifulSoup(anim.read_text() + f"<noscript>{still}</noscript>", "html.parser"))
        elif img is not None:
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
<meta name="description" content="{e(meta.get('dek') or meta.get('subtitle', ''))}">
{og(f"Lesson {n:02d} — {meta['title']}", meta.get('dek') or meta.get('subtitle', ''), f"lessons/L{n:02d}.html", B)}
{HEAD_LINKS.format(r='../')}
<link rel="stylesheet" href="../assets/katex/katex.min.css">
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/textbook.css">
</head>
<body class="lesson ink" data-lesson="{n}">
<div id="pipe" aria-hidden="true"><div id="progress" class="fluid"></div></div>
{topbar('../index.html', f'L{n:02d}', e(meta['title']), plates, pct=True, current='lessons.html')}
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
{PDF_BTN}
</header>
<details class="contents" open><summary>Contents</summary><ol>{contents_html}</ol></details>
<main class="prose">
<details class="toc" hidden><summary>Contents</summary><ol>{toc_spy}</ol></details>
{body}
</main>
{B.consulted_list(meta)}
{colophon(meta, body)}
<nav class="prevnext">{''.join(nav)}</nav>
<footer class="site-foot"><a href="../lessons.html">All lessons</a> · <a href="../terms.html">Glossary</a> · <a href="../about.html">About</a> · <a href="../changelog.html">Changelog</a></footer>
</article>
<script src="../assets/app.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ home: framed title page, today, contents
# Plate notes: shown under each drawing when a part is pointed at (or tapped).
NOTES_COL = {
    "tray": ["Sieve tray", "A perforated plate. Vapour bubbles up through the holes and meets the liquid flowing across it."],
    "weir": ["Outlet weir", "Holds a set depth of liquid on each tray, so the vapour always has something to bubble through."],
    "downcomer": ["Downcomer", "Carries liquid down to the tray below and gives trapped vapour time to escape."],
    "shell": ["Shell", "The pressure vessel. Vapour load sets its diameter; the number of trays sets its height."],
    "overhead": ["Overhead", "Vapour leaves the top for the condenser, rich in the lighter component."],
    "sump": ["Sump", "Liquid collects at the base and leaves as bottoms, rich in the heavier component."],
}
NOTES_ALB = {
    "furnace": ["Furnace", "Heat from below, often softened by a bath of sand or water to keep the charge from scorching."],
    "cucurbit": ["Cucurbit", "The gourd-shaped pot holding the charge. Its level falls as the liquid boils away."],
    "head": ["Ambix", "The head, the Greek word behind “alembic”. Vapour condenses on its cool walls and runs to a rim inside."],
    "beak": ["Beak", "The spout that carries condensate out of the head; the air cools it on the way down."],
    "receiver": ["Receiver", "Collects the distillate drop by drop. One stage, no reflux: the whole separation in a single boil."],
}
FILL_S = 9.0  # the plates fill once over this many seconds after load


def _fill_time(p):
    """Seconds after load at which the eased fill (1-(1-x)^2) reaches fraction p."""
    return FILL_S * (1 - (1 - min(1.0, max(0.0, p))) ** 0.5)


def column_svg():
    """Plate II: an eleven-tray sieve column. Static geometry; CSS runs the fill, bubbles and falling liquid."""
    NT, TY0, DY = 11, 88, 36
    k = ['<path class="ln" data-p="shell" d="M40 60 A60 26 0 0 1 160 60 V480 A60 26 0 0 1 40 480 Z" stroke-width="1.25"/>',
         '<path class="ln" d="M100 34 V12 M92 12 H108 M100 506 V528 M92 528 H108" stroke-width="1"/>']
    hits = []
    for i in range(NT):
        y, right = TY0 + i * DY, i % 2 == 0
        x0, x1, ax = (40, 135, 135) if right else (65, 160, 65)
        t0, t1 = _fill_time(i / NT), _fill_time((i + 1) / NT)
        fill = f'style="--o:{{o}};--t:{t0:.2f}s;--d:{t1 - t0:.2f}s"'
        k.append(f'<rect class="lq fill" x="{x0 + 1}" y="{y - 5.5}" width="{x1 - x0 - 2}" height="5.5" {fill.format(o=.6)}/>')
        if i < NT - 1:
            k.append(f'<rect class="lq fill" x="{136 if right else 41}" y="{y + 14}" width="23" height="12" {fill.format(o=.45)}/>')
        k.append(f'<line class="ln" data-p="tray" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke-width="1.25" stroke-dasharray="5 1.6"/>')
        k.append(f'<line class="ln" data-p="weir" x1="{ax}" y1="{y - 6}" x2="{ax}" y2="{y}" stroke-width="1.25"/>')
        if i < NT - 1:
            k.append(f'<line class="ln" data-p="downcomer" x1="{ax}" y1="{y}" x2="{ax}" y2="{y + 26}" stroke-width=".9"/>')
        for j in range(4):
            bx = (50 if right else 75) + 12 + j * 20 + (i % 3) * 3
            dur, dl = 3.6 + (j % 2) * .8, (i * 0.37 + j * 0.91) % 3.6
            k.append(f'<circle class="bub anim" cx="{bx}" cy="{y - 3}" r="1.7" style="animation-duration:{dur:.1f}s;animation-delay:{dl:.2f}s"/>')
        if i < NT - 1:
            xd = 147 if right else 53
            k.append(f'<line class="drop anim" x1="{xd}" y1="{y + 2}" x2="{xd}" y2="{y + 6}" style="animation-delay:{(i * 0.53) % 2.8:.2f}s"/>')
        hits.append(f'<rect class="hit" data-p="tray" x="{x0}" y="{y - 4}" width="{x1 - x0}" height="8"/>')
        hits.append(f'<rect class="hit" data-p="weir" x="{ax - 3}" y="{y - 9}" width="6" height="9"/>')
        if i < NT - 1:
            hits.append(f'<rect class="hit" data-p="downcomer" x="{137 if right else 41}" y="{y + 1}" width="22" height="26"/>')
    k.append(f'<rect class="lq fill" x="41" y="462" width="118" height="18" style="--o:.45;--t:0s;--d:{FILL_S / 1.2 * .8:.1f}s"/>')
    hits += ['<rect class="hit" data-p="overhead" x="40" y="8" width="120" height="70"/>',
             '<rect class="hit" data-p="sump" x="40" y="456" width="120" height="76"/>',
             '<rect class="hit" data-p="shell" x="34" y="60" width="7" height="420"/>',
             '<rect class="hit" data-p="shell" x="159" y="60" width="7" height="420"/>']
    return ('<svg viewBox="0 0 200 540" role="img" aria-label="A sieve-tray distillation column: liquid flows across each tray '
            'and down the downcomers while vapour bubbles up through it">' + "".join(k + hits) + '</svg>')


def alembic_svg():
    """Plate I: an alembic still. The pot level falls as the receiver fills."""
    pot = "M70 236 V256 C42 266 34 318 52 334 H108 C126 318 118 266 90 256 V236"
    k = [f'<defs><clipPath id="alb-pot"><path d="{pot} Z"/></clipPath><clipPath id="alb-rec"><circle cx="164" cy="330" r="23"/></clipPath></defs>',
         '<path class="ln" data-p="furnace" d="M28 334 H132 V396 H28 Z M62 396 V376 A18 18 0 0 1 98 376 V396" stroke-width="1.25"/>',
         '<path class="ln faint" d="M28 350 H62 M98 350 H132 M28 366 H62 M98 366 H132 M28 382 H62 M98 382 H132 M45 334 V350 M80 334 V350 M115 334 V350 M45 366 V382 M115 366 V382" stroke-width=".7"/>']
    for j in range(3):
        k.append(f'<path class="flame anim" d="M{72 + j * 8} 396 q-4 -9 0 -16 q4 7 0 16 Z" '
                 f'style="animation-duration:{1.6 + j * .35:.2f}s;animation-delay:{j * .4:.1f}s"/>')
    # the charge, clipped to the pot; drawn at its end level and animated from the start level
    k.append('<g clip-path="url(#alb-pot)"><rect class="lq lvl" x="30" y="328" width="100" height="60" style="--dy:-32px"/></g>')
    k.append(f'<path class="ln" data-p="cucurbit" d="{pot}" stroke-width="1.25"/>')
    k.append('<g class="lvl" style="--dy:-32px">' + "".join(
        f'<circle class="bub anim" cx="{64 + j * 11}" cy="332" r="1.7" style="animation-duration:{3.4 + (j % 2) * .9:.1f}s;animation-delay:{j * .87:.2f}s"/>'
        for j in range(4)) + '</g>')
    k.append('<path class="ln paper" data-p="head" d="M64 240 C56 196 104 196 96 240 Z M60 240 H100" stroke-width="1.25"/>')
    k.append('<path class="ln" data-p="beak" d="M93 214 L162 300 M99 224 L166 300" stroke-width="1.1"/>')
    k.append('<g clip-path="url(#alb-rec)"><rect class="lq lvl" x="136" y="318" width="60" height="40" style="--dy:34px"/></g>')
    k.append('<path class="ln" data-p="receiver" d="M158 298 V309 A23 23 0 1 0 170 309 V298" stroke-width="1.25"/>')
    k.append('<path class="ln" d="M144 356 L140 368 M184 356 L188 368 M136 368 H192" stroke-width=".9"/>')
    k.append('<circle class="drip anim" cx="164" cy="302" r="1.4"/>')
    k += ['<rect class="hit" data-p="furnace" x="28" y="336" width="104" height="60"/>',
          f'<path class="hit" data-p="cucurbit" d="{pot} Z"/>',
          '<path class="hit" data-p="head" d="M64 240 C56 196 104 196 96 240 Z"/>',
          '<path class="hit line" data-p="beak" d="M98 222 L164 300"/>',
          '<circle class="hit" data-p="receiver" cx="164" cy="326" r="28"/>']
    return ('<svg viewBox="0 180 200 230" role="img" aria-label="An alembic still: a pot over a furnace, a head that condenses the vapour, '
            'and a beak running down to a receiver">' + "".join(k) + '</svg>')


def plate(no, sub, svg, notes, cls):
    return (f'<figure class="pl-fig {cls}" data-notes="{e(json.dumps(notes, ensure_ascii=False))}">'
            f'<div class="pl-head">Plate {no}<span>{sub}</span></div>'
            f'<div class="pl-art">{svg}</div>'
            '<figcaption class="pl-note" aria-live="polite"></figcaption></figure>')


def area_of(meta):
    """'ENERGY ECONOMICS · STEAM SYSTEMS · LESSON 11' -> 'Energy Economics · Steam Systems'."""
    k = re.sub(r"\s*·\s*lesson\s*\d+\s*$", "", meta.get("kicker", ""), flags=re.I)
    small = {"and", "of", "the", "in", "for", "to", "a", "on"}
    out = []
    for part in k.split("·"):
        w = [x.lower() for x in part.split()]
        out.append(" ".join(x if (x in small and i) else x[:1].upper() + x[1:] for i, x in enumerate(w)))
    return " · ".join(p for p in out if p)


def home_page(index, B, notes_html="", archive=False):
    """The list of lessons by date. archive=True: lessons.html. Otherwise the original home page, kept for rollback."""
    tags = sorted({t for m in index for t in (m.get("tags") or [])})
    n = len(index)
    count = {t: sum(1 for m in index if t in (m.get("tags") or [])) for t in tags}
    chips = (f'<button class="chip on" data-tag=""><span class="cl">All</span><span class="cn">{n}</span></button>'
             + "".join(f'<button class="chip" data-tag="{e(t)}"><span class="cl">{e(t)}</span><span class="cn">{count[t]}</span></button>' for t in tags))
    terms = gloss_terms(B)
    by_n = {}
    for t in terms:
        by_n.setdefault(t["n"], []).append(t["term"].lower())
    rows, month = [], None
    for m in sorted(index, key=lambda x: -x["number"]):
        mo = B.human_date(m["date"]).split(" ", 1)[1]
        first = mo != month
        if first:
            month = mo
            rows.append(f'<li class="month" aria-hidden="true">{e(mo)}</li>')
        a = m.get("audio")
        text = " ".join([m["title"], m.get("subtitle") or "", m.get("kicker") or "", " ".join(m.get("tags") or []),
                         " ".join(by_n.get(m["number"], []))]).lower()
        ep = f' · ♪ {round(a["seconds"] / 60)} min episode' if a else ""
        sub = f'<span class="csub">{e(m["subtitle"])}</span>' if m.get("subtitle") else ""
        rows.append(
            f'<li class="card{" first" if first else ""}" data-n="{m["number"]}" data-tags="{e("|".join(m.get("tags") or []))}" data-text="{e(text)}">'
            f'<a href="lessons/L{m["number"]:02d}.html"><span class="cno">{roman(m["number"])}.</span><span class="cbody">'
            f'<span class="ctitle">{e(m["title"])}<span class="read-mark"> · read</span></span>{sub}'
            f'<span class="cmeta">{e(m["date_human"].rsplit(" ", 1)[0])} · {m.get("read_min") or 14} min read{ep}</span>'
            '</span></a></li>')
    eps = sum(1 for m in index if m.get("audio"))
    nums = {m["number"] for m in index}
    n_terms = len([t for t in terms if t["n"] in nums])
    hours = sum((m.get("read_min") or 14) for m in index) / 60
    first = min(index, key=lambda m: (m["date"], m["number"]))["date_human"] if index else ""
    latest = max(index, key=lambda m: m["number"]) if index else None
    plural = lambda k, w: f"{k} {w}{'' if k == 1 else 's'}"
    imprint = (f'<span class="vol">Volume I</span> · {plural(n, "lesson")} · {plural(eps, "audio episode")} · '
               f'{plural(n_terms, "glossary term")} · about {hours:.1f} hours of reading')
    today = ""
    if latest:
        L = latest
        href = f'lessons/L{L["number"]:02d}.html'
        rn = roman(L["number"])
        today = (f'<section class="today" data-date="{L["date"]}" aria-label="Latest lesson">'
                 f'<p class="td-k"><span class="td-when">Today</span> · Lesson {rn}</p>'
                 f'<p class="td-area">{e(area_of(L))}</p>'
                 f'<h2><a href="{href}">{e(L["title"])}</a></h2>'
                 + (f'<p class="td-sub">{e(L["subtitle"])}</p>' if L.get("subtitle") else "")
                 + f'<p class="td-read"><a href="{href}">Read the lesson · {L.get("read_min") or 14} min</a></p>'
                 + tb_player(L, B, root="") + '</section>')
    desc = "Practical judgment for chemical engineers, one real problem at a time: first principles, the numbers, the money and the judgment calls."
    page_title = f"Lessons — {B.SITE_TITLE}" if archive else B.SITE_TITLE
    if archive:
        desc = f"All {n} ChE Mētis lessons by date, with search and subjects."
        today, notes_html = "", ""
    bar = topbar('index.html', '', f'<span class="tb-ed" id="tb-ed"></span>', current='lessons.html' if archive else '')
    front = f"""<header class="frontis">
<div class="fr-grid">
{plate("I", "The oldest way", alembic_svg(), NOTES_ALB, "pl-old")}
<div class="titlepage">
<div class="el-tiles" role="img" aria-label="ChE spelled with two periodic-table tiles: carbon, atomic number 6, atomic weight 12.011; helium, atomic number 2, atomic weight 4.0026"><div class="el el-c" title="Carbon · group 14, period 2 · [He] 2s² 2p²"><span class="z">6</span><span class="sym">C</span><span class="nm">Carbon</span><span class="aw">12.011</span></div><div class="el el-he" title="Helium · group 18, period 1 · 1s²"><span class="z">2</span><span class="sym">He</span><span class="nm">Helium</span><span class="aw">4.0026</span></div></div>
<h1>ChE Mētis</h1>
<p class="tp-greek" lang="grc" title="mētis: practical wisdom, the skill that comes from experience">μῆτις</p>
<p class="tp-sub">Practical Judgment for Chemical Engineers</p>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="tp-desc">Short working lessons, each built around one real industrial problem: explained from first principles, worked with real numbers, and finished with the judgment call an experienced engineer would make.</p>
<p class="tp-about"><a href="about.html">About this site</a></p>
</div>
{plate("II", "The modern way", column_svg(), NOTES_COL, "pl-new")}
</div>
<p class="imprint">{imprint}</p>
</header>"""
    if archive:
        front = f"""<header class="opener"><p class="lesson-no">By Date</p><h1>Lessons</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">{plural(n, "lesson")}, {plural(n_terms, "glossary term")}, about {hours:.1f} hours of reading.</p></header>"""
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{page_title}</title>
<meta name="description" content="{e(desc)}">
{og(page_title, desc, "lessons.html" if archive else "", B)}
{HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="home"{f' data-lesson="{latest["number"]}"' if latest else ''}>
{bar}
<article class="book">
{front}
{today}
{notes_html}
<main class="home-main">
<aside class="subj">
<input id="q" type="search" placeholder="Search" aria-label="Search lessons and terms" autocomplete="off">
<div class="subj-h">Subjects</div>
<div class="chips" role="group" aria-label="Filter by subject">{chips}</div>
</aside>
<div class="toc-body">
<div class="toc-head"><h2>Contents</h2></div>
<ol class="cards" reversed>{''.join(rows)}</ol>
<p id="empty" class="empty" hidden>No lessons match.</p>
</div>
</main>
<footer class="site-foot"><a href="notes.html">Thumb Rules</a> · <a href="about.html">About</a> · <a href="terms.html">Glossary</a> · <a href="changelog.html">Changelog</a><br>Case-study data in the lessons are illustrative unless a source is cited. Not engineering advice for a specific plant.</footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ glossary (back matter)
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
<title>Glossary — {B.SITE_TITLE}</title>
<meta name="description" content="Every term defined in the ChE Mētis lessons, A to Z, with the lesson that explains it.">
{og("Glossary — ChE Mētis", "Every term defined in the ChE Mētis lessons, A to Z.", "terms.html", B)}
{HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
</head>
<body class="page terms">
{topbar('index.html', '', 'Glossary', current='terms.html')}
<article class="book">
<header class="opener"><p class="lesson-no">Back Matter</p><h1>Glossary</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">Every term defined in the lessons, with where it is used: {len(terms)} terms so far.</p>
<input id="tq" type="search" placeholder="Find a term" aria-label="Find a term" autocomplete="off"></header>
<nav class="az" aria-label="Letters">{az}</nav>
<main class="prose index-terms">{''.join(groups)}<p id="tempty" class="empty" hidden>No terms match.</p></main>
<footer class="site-foot"><a href="lessons.html">Lessons</a> · <a href="about.html">About</a> · <a href="changelog.html">Changelog</a></footer>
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
{topbar('index.html', 'LOG', 'Changelog', current='changelog.html')}
<article class="book">
<header class="opener"><p class="lesson-no">Notes on this Edition</p><h1>Changelog</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">Changes to the site, the podcast and how each lesson is made. The lessons themselves are listed in the contents.</p></header>
<main class="prose changelog">{entries}</main>
<footer class="site-foot"><a href="lessons.html">Lessons</a> · <a href="about.html">About</a> · <a href="terms.html">Glossary</a></footer>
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
<p>These lessons are a way to practise that judgment on purpose instead of waiting for it. One idea at a time, each one a small repetition of the same habit: understand the physics, see how it shows up on a real plant, then decide.</p>"""),
        sec(3, "How a Lesson Is Built", """
<p>Every lesson rests on the same spine, from plain language to the decision, so nothing is used before it has been introduced:</p>
<ol class="about-steps">
<li><b>The Basics.</b> What the thing is and how it works, in plain words, with an everyday analogy and no equations.</li>
<li><b>The Puzzle.</b> One concrete question the lesson sets out to answer: a surprising observation, a common misconception or a real event.</li>
<li><b>First Principles.</b> The physics behind it, tied together with only the equations that carry the idea, each one numbered and named in the margin.</li>
<li><b>In Practice.</b> How it shows up on a real plant, what to check first, and a realistic decision reasoned through.</li>
<li><b>Key Takeaways.</b> The few things worth remembering.</li>
</ol>
<p>Around that spine, each lesson adds a few modules chosen for its subject, such as a worked case, the money, designing it, the operating envelope, a case history, where the rule breaks, common misconceptions, standards and codes, or a challenge question to try before looking anything up.</p>"""),
        sec(4, "How Lessons Are Made", """
<p>Lessons are drafted with the help of an AI model and then checked by a second, independent reviewer against the sources before they are published. Every number in a lesson comes from a calculation in that lesson's own model, and every figure is drawn from that model rather than copied from elsewhere. Sources are listed at the end of each lesson, split into references cited in the text and further reading.</p>
<p>The audio version of each lesson is a two-voice conversation generated from the checked lesson, with no new facts added.</p>"""),
        sec(5, "Reading the Pages", """
<ul class="about-list">
<li><b>Margin notes</b> define each new term where it first appears; all of them are collected in the <a href="terms.html">Glossary</a>.</li>
<li><b>Equations</b> are numbered on the right and named in the margin, the way a textbook does it.</li>
<li><b>Plates</b> switches the figures between clean charts and an engraved, printed look.</li>
<li><b>The pipe</b> at the top of a lesson fills as you read, and flows with your scrolling.</li>
<li>The <b>bell</b> in the top bar sends a phone or browser alert when a new lesson is published.</li>
<li><b>Dark mode</b> is the half-filled circle in the top bar.</li>
</ul>"""),
        sec(6, "By the Numbers", f"""
<table class="data about-nums"><tbody>
<tr><td>Lessons published</td><td>{n}</td></tr>
<tr><td>With an audio episode</td><td>{eps}</td></tr>
<tr><td>Glossary terms</td><td>{terms}</td></tr>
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
{topbar('index.html', 'PREF', 'About', current='about.html')}
<article class="book">
<header class="opener"><p class="lesson-no">Front Matter</p><h1>About</h1>
<div class="orn" aria-hidden="true"><span></span><i>❦</i><span></span></div>
<p class="dek">What this is, why it exists, and how each lesson is built.</p></header>
<main class="prose">{body}</main>
<footer class="site-foot"><a href="lessons.html">Lessons</a> · <a href="terms.html">Glossary</a> · <a href="changelog.html">Changelog</a></footer>
</article>
<script src="assets/app.js" defer></script>
</body>
</html>
"""
