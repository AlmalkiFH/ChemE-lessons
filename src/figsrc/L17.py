"""Lesson 17 — Molecular-sieve dehydration breakthrough. All numbers, tables, charts."""
import sys, math, json
import numpy as np
sys.path.insert(0, '/home/claude/cheme-lessons/tools')
import figstyle as fs
import matplotlib.pyplot as plt
from PIL import Image
SCR = '/tmp/claude-0/-home-claude-cheme-lessons/1350e952-8ac7-572e-80a5-6348df292b90/scratchpad/L17'
FIG = '/home/claude/cheme-lessons/src/figs'

# ---------- PROPS (Cranium) ----------
# Water vapour pressure, measured data, Munday + Mullins + Edie (1980), J. Chem. Eng. Data 25(3) 191, doi 10.1021/je60086a006
PROPS = [
 dict(chem='Water', prop='Vapor Pressure, Liquid', T_K=301.58, value=3874.348944, units='Pa', kind='data', ref='Munday + Mullins + Edie (1980)'),
 dict(chem='Water', prop='Vapor Pressure, Liquid', T_K=312.24, value=7035.423048, units='Pa', kind='data', ref='Munday + Mullins + Edie (1980)'),
 dict(chem='Water', prop='Vapor Pressure, Liquid', T_K=322.11, value=11703.040272, units='Pa', kind='data', ref='Munday + Mullins + Edie (1980)'),
]
Tp = np.array([p['T_K'] for p in PROPS]); Pp = np.array([p['value'] for p in PROPS])
# interpolate ln p vs 1/T, quadratic through three points (within 28.4–49.0 °C, no extrapolation)
cf = np.polyfit(1/Tp, np.log(Pp), 2)
def psat(Tc):
    T = Tc + 273.15
    assert Tp.min()-0.01 <= T <= Tp.max()+0.01, T
    return math.exp(np.polyval(cf, 1/T))
P35, P45 = psat(35), psat(45)
ratio = P45/P35
P_bar = 60.0  # operating pressure, typical 60 bara (Herold & Mokhatab 2017)
y35 = P35/(P_bar*1e5)*1e6; y45 = P45/(P_bar*1e5)*1e6
print(f"psat 35C {P35:.0f} Pa, 45C {P45:.0f} Pa, ratio {ratio:.3f}")
print(f"ideal water content at 60 bar: 35C {y35:.0f} ppmv, 45C {y45:.0f} ppmv")
# temperature for doubling near 25-37 is outside data range -> use 30->40 within data
print(f"ratio 30->40 C {psat(40)/psat(30):.3f}; doubling interval from 30 C: ", end='')
for dT in np.arange(5,19,0.1):
    if 30+dT>48.9: break
    if psat(30+dT)/psat(30) >= 2: print(f"{dT:.1f} K"); break

# ---------- Published case (Moshfeghian & Malino 2016; Malino, PetroSkills) ----------
m_s = 24630.0        # kg 4A sieve per tower
D = 2.9              # m tower ID
mw_design = 163.0    # kg/h water, design
t_ads = 16.0         # h adsorption step
X_eq, X_res = 0.23, 0.04  # fresh equilibrium and residual loading
dX_fresh = X_eq - X_res
FL_1y, FL_eol = 0.67, 0.52   # life factors: test run after 12 months; end of life
mw_ptr, t_ptr_pub = 141.0, 20.9
# ---------- Illustrative assumptions ----------
rho_b = 700.0        # kg/m3 bulk density of 4A beads (illustrative, typical)
f_mtz = 0.05         # MTZ = 5 % of bed weight (Malino case)
A = math.pi*D**2/4
L = m_s/(rho_b*A); L_mtz = f_mtz*L
print(f"A {A:.3f} m2, bed L {L:.2f} m, L/D {L/D:.2f}, L_MTZ {L_mtz:.3f} m")

def vf(mw, dX): return mw/(rho_b*A*dX)            # FRONT SPEED (2), m/h
def tb(mw, dX): return (L - 0.5*L_mtz)/vf(mw, dX)  # BREAKTHROUGH TIME (3), h

cases = {}
for name, FL in [('fresh',1.0), ('one year',FL_1y), ('end of life',FL_eol)]:
    dX = FL*dX_fresh
    r = dict(FL=FL, dX=dX, vf35=vf(mw_design,dX), tb35=tb(mw_design,dX),
             vf45=vf(mw_design*ratio,dX), tb45=tb(mw_design*ratio,dX),
             mtz_transit45=L_mtz/vf(mw_design*ratio,dX), mtz_transit35=L_mtz/vf(mw_design,dX))
    cases[name] = r
    print(name, {k: round(v,3) for k,v in r.items()})
print(f"check vs published test run: eq gives {tb(mw_ptr, FL_1y*dX_fresh):.1f} h vs {t_ptr_pub} h")
print(f"check vs published EOL BTL 9.3 wt% at 163 kg/h: {0.093*m_s/163:.1f} h; eq {tb(163, FL_eol*dX_fresh):.1f} h")
# temperature margin at one year for 16 h
dX1 = FL_1y*dX_fresh
mw_max = (L-0.5*L_mtz)*rho_b*A*dX1/t_ads
rmax = mw_max/mw_design
for dT in np.arange(0,10,0.01):
    if psat(35+dT)/P35 >= rmax: dTmargin=dT; break
print(f"one-year bed: max water for 16 h {mw_max:.1f} kg/h (x{rmax:.3f}) -> margin {dTmargin:.1f} K")
# fresh bed margin
mw_maxf = (L-0.5*L_mtz)*rho_b*A*dX_fresh/t_ads
print(f"fresh bed max water for 16h {mw_maxf:.0f} kg/h x{mw_maxf/mw_design:.2f}")
# water removed per cycle at design
print(f"water per 16 h cycle at design {mw_design*16:.0f} kg; at 45C {mw_design*ratio*16:.0f}")
# fraction of bed loaded at hour 16 when design? and at hour 11 at 45C
# Quick: removal fraction for <1 ppmv from y35
print(f"removal for 1 ppmv: {(1-1/y35)*100:.3f} %")

# ---------- Figures ----------
def profile(z, zc, k): return 1/(1+np.exp(k*(z-zc)))   # fraction of working capacity used
k = 2*math.log(99)/L_mtz
def fig_profile():
    f, ax = fs.fig(7.2, 3.9)
    dX = dX1; v = vf(mw_design*ratio, dX)
    z = np.linspace(0, L, 600)
    times = [2, 5, 8, 11]
    cols = [fs.PETROL_L, fs.PETROL, fs.AMBER, fs.RED]
    for t, c in zip(times, cols):
        zc = v*t  # stoichiometric front position
        ax.plot(z, 100*(X_res + dX*profile(z, zc, k)), color=c, label=f'hour {t}')
    ax.axhline(100*X_res, color=fs.GREY, lw=1, ls=':')
    ax.text(0.1, 100*X_res+0.4, 'left behind by regeneration (4 wt%)', color=fs.MUTED, fontsize=9.5)
    ax.axvline(L, color=fs.INK, lw=1)
    ax.text(L-0.05, 100*(X_res+dX)+0.8, 'bed outlet', ha='right', fontsize=9.5, color=fs.INK)
    ax.set_xlabel('Distance down the bed from the inlet (m)'); ax.set_ylabel('Water on sieve (wt%)')
    ax.set_xlim(0, L+0.1); ax.set_ylim(0, 100*(X_res+dX)+3)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=4)
    ax.set_title('One-year-old tower, inlet at 45 °C: the front keeps its shape as it moves', fontsize=11.5, loc='left')
    return f
def fig_break():
    f, ax = fs.fig(7.2, 3.9)
    t = np.linspace(0, 32, 1600)
    spec = [('fresh, 35 °C', 1.0, 1.0, fs.PETROL_L, '-'), ('one year, 35 °C', FL_1y, 1.0, fs.PETROL, '-'),
            ('one year, 45 °C', FL_1y, ratio, fs.RED, '-'), ('end of life, 45 °C', FL_eol, ratio, fs.AMBER, '--')]
    for lab, FL, rr, c, ls in spec:
        dX = FL*dX_fresh; v = vf(mw_design*rr, dX); y0 = y35*rr
        tmid = L/v; tau = 1/(k*v)
        c_out = y0/(1+np.exp(-(t-tmid)/tau))
        c_out = np.maximum(c_out, 0.05)
        ax.semilogy(t, c_out, color=c, ls=ls, label=f'{lab}: {tb(mw_design*rr,dX):.0f} h')
    ax.axvline(16, color=fs.INK, lw=1); ax.text(16.3, 0.1, 'cycle switch\nat 16 h', fontsize=9.5, color=fs.INK)
    ax.axhline(1, color=fs.GREY, lw=1, ls=':'); ax.text(25.5, 1.25, '1 ppmv', fontsize=9.5, color=fs.MUTED)
    ax.set_ylim(0.03, 2e5); ax.set_xlim(0, 32)
    ax.set_xlabel('Hours on line'); ax.set_ylabel('Water leaving the bed (ppmv)')
    ax.legend(loc='upper left', ncol=2, fontsize=9.5, title='Breakthrough time (outlet reaches 1 % of inlet)', title_fontsize=9.5)
    return f
for kk, fn in [(1, fig_profile), (2, fig_break)]:
    fg = fn(); fs.save(fg, f'{FIG}/L17-att{kk}.svg')
    fg = fn(); fg.tight_layout(); p = f'{SCR}/L17a{kk}.png'; fg.savefig(p, dpi=100, bbox_inches='tight'); plt.close(fg)
    Image.open(p).convert('RGB').quantize(14).save(f'{FIG}/L17-att{kk}.png')
    fg = fn(); fg.tight_layout(); fg.savefig(f'{SCR}/L17a{kk}_check.png', dpi=110, bbox_inches='tight'); plt.close(fg)
json.dump(dict(cases=cases, P35=P35, P45=P45, ratio=ratio, L=L, L_mtz=L_mtz, A=A, dTmargin=dTmargin, mw_max=mw_max), open(f'{SCR}/results.json','w'), indent=1)
# ---------- In Practice decision ----------
cap1 = (L-0.5*L_mtz)*rho_b*A*dX1
print(f"one-year working capacity before breakthrough {cap1:.0f} kg")
t_min = 2*7.0   # 2+1 lineup: adsorption step = 2 x regeneration step; regen shortened to 7 h in published case
mw45 = mw_design*ratio
print(f"45C water {mw45:.0f} kg/h; for {t_min} h need <= {cap1/t_min:.0f} kg/h -> feed fraction {cap1/t_min/mw45:.2f}; with 10% time margin {cap1/(1.1*t_min)/mw45:.2f}")
print(f"16 h at 45C needs feed fraction {cap1/16/mw45:.2f}")
