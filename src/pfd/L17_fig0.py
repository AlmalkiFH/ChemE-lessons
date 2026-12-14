# -*- coding: utf-8 -*-
"""Lesson 17 PFD: molecular-sieve gas dehydration. Inlet cooler E-101 (TI-101), filter coalescer F-101,
adsorber V-101A on line (downflow, PDI-101, outlet moisture AT-101), V-101B regenerating (upflow hot gas
from H-101, outlet temperature TI-102), regen cooler E-102 and knockout drum V-102. Illustrative, generic."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SIG, SUB, EQ, INK, RED, BLUE, GREEN, CYAN
from pfd_lib import PFDSymbols

OUT = sys.argv[1] if len(sys.argv) > 1 else "L17_fig0.svg"
d = PID(1400, 940)
sym = PFDSymbols(d)
HOT = "#a34a28"
d.title("MOLECULAR-SIEVE GAS DEHYDRATION: ONE TOWER DRYING, ONE REGENERATING",
        "Wet gas flows down through V-101A; a hot dry slipstream flows up through V-101B to drive its water off",
        stamp=False)

Y_HDR, Y_IN, Y_REG, Y_RIN, Y_DRY = 175, 300, 235, 760, 830
XA, XB = 620, 900
# equipment
fin = sym.place("process_input", 70, Y_IN, height=34, defer=True)
e101 = sym.place("hx", 215, Y_IN, height=56, defer=True)
f101 = sym.place("vessel", 420, 330, width=90, height=170, defer=True)
A = sym.place("packed_bed_reactor", XA, 480, width=130, height=330, defer=True)
B = sym.place("packed_bed_reactor", XB, 480, width=130, height=330, defer=True)
h101 = sym.place("hx", 1080, Y_RIN, height=56, defer=True)
e102 = sym.place("hx", 1080, Y_REG, height=56, defer=True)
v102 = sym.place("vessel", 1225, 300, width=80, height=150, defer=True)
fout = sym.place("process_output", 1330, Y_DRY, height=34, defer=True)
rout = sym.place("process_output", 1330, 120, height=34, defer=True)

# wet gas: feed -> E-101 -> F-101 side -> top -> header -> A top
w = e101.port("W1"); e = e101.port("E1")
d.pipe(f"M {fin.bbox[2]},{Y_IN} L {w[0]},{w[1]}", BLUE)
d.pipe(f"M {e[0]},{e[1]} L {f101.bbox[0]},{Y_IN}", BLUE, arrow=True)
fn = f101.port("N1"); an = A.port("N1")
d.pipe(f"M {fn[0]},{fn[1]} L {fn[0]},{Y_HDR} L {an[0]},{Y_HDR} L {an[0]},{an[1]}", BLUE, arrow=True)
fs1 = f101.port("S1")
d.pipe(f"M {fs1[0]},{fs1[1]} L {fs1[0]},{fs1[1]+50}", BLUE, arrow=True, width=1.8)
# dry gas: A bottom -> down -> right -> product
a_s = A.port("S1")
d.pipe(f"M {a_s[0]},{a_s[1]} L {a_s[0]},{Y_DRY} L {fout.bbox[0]},{Y_DRY}", BLUE, arrow=True)
# regen slipstream: branch at x=1250 up to Y_RIN, left through H-101 to B bottom (upflow)
XS = 1250
hw, he = h101.port("W1"), h101.port("E1"); bs = B.port("S1")
d.pipe(f"M {XS},{Y_DRY} L {XS},{Y_RIN} L {he[0]},{Y_RIN}", BLUE, arrow=True)
d.pipe(f"M {hw[0]},{Y_RIN} L {bs[0]},{Y_RIN} L {bs[0]},{bs[1]}", HOT, arrow=True)
# regen out: B top -> up -> right -> E-102 -> V-102 -> top -> regen gas out
bn = B.port("N1"); ew, ee = e102.port("W1"), e102.port("E1"); vw = (v102.bbox[0], Y_REG + 20)
d.pipe(f"M {bn[0]},{bn[1]} L {bn[0]},{Y_REG} L {ew[0]},{Y_REG}", HOT, arrow=True)
d.pipe(f"M {ee[0]},{Y_REG} L {v102.bbox[0]},{Y_REG}", BLUE, arrow=True)
vn, vs = v102.port("N1"), v102.port("S1")
d.pipe(f"M {vn[0]},{vn[1]} L {vn[0]},120 L {rout.bbox[0]},120", BLUE, arrow=True)
d.pipe(f"M {vs[0]},{vs[1]} L {vs[0]},{vs[1]+45}", BLUE, arrow=True, width=1.8)

for o in (fin, e101, f101, A, B, h101, e102, v102, fout, rout):
    o.draw()

# bed internals: zones in A (saturated / MTZ / dry) and B (being heated)
def zones(o, sat_frac, mtz_frac, label=True):
    x0, y0, x1, y1 = o.bbox
    top, bot = y0 + 42, y1 - 42
    H = bot - top
    ys = top + sat_frac * H; ym = ys + mtz_frac * H
    d.add(f'<rect x="{x0+6}" y="{top}" width="{x1-x0-12}" height="{ys-top}" fill="#c9dcef" stroke="none"/>')
    d.add(f'<rect x="{x0+6}" y="{ys}" width="{x1-x0-12}" height="{ym-ys}" fill="#f1cf9e" stroke="none"/>')
    d.add(f'<rect x="{x0+6}" y="{ym}" width="{x1-x0-12}" height="{bot-ym}" fill="#f3f6f8" stroke="none"/>')
    for yy in (top, bot):
        d.add(f'<line x1="{x0+6}" y1="{yy}" x2="{x1-6}" y2="{yy}" stroke="{EQ}" stroke-width="1.2" stroke-dasharray="5,3"/>')
    if label:
        cx = (x0 + x1) / 2
        d.txt(cx, (top + ys) / 2 + 4, "SATURATED", size=9.5, weight="bold", fill=SUB, anchor="middle")
        d.txt(cx, (ys + ym) / 2 + 4, "MTZ", size=9.5, weight="bold", fill=INK, anchor="middle")
        d.txt(cx, (ym + bot) / 2 + 4, "DRY SIEVE", size=9.5, weight="bold", fill=SUB, anchor="middle")
zones(A, 0.45, 0.10)
x0, y0, x1, y1 = B.bbox
d.add(f'<rect x="{x0+6}" y="{y0+42}" width="{x1-x0-12}" height="{y1-y0-84}" fill="#f6e3d6" stroke="none"/>')
for yy in (y0 + 42, y1 - 42):
    d.add(f'<line x1="{x0+6}" y1="{yy}" x2="{x1-6}" y2="{yy}" stroke="{EQ}" stroke-width="1.2" stroke-dasharray="5,3"/>')
d.txt(XB, 470, "4A SIEVE", size=9.5, weight="bold", fill=SUB, anchor="middle")
d.txt(XB, 486, "BEING HEATED", size=9.5, weight="bold", fill=SUB, anchor="middle")

# tags
d.txt(XA - 78, 650, "V-101A", size=13, weight="bold", anchor="end")
d.txt(XA - 78, 666, "ADSORBING", size=10, fill=SUB, anchor="end")
d.txt(XA - 78, 680, "(downflow)", size=9.5, fill=SUB, anchor="end")
d.txt(XB + 78, 650, "V-101B", size=13, weight="bold")
d.txt(XB + 78, 666, "REGENERATING", size=10, fill=SUB)
d.txt(XB + 78, 680, "(upflow)", size=9.5, fill=SUB)
d.txt(215, Y_IN + 48, "E-101", size=12, weight="bold", anchor="middle")
d.txt(215, Y_IN + 63, "INLET COOLER", size=9.5, fill=SUB, anchor="middle")
d.txt(f101.bbox[0] - 8, 438, "F-101", size=12, weight="bold", anchor="end")
d.txt(f101.bbox[0] - 8, 453, "FILTER COALESCER", size=9.5, fill=SUB, anchor="end")
d.txt(fs1[0] + 8, fs1[1] + 46, "LIQUIDS TO DRAIN", size=9.5, fill=SUB)
d.txt(1080, Y_RIN + 48, "H-101", size=12, weight="bold", anchor="middle")
d.txt(1080, Y_RIN + 63, "REGEN GAS HEATER", size=9.5, fill=SUB, anchor="middle")
d.txt(1080, Y_REG - 52, "E-102", size=12, weight="bold", anchor="middle")
d.txt(1080, Y_REG - 38, "REGEN COOLER", size=9.5, fill=SUB, anchor="middle")
d.txt(1225 + 50, 330, "V-102", size=12, weight="bold")
d.txt(1225 + 50, 345, "REGEN KO DRUM", size=9.5, fill=SUB)
d.txt(vs[0] + 8, vs[1] + 42, "WATER", size=9.5, fill=SUB)
d.txt(118, Y_IN - 14, "WET GAS", size=11, fill=SUB)
d.txt(1120, Y_DRY + 22, "DRY GAS TO COLD BOX", size=11, fill=SUB)
d.txt(1105, 104, "REGEN GAS TO INLET", size=11, fill=SUB)
d.txt(1140, Y_RIN - 12, "~10 % SLIPSTREAM", size=9.5, fill=SUB)

# instruments
xt = 310
d.lead(xt, Y_IN, xt, Y_IN + 52)
d.bubble(xt, Y_IN + 74, "TI", "101", shared=True)
# PDI-101 across V-101A
xp = 760
yt, yb = A.bbox[1] + 70, A.bbox[3] - 70
d.lead(A.bbox[2], yt, xp, yt); d.lead(xp, yt, xp, 458)
d.lead(A.bbox[2], yb, xp, yb); d.lead(xp, yb, xp, 502)
d.bubble(xp, 480, "PDI", "101", shared=True)
# AT-101 on dry gas
xa = 760
d.lead(xa, Y_DRY, xa, Y_DRY - 30)
d.bubble(xa, Y_DRY - 52, "AT", "101", shared=True)
d.txt(xa + 28, Y_DRY - 48, "MOISTURE", size=9.5, fill=SUB)
# TI-102 regen outlet
xr = 980
d.lead(xr, Y_REG, xr, Y_REG + 40)
d.bubble(xr, Y_REG + 62, "TI", "102", shared=True)

# notes
nx, ny = 70, 520
d.txt(nx, ny, "BASIS (ILLUSTRATIVE)", size=11, weight="bold", ls=0.4)
for k, line in enumerate([
        "Generic 4A molecular-sieve unit ahead of a",
        "cryogenic plant. Wet gas flows down; regeneration",
        "gas flows up, heated, then cooled to drop its water.",
        "Not shown: third tower of a 2+1 unit, switching",
        "valves, relief, isolation, regen compressor,",
        "cooling step, line numbers."]):
    d.txt(nx, ny + 20 + 16 * k, line, size=10, fill=SUB if k < 3 else INK)

d.legend([("Process gas", BLUE, False), ("Hot regeneration gas", HOT, False)],
         y=892, gap=230, size=11.5)
d.revision("Rev A · conceptual", y=914)
d.save(OUT)
print("saved", OUT)
