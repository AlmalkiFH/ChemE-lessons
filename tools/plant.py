"""The home page plate: one engraved elevation of a working plant, drawn in code.

The drawing is permanent. It has twelve named places (PLACES) and every lesson is filed under one of them by the
"place" in its meta file, so a new lesson never needs a new drawing: its place turns red while it is the latest,
and a place with no lesson yet is drawn in pencil. EQ holds pieces first drawn for a lesson (keyed by its number),
X the others. Light comes from the left; shade is ruled lines that tighten towards the dark side."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engrave import *
from equipment import EQ, X
import steam

# ---- the twelve places. A lesson is filed under exactly one: where you would stand when it goes wrong ----
# Laid out as a site is: storage, then the process from left to right, utilities, the control room clear of the
# process, and the flare at the far end. (name on the plate, what belongs there, x0, x1, pieces)
#
# Two stages, each with one scale, so that sizes can be compared:
#   back stage   B: the giants, about 9 units to a metre. Everyone on it (PEOPLE) is 16 units tall
#   front stage  F: machines you can walk up to, about 33 units to a metre, opened to show how they work. The two
#                operators are 62 units tall. A thing too small even for this goes under a loupe (the steam trap)
# Between them the size grows with the ground line: at y = 968 about 18 units to a metre.
# piece = (art, X, ground, scale): the left edge of its box, the line it stands on, and its size. ground None: the
# piece is drawn on the plate's own y and only shifted by X.
B, F = GB, 1095
PLACES = {
 "storage":     ("Storage", "Tanks, spheres, cold vessels and loading", 18, 582, [(10, 14, B, .96), ("sphere", 284, B, .92), (21, 477, B, .45)]),
 "piping":      ("Pumps, pipes|and valves", "Moving liquids: head, surge, valves, insulation", 600, 990, [("corridor", 0, None), (8, 0, None), (2, 266, F, .415), ("pipes", 0, None), (1, 652, F, .75), (5, 859, F, .52)]),
 "heat":        ("Heaters and|exchangers", "Furnaces, shell-and-tube, air coolers", 1008, 1410, [(16, 1012, B, 1.03), (13, 1226, B, 1), (6, 1008, F, .88), ("aircooler", 1204, F, .88)]),
 "reactors":    ("Reactors", "Fixed and fluid beds, stirred tanks, electrolysers", 1428, 1790, [(23, 1422, B, .92), ("fcc", 1550, B, 1), (4, 1445, F, .8), (19, 1622, F, .88)]),
 "distillation":("Distillation", "Columns, trays, reboilers, condensers", 1808, 2156, [(3, 1812, B, 1.06), (14, 1976, B, 1), ("reflux", 1808, F, .88), (20, 1974, F, .9)]),
 "gas":         ("Gas treating", "Absorbers, dryers, separators, membranes", 2174, 2494, [("absorber", 2196, B, 1.05), ("regen", 2318, B, 1.02), ("separator", 2172, F, .8), (17, 2384, F, .74)]),
 "solids":      ("Solids", "Dryers, cyclones, filters, crystals, powders and dust", 2512, 2844, [("solids", 2506, B, .9), ("cyclone", 2648.2, B, .9), ("bagfilter", 2722, B, .9), ("dryer", 2516, F, .9)]),
 "compressors": ("Compressors|and vacuum", "Moving gases: surge, seals, refrigeration, ejectors", 2862, 3220, [("vacuum", 3044, B, 1.12), ("deck", 2858, F, 1), ("recip", 2881.4, F, .76), (12, 3048.4, F, .7), (22, 2878, F-178, .76)]),
 "steam":       ("Steam and|power", "Boilers, turbines, traps and electrical", 3238, 3546, [(18, 3250, B, 1.12), ("turbine", 3236, F, .82), (11, 3396, F, .82)]),
 "cooling":     ("Cooling|and water", "Cooling towers, treatment and effluent", 3564, 3798, [("tower2", 3994, B, 1.02), (9, 3493, B, 1.32), ("basin", 420, None)]),
 "control":     ("Control|room", "Data, alarms, control, economics", 3816, 4042, [("sign", 3816, F-224, 1), ("control", 3816, F, 1), ("crew", 3985, F, 1)]),
 "relief":      ("Relief and|flare", "Relief valves, blowdown and flaring", 4060, 4472, [("flare", 4289.5, B, 1.06), (24, 4058, F, .89), ("sealdrum", 4260, F, .85)]),
}
PEOPLE = [(281, 870), (1201, 870), (1336, 870), (1541, 870), (1796, 870), (1960, 870), (2152, 870), (2306, 870), (2500, 870), (2856, 870), (3230, 870), (4054, 870), (4264, 870), (4274, 870),
          (391, 675), (1831, 170), (2275, 418), (3163, 388), (4386, 198)]
BASE = {1: 942, 2: 970, 5: 934, 22: 562, "sign": 678}       # where a piece stands in its own drawing, if not on 870 or 1095
FAR = ("tower2", 9)      # drawn before the rest of the back stage; tower2 is pale
# Round close-ups beside a question: a lesson's own piece where one is drawn, otherwise its place's.
#   (piece, x, y, radius) in the piece's own coordinates
LENS = {"storage": (10, 180, 730, 165), "piping": (1, 646, 884, 98), "heat": (16, 800, 745, 165), "reactors": (23, 1360, 620, 150), "distillation": (14, 1945, 640, 150), "gas": (17, 1792, 725, 160),
        "solids": ("solids", 65, 560, 150), "compressors": (12, 72, 796, 108), "steam": (18, 2716, 715, 195), "cooling": (9, 120, 740, 150), "control": ("control", 3472, 752, 124), "relief": (24, 2266, 700, 84)}
LENS_ART = {20: (2090, 800, 108), 19: (78, 773, 106), 21: (460, 790, 140), 5: (1131, 866, 86), 13: (1218, 660, 180), 22: (108, 484, 112), 3: (1650, 460, 370), 4: (1514, 726, 140), 2: (437.5, 908, 115), 11: (112, 1004, 70), 6: (998, 770, 116), 8: (893, 778, 62)}

def far():
    """Low ground on the horizon. The sky itself, the sun, the clouds and the title are page layers behind the plate."""
    return '<path class="far" d="M0 838C300 800 520 826 820 806S1500 826 1900 800S2700 822 3200 792S4000 822 4490 804V880H0Z"/>'
def ground():
    g = f'<path class="gr" d="M0 {GB-6}H{W}V{GF}H0Z"/><path class="l gl" d="M0 {GB}H{W}"/>'
    g += P("".join(f"M{f(x)} {f(y)}h{R.randint(16, 90)}" for x, y in ((R.uniform(0, W), GB+10+(GF-GB-18)*R.random()) for _ in range(330))), "t gl")
    g += f'<path class="soil" d="M0 {GF}H{W}V{GS}H0Z"/><path class="l gl" d="M0 {GF}H{W}"/>'
    g += P("".join(f"M{x} {GF+4}l-22 {R.randint(16, 28)}" for x in range(10, W+26, 13)), "t gl")
    g += P("".join(f"M{f(x)} {f(y)}q5 -4 10 0" for x, y in ((R.uniform(0, W), R.uniform(GF+36, GS-8)) for _ in range(190))), "t gl")
    return g + f'<path class="base" d="M0 {GS}H{W}V{H}H0Z"/><path class="l gl" d="M0 {GS}H{W}"/>'
def rack():
    xs = range(1200, 3500, 155)
    return '<g class="rack">' + pipe("M1060 742H3516", 11) + pipe("M1060 760H3516", 9) + pipe("M1060 778H3516", 15) + P("".join(f"M{x} 771v14M{x+3} 771v14" for x in range(1078, 3512, 34)), "t") + P("".join(f"M{x} 734V870M{x-12} 786h24M{x-12} 768h24" for x in xs), "l") + "</g>"

def art_of(a): return (EQ[a]["art"], EQ[a]["box"]) if isinstance(a, int) else (X[a][1], X[a][0])


def fx():
    """the moving steam and water of the cooling towers, where the towers stand"""
    at = {a: (X0-art_of(a)[1][0]*s, gy, s) for _, _, _, _, L in PLACES.values() for a, X0, gy, *z in L if a in (9, "tower2") for s in z}
    (x, g, s), (x2, g2, s2) = at[9], at["tower2"]; rim = lambda g, s: g-(870-steam.RIM)*s
    return (steam.plume("cooling", "pale2", x2+120*s2, rim(g2, s2), s2, 4, 18, 250, 130, "pw-s2", .55) + steam.plume("cooling", "near", x+120*s, rim(g, s), s, 7, 16, 330, 215, "pw-s1")
            + steam.rain("cooling", x+120*s, g, s))
def svg():
    """Two layers of the same size: the still drawing, and above it only the parts that move, so the browser never has to
    repaint the drawing to turn a fan. In the still layer the back row comes first, so nearer pieces cover farther ones."""
    R.seed(11)      # the same drawing on every build
    distant, back, front, live = [], [], [], []
    for k, (name, scope, x0, x1, pieces) in PLACES.items():
        for a, X0, gy, *size in pieces:
            art, (x, y, w, h) = art_of(a); s = size[0] if size else 1
            if gy is None: tr = f"translate({X0} 0)" if X0 else ""
            else: tr = f"translate({f(X0-x*s)} {f(gy-BASE.get(a, 870 if y+h < 900 else 1095)*s)})" + (f" scale({s})" if s != 1 else "")
            head = f'<g class="unit{" pale" if a == "tower2" else ""}" data-p="{k}" data-a="{a}"' + (f' transform="{tr}"' if tr else "") + (f' style="--k:{s**-.5:.3f}"' if s != 1 else "") + ">"
            g = head + f'<rect class="hit" x="{x}" y="{y}" width="{w}" height="{h}"/><g class="art">{MOVING.sub("", art)}</g></g>'
            (distant if a in FAR else back if gy == B else front).append(g)
            mv = "".join(MOVING.findall(art))
            if mv:
                live.append(head + f'<g class="art">{mv}</g></g>')
    labs = []
    for k, (name, scope, x0, x1, pieces) in PLACES.items():
        c = (x0+x1)/2; ls = name.split("|")
        labs.append(f'<g class="lab" data-p="{k}" tabindex="0" role="button" aria-label="{name.replace("|", " ")}"><rect class="hit" x="{x0-8}" y="{GS+2}" width="{x1-x0+16}" height="{H-GS-2}"/><path class="br" d="M{x0} {GS+12}v9H{x1}v-9"/>'
                    + "".join(f'<text x="{f(c)}" y="{GS+57+i*48}">{t}</text>' for i, t in enumerate(ls)) + "</g>")
    box = f'viewBox="0 0 {W} {H}"'
    return (f'<div id="plate"><div class="wipe"><div class="wi"><svg class="still" {box} role="group" aria-label="Engraved elevation of a working plant in twelve named places. Each place holds the lessons about it.">'
            + "".join([far(), rack(), ground()] + distant + back + ['<g class="folk">' + ''.join(man(x, y, .31) for x, y in PEOPLE) + '</g>'] + front + labs) + f'</svg><svg class="life" {box} aria-hidden="true">' + "".join(live) + '</svg>' + fx() + '</div></div><i class="glow" aria-hidden="true"></i><i class="nib" aria-hidden="true"></i></div>')
def places():
    return [dict(k=k, n=v[0].replace("|", " "), s=v[1], x=(v[2]+v[3])/2) for k, v in PLACES.items()]
def lens(number, place):
    return [str(number), *LENS_ART[number]] if number in LENS_ART else [str(LENS[place][0]), *LENS[place][1:]]
