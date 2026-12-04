"""Lesson 03 figures: Fenske-Underwood-Gilliland(Molokanov) for the C3 splitter, xF .70, xD .996, xB .05, alpha 1.12.
Fig 3 uses a two-term annual-cost model (energy ∝ R+1; column capital ∝ actual trays; heat-pump compressor ∝ vapour)
calibrated to the lesson's stated results (optima 1.05 / 1.07 Rmin; TAC ≈ 34 and 26 M SAR/y)."""
import sys, numpy as np
from scipy.optimize import brentq
sys.path.insert(0, "tools"); import figstyle as fs
xF, xD, xB = 0.70, 0.996, 0.05
nmin = lambda a: np.log(xD / (1 - xD) * (1 - xB) / xB) / np.log(a)
rmin = lambda a: (xD / xF - a * (1 - xD) / (1 - xF)) / (a - 1)
def N_of(R, a=1.12):
    X = (R - rmin(a)) / (R + 1)
    Y = 1 - np.exp((1 + 54.4 * X) / (11 + 117.2 * X) * (X - 1) / np.sqrt(X))
    return (Y + nmin(a)) / (1 - Y)
D, M, lam = 805, 42.08, 291
Q = lambda R: (R + 1) * D * M * lam / 3600 / 1000  # MW
Rm = rmin(1.12)
assert abs(N_of(1.1 * Rm) - 175) < 1.5 and abs(Q(1.1 * Rm) - 38.1) < 0.2 and abs(nmin(1.12) - 74.7) < 0.1

# Figure 1
a = np.linspace(1.05, 1.6, 300)
f, ax = fs.fig(7.2, 3.9); ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
ax.plot(a, rmin(a), color=fs.PETROL, label="R_min (left)")
ax2.plot(a, nmin(a), color=fs.AMBER, ls="--", label="N_min (right)")
ax.plot([1.12], [Rm], "o", color=fs.PETROL); ax.annotate("C3 splitter: α = 1.12\nR_min = 11.7", (1.12, Rm), (1.2, 20), color=fs.PETROL, arrowprops=dict(arrowstyle="-", color=fs.PETROL))
ax.set_ylim(0, 30); ax2.set_ylim(0, 100); ax.set_xlabel("Relative volatility, α"); ax.set_ylabel("Minimum reflux ratio, R_min", color=fs.PETROL); ax2.set_ylabel("Minimum stages, N_min", color=fs.AMBER)
ax.text(1.45, 3.6, "R_min", color=fs.PETROL); ax2.text(1.42, 33, "N_min", color=fs.AMBER)
fs.save(f, "src/figs/L03-att0.svg")

# Figure 2
r = np.linspace(1.02, 1.8, 300)
f, ax = fs.fig(7.2, 3.9); ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
ax.plot(r, N_of(r * Rm), color=fs.PETROL); ax2.plot(r, Q(r * Rm), color=fs.RED, ls="--")
ax.plot([1.1], [N_of(1.1 * Rm)], "o", color=fs.INK); ax.annotate("design 1.10·R_min\nN = 175, Q = 38 MW", (1.1, N_of(1.1 * Rm)), (1.32, 300), arrowprops=dict(arrowstyle="-", color=fs.INK))
ax.set_ylim(0, 450); ax2.set_ylim(30, 60); ax.set_xlabel("R / R_min"); ax.set_ylabel("Theoretical stages, N", color=fs.PETROL); ax2.set_ylabel("Reboiler duty, MW", color=fs.RED)
fs.save(f, "src/figs/L03-att1.svg")

# Figure 3: calibrated cost model
trays = lambda rr: N_of(rr * Rm) / 0.85
EA = lambda rr: 18.7 * (rr * Rm + 1) / (1.1 * Rm + 1)
EB = lambda rr: 7.0 * (rr * Rm + 1) / (1.1 * Rm + 1)
def fit(E, target_opt, target_tac, comp=0.0):
    def opt_for(c1):
        rr = np.linspace(1.02, 1.6, 2000); tac = E(rr) + c1 * trays(rr) + comp * (rr * Rm + 1) / (1.1 * Rm + 1)
        return rr[np.argmin(tac)]
    c1 = brentq(lambda c: opt_for(c) - target_opt, 1e-4, 1.0)
    rr = target_opt; c0 = target_tac - (E(rr) + c1 * trays(rr) + comp * (rr * Rm + 1) / (1.1 * Rm + 1))
    return lambda x: c0 + E(x) + c1 * trays(x) + comp * (x * Rm + 1) / (1.1 * Rm + 1)
TA = fit(EA, 1.05, 34.0); TB = fit(EB, 1.07, 26.0, comp=42 * 0.1175)
r = np.linspace(1.02, 1.6, 300)
f, ax = fs.fig(7.2, 3.9)
ax.plot(r, TA(r), color=fs.RED, label="A: LP steam reboiler"); ax.plot(r, TB(r), color=fs.PETROL, label="B: heat pump (2027 tariff)")
for T, ro, c in ((TA, 1.05, fs.RED), (TB, 1.07, fs.PETROL)):
    ax.plot([ro], [T(ro)], "o", color=fs.INK, ms=6)
ax.set_ylim(0, 60); ax.set_xlim(1.0, 1.62); ax.set_xlabel("R / R_min"); ax.set_ylabel("Total annual cost, M SAR/y"); ax.legend(loc="upper left")
fs.save(f, "src/figs/L03-att2.svg")
print("L03 ok", round(TA(1.2) / TA(1.05) - 1, 3))
