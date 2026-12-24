"""Steam and rain of the cooling towers: small page layers over the plate, not part of the drawing.

Only transform and opacity change, on a dozen small elements, so the browser moves them on the graphics chip and never
repaints the engraving. Each puff is born inside the rim, rises, drifts downwind (to the right), grows and fades. Its first
position is written on the element, so where nothing may move the plume still stands there, frozen."""
import math, random
from engrave import f

RIM = 430                       # the rim of a tower in its own drawing; its middle is x = 120
def puff(p, curls):
    """a billow: its fill has no edge below, so it melts into the one that follows; only the lobes and a few curls are drawn"""
    d = f"M{p[0][0]} {p[0][1]}" + "".join(f"A{f(math.dist(a, b)*.55)} {f(math.dist(a, b)*.55)} 0 0 1 {b[0]} {b[1]}" for a, b in zip(p, p[1:]))
    return f'<path class="mf" d="{d}Q{(p[0][0]+p[-1][0])/2:.0f} 118 {p[0][0]} {p[0][1]}Z"/><path class="ml" d="{d}"/><path class="mc" d="{curls}"/>'
SHAPES = [puff([(16, 84), (4, 62), (16, 40), (40, 36), (50, 14), (80, 4), (108, 16), (134, 18), (150, 40), (172, 52), (174, 76), (160, 88)], "M36 62q6 -22 28 -20M88 32q14 -12 28 -4M130 74q18 -2 18 -20"),
          puff([(12, 80), (8, 54), (30, 42), (34, 20), (62, 8), (88, 18), (112, 4), (140, 16), (148, 40), (170, 50), (176, 72), (164, 86)], "M28 70q2 -18 20 -20M66 40q10 -14 26 -12M122 44q14 2 16 16"),
          puff([(18, 88), (2, 72), (8, 48), (34, 44), (44, 22), (70, 22), (90, 4), (120, 10), (134, 30), (160, 36), (172, 58), (166, 82)], "M40 74q-6 -20 14 -26M96 28q12 -8 24 2M140 56q14 6 10 22M66 62q12 -10 26 -2")]
KIN = ((1, 0, 0), (.88, -9, 1), (1.1, 6, 0), (.94, 10, 1), (1.06, -7, 1), (.86, 4, 0), (1.12, -3, 1), (.92, 9, 0), (1.02, -10, 1))      # size, sideways step, mirrored: no two alike

def pose(u, H, W):
    """where a puff is, a part u of the way through its life: (x, y, size, opacity), x and y in tower units from the rim"""
    return W*u**1.75, 50-(H+50)*u**.86, .7+1.02*u, min(1, u/.05)*(1 if u < .34 else max(0, 1-(u-.34)/.66)**1.25)
def frames(name, H, W, pale=1, size=1, bw=180, bh=106):
    ks = (0, .05, .14, .24, .34, .46, .58, .7, .85, 1)
    return f"@keyframes {name}{{" + "".join(f"{f(k*100)}%{{transform:translate({f(x/bw*100)}%,{f(y/bh*100)}%) scale({z*size:.2f});opacity:{o*pale:.2f}}}" for k in ks for x, y, z, o in [pose(k, H, W)]) + "}"

def plume(place, a, cx, rim, s, n, secs, H, W, name, pale=1, w0=150, w1=410, W_=4490, H_=1310):
    """the box ends level with the rim, so a puff shows only once it has risen out of the mouth (the mouth itself is painted steam
    in the drawing). A plain crop on purpose: a curved one, or one half-transparent box round them all, is slow in Safari"""
    x0, x1, y0, y1 = cx-w0*s, cx+w1*s, rim-(H+70)*s, rim+1*s
    out = ""
    for i in range(n):
        u = (n-1-i)/n + .5/n; x, y, z, o = pose(u, H, W); k, dx, flip = KIN[i % 9]; d = SHAPES[i % 3]
        if flip: d = f'<g transform="matrix(-1 0 0 1 180 0)">{d}</g>'
        out += (f'<i style="--k:{k};--d:{dx};transform:translate({f(x/180*100)}%,{f(y/106*100)}%) scale({z:.2f});opacity:{o*pale:.2f};animation:{name} {secs}s {-u*secs:.2f}s linear infinite"><svg viewBox="0 0 180 106">{d}</svg></i>')
    box = f"left:{f((x0)/W_*100)}%;top:{(y0)/H_*100:.2f}%;width:{(x1-x0)/W_*100:.2f}%;height:{(y1-y0)/H_*100:.2f}%"
    pos = f"--pw:{180*s/(x1-x0)*100:.2f}%;--pl:{(cx-90*s-x0)/(x1-x0)*100:.2f}%;--pt:{(rim-53*s-y0)/(y1-y0)*100:.2f}%"
    return f'<div class="fx steam {a}" data-p="{place}" style="{box};{pos}">{out}</div>'

def rain(place, cx, base, s, W_=4490, H_=1310):
    """falling water in two sheets, a near one and a far one: each is one picture, two storeys tall, that slides down by one"""
    R = random.Random(5); w, y0, y1 = 180, 749, 858; T = y1-y0
    x0, top = cx-w/2*s, base-(870-y0)*s
    def sheet(n, lo, hi):
        d = ""
        for i in range(n):
            x, y, l = (i+R.uniform(.15, .85))*w/n, R.uniform(0, T), R.uniform(lo, hi)
            d += "".join(f"M{f(x)} {f(y+k*T)}v{f(l)}" for k in (-1, 0, 1))
        return d
    vb = f'viewBox="0 0 {w} {2*T}" preserveAspectRatio="none"'
    s1 = f'<i class="r1"><svg {vb}><path class="w2" d="{sheet(48, 6, 12)}{sheet(48, 5, 10)}{sheet(36, 5, 10)}"/></svg></i>'
    s2 = f'<i class="r2"><svg {vb}><path class="w3" d="{sheet(34, 14, 28)}{sheet(26, 10, 20)}"/><path class="w1" d="{sheet(44, 11, 24)}{sheet(34, 9, 18)}"/></svg></i>'
    sp = "".join(f'<i class="sp" style="animation-delay:{-.24*k:.2f}s"><svg viewBox="0 0 {w} 12"><path class="w1" d="' + "".join(f"M{f(x)} 10l-3.500 -5M{f(x+2)} 10l3.500 -5M{f(x+1)} 7.500v-5" for x in (R.uniform(4, w-6) for _ in range(11))) + '"/></svg></i>' for k in range(3))
    return f'<div class="fx wet" data-p="{place}" style="left:{x0/W_*100:.3f}%;top:{top/H_*100:.3f}%;width:{w*s/W_*100:.3f}%;height:{T*s/H_*100:.3f}%">{s1}{s2}{sp}</div>'

# on a phone the title stands lower over the towers, so the plume is shorter there and is gone before it reaches the letters
CSS = ("/* steam from the two cooling towers, written by tools/steam.py */\n" + frames("pw-s1", 330, 215) + "\n" + frames("pw-s2", 250, 130, .55) + "\n" + frames("pw-s3", 172, 160, 1, .84)
       + "\n@media (max-width: 760px) and (prefers-reduced-motion: no-preference) { html.tb .pw #plate .steam.near i { animation-name: pw-s3 !important; } }"
       + "\n@media (max-width: 760px) and (prefers-reduced-motion: reduce) { html.tb .pw #plate .steam.near i:nth-child(-n+3) { display: none; } }")
