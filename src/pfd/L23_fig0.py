# -*- coding: utf-8 -*-
"""Lesson 23 PFD: generic four-bed SO2 converter with interbed coolers and interpass absorption. Illustrative."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SUB, EQ, INK, BLUE, GREEN, CYAN, RUST, LIQ, SHELL
from pfd_lib import PFDSymbols
OUT = sys.argv[1] if len(sys.argv) > 1 else "L23_fig0.svg"
d = PID(1400, 940); sym = PFDSymbols(d)
d.title("FOUR-BED SO\u2082 CONVERTER WITH INTERBED COOLING AND INTERPASS ABSORPTION",
        "Gas heats up in each adiabatic catalyst bed and is cooled before the next; SO\u2083 is absorbed before bed 4", stamp=False)
CX, X0, X1, Y0, Y1 = 640, 565, 715, 240, 840
r1 = sym.place("vessel", CX, (Y0+Y1)/2, width=X1-X0, height=Y1-Y0, lw=2.2, defer=True)
BEDS = [(284, 334), (440, 490), (600, 640), (722, 790)]
PLATES = [380, 540, 680]
YO = [350, 510, 660]; YR = [420, 580]          # bed outlets (right wall), returns above beds 2 and 3
EXC = 890; EW, EH = 150, 44
ex = [sym.place("hx", EXC, YO[k], width=EW, height=EH, lw=2.0, defer=True) for k in range(3)]
t1 = sym.place("packed_tower", 1180, 610, width=74, height=300, lw=2.0, defer=True)
# feed: cooled gas from boiler + hot bypass, mixed, into top
YF, YB = 185, 140
fin = sym.place("process_input", 140, YF, height=28, defer=True)
bin_ = sym.place("process_input", 140, YB, height=28, defer=True)
top = r1.wall("N", CX)
d.pipe(f"M {fin.bbox[2]},{YF} L {CX},{YF} L {CX},{top[1]}", GREEN, arrow=True)
d.pipe(f"M {bin_.bbox[2]},{YB} L 420,{YB} L 420,{YF}", GREEN)
d.add(f'<circle cx="420" cy="{YF}" r="3.2" fill="{GREEN}"/>')
d.txt(60, YF + 34, "SO\u2082 GAS FROM SULFUR BURNER", size=12, weight="bold", fill=GREEN)
d.txt(60, YF + 50, "after waste-heat boiler (cooled)", size=11.5, fill=SUB)
d.txt(60, YB - 22, "HOT GAS BYPASSING THE BOILER", size=12, weight="bold", fill=GREEN)
# interbed loops
for k in range(2):
    a = r1.wall("E", YO[k]); w = ex[k].port("W1") if "W1" in ex[k].ports else (ex[k].bbox[0], YO[k])
    e = ex[k].port("E1") if "E1" in ex[k].ports else (ex[k].bbox[2], YO[k])
    b = r1.wall("E", YR[k]); xr = 1010
    d.pipe(f"M {a[0]},{YO[k]} L {w[0]},{YO[k]}", GREEN, arrow=True)
    d.pipe(f"M {e[0]},{YO[k]} L {xr},{YO[k]} L {xr},{YR[k]} L {b[0]},{YR[k]}", GREEN, arrow=True)
# bed 3 -> E-3 -> T-1 bottom
a = r1.wall("E", YO[2]); w = (ex[2].bbox[0], YO[2]); e = (ex[2].bbox[2], YO[2])
YT_IN = 728; tin = t1.wall("W", YT_IN)
d.pipe(f"M {a[0]},{YO[2]} L {w[0]},{YO[2]}", GREEN, arrow=True)
d.pipe(f"M {e[0]},{YO[2]} L 1080,{YO[2]} L 1080,{YT_IN} L {tin[0]},{YT_IN}", GREEN, arrow=True)
# T-1 top -> around -> bottom of R-1 (bed 4 fed from below)
tt = t1.wall("N", 1180); bot = r1.wall("S", CX); YL = 872
d.pipe(f"M 1180,{tt[1]} L 1180,420 L 1300,420 L 1300,{YL} L {CX},{YL} L {CX},{bot[1]}", GREEN, arrow=True)
d.txt(1290, 410, "SO\u2083-free gas, reheated", size=11.5, fill=SUB, anchor="end")
d.txt(1290, 395, "(reheat exchangers not shown)", size=11, fill=SUB, anchor="end")
# bed 4 outlet (left wall) -> final absorber and stack
YP = 700; pa = r1.wall("W", YP)
pout = sym.place("process_output", 150, YP, height=28, mirror=True, defer=True)
d.pipe(f"M {pa[0]},{YP} L {pout.bbox[2]},{YP}", GREEN)
d.txt(60, YP + 36, "TO FINAL ABSORBER", size=12, weight="bold", fill=GREEN)
d.txt(60, YP + 52, "and stack", size=11.5, fill=SUB)
# acid on T-1
ai = t1.wall("N", 1160); ao = t1.wall("S", 1180)
d.pipe(f"M 1100,{t1.bbox[1]+40} L {t1.bbox[0]},{t1.bbox[1]+40}", BLUE, arrow=True)
d.pipe(f"M 1180,{ao[1]} L 1180,{ao[1]+38}", BLUE, arrow=True)
d.txt(1092, t1.bbox[1]+44, "STRONG ACID", size=11.5, weight="bold", fill=BLUE, anchor="end")
d.txt(1168, ao[1]+34, "ACID OUT", size=11.5, weight="bold", fill=BLUE, anchor="end")
# coolant stubs
for k in range(3):
    x = EXC; ty = YO[k] - EH/2; by = YO[k] + EH/2
    d.pipe(f"M {x+40},{ty-26} L {x+40},{ty}", CYAN, arrow=True)
    d.pipe(f"M {x-40},{ty} L {x-40},{ty-26}", CYAN, arrow=True)
d.txt(EXC, YO[0] - EH/2 - 34, "coolant (steam raising or gas\u2013gas)", size=11, fill=CYAN, anchor="middle")
for p in ex + [r1, t1, fin, bin_, pout]: p.draw()
# catalyst beds inside R-1
for i, (ya, yb) in enumerate(BEDS):
    d.add(f'<rect x="{X0+6}" y="{ya}" width="{X1-X0-12}" height="{yb-ya}" fill="#efe3c8" stroke="{EQ}" stroke-width="1.2"/>')
    for xx in range(X0+6, X1-6, 12):
        d.add(f'<line x1="{xx}" y1="{yb}" x2="{min(xx+(yb-ya)*0.5, X1-6)}" y2="{ya if xx+(yb-ya)*0.5 <= X1-6 else yb-(X1-6-xx)*2}" stroke="#b9a77c" stroke-width="0.8"/>')
    d.txt(CX, (ya+yb)/2 + 5, f"BED {i+1}", size=12.5, weight="bold", anchor="middle")
for yp in PLATES:
    d.add(f'<line x1="{X0}" y1="{yp}" x2="{X1}" y2="{yp}" stroke="{EQ}" stroke-width="3"/>')
d.txt(X0 - 12, 820, "R-1", size=15, weight="bold", anchor="end"); d.txt(X0 - 12, 836, "CONVERTER", size=11.5, fill=SUB, anchor="end")
for k in range(3):
    d.txt(EXC, YO[k] + EH/2 + 18, f"E-{k+1}", size=14, weight="bold", anchor="middle")
d.txt(1180 + 52, 760, "T-1", size=15, weight="bold"); d.txt(1180 + 52, 776, "INTERPASS", size=11.5, fill=SUB); d.txt(1180+52, 791, "ABSORBER", size=11.5, fill=SUB)
# instruments: TIC-1 on bed-1 inlet acting on bypass valve TV-1; TI-2 bed-1 outlet; AI-1 stack SO2
tv = d.cvalve(300, YB, "TV-1", actuator="above", tag_dy=24)
YTIC = 212
d.lead(CX, YTIC, CX + 68, YTIC); d.bubble(CX + 90, YTIC, "TIC", "1", shared=True)
d.sig(f"M {CX+90},{YTIC-22} L {CX+90},100 L 300,100 L 300,{tv[1]-2}")
d.lead(760, YO[0], 760, YO[0] + 13); d.bubble(760, YO[0] + 35, "TI", "2", shared=True)
d.lead(300, YP, 300, YP - 44); d.bubble(300, YP - 66, "AI", "1", shared=True)
d.txt(330, YP - 92, "SO\u2082 at stack", size=11, fill=SUB)
d.txt(60, 902, "Illustrative and generic. Gas flows down through beds 1\u20133 and up through bed 4. Not shown: blower, sulfur burner, boiler, reheat exchangers, "
      "final absorber, isolation, relief and start-up heater.", size=11.5, fill=SUB)
d.legend([("Process gas", GREEN, False), ("Sulfuric acid", BLUE, False), ("Coolant", CYAN, False)], y=150, gap=170, size=12.5, x=840)
d.revision("Rev A \u00b7 conceptual", y=916)
d.save(OUT)
