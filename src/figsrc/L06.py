"""Lesson 06 figures. Threshold fouling (Ebert-Panchal form, Eq. 4) with E = 68 kJ/mol; alpha, gamma calibrated so the
260 C threshold is 2.0 m/s and the rate at 1.2 m/s is 3.0e-11 m2K/J. Re ~ v, tau_w = 3.4 Pa (v/1.2)^1.8.
Exchanger: counter-current e-NTU, Cmin 140 kW/K, Cr 0.449, U0 380 W/m2K, A 700 m2, dTmax 110 K.
Economics Eq. 8: cleaning 60 k$, 5 d downtime (whole duty to furnace), furnace eta 0.88."""
import sys, numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, "tools"); import figstyle as fs
R, E, T0 = 8.314, 68e3, 533.15
tau = lambda v: 3.4 * (v / 1.2) ** 1.8
G = 3.0e-11 / ((2.0 / 1.2) ** -0.66 * tau(2.0) / 1.2 ** -0.66 * 1.0 - tau(1.2)) if False else None
# solve: A*1.2^-.66 - G*tau(1.2) = 3e-11 ; A*2^-.66 = G*tau(2)
M = np.array([[1.2 ** -0.66, -tau(1.2)], [2.0 ** -0.66, -tau(2.0)]]); A, G = np.linalg.solve(M, [3.0e-11, 0])
def rate(v, Tc): return A * v ** -0.66 * np.exp(-E / R * (1 / (Tc + 273.15) - 1 / T0)) - G * tau(v)
from scipy.optimize import brentq
thr = {T: brentq(lambda v: rate(v, T), 0.3, 6) for T in (240, 260, 280)}
print("thresholds", {k: round(v, 2) for k, v in thr.items()}, "rate/yr at op %.2e" % (rate(1.2, 260) * 3.156e7))
yr = 3.156e7
f, ax = fs.fig(7.2, 3.9)
v = np.linspace(0.45, 3.2, 200)
cols = {280: fs.RED, 260: fs.AMBER, 240: fs.PETROL_L}
for T in (280, 260, 240):
    ax.plot(v, rate(v, T) * yr * 1e4, color=cols[T], lw=2)
    ax.plot([thr[T]], [0], "o", mfc="white", mec=cols[T], mew=1.6, ms=7)
    ax.text(thr[T] + 0.04, 1.2, f"{thr[T]:.1f}", color=cols[T], fontsize=10)
ax.text(2.62, 28, "Tf = 280 °C", color=fs.RED, fontweight="bold"); ax.text(2.62, 24.5, "Tf = 260 °C", color=fs.AMBER, fontweight="bold")
ax.text(2.62, 20.5, "Tf = 240 °C", color=fs.PETROL_L, fontweight="bold"); ax.text(2.62, 12.5, "open circles =\nthreshold velocity", color=fs.MUTED, fontsize=10)
op = rate(1.2, 260) * yr * 1e4
ax.plot([1.2], [op], "o", color=fs.PETROL, ms=8); ax.annotate("operating point\n1.2 m/s, 260 °C", (1.2, op), (1.45, 30), color=fs.PETROL, arrowprops=dict(arrowstyle="-", color=fs.PETROL))
ax.axhline(0, color=fs.GREY, lw=1); ax.set_xlim(0.45, 3.2); ax.set_ylim(-6, 40)
ax.set_xlabel("Tube-side velocity (m/s)"); ax.set_ylabel("Fouling rate (10⁻⁴ m²K/W per year)")
fs.save(f, "src/figs/L06-att0.svg")

# Figure 2: lost duty vs time
Cmin, Cr, U0, Ar, dT = 140e3, 0.449, 380.0, 700.0, 110.0
def eps(ntu): return (1 - np.exp(-ntu * (1 - Cr))) / (1 - Cr * np.exp(-ntu * (1 - Cr)))
rf = rate(1.2, 260) * yr
def Q(t): U = 1 / (1 / U0 + rf * t); return eps(U * Ar / Cmin) * Cmin * dT / 1e6
Qc = Q(0); dQ = lambda t: Qc - Q(t)
print("Qclean %.2f, Q 1y %.2f, lost %.2f MW" % (Qc, Q(1), dQ(1)))
t = np.linspace(0, 4, 200)
f, ax = fs.fig(7.2, 3.6)
ax.plot(t, dQ(t), color=fs.RED, lw=2); ax.plot([1], [dQ(1)], "o", color=fs.PETROL, ms=8)
ax.text(1.1, dQ(1) - 0.15, f"{dQ(1):.2f} MW after 1 year", color=fs.PETROL, fontweight="bold", va="top")
ax.set_xlim(-0.1, 4.1); ax.set_ylim(0, 4.6); ax.set_xlabel("Time since cleaning (years)"); ax.set_ylabel("Lost duty (MW)")
fs.save(f, "src/figs/L06-att2.svg")

# Figure 3: average cost rate vs interval
from scipy.integrate import quad
def J(T, P):
    pg = P / 1.055e9 * 1e6              # $ per MJ... P $/MMBtu -> $/J * 1e6 = $/MJ
    perJ = P / 1.055056e9                 # $/J
    loss = quad(lambda s: dQ(s) * 1e6 / 0.88 * perJ * yr, 0, T)[0]   # $
    Cd = Qc * 1e6 / 0.88 * perJ * 5 * 86400
    return (60e3 + Cd + loss) / (T + 5 / 365) / 1e3
for P in (2.15, 8): print(P, [round(J(T, P)) for T in (0.25, 0.5, 1, 2, 4)])
f, ax = fs.fig(7.2, 3.9)
T = np.linspace(0.12, 4, 160)
for P, c, lab, y in ((8, fs.RED, "gas $8/MMBtu", 560), (2.15, fs.PETROL, "gas $2.15/MMBtu", 235)):
    jj = [J(x, P) for x in T]; ax.plot(T, jj, color=c, lw=2)
    o = minimize_scalar(lambda x: J(x, P), bounds=(0.2, 3), method="bounded")
    ax.plot([o.x], [o.fun], "o", color=fs.AMBER, ms=8); ax.text(o.x + 0.06, o.fun - 18, f"T* = {o.x:.2f} y", color=c, fontweight="bold", va="top")
    ax.text(3.95, y, lab, color=c, ha="right"); print("opt", P, round(o.x, 2), round(o.fun))
ax.set_xlim(0, 4); ax.set_ylim(0, 800); ax.set_xlabel("Cleaning interval (years)"); ax.set_ylabel("Average cost (k$/y)")
fs.save(f, "src/figs/L06-att1.svg")
