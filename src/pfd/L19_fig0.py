# -*- coding: utf-8 -*-
"""Lesson 19 PFD: alkaline water electrolyser EL-301 with mixed lye circulation. Illustrative, generic."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SIG, SUB, EQ, INK, RED, BLUE, GREEN, CYAN
from pfd_lib import PFDSymbols
OUT = sys.argv[1] if len(sys.argv) > 1 else "L19_fig0.svg"
d = PID(1400, 940); sym = PFDSymbols(d)
OXY = "#a34a28"
d.title("ALKALINE WATER ELECTROLYSER WITH A SHARED LYE CIRCUIT",
        "Each gas leaves EL-301 with its own lye; the two lye streams join again at P-304, which is one path for crossover", stamp=False)
# stack box 560-840 x 400-620, diaphragm at 700
X0, X1, Y0, Y1, XD = 560, 840, 390, 610, 700
v2 = sym.place("vessel", 300, 300, width=110, height=210, level=0.5, defer=True)
v3 = sym.place("vessel", 1100, 300, width=110, height=210, level=0.5, defer=True)
p = sym.place("pump", 520, 752, height=46, mirror=False, defer=True)
hx = sym.place("hx", 615, 730, height=54, defer=True)
h_out = sym.place("process_output", 60, 130, height=34, mirror=True, defer=True)
o_out = sym.place("process_output", 1330, 130, height=34, defer=True)
Y2 = 340                                   # two-phase inlets to separators
# two-phase from stack tops to separators
d.pipe(f"M 630,{Y0} L 630,{Y2-50} L {v2.bbox[2]},{Y2-50}", GREEN, arrow=True)
d.pipe(f"M 770,{Y0} L 770,{Y2-50} L {v3.bbox[0]},{Y2-50}", OXY, arrow=True)
# gas out
n2, n3 = v2.port("N1"), v3.port("N1")
d.pipe(f"M {n2[0]},{n2[1]} L {n2[0]},130 L {h_out.bbox[2]},130", GREEN, arrow=True)
d.pipe(f"M {n3[0]},{n3[1]} L {n3[0]},130 L {o_out.bbox[0]},130", OXY, arrow=True)
# lye return: both bottoms to pump suction
s2, s3 = v2.port("S1"), v3.port("S1"); w = p.port("W1"); e = p.port("E1")
d.pipe(f"M {s2[0]},{s2[1]} L {s2[0]},{w[1]} L {w[0]},{w[1]}", BLUE, arrow=True)
d.pipe(f"M {s3[0]},{s3[1]} L {s3[0]},850 L 400,850 L 400,{w[1]+2}", BLUE, arrow=True)
# discharge -> cooler -> stack bottoms
hw, he = hx.port("W1"), hx.port("E1")
d.pipe(f"M {e[0]},{e[1]} L {hw[0]},{hw[1]}", BLUE, arrow=True)
d.pipe(f"M {he[0]},{he[1]} L {XD},{he[1]} L {XD},668", BLUE)
d.pipe(f"M 630,{Y1+2} L 630,668 L 770,668 L 770,{Y1+2}", BLUE)
d.pipe(f"M 630,668 L 630,{Y1+2}", BLUE, arrow=True); d.pipe(f"M 770,668 L 770,{Y1+2}", BLUE, arrow=True)
for o in (v2, v3, p, hx, h_out, o_out): o.draw()
# stack with one cell shown
d.add(f'<rect x="{X0}" y="{Y0}" width="{X1-X0}" height="{Y1-Y0}" fill="#f7f8fa" stroke="{EQ}" stroke-width="2.2"/>')
d.add(f'<rect x="{X0+30}" y="{Y0+14}" width="{X1-X0-60}" height="{Y1-Y0-28}" fill="#dce8f5"/>')
for x in (X0+30, X1-42): d.add(f'<rect x="{x}" y="{Y0+14}" width="12" height="{Y1-Y0-28}" fill="{EQ}"/>')
d.add(f'<line x1="{XD}" y1="{Y0+14}" x2="{XD}" y2="{Y1-14}" stroke="{EQ}" stroke-width="5" stroke-dasharray="5,4"/>')
import random; random.seed(3)
for k in range(16): d.add(f'<circle cx="{X0+50+random.random()*28:.1f}" cy="{Y0+24+k*10.5:.1f}" r="{2.2+random.random()*2:.1f}" fill="#fff" stroke="{GREEN}" stroke-width="1.3"/>')
for k in range(9): d.add(f'<circle cx="{X1-78+random.random()*28:.1f}" cy="{Y0+26+k*18.5:.1f}" r="{2.2+random.random()*2:.1f}" fill="#fff" stroke="{OXY}" stroke-width="1.3"/>')
d.pipe(f"M {XD-45},{Y0+118} L {XD+42},{Y0+118}", GREEN, arrow=True, width=1.8)
d.txt(XD-8, Y0+104, "H₂", size=11, fill=INK, weight="bold", anchor="end"); d.txt(XD+8, Y0+104, "slips across", size=9.5, fill=SUB)
d.txt(X0-14, 470, "CATHODE (−)", size=10.5, weight="bold", anchor="end"); d.txt(X0-14, 485, "makes hydrogen", size=9.5, fill=SUB, anchor="end")
d.txt(X1+14, 470, "ANODE (+)", size=10.5, weight="bold"); d.txt(X1+14, 485, "makes oxygen", size=9.5, fill=SUB)
d.txt(XD, 366, "DIAPHRAGM", size=9.5, weight="bold", anchor="middle"); d.lead(XD, 371, XD, Y0+13)
d.txt(X1+14, 560, "EL-301", size=14, weight="bold"); d.txt(X1+14, 577, "STACK (one cell of many shown)", size=9.5, fill=SUB)
# equipment tags
d.txt(v2.bbox[0]-12, 330, "V-302", size=13, weight="bold", anchor="end"); d.txt(v2.bbox[0]-12, 346, "HYDROGEN", size=9.5, fill=SUB, anchor="end"); d.txt(v2.bbox[0]-12, 359, "SEPARATOR", size=9.5, fill=SUB, anchor="end")
d.txt(v3.bbox[2]+12, 330, "V-303", size=13, weight="bold"); d.txt(v3.bbox[2]+12, 346, "OXYGEN", size=9.5, fill=SUB); d.txt(v3.bbox[2]+12, 359, "SEPARATOR", size=9.5, fill=SUB)
d.txt(520, 800, "P-304", size=12, weight="bold", anchor="middle"); d.txt(520, 815, "LYE PUMP", size=9.5, fill=SUB, anchor="middle")
d.txt(640, 782, "E-305", size=12, weight="bold", anchor="middle"); d.txt(640, 797, "LYE COOLER", size=9.5, fill=SUB, anchor="middle")
d.txt(415, 840, "lye from both sides mixes here", size=10, fill=SUB)
d.txt(90, 106, "HYDROGEN", size=11, fill=SUB); d.txt(1310, 106, "OXYGEN", size=11, fill=SUB, anchor="end")
d.txt(480, Y2-62, "hydrogen + lye", size=10, fill=SUB, anchor="middle"); d.txt(900, Y2-62, "oxygen + lye", size=10, fill=SUB, anchor="middle")
# analysers
for xa, n, t, s in ((200, "307", "OXYGEN IN HYDROGEN", 1), (1210, "306", "HYDROGEN IN OXYGEN", 1)):
    d.lead(xa, 130, xa, 166); d.bubble(xa, 188, "AT", n)
d.txt(172, 228, "OXYGEN IN", size=9.5, fill=SUB, anchor="middle"); d.txt(172, 241, "HYDROGEN", size=9.5, fill=SUB, anchor="middle")
d.txt(1246, 186, "HYDROGEN", size=9.5, fill=SUB); d.txt(1246, 199, "IN OXYGEN", size=9.5, fill=SUB)
for k, l in enumerate(["BASIS (ILLUSTRATIVE)", "240 cells, 10 000 A, about 5 MW, 16 bar, 80 °C.", "Not shown: rectifier, water make-up, level and", "pressure control, gas coolers, deoxo unit, nitrogen", "purge, relief, isolation, cooling water."]):
    d.txt(765, 720+(k*17 if k else 0), l, size=10.5 if k else 11, weight="normal" if k else "bold", fill=SUB if k else INK)
d.legend([("Hydrogen", GREEN, False), ("Oxygen", OXY, False), ("Lye (KOH in water)", BLUE, False)], y=892, gap=200, size=11.5)
d.revision("Rev A · conceptual", y=914); d.save(OUT)
