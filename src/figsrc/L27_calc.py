"""Lesson 27 - Secondary Dust Explosions: every number, table and chart."""
import sys, json, math
sys.path.insert(0, "/home/claude/cheme-lessons/tools")
import numpy as np
import figstyle
from PIL import Image
def savefig2(f, name):
    f.savefig(name+".png", dpi=110, bbox_inches="tight", pad_inches=0.12)
    im = Image.open(name+".png").convert("RGB").quantize(colors=14); im.save(name+".png", optimize=True)
    figstyle.save(f, name+".svg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon, Ellipse

OUT = "/home/claude/cheme-lessons/src/figs/"
# ---- inputs (published) ----
HC = 16.453          # MJ/kg sugar calorific value, IFA (Stahmer & Gerhold 2014)
MEC_fine = 60.0      # g/m3, <20 um fraction, IFA 2014
MEC_84 = 125.0       # g/m3, 84 um sugar, Kuracina et al. 2018
KST = 176.0          # bar m/s, icing sugar, HSL (Westran et al. 2008)
PMAX = 8.6           # bar, same
M_SUC = 342.30       # g/mol C12H22O11
FT3 = 0.0283168
V_enc = 850*FT3      # m3, CSB footnote 10
V_tun = 8700*FT3
# ---- illustrative assumptions ----
RHO_B = 600.0        # kg/m3 settled fine sugar dust (assumed)
R, T, P = 8.314, 298.15, 101325.0

r = {}
r["V_enc"] = V_enc; r["V_tun"] = V_tun
# stoichiometric concentration
n_air = P/(R*T); n_O2 = 0.2095*n_air; n_suc = n_O2/12; c_st = n_suc*M_SUC
r.update(n_air=n_air, n_O2=n_O2, n_suc=n_suc, c_st=c_st)
# layer to cloud
def C(h_mm, H, rho=RHO_B): return rho*1000*h_mm/1000/H   # g/m3
r["m_area_1mm"] = RHO_B*0.001          # kg/m2
r["C_1mm_4m"] = C(1, 4)
r["C_01mm_4m"] = C(0.1, 4)
r["h_for_MEC_4m"] = MEC_fine/C(1, 4)    # mm
# NFPA basis
r["C_nfpa"] = 1200*1000*(1/32*25.4/1000)/3.0
r["LD_600"] = (1/32*25.4)*1200/RHO_B
# energy comparison
m_prim = V_enc*c_st/1000; E_prim = m_prim*HC
m_room = 1000*0.001*RHO_B; E_room = m_room*HC
r.update(m_prim=m_prim, E_prim=E_prim, m_room=m_room, E_room=E_room, ratio=E_room/E_prim)
# cube root law
r["V13"] = V_enc**(1/3); r["dPdt_enc"] = KST/V_enc**(1/3)
r["t_scale"] = PMAX/r["dPdt_enc"]
r["dPdt_20L"] = KST/0.020**(1/3)
# scenario: milling hall 30 x 20 m, 2 mm on 60 m2
A_hall = 600; A_dust = 60; h_sc = 2.0
r["A5pct"] = 0.05*A_hall
r["C_sc_local"] = C(h_sc, 2.0)
r["m_sc"] = A_dust*h_sc/1000*RHO_B
r["C_sc_hall"] = r["m_sc"]*1000/(A_hall*8)
for k, v in r.items(): print(f"{k:14s} {v:.4g}")
json.dump(r, open("/tmp/claude-0/L27_res.json", "w"), indent=1)

# ---------------- Figure 2 (att1): concentration vs layer ----------------
f, ax = figstyle.fig(7.2, 4.2)
h = np.linspace(0, 2, 200)
cols = [figstyle.RED, figstyle.AMBER, figstyle.PETROL, figstyle.GREY]
for Hh, c, ls in zip([1, 2, 4, 8], cols, ["-", "--", "-", ":"]):
    y = C(h, Hh)
    ax.plot(h, y, color=c, ls=ls)
    xi = 2.0 if C(2.0, Hh) < 560 else 560/(RHO_B/Hh)
    ax.annotate(f"cloud {Hh} m deep", (xi, min(C(xi, Hh), 560)), xytext=(-4, 4), textcoords="offset points",
                ha="right", va="bottom", color=c, fontsize=10.5)
ax.axhspan(MEC_fine, MEC_84, color="#E4E1D6", alpha=0.8, lw=0)
ax.text(1.98, 28, "shaded: lowest concentration that explodes, 60–125 g/m³", ha="right", va="center", fontsize=9.5, color=figstyle.INK)
ax.axhline(c_st, color=figstyle.INK, lw=1, ls="-.")
ax.text(0.03, c_st+8, f"just enough air to burn it all: {c_st:.0f} g/m³", fontsize=9.5, color=figstyle.INK)
ax.set_xlim(0, 2); ax.set_ylim(0, 600)
ax.set_xlabel("Layer of settled sugar dust (mm)")
ax.set_ylabel("Dust in the air once lifted (g/m³)")
savefig2(f, OUT+"L27-att1")

# ---------------- Figure 1 (att0): mechanism sequence ----------------
figstyle.apply()
f, axs = plt.subplots(3, 1, figsize=(7.2, 8.4))
titles = ["1  Normal running", "2  Primary explosion", "3  Secondary explosion"]
notes = ["Dust settles as a 1 mm layer\non floor, beams and ducts.\nAir is clear: about 0 g/m³.",
         "A cloud ignites inside the\nconveyor casing. The blast air\nruns ahead and lifts the layer.",
         "The flame reaches the new,\ndense cloud filling the room\nand burns through all of it."]
rng = np.random.default_rng(3)
for i, ax in enumerate(axs):
    ax.set_xlim(0, 17.5); ax.set_ylim(-0.6, 7.4); ax.axis("off"); ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), 10, 6.5, fill=False, ec=figstyle.GREY, lw=1.6))   # room
    ax.add_patch(Rectangle((-0.2, -0.25), 10.4, 0.25, color=figstyle.GREY))           # floor slab
    # beams
    for bx in (2.0, 7.2):
        ax.add_patch(Rectangle((bx, 4.6), 1.8, 0.22, color=figstyle.GREY))
    # conveyor casing
    ax.add_patch(Rectangle((0.6, 1.2), 3.6, 0.9, fill=False, ec=figstyle.INK, lw=1.4))
    ax.text(2.4, 0.62, "conveyor casing", ha="center", fontsize=8.5, color=figstyle.MUTED, bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)
    lay = "#C9A15A"
    if i == 0:
        ax.add_patch(Rectangle((0, 0), 10, 0.09, color=lay))
        for bx in (2.0, 7.2): ax.add_patch(Rectangle((bx, 4.82), 1.8, 0.09, color=lay))
        ax.add_patch(Rectangle((0.6, 2.1), 3.6, 0.09, color=lay))
        ax.annotate("1 mm layer", (8.0, 4.9), xytext=(6.6, 5.8), fontsize=9, arrowprops=dict(arrowstyle="-", color=figstyle.GREY))
    if i == 1:
        ax.add_patch(Rectangle((0.6, 1.2), 3.6, 0.9, color=figstyle.AMBER, alpha=0.55, lw=0))
        ax.text(2.4, 1.55, "flame", ha="center", fontsize=9, color=figstyle.INK)
        for y0 in (0.4, 3.0, 5.2):
            ax.annotate("", (9.3, y0), xytext=(4.6, y0), arrowprops=dict(arrowstyle="->", color=figstyle.PETROL, lw=1.6))
        ax.text(7.0, 3.75, "blast air", ha="center", fontsize=9, color=figstyle.PETROL, bbox=dict(fc="white", ec="none", pad=1))
        pts = rng.uniform([4.5, 0.1], [9.9, 6.3], (260, 2))
        ax.scatter(pts[:, 0], pts[:, 1], s=2.5, color="#A07A30")
        for bx in (2.0, 7.2): ax.add_patch(Rectangle((bx, 4.82), 1.8, 0.04, color=lay))
    if i == 2:
        ax.add_patch(Rectangle((0.05, 0.05), 9.9, 6.4, color=figstyle.RED, alpha=0.28, lw=0))
        pts = rng.uniform([0.1, 0.1], [9.9, 6.3], (420, 2))
        ax.scatter(pts[:, 0], pts[:, 1], s=2.5, color="#A07A30")
        ax.text(5, 3.0, "whole room burning", ha="center", fontsize=9.5, color=figstyle.INK, bbox=dict(fc="white", ec="none", pad=1.5))
        ax.text(10.7, 6.0, "walls and roof give way", fontsize=9, color=figstyle.RED)
    ax.text(0, 7.0, titles[i], fontsize=12.5, fontweight="bold", color=figstyle.INK)
    ax.text(10.7, 3.6, notes[i], va="center", fontsize=11, color=figstyle.INK)
savefig2(f, OUT+"L27-att0")
print("figs done")
