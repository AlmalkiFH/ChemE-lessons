"""Lesson 16 — Excess air in fired heaters: all numbers and charts.
Basis is ILLUSTRATIVE (a generic natural-draft, gas-fired process heater), not any real plant.
Fuel taken as pure methane; dry air 20.9 % O2 / 79.1 % N2 (argon lumped with N2); humidity ignored.
cp polynomials: Felder & Rousseau Table B.2 (kJ/mol.degC, T in degC, valid 0-1500 degC)."""
import sys, json, os
sys.path.insert(0, '/home/claude/cheme-lessons/tools')
import figstyle as fs
import numpy as np
from PIL import Image

SCR = os.environ.get('SCR', '/tmp')
os.makedirs(SCR, exist_ok=True)
out = {}
YO2_AIR = 0.209
CP = {'N2': (29.00e-3, 0.2199e-5, 0.5723e-8, -2.871e-12),
      'O2': (29.10e-3, 1.158e-5, -0.6076e-8, 1.311e-12),
      'CO2': (36.11e-3, 4.233e-5, -2.887e-8, 7.464e-12),
      'H2O': (33.46e-3, 0.6880e-5, 0.7604e-8, -3.593e-12)}
LHV = 802.3          # kJ/mol CH4 (lower heating value)

def dH(sp, T1, T2):  # kJ/mol sensible enthalpy change T1->T2 (degC)
    a, b, c, d = CP[sp]
    F = lambda T: a*T + b*T**2/2 + c*T**3/3 + d*T**4/4
    return F(T2) - F(T1)

def flue(ea):        # mol per mol CH4 at fractional excess air ea
    o2_st = 2.0
    air = o2_st / YO2_AIR * (1 + ea)
    n = {'CO2': 1.0, 'H2O': 2.0, 'O2': o2_st * ea, 'N2': air * (1 - YO2_AIR)}
    return n, air

def o2_dry(ea):
    n, _ = flue(ea); return n['O2'] / (sum(n.values()) - n['H2O'])

def o2_wet(ea):
    n, _ = flue(ea); return n['O2'] / sum(n.values())

def ea_from_o2dry(y):
    lo, hi = 0.0, 5.0
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if o2_dry(m) < y else (lo, m)
    return m

def eff(ea, T_stack, T_air):  # fraction of LHV absorbed (stack loss only)
    n, _ = flue(ea)
    loss = sum(v * dH(k, T_air, T_stack) for k, v in n.items())
    return 1 - loss / LHV

# ---- Eq (1): K factor for methane  EA = K * y/(20.9 - y)  (y in %)
air_st = 2 / YO2_AIR
dry_st = 1 + air_st * (1 - YO2_AIR)
K = dry_st / air_st
out['air_stoich_mol'] = air_st
out['air_stoich_kg_per_kg'] = air_st * 28.96 / 16.04
out['K_methane'] = K
# fuel oil CH1.8 check
o2n = 1 + 1.8 / 4; airo = o2n / YO2_AIR; dryo = 1 + airo * (1 - YO2_AIR)
out['K_oil_CH1.8'] = dryo / airo
for y in (2, 3, 3.5, 4, 5, 6, 8):
    ea = ea_from_o2dry(y / 100)
    out[f'EA_at_{y}pct'] = ea * 100
    out[f'EA_simple_at_{y}pct'] = K * y / (20.9 - y) * 100
    out[f'O2wet_at_{y}pct_dry'] = o2_wet(ea) * 100
# DOE table cross-check (methane, EA 15 % -> dry O2)
out['O2dry_at_EA15'] = o2_dry(0.15) * 100
out['O2dry_at_EA10'] = o2_dry(0.10) * 100

# ---- Efficiency vs O2 (stack loss only, LHV basis)
T_air = 35.0
for Ts in (300, 400):
    for y in (2, 3, 4, 6, 8):
        out[f'eff_{Ts}C_{y}pct'] = eff(ea_from_o2dry(y / 100), Ts, T_air) * 100
# sense of scale: fuel change per 1 % O2 around 3-6 % at 400 C
e3 = eff(ea_from_o2dry(0.03), 400, T_air); e6 = eff(ea_from_o2dry(0.06), 400, T_air)
out['fuel_pct_per_pctO2_400C'] = (e3 / e6 - 1) * 100 / 3

# ---- Air leak (tramp air) balance, Eq (3)
def leak(y_arch, y_stack):  # mol air leaked per mol flue gas leaving the firebox (dry)
    return (y_stack - y_arch) / (20.9 - y_stack)
def arch_from_stack(y_stack, a):
    return y_stack * (1 + a) - 20.9 * a

# ---- Worked case (ILLUSTRATIVE)
Q_abs = 30.0e3       # kW absorbed duty
Ts_case = 400.0      # degC stack, held constant (conservative: real stack T falls a little when EA falls)
yA_arch, yA_stack = 3.5, 6.0     # before: arch and stack dry O2
yB_arch, yB_stack = 3.0, 3.6     # after sealing leaks and trimming registers
price = 3.0          # USD/MMBtu ILLUSTRATIVE fuel-gas value
hours = 8400.0
case = {}
for lab, ya, ys in (('A', yA_arch, yA_stack), ('B', yB_arch, yB_stack)):
    ea_b = ea_from_o2dry(ya / 100)               # excess air through the burners
    ea_s = ea_from_o2dry(ys / 100)               # total air leaving the stack
    e = eff(ea_s, Ts_case, T_air)
    fuel_kW = Q_abs / e
    case[lab] = dict(arch=ya, stack=ys, ea_burner=ea_b * 100, ea_total=ea_s * 100,
                     tramp_pct_of_air=(ea_s - ea_b) / (1 + ea_s) * 100,
                     leak_ratio=leak(ya, ys) * 100, eff=e * 100, fuel_MW=fuel_kW / 1e3)
dF = case['A']['fuel_MW'] - case['B']['fuel_MW']
GJ = dF * 1e3 * hours * 3.6e-3
out['case'] = case
out['case_dfuel_MW'] = dF
out['case_dfuel_pct'] = dF / case['A']['fuel_MW'] * 100
out['case_GJ_yr'] = GJ
out['case_MMBtu_yr'] = GJ / 1.055056
out['case_USD_yr'] = GJ / 1.055056 * price
out['CO2_kg_per_GJ'] = 44.01 / (LHV / 1000)        # kg CO2 per GJ LHV, methane
out['case_tCO2_yr'] = GJ * out['CO2_kg_per_GJ'] / 1000
# what the stack analyzer alone implies in case A
out['caseA_stack_only_EA'] = case['A']['ea_total']
# Trap: trim registers until the stack reads 3.5 % with the same leak ratio as case A
out['trap_arch_O2'] = arch_from_stack(3.5, leak(yA_arch, yA_stack))
out['trap_burner_EA'] = ea_from_o2dry(max(out['trap_arch_O2'], 0) / 100) * 100
# Hot humid afternoon: O2 per m3 of air, 20 C / 0.7 kPa vapour vs 45 C / 4.8 kPa vapour (ILLUSTRATIVE)
P = 101.325
r = ((P - 4.8) / (45 + 273.15)) / ((P - 0.7) / (20 + 273.15))
out['O2_per_m3_ratio'] = r
out['afternoon_EA_same_volume'] = (1.15 * r - 1) * 100
out['afternoon_O2_same_volume'] = o2_dry(1.15 * r - 1) * 100
# Draft: 0.05-0.15 inH2O in Pa and mm H2O
for v in (0.05, 0.15): out[f'draft_{v}_inH2O_Pa'] = v * 249.09; out[f'draft_{v}_inH2O_mm'] = v * 25.4
# Challenge numbers
out['chal_leak'] = leak(1.5, 4.5) * 100

# ---- Figures
def fig_eff():
    f, ax = fs.fig(7.2, 4.0)
    y = np.linspace(0.5, 9, 120)
    for Ts, c in ((300, fs.PETROL_L), (400, fs.PETROL)):
        ax.plot(y, [eff(ea_from_o2dry(v / 100), Ts, T_air) * 100 for v in y], color=c, label=f'Stack {Ts} °C')
    ax.axvspan(0.5, 1.5, color=fs.RED, alpha=0.10, lw=0)
    ax.text(1.0, 76.3, 'CO and\nunburnt\nfuel risk\n(curve omits\nthis loss)', ha='center', fontsize=9, color=fs.RED)
    ax.axvspan(2, 3, color=fs.PETROL, alpha=0.08, lw=0)
    ax.text(2.5, 76.3, 'usual gas\ntarget', ha='center', fontsize=9, color=fs.PETROL)
    ax.set_xlabel('Flue-gas oxygen, % dry')
    ax.set_ylabel('Fuel efficiency, % of LHV')
    ax.set_xlim(0.5, 9); ax.set_ylim(75, 93)
    ax.legend(loc='upper right')
    return f

def fig_leak():
    f, ax = fs.fig(7.2, 4.0)
    a = np.linspace(0, 0.30, 100)
    for ys, c in ((3, fs.PETROL_L), (4, fs.PETROL), (5, fs.AMBER)):
        arch = arch_from_stack(ys, a)
        m = arch > 0
        ax.plot(a[m] * 100, arch[m], color=c, label=f'Stack reads {ys} %')
    ax.axhspan(0, 1.5, color=fs.RED, alpha=0.10, lw=0)
    ax.text(29, 0.6, 'burners near fuel-rich', ha='right', fontsize=9, color=fs.RED)
    ax.set_xlabel('Air leaking in above the burners, % of firebox flue gas')
    ax.set_ylabel('Oxygen leaving the burners, % dry')
    ax.set_xlim(0, 30); ax.set_ylim(0, 5.2)
    ax.legend(loc='upper right')
    return f

def save(fn, k):
    fs.save(fn(), f'/home/claude/cheme-lessons/src/figs/L16-att{k}.svg')
    import matplotlib.pyplot as plt
    fg = fn(); fg.tight_layout(); p = f'{SCR}/L16a{k}.png'
    fg.savefig(p, dpi=100, bbox_inches='tight'); plt.close(fg)
    Image.open(p).convert('RGB').quantize(14).save(f'/home/claude/cheme-lessons/src/figs/L16-att{k}.png')
    fg = fn(); fg.tight_layout(); fg.savefig(f'{SCR}/L16a{k}_check.png', dpi=110, bbox_inches='tight'); plt.close(fg)

save(fig_eff, 1)
save(fig_leak, 2)
json.dump(out, open(f'{SCR}/calc16.json', 'w'), indent=1)
for k, v in out.items():
    if k == 'case':
        for l, d in v.items(): print(l, {kk: round(vv, 2) for kk, vv in d.items()})
    else:
        print(k, round(v, 3))
