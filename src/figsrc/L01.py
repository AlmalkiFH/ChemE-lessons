"""Lesson 01 figures 2-3, recomputed from the lesson's stated model.
Pump: H0 80 m, 65 m at 400 m3/h; BEP 400 m3/h at 78 %, eta = 0.78(1-1.395(x-1)^2) with x = (Q/n)/400
(reproduces the lesson's 71.6 m, 73.5 kW, 36.4 kW, 48.0 kW and 63 % values); motor 0.95, VFD 0.95; rho 850."""
import sys, numpy as np
sys.path.insert(0, "tools"); import figstyle as fs
rho, g, H0 = 850, 9.81, 80.0
a = (80 - 65) / 400**2
sysd = {"A": (20.0, 30 / 400**2), "B": (45.0, 5 / 400**2)}
eta = lambda x: 0.78 * (1 - 1.395 * (x - 1) ** 2)
hyd = lambda Q, H: rho * g * Q / 3600 * H / 1000
def throttled(Q): return hyd(Q, H0 - a * Q**2) / eta(Q / 400) / 0.95
def vsd(Q, s):
    hst, k = sysd[s]; H = hst + k * Q**2; n = np.sqrt((hst + (k + a) * Q**2) / H0)
    return hyd(Q, H) / eta(Q / n / 400) / (0.95 * 0.95), n
assert abs(throttled(300) - 73.5) < 0.3 and abs(vsd(300, "A")[0] - 36.4) < 0.4 and abs(vsd(300, "B")[0] - 48.0) < 0.4

# Figure 2: pump curves vs system curves
f, axs = fs.fig(8.2, 3.6, ncols=2, sharey=True)
Q = np.linspace(0, 450, 200)
for ax, s, n in ((axs[0], "A", 0.75), (axs[1], "B", 0.84)):
    hst, k = sysd[s]
    ax.plot(Q, H0 - a * Q**2, color=fs.RED, label="pump 100 %")
    ax.plot(Q, n**2 * H0 - a * Q**2, color=fs.RED, ls="--", lw=1.6, label=f"pump {int(n*100)} %")
    ax.plot(Q, hst + k * Q**2, color=fs.PETROL, label="system")
    hp, hs = H0 - a * 300**2, hst + k * 300**2
    ax.annotate("", xy=(300, hs), xytext=(300, hp), arrowprops=dict(arrowstyle="<->", color=fs.AMBER, lw=2))
    ax.text(308, (hp + hs) / 2, f"valve\n{hp-hs:.0f} m", color=fs.AMBER, fontweight="bold", va="center")
    ax.plot([300, 300], [hp, hs], "o", color=fs.INK, ms=4)
    ax.set_title(f"System {s}: static head {hst:.0f} m", color=fs.PETROL, fontweight="bold")
    ax.set_xlabel("Flow, Q (m³/h)"); ax.set_xlim(0, 450); ax.set_ylim(0, 90)
axs[0].set_ylabel("Head, H (m)")
h, l = axs[0].get_legend_handles_labels()
f.legend(h, ["pump, full speed", "pump, reduced speed (75 % / 84 %)", "system curve"], loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.06))
f._rect = (0, 0.08, 1, 1)
fs.save(f, "src/figs/L01-att1.svg")

# Figure 3: electrical power vs flow
f, ax = fs.fig(7.2, 3.9)
Q = np.linspace(150, 400, 200)
ax.plot(Q, throttled(Q), color=fs.GREY, label="throttled (A and B)")
ax.plot(Q, vsd(Q, "B")[0], color=fs.PETROL, label="VSD, System B")
ax.plot(Q, vsd(Q, "A")[0], color=fs.RED, label="VSD, System A")
ax.plot(Q, throttled(400) / 0.95 * (Q / 400) ** 3, color=fs.AMBER, ls="--", lw=1.8, label="naive cube law")
ax.set_xlabel("Flow, Q (m³/h)"); ax.set_ylabel("Electrical power (kW)"); ax.set_xlim(150, 400); ax.set_ylim(0, 90)
ax.legend(loc="upper left", ncol=2)
fs.save(f, "src/figs/L01-att2.svg")
print("L01 ok", round(throttled(300), 1), round(vsd(300, 'A')[0], 1), round(vsd(300, 'B')[0], 1))
