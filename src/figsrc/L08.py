"""Lesson 08 figures. Fig 1: diffusion-limited O2 corrosion ratio, D ~ T/mu (Stokes-Einstein), O2 solubility by
IAPWS (2004) Henry constant with steam dilution, Eq. 4. Fig 2: years = spare wall / CUI rate (Table 3).
Fig 3: Eqs. 8-9, 2-in line, 50 mm mineral wool k 0.045, Al cladding e 0.1, bare e 0.9, Churchill-Chu, 30 C ambient,
8400 h/y, 85 % boiler, SAR 3.75/USD."""
import sys, numpy as np
from CoolProp.CoolProp import PropsSI
sys.path.insert(0, "tools"); import figstyle as fs
Tc_, pc_ = 647.096, 22.064e6
def psat(T): return PropsSI("P", "T", T, "Q", 0, "Water")
def kH(T):
    Tr = T / Tc_; tau = 1 - Tr
    return psat(T) * np.exp(-9.44833 / Tr + 4.43822 * tau ** 0.355 / Tr + 11.42005 * Tr ** -0.41 * np.exp(tau))
def DO(Tc):            # mg/L, open vessel at 1 atm
    T = Tc + 273.15; P = 101325.0
    if psat(T) >= P: return 0.0
    x = 0.2095 * (P - psat(T)) / kH(T); rho = PropsSI("D", "T", T, "Q", 0, "Water")
    return x * rho / 18.015e-3 * 32.0   # mol/m3 x 32 g/mol = mg/L
def mu(Tc): T = Tc + 273.15; return PropsSI("V", "T", T, "P", max(2e5, psat(T) * 1.5), "Water")
Dr = lambda Tc: (Tc + 273.15) / 298.15 * mu(25) / mu(Tc)
print("DO 25 %.2f, 60 %.2f, 90 %.2f; D/D25 60 %.2f 120 %.2f 150 %.2f" % (DO(25), DO(60), DO(90), Dr(60), Dr(120), Dr(150)))
T = np.linspace(20, 150, 261)
op = np.array([Dr(t) * DO(t) / DO(25) if t <= 100 else np.nan for t in T]); cl = np.array([Dr(t) for t in T])
f, ax = fs.fig(7.2, 3.8)
ax.plot(T, cl, color=fs.PETROL, lw=2.2); ax.plot(T, op, color=fs.AMBER, lw=2.2)
ax.text(118, 5.6, "closed (O₂ retained)", color=fs.PETROL, ha="right"); ax.text(62, 1.45, "open (O₂ escapes)", color=fs.AMBER)
ax.set_xlim(20, 150); ax.set_ylim(0, 8); ax.set_xlabel("Metal / water temperature (°C)"); ax.set_ylabel("O₂-limited rate ÷ rate at 25 °C")
fs.save(f, "src/figs/L08-att0.svg")

rate = np.linspace(0.05, 1.2, 300)
f, ax = fs.fig(7.2, 3.8)
for sp, c, lab in ((1.62, fs.RED, "2-in Sch 40 (1.62 mm)"), (3.05, fs.PETROL, "2-in Sch 80 (3.05 mm)"), (3.42, fs.PETROL_L, "6-in Sch 40 (3.42 mm)")):
    ax.plot(rate, sp / rate, color=c, lw=2, label=lab)
ax.axhline(5, color=fs.AMBER, ls="--", lw=1.4); ax.text(1.18, 5.5, "5-year inspection interval", color=fs.AMBER, ha="right", fontsize=10)
ax.plot([1.62 / 5], [5], "o", color=fs.RED); ax.annotate("0.32 mm/y", (1.62 / 5, 5), (0.42, 10), color=fs.RED, arrowprops=dict(arrowstyle="-", color=fs.RED))
ax.set_xlim(0, 1.2); ax.set_ylim(0, 25); ax.set_xlabel("Local CUI rate after coating failure (mm/y)"); ax.set_ylabel("Years to minimum thickness"); ax.legend()
fs.save(f, "src/figs/L08-att1.svg")

sb, Ta = 5.670e-8, 303.15
def air(Tf):
    k = PropsSI("L", "T", Tf, "P", 101325, "Air"); m = PropsSI("V", "T", Tf, "P", 101325, "Air")
    rho = PropsSI("D", "T", Tf, "P", 101325, "Air"); cp = PropsSI("C", "T", Tf, "P", 101325, "Air")
    return k, m / rho, k / (rho * cp)
def hout(Ts, D, eps):
    k, nu, al = air((Ts + Ta) / 2); Ra = 9.81 / ((Ts + Ta) / 2) * (Ts - Ta) * D ** 3 / (nu * al); Pr = nu / al
    Nu = (0.6 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * k / D + eps * sb * (Ts ** 4 - Ta ** 4) / (Ts - Ta)
D1 = 0.0603; D2 = D1 + 0.1
def q_bare(Tp): return hout(Tp, D1, 0.9) * np.pi * D1 * (Tp - Ta)
def q_ins(Tp):
    Ts = Ta + 5
    for _ in range(60):
        q = (Tp - Ta) / (np.log(D2 / D1) / (2 * np.pi * 0.045) + 1 / (hout(Ts, D2, 0.1) * np.pi * D2)); Ts = Ta + q / (hout(Ts, D2, 0.1) * np.pi * D2)
    return q
def mmbtu(Tc): Tp = Tc + 273.15; return (q_bare(Tp) - q_ins(Tp)) * 8400 * 3600 / 0.85 / 1.055056e9
print("saved at 120 C: %.2f MMBtu/m.y -> SAR %.1f at $2.15" % (mmbtu(120), mmbtu(120) * 2.15 * 3.75))
Tl = np.linspace(60, 180, 61); fuel = np.array([mmbtu(t) for t in Tl])
f, ax = fs.fig(7.2, 3.8)
for P, c, lab in ((9.0, fs.RED, "LR marginal ($9.00)"), (4.0, fs.PETROL_L, "mid ($4.00)"), (2.15, fs.PETROL, "regulated 2025 methane ($2.15)")):
    ax.plot(Tl, fuel * P * 3.75, color=c, lw=2, label=lab)
ax.axhline(100, color=fs.AMBER, ls="--", lw=1.4, label="illustrative CUI upkeep (SAR 100/m·y)")
ax.set_xlim(60, 180); ax.set_ylim(0, 620); ax.set_xlabel("Line temperature (°C), 2-in line, 50 mm insulation"); ax.set_ylabel("Fuel value saved (SAR/m·y)"); ax.legend(loc="upper left")
fs.save(f, "src/figs/L08-att2.svg")
