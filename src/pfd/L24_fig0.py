# -*- coding: utf-8 -*-
"""Lesson 24 PFD: fuel-gas knock-out drum V-101 with relief valve PSV-101 on a long inlet line. Illustrative."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SUB, EQ, INK, BLUE, GREEN, RUST
from pfd_lib import PFDSymbols
from iso_lib import ISO
OUT = sys.argv[1] if len(sys.argv) > 1 else "L24_fig0.svg"
d = PID(1400, 940); sym = PFDSymbols(d); iso = ISO(d)
d.title("FUEL-GAS KNOCK-OUT DRUM V-101 AND ITS RELIEF VALVE PSV-101",
        "After the revamp the valve sits on a platform at the end of 9 m of 4-inch inlet pipe", stamp=False)
VX, VY = 430, 560
v = sym.place("vessel", VX, VY, width=160, height=360, lw=2.0, defer=True)
x0, y0, x1, y1 = v.bbox
YR = 250          # relief line elevation
XP = 960          # PSV x
psv = iso.place("psv", XP, 0, height=70, lw=2.0, defer=True)
# reposition PSV so that its inlet sits above YR
sx, sy = psv.port("S1")
psv = iso.place("psv", XP, 0 + (YR - 60 - sy), height=70, lw=2.0, defer=True)
s1 = psv.port("S1"); e1 = psv.port("E1")
# relief inlet line: top nozzle -> up -> across -> up into PSV
tx = VX + 30
top = v.wall("N", tx)
d.pipe(f"M {tx},{top[1]} L {tx},{YR} L {s1[0]},{YR} L {s1[0]},{s1[1]}", GREEN, width=3.0, arrow=True)
# outlet to flare header
fo = sym.place("process_output", 1320, e1[1], height=30, defer=True)
d.pipe(f"M {e1[0]},{e1[1]} L {fo.bbox[0]},{e1[1]}", GREEN, arrow=True)
# gas inlet
fin = sym.place("process_input", 120, 620, height=30, defer=True)
wl = v.wall("W", 620)
d.pipe(f"M {fin.bbox[2]},620 L {wl[0]},620", GREEN, arrow=True)
# gas outlet to users
wr = v.wall("E", 440)
go = sym.place("process_output", 1320, 440, height=30, defer=True)
d.pipe(f"M {wr[0]},440 L {go.bbox[0]},440", GREEN, arrow=True)
for p in (v, psv, fo, fin, go): p.draw()
# internals: inlet deflector and mesh pad
d.add(f'<rect x="{x0+18}" y="{y0+100}" width="{x1-x0-36}" height="16" fill="url(#none)" stroke="{EQ}" stroke-width="1.3" stroke-dasharray="3,3"/>')
d.txt(VX, y0 + 134, "mesh pad", size=11.5, fill=SUB, anchor="middle")
# tags
d.txt(VX, y1 + 34, "V-101", size=15, weight="bold", anchor="middle")
d.txt(VX, y1 + 52, "FUEL-GAS KNOCK-OUT DRUM", size=11, fill=SUB, anchor="middle")
d.txt(VX, y1 + 68, "methane-rich gas, 50 °C", size=11, fill=SUB, anchor="middle")
d.txt(XP + 24, s1[1] - 74, "PSV-101", size=15, weight="bold")
d.txt(XP + 24, s1[1] - 57, "spring-loaded, 3J4", size=11.5, fill=SUB)
d.txt(XP + 24, s1[1] - 41, "set 10.0 barg, blowdown 7 %", size=11.5, fill=SUB)
d.txt(1336, e1[1] - 24, "TO FLARE HEADER", size=12.5, weight="bold", fill=GREEN, anchor="end")
d.txt(1336, 416, "FUEL GAS TO BURNERS", size=12.5, weight="bold", fill=GREEN, anchor="end")
d.txt(70, 596, "FUEL GAS IN", size=12.5, weight="bold", fill=GREEN)
# inlet line label
d.txt((tx + s1[0]) / 2, YR + 24, "RELIEF INLET LINE: 9 m of 4-inch pipe, two elbows", size=12.5, weight="bold", fill=GREEN, anchor="middle")
d.txt((tx + s1[0]) / 2, YR + 41, "(before the revamp: valve on the top nozzle, 1.2 m of 3-inch pipe)", size=11.5, fill=SUB, anchor="middle")
# instruments
pw = v.wall("W", 445); d.lead(pw[0], 445, x0 - 70, 445); d.bubble(x0 - 92, 445, "PI", "101", shared=True)
d.lead(s1[0], YR + 70 - 70 + 0, s1[0], YR) if False else None
d.lead(s1[0] - 70, YR, s1[0] - 70, YR - 58); d.bubble(s1[0] - 70, YR - 80, "PI", "102")
d.txt(s1[0] - 100, YR - 112, "proposed temporary fast transducer", size=11, fill=SUB, anchor="end")
d.txt(60, 866, "Illustrative and generic. Shows only what the lesson uses: no isolation valves, drains, level instruments, controls or line numbers.",
      size=12, fill=SUB)
d.legend([("Process gas (relief path heavier)", GREEN, False), ("Pressure connection", EQ, False)], y=895, gap=330, size=12.5)
d.revision("Rev A · conceptual", y=912)
d.save(OUT)
