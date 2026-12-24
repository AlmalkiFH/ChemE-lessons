"""Lesson 02 figures 2-3: blocked-in pressure rise, Eq. (3), integrated with CoolProp properties.
DN250 Sch 40 (ID 254.5 mm, t 9.27 mm), E 200 GPa, nu 0.3, alpha_s 12e-6 /K, start 28 C."""
import sys, numpy as np
sys.path.insert(0, "tools"); import figstyle as fs
from CoolProp.CoolProp import PropsSI
D, t, E, psi, a_s = 0.2545, 9.27e-3, 200e9, 1.25 - 0.3, 12e-6
wall = psi * D / (t * E)
T0 = 301.15
def rise(fluid, P0, dT=27.0, n=270):
    T, P, out = T0, P0, [(0.0, P0)]
    h = dT / n
    for i in range(n):
        beta = PropsSI("isobaric_expansion_coefficient", "T", T, "P", P, fluid)
        kap = PropsSI("isothermal_compressibility", "T", T, "P", P, fluid)
        P += (beta - 3 * a_s) / (kap + wall) * h
        T += h
        out.append(((i + 1) * h, P))
    return np.array(out)
fluids = {"Ammonia": ("Ammonia", fs.AMBER), "Hexane": ("n-Hexane", fs.PETROL), "Water": ("Water", fs.GREY), "Propane": ("Propane", fs.RED)}
res = {}
for lab, (fl, col) in fluids.items():
    psat = PropsSI("P", "T", T0, "Q", 0, fl) if fl != "Water" and fl != "n-Hexane" else 0
    P0 = max(5.0135e5, psat + 1e5)
    res[lab] = rise(fl, P0)
hex_ = res["Hexane"]; dT_flange = np.interp(19.7e5 + 1.0135e5, hex_[:, 1], hex_[:, 0])
print("hexane: slope0 %.2f bar/K, flange at dT %.2f K, end %.0f barg" % ((hex_[1,1]-hex_[0,1])/1e5/0.1, dT_flange, hex_[-1,1]/1e5-1.013))

f, ax = fs.fig(7.2, 4.1)
for lab, (fl, col) in fluids.items():
    r = res[lab]; ax.plot(r[:, 0], r[:, 1] / 1e5 - 1.013, color=col, lw=2.6 if lab == "Hexane" else 2.0)
    ax.text(27.4, r[-1, 1] / 1e5 - 1.013, lab, color=col, va="center", fontweight="bold" if lab == "Hexane" else "normal")
ax.axhline(19.7, color=fs.MUTED, ls="--", lw=1); ax.text(15, 23, "Class 150 flange rating, 19.7 barg", color=fs.MUTED, fontsize=10)
ax.axhline(164, color=fs.MUTED, ls="--", lw=1); ax.text(0.5, 168, "pipe hoop yield ≈ 164 barg", color=fs.MUTED, fontsize=10)
ax.plot([dT_flange], [19.7], "o", color=fs.PETROL, ms=6)
ax.set_xlim(0, 27); ax.set_ylim(0, 400); ax.set_xlabel("Temperature rise after block-in, ΔT (K)"); ax.set_ylabel("Pressure (barg)")
fs.save(f, "src/figs/L02-att1.svg")

# Figure 3: day profile, Eq. (5) with a sinusoidal sun from 06:00 to 18:00 and a loss to 28 C air fitted so that the liquid peaks at 55 C
h = np.linspace(6, 18, 400)
def day(k, n=20):
    T, out = 0.0, [0.0]
    for a, b in zip(h[:-1], h[1:]):
        for j in range(n):
            x = a + (b - a) * j / n
            T += (5.07 * np.sin(np.pi * (x - 6) / 12) - k * T) * (b - a) / n
        out.append(T)
    return np.array(out)
lo, hi = 0.0, 1.0
for _ in range(50):
    k = (lo + hi) / 2
    if day(k).max() > 27: lo = k
    else: hi = k
Tl = 28 + day(k)
print("loss coefficient %.3f 1/h, peak at %.1f h, rating passed at %.2f h" % (k, h[Tl.argmax()], np.interp(dT_flange, day(k)[:200], h[:200])))
P_free = np.interp(Tl - 28, hex_[:, 0], hex_[:, 1]) / 1e5 - 1.013
P_trv = np.minimum(P_free, 19.0)
i = Tl.argmax()
P_trv[i:] = 19.0 - 6.3 * (Tl[i] - Tl[i:])   # cooling after the TRV has let liquid out, about 6.3 bar/K near 55 C and 19 barg
f, ax = fs.fig(7.2, 3.7)
ax.plot(h, P_free, color=fs.RED, label="no relief path (if the joint survived)")
ax.plot(h, P_trv, color=fs.PETROL, lw=3, label="with TRV set at 19 barg")
ax.axhline(19.7, color=fs.MUTED, ls="--", lw=1); ax.text(17.9, 26, "Class 150 flange rating", color=fs.MUTED, fontsize=10, ha="right")
ax.set_xlim(6, 18); ax.set_ylim(0, 220); ax.set_xticks(range(6, 19, 2)); ax.set_xticklabels([f"{x:02d}:00" for x in range(6, 19, 2)])
ax.set_xlabel("Time of day"); ax.set_ylabel("Pressure (barg)"); ax.legend(loc="center", bbox_to_anchor=(0.72, 0.36))
fs.save(f, "src/figs/L02-att2.svg")
print("peak %.0f barg" % P_free.max())
