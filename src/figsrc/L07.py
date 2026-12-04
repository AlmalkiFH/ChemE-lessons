"""Lesson 07 figures: weighted least-squares reconciliation of the illustrative C3/C4 network (Table 1),
measurement test (Eq. 7) with and without tank gauge S8, uncertainty per stream, DP vs Coriolis uncertainty."""
import sys, numpy as np
from scipy.stats import norm
sys.path.insert(0, "tools"); import figstyle as fs
x = np.array([60.24, 14.99, 74.55, 30.15, 44.86, 29.12, 17.14, 16.98]); U = np.array([2.0, 0.25, 2.0, 1.5, 2.0, 1.5, 2.5, 0.8])
sig = U / 200 * x
A3 = np.array([[1, 1, -1, 0, 0, 0, 0], [0, 0, 1, -1, -1, 0, 0], [0, 0, 0, 0, 1, -1, -1]], float)
def recon(A, n):
    S = np.diag(sig[:n] ** 2); r = A @ x[:n]; M = np.linalg.inv(A @ S @ A.T)
    a = S @ A.T @ M @ r; V = S @ A.T @ M @ A @ S; xr = x[:n] - a
    z = a / np.sqrt(np.where(np.diag(V) > 1e-12, np.diag(V), np.nan)); Sh = S - V
    return xr, z, r @ M @ r, 200 * np.sqrt(np.diag(Sh)) / xr
A4 = np.hstack([np.vstack([A3, [0, 0, 0, 0, 0, 0, 1]]), [[0], [0], [0], [-1]]])
x3, z3, g3, U3 = recon(A3, 7); x4, z4, g4, U4 = recon(A4, 8)
crit = lambda n: norm.ppf(1 - (1 - 0.95 ** (1 / n)) / 2)
print("gamma %.1f / %.1f" % (g3, g4), "z3", np.round(abs(z3), 2), "z4", np.round(abs(z4), 2), "crit %.2f %.2f" % (crit(7), crit(8)))
# healthy network for the uncertainty figure: same structure, uncertainty does not depend on the gross error
print("U recon", np.round(U3, 2), "U +S8", np.round(U4, 2))
names = [f"S{i}" for i in range(1, 9)]
f, ax = fs.fig(7.2, 3.8); i = np.arange(8); w = 0.38
ax.bar(i[:7] - w / 2, np.nan_to_num(abs(z3)), w, color="#A3A9B0", label="network only")
ax.bar(i + w / 2, np.nan_to_num(abs(z4)), w, color=fs.PETROL, label="with tank gauge S8")
ax.axhline(crit(8), color=fs.RED, ls="--", lw=1.3); ax.text(7.45, crit(8) + 0.06, f"critical {crit(8):.2f}", color=fs.RED, ha="right", fontsize=10)
ax.set_xticks(i, names); ax.set_ylabel("|z|"); ax.set_ylim(0, 3.7); ax.legend(loc="upper left", ncol=2)
fs.save(f, "src/figs/L07-att0.svg")
f, ax = fs.fig(7.2, 3.8); i = np.arange(7); w = 0.27
ax.bar(i - w, U[:7], w, color="#A3A9B0", label="raw"); ax.bar(i, U3, w, color=fs.PETROL_L, label="reconciled")
ax.bar(i + w, U4[:7], w, color=fs.PETROL, label="reconciled + tank gauge")
ax.set_xticks(i, names[:7]); ax.set_ylabel("U, % (k = 2)"); ax.set_ylim(0, 3.0); ax.legend(loc="upper left", ncol=3)
fs.save(f, "src/figs/L07-att1.svg")
fr = np.linspace(0.15, 1, 200)
Udp = np.sqrt(0.6 ** 2 + 0.25 ** 2 + (0.5 * 0.25 / fr ** 2) ** 2); Uc = np.sqrt(0.25 ** 2 + (0.01 / fr) ** 2)
print("DP U at 100/30/20 %%: %.2f %.2f %.2f" % tuple(np.interp([1, .3, .2], fr, Udp)))
f, ax = fs.fig(7.2, 3.6)
ax.plot(fr * 100, Udp, color=fs.RED, lw=2); ax.plot(fr * 100, Uc, color=fs.PETROL, lw=2)
u30 = np.interp(0.3, fr, Udp); ax.plot([30], [u30], "o", color=fs.INK); ax.annotate("1.5 % at 30 % flow", (30, u30), (42, 2.4), arrowprops=dict(arrowstyle="-", color=fs.INK))
ax.text(22, 4.3, "orifice + DP transmitter", color=fs.RED); ax.text(98, 0.4, "Coriolis", color=fs.PETROL, ha="right")
ax.set_xlim(15, 100); ax.set_ylim(0, 5); ax.set_xlabel("Flow, % of meter maximum"); ax.set_ylabel("Installed uncertainty (%)")
fs.save(f, "src/figs/L07-att2.svg")
