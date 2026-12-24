# -*- coding: utf-8 -*-
"""Lesson 10 PFD: P-201 -> F-201 -> (RV-201 option) -> TK-201 bottom inlet. Static-charge chain."""
import os, sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, BLUE, GREEN, SIG, SUB, EQ, INK, RED
from iso_lib import ISO
from pfd_lib import PFDSymbols

d = PID(1400, 940)
sym = PFDSymbols(d); iso = ISO(d)
d.title("FILLING TK-201 WITH A LOW-CONDUCTIVITY FLAMMABLE SOLVENT",
        "Where the charge is made (F-201), where it relaxes (pipe, RV-201) and where it accumulates (TK-201)",
        stamp=False)

Y_DIS, Y_LOW = 470, 700          # pump discharge band, filter outlet band
X_F = 450                        # filter corridor
P = dict(defer=True)
src = sym.place("process_input", 95, Y_DIS + 120, height=40, **P)
pump = sym.place("pump", 250, Y_DIS + 120 + 0, height=46, tag="P-201", service="TRANSFER PUMP", **P)
filt = iso.place("filter", X_F, 585, height=90, tag="F-201", service="FINE CARTRIDGE FILTER",
                 tag_at=(X_F + 40, 560, "start"), **P)
rv = sym.place("vessel_h", 700, Y_LOW, width=150, height=56, tag="RV-201",
               service="RELAXATION VOLUME (OPTION O1)", tag_at=(700, Y_LOW + 58, "middle"), **P)
tk = sym.place("storage_tank", 1060, 480, width=250, height=320,
               level=0.33, level_marks={"HH": .90, "H": .82, "L": .16, "LL": .09},
               tag="TK-201", service="SOLVENT FEED TANK", detail="12 m dia × 12 m  |  steel, earthed",
               tag_at=(1060, 690, "middle"), **P)
pvrv = iso.place("pvrv", 1150, 285, height=30, rotate=-90, **P)

def xy(p): return f"{p[0]},{p[1]}"

# pipes
w = pump.port("W1")
d.pipe(f"M {xy(src.port('E1') if 'E1' in src.ports else (src.bbox[2], w[1]))} L {xy(w)}", BLUE)
e1 = pump.port("E1")
n1 = filt.port("N1"); s1 = filt.port("S1")
Y_TOP = n1[1] - 40
d.pipe(f"M {xy(e1)} L {e1[0]+40},{e1[1]} L {e1[0]+40},{Y_TOP} L {X_F},{Y_TOP} L {xy(n1)}", BLUE, arrow=True)
rw = rv.port("W1") if "W1" in rv.ports else (rv.bbox[0], Y_LOW)
re_ = rv.port("E1") if "E1" in rv.ports else (rv.bbox[2], Y_LOW)
d.pipe(f"M {xy(s1)} L {X_F},{Y_LOW} L {xy(rw)}", BLUE)
inlet = tk.wall("W", 610)
X_UP = 880
d.pipe(f"M {xy(re_)} L {X_UP},{re_[1]} L {X_UP},{inlet[1]} L {xy(inlet)}", BLUE, arrow=True)
d.pipe(f"M {xy(tk.wall('N', 1150))} L {xy(pvrv.port('W1'))}", GREEN)

for s in (src, pump, filt, rv, tk, pvrv):
    s.draw()

# labels on lines
d.txt(95, Y_DIS + 120 - 47, "FROM SOLVENT", size=10.5, fill=SUB, anchor="middle")
d.txt(95, Y_DIS + 120 - 33, "RECOVERY", size=10.5, fill=SUB, anchor="middle")
d.txt(515, Y_LOW + 24, "20 m DN150 to TK-201: ≈ 9 s residence", size=10, fill=SUB, anchor="middle")
d.txt(X_UP + 10, 660, "bottom inlet", size=10, fill=SUB, anchor="start")
d.txt(1170, 262, "PVRV", size=9, weight="bold", fill=SUB, anchor="start")

# inside tank: headspace and charged liquid
d.txt(1060, 420, "vapour space", size=10.5, fill=SUB, anchor="middle")
d.txt(1060, 436, "may be flammable", size=10.5, fill=RED, anchor="middle")
d.txt(1060, 600, "charged liquid", size=10.5, fill=INK, anchor="middle")
d.txt(1060, 616, "(relaxes with time constant τ)", size=9.5, fill=SUB, anchor="middle")

# float level gauge LG-201: tape from roof to float on surface
X_FL = 990
y_surf = tk.bbox[3] - 0.33 * (tk.bbox[3] - tk.bbox[1])
roof = tk.wall("N", X_FL)
d.add(f'<line x1="{X_FL}" y1="{roof[1]}" x2="{X_FL}" y2="{y_surf-7}" stroke="{EQ}" stroke-width="1.2" stroke-dasharray="3,3"/>')
d.add(f'<rect x="{X_FL-14}" y="{y_surf-7}" width="28" height="12" rx="3" fill="#ffffff" stroke="{EQ}" stroke-width="1.6"/>')
d.txt(X_FL + 20, y_surf - 14, "float + tape", size=9.5, fill=SUB, anchor="start")
d.lead(X_FL, roof[1], X_FL, 250)
d.bubble(X_FL, 228, "LG", "201")
d.txt(X_FL - 30, 232, "bond the float", size=9.5, fill=SUB, anchor="end")

# conductivity analyser AI-201 on the filter outlet line
X_AI = 565
d.lead(X_AI, Y_LOW, X_AI, 642)
d.bubble(X_AI, 620, "AI", "201", shared=True)
d.txt(X_AI + 30, 624, "conductivity, pS/m", size=9.5, fill=SUB, anchor="start")

# earth symbols
def earth(x, y_top, label=None):
    d.add(f'<line x1="{x}" y1="{y_top}" x2="{x}" y2="{y_top+16}" stroke="{EQ}" stroke-width="1.4"/>')
    for i, hw in enumerate((12, 8, 4)):
        yy = y_top + 16 + 4*i
        d.add(f'<line x1="{x-hw}" y1="{yy}" x2="{x+hw}" y2="{yy}" stroke="{EQ}" stroke-width="1.4"/>')
    if label:
        d.txt(x + 18, y_top + 26, label, size=9.5, fill=SUB, anchor="start")
earth(tk.bbox[2] - 20, tk.bbox[3], "earthed shell")
earth(X_F - 30, 640, None)
d.add(f'<line x1="{X_F-30}" y1="640" x2="{filt.bbox[0]}" y2="640" stroke="{EQ}" stroke-width="1.4"/>')

d.design_basis(700, 800, "Basis (illustrative): 150 m³/h, 2.2 m/s in DN150  |  liquid conductivity 1 pS/m, relaxation time ≈ 18 s  |  "
               "charge leaving F-201 ≈ 150 µC/m³")
d.design_basis(700, 818, "Conceptual PFD: isolation, relief beyond the PVRV, other instruments and line numbers are not shown. "
               "RV-201 is the option studied, not existing plant.")
d.legend([("Process liquid", BLUE, False), ("Vapour / vent", GREEN, False), ("DCS signal / lead", SIG, True)], gap=230)
d.revision("Rev A  |  conceptual")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "L10-att0.svg")
d.save(out); print("wrote", out)
