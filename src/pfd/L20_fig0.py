# -*- coding: utf-8 -*-
"""Lesson 20 PFD: steam-heated kettle reboiler E-201 with steam-side pressure control. Illustrative, generic."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SIG, SUB, EQ, INK, BLUE, GREEN, RUST
from pfd_lib import PFDSymbols
OUT = sys.argv[1] if len(sys.argv) > 1 else "L20_fig0.svg"
d = PID(1400, 940); sym = PFDSymbols(d)
d.title("STEAM-HEATED KETTLE REBOILER E-201", "PIC-201 sets the steam pressure inside the tubes, and so the temperature the tubes can reach", stamp=False)
# kettle drawn by hand-stretched house outline: bundle end left, weir right
k = sym.place("kettle_reboiler", 720, 450, width=520, defer=True)
bx0, by0, bx1, by1 = k.bbox
v = sym.place("vessel", 400, 690, width=76, height=130, level=0.4, defer=True)
n1 = k.port("N1"); s1 = k.port("S1"); s2 = k.port("S2")
fo = sym.place("process_output", 1300, 170, height=34, defer=True)
bo = sym.place("process_output", 1300, 690, height=34, defer=True)
fi = sym.place("process_input", 1300, 790, height=34, mirror=True, defer=True)
st = sym.place("process_input", 100, 250, height=34, defer=True)
co = sym.place("process_output", 100, 840, height=34, mirror=True, defer=True)
HY = by0 + 52                       # steam nozzle elevation
d.pipe(f"M {n1[0]},{n1[1]} L {n1[0]},170 L {fo.bbox[0]},170", GREEN, arrow=True)
d.pipe(f"M {s1[0]},{s1[1]} L {s1[0]},690 L {bo.bbox[0]},690", BLUE, arrow=True)
d.pipe(f"M {fi.bbox[0]},790 L {s2[0]+90},790 L {s2[0]+90},{s1[1]+2}", BLUE, arrow=True)
STX = bx0 + 34
d.pipe(f"M {st.bbox[2]},250 L {STX},250 L {STX},{k.port('W1')[1]-53}", RUST, arrow=True)
d.pipe(f"M {STX},{k.port('W1')[1]+36} L {STX},590 L {v.port('N1')[0]},590 L {v.port('N1')[0]},{v.port('N1')[1]}", RUST, arrow=True)
d.pipe(f"M {v.port('S1')[0]},{v.port('S1')[1]} L {v.port('S1')[0]},840 L {co.bbox[2]},840", RUST, arrow=True)
for o in (k, v, fo, bo, fi, st, co): o.draw()

# kettle internals: liquid, weir, bundle, pass partition
XT = 502; XW = 905; LV = 418
d.add(f'<path d="M {XT+2},532 L {XW-3},532 L {XW-3},{LV} L 663,{LV} L 646,425 L {XT+2},425 Z" fill="#dce8f5"/>')
d.add(f'<path d="M {XW+3},532 L 940,532 Q 966,530 976,505 L 977,488 L {XW+3},488 Z" fill="#dce8f5"/>')
d.add(f'<line x1="650" y1="{LV}" x2="{XW-3}" y2="{LV}" stroke="{BLUE}" stroke-width="1.2" stroke-dasharray="7,5"/>')
d.add(f'<line x1="{XW}" y1="533" x2="{XW}" y2="{LV-4}" stroke="{EQ}" stroke-width="4"/>')
for i in range(3): d.add(f'<path d="M {XT},{448+i*11} L {850-i*11+11},{448+i*11} A {33-i*11+5.5-5.5} {33-i*11} 0 0 1 {850-i*11+11},{514-i*11} L {XT},{514-i*11}" fill="none" stroke="{RUST}" stroke-width="2.6"/>')
d.add(f'<line x1="461" y1="481" x2="{XT}" y2="481" stroke="{EQ}" stroke-width="2"/>')
import random; random.seed(5)
for n in range(34): d.add(f'<circle cx="{560+random.random()*300:.0f}" cy="{424+random.random()*20:.0f}" r="{2+random.random()*2.2:.1f}" fill="#fff" stroke="{BLUE}" stroke-width="1.1"/>')
# tags
d.txt(1000, 420, "E-201", size=14, weight="bold"); d.txt(1000, 437, "KETTLE REBOILER", size=10, fill=SUB); d.txt(1000, 452, "steam in the tubes, butane outside", size=10, fill=SUB)
d.txt(915, 478, "weir", size=10, fill=SUB)
d.txt(454, 690, "V-204", size=13, weight="bold"); d.txt(454, 706, "CONDENSATE DRUM", size=10, fill=SUB)
d.txt(85, 222, "STEAM HEADER", size=11, fill=SUB); d.txt(85, 284, "3.5 barg", size=10, fill=SUB)
d.txt(85, 812, "CONDENSATE HEADER", size=11, fill=SUB)
d.txt(1330, 142, "VAPOUR TO COLUMN", size=11, fill=SUB, anchor="end")
d.txt(1330, 662, "BOTTOMS PRODUCT", size=11, fill=SUB, anchor="end")
d.txt(1330, 764, "LIQUID FROM COLUMN", size=11, fill=SUB, anchor="end")
# steam flow, valve, pressure
d.lead(205, 250, 205, 197); d.bubble(205, 175, "FI", "202", shared=True)
pv = d.cvalve(330, 250, "PV-201", fail="FC")
d.lead(STX, 330, 572, 330); d.bubble(594, 330, "PT", "201")
d.bubble(594, 190, "PIC", "201", shared=True)
d.sig("M 594,308 L 594,214"); d.sig(f"M 572,190 L 330,190 L 330,{pv[1]-2}")
# boiling temperature
d.lead(760, 440, 760, 305); d.bubble(760, 283, "TI", "203", shared=True)
# condensate level
d.lead(362, 700, 292, 700); d.bubble(270, 700, "LT", "204"); d.bubble(270, 772, "LIC", "204", shared=True)
d.sig("M 270,722 L 270,748")
lv = d.cvalve(270, 840, "LV-204", fail="FO")
d.sig(f"M 270,794 L 270,{lv[1]-2}")
for k_, l in enumerate(["BASIS (ILLUSTRATIVE)", "Butane boils at 80 °C, 10.1 bar abs. 100 m² of tubes, 6 MW.", "Not shown: relief, isolation, vents, kettle level and", "composition control, steam traps, column."]):
    d.txt(1000, 520+(k_*17 if k_ else 0), l, size=10 if k_ else 11, weight="normal" if k_ else "bold", fill=SUB if k_ else INK)
d.legend([("Butane liquid", BLUE, False), ("Butane vapour", GREEN, False), ("Steam and condensate", RUST, False), ("Control signal", SIG, True)], y=897, x=520, gap=175, size=11.5)
d.save(OUT)
