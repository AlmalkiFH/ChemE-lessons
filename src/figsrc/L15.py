"""Lesson 15 — Water hammer: all numbers, the transient simulation and the charts.
Basis is ILLUSTRATIVE (a generic diesel feed line from a crude unit to a hydrotreater), not any real plant."""
import sys, json, math, os
sys.path.insert(0, '/home/claude/cheme-lessons/tools')
import figstyle as fs
import numpy as np
from PIL import Image

SCR = os.environ.get('SCR', '/tmp')
out = {}
g = 9.81
# ---------------- Basis (illustrative) ----------------
L = 2000.0          # m, line length
D = 0.2545          # m, internal diameter (10-in Sch 40, 9.27 mm wall)
e = 0.00927         # m, wall thickness
E = 207e9           # Pa, steel modulus
rho = 830.0         # kg/m3, diesel
K = 1.5e9           # Pa, diesel bulk modulus (illustrative typical value)
Q0 = 650 / 3600    # m3/s
f_D = 0.015         # Darcy friction factor (illustrative, turbulent commercial steel)
P_drum = 2.0e5      # Pa g, pressure in the hydrotreater's feed surge drum, just downstream of the valve
P_design = 19.0     # barg, line design pressure (illustrative, ASME Class 150 at ambient is ~19.6 bar)
A = math.pi * D**2 / 4
v0 = Q0 / A
a_rigid = math.sqrt(K / rho)
stiff = K * D / (E * e)
a = a_rigid / math.sqrt(1 + stiff)
dP_J = rho * a * v0
T_pipe = 2 * L / a
dP_fric = f_D * L / D * rho * v0**2 / 2
out.update(A=A, v0=v0, a_rigid=a_rigid, stiff=stiff, a=a, dP_J_bar=dP_J / 1e5, T_pipe=T_pipe,
           dP_fric_bar=dP_fric / 1e5, allow_bar=1.1 * P_design)
# per 1 m/s, sense of scale
out['J_per_ms_diesel_bar'] = rho * a / 1e5
a_w = math.sqrt(2.2e9 / 1000) / math.sqrt(1 + 2.2e9 * D / (E * e))
out['a_water'] = a_w
out['J_per_ms_water_bar'] = 1000 * a_w / 1e5
# Slow-closure estimate (Michaud), eq. 3
for t in (5, 10, 15, 30, 60):
    out[f'michaud_{t}s_bar'] = 2 * rho * L * v0 / t / 1e5
# ---------------- Pump curve (illustrative) ----------------
dP_valve_open = 0.2e5
P_pump_rated = P_drum + dP_valve_open + dP_fric          # discharge pressure at rated flow, Pa g
P_shut = P_pump_rated + 2.0e5                             # shut-off ~2 bar above rated (illustrative)
kp = (P_shut - P_pump_rated) / Q0**2
out.update(P_pump_rated_bar=P_pump_rated / 1e5, P_shut_bar=P_shut / 1e5,
           P_valve_up_steady_bar=(P_drum + dP_valve_open) / 1e5)

# ---------------- Valve characteristic (illustrative ball valve) ----------------
def cv_frac(x):
    x = np.clip(x, 0, 1)
    return x ** 2.5        # fraction of full-open Cv at fractional opening x

# full-open valve: Q0 = C * sqrt(dP_valve_open)
Cmax = Q0 / math.sqrt(dP_valve_open)

def opening_linear(t, ts):
    return max(0.0, 1 - t / ts)

def opening_two_stage(t, t1=4.0, x1=0.55, ts=30.0):
    if t <= t1:
        return 1 - (1 - x1) * t / t1
    return max(0.0, x1 * (1 - (t - t1) / (ts - t1)))

# ---------------- Method of characteristics (pressure form) ----------------
def moc(opening, t_end=45.0, N=80):
    dx = L / N; dt = dx / a
    B = rho * a / A                       # Pa per (m3/s)
    R = f_D * dx / (2 * D * A**2) * rho   # Pa per (m3/s)^2
    P = np.array([P_pump_rated - (P_pump_rated - (P_drum + dP_valve_open)) * i / N for i in range(N + 1)])
    Q = np.full(N + 1, Q0)
    ts, Pv, Qv, Pmax = [], [], [], P.copy()
    t = 0.0
    while t <= t_end:
        ts.append(t); Pv.append(P[-1]); Qv.append(Q[-1])
        Pn, Qn = P.copy(), Q.copy()
        CP = P[:-1] + B * Q[:-1] - R * Q[:-1] * np.abs(Q[:-1])   # from i-1 to i
        CM = P[1:] - B * Q[1:] + R * Q[1:] * np.abs(Q[1:])       # from i+1 to i
        Pn[1:-1] = 0.5 * (CP[:-1] + CM[1:])
        Qn[1:-1] = (Pn[1:-1] - CM[1:]) / B
        # upstream: pump P = P_shut - kp Q|Q| with C-: P = CM0 + B Q
        cm = CM[0]
        # kp Q^2 + B Q + (cm - P_shut) = 0
        disc = B**2 - 4 * kp * (cm - P_shut)
        q = (-B + math.sqrt(disc)) / (2 * kp)
        Qn[0] = q; Pn[0] = cm + B * q
        # downstream valve: Q = Cv*sqrt(P - P_drum), with C+: P = cp - B Q
        cp = CP[-1]; Cv = Cmax * cv_frac(opening(t + dt))
        if Cv <= 1e-12:
            Qn[-1] = 0.0; Pn[-1] = cp
        else:
            # Q = Cv sqrt(cp - B Q - Ps)  -> Q^2 + Cv^2 B Q - Cv^2 (cp - Ps) = 0
            bq = Cv**2 * B; cq = -Cv**2 * (cp - P_drum)
            q = (-bq + math.sqrt(bq**2 - 4 * cq)) / 2
            if cp - P_drum < 0:
                q = 0.0
            Qn[-1] = q; Pn[-1] = cp - B * q
        P, Q = Pn, Qn
        Pmax = np.maximum(Pmax, P)
        t += dt
    return np.array(ts), np.array(Pv) / 1e5, np.array(Qv) / Q0, Pmax / 1e5

cases = {
    'instant': (lambda t: 0.0, 'Instant closure (reference)'),
    'ball5':  (lambda t: opening_linear(t, 5.0), 'Ball valve, 5 s stroke'),
    'ball15': (lambda t: opening_linear(t, 15.0), 'Ball valve, 15 s stroke'),
    'ball30': (lambda t: opening_linear(t, 30.0), 'Ball valve, 30 s stroke'),
    'stage30': (lambda t: opening_two_stage(t), 'Two-stage, 30 s (to 55 % open in 4 s, then slow)'),
}
res = {}
for k, (fn, lab) in cases.items():
    tt, pv, qv, pmax = moc(fn)
    res[k] = (tt, pv, qv)
    # effective closure: time from flow 90 % to 0 %
    i90 = np.argmax(qv < 0.9) if (qv < 0.9).any() else 0
    i0 = np.argmax(qv <= 1e-6) if (qv <= 1e-6).any() else len(qv) - 1
    out[f'{k}_peak_valve_barg'] = float(pv.max())
    out[f'{k}_peak_line_barg'] = float(pmax.max())
    out[f'{k}_t90'] = float(tt[i90]); out[f'{k}_t0'] = float(tt[i0])
    out[f'{k}_teff'] = float(tt[i0] - tt[i90])
    out[f'{k}_rise_bar'] = float(pv.max() - out['P_valve_up_steady_bar'])

# flow remaining at half stroke for the 30 s valve
tt, pv, qv = res['ball15']
for frac in (0.25, 0.5, 0.6, 0.75, 0.9):
    out[f'ball15_flow_at_{int(frac*100)}pct'] = float(np.interp(15*frac, tt, qv))
out['ball15_teff_frac'] = out['ball15_teff'] / 15
out['ball30_teff_frac'] = out['ball30_teff'] / 30
for x in (0.75, 0.55, 0.5, 0.25, 0.1):
    out[f'cv_at_{int(x*100)}pct_open'] = float(cv_frac(x))

# ---------------- Figures ----------------
def fig_pressure():
    f, ax = fs.fig(7.2, 4.4)
    cols = {'ball5': fs.RED, 'ball15': fs.AMBER, 'ball30': '#7B5EA7', 'stage30': fs.PETROL}
    for k in ['ball5', 'ball15', 'ball30', 'stage30']:
        tt, pv, qv = res[k]
        below = np.where(pv < -0.9)[0]          # ~vapour pressure of diesel in barg
        n = below[0] if len(below) else len(tt)
        ax.plot(tt[:n], pv[:n], color=cols[k], lw=1.8, label=cases[k][1])
        if len(below):
            ax.plot([tt[n - 1]], [max(pv[n - 1], 0)], 'x', color=cols[k], ms=9, mew=2)
    ax.axhline(1.1 * P_design, color=fs.INK, ls='--', lw=1.2)
    ax.text(44.5, 1.1 * P_design + 0.8, '110 % of design pressure', ha='right', fontsize=9.5, color=fs.INK)
    ax.set_xlim(0, 45); ax.set_ylim(-1, max(res['ball5'][1].max(), 25) * 1.08)
    ax.set_xlabel('Time from start of valve closure (s)')
    ax.set_ylabel('Pressure just upstream\nof the valve (barg)')
    ax.text(9.0, 33.0, '× vapour pressure reached:\n   liquid column separates', fontsize=9, color=fs.INK)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=9)
    return f

def fig_flow():
    f, ax = fs.fig(7.2, 4.0)
    x = np.linspace(0, 100, 201)
    tt, pv, qv = res['ball15']
    ax.plot(tt / 15 * 100, qv * 100, color=fs.AMBER, label='Flow through the line (15 s ball valve)')
    ax.plot(x, cv_frac(1 - x / 100) * 100, color=fs.GREY, ls='--', lw=1.6, label='Valve capacity (Cv) left')
    ax.set_xlim(0, 100); ax.set_ylim(0, 105)
    ax.set_xlabel('Valve stroke completed (%)')
    ax.set_ylabel('Percent of initial value')
    ax.legend(loc='lower left', fontsize=9.5)
    return f

def save(fn, k):
    fs.save(fn(), f'src/figs/L15-att{k}.svg')
    import matplotlib.pyplot as plt
    fg = fn(); fg.tight_layout(); p = f'{SCR}/L15a{k}.png'
    fg.savefig(p, dpi=100, bbox_inches='tight'); plt.close(fg)
    Image.open(p).convert('RGB').quantize(14).save(f'src/figs/L15-att{k}.png')
    fg = fn(); fg.tight_layout(); fg.savefig(f'{SCR}/L15a{k}_check.png', dpi=110, bbox_inches='tight'); plt.close(fg)

save(fig_flow, 0)
save(fig_pressure, 1)
out['michaud_teff15_bar'] = 2 * rho * L * v0 / out['ball15_teff'] / 1e5
out['ball15_teff_over_T'] = out['ball15_teff'] / T_pipe
out['ball15_over_T'] = 15 / T_pipe
out['extra_vol_15s_m3'] = Q0 * 15
out['extra_vol_30s_m3'] = Q0 * 30
for k in res: out[f'{k}_min_valve_barg'] = float(res[k][1].min())
out['ball5_t_sep'] = float(res['ball5'][0][np.where(res['ball5'][1] < -0.9)[0][0]])
json.dump(out, open(f'{SCR}/calc.json', 'w'), indent=1)
for k, v in out.items():
    print(k, round(v, 4) if isinstance(v, float) else v)
