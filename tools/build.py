#!/usr/bin/env python3
"""Build the phone-friendly lesson site.

Sources live in src/:
  LNN.meta.json     required: {"number", "date", "tags", ...optional overrides}
  LNN.email.html    the HTML email body as sent (converted automatically), OR
  LNN.md            Markdown with ::: blocks (see README)
Figures live in src/figs/LNN-attK.png (K = zero-based cid:attK index in the email)
or are referenced by file name from the Markdown.

Output (repo root, served by GitHub Pages):
  index.html, lessons/LNN.html, assets/figs/*, lessons.json

Usage: python3 tools/build.py
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup, NavigableString, Tag
import markdown
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calc

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT_LESSONS = ROOT / "lessons"
OUT_FIGS = ROOT / "assets" / "figs"
SITE_TITLE = "ChE Mētis"
SITE_URL = "https://almalkifh.github.io/ChemE-lessons/"
BRAND = '<a href="{home}" class="brand" aria-label="ChE Mētis home"><span class="mini-tiles" aria-hidden="true"><span class="mt mt-c">C</span><span class="mt mt-he">He</span></span><span>ChE Mētis</span></a>'
THEME_BTN = '<button id="theme" class="tb-btn" aria-label="Toggle dark mode"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button>'
AUTHOR = "Fahad Almalki"
_pp = Path(__file__).resolve().parent.parent / "src" / "push.json"
PUSH = json.loads(_pp.read_text()) if _pp.exists() else {}
# Site design: "textbook" (tools/textbook.py) or "classic" (the original design, built by this file alone).
_sp = Path(__file__).resolve().parent.parent / "src" / "site.json"
DESIGN = (json.loads(_sp.read_text()).get("design") if _sp.exists() else None) or "classic"
PLANT = DESIGN == "textbook" and (json.loads(_sp.read_text()).get("home") if _sp.exists() else None) == "plant"   # home page: the plant


# ---------------------------------------------------------------- helpers
def style_of(el):
    return (el.get("style") or "").lower().replace(" ", "") if isinstance(el, Tag) else ""


def clean_href(href):
    """Undo Gmail's google.com/url?q= redirect wrapping."""
    if href and "google.com/url" in href:
        q = parse_qs(urlparse(href).query).get("q")
        if q:
            return q[0]
    return href


def text_of(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)) if el else ""


# ------------------------------------------------- email HTML -> clean HTML
class EmailConverter:
    """Map the program's inline-styled email markup onto semantic classes."""

    def __init__(self, raw, num):
        self.soup = BeautifulSoup(raw, "html.parser")
        self.num = num
        self.meta = {}

    def header(self):
        s = self.soup
        kicker = s.find(lambda t: t.name == "div" and re.search(r"LESSON\s*\d+\s*$", t.get_text(strip=True) or "")
                        and len(t.get_text(strip=True)) < 120)
        if kicker:
            self.meta["kicker"] = text_of(kicker)
            sib = [x for x in kicker.find_next_siblings("div")]
            if sib:
                self.meta["title"] = text_of(sib[0])
            if len(sib) > 1:
                self.meta["subtitle"] = text_of(sib[1])
        metaline = s.find(lambda t: t.name in ("td", "div") and "min read" in t.get_text() and len(t.get_text()) < 120)
        if metaline:
            m = re.search(r"~\s*(\d+)\s*min", metaline.get_text())
            if m:
                self.meta["read_min"] = int(m.group(1))

    def body_nodes(self):
        h2 = self.soup.find("h2")
        if h2 is None:
            raise SystemExit("email has no <h2>; cannot find lesson body")
        return [h2] + list(h2.next_siblings)

    # classification
    def box_kind(self, el):
        st = style_of(el)
        if "border:1pxsolid#0b5e6b" in st:
            return "challenge"
        if "border-left:4pxsolid#d9822b" in st:
            return "note"
        if "border-left:4pxsolid#0b5e6b" in st:
            return "result"
        return None

    def is_mono(self, el):
        return "couriernew" in style_of(el) or "monospace" in style_of(el)

    def is_eqname(self, el):
        st = style_of(el)
        return el.name == "div" and "font-size:10px" in st and "letter-spacing" in st

    def convert_children(self, el):
        out = []
        for c in el.children:
            out.append(self.convert(c))
        return "".join(out)

    def inline(self, el):
        """Keep inline formatting only."""
        if isinstance(el, NavigableString):
            return html.escape(str(el), quote=False)
        if not isinstance(el, Tag):
            return ""
        name = el.name
        inner = "".join(self.inline(c) for c in el.children)
        if name in ("b", "strong"):
            return f"<strong>{inner}</strong>"
        if name in ("i", "em"):
            return f"<em>{inner}</em>"
        if name in ("sub", "sup", "code"):
            return f"<{name}>{inner}</{name}>"
        if name == "br":
            return "<br>"
        if name == "a":
            href = html.escape(clean_href(el.get("href", "")), quote=True)
            return f'<a href="{href}">{inner}</a>'
        return inner

    def eq_block(self, el):
        st = style_of(el)
        keep_newlines = "white-space:pre" in st
        parts, buf = [], []

        def flush():
            txt = "".join(buf)
            if not keep_newlines:
                txt = re.sub(r"[\r\n]+", "", txt)
            txt = txt.strip("\r\n")
            if txt.strip():
                parts.append(("eq", txt))
            buf.clear()

        for c in el.children:
            if isinstance(c, Tag) and self.is_eqname(c):
                flush()
                parts.append(("name", text_of(c)))
            elif isinstance(c, Tag) and c.name == "br":
                buf.append("\n")
            else:
                buf.append(self.inline(c) if isinstance(c, Tag) else html.escape(str(c), quote=False))
        flush()
        out = []
        for kind, val in parts:
            if kind == "name":
                out.append(f'<div class="eq-name">{html.escape(val)}</div>')
            else:
                val = re.sub(r"\n{3,}", "\n\n", val).strip("\n")
                out.append(f'<div class="eq">{val}</div>')
        return "".join(out)

    def box(self, kind, el):
        label = {"result": "RESULT", "note": "NOTE", "challenge": "CHALLENGE"}[kind]
        inner = []
        for c in el.children:
            if isinstance(c, Tag) and c.name == "div" and text_of(c).upper() == label:
                continue
            inner.append(self.convert(c))
        body = "".join(inner).strip()
        if not re.match(r"^<(p|ol|ul|div)", body):
            body = f"<p>{body}</p>"
        return f'<aside class="box {kind}"><div class="box-label">{label}</div>{body}</aside>'

    def figure(self, el):
        img = el.find("img")
        m = re.search(r"cid:att(\d+)", img.get("src", ""))
        k = int(m.group(1)) if m else 0
        fname = f"L{self.num:02d}-att{k}.png"
        alt = html.escape(img.get("alt", "") or "")
        cap_el = None
        for d in el.find_all("div"):
            if "FIGURE" in d.get_text() and d.find("img") is None:
                cap_el = d
        if cap_el is None:
            nxt = el.find_next_sibling()
            if nxt is not None and "FIGURE" in nxt.get_text()[:20]:
                cap_el = nxt
                self._consumed.add(id(nxt))
        cap = ""
        if cap_el is not None:
            t = self.inline(cap_el).strip()
            t = re.sub(r"^<strong>(FIGURE\s*\d+)</strong>\s*", r'<span class="fig-no">\1</span> ', t)
            cap = f"<figcaption>{t}</figcaption>"
        return (f'<figure><img src="../assets/figs/{fname}" alt="{alt}" loading="lazy">{cap}</figure>')

    def data_table(self, el):
        rows = []
        for tr in el.find_all("tr"):
            cells = []
            row_st = style_of(tr)
            total = "border-top:2px" in row_st or any("border-top:2px" in style_of(td) for td in tr.find_all(["td", "th"]))
            for td in tr.find_all(["td", "th"]):
                tag = td.name
                al = (td.get("align") or "").lower()
                st = style_of(td)
                if "text-align:right" in st:
                    al = "right"
                elif "text-align:center" in st:
                    al = "center"
                cls = ' class="num"' if al in ("right", "center") else ""
                inner = self.inline(td).strip()
                if "font-weight:bold" in st and not inner.startswith("<strong>"):
                    inner = f"<strong>{inner}</strong>"
                cells.append(f"<{tag}{cls}>{inner}</{tag}>")
            rcls = ' class="total"' if total else ""
            rows.append(f"<tr{rcls}>{''.join(cells)}</tr>")
        return f'<div class="table-wrap"><table class="data">{"".join(rows)}</table></div>'

    def convert(self, el):
        if isinstance(el, NavigableString):
            t = str(el)
            return "" if not t.strip() else html.escape(t, quote=False)
        if not isinstance(el, Tag):
            return ""
        if id(el) in self._consumed:
            return ""
        name, st = el.name, style_of(el)

        if name in ("h2", "h3"):
            return f"<{name}>{self.inline(el).strip()}</{name}>"
        # wrapper table around a box
        if name == "table" and not el.find("th"):
            tds = el.find_all("td", recursive=True)
            for td in tds:
                k = self.box_kind(td)
                if k:
                    return self.box(k, td)
            # layout table: unwrap its outermost cells
            cells = [td for td in el.find_all("td") if td.find_parent("td") is None or td.find_parent("table") is el]
            return "".join(self.convert(c) for td in cells for c in td.children)
        if name == "table":
            return self.data_table(el)
        if name == "div" and el.has_attr("data-calc"):
            return calc.source_div(el["data-calc"], el.get_text())
        if name in ("div", "td"):
            k = self.box_kind(el)
            if k:
                return self.box(k, el)
            if el.find("img") is not None and len(el.find_all("img")) == 1 and not el.find("table"):
                return self.figure(el)
            if self.is_eqname(el):
                nxt = el.find_next_sibling()
                return f'<div class="eq-name">{html.escape(text_of(el))}</div>'
            if self.is_mono(el):
                txt = el.get_text()
                if "white-space:pre;" in st + ";" and "pre-wrap" not in st or "PROCESS SKETCH" in txt or "─" in txt:
                    inner = "".join(self.inline(c) if isinstance(c, Tag) else html.escape(str(c), quote=False)
                                    for c in el.children)
                    inner = inner.replace("<br>", "\n")
                    if "white-space:pre" not in st:
                        inner = re.sub(r"\r?\n(?!$)", "", inner) if "<br>" not in str(el) else inner
                    return f'<pre class="sketch">{inner.strip()}</pre>'
                return self.eq_block(el)
            if "font-size:12px" in st and el.find("b") and re.match(r"\s*Table\s*\d", el.get_text()):
                return f'<p class="table-caption">{self.inline(el).strip()}</p>'
            if "height:" in st and not el.get_text(strip=True):
                return ""
            inner = self.convert_children(el)
            if el.get_text(strip=True) and not re.match(r"^\s*<", inner):
                return f"<p>{inner.strip()}</p>"
            return inner
        if name == "p":
            if "border-top" in st:
                return f'<p class="footnote">{self.inline(el).strip()}</p>'
            m = re.match(r"\s*\[(\d+)\]\s*", el.get_text())
            return f"<p>{self.inline(el).strip()}</p>"
        if name in ("ol", "ul"):
            items = "".join(f"<li>{self.inline_block(li)}</li>" for li in el.find_all("li", recursive=False))
            cls = ' class="refs"' if "font-size:13px" in st else ""
            return f"<{name}{cls}>{items}</{name}>"
        if name == "br":
            return ""
        return self.inline(el)

    def inline_block(self, li):
        # list items may contain nested lists
        out = []
        for c in li.children:
            if isinstance(c, Tag) and (c.name in ("ol", "ul") or c.has_attr("data-calc")):
                out.append(self.convert(c))
            else:
                out.append(self.inline(c) if isinstance(c, Tag) else html.escape(str(c), quote=False))
        return "".join(out).strip()

    def run(self):
        self._consumed = set()
        self.header()
        body = "".join(self.convert(n) for n in self.body_nodes())
        return self.meta, body


# ------------------------------------------------------- Markdown -> HTML
def md_to_html(text, num):
    meta = {}
    if text.startswith("---"):
        _, fm, text = text.split("---", 2)
        for line in fm.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^:::\s*(\w+)\s*(.*)$", ln)
        if m:
            kind, arg = m.group(1), m.group(2).strip()
            j = i + 1
            block = []
            while j < len(lines) and lines[j].strip() != ":::":
                block.append(lines[j])
                j += 1
            i = j + 1
            if kind == "eq":
                if arg:
                    out.append(f'<div class="eq-name">{html.escape(arg)}</div>')
                out.append('<div class="eq">' + "\n".join(block).strip("\n") + "</div>")
            elif kind == "calc":
                out.append(calc.source_div(arg, "\n".join(block)))
            elif kind == "sketch":
                out.append('<pre class="sketch">' + html.escape("\n".join(block)) + "</pre>")
            else:
                inner = markdown.markdown("\n".join(block), extensions=["tables", "sane_lists"])
                out.append(f'<aside class="box {kind}"><div class="box-label">{kind.upper()}</div>{inner}</aside>')
            out.append("")
            continue
        out.append(ln)
        i += 1
    body = markdown.markdown("\n".join(out), extensions=["tables", "sane_lists", "md_in_html", "attr_list"])
    soup = BeautifulSoup(body, "html.parser")
    for t in soup.find_all("table"):
        t["class"] = "data"
        w = soup.new_tag("div", attrs={"class": "table-wrap"})
        t.wrap(w)
        for tr in t.find_all("tr"):
            if tr.find("td") and all(td.find("strong") and td.get_text(strip=True) == td.strong.get_text(strip=True)
                                     for td in tr.find_all("td") if td.get_text(strip=True)):
                tr["class"] = "total"
        for cell in t.find_all(["td", "th"]):
            al = (cell.get("style") or "")
            if "right" in al or "center" in al:
                cell["class"] = "num"
            if cell.has_attr("style"):
                del cell["style"]
    for p in soup.find_all("p"):
        img = p.find("img")
        if img is not None and len(p.contents) == 1:
            alt = img.get("alt", "")
            src = img["src"]
            fig = soup.new_tag("figure")
            new = soup.new_tag("img", src=f"../assets/figs/{src}", alt=re.sub(r"^FIGURE\s*\d+\s*", "", alt), loading="lazy")
            fig.append(new)
            cap = soup.new_tag("figcaption")
            mm = re.match(r"^(FIGURE\s*\d+)\s*(.*)$", alt)
            if mm:
                cap.append(BeautifulSoup(f'<span class="fig-no">{mm.group(1)}</span> {html.escape(mm.group(2))}',
                                         "html.parser"))
                fig.append(cap)
            p.replace_with(fig)
    return meta, str(soup)



# ------------------------------------------------------------- equations
def read_tex(path):
    """src/eqs/LNN.tex: blocks introduced by '%% EQUATION NAME (n)', TeX on the following lines."""
    eqs, name, lines = [], None, []
    for ln in path.read_text().splitlines():
        if ln.startswith("%%"):
            if name is not None:
                eqs.append((name, "\n".join(lines).strip()))
            name, lines = ln[2:].strip(), []
        elif name is not None:
            lines.append(ln)
    if name is not None:
        eqs.append((name, "\n".join(lines).strip()))
    return eqs


def split_top(tex):
    """Split at top-level \\qquad so each sub-expression gets its own line on a phone."""
    parts, depth, i, start = [], 0, 0, 0
    env = 0
    while i < len(tex):
        if tex.startswith("\\begin", i):
            env += 1
        elif tex.startswith("\\end", i):
            env -= 1
        c = tex[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif tex.startswith("\\qquad", i) and depth == 0 and env == 0 and not tex[i + 6:i + 7].isalpha():
            parts.append(tex[start:i])
            start = i + 6
            i += 6
            continue
        i += 1
    parts.append(tex[start:])
    return [p.strip().rstrip(",").strip() for p in parts if p.strip()]


def render_tex(texs):
    if not texs:
        return []
    if not (ROOT / "tools" / "node_modules" / "katex").exists():
        subprocess.run(["npm", "ci", "--silent"], cwd=ROOT / "tools", check=True)
    r = subprocess.run(["node", str(ROOT / "tools" / "tex.js")], input=json.dumps(texs), capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    return json.loads(r.stdout)


def apply_equations(body, num):
    path = SRC / "eqs" / f"L{num:02d}.tex"
    if not path.exists():
        return body
    eqs = read_tex(path)
    soup = BeautifulSoup(body, "html.parser")
    boxes = soup.select("div.eq")
    if len(boxes) != len(eqs):
        raise SystemExit(f"L{num:02d}: {len(eqs)} equations in {path.name} but {len(boxes)} equation boxes in the lesson")
    flat, owner = [], []
    for k, (_, tex) in enumerate(eqs):
        for part in split_top(tex):
            flat.append(part)
            owner.append(k)
    html_parts = render_tex(flat)
    per = [[] for _ in eqs]
    for k, h in zip(owner, html_parts):
        per[k].append(h)
    wheres = where_lists(num, [t for _, t in eqs])
    for box, (name, _), parts, wh in zip(boxes, eqs, per, wheres):
        prev = box.find_previous_sibling()
        if prev is not None and "eq-name" in (prev.get("class") or []):
            prev.string = name
        new = BeautifulSoup('<div class="eq math">' + "".join(f'<div class="eq-line">{h}</div>' for h in parts)
                            + wh + "</div>", "html.parser")
        box.replace_with(new)
    return str(soup)


def where_lists(num, texs):
    """For each equation, define the symbols that appear for the first time ('where ...'),
    using the lesson's nomenclature in src/side/LNN.json."""
    f = SRC / "side" / f"L{num:02d}.json"
    nom = json.loads(f.read_text()).get("nom", []) if f.exists() else []
    if not nom:
        return [""] * len(texs)

    deltas = [p_ for sym, _, _ in nom for p_ in re.split(r",\\?\s*(?:\\\s)?", sym) if re.fullmatch(r"\\Delta\s*[A-Za-z]", p_)]

    def clean(t):
        t = re.sub(r"\\(?:text|operatorname|mathsf|mathrm)\{[^}]*\}", " ", t)
        # an accented symbol (\dot V, \bar x, \hat{y}) is its own symbol, not the plain letter
        t = re.sub(r"\\(?:dot|ddot|bar|hat|tilde|vec|overline)\s*(?:\{[^}]*\}|\\?[A-Za-z]+)", " ", t)
        # a difference (\\Delta P) is its own symbol when the lesson defines it, not the plain letter
        for d in deltas:
            t = re.sub(re.escape(d) + r"(?![A-Za-z])", " ", t)
        return t

    def hit(part, tex):
        part = part.strip()
        if not part:
            return False
        if "\\" in part or "_" in part or "^" in part:
            esc_ = re.escape(part)
            # whole symbol only: \varepsilon must not match \varepsilon_r (a power such as ^2 is still the same symbol)
            return re.search(esc_ + r"(?![A-Za-z_])", tex) is not None
        body = clean(tex)
        # a subscript makes a different symbol (V_p is not V); a power does not (V^2 is V)
        body = re.sub(r"_(?:\{[^}]*\}|\\?[A-Za-z0-9]+)", "_", body)
        body = body.replace("^", " ")
        body = re.sub(r"\\[A-Za-z]+", " ", body)
        return re.search(r"(?<![A-Za-z])" + re.escape(part) + r"(?![A-Za-z_])", body) is not None

    seen, out, pending = set(), [], []
    for tex in texs:
        rows = []
        for k, (sym, mean, unit) in enumerate(nom):
            if k in seen:
                continue
            parts = re.split(r",\\?\s*(?:\\\s)?", sym)
            if any(hit(p_, tex) for p_ in parts):
                seen.add(k)
                rows.append((sym, mean, unit))
        pending.append(rows)
    flat = [{"tex": r[0], "inline": True} for rows in pending for r in rows]
    rendered = iter(render_tex(flat))
    e = html.escape
    for rows in pending:
        if not rows:
            out.append("")
            continue
        items = "".join(f'<div class="w-row"><span class="w-sym">{next(rendered)}</span>'
                        f'<span class="w-def">{e(m)}{f" <span class=\"w-unit\">[{e(u)}]</span>" if u and u != "–" else ""}</span></div>'
                        for _, m, u in rows)
        out.append(f'<div class="where"><span class="w-label">where</span>{items}</div>')
    return out


def count_sources(body):
    soup = BeautifulSoup(body, "html.parser")
    refs = further = 0
    anchor = None
    for h in soup.find_all("h2"):
        label = h.get_text()
        if not re.search(r"Reference|Further", label, re.I):
            continue
        n = 0
        for sib in h.find_next_siblings():
            if sib.name == "h2":
                break
            if sib.name in ("ol", "ul"):
                n += len(sib.find_all("li", recursive=False))
            elif sib.name == "p" and re.match(r"\s*\[\d+\]", sib.get_text()):
                n += 1
            elif sib.name == "div" and sib.find("table"):
                n += len([tr for tr in sib.find_all("tr") if not tr.find("th")])
            elif sib.name == "div":
                n += len([q for q in sib.find_all("p") if re.match(r"\s*\[\d+\]", q.get_text())])
        if anchor is None:
            anchor = slugify(re.sub(r"^\d+[\.\s]*\s*", "", h.get_text(" ", strip=True)))[:40]
        if "Reference" in label:
            refs += n
        else:
            further += n
    return refs, further, anchor


def provenance(meta):
    refs, further, anchor = meta.get("_sources", (0, 0, None))
    if not refs and not further:
        return ""
    bits = [f'<a href="#{anchor}">{refs} cited source{"s" * (refs != 1)}</a>']
    if further:
        bits.append(f"{further} for further reading")
    check = ('<span class="pv-check">Independently fact-checked</span>' if meta.get("fact_checked")
             else '<span class="pv-plain">Sources</span>')
    consulted = meta.get("sources_consulted")
    if consulted:
        lst = SRC / "sources" / f"L{meta['number']:02d}.json"
        lead = f"Compiled from {consulted} sources consulted"
        bits.insert(0, f'<a href="#sources-consulted">{lead}</a>' if lst.exists() else lead)
    return f'<p class="provenance">{check}<span class="pv-sep">·</span>{" · ".join(bits)}</p>'


def consulted_list(meta):
    """Collapsed list of every source read while researching and fact-checking (src/sources/LNN.json)."""
    f = SRC / "sources" / f"L{meta['number']:02d}.json"
    if not f.exists():
        return ""
    e = html.escape
    items = json.loads(f.read_text())
    lis = "".join(f'<li><a href="{e(x["url"], quote=True)}" target="_blank" rel="noopener">{e(x.get("title") or x["url"])}</a></li>'
                  for x in items if x.get("url"))
    return (f'<details id="sources-consulted" class="consulted"><summary>All {len(items)} sources consulted while compiling '
            f'and fact-checking this lesson</summary><ol>{lis}</ol></details>')


def glossary(body, num):
    """Margin glossary: each term's definition sits beside the paragraph where it first appears."""
    f = SRC / "side" / f"L{num:02d}.json"
    gl = json.loads(f.read_text()).get("gloss", []) if f.exists() else []
    if not gl:
        return body
    soup = BeautifulSoup(body, "html.parser")
    blocks = [b for b in soup.find_all(["p", "li", "h3"], recursive=True)
              if not b.find_parent(["table", "figure", "details"]) and b.find_parent("li") is None]
    for term, definition in gl:
        pat = re.compile(r"(?<![A-Za-z])" + re.escape(term) + r"(?![A-Za-z])", re.I)
        for b in blocks:
            if pat.search(b.get_text(" ")):
                anchor = b.find_parent("aside") or (b.find_parent(["ol", "ul"]) if b.name == "li" else b)
                note = BeautifulSoup(f'<aside class="gloss"><b>{html.escape(term)}</b> {html.escape(definition)}</aside>', "html.parser")
                anchor.insert_before(note)
                break
        else:
            print(f"  glossary term not found in L{num:02d}: {term}", file=sys.stderr)
    return str(soup)


def brushups(body, num):
    """Left-margin 'Brush up' notes: a quick, high-quality refresher for a prerequisite, placed beside the
    paragraph where the subject first comes up. Data: src/side/LNN.json "brush": [{anchor, topic, why, title, source, url}]."""
    f = SRC / "side" / f"L{num:02d}.json"
    items = json.loads(f.read_text()).get("brush", []) if f.exists() else []
    if not items or DESIGN != "textbook":
        return body
    e = html.escape
    soup = BeautifulSoup(body, "html.parser")
    blocks = [b for b in soup.find_all(["p", "li", "h3"], recursive=True)
              if not b.find_parent(["table", "figure", "details"]) and b.find_parent("li") is None]
    for it in items:
        words = [re.escape(w) for w in it["anchor"].split()]
        pat = re.compile(r"(?<![A-Za-z])" + r"\s+".join(words) + r"(?![A-Za-z])")
        for bl in blocks:
            if pat.search(bl.get_text(" ")):
                anchor = bl.find_parent("aside") or (bl.find_parent(["ol", "ul"]) if bl.name == "li" else bl)
                url = it["url"]
                ext = url.startswith("http")
                tip = f'{it["title"]}. {it.get("why", "")}'.strip()
                link = (f'<a href="{e(url, quote=True)}" title="{e(tip, quote=True)}"'
                        + (' target="_blank" rel="noopener noreferrer"' if ext else "") + f'>{e(it["topic"])}</a>')
                note = BeautifulSoup(f'<aside class="brush"><b>Sharpen</b>{link}<span class="b-src">{e(it["source"])}</span></aside>',
                                     "html.parser")
                anchor.insert_before(note)
                break
        else:
            print(f"  brush-up anchor not found in L{num:02d}: {it['anchor']}", file=sys.stderr)
    return str(soup)


SUB_RE = re.compile(r"(?<![\w/.:#=-])([A-Za-zΔαβγδεηκλμνρσταφψω]{1,3})_(\{[^}]{1,12}\}|[A-Za-z0-9∞]{1,6}(?:,[A-Za-z0-9]{1,4})?)(?![\w/])")


def prose_subscripts(body):
    """Turn plain-text identifiers like H_st or k_H(T) in prose into proper subscripts (outside links and math)."""
    soup = BeautifulSoup(body, "html.parser")
    for t in list(soup.find_all(string=True)):
        if t.find_parent(["a", "pre", "code", "script", "style"]) or t.find_parent(class_=["math", "eq"]):
            continue
        s = str(t)
        if "_" not in s:
            continue
        new = SUB_RE.sub(lambda m: f"<i>{m.group(1)}</i><sub>{m.group(2).strip('{}')}</sub>", html.escape(s, quote=False))
        if new != html.escape(s, quote=False):
            t.replace_with(BeautifulSoup(new, "html.parser"))
    return str(soup)


def link_refs(body):
    """Every reference gets a link; in-text [n] citations jump to their reference.
    Items with no URL of their own get a Google Scholar search for their title (never a guessed URL)."""
    from urllib.parse import quote_plus
    soup = BeautifulSoup(body, "html.parser")
    ref_ids = {}
    for h in soup.find_all("h2"):
        label = h.get_text()
        if not re.search(r"Reference|Further", label, re.I):
            continue
        is_refs = "Reference" in label
        items = []
        for sib in h.find_next_siblings():
            if sib.name == "h2":
                break
            if sib.name in ("ol", "ul"):
                items += sib.find_all("li", recursive=False)
            elif sib.name == "p" and re.match(r"\s*\[\d+\]", sib.get_text()):
                items.append(sib)
            elif sib.name == "div" and sib.find("table"):
                items += [tr for tr in sib.find_all("tr") if not tr.find("th")]
            elif sib.name == "div":
                items += [p for p in sib.find_all("p") if re.match(r"\s*\[\d+\]", p.get_text())]
        for k, it in enumerate(items, 1):
            if is_refs and "Further" not in label:
                m = re.match(r"\s*\[(\d+)\]", it.get_text())
                num = int(m.group(1)) if m else k
                it["id"] = f"ref-{num}"
                ref_ids[num] = True
            if it.find("a"):
                continue
            title_el = it.find(["em", "i"])
            q = title_el.get_text(" ", strip=True) if title_el else re.sub(r"^\s*\[\d+\]\s*", "", it.get_text(" ", strip=True))[:160]
            a = soup.new_tag("a", href="https://scholar.google.com/scholar?q=" + quote_plus(q),
                             attrs={"class": "find", "target": "_blank", "rel": "noopener"})
            a.string = "Find source ↗"
            target = it.find_all("td")[-1] if it.name == "tr" else it
            target.append(" ")
            target.append(a)
    if ref_ids:
        cite = re.compile(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]")
        for t in list(soup.find_all(string=cite)):
            if t.find_parent(["a", "pre", "code"]) or t.find_parent(id=re.compile("^ref-")) or t.find_parent(class_=["math", "eq"]):
                continue
            def rep(m):
                parts = re.split(r"(\s*[,–-]\s*)", m.group(1))
                out = "".join(f'<a class="cite" href="#ref-{x}">{x}</a>' if x.isdigit() and int(x) in ref_ids else html.escape(x) for x in parts)
                return "[" + out + "]"
            new = cite.sub(rep, html.escape(str(t), quote=False))
            t.replace_with(BeautifulSoup(new, "html.parser"))
    return str(soup)


# ------------------------------------------------------------- page shell
def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def split_wide_gaps(body):
    """On a phone, runs of 3+ spaces inside an equation separate sub-expressions: put each on its own line."""
    def fix(m):
        inner = re.sub(r"(?<=\S) {3,}(?=\S)", "\n", m.group(2))
        return m.group(1) + inner + m.group(3)
    return re.sub(r'(<div class="eq">)(.*?)(</div>)', fix, body, flags=re.S)


def add_ids_and_toc(body):
    body = split_wide_gaps(body)
    soup = BeautifulSoup(body, "html.parser")
    toc = []
    for h in soup.find_all("h2"):
        label = h.get_text(" ", strip=True)
        clean = re.sub(r"^\d+[\.\s]*\s*", "", label)
        hid = slugify(clean)[:40] or f"s{len(toc)}"
        h["id"] = hid
        toc.append((hid, clean))
    return str(soup), toc


def page(meta, body, prev_l, next_l):
    body, toc = add_ids_and_toc(body)
    n = meta["number"]
    toc_html = "".join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in toc)
    nav = []
    nav.append(f'<a class="pn prev" href="L{prev_l["number"]:02d}.html"><span>← Lesson {prev_l["number"]:02d}</span>'
               f'{html.escape(prev_l["title"])}</a>' if prev_l else "<span></span>")
    nav.append(f'<a class="pn next" href="L{next_l["number"]:02d}.html"><span>Lesson {next_l["number"]:02d} →</span>'
               f'{html.escape(next_l["title"])}</a>' if next_l else "<span></span>")
    date_h = meta["date_human"]
    e = html.escape
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Lesson {n:02d} — {e(meta['title'])}</title>
<meta name="description" content="{e(meta.get('dek') or meta.get('subtitle', ''))}">
<meta name="theme-color" content="#F4F1E6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16181B" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="../manifest.webmanifest">
<link rel="icon" href="../assets/favicon-64.png">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="ChE Mētis">
<link rel="stylesheet" href="../assets/katex/katex.min.css">\n<link rel="stylesheet" href="../assets/style.css">
</head>
<body class="lesson" data-lesson="{n}">
<div id="pipe" aria-hidden="true"><div id="progress" class="fluid"></div></div>
<nav class="topbar"><a href="../index.html" class="brand" aria-label="ChE Mētis home"><span class="mini-tiles" aria-hidden="true"><span class="mt mt-c">C</span><span class="mt mt-he">He</span></span><span>ChE Mētis</span></a><span class="tb-no"><span class="tb-tag">L{n:02d}</span><span class="tb-sec" id="tb-sec">{e(meta['title'])}</span></span><span class="tb-pct" id="tb-pct" aria-hidden="true">0%</span><button id="theme" class="tb-btn" aria-label="Toggle dark mode"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></nav>
<header class="masthead">
<div class="mh-main">
<div class="kicker">{e(re.sub(r'\s*·\s*lesson\s*\d+\s*$', '', meta.get('kicker', ''), flags=re.I))}</div>
<h1>{e(meta['title'])}</h1>
<p class="subtitle">{e(meta.get('subtitle', ''))}</p>
</div>
{stats_row(lesson_stats(meta))}
</header>
{provenance(meta)}
<main class="prose">
<details class="toc"><summary>Contents</summary><ol>{toc_html}</ol></details>
{rail(meta)}
{body}
</main>
{consulted_list(meta)}
<nav class="prevnext">{''.join(nav)}</nav>
<footer class="site-foot"><a href="../index.html">All lessons</a> · <a href="../changelog.html">Changelog</a> · {SITE_TITLE}</footer>
<script src="../assets/app.js" defer></script>
</body>
</html>
"""


def ext_links(h):
    """Open outside links (references, sources, further reading) in a new tab."""
    def fix(m):
        tag = m.group(0)
        if "target=" in tag: return tag
        return tag[:-1] + ' target="_blank" rel="noopener noreferrer">'
    return re.sub(r'<a\s[^>]*href="https?://[^"]*"[^>]*>', fix, h)


def teaser(sub, limit=118):
    """One line for the lesson alert: the subtitle's first sentence or clause, cut at a word."""
    t = re.split(r"(?<=[.!?])\s|;\s", (sub or "").strip())[0].rstrip(" .;:,")
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return t + ("" if t.endswith(("?", "!", "…")) else ".")


def stats_row(cells):
    e = html.escape
    return '<dl class="mh-stats">' + "".join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in cells) + "</dl>"


def lesson_stats(meta):
    a = meta.get("audio")
    return [("Lesson", f"{meta['number']:02d}"), ("Published", meta["date_human"]),
            ("Reading", f"~{meta.get('read_min', 14)} min"),
            ("Listen", mmss(a["seconds"]) if a else "—") if a else ("Topics", " · ".join(meta.get("tags") or []) or "—")]


def home_stats(index):
    n = len(index)
    eps = sum(1 for m in index if m.get("audio"))
    topics = len({t for m in index for t in (m.get("tags") or [])})
    latest = max(index, key=lambda m: m["number"])["date_human"] if index else "—"
    return [("Lessons", f"{n} lesson{'s' * (n != 1)}"), ("Podcast", f"{eps} episode{'s' * (eps != 1)}"),
            ("Topics", f"{topics} areas"), ("Latest", latest)]


def rail(meta):
    p = player(meta)
    return f'<aside class="rail">{p}</aside>' if p else ""


def mmss(sec):
    return f"{sec // 60}:{sec % 60:02d}"


def player(meta):
    a = meta.get("audio")
    if not a:
        return ""
    return (f'<section class="listen" aria-label="Listen to this lesson">'
            f'<div class="listen-top"><span class="listen-label">Listen · podcast episode</span>'
            f'<span class="listen-len">{mmss(a["seconds"])}</span></div>'
            f'<audio id="ep" controls preload="none" src="../{a["file"]}"></audio>'
            f'<div class="listen-tools"><button class="rate" type="button" aria-label="Playback speed">1×</button>'
            f'</div></section>')


def human_date(iso):
    import datetime as dt
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def build():
    OUT_LESSONS.mkdir(exist_ok=True)
    OUT_FIGS.mkdir(parents=True, exist_ok=True)
    for f in (SRC / "figs").glob("*"):
        shutil.copy(f, OUT_FIGS / f.name)
    lessons = []
    for mf in sorted(SRC.glob("L*.meta.json")):
        meta = json.loads(mf.read_text())
        if DESIGN == "textbook" and not (meta.get("synopsis") or "").strip():
            print(f"WARNING: {mf.name} has no synopsis (required, see README)")
        num = int(meta["number"])
        stem = f"L{num:02d}"
        email = SRC / f"{stem}.email.html"
        mdf = SRC / f"{stem}.md"
        if email.exists():
            auto, body = EmailConverter(email.read_text(), num).run()
        elif mdf.exists():
            auto, body = md_to_html(mdf.read_text(), num)
            if "read_min" in auto:
                auto["read_min"] = int(auto["read_min"])
        else:
            print(f"skip {stem}: no source", file=sys.stderr)
            continue
        body = apply_equations(body, num)
        body = calc.apply(body, num, render_tex)
        body = prose_subscripts(body)
        body = link_refs(body)
        body = glossary(body, num)
        body = brushups(body, num)
        meta["_sources"] = count_sources(body)
        full = {**auto, **meta}
        topic = (meta.get("topic") or "").strip()
        if topic:
            # Title = the lesson's subject; the source's headline title becomes the subtitle;
            # the source's one-line subtitle is kept as "dek" for link previews, the feed and alerts.
            head = auto.get("title") or ""
            pre, sep, rest = head.partition(":")
            if sep and rest.strip() and pre.strip().lower() in topic.lower():
                head = rest.strip()  # "Data Reconciliation: Why…" under topic "Plant Data Reconciliation"
            full["title"] = topic
            full["subtitle"] = meta.get("subtitle") or head
            full["dek"] = meta.get("dek") or auto.get("subtitle", "")
        else:
            print(f"WARNING: {mf.name} has no topic (required, see README)")
        full["number"] = num
        full["date_human"] = human_date(full["date"])
        lessons.append((full, body))
    lessons.sort(key=lambda x: x[0]["number"])
    B = sys.modules[__name__]
    TB = None
    if DESIGN == "textbook":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import textbook as TB
        TB.PUSH = PUSH
    index, calls = [], []
    if PLANT:
        import home as HOME
    for i, (m, body) in enumerate(lessons):
        prev_l = lessons[i - 1][0] if i > 0 else None
        next_l = lessons[i + 1][0] if i + 1 < len(lessons) else None
        html_out = TB.lesson_page(m, body, prev_l, next_l, B) if TB else page(m, body, prev_l, next_l)
        (OUT_LESSONS / f"L{m['number']:02d}.html").write_text(ext_links(html_out))
        entry = {k: m.get(k) for k in ("number", "date", "date_human", "title", "subtitle", "dek", "kicker",
                                        "read_min", "tags", "audio")}
        entry["teaser"] = m.get("teaser") or teaser(m.get("dek") or m.get("subtitle", ""))
        if PLANT:
            entry["place"] = HOME.place_of(m)
            c = HOME.call_of(m)
            if c:
                calls.append(c)
        index.append(entry)
    (ROOT / "lessons.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
    notes = []
    if TB:
        import notes as NOTES
        notes = NOTES.build(B, ROOT)
    if PLANT and index:
        (ROOT / "index.html").write_text(HOME.page(index, calls, json.loads((ROOT / "notes.json").read_text()) if (ROOT / "notes.json").exists() else [], B, TB))
    else:
        (ROOT / "index.html").write_text(TB.home_page(index, B, NOTES.home_section(notes) if TB else "") if TB else index_page(index))
    if TB:
        (ROOT / "lessons.html").write_text(TB.home_page(index, B, archive=True))
    (ROOT / "changelog.html").write_text(TB.changelog_page(index, B) if TB else changelog_page(index))
    terms = ROOT / "terms.html"
    if TB:
        terms.write_text(TB.terms_page(index, B))
        (ROOT / "about.html").write_text(TB.about_page(index, B))
    else:
        for f in (terms, ROOT / "about.html"):
            if f.exists():
                f.unlink()
    site_maps(index, notes)
    prefer_svg()
    bust()
    print(f"built {len(index)} lessons")


def site_maps(index, notes=()):
    """sitemap.xml and robots.txt so search engines find every lesson as the archive grows."""
    urls = ["", "changelog.html"] + (["lessons.html", "terms.html", "about.html"] if DESIGN == "textbook" else []) + [f"lessons/L{m['number']:02d}.html" for m in index] + (["notes.html"] if notes else []) + [n["href"] for n in notes]
    last = {f"lessons/L{m['number']:02d}.html": m["date"] for m in index}
    last.update({n["href"]: n["date"] for n in notes})
    newest = max((m["date"] for m in index), default=None)
    rows = "".join(f"<url><loc>{SITE_URL}{u}</loc>" + (f"<lastmod>{last.get(u, newest)}</lastmod>" if (last.get(u) or newest) else "") + "</url>"
                   for u in urls)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + rows + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n")


def prefer_svg():
    """Use the sharp SVG version of a figure on the site when src/figs has one (the PNG stays for the email)."""
    for page in [*sorted(OUT_LESSONS.glob("L*.html"))]:
        t = page.read_text()
        t2 = re.sub(r'(assets/figs/)([A-Za-z0-9_-]+)\.png', lambda m: m.group(1) + m.group(2) + (".svg" if (SRC / "figs" / (m.group(2) + ".svg")).exists() else ".png"), t)
        if t2 != t:
            page.write_text(t2)


def bust():
    """Append ?v=<content hash> to every local asset URL so browsers and the offline cache
    always fetch a changed file instead of showing a stale copy."""
    import hashlib
    def h(rel):
        f = ROOT / rel
        return hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else None
    pat = re.compile(r'((?:src|href)=")((?:\.\./)?)(assets/[^"?#]+|audio/[^"?#]+)(")')
    for page in [ROOT / "index.html", ROOT / "changelog.html", *([ROOT / "terms.html"] if (ROOT / "terms.html").exists() else []), *([ROOT / "about.html"] if (ROOT / "about.html").exists() else []),
                 *([ROOT / "notes.html"] if (ROOT / "notes.html").exists() else []), *([ROOT / "lessons.html"] if (ROOT / "lessons.html").exists() else []),
                 *sorted(OUT_LESSONS.glob("L*.html")), *sorted((ROOT / "notes").glob("N*.html"))]:
        t = page.read_text()
        t = pat.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + (f"?v={h(m.group(3))}" if h(m.group(3)) else "") + m.group(4), t)
        if DESIGN == "textbook":   # scripts move to the head and hold the first paint, so page transitions show a finished page
            tags = re.findall(r'<script src="[^"]*assets/(?:app|plant)\.js[^"]*" defer></script>\n?', t)
            for x in tags:
                t = t.replace(x, "", 1)
            t = t.replace("</head>", "".join(x.strip().replace(" defer>", ' defer blocking="render">') + "\n" for x in tags) + "</head>", 1)
        page.write_text(t)


def changelog_page(index):
    e = html.escape
    log = json.loads((SRC / "changelog.json").read_text())
    log.sort(key=lambda x: x["date"], reverse=True)
    entries = "".join(
        f'<section class="cl-entry"><div class="cl-date">{e(human_date(x["date"]))}</div>'
        f'<h2>{e(x.get("title", ""))}</h2><ul>' + "".join(f"<li>{e(i)}</li>" for i in x["items"]) + "</ul></section>"
        for x in log)
    eps = sum(1 for m in index if m.get("audio"))
    cells = [("Updates", str(sum(len(x["items"]) for x in log))), ("Last change", human_date(log[0]["date"]) if log else "—"),
             ("Lessons", str(len(index))), ("Episodes", str(eps))]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Changelog — {SITE_TITLE}</title>
<meta name="theme-color" content="#F4F1E6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16181B" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="assets/favicon-64.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="ChE Mētis">
<link rel="stylesheet" href="assets/style.css">
</head>
<body class="page">
<nav class="topbar">{BRAND.format(home="index.html", icon="assets/brand-128.png")}<span class="tb-no"><span class="tb-tag">LOG</span><span class="tb-sec">Changelog</span></span>{THEME_BTN}</nav>
<header class="masthead">
<div class="mh-main">
<div class="kicker">SITE NOTES · WHAT CHANGED</div>
<h1>Changelog</h1>
<p class="subtitle">Changes to the site, the podcast and how each lesson is made. The lessons themselves are listed on the home page.</p>
</div>
{stats_row(cells)}
</header>
<main class="prose changelog">{entries}</main>
<footer class="site-foot"><a href="index.html">All lessons</a> · {SITE_TITLE}</footer>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


def feed(index):
    """Podcast RSS feed (Apple Podcasts compatible). Follow it by URL in the Podcasts app."""
    import datetime as dt
    from email.utils import format_datetime
    x = lambda t: html.escape(t or "", quote=True)
    items = []
    for m in sorted(index, key=lambda m: -m["number"]):
        a = m.get("audio")
        if not a:
            continue
        pub = dt.datetime.fromisoformat(m["date"]).replace(hour=5, tzinfo=dt.timezone.utc)
        link = f"{SITE_URL}lessons/L{m['number']:02d}.html"
        items.append(f"""<item>
<title>Lesson {m['number']:02d} — {x(m['title'])}</title>
<description>{x(m.get('dek') or m.get('subtitle'))} Read the full lesson: {link}</description>
<link>{link}</link>
<guid isPermaLink="false">ej-lesson-{m['number']:02d}</guid>
<pubDate>{format_datetime(pub)}</pubDate>
<enclosure url="{SITE_URL}{a['file']}" length="{a['bytes']}" type="audio/mpeg"/>
<itunes:duration>{a['seconds']}</itunes:duration>
<itunes:episode>{m['number']}</itunes:episode>
<itunes:explicit>false</itunes:explicit>
</item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>{SITE_TITLE}</title>
<link>{SITE_URL}</link>
<atom:link href="{SITE_URL}feed.xml" rel="self" type="application/rss+xml"/>
<language>en-us</language>
<description>Practical judgment for chemical engineers: first principles, the numbers, the money and the judgment calls. Case-study data are illustrative unless a source is cited.</description>
<itunes:author>{AUTHOR}</itunes:author>
<itunes:owner><itunes:name>{AUTHOR}</itunes:name></itunes:owner>
<itunes:image href="{SITE_URL}assets/podcast-cover.jpg"/>
<itunes:category text="Science"/>
<itunes:category text="Education"/>
<itunes:explicit>false</itunes:explicit>
<itunes:type>episodic</itunes:type>
{''.join(items)}
</channel>
</rss>
"""


def index_page(index):
    e = html.escape
    tags = sorted({t for m in index for t in (m.get("tags") or [])})
    chips = "".join(f'<button class="chip" data-tag="{e(t)}">{e(t)}</button>' for t in tags)
    cards = []
    for m in sorted(index, key=lambda x: -x["number"]):
        tg = " ".join(f'<span class="tag">{e(t)}</span>' for t in (m.get("tags") or []))
        cards.append(
            f'<li class="card" data-n="{m["number"]}" data-tags="{e("|".join(m.get("tags") or []))}" '
            f'data-text="{e((m["title"] + " " + (m.get("subtitle") or "") + " " + (m.get("kicker") or "")).lower())}">'
            f'<a href="lessons/L{m["number"]:02d}.html">'
            f'<div class="card-top"><span class="no">{m["number"]:02d}</span><span class="date">{e(m["date_human"])}'
            f' · {m.get("read_min") or 14} min</span>{'<span class="ep-mark">▶ ' + mmss(m['audio']['seconds']) + '</span>' if m.get('audio') else ''}<span class="read-mark" aria-label="read">✓</span></div>'
            f'<h2>{e(m["title"])}</h2><p>{e(m.get("subtitle") or "")}</p><div class="tags">{tg}</div></a></li>')
    n = len(index)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{SITE_TITLE}</title>
<meta name="description" content="Practical judgment for chemical engineers, one real problem at a time.">
<meta name="theme-color" content="#F4F1E6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16181B" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="assets/favicon-64.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="ChE Mētis">
<link rel="stylesheet" href="assets/style.css">
</head>
<body class="home">
<nav class="topbar"><a href="index.html" class="brand" aria-label="ChE Mētis home"><span class="mini-tiles" aria-hidden="true"><span class="mt mt-c">C</span><span class="mt mt-he">He</span></span><span>ChE Mētis</span></a><span class="tb-no"><span class="tb-ed" id="tb-ed" data-ed="{len(index)}"></span></span><button id="theme" class="tb-btn" aria-label="Toggle dark mode"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></nav>
<header class="masthead home-mh">
<div class="mh-brand"><div class="el-tiles" role="img" aria-label="ChE spelled with carbon and helium tiles"><div class="el el-c"><span class="z">6</span><span class="sym">C</span><span class="nm">Carbon</span><span class="am">12.011</span></div><div class="el el-he"><span class="z">2</span><span class="sym">He</span><span class="nm">Helium</span><span class="am">4.0026</span></div></div>
<div class="mh-main">
<div class="kicker">CHEMICAL ENGINEERING JUDGMENT</div>
<h1>{SITE_TITLE}</h1>
<p class="subtitle">Working lessons on how plants really behave: first principles, the numbers, the money, and the judgment calls.</p>
</div></div>
{stats_row(home_stats(index))}
</header>
<p class="byline"><span id="notify" data-url="{e(PUSH.get('worker_url', ''))}" data-key="{e(PUSH.get('vapid_public', ''))}"></span><span id="progress-count"></span></p>
<main class="home-main">
<a id="resume" class="resume" hidden></a>
<input id="q" type="search" placeholder="Search lessons" aria-label="Search lessons" autocomplete="off">
<div class="chips"><button class="chip on" data-tag="">All</button>{chips}</div>
<ol class="cards" reversed>{''.join(cards)}</ol>
<p id="empty" class="empty" hidden>No lessons match.</p>
</main>
<footer class="site-foot"><a href="changelog.html">Changelog</a><br>Case-study data in the lessons are illustrative unless a source is cited. Not engineering advice for a specific plant.</footer>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


if __name__ == "__main__":
    build()
