import sys, json, numpy as np
sys.path.insert(0, "/home/claude/cheme-lessons/tools")
import figstyle
from figstyle import PETROL, PETROL_L, RED, AMBER, GREY
import matplotlib.pyplot as plt

r = json.load(open("results.json"))
P = np.load("profiles.npz")
lv = P["levels"]

# Figure 2 (att1): surface potential vs liquid depth
f, ax = figstyle.fig(7.2, 4.0)
ax.axhspan(20, 40, color="#F6E3CF", alpha=0.6, lw=0)
ax.axhline(25, color=AMBER, lw=1.2, ls="--")
ax.text(11.8, 26.2, "25 kV guide value", color="#9A5A14", ha="right", fontsize=10)
ax.text(11.8, 37.6, "published thresholds 20–40 kV", color="#9A5A14", ha="right", fontsize=9.5)
ax.plot(lv, P["slab"]/1e3, color=GREY, lw=1.6, ls=":", label="Base, flat-slab estimate (no walls)")
ax.plot(lv, P["Ba"]/1e3, color=RED, label="Base: 150 m³/h, 9 s after F-201")
ax.plot(lv, P["O1"]/1e3, color=PETROL, label="O1: 30 s residence (RV-201)")
ax.plot(lv, P["O2"]/1e3, color=PETROL_L, ls="--", label="O2: 75 m³/h")
ax.set_xlim(0, 12); ax.set_ylim(0, 72)
ax.set_xlabel("Liquid depth in TK-201, m")
ax.set_ylabel("Liquid-surface potential, kV")
ax.legend(loc="upper left", fontsize=9.5)
figstyle.save(f, "L10-att1.svg")
f, ax = None, None

# Figure 3 (att2): fraction of charge surviving vs residence time
er, eps0 = 2.0, 8.854e-12
t = np.linspace(0, 60, 400)
f, ax = figstyle.fig(7.2, 3.8)
cols = {1: RED, 3: AMBER, 10: PETROL_L, 50: PETROL}
for k, c in cols.items():
    tau = er*eps0/(k*1e-12)
    ax.plot(t, 100*np.exp(-t/tau), color=c, label=f"{k} pS/m  (τ = {tau:.1f} s)" if tau >= 1 else f"{k} pS/m  (τ = {tau:.2f} s)")
for x, lab in ((9, "9 s: existing pipe"), (30, "30 s: common minimum")):
    ax.axvline(x, color=GREY, lw=1, ls=":")
    ax.text(x+0.8, 92, lab, fontsize=9.5, color=GREY)
ax.set_xlim(0, 60); ax.set_ylim(0, 100)
ax.set_xlabel("Residence time between filter and tank, s")
ax.set_ylabel("Charge still on the liquid, %")
ax.legend(loc="center right", fontsize=9.5, title="Conductivity", title_fontsize=9.5)
figstyle.save(f, "L10-att2.svg")
print("ok")
