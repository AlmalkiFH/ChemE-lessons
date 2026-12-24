"""Worked calculations: a ruled block that sets a calculation out line by line, with every line of arithmetic recomputed at build time.

Source (see README, "Worked calculations"):
    HTML lessons       <div data-calc="Title">label | TeX  (one line per step)</div>
    Markdown lessons   ::: calc Title  …  :::
A line starting with "* " is the answer; "## Text" is a small heading that splits a block into cases.
"""
import html
import math
import re
import sys

from bs4 import BeautifulSoup

TOL = 0.02                      # a line's two sides may differ by rounding, never by more than this
UNITS = (1, 60, 3600, 3.6, 8760, 24)   # unit changes allowed inside one line, times any power of ten


def source_div(title, text):
    return f'<div class="calc-src" data-title="{html.escape(title, quote=True)}">{html.escape(text.strip(), quote=False)}</div>'


def _group(s, i):
    """s[i] is '{': return (content, index after the matching '}')."""
    d = 0
    for j in range(i, len(s)):
        d += {"{": 1, "}": -1}.get(s[j], 0)
        if d == 0:
            return s[i + 1:j], j + 1
    raise ValueError("unbalanced braces")


def _expr(t):
    """TeX arithmetic -> Python expression."""
    out, i = "", 0
    while i < len(t):
        if t.startswith(r"\frac", i) or t.startswith(r"\dfrac", i):
            i = t.index("{", i)
            a, i = _group(t, i)
            b, i = _group(t, i)
            out += f"(({_expr(a)})/({_expr(b)}))"
        elif t.startswith(r"\sqrt", i):
            a, i = _group(t, t.index("{", i))
            out += f"sqrt({_expr(a)})"
        elif t.startswith("e^{", i):
            a, i = _group(t, i + 2)
            out += f"exp({_expr(a)})"
        elif t.startswith("^{", i):
            a, i = _group(t, i + 1)
            out += f"**({_expr(a)})"
        elif t[i] == "^":
            out += f"**({t[i + 1]})"
            i += 2
        elif t.startswith(r"\times", i):
            out += "*"
            i += 6
        elif t.startswith(r"\ln", i):
            out += "log"
            i += 3
        elif t.startswith(r"\pi", i):
            out += "pi"
            i += 3
        else:
            out += t[i]
            i += 1
    return out


def value(side):
    """The number a side works out to, or None when it holds symbols."""
    t = re.sub(r"\\text\{[^}]*\}", "", side)
    t = t.replace("{,}", "").replace(r"\%", "").replace(r"\left", "").replace(r"\right", "").replace("[", "(").replace("]", ")")
    t = re.sub(r"\\[,;! ]|\\displaystyle|\s", "", t)
    try:
        x = _expr(t).replace("{", "(").replace("}", ")")
        if not x or re.search(r"[A-Za-z\\]", re.sub(r"sqrt|exp|log|pi", "", x)):
            return None
        x = re.sub(r"(?<=[\d.)])(?=\(|sqrt|exp|log|pi)", "*", x)      # 2(3 + 4), 2√3
        return float(eval(x, {"__builtins__": {}}, {"sqrt": math.sqrt, "exp": math.exp, "log": math.log, "pi": math.pi}))
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError):
        return None


def sides(tex):
    """Split at the equals signs that are not inside braces."""
    out, d, start, i = [], 0, 0, 0
    while i < len(tex):
        d += {"{": 1, "}": -1}.get(tex[i], 0)
        n = 1 if tex[i] == "=" else 7 if tex.startswith(r"\approx", i) else 0
        if n and d == 0:
            out.append(tex[start:i])
            start = i + n
            i += n
        else:
            i += 1
    return out + [tex[start:]]


def check(tex):
    """None when the line's arithmetic holds, otherwise what is wrong."""
    unit = lambda s: "".join(re.findall(r"\\text\{([^}]*)\}|(\\%)", s)[-1]) if re.search(r"\\text\{|\\%", s) else ""
    vals = [(value(s), unit(s)) for s in sides(tex)]
    vals = [v for v in vals if v[0] is not None]
    for (a, ua), (b, ub) in zip(vals, vals[1:]):
        if a == b:
            continue
        if a == 0 or b == 0 or a * b < 0:
            return f"{a:g} is not {b:g}"
        r = b / a
        if abs(r - 1) <= TOL:
            continue
        if ub and ua != ub:     # a unit change
            ok = any(abs(math.log10(r * k) - round(math.log10(r * k))) < math.log10(1 + TOL)
                     for u in UNITS for k in (u, 1 / u))
            if ok:
                continue
        return f"{a:g} is not {b:g}"
    return None


def typeset(tex):
    """Units are written plainly, \\text{kg/m³} or \\text{W/m²·K}; give KaTeX the superscripts and dots it knows."""
    sup = {"²": "2", "³": "3", "⁻¹": "-1"}

    def fix(m):
        t = re.sub("²|³|⁻¹", lambda k: "}^{" + sup[k[0]] + r"}\text{", m[1])
        t = re.sub(r"(?<!\\)\$", r"\\$", t)
        t = t.replace("·", r"}{\cdot}\text{").replace("µ", r"}\mu\text{").replace("°", r"}^{\circ}\text{")
        return (r"\text{" + t + "}").replace(r"\text{}", "")
    tex = re.sub(r"\\text\{([^}]*)\}", fix, tex)
    return re.sub(r"([\d.]+ ?\\times 10\^\{[^}]*\})", r"{\1}", tex)      # 9.5 × 10⁻⁴ never breaks across lines


def parse(text):
    rows = []
    for ln in text.strip().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith("## "):
            rows.append(("case", ln[3:].strip(), ""))
            continue
        kind = "row"
        if ln.startswith("* "):
            kind, ln = "ans", ln[2:]
        label, sep, tex = ln.partition(" | ")
        if not sep:
            raise SystemExit(f'calculation line has no " | ": {ln}')
        rows.append((kind, label.strip(), tex.strip()))
    return rows


def apply(body, num, render_tex):
    soup = BeautifulSoup(body, "html.parser")
    blocks = soup.select("div.calc-src")
    if not blocks:
        return body
    parsed = [parse(b.get_text()) for b in blocks]
    for b, rows in zip(blocks, parsed):
        for _, label, tex in rows:
            bad = check(tex) if tex else None
            if bad:
                print(f'  WARNING L{num:02d} calculation "{b["data-title"]}", line "{label}": {bad}', file=sys.stderr)
    math_ = iter(render_tex([{"tex": r"\displaystyle " + typeset(t), "inline": True} for rows in parsed for _, _, t in rows if t]))
    e = html.escape
    for b, rows in zip(blocks, parsed):
        out = [f'<div class="calc" role="group" aria-label="Calculation: {e(b["data-title"], quote=True)}">'
               f'<div class="calc-t">{e(b["data-title"])}</div>']
        for kind, label, tex in rows:
            if kind == "case":
                out.append(f'<div class="calc-case">{e(label)}</div>')
            else:
                cls = "calc-row ans" if kind == "ans" else "calc-row"
                out.append(f'<div class="{cls}"><span class="calc-l">{e(label)}</span><span class="calc-m math">{next(math_)}</span></div>')
        out.append("</div>")
        b.replace_with(BeautifulSoup("".join(out), "html.parser"))
    return str(soup)
