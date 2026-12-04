"""Lesson 01 Figure 1: simplified transfer system (pfd-generator library)."""
import sys, re
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/synced/c1a50286-e603-4ceb-83af-4f00eb640ec2_01840050-7d71-4183-b6ab-700785255e2a/pfd-generator/scripts"))
from pid_lib import PID, EQ, SUB, BLUE, INK, SIG
W, H = 1200, 470
d = PID(W, H, border=False)
Y = 330
d.vessel(60, 170, 220, 400, level=230)
d.equip_tag(140, 438, "TK-1", "SOURCE TANK")
d.vessel(930, 70, 1110, 230, level=120)
d.equip_tag(1020, 268, "TK-2", "DESTINATION", "pressurised / elevated")
d.pipe(f"M 220,{Y} L 386,{Y}")
d.pipe(f"M 434,{Y} L 622,{Y}")
d.pipe(f"M 658,{Y} L 850,{Y} L 850,190 L 930,190", arrow=True)
d.add(f'<circle cx="410" cy="{Y}" r="24" fill="#fff" stroke="{EQ}" stroke-width="1.8"/>')
d.add(f'<path d="M 400,{Y-14} L 424,{Y} L 400,{Y+14}" fill="none" stroke="{EQ}" stroke-width="1.6"/>')
d.txt(410, Y + 52, "P-1", size=12, weight="bold", anchor="middle"); d.txt(410, Y + 68, "fixed speed or VSD", size=10, fill=SUB, anchor="middle")
d.bubble(640, Y - 120, "FIC", "101", shared=True)
d.bubble(520, Y - 70, "FT", "101")
d.lead(520, Y - 3, 520, Y - 48)
d.sig(f"M 542,{Y-70} L 600,{Y-70} L 600,{Y-120} L 618,{Y-120}")
d.sig(f"M 640,{Y-98} L 640,{Y-34}")
d.cvalve(640, Y, "FV-101", fail="FC", actuator="above", tag_dy=44)
for x, lab in ((560, "1"), (780, "2")):
    d.add(f'<circle cx="{x}" cy="{Y+34}" r="12" fill="#B03A2E"/>'); d.txt(x, Y + 39, lab, size=12, weight="bold", fill="#fff", anchor="middle")
d.txt(560, Y + 66, "pump discharge", size=10, fill=SUB, anchor="middle")
d.txt(780, Y + 66, "after valve", size=10, fill=SUB, anchor="middle")
d.txt(1020, 40, "static head = elevation + back-pressure", size=11, fill=SUB, anchor="middle")
out = Path("src/figs/L01-att0.svg")
d.save(str(out))
t = out.read_text()
t = re.sub(r'font-size="([\d.]+)"', lambda m: f'font-size="{float(m.group(1))*1.3:.1f}"', t)
out.write_text(t)
