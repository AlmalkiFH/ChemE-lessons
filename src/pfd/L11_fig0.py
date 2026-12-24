# -*- coding: utf-8 -*-
"""Lesson 11 PFD: 10 barg steam main, drip leg + ST-101 (failed open), steam to TK-102 coil E-102 via TV-102, ST-102 to drain."""
import os, sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, RUST, SIG, SUB, EQ, INK, RED, BLUE
from iso_lib import ISO
from pfd_lib import PFDSymbols

d = PID(1400, 940)
sym = PFDSymbols(d); iso = ISO(d)
d.title("10 barg STEAM MAIN: DRIP-LEG TRAP ST-101 AND TANK-HEATER TRAP ST-102",
        "Two traps discharging to atmosphere: one failed open on a drip leg, one healthy on a heating coil",
        stamp=False)
Y_H = 250; X_DRIP = 300; Y_T1 = 520; X_BR = 640; Y_BR = 370; X_TV = 760; X_DN = 880
Y_CIN, Y_COUT = 662, 692
P = dict(defer=True)
src = sym.place("process_input", 95, Y_H, height=40, **P)
out = sym.place("process_output", 1300, Y_H, height=40, **P)
t1 = iso.place("steam_trap", 420, Y_T1, height=26, **P)
o1 = sym.place("process_output", 560, Y_T1, height=34, **P)
tk = sym.place("storage_tank", 1080, 560, width=300, height=300,
               level=0.62, level_marks={"HH": .9, "H": .82, "L": .4, "LL": .32},
               tag="TK-102", service="HEATED PROCESS FEED TANK", tag_at=(1080, 755, "middle"), **P)
t2 = iso.place("steam_trap", 760, Y_COUT, height=26, mirror=True, **P)
o2 = sym.place("process_output", 610, Y_COUT, height=34, mirror=True, **P)

def xy(p): return f"{p[0]},{p[1]}"
# header
d.pipe(f"M {src.bbox[2]},{Y_H} L {out.bbox[0]},{Y_H}", RUST, arrow=True)
# drip leg (pocket) with take-off to trap
d.pipe(f"M {X_DRIP},{Y_H} L {X_DRIP},{Y_T1+60}", RUST)
d.add(f'<line x1="{X_DRIP-9}" y1="{Y_T1+60}" x2="{X_DRIP+9}" y2="{Y_T1+60}" stroke="{EQ}" stroke-width="2.4"/>')
d.pipe(f"M {X_DRIP},{Y_T1} L {xy(t1.port('W1'))}", RUST)
d.pipe(f"M {xy(t1.port('E1'))} L {o1.bbox[0]},{Y_T1}", RUST, arrow=True)
# branch to tank coil
cin = tk.wall("W", Y_CIN); cout = tk.wall("W", Y_COUT)
d.pipe(f"M {X_BR},{Y_H} L {X_BR},{Y_BR} L {X_DN},{Y_BR} L {X_DN},{Y_CIN} L {xy(cin)}", RUST, arrow=True)
# coil inside the tank (U-shaped)
# condensate out to ST-102 and drain
d.pipe(f"M {xy(cout)} L {xy(t2.port('W1'))}", RUST)
d.pipe(f"M {xy(t2.port('E1'))} L {o2.bbox[2]},{Y_COUT}", RUST, arrow=True)
for s in (src, out, t1, o1, tk, t2, o2):
    s.draw()
xc = 1190
d.pipe(f"M {xy(cin)} L {xc},{Y_CIN} L {xc},{Y_COUT} L {xy(cout)}", RUST, width=2.0)

# labels
d.txt(95, Y_H - 32, "SATURATED STEAM", size=10.5, fill=SUB, anchor="middle")
d.txt(95, Y_H + 40, "10 barg, 184 °C", size=10, fill=SUB, anchor="middle")
d.txt(1300, Y_H - 32, "TO OTHER USERS", size=10.5, fill=SUB, anchor="middle")
d.txt(X_DRIP - 14, 400, "drip leg", size=10, fill=SUB, anchor="end")
d.txt(X_DRIP - 14, 414, "(pocket)", size=10, fill=SUB, anchor="end")
d.txt(420, Y_T1 - 30, "ST-101", size=10.5, weight="bold", anchor="middle")
d.txt(420, Y_T1 + 34, "failed open,", size=9.5, fill=RED, anchor="middle")
d.txt(420, Y_T1 + 47, "3.2 mm seat", size=9.5, fill=RED, anchor="middle")
d.txt(560, Y_T1 - 28, "TO ATMOSPHERE", size=10, fill=SUB, anchor="middle")
d.txt(760, Y_COUT - 30, "ST-102", size=10.5, weight="bold", anchor="middle")
d.txt(760, Y_COUT + 34, "healthy float trap, 400 kg/h", size=9.5, fill=SUB, anchor="middle")
d.txt(610, Y_COUT - 28, "TO ATMOSPHERE", size=10, fill=SUB, anchor="middle")
d.txt(1080, Y_CIN - 12, "E-102 heating coil", size=10, weight="bold", fill=INK, anchor="middle")

# temperature control loop TIC-102 -> TV-102
ax, ay = d.cvalve(X_TV, Y_BR, "TV-102", fail="FC", actuator="above", tag_dy=36)
tw = tk.wall("E", 600)
X_TIC = 1300
d.lead(tw[0], tw[1], X_TIC - 22, 600)
d.bubble(X_TIC, 600, "TIC", "102", shared=True)
d.sig(f"M {X_TIC},578 L {X_TIC},320 L {X_TV},320 L {ax},{ay}")
d.txt(X_TIC, 640, "tank temp.", size=9.5, fill=SUB, anchor="middle")
d.design_basis(700, 800, "Basis (illustrative): steam main 10 barg saturated  |  both traps discharge to atmosphere (1.013 bar a)  |  "
               "ST-102 flashes ≈ 16 % of its condensate")
d.design_basis(700, 818, "Conceptual PFD: only what the lesson uses is shown. Isolation, strainers, relief, other users, "
               "the tank's own instruments and line numbers are omitted.")
d.legend([("Steam / condensate", RUST, False), ("DCS signal / lead", SIG, True)], gap=260)
d.revision("Rev A  |  conceptual")
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "L11-att0.svg")
d.save(o); print("wrote", o)
