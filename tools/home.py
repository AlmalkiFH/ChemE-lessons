"""index.html: the plant (tools/plant.py), the latest lesson, one question a day, the lessons by place and the latest note.

The page keeps the same length however many lessons there are: twelve places, five recent lessons, one question.
The full list by date is lessons.html (tools/textbook.py, contents_page). To go back to the old home page, set
"home": "contents" in src/site.json and rebuild."""
import html, json, random, re
from collections import Counter
import plant

e = html.escape
POOL = 40        # the question of the day rotates through this many of the newest questions
FALLBACK = "control"


_r = random.Random(5)
STARS = "".join(f'<circle cx="{_r.randint(4, 996)}" cy="{_r.randint(4, 330)}" r="{_r.choice((.6, .8, 1.1))}"/>' for _ in range(110))
_cloud = lambda n, w, h, d, c: f'<svg class="cloud {n}" viewBox="0 0 {w} {h}"><path class="cf" d="{d}Z"/><path class="cl" d="{c}"/></svg>'
CLOUDS = (_cloud("c1", 300, 60, "M4 52C20 34 52 40 66 26S116 4 146 16S196 14 214 28S276 34 296 52", "M4 52C20 34 52 40 66 26S116 4 146 16S196 14 214 28S276 34 296 52M60 44C84 34 110 40 132 32M176 42C200 34 222 40 246 42")
          + _cloud("c2", 240, 46, "M4 40C24 24 50 30 70 16S130 6 156 18S212 26 236 40", "M4 40C24 24 50 30 70 16S130 6 156 18S212 26 236 40M52 34C78 26 104 32 126 26")
          + _cloud("c3", 200, 40, "M4 34C20 20 46 26 62 14S112 6 132 16S178 22 196 34", "M4 34C20 20 46 26 62 14S112 6 132 16S178 22 196 34M46 30C68 22 90 28 108 24"))
BIRDS = '<div class="birds"><svg viewBox="0 0 120 50">' + "".join(f'<g transform="translate({x} {y}) scale({k})"><path class="bird" style="animation-delay:{d}s" d="M-11 -5Q-5 -8 0 0Q5 -8 11 -5"/></g>' for x, y, k, d in ((20, 26, 1, 0), (48, 14, .8, -.3), (74, 32, .7, -.55), (98, 18, .6, -.2))) + "</svg></div>"


def place_of(meta, warn=True):
    """The lesson's place; a missing or unknown one never stops a build, it goes to the control room."""
    p = (meta.get("place") or "").strip()
    if p in plant.PLACES:
        return p
    if warn:
        print(f"WARNING: L{meta['number']:02d}.meta.json has no valid place (one of {', '.join(plant.PLACES)}); filed under {FALLBACK}")
    return FALLBACK


def glue(t):
    """Keep a number and its unit on one line."""
    return re.sub(r"(\d) (?=(?:%|°C|K|m|mm|cm|m²|m³|bar|barg|bara|kPa|MPa|kW|MW|s|min|h|kg|t)(?![\w]))", "\\1\u00a0", t)
def call_of(meta, required_from=25):
    """The lesson's question, checked: {"q", "options": [{"text", "right", "why"}, ...]} with exactly one right answer."""
    c, n = meta.get("call"), meta["number"]
    if not c:
        if n >= required_from:
            print(f"WARNING: L{n:02d}.meta.json has no call (the home page question, required, see README)")
        return None
    ok = isinstance(c, dict) and c.get("q") and 2 <= len(c.get("options") or []) <= 3 and all(o.get("text") and o.get("why") for o in c["options"]) \
        and sum(bool(o.get("right")) for o in c["options"]) == 1
    if not ok:
        print(f"WARNING: L{n:02d}.meta.json: call needs q and 2 or 3 options with text and why, exactly one of them right; left off the home page")
        return None
    return {"n": n, "q": glue(c["q"]), "o": [{"t": glue(o["text"]), "ok": 1 if o.get("right") else 0, "w": glue(o["why"])} for o in c["options"]], "v": plant.lens(n, place_of(meta, False))}


def page(index, calls, notes, B, TB):
    L = sorted(index, key=lambda m: m["number"])
    last = L[-1]
    url = lambda m: f'lessons/L{m["number"]:02d}.html'
    mins = lambda m: m.get("read_min") or 14
    data = {"lessons": [dict(n=m["number"], t=m["title"], s=m.get("subtitle") or "", r=mins(m), d=m["date_human"], a=bool(m.get("audio")), g=m.get("tags") or [], p=m["place"]) for m in L],
            "places": plant.places(), "calls": sorted(calls, key=lambda c: -c["n"])[:POOL], "width": plant.W}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tags = Counter(t for m in L for t in (m.get("tags") or []))
    chips = '<button class="on" data-t="">All</button>' + "".join(f'<button data-t="{e(t)}">{e(t)}</button>' for t, _ in sorted(tags.items(), key=lambda x: (-x[1], x[0])))
    row = lambda m: f'<li><a href="{url(m)}"><span>{e(m["title"])}</span><i>{mins(m)} min</i></a></li>'
    note = ""
    if notes:
        N = max(notes, key=lambda n: n["number"])
        note = (f'<div><p class="r">Note {N["number"]}, the short read</p><h2>{e(N["alert_title"])}</h2><em>{e(N["teaser"])}</em>'
                f'<div class="two"><a class="go" href="notes/N{N["number"]:03d}.html">Read, {N["read_min"]} min</a><a class="lk" href="notes.html">All {len(notes)} notes</a></div></div>')
    name = plant.PLACES[last["place"]][0].replace("|", " ").lower()
    desc = "Practical judgment for chemical engineers: one working plant, and a lesson behind every part of it on why it misbehaves and what an experienced engineer would do."
    listen = f'<a class="lk" href="{url(last)}">Listen</a>' if last.get("audio") else ""
    return f"""<!DOCTYPE html>
<html lang="en" class="tb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{B.SITE_TITLE}</title>
<meta name="description" content="{e(desc)}">
{TB.og(B.SITE_TITLE, desc, "", B)}
{TB.HEAD_LINKS.format(r='')}
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/textbook.css">
<link rel="stylesheet" href="assets/plant.css">
</head>
<body class="plant">
{TB.topbar('index.html', '', '', extra=TB.nav())}
<div class="pw" id="pw">
<script>var a=' first';try{{if(sessionStorage.getItem('ej-plant'))a=' seen-before'}}catch(e){{}}document.getElementById('pw').className+=a</script>
<main>
<section class="hero" id="hero">
<div class="sky" aria-hidden="true"><div class="rules"></div><div class="orb" id="orb"><svg viewBox="-52 -52 104 104"><circle class="disc" r="50"/><path class="dark" id="moon" d=""/></svg></div>{CLOUDS}{BIRDS}</div>
<div class="mast"><p class="sub"><span class="gr" lang="grc" title="mētis: practical wisdom, the skill that comes from experience">μῆτις</span>Practical Judgment for Chemical Engineers</p><h1><span>ChE Mētis</span></h1></div>
<svg class="stars" viewBox="0 0 1000 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{STARS}</svg>
<div class="stage"><div class="scr" id="scr">{plant.svg()}</div></div>
<div class="wh"><button class="whole" id="whole" hidden>Whole plant</button></div>
</section>
<div class="bar" id="bar" role="group" aria-label="Go to a part of the plant"></div>
<p class="say">Tap any part of the plant to learn why it misbehaves and what an experienced engineer would do about it.</p>
<div class="in"><div class="cap" id="cap" aria-live="polite"><div class="c"><p class="e">Latest lesson, in {e(name)}</p><h2>{e(last["title"])}</h2><p class="s">{e(last.get("subtitle") or "")}</p></div><div class="d"><a class="go" href="{url(last)}">Read, {mins(last)} min</a>{listen}</div></div>
<div class="play"><span id="cnt">{len(L)} lessons</span><button class="lk" id="rp">Watch the plant being drawn</button></div></div>
<section class="call"><div class="in"><div><h2>Your call</h2><p id="cq"></p><div id="co"></div><div id="cw" aria-live="polite"></div></div><div class="lens" id="lens" aria-hidden="true"></div></div></section>
<section class="key in" id="key"><div class="kh"><h2>Lessons by place</h2><input id="find" type="search" placeholder="Search every lesson" aria-label="Search every lesson" autocomplete="off"></div><div id="chips" role="group" aria-label="Subjects">{chips}</div><div class="cols" id="cols"></div><ol class="rows" id="hits" hidden></ol><p id="zero" hidden></p>
<div class="new"><div><h2>Recent lessons</h2><ol class="rows rec" id="rec">{"".join(row(m) for m in L[::-1][:5])}</ol><a class="lk" href="lessons.html">All {len(L)} lessons, by date</a></div>{note}</div></section>
</main>
<footer id="foot"><div class="in"><span>Case-study data in the lessons are illustrative unless a source is cited. Not engineering advice for a specific plant.</span><nav aria-label="More"><a class="lk" href="terms.html">Glossary</a><a class="lk" href="about.html">About</a><a class="lk" href="changelog.html">Changelog</a></nav></div></footer>
<svg class="line" id="line" aria-hidden="true"></svg>
</div>
<script type="application/json" id="plant-data">{blob}</script>
<script src="assets/app.js" defer></script>
<script src="assets/plant.js" defer></script>
</body>
</html>
"""
