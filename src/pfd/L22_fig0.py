# -*- coding: utf-8 -*-
"""Lesson 22 PFD: generic three-stage steam-ejector vacuum system on column C-1. Illustrative."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SUB, EQ, INK, BLUE, GREEN, CYAN, RUST, LIQ, SHELL
from pfd_lib import PFDSymbols
OUT = sys.argv[1] if len(sys.argv) > 1 else "L22_fig0.svg"
d = PID(1400, 940); sym = PFDSymbols(d)
d.title("THREE-STAGE STEAM-EJECTOR VACUUM SYSTEM ON COLUMN C-1",
        "Each ejector (J) lifts the gas one step in pressure; each condenser (E) removes the steam before the next step", stamp=False)
YJ, YC, YH = 262, 452, 148          # ejector axis, condenser axis, steam header
SX = [140, 476, 846]                # suction-chamber centres
EX = [430, 800, 1170]               # condenser centres
LAB = 13
# condensers and column located first
cond = [sym.place("shell_tube", x, YC, width=215, height=62, lw=2.0, defer=True) for x in EX]
col = sym.place("tower", 140, 650, width=66, height=260, lw=2.0, defer=True)
# steam header and drops into each nozzle
sin = sym.place("process_input", 1330, YH, height=30, mirror=True, defer=True)
jl = [x - 58 for x in SX]
d.pipe(f"M {sin.bbox[0]},{YH} L {jl[0]-24},{YH} L {jl[0]-24},{YJ} L {jl[0]},{YJ}", RUST, arrow=True)
for k in (1, 2):
    d.pipe(f"M {jl[k]-24},{YH} L {jl[k]-24},{YJ} L {jl[k]},{YJ}", RUST, arrow=True)
d.txt(1346, YH - 26, "MOTIVE STEAM", size=LAB, weight="bold", fill=RUST, anchor="end")
# process gas path (green): column -> J-1 -> E-1 -> J-2 ...
DX = [x + 170 for x in SX]          # diffuser outlet
INX = [x - 75 for x in EX]; OUTX = [x + 46 for x in EX]
top, bot = YC - 31, YC + 31
d.pipe(f"M 140,{col.bbox[1]+2} L 140,{YJ+26}", GREEN, arrow=True)
for k in range(3):
    d.pipe(f"M {DX[k]},{YJ} L {INX[k]},{YJ} L {INX[k]},{top}", GREEN, arrow=True)
for k in range(2):
    d.pipe(f"M {OUTX[k]},{top-7} L {OUTX[k]},{YJ+26}", GREEN, arrow=True)
vout = sym.place("process_output", 1330, YJ, height=30, defer=True)
d.pipe(f"M {OUTX[2]},{top-7} L {OUTX[2]},{YJ} L {vout.bbox[0]},{YJ}", GREEN)
d.txt(1346, YJ - 48, "OFF-GAS", size=LAB, weight="bold", fill=GREEN, anchor="end")
d.txt(1346, YJ - 32, "to treatment", size=12, fill=SUB, anchor="end")
# cooling water in series
win = sym.place("process_input", 232, YC, height=30, defer=True)
wout = sym.place("process_output", 1330, YC, height=30, defer=True)
L = [c.port("W1") for c in cond]; R = [c.port("E1") for c in cond]
d.pipe(f"M {win.bbox[2]},{YC} L {L[0][0]},{YC}", CYAN, arrow=True)
d.pipe(f"M {R[0][0]},{YC} L {L[1][0]},{YC}", CYAN, arrow=True)
d.pipe(f"M {R[1][0]},{YC} L {L[2][0]},{YC}", CYAN, arrow=True)
d.pipe(f"M {R[2][0]},{YC} L {wout.bbox[0]},{YC}", CYAN)
d.txt(216, YC + 38, "COOLING", size=LAB, weight="bold", fill=CYAN)
d.txt(216, YC + 54, "WATER", size=LAB, weight="bold", fill=CYAN)
# hotwell
hx0, hx1, hy0, hy1, hl = 370, 1270, 700, 790, 730
d.add(f'<rect x="{hx0}" y="{hl}" width="{hx1-hx0}" height="{hy1-hl}" fill="{LIQ}"/>')
d.add(f'<path d="M {hx0},{hy0} L {hx0},{hy1} L {hx1},{hy1} L {hx1},{hy0}" fill="none" stroke="{EQ}" stroke-width="2"/>')
d.add(f'<line x1="{hx0+5}" y1="{hl}" x2="{hx1-5}" y2="{hl}" stroke="{BLUE}" stroke-width="1.2" stroke-dasharray="7,5"/>')
for x in EX:
    d.pipe(f"M {x},{bot} L {x},{hl+34}", BLUE, arrow=True)
d.txt(1000, 776, "T-1", size=15, weight="bold"); d.txt(1034, 776, "HOTWELL", size=12, fill=SUB)
d.txt(EX[0] + 14, 600, "SEAL LEG", size=12, weight="bold", fill=BLUE)
d.txt(EX[0] + 14, 616, "drains by gravity", size=12, fill=SUB)
d.txt(EX[0] + 14, 632, "about 10 m high", size=12, fill=SUB)
# column feed and bottoms
fin = sym.place("process_input", 52, 730, height=26, defer=True)
d.pipe(f"M {fin.bbox[2]},730 L 107,730", BLUE, arrow=True)
d.pipe(f"M 140,{col.bbox[3]} L 140,812 L 250,812", BLUE, arrow=True)
d.txt(40, 706, "FEED", size=12, fill=SUB); d.txt(258, 816, "BOTTOMS", size=12, fill=SUB)
for p in cond + [col, sin, vout, win, wout, fin]: p.draw()
d.txt(186, 640, "C-1", size=15, weight="bold"); d.txt(186, 657, "VACUUM", size=12, fill=SUB); d.txt(186, 672, "COLUMN", size=12, fill=SUB)
nm = ["INTERCONDENSER", "INTERCONDENSER", "AFTERCONDENSER"]
for k, x in enumerate(EX):
    d.txt(x + 14, bot + 24, f"E-{k+1}", size=15, weight="bold"); d.txt(x + 14, bot + 40, nm[k], size=11.5, fill=SUB)
# ejectors with their internals
def ejector(cx, tag):
    a = YJ
    x0, x1, xt0, xt1, x2 = cx - 46, cx + 30, cx + 82, cx + 108, cx + 172
    d.add(f'<path d="M {x0},{a-26} L {x1},{a-26} L {xt0},{a-10} L {xt1},{a-10} L {x2},{a-20} L {x2},{a+20} L {xt1},{a+10} '
          f'L {xt0},{a+10} L {x1},{a+26} L {x0},{a+26} Z" fill="{SHELL}" stroke="{EQ}" stroke-width="2" stroke-linejoin="round"/>')
    # nozzle: converging-diverging
    d.add(f'<path d="M {x0-12},{a-9} L {x0+14},{a-9} L {x0+26},{a-3.5} L {x0+54},{a-8} L {x0+54},{a+8} L {x0+26},{a+3.5} L {x0+14},{a+9} L {x0-12},{a+9} Z" '
          f'fill="#f3d9cc" stroke="{RUST}" stroke-width="1.6" stroke-linejoin="round"/>')
    d.add(f'<path d="M {x0+58},{a} L {xt0+14},{a}" fill="none" stroke="{RUST}" stroke-width="2" marker-end="url(#aRust)"/>')
    d.txt(cx + 84, a - 24, tag, size=15, weight="bold")
for k, x in enumerate(SX): ejector(x, f"J-{k+1}")
d.txt(SX[0] + 60, YJ + 40, "nozzle, then diffuser", size=12, fill=SUB)
# pressure points
def pi(n, x, y, bx, by):
    d.lead(x, y, bx, by); d.bubble(bx, by, "PI", str(n))
for k in range(3):
    sx = 140 if k == 0 else OUTX[k-1]
    pi(2*k+1, sx, 352, sx + 48, 352)
    pi(2*k+2, INX[k] , 330, INX[k] + 48, 330) if False else pi(2*k+2, INX[k], 340, INX[k] - 46, 340)
d.txt(60, 866, "Illustrative and generic. PI-1 to PI-6: pressure points for a survey, one before and one after each ejector. "
      "Not shown: controls, isolation, spare ejectors, relief, pumps.", size=12, fill=SUB)
d.legend([("Process gas and vapour", GREEN, False), ("Motive steam", RUST, False), ("Cooling water", CYAN, False), ("Liquid", BLUE, False)], y=895, gap=230, size=12.5)
d.revision("Rev A · conceptual", y=912)
d.save(OUT)
