"""Lesson 05 figures. Loop: FOPDT Kp 0.25 %O2/%, tau 25 s, theta 8 s; PI Kc 3.03, Ti 25 s;
Choudhury two-parameter stiction S 8 %, J 6 %; filtered load disturbance sigma 0.04 %O2 (2 min filter).
Combustion: methane, wet O2, stack 330 C, air 35 C, casing loss 1.5 % of fired, JANAF cp 298/600 K linearised."""
import sys, numpy as np
sys.path.insert(0, "tools"); import figstyle as fs
dt, tau, th, Kp, Kc, Ti, S, J = 0.1, 25.0, 8.0, 0.25, 3.03, 25.0, 8.0, 6.0
def sim(sticky, minutes=60, seed=3, sp=2.66):
    rng = np.random.default_rng(seed); n = int(minutes * 60 / dt); nd = int(th / dt)
    a = np.exp(-dt / 120); d = 0.0; dsig = 0.04 * np.sqrt(1 - a * a)
    y = 0.0; I = 0.0; u0 = 0.0; v = 0.0; xs = 0.0; stuck = True; lastdir = 0
    buf = np.zeros(nd + 1); out = np.empty(n)
    for i in range(n):
        d = a * d + dsig * rng.standard_normal()
        pv = y + d + 0.3; e = -pv             # deviation variables, SP at 0
        I += Kc * e * dt / Ti; op = Kc * e + I
        if not sticky: v = op
        else:
            if stuck:
                dirn = np.sign(op - xs)
                lim = S if (dirn != lastdir and lastdir != 0) else J
                if abs(op - xs) > lim:
                    v = op - dirn * (S - J) / 2; xs = op; stuck = False; lastdir = dirn
            else:
                if np.sign(op - xs) == lastdir and op != xs: v = op - lastdir * (S - J) / 2; xs = op
                else: stuck = True; xs = op
        buf = np.roll(buf, 1); buf[0] = v
        y += dt / tau * (Kp * buf[nd] - y)
        out[i] = pv
    return np.arange(n) * dt / 60, out + sp
t, yh = sim(False); t, ys = sim(True)
m = t > 5
print("sigma healthy %.3f sticky %.3f, peak %.2f" % (yh[m].std(), ys[m].std(), abs(ys[m] - ys[m].mean()).max()))
f, ax = fs.fig(7.2, 3.0)
w = (t >= 5) & (t <= 20)
ax.plot(t[w] - 5, yh[w], color=fs.MUTED, lw=1.4); ax.plot(t[w] - 5, ys[w], color=fs.PETROL, lw=2)
ax.axhline(1.5, color=fs.RED, ls='--', lw=1.2); ax.text(0.1, 1.42, 'O₂ limit 1.5 %', color=fs.RED, va='top', fontsize=10)
ax.text(14.8, 3.88, "sticky damper", color=fs.PETROL, ha="right"); ax.text(14.8, 2.25, "healthy damper", va="top", color=fs.MUTED, ha="right")
ax.set_xlim(-0.3, 15); ax.set_ylim(1.1, 4.0); ax.set_xlabel("Time (min)"); ax.set_ylabel("Stack O₂, wet (%)")
fs.save(f, "src/figs/L05-att0.svg")

# Figure 2: lesson table
r = np.array([0.25, 0.5, 1, 1.5]); amp = [0.85, 0.85, 0.82, 0.76]; per = [17.8, 5.8, 2.8, 1.9]; per3 = [10.3, 5.2, 2.7, 1.9]
f, (a1, a2) = fs.fig(7.2, 3.0, ncols=2)
a1.plot(r, amp, "o-", color=fs.PETROL); a1.axhline(0.75, color=fs.AMBER, ls="--", lw=1.3); a1.text(1.5, 0.70, "Eq. 2 estimate 0.75", color=fs.AMBER, ha="right", va="top", fontsize=10)
a1.set_ylim(0, 1.05); a1.set_xlabel("Kc / Kc0"); a1.set_ylabel("Amplitude (%O₂)")
a2.plot(r, per, "o-", color=fs.PETROL, label="simulation"); a2.plot(r, per3, "s--", color=fs.GREY, ms=5, lw=1.4, label="Eq. 3")
a2.set_ylim(0, 19); a2.set_xlabel("Kc / Kc0"); a2.set_ylabel("Period (min)"); a2.legend()
fs.save(f, "src/figs/L05-att1.svg")

# Figure 3: efficiency vs stack O2
cp = {"CO2": (37.1, 47.3), "H2O": (33.6, 36.3), "O2": (29.4, 32.1), "N2": (29.1, 30.1)}
Tm = (35 + 330) / 2 + 273.15
c = {k: v[0] + (v[1] - v[0]) * (Tm - 298) / 302 for k, v in cp.items()}
def eta(e):
    n = {"CO2": 1, "H2O": 2, "O2": 2 * e, "N2": 7.52 * (1 + e)}
    loss = sum(n[k] * c[k] for k in n) * 295 / 1000
    return 1 - loss / 802.3 - 0.015, 2 * e / sum(n.values())
e = np.linspace(0.03, 0.45, 300); E, X = np.array([eta(x) for x in e]).T
from numpy import interp
eb, ea = interp(2.66, X * 100, E), interp(1.54, X * 100, E)
print("eta before %.4f after %.4f  fuel saved %.0f kW" % (eb, ea, 30000 * (1 / eb - 1 / ea)))
f, ax = fs.fig(7.2, 3.6)
ax.plot(X * 100, E * 100, color=fs.INK, lw=2); ax.axvline(1.5, color=fs.RED, ls="--", lw=1.4); ax.text(1.58, 86.6, "O₂ limit 1.5 %", color=fs.RED)
ax.plot([2.66], [eb * 100], "o", color=fs.GREY, ms=8); ax.text(2.8, eb * 100 + 0.12, f"before 2.66 %  ({eb*100:.1f} %)", color=fs.GREY)
ax.plot([1.54], [ea * 100], "o", color=fs.PETROL, ms=8); ax.text(1.68, ea * 100 + 0.12, f"after 1.54 %  ({ea*100:.1f} %)", color=fs.PETROL)
ax.set_xlim(0.8, 6); ax.set_ylim(81, 87); ax.set_xlabel("Stack O₂, wet (%)"); ax.set_ylabel("Efficiency, LHV (%)")
fs.save(f, "src/figs/L05-att2.svg")
