"""Drawing tools for the home page plate: lines, vessels, pipes, valves and shade, as strings of SVG.

Classes: o outline, l line, t thin line, k solid, cut opened-up interior, q liquid, coil tubes, ring bubble (see assets/plant.css).
A group whose class is in MOVING is lifted onto the moving layer; keep those few and small, and never nest a <g> in one."""
import math, random, re
R = random.Random(7)
W, H, GB, GF, GS = 4490, 1310, 870, 1100, 1186      # width, height, back-row grade, front edge, foot of the soil      # sheet, back-row grade, front edge of the ground
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
def P(d, c="l", **k): return f'<path class="{c}" d="{d}"{"".join(f" {a.replace("_","-")}={chr(34)}{v}{chr(34)}" for a, v in k.items())}/>'
def rect(x, y, w, h, c="o", r=0): return f'<rect class="{c}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"' + (f' rx="{r}"' if r else "") + "/>"
def circ(x, y, r, c="o"): return f'<circle class="{c}" cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>'
def line(x1, y1, x2, y2, c="l"): return P(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}", c)
DARK = (.5, .6, .685, .755, .815, .865, .905, .94, .97)
def shade_v(x, y, w, h, top=0, bot=0):
    return P("".join(f"M{f(x+w*k)} {f(y+top*(1-(1-(2*k-1)**2)**.5))}V{f(y+h-bot*(1-(1-(2*k-1)**2)**.5))}" for k in DARK) + f"M{f(x+w*.06)} {f(y+top*.5)}V{f(y+h-bot*.5)}", "t")
def shade_h(x, y, w, h, r=0):
    return P("".join(f"M{f(x+r*(1-(1-(2*k-1)**2)**.5))} {f(y+h*k)}H{f(x+w-r*(1-(1-(2*k-1)**2)**.5))}" for k in DARK), "t")
def vessel(x, y, w, h, dome=None, c="o", shade=True):
    """vertical vessel with dished heads; y is the crown, h the full height"""
    d = dome or w*.28
    s = P(f"M{f(x)} {f(y+d)}C{f(x)} {f(y-d*.33)} {f(x+w)} {f(y-d*.33)} {f(x+w)} {f(y+d)}V{f(y+h-d)}C{f(x+w)} {f(y+h+d*.33)} {f(x)} {f(y+h+d*.33)} {f(x)} {f(y+h-d)}Z", c)
    if shade: s += shade_v(x, y+d*.45, w, h-d*.9, d*.6, d*.6) + P(f"M{f(x)} {f(y+d)}H{f(x+w)}M{f(x)} {f(y+h-d)}H{f(x+w)}", "t")
    return s
def drum(x, y, w, h, c="o", shade=True):
    d = h*.3
    s = P(f"M{f(x+d)} {f(y)}H{f(x+w-d)}C{f(x+w+d*.33)} {f(y)} {f(x+w+d*.33)} {f(y+h)} {f(x+w-d)} {f(y+h)}H{f(x+d)}C{f(x-d*.33)} {f(y+h)} {f(x-d*.33)} {f(y)} {f(x+d)} {f(y)}Z", c)
    if shade: s += shade_h(x+2, y, w-4, h, d*.7) + P(f"M{f(x+d)} {f(y)}V{f(y+h)}M{f(x+w-d)} {f(y)}V{f(y+h)}", "t")
    return s
BORE = {False: "pi", True: "pi liq", "gas": "pi gas"}
def pipe(d, w=11, full=False, wall=4.6):
    """full: a pipe that is running, drawn with what is in it: True for liquid (tan, streaks), "gas" for vapour (pale, loose dots). Draw a pipe before the vessel it enters, so that the
    vessel's wall closes the joint; end a loose end on a flange()"""
    return f'<path class="po" d="{d}" stroke-width="{w}"/><path class="{BORE[full]}" d="{d}" stroke-width="{f(w-wall)}"/>'
def joined(*lines):
    """pipes that open into each other, as (path, width, full): every outline first, then every bore, so no wall runs across a tee"""
    return "".join(f'<path class="po" d="{d}" stroke-width="{w}"/>' for d, w, _ in lines) + "".join(f'<path class="{BORE[full]}" d="{d}" stroke-width="{f(w-4.6)}"/>' for d, w, full in lines)
def vapour(d1, d2): return P(d1, "ga") + P(d2, "gb")      # gas moving along two lines side by side: loose dots, where a liquid has streaks
def flange(x, y, w, vert=True): return rect(x-w/2, y-3, w, 6) if vert else rect(x-3, y-w/2, 6, w)
def bow(x, y, a=15, b=11, c="o"): return P(f"M{x-a} {y-b}L{x+a} {y+b}V{y-b}L{x-a} {y+b}Z", c)
def saddle(x, y0, y1, w=26): return P(f"M{x-w/2} {y0}L{x-w/2-4} {y1}H{x+w/2+4}L{x+w/2} {y0}Z", "o")
def skirt(x, y, w, base=GB): return P(f"M{x} {y}L{x-5} {base}H{x+w+5}L{x+w} {y}Z", "o") + P("".join(f"M{f(x+w*k)} {y}L{f(x+w*k+(k-.5)*10)} {base}" for k in DARK[2:]), "t") + P(f"M{x+w/2-7} {base}v-14a7 7 0 0 1 14 0v14", "l")
def platform(x, y, w): return P(f"M{x} {y}h{w}", "l") + P(f"M{x} {y-15}h{w}" + "".join(f"M{f(x+i*w/4)} {y}v-15" for i in range(5)), "t")
def ladder(x, y0, y1): return P(f"M{x} {y0}V{y1}M{x+8} {y0}V{y1}" + "".join(f"M{x} {y}h8" for y in range(int(y0)+6, int(y1), 10)), "t")
def dots(x, y, w, h, n, r=1.6, c="k"): return "".join(circ(x+R.random()*w, y+R.random()*h, r*(.7+.6*R.random()), c) for _ in range(n))
def plume(x, y, s=1, c="t"):
    return f'<g class="plume">' + P(f"M{x} {y}c{-14*s} {-14*s} {10*s} {-26*s} {-4*s} {-42*s}s{8*s} {-30*s} {-6*s} {-50*s}M{x+7*s} {y}c{12*s} {-16*s} {-8*s} {-28*s} {8*s} {-46*s}s{-6*s} {-26*s} {10*s} {-44*s}M{x+15*s} {y}c{14*s} {-12*s} {4*s} {-26*s} {18*s} {-38*s}s{0} {-24*s} {14*s} {-34*s}", c) + "</g>"

MOVING = re.compile(r'<g class="(?:plume|fan|flame|stir|drip|rise|spin|lift|puls|flow|vap|bob|rod|vane)[^"]*"[^>]*>.*?</g>', re.S)
def move(cls, art, delay=None): return f'<g class="{cls}"' + (f' style="animation-delay:{delay}s"' if delay is not None else "") + f">{art}</g>"
def handvalve(x, y, a=15, b=11, up=17, w=20):
    """a gate valve: the stem rises from the middle of the body, through its bonnet, to the wheel"""
    return bow(x, y, a, b) + P(f"M{x} {y}V{y-b-up}", "l") + P(f"M{x-5} {y-b*.55:.1f}h10l-2 {-b*.6:.1f}h-6Z", "o") + P(f"M{x-w/2} {y-b-up}h{w}M{x-w/2} {y-b-up-2.5}v5M{x+w/2} {y-b-up-2.5}v5", "l")
def flanged(x, y, w=22, vert=False):
    """a pair of flanges on a pipe; vert for a pipe that runs upright"""
    return (rect(x-w/2, y-6, w, 5) + rect(x-w/2, y+1, w, 5)) if vert else (rect(x-6, y-w/2, 5, w) + rect(x+1, y-w/2, 5, w))
def ball_shade(cx, cy, r, ks=(.34, .47, .59, .69, .775, .845, .9, .945), a=62):
    """meridians that tighten towards the dark side of a sphere"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return P("".join(f"M{f(cx+r*k*c)} {f(cy-r*s)}A{f(r*k)} {f(r)} 0 0 1 {f(cx+r*k*c)} {f(cy+r*s)}" for k in ks), "t")
def wave(x, y, n, step=18, h=5): return f"M{f(x)} {f(y)}q{f(step/2)} {-h} {f(step)} 0" + f"t{f(step)} 0"*(n-1)
def fins(x, y, w, h, n): return P("".join(f"M{f(x)} {f(y+h*(i+.5)/n)}h{f(w)}" for i in range(n)), "t")
def motor(x, y, w, h, feet=True):
    """electric motor: finned body, fan cowl at the free end, terminal box, feet"""
    return ((P(f"M{f(x+w*.18)} {f(y+h)}v6h{f(w*.16)}v-6M{f(x+w*.6)} {f(y+h)}v6h{f(w*.16)}v-6", "o") if feet else "") + rect(x, y, w*.8, h, "o", 3) + fins(x+2, y+2, w*.8-4, h-4, max(5, int(h/5)))
            + P(f"M{f(x+w*.8)} {f(y-1)}h{f(w*.13)}q{f(w*.07)} 0 {f(w*.07)} {f(h*.2)}v{f(h*.6+2)}q0 {f(h*.2)} {f(-w*.07)} {f(h*.2)}h{f(-w*.13)}Z", "o") + rect(x+w*.24, y-h*.2, w*.3, h*.2+1, "o", 1))
def sub(x0, y0, w, h, x, y, s, art):
    """a part drawn at another size: its corner x0, y0 lands on x, y. A nested <svg>, so it can sit inside a moving group"""
    return f'<svg x="{f(x)}" y="{f(y)}" width="{f(w*s)}" height="{f(h*s)}" viewBox="{x0} {y0} {w} {h}" overflow="visible" style="--k:{s**-.5:.2f}">{art}</svg>'
def upvalve(x, y, a=11, b=8, out=15, w=16):
    """a gate valve in a pipe that runs upright, handwheel to the right"""
    return P(f"M{x-b} {y-a}L{x+b} {y+a}H{x-b}L{x+b} {y-a}Z", "o") + P(f"M{x} {y}H{x+b+out}", "l") + P(f"M{x+b+out} {y-w/2}v{w}", "l")
def man(x, y, s=1): return circ(x, y-46*s, 5.5*s, "k") + P(f"M{x-8*s} {y-47*s}h{16*s}M{x-6*s} {y-49*s}a{6*s} {6*s} 0 0 1 {12*s} 0Z", "l") + P(f"M{x-6*s} {y-39*s}h{12*s}l{2*s} {20*s}h{-4*s}l{1*s} {19*s}h{-5*s}l{-1*s} {-15*s}l{-2*s} {15*s}h{-5*s}l{2*s} {-19*s}h{-3*s}Z", "k")
def trace(p, r, step=1.0):
    """walk a pipe route with swept bends of radius r (a number, or one per bend): [(x, y, direction)] every `step` units"""
    out, cur = [], p[0]
    def seg(a, b):
        n = max(1, int(math.dist(a, b)/step)); d = math.atan2(b[1]-a[1], b[0]-a[0])
        out.extend((a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, d) for i in range(n))
    for i in range(1, len(p)-1):
        a, v, b = p[i-1], p[i], p[i+1]; R_ = r[i-1] if isinstance(r, (list, tuple)) else r
        d1, d2 = math.atan2(v[1]-a[1], v[0]-a[0]), math.atan2(b[1]-v[1], b[0]-v[0]); th = (d2-d1+math.pi) % (2*math.pi)-math.pi
        t = R_*math.tan(abs(th)/2); s = (v[0]-t*math.cos(d1), v[1]-t*math.sin(d1)); seg(cur, s)
        k = 1 if th > 0 else -1; cx, cy = s[0]-k*R_*math.sin(d1), s[1]+k*R_*math.cos(d1); n = max(2, int(abs(th)*R_/step))
        out.extend((cx+k*R_*math.sin(d1+th*j/n), cy-k*R_*math.cos(d1+th*j/n), d1+th*j/n) for j in range(n)); cur = (v[0]+t*math.cos(d2), v[1]+t*math.sin(d2))
    seg(cur, p[-1]); return out + [(*p[-1], out[-1][2])]
def route(p, r):
    """the same route as a path: straights, and arcs at the bends"""
    d, n = f"M{f(p[0][0])} {f(p[0][1])}", len(p)
    for i in range(1, n-1):
        a, v, b = p[i-1], p[i], p[i+1]; R_ = r[i-1] if isinstance(r, (list, tuple)) else r
        d1, d2 = math.atan2(v[1]-a[1], v[0]-a[0]), math.atan2(b[1]-v[1], b[0]-v[0]); th = (d2-d1+math.pi) % (2*math.pi)-math.pi; t = R_*math.tan(abs(th)/2)
        d += f"L{f(v[0]-t*math.cos(d1))} {f(v[1]-t*math.sin(d1))}A{f(R_)} {f(R_)} 0 0 {1 if th > 0 else 0} {f(v[0]+t*math.cos(d2))} {f(v[1]+t*math.sin(d2))}"
    return d + f"L{f(p[-1][0])} {f(p[-1][1])}"
def across(q, w): return f"M{f(q[0]+math.sin(q[2])*w/2)} {f(q[1]-math.cos(q[2])*w/2)}L{f(q[0]-math.sin(q[2])*w/2)} {f(q[1]+math.cos(q[2])*w/2)}"
def jacketed(p, r, w, band=44):
    """an insulated pipe: metal jacket with a strap at every joint, the bends built from short gores"""
    q = trace(p, r); s = pipe(route(p, r), w)
    s += "".join(P("M" + "L".join(f"{f(x-math.sin(a)*o)} {f(y+math.cos(a)*o)}" for x, y, a in q[::6]), "t") for o in (w*.12, w*.24, w*.34))
    last = -99; straps, gores = "", ""
    for i, c in enumerate(q):
        bend = 0 < i < len(q)-1 and abs(q[i+1][2]-q[i-1][2]) > .004
        if bend and i-last >= 11: gores += across(c, w-3); last = i
        elif not bend and i-last >= band: straps += across(q[i-2], w) + across(q[min(i+2, len(q)-1)], w); last = i
    return s + P(gores, "t") + P(straps, "l")
def arrow(x, y, a=0, s=1, c="ar"):
    """a solid flow arrow with its middle on x, y, turned by a degrees; .72 fits inside a pipe"""
    return f'<g transform="translate({x} {y}) rotate({a}) scale({s})">' + P("M-12 -2.500H2V-7.500L13 0L2 7.500V2.500H-12Z", c) + "</g>"
def stream(p, r, w, gaps=()):
    """liquid moving along a route in a pipe of bore w: two thin, uneven streaks either side of the middle (one down the
    middle would look like a road). Leaves out the stretches inside `gaps` (boxes x0, y0, x1, y1): valves and other bodies"""
    out = ""
    for o, c in ((-w*.17, "fa"), (w*.17, "fb")):
        d, run, tr = "", [], trace(p, r)
        for i, (x, y, a) in enumerate(tr + [(0, 0, 0)]):
            if i == len(tr) or any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in gaps):
                if len(run) > 12:
                    keep = [q for j, q in enumerate(run) if j in (0, len(run)-1) or run[j+1][2] != run[j-1][2] and (j % 5 == 0 or run[j][2] in (run[j-1][2], run[j+1][2]))]
                    d += "M" + "L".join(f"{f(u)} {f(v)}" for u, v, _ in keep)
                run = []
            else: run.append((x-math.sin(a)*o, y+math.cos(a)*o, a))
        out += P(d, c)
    return out
