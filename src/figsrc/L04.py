"""Lesson 04 figures: semi-batch A + B -> P, second order, isothermal while cooled.
Charge 6000 kg B-solution (8000 mol B), feed 2000 kg (8000 mol A) at constant rate, cp 2.0 kJ/kg K,
dH -300 kJ/mol (dTad 150 K), E 100 kJ/mol, UA 5.7 kW/K. k0 calibrated so accumulation at the end of a 3 h dose
at 80 C is 15.2 % (lesson value). Decomposition: zero order, TD24 = 130 C, Ed 120 kJ/mol, energy for ~300 K rise."""
import sys, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
sys.path.insert(0, "tools"); import figstyle as fs
R, E, dH, cp, nA0, m0, mf = 8.314, 100e3, 300e3, 2000.0, 8000.0, 6000.0, 2000.0
rho = 1000.0
def k(T, k0): return k0 * np.exp(-E / (R * T))
def dose(Tp, tdose, k0, t_end=None, dt=15.0):
    """isothermal semi-batch, explicit Euler; returns t (h), accumulation fraction, (a,b) at end"""
    td = tdose * 3600; te = (t_end or tdose) * 3600; F = nA0 / td; kk = k(Tp, k0)
    n = int(te / dt); a, b = 0.0, nA0; ts = np.empty(n + 1); acc = np.empty(n + 1); ts[0] = 0; acc[0] = 0
    for i in range(n):
        t = i * dt; m = m0 + mf * min(t, td) / td
        r = kk * a * b / (m / rho); r = min(r, (a + (F*dt if t < td else 0)) / dt)
        a += ((F if t < td else 0) - r) * dt; b -= r * dt
        ts[i+1] = (i+1) * dt / 3600; acc[i+1] = a / nA0
    class S: pass
    so = S(); so.y = [[a], [b]]
    return ts, acc, so
def acc_end(Tp, tdose, k0): return dose(Tp, tdose, k0)[1][-1]
k0 = brentq(lambda lk: acc_end(353.15, 3, 10**lk) - 0.152, 8, 16, xtol=1e-4); k0 = 10**k0
a50 = acc_end(323.15, 3, k0)
print("k0 %.3g, acc 80C %.3f, acc 50C %.3f" % (k0, acc_end(353.15, 3, k0), a50))

# Figure 1: Semenov diagram at end of dosing, frozen composition
Tc = np.linspace(55, 100, 200) + 273.15
V = (m0 + mf) / rho
def qgen(Tc, X):
    a = X * nA0; b = X * nA0
    return dH * k(Tc, k0) * a * b / V / 1000
f, ax = fs.fig(7.2, 3.9)
ax.semilogy(Tc - 273.15, qgen(Tc, a50), color=fs.RED); ax.semilogy(Tc - 273.15, qgen(Tc, 0.152), color=fs.PETROL)
Tj = 353.15 - qgen(353.15, 0.152) / 5.7
ax.semilogy(Tc - 273.15, np.clip(5.7 * (Tc - Tj), 1e-3, None), color=fs.GREY, lw=1.8)
ax.semilogy(Tc - 273.15, 5.7 * (Tc - 298.15), color=fs.AMBER, ls="--", lw=1.8)
ax.plot([80], [qgen(353.15, 0.152)], "o", color=fs.PETROL)
ax.text(62, qgen(335, a50) * 1.5, f"generation, {a50*100:.0f} % on board", color=fs.RED)
ax.text(64, 13, "generation, 15 % on board", color=fs.PETROL)
ax.text(56, 5.7 * (330 - 298.15) * 1.35, "removal, 25 °C water", color=fs.AMBER)
ax.text(88, 5.7 * (368 - Tj) * 0.5, f"removal, jacket {Tj-273.15:.0f} °C", color=fs.GREY)
ax.set_ylim(10, 2e4); ax.set_xlim(55, 100); ax.set_xlabel("Reactor temperature (°C)"); ax.set_ylabel("Heat rate (kW)")
fs.save(f, "src/figs/L04-att0.svg")

# Figure 2: MTSR vs process temperature for 4 dosing times (max accumulation over the dose)
Tp = np.linspace(45, 100, 23)
f, ax = fs.fig(7.2, 3.9)
cols = {2: fs.GREY, 3: fs.PETROL, 4: "#8A939C", 6: fs.PETROL_L}
for td in (2, 3, 4, 6):
    mt = [T + 150 * dose(T + 273.15, td, k0)[1].max() for T in Tp]
    ax.plot(Tp, mt, color=cols[td], lw=2.8 if td == 3 else 1.8)
    j = int(np.argmin(abs(Tp - 58))); ax.text(Tp[j] + 0.6, mt[j] + 1, f"{td} h", color=cols[td], va="center", bbox=dict(fc="white", ec="none", pad=1), fontweight="bold" if td == 3 else "normal")
ax.axhline(130, color=fs.RED, ls="--", lw=1.4); ax.text(78, 131.5, "decomposition onset T_D24 130 °C", color=fs.RED, fontsize=10)
ax.axhline(110, color=fs.AMBER, ls="--", lw=1.4); ax.text(46, 111.5, "boiling point (MTT) 110 °C", color=fs.AMBER, fontsize=10, bbox=dict(fc="white", ec="none", pad=1))
m50 = 50 + 150 * dose(323.15, 3, k0)[1].max(); m80 = 80 + 150 * dose(353.15, 3, k0)[1].max()
ax.plot([50], [m50], "o", color=fs.RED); ax.text(52, m50 + 2, f"cold start {m50:.0f} °C", color=fs.RED)
ax.plot([80], [m80], "o", color=fs.PETROL); ax.text(81, m80 - 6, f"base {m80:.0f} °C", color=fs.PETROL)
ax.set_xlim(45, 100); ax.set_ylim(85, 165); ax.set_xlabel("Process temperature (°C)"); ax.set_ylabel("MTSR (°C)")
fs.save(f, "src/figs/L04-att1.svg")
print("MTSR 80 %.1f, 50 %.1f" % (m80, m50))

# Figure 3: loss of cooling (adiabatic) — A: at half dose, feed stopped; B: half dose, feed continues; C: end of cold batch
Ed, Td24 = 120e3, 403.15
qd24 = cp / 1000 * R * Td24**2 / (24 * 3600 * Ed)          # kW/kg at TD24 (TMR = 24 h)
dTd = 300.0
def adiabatic(T0, a0, b0, mass0, feed_on, tdose, t0, hours=12, dt=2.0):
    F = nA0 / (tdose * 3600); T, a, b, z = T0, a0, b0, 0.0; ts = [0.0]; Ts = [T0]
    for i in range(int(hours * 3600 / dt)):
        tt = t0 + i * dt; feeding = feed_on and tt < tdose * 3600
        m = m0 + mf * min(tt, tdose * 3600) / (tdose * 3600) if feed_on else mass0
        r = k(T, k0) * a * b / (m / rho); r = min(r, max(min(a, b), 0) / dt)
        qd = qd24 * np.exp(-Ed / R * (1 / T - 1 / Td24)) * m if z < 1 else 0.0
        z += qd / m / (cp / 1000 * dTd) * dt
        cool = F * 0.25 * (T - 298.15) * cp / 1000 if feeding else 0   # cold feed, 0.25 kg/mol
        T += (dH * r / 1000 + qd - cool) / (m * cp / 1000) * dt
        a += ((F if feeding else 0) - r) * dt; b -= r * dt
        if i % 30 == 29: ts.append(i * dt / 3600); Ts.append(T)
        T = min(T, 750)
    return np.array(ts), np.array(Ts) - 273.15
t, acc, s = dose(353.15, 3, k0, t_end=1.5); a_h, b_h = s.y[0][-1], s.y[1][-1]
tA, TA = adiabatic(353.15, a_h, b_h, m0 + mf / 2, False, 3, 1.5 * 3600)
tB, TB = adiabatic(353.15, a_h, b_h, m0 + mf / 2, True, 3, 1.5 * 3600)
t, acc, s = dose(323.15, 3, k0)
tC, TC = adiabatic(323.15, s.y[0][-1], s.y[1][-1], m0 + mf, False, 3, 3 * 3600)
runaway = lambda t, T: t[np.argmax(np.gradient(T, t))]
print("A max %.0f C; B runaway %.1f h; C runaway %.1f h" % (TA.max(), runaway(tB, TB), runaway(tC, TC)))
f, ax = fs.fig(7.2, 3.9)
ax.plot(tB, TB, color=fs.GREY, label="B  feed continues"); ax.plot(tC, TC, color=fs.RED, label="C  cold start, feed stopped")
ax.plot(tA, TA, color=fs.PETROL, label="A  feed stopped"); ax.axhline(130, color=fs.RED, ls=":", lw=1.4); ax.text(9.0, 140, "T_D24 130 °C", color=fs.RED, fontsize=10)
ax.set_xlim(0, 12); ax.set_xlabel("Hours after cooling failure"); ax.set_ylabel("Temperature (°C)"); ax.legend(loc="center right")
fs.save(f, "src/figs/L04-att2.svg")
