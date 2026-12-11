# -*- coding: utf-8 -*-
"""Lesson 14 PFD: trayed column C-201 with the instruments used to recognise flooding."""
import os, sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SIG, SUB, EQ, INK, RED, BLUE
from pfd_lib import PFDSymbols
STEAM = "#a34a28"
d = PID(1400, 940); sym = PFDSymbols(d)
d.title("TRAYED COLUMN C-201: WHERE FLOODING SHOWS ITSELF",
        "Column pressure drop, temperatures and levels used in the lesson; reboiler steam and reflux on flow control",
        stamp=False)
P = dict(defer=True)
col = sym.place("tower", 600, 450, width=110, height=560, **P)          # bbox y 170-730
cond = sym.place("hx", 800, 110, height=44, **P)
drum = sym.place("vessel_h", 1010, 220, width=160, height=60, **P)       # y 190-250
pump = sym.place("pump", 900, 360, height=40, mirror=True, **P)
reb = sym.place("hx", 800, 650, height=44, **P)
o_dist = sym.place("process_output", 1290, 430, height=36, **P)
o_bot = sym.place("process_output", 1290, 810, height=36, **P)
o_cnd = sym.place("process_output", 1290, 720, height=36, **P)
i_stm = sym.place("process_input", 1290, 650, height=36, **P)
i_feed = sym.place("process_input", 330, 450, height=36, **P)
def xy(p): return f"{p[0]},{p[1]}"
print("pump ports", pump.ports, "drum", drum.ports)
n1 = col.port("N1"); s1 = col.port("S1")
# overhead
d.pipe(f"M {xy(n1)} L {n1[0]},110 L {xy(cond.port('W1'))}", BLUE)
d.pipe(f"M {xy(cond.port('E1'))} L 1010,110 L {xy(drum.port('N1'))}", BLUE, arrow=True)
# drum to pump
ps = pump.port("W1"); pdis = pump.port("E1")
d.pipe(f"M {xy(drum.port('S1'))} L 1010,{ps[1]} L {xy(ps)}", BLUE)
# reflux
e1 = col.port("E1")
d.pipe(f"M {xy(pdis)} L {pdis[0]},{e1[1]} L {xy(e1)}", BLUE, arrow=True)
# distillate
d.pipe(f"M 800,{e1[1]} L 800,430 L {o_dist.bbox[0]},430", BLUE, arrow=True)
# feed
fw = col.wall("W", 450)
d.pipe(f"M {i_feed.bbox[2]},450 L {xy(fw)}", BLUE, arrow=True)
# bottoms and reboiler loop
d.pipe(f"M {xy(s1)} L 600,810 L {o_bot.bbox[0]},810", BLUE, arrow=True)
rw = reb.port("W1"); rn = reb.port("N1")
d.pipe(f"M 600,770 L 740,770 L 740,{rw[1]} L {xy(rw)}", BLUE)
vr = col.wall("E", 600)
d.pipe(f"M {xy(rn)} L {rn[0]},600 L {xy(vr)}", BLUE, arrow=True)
# steam / condensate
d.pipe(f"M {i_stm.bbox[0]},650 L {xy(reb.port('E1'))}", STEAM, arrow=True)
rs = reb.port("S1")
d.pipe(f"M {xy(rs)} L {rs[0]},720 L {o_cnd.bbox[0]},720", STEAM, arrow=True)
for s in (col, cond, drum, pump, reb, o_dist, o_bot, o_cnd, i_stm, i_feed):
    s.draw()
# control valves
ax2, ay2 = d.cvalve(730, e1[1], "FV-202", fail="FO", actuator="above", tag_dy=26)
ax1, ay1 = d.cvalve(1000, 650, "FV-201", fail="FC", actuator="above", tag_dy=26)
ax3, ay3 = d.cvalve(950, 810, "LV-201", fail="FC", actuator="below", tag_dy=-20)
# reflux flow loop
d.lead(690, e1[1], 690, 222)
d.bubble(710, 200, "FIC", "202", shared=True)
d.sig(f"M 732,200 L {ax2},200 L {ax2},{ay2}")
# steam flow loop
d.lead(1120, 650, 1120, 572)
d.bubble(1060, 550, "FIC", "201", shared=True)
d.sig(f"M 1120,572 L 1120,550 L 1082,550", arrow=True)
d.sig(f"M 1060,572 L 1060,600 L {ax1},600 L {ax1},{ay1}")
# column dP
d.lead(col.wall("W", 200)[0], 200, 420, 200); d.lead(420, 200, 420, 378)
d.bubble(420, 400, "PDI", "201", shared=True)
d.lead(col.wall("W", 700)[0], 700, 420, 700); d.lead(420, 700, 420, 422)
# temperatures
d.lead(600, 140, 532, 140); d.bubble(510, 140, "TI", "201", shared=True)
d.lead(col.wall("W", 640)[0], 640, 492, 640); d.bubble(470, 640, "TI", "202", shared=True)
# base level loop
d.lead(col.wall("W", 715)[0], 715, 362, 715); d.lead(362, 715, 362, 738)
d.bubble(362, 760, "LIC", "201", shared=True)
d.sig(f"M 362,782 L 362,848 L {ax3},848 L {ax3},{ay3}")
# drum level indicator
d.lead(1060, 190, 1060, 152); d.bubble(1060, 130, "LI", "202", shared=True)
# labels
d.txt(668, 330, "C-201", size=11, weight="bold")
d.txt(668, 345, "30 trays,", size=9.5, fill=SUB)
d.txt(668, 359, "0.6 m spacing", size=9.5, fill=SUB)
d.txt(800, 80, "E-202 condenser", size=10.5, weight="bold", anchor="middle")
d.txt(1010, 275, "D-201 reflux drum", size=10.5, weight="bold", anchor="middle")
d.txt(900, 400, "P-201", size=10.5, weight="bold", anchor="middle")
d.txt(860, 690, "E-201 reboiler", size=10.5, weight="bold", anchor="start")
d.txt(330, 420, "FEED", size=10.5, fill=SUB, anchor="middle")
d.txt(1290, 400, "DISTILLATE", size=10.5, fill=SUB, anchor="middle")
d.txt(1290, 780, "BOTTOMS", size=10.5, fill=SUB, anchor="middle")
d.txt(1290, 620, "LP STEAM", size=10.5, fill=SUB, anchor="middle")
d.txt(1290, 750, "CONDENSATE", size=10.5, fill=SUB, anchor="middle")
d.txt(447, 384, "top to", size=9.5, fill=SUB); d.txt(447, 398, "bottom", size=9.5, fill=SUB)
d.design_basis(700, 870, "Basis (illustrative): 2.0 m diameter, 30 sieve trays at 0.6 m spacing, light hydrocarbons at about 5 bar.")
d.design_basis(700, 884, "Conceptual PFD: only what the lesson uses. Pressure and condenser control, drum level control, relief, isolation, spare pump and line numbers omitted.")
d.legend([("Process", BLUE, False), ("Steam / condensate", STEAM, False), ("DCS signal / lead", SIG, True)], gap=240, y=908)
d.revision("Rev A  |  conceptual", y=908)
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "L14_fig0.svg")
d.save(o); print("wrote", o)
