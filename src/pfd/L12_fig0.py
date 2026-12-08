# -*- coding: utf-8 -*-
"""Lesson 12 PFD: two identical variable-speed compressors from one suction header.
K-101 to a friction-dominated pipeline; K-102 to a fixed-pressure header with anti-surge recycle via E-102 and FV-102."""
import os, sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SIG, SUB, EQ, INK, RED, BLUE
from pfd_lib import PFDSymbols

d = PID(1400, 940)
sym = PFDSymbols(d)
d.title("TWO IDENTICAL COMPRESSORS, TWO SYSTEMS: K-101 AND K-102 ANTI-SURGE RECYCLE",
        "Same machine and speed control; K-101 feeds a pipeline, K-102 a fixed-pressure header protected by UIC-102 and FV-102",
        stamp=False)
Y_M = 360; Y_R = 150; Y_2 = 590; X_HDR = 250; X_RET = 320; X_TO = 870
P = dict(defer=True)
src = sym.place("process_input", 95, Y_M, height=36, **P)
k2 = sym.place("compressor", 560, Y_M, height=70, tag="K-102", **P)
e2 = sym.place("hx", 790, Y_M, height=40, **P)
cv = sym.place("check_valve", 950, Y_M, height=22, **P)
o2 = sym.place("process_output", 1290, Y_M, height=36, **P)
k1 = sym.place("compressor", 560, Y_2, height=70, tag="K-101", **P)
o1 = sym.place("process_output", 1290, Y_2, height=36, **P)
def xy(p): return f"{p[0]},{p[1]}"
# suction header and K-102 line
d.pipe(f"M {src.bbox[2]},{Y_M} L {xy(k2.port('W1'))}", BLUE)
d.pipe(f"M {xy(k2.port('E1'))} L {xy(e2.port('W1'))}", BLUE)
d.pipe(f"M {xy(e2.port('E1'))} L {xy(cv.port('W1'))}", BLUE)
d.pipe(f"M {xy(cv.port('E1'))} L {o2.bbox[0]},{Y_M}", BLUE, arrow=True)
# K-101 branch
d.pipe(f"M {X_HDR},{Y_M} L {X_HDR},{Y_2} L {xy(k1.port('W1'))}", BLUE)
d.pipe(f"M {xy(k1.port('E1'))} L {o1.bbox[0]},{Y_2}", BLUE, arrow=True)
# recycle: after E-102, up, back to suction upstream of FT-102
d.pipe(f"M {X_TO},{Y_M} L {X_TO},{Y_R} L {X_RET},{Y_R} L {X_RET},{Y_M-4}", BLUE, arrow=True)
for s in (src, k2, e2, cv, o2, k1, o1):
    s.draw()
# anti-surge valve (actuator below, facing the controller inside the loop)
ax, ay = d.cvalve(600, Y_R, "FV-102", fail="FO", actuator="below", tag_dy=-20)
# instruments
for x, t, b in ((400, "FT", "102"), (480, "PT", "102"), (690, "PT", "103")):
    d.lead(x, Y_M, x, 300 + 22)
    d.bubble(x, 300, t, b)
d.bubble(600, 225, "UIC", "102", shared=True)
d.sig(f"M 400,278 L 400,215 L 578,215")
d.sig(f"M 480,278 L 480,238 L 578,238")
d.sig(f"M 690,278 L 690,225 L 622,225")
d.sig(f"M 600,203 L {ax},{ay}")
# labels
d.txt(95, Y_M - 34, "PROCESS GAS", size=10.5, fill=SUB, anchor="middle")
d.txt(95, Y_M + 34, "5.0 bar a, 40 °C", size=10, fill=SUB, anchor="middle")
d.txt(95, Y_M + 48, "MW 20", size=10, fill=SUB, anchor="middle")
d.txt(560, Y_M + 80, "variable-speed motor drive", size=9.5, fill=SUB, anchor="middle")
d.txt(560, Y_2 + 80, "variable-speed motor drive", size=9.5, fill=SUB, anchor="middle")
d.txt(790, Y_M + 42, "E-102", size=10.5, weight="bold", anchor="middle")
d.txt(790, Y_M + 56, "after/recycle cooler", size=9.5, fill=SUB, anchor="middle")
d.txt(950, Y_M + 34, "check valve", size=9.5, fill=SUB, anchor="middle")
d.txt(1290, Y_M - 34, "TO FIXED-PRESSURE HEADER", size=10.5, fill=SUB, anchor="middle")
d.txt(1290, Y_M + 34, "held at 12.5 bar a", size=10, fill=SUB, anchor="middle")
d.txt(1290, Y_2 - 34, "TO PIPELINE", size=10.5, fill=SUB, anchor="middle")
d.txt(1290, Y_2 + 34, "pressure set by friction", size=10, fill=SUB, anchor="middle")
d.txt(595, Y_R - 34, "ANTI-SURGE RECYCLE (cooled)", size=10.5, fill=SUB, anchor="middle")
d.txt(705, 222, "surge controller", size=9.5, fill=SUB, anchor="start")
d.txt(705, 236, "(head vs flow)", size=9.5, fill=SUB, anchor="start")
d.design_basis(700, 740, "Basis (illustrative): two identical centrifugal compressors, design 20 kg/s, 5.0 → 12.5 bar a (ratio 2.5), "
               "polytropic head 133 kJ/kg, about 3.6 MW electrical each")
d.design_basis(700, 758, "Conceptual PFD: only what the lesson uses is shown. K-101's own anti-surge loop and cooler, isolation, "
               "relief, suction scrubbers, seal systems and line numbers are omitted.")
d.legend([("Process gas", BLUE, False), ("DCS signal / lead", SIG, True)], gap=260)
d.revision("Rev A  |  conceptual")
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "L12_fig0.svg")
d.save(o); print("wrote", o)
