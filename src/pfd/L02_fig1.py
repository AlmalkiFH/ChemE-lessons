"""Lesson 02, Figure 1: blocked-in liquid-full transfer line with optional TRV across MOV-1.
Built with the pfd-generator skill library (pid_lib). Run: python3 L02_fig1.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/synced/c1a50286-e603-4ceb-83af-4f00eb640ec2_01840050-7d71-4183-b6ab-700785255e2a/pfd-generator/scripts"))
from pid_lib import PID, EQ, SUB, BLUE, INK, render

W, H = 1400, 640
d = PID(W, H, border=False)
# no drawing title: the lesson caption names the figure

Y = 400                       # main line elevation
TX0, TX1, TY0, TY1 = 70, 250, 190, 470   # tank
LEVEL = 250
PX = 360                      # pump centre
M1, M2 = 500, 1110            # MOV-1, MOV-2
TRV_X, TRV_Y = 820, 265       # relief valve body centre
RET_Y = 180                   # return header elevation
RET_X = 440                   # tie-in upstream of MOV-1

# ---- equipment bodies
d.vessel(TX0, TY0, TX1, TY1, level=LEVEL)
# alarm/trip level marks on the tank wall (HH, H above operating level; L, LL above the pump suction nozzle)
for lab, ly in (("HH", 222), ("H", 240), ("L", 350), ("LL", 372)):
    d.add(f'<line x1="{TX1-34}" y1="{ly}" x2="{TX1-6}" y2="{ly}" stroke="{EQ}" stroke-width="1.1"/>')
    d.txt(TX1 - 40, ly + 3.5, lab, size=9, fill=SUB, anchor="end", weight="bold")
d.equip_tag((TX0 + TX1) / 2, TY1 + 34, "TK-01", "STORAGE TANK", "light naphtha")

# ---- process lines
d.pipe(f"M {TX1},{Y} L {PX-24},{Y}")                                  # tank -> pump suction
d.pipe(f"M {PX+24},{Y} L {M1-16},{Y}")                                # pump -> MOV-1
d.pipe(f"M {M1+16},{Y} L {M2-16},{Y}", width=6)                       # blocked-in segment (heavy)
d.pipe(f"M {M2+16},{Y} L {W-70},{Y}", arrow=True)                     # -> loading arm
# relief path (option): up from segment, through TRV, back to upstream of MOV-1
dash = ' stroke-dasharray="9,6"'
d.add(f'<path d="M {TRV_X},{Y-3} L {TRV_X},{TRV_Y+16}" fill="none" stroke="{BLUE}" stroke-width="2"{dash}/>')
d.add(f'<path d="M {TRV_X-16},{TRV_Y} L {TRV_X-60},{TRV_Y} L {TRV_X-60},{RET_Y} L {RET_X},{RET_Y} L {RET_X},{Y-6}" '
      f'fill="none" stroke="{BLUE}" stroke-width="2"{dash} marker-end="url(#aBlue)"/>')

# ---- pump (centrifugal: circle with tangential discharge)
d.add(f'<circle cx="{PX}" cy="{Y}" r="24" fill="#ffffff" stroke="{EQ}" stroke-width="1.8"/>')
d.add(f'<path d="M {PX-10},{Y-14} L {PX+14},{Y} L {PX-10},{Y+14}" fill="none" stroke="{EQ}" stroke-width="1.6"/>')
d.add(f'<path d="M {PX-22},{Y+30} L {PX+22},{Y+30}" stroke="{EQ}" stroke-width="1.6"/>')
d.txt(PX, Y + 54, "P-01", size=10.5, weight="bold", anchor="middle")
d.txt(PX, Y + 69, "(stopped)", size=9, fill=SUB, anchor="middle")


def mov(cx, tag):
    d.manual_valve(cx, Y)
    d.add(f'<line x1="{cx}" y1="{Y}" x2="{cx}" y2="{Y-26}" stroke="{EQ}" stroke-width="1.4"/>')
    d.add(f'<rect x="{cx-13}" y="{Y-50}" width="26" height="24" fill="#ffffff" stroke="{EQ}" stroke-width="1.4"/>')
    d.txt(cx, Y - 33, "M", size=12, weight="bold", anchor="middle")
    d.txt(cx, Y + 34, tag, size=10.5, weight="bold", anchor="middle")
    d.txt(cx, Y + 49, "closed", size=9, fill=SUB, anchor="middle")


mov(M1, "MOV-1")
mov(M2, "MOV-2")

# ---- thermal relief valve (angle body, spring bonnet)
x, y = TRV_X, TRV_Y
d.add(f'<path d="M {x-12},{y+16} L {x+12},{y+16} L {x},{y} Z" fill="#ffffff" stroke="{EQ}" stroke-width="1.6"/>')   # inlet from below
d.add(f'<path d="M {x-16},{y-12} L {x-16},{y+12} L {x},{y} Z" fill="#ffffff" stroke="{EQ}" stroke-width="1.6"/>')   # outlet to left
d.add(f'<path d="M {x},{y} L {x},{y-10} L {x+7},{y-14} L {x-7},{y-20} L {x+7},{y-26} L {x-7},{y-32} L {x},{y-36}" '
      f'fill="none" stroke="{EQ}" stroke-width="1.4"/>')
d.txt(x + 18, y - 14, "TRV-01", size=10.5, weight="bold")
d.txt(x + 18, y + 1, "set 19 barg", size=9, fill=SUB)
d.txt(x + 18, y + 14, "3/4 × 1, API D orifice", size=9, fill=SUB)
d.txt((RET_X + TRV_X - 60) / 2, RET_Y - 10, "relief path (option): back across MOV-1", size=9.5, fill=SUB, anchor="middle")

# ---- pressure indication on the isolated segment
PIX = 960
d.lead(PIX, Y - 3, PIX, Y - 64)
d.bubble(PIX, Y - 86, "PI", "01")

# ---- segment annotation
mid = (M1 + M2) / 2
d.txt(mid, Y + 34, "180 m  DN250 Sch 40 carbon steel (273.1 × 9.27 mm)  ·  9.16 m³", size=11, weight="bold", anchor="middle", fill=INK)
d.txt(mid, Y + 52, "uninsulated, sun-exposed, liquid-full, blocked in at 28 °C / 4 barg", size=10, fill=SUB, anchor="middle")
d.txt(mid, Y + 69, "weakest component: Class 150 flange, 19.7 barg", size=10, fill=SUB, anchor="middle")
d.txt(W - 72, Y - 14, "to loading arm", size=10.5, fill=SUB, anchor="end")

d.legend([("Process liquid", BLUE, False), ("Isolated segment", BLUE, False), ("Relief path (option)", BLUE, True)],
         y=H - 58, gap=260)
d.add(f'<line x1="{60+260}" y1="{H-58}" x2="{60+305}" y2="{H-58}" stroke="{BLUE}" stroke-width="6"/>')
d.revision("Rev A · conceptual · omits vents, drains, line numbers", y=H - 30)

out = Path(__file__).with_suffix(".svg")
d.save(str(out))
# crop the empty title band off the top
svg = out.read_text().replace(f'width="{W}" height="{H}" viewBox="0 0 {W} {H}"', f'width="{W}" height="{H-120}" viewBox="0 120 {W} {H-120}"')
# web legibility: the sheet is shown ~700 px wide, so enlarge all text ~40 %
import re
svg = re.sub(r'font-size="([\d.]+)"', lambda m: f'font-size="{float(m.group(1))*1.4:.1f}"', svg)
out.write_text(svg)
if __name__ == "__main__":
    render(str(out), str(out.with_suffix(".png")), width=2800)
    print(out)
