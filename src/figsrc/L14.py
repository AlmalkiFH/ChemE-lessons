"""Lesson 14 — Distillation tray flooding: all numbers and the chart."""
import sys, json, math
sys.path.insert(0, '/home/claude/cheme-lessons/tools')
import figstyle as fs
import numpy as np
from PIL import Image
out = {}
# ---- C-201 basis (illustrative) ----
D = 2.0; S = 0.60
rhoL, rhoV, sigma = 520.0, 10.0, 10.0      # kg/m3, kg/m3, mN/m (light hydrocarbon, ~5 bar; illustrative)
C_sb = 0.29 * 0.3048                        # illustrative Fair-chart reading, 24-in spacing, flow parameter ~0.1 (course example reads 0.36 ft/s at lighter load)
At = math.pi * D**2 / 4
Ad_frac = 0.12
An = At * (1 - Ad_frac)
uf = C_sb * math.sqrt((rhoL - rhoV) / rhoV) * (sigma / 20) ** 0.2
out.update(C_sb=C_sb, At=At, An=An, uf=uf, sqrt_term=math.sqrt((rhoL - rhoV) / rhoV), sig_corr=(sigma / 20) ** 0.2)
f_design = 0.82
u_op = f_design * uf
out['u_op'] = u_op
out['V_kg_s'] = u_op * An * rhoV
out['V_m3_s'] = u_op * An
f_new = f_design * 1.20
out['f_after_20pct'] = f_new
out['boilup_to_flood_pct'] = (1 / f_design - 1) * 100
# atmospheric comparison (illustrative): rhoL 700, rhoV 3, sigma 20
uf_atm = C_sb * math.sqrt((700 - 3) / 3)  # sigma 20 -> correction 1
out['uf_atm'] = uf_atm
out['G_atm'] = uf_atm * 3          # kg/m2 s at flood
out['G_c201'] = uf * rhoV
# ---- Downcomer backup (clear liquid, m) ----
hw, how, hdry, hda = 0.050, 0.035, 0.045, 0.025
beta = 0.6
def backup(vf=1.0, lf=1.0):
    h_ow = how * lf ** (2 / 3)
    h_t = hdry * vf ** 2 + beta * (hw + h_ow)
    h_a = hda * lf ** 2
    return hw + h_ow + h_t + h_a, h_t
lim = 0.5 * (S + hw)
b0, t0 = backup(); b1, t1 = backup(1.2, 1.2)
out.update(dc_limit=lim, dc_design=b0, dc_design_frac=b0 / lim, ht_design=t0,
           dc_plus20=b1, dc_plus20_frac=b1 / lim, ht_plus20=t1,
           ht_design_mbar=t0 * rhoL * 9.81 / 100, ht_plus20_mbar=t1 * rhoL * 9.81 / 100)
# Whole-column dP for 30 trays
out['col_dP_design_bar'] = 30 * t0 * rhoL * 9.81 / 1e5
out['col_dP_plus20_bar'] = 30 * t1 * rhoL * 9.81 / 1e5
# Pressure lever for challenge-free comment: none (answer withheld)
# Real cases (Pless et al. 2020; Kister & Olsson 2019)
out['pless_bottom_ratio'] = 350 / 180
out['kister_per_tray'] = (1600 / 1000 * 9.81 * 1000 / 100 / 16)  # not used
# ---- Figure 2: operating envelope (illustrative shapes, not a correlation) ----
def envelope():
    f, ax = fs.fig(7.2, 4.6)
    L = np.linspace(5, 110, 300)
    jet = 100 * (1 - 0.0035 * L)
    ent = 0.85 * jet
    weep = 28 + 0.12 * L
    ax.plot(L, jet, color=fs.RED, label='Jet flood')
    ax.plot(L, ent, color=fs.AMBER, ls='--', label='Heavy entrainment (about 85 % of flood)')
    ax.plot(L, weep, color='#7B5EA7', label='Weeping')
    ax.axvline(90, color=fs.PETROL, label='Downcomer flood')
    ax.axvline(12, color=fs.GREY, ls=':', label='Too little liquid on the weir')
    m = (L > 12) & (L < 90)
    ax.fill_between(L[m], weep[m], ent[m], color=fs.PETROL, alpha=0.10, label='Stable operation')
    x0, y0 = 40, 0.82 * 100 * (1 - 0.0035 * 40)
    x1 = 46; y1 = 0.98 * 100 * (1 - 0.0035 * 46)
    ax.plot([x0], [y0], 'o', color=fs.INK, ms=6)
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='->', color=fs.INK, lw=1.6))
    ax.text(x0 + 2, y0 - 9, 'normal point', fontsize=9.5, color=fs.INK)
    ax.text(x1 + 2, y1 + 4, '+20 % boil-up', fontsize=9.5, color=fs.INK)
    ax.set_xlim(0, 110); ax.set_ylim(0, 115)
    ax.set_xlabel('Liquid load (m³/h per metre of outlet weir)')
    ax.set_ylabel('Vapour load (% of jet-flood\ncapacity at low liquid load)')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=9)
    return f
fs.save(envelope(), 'src/figs/L14-att1.svg')
import matplotlib.pyplot as plt
fs.apply(); fg = envelope(); fg.tight_layout(); fg.savefig('/tmp/claude-0/-home-claude-cheme-lessons/6462cfd8-c6ac-5fcc-bc2f-0469fd1ce066/scratchpad/w/a1.png', dpi=100, bbox_inches='tight'); plt.close(fg)
Image.open('/tmp/claude-0/-home-claude-cheme-lessons/6462cfd8-c6ac-5fcc-bc2f-0469fd1ce066/scratchpad/w/a1.png').convert('RGB').quantize(14).save('src/figs/L14-att1.png')
json.dump(out, open('/tmp/claude-0/-home-claude-cheme-lessons/6462cfd8-c6ac-5fcc-bc2f-0469fd1ce066/scratchpad/w/calc.json', 'w'), indent=1)
for k, v in out.items(): print(k, round(v, 4) if isinstance(v, float) else v)
