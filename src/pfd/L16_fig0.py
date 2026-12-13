# -*- coding: utf-8 -*-
"""Lesson 16 PFD: natural-draft gas-fired process heater H-101 with burner air, tramp air leaks,
arch O2/CO analyzer AI-101, stack O2 analyzer AI-102, arch draft PI-103 and outlet temperature
control TIC-104 on fuel valve TV-104. Illustrative, generic."""
import sys, glob
SK = glob.glob("/root/.claude/skills/synced/*/pfd-generator/scripts")[0]
sys.path.insert(0, SK)
from pid_lib import PID, SIG, SUB, EQ, INK, RED, BLUE, GREEN, CYAN
from pfd_lib import PFDSymbols

OUT = sys.argv[1] if len(sys.argv) > 1 else "L16_fig0.svg"
d = PID(1400, 940)
i = d.o.index('</defs>')
d.o.insert(i, f'<marker id="aRed" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
              f'orient="auto-start-reverse"><path d="M 0,0 L 10,5 L 0,10 z" fill="{RED}"/></marker>'
              f'<marker id="aGrey" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
              f'orient="auto-start-reverse"><path d="M 0,0 L 10,5 L 0,10 z" fill="{SUB}"/></marker>')
sym = PFDSymbols(d)
d.title("H-101 NATURAL-DRAFT FIRED HEATER: WHERE THE AIR GOES AND WHERE IT IS MEASURED",
        "Burner air through hand-set registers, tramp air through casing leaks; O2 and CO at the arch (AI-101), O2 at the stack (AI-102)",
        stamp=False)

CX, CY, H = 560, 450, 600
s = H / 100.0
X = lambda u: CX + (u - 46) * s
Y = lambda v: CY + (v - 50) * s
FLOOR, ARCH, STK0, TOP = Y(100), Y(42), Y(26), Y(0)
XL, XR, XSL, XSR = X(16), X(76), X(34), X(58)

h = sym.place("fired_heater", CX, CY, height=H, lw=2.0, defer=True)
w1, e1 = h.port("W1"), h.port("E1")
Y_FEED, Y_OUT, Y_FUEL = w1[1], e1[1], 818

# process feed and outlet
fin = sym.place("process_input", 95, Y_FEED, height=34, defer=True)
fout = sym.place("process_output", 1290, Y_OUT, height=34, defer=True)
d.pipe(f"M {fin.bbox[2]},{Y_FEED} L {w1[0]},{w1[1]}", BLUE)
d.pipe(f"M {e1[0]},{e1[1]} L {fout.bbox[0]},{Y_OUT}", BLUE, arrow=True)
d.txt(118, Y_FEED - 14, "PROCESS FEED", size=11, fill=SUB)
d.txt(1130, Y_OUT - 14, "TO PROCESS", size=11, fill=SUB)

# fuel gas from the right, header under the burners
BX = [X(28), X(46), X(64)]
fgi = sym.place("process_input", 1290, Y_FUEL, height=34, mirror=True, defer=True)
d.pipe(f"M {fgi.bbox[0]},{Y_FUEL} L {BX[0]},{Y_FUEL} L {BX[0]},{FLOOR+18}", GREEN, arrow=True)
for bx in BX[1:]:
    d.pipe(f"M {bx},{Y_FUEL} L {bx},{FLOOR+18}", GREEN, arrow=True)
d.txt(1130, Y_FUEL - 14, "FUEL GAS", size=11, fill=SUB)

fin.draw(); fout.draw(); fgi.draw()
h.draw()

# convection tube bank (dots) and arch line
for row, yy in enumerate((Y(31), Y(37))):
    for k in range(5):
        xx = X(38) + k * (X(54) - X(38)) / 4
        d.add(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="7" fill="#ffffff" stroke="{EQ}" stroke-width="1.4"/>')
d.add(f'<line x1="{XL+4}" y1="{ARCH}" x2="{XR-4}" y2="{ARCH}" stroke="{SUB}" stroke-width="1.1" stroke-dasharray="4,4"/>')
d.txt(X(46), ARCH + 20, "ARCH", size=10.5, weight="bold", fill=SUB, anchor="middle", ls=1)
d.txt(XL + 14, Y(52), "RADIANT SECTION", size=11, weight="bold", fill=SUB, ls=0.5)
d.txt(XL + 14, Y(52) + 16, "(firebox, slight vacuum)", size=10, fill=SUB)
d.txt(XL + 14, Y(76), "radiant coil", size=10, fill=SUB)

# burners and flames
for bx in BX:
    d.add(f'<rect x="{bx-16}" y="{FLOOR-2}" width="32" height="18" fill="#ffffff" stroke="{EQ}" stroke-width="1.5"/>')
    d.add(f'<path d="M {bx-11},{FLOOR-3} C {bx-15},{FLOOR-26} {bx-2},{FLOOR-36} {bx},{FLOOR-52} '
          f'C {bx+2},{FLOOR-36} {bx+15},{FLOOR-26} {bx+11},{FLOOR-3} Z" fill="#f6d7b0" stroke="#d9822b" stroke-width="1.4"/>')
    # combustion air into the register
    d.add(f'<path d="M {bx-48},{FLOOR+44} L {bx-20},{FLOOR+14}" fill="none" stroke="{CYAN}" stroke-width="2.2" marker-end="url(#aCyan)"/>')
d.txt(BX[0] - 66, FLOOR + 62, "AIR", size=10, weight="bold", fill=CYAN, anchor="middle")
d.txt(X(46), Y_FUEL + 24, "BURNERS WITH HAND-SET AIR REGISTERS", size=10, weight="bold", fill=SUB, anchor="middle")

# tramp air leaks (red dashed)
def leak(x1, y1, x2, y2):
    d.add(f'<path d="M {x1},{y1} L {x2},{y2}" fill="none" stroke="{RED}" stroke-width="1.8" '
          f'stroke-dasharray="6,4" marker-end="url(#aRed)"/>')
leak(XL - 70, Y(64), XL - 4, Y(64))                       # peephole, radiant wall
xh = XL + (XSL - XL) * ((ARCH - Y(31)) / (ARCH - STK0))
leak(xh - 80, Y(31), xh - 3, Y(31))                       # convection header box (sloped wall)
leak(XR + 70, Y(90), XR + 4, Y(90))                       # tube penetration near floor
d.txt(XL - 76, Y(64) - 8, "TRAMP AIR", size=10, weight="bold", fill=RED, anchor="end")
d.txt(XL - 76, Y(64) + 7, "(peephole)", size=9.5, fill=RED, anchor="end")
d.txt(xh - 86, Y(31) + 4, "(header box)", size=9.5, fill=RED, anchor="end")
d.txt(XR + 76, Y(90) + 4, "(tube penetration)", size=9.5, fill=RED)

# stack damper and flue gas
yd = Y(10)
d.add(f'<line x1="{XSL+10}" y1="{yd+16}" x2="{XSR-10}" y2="{yd-16}" stroke="{EQ}" stroke-width="2.4"/>')
d.add(f'<circle cx="{(XSL+XSR)/2}" cy="{yd}" r="4" fill="{EQ}"/>')
d.txt(XSL - 14, yd + 4, "STACK DAMPER", size=10, weight="bold", fill=SUB, anchor="end")
d.add(f'<path d="M {CX},{TOP+20} L {CX},{TOP-30}" fill="none" stroke="{SUB}" stroke-width="2.4" marker-end="url(#aGrey)"/>')
d.txt(CX + 14, TOP - 14, "FLUE GAS", size=10.5, weight="bold", fill=SUB)

# instruments
# AI-102 stack O2
ya2 = Y(17)
d.lead(XSR, ya2, 728, ya2)
d.bubble(750, ya2, "AI", "102", shared=True)
d.txt(780, ya2 + 4, "STACK O2", size=10, fill=SUB)
# AI-101 arch O2 + CO (right sloped wall just above the arch)
ya1 = ARCH - 10
xw = XR - (XR - XSR) * (10 / (ARCH - STK0))
d.lead(xw, ya1, 838, ya1)
d.bubble(860, ya1, "AI", "101", shared=True)
d.txt(890, ya1 + 4, "ARCH O2 + CO", size=10, fill=SUB)
# PI-103 arch draft (left sloped wall)
xwl = XL + (XSL - XL) * (10 / (ARCH - STK0))
d.lead(xwl, ya1, 282, ya1)
d.bubble(260, ya1, "PI", "103", shared=True)
d.txt(230, ya1 + 4, "ARCH DRAFT", size=10, fill=SUB, anchor="end")
# TIC-104 on outlet, output to TV-104 on fuel header
xt = 1000
cv_apex = d.cvalve(xt, Y_FUEL, "TV-104", fail="FC", actuator="above", tag_dy=30)
d.sig(f"M {xt},{Y_OUT} L {xt},{Y_OUT+66}")
d.bubble(xt, Y_OUT + 88, "TIC", "104", shared=True)
d.sig(f"M {xt},{Y_OUT+110} L {xt},{cv_apex[1]}")
d.txt(xt + 30, Y_OUT + 92, "COIL OUTLET", size=10, fill=SUB)
d.txt(xt + 30, Y_OUT + 106, "TEMPERATURE", size=10, fill=SUB)

# equipment tag
d.txt(XR + 16, Y(74), "H-101", size=14, weight="bold")
d.txt(XR + 16, Y(74) + 18, "FIRED HEATER", size=10, fill=SUB, ls=0.4)
d.txt(XR + 16, Y(74) + 34, "natural draft, gas fired", size=9.5, fill=SUB)

# notes
nx, ny = 940, 130
d.txt(nx, ny, "BASIS (ILLUSTRATIVE)", size=11, weight="bold", ls=0.4)
for k, line in enumerate([
        "Generic gas-fired process heater; buoyancy of hot gas",
        "holds the firebox below atmospheric pressure.",
        "Burner air is set by registers and the stack damper;",
        "air leaking in above the burners reaches AI-102",
        "but never reaches the flames.",
        "Not shown: burner management and trips, pilots, relief,",
        "isolation, convection coil detail, line numbers."]):
    d.txt(nx, ny + 20 + 16 * k, line, size=10, fill=SUB if k < 5 else INK)

d.legend([("Process fluid", BLUE, False), ("Fuel gas", GREEN, False), ("Burner air", CYAN, False),
          ("Tramp air", RED, True), ("Instrument signal", SIG, True)], y=890, gap=170, size=11.5)
d.revision("Rev A · conceptual", y=912)
d.save(OUT)
print("saved", OUT)
