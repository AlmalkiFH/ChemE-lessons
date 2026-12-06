"""Lesson 10 - static charge when filling a tank with a low-conductivity liquid.
All numbers in the lesson come from this script."""
import json, math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

eps0 = 8.854e-12
er = 2.0                      # relative permittivity, hydrocarbons
out = {}

def tau(kappa_pS):            # relaxation time, s
    return er*eps0/(kappa_pS*1e-12)

# ---------------- case basis (illustrative) ----------------
D, H = 12.0, 12.0             # TK-201 diameter, shell height, m
A = math.pi*D**2/4
Qh = 150.0                    # m3/h
Q = Qh/3600
ID = 0.1541                   # DN150 Sch 40
Apipe = math.pi*ID**2/4
v = Q/Apipe
Lpipe = 20.0                  # filter outlet to tank inlet, m
Vpipe = Apipe*Lpipe
qf0 = 150e-6                  # C/m3 at filter outlet at 150 m3/h (illustrative)
kappa = 1.0                   # pS/m
Vlim = 25e3                   # V, surface-potential guide value
out.update(A=A, v=v, Vpipe=Vpipe, tau1=tau(1), tau3=tau(3), tau50=tau(50), tau10=tau(10))

def chain(Qh, Lpipe, kappa, extra_vol=0.0, qf_ref=qf0, Qref=150.0):
    Q = Qh/3600
    qf = qf_ref*(Qh/Qref)                 # assume filter charge density ~ velocity
    tres = (Apipe*Lpipe + extra_vol)/Q
    t = tau(kappa)
    qin = qf*math.exp(-tres/t)
    I = qin*Q
    Qt = I*t
    return dict(qf=qf, tres=tres, tau=t, qin=qin, I=I, Qt=Qt)

def slab(Qt, h):
    """1-D slab: liquid depth h, grounded floor and roof, charge Qt spread uniformly."""
    rho = Qt/(A*h)
    el, eg = er*eps0, eps0
    B = rho*h**2/(2*el)/((H-h) + h*eg/el)
    return B*(H-h)

# ---------------- axisymmetric Poisson (finite volume) ----------------
def fd_surface_potential(Qt, h, nr=60, nz=120):
    dr, dz = (D/2)/nr, H/nz
    rc = (np.arange(nr)+0.5)*dr
    zc = (np.arange(nz)+0.5)*dz
    eps = np.where(zc[None, :] < h, er*eps0, eps0)*np.ones((nr, 1))
    Vliq = A*h
    rho = Qt/Vliq
    src = np.where(zc[None, :] < h, rho, 0.0)*np.ones((nr, 1))
    # fraction of cell in liquid for the cell straddling the surface
    k = int(h//dz)
    frac = (h - k*dz)/dz
    if k < nz:
        src[:, k] = rho*frac
        eps[:, k] = frac*er*eps0 + (1-frac)*eps0
    N = nr*nz
    idx = lambda i, j: i*nz+j
    rows, cols, vals = [], [], []
    b = np.zeros(N)
    for i in range(nr):
        for j in range(nz):
            p = idx(i, j); diag = 0.0
            vol = rc[i]*dr*dz
            # radial faces
            for di in (-1, 1):
                ii = i+di
                rf = rc[i] + di*dr/2
                if ii < 0:
                    continue                       # symmetry axis
                if ii >= nr:                       # grounded wall at r = R
                    g = eps[i, j]*rf*dz/(dr/2); diag += g
                    continue
                ef = 2*eps[i, j]*eps[ii, j]/(eps[i, j]+eps[ii, j])
                g = ef*rf*dz/dr
                diag += g; rows.append(p); cols.append(idx(ii, j)); vals.append(-g)
            for dj in (-1, 1):
                jj = j+dj
                if jj < 0 or jj >= nz:             # grounded floor / roof
                    g = eps[i, j]*rc[i]*dr/(dz/2); diag += g
                    continue
                ef = 2*eps[i, j]*eps[i, jj]/(eps[i, j]+eps[i, jj])
                g = ef*rc[i]*dr/dz
                diag += g; rows.append(p); cols.append(idx(i, jj)); vals.append(-g)
            rows.append(p); cols.append(p); vals.append(diag)
            b[p] = src[i, j]*vol
    M = sp.csr_matrix((vals, (rows, cols)), shape=(N, N))
    V = spla.spsolve(M, b).reshape(nr, nz)
    # potential at the surface on the axis: interpolate at z = h
    j = min(int(h/dz - 0.5), nz-2)
    w = (h - zc[j])/dz
    return float(V[0, j]*(1-w) + V[0, j+1]*w), V

# sanity check of FD against slab in a very wide, shallow geometry is in the text by argument only
base = chain(Qh, Lpipe, kappa)
out['base'] = base
levels = np.linspace(0.5, 11.5, 23)
def profile(Qt):
    return np.array([fd_surface_potential(Qt, h)[0] for h in levels])

# rough number (Section 4): h = 4 m
out['rough'] = dict(Qt=base['Qt'], h=4.0, slab=slab(base['Qt'], 4.0),
                    simple=base['Qt']*4/(2*er*eps0*A))
prof_base = profile(base['Qt'])
slab_base = np.array([slab(base['Qt'], h) for h in levels])
ipk = int(np.argmax(prof_base))
out['fd_peak'] = dict(V=float(prof_base[ipk]), h=float(levels[ipk]))
out['fd_at4'] = fd_surface_potential(base['Qt'], 4.0)[0]
out['slab_peak'] = dict(V=float(slab_base.max()), h=float(levels[np.argmax(slab_base)]))
# geometry factor at 4 m
out['geom_factor4'] = out['fd_at4']/out['rough']['slab']

# max flow on existing piping for peak < 25 kV: peak scales linearly with Qt
def peak_for(c):
    return out['fd_peak']['V']*c['Qt']/base['Qt']
from scipy.optimize import brentq
Qmax = brentq(lambda q: peak_for(chain(q, Lpipe, kappa)) - Vlim, 10, 150)
out['Qmax_25kV'] = Qmax

# ---------------- options ----------------
opts = {}
opts['Base: 150 m3/h, 20 m pipe after filter'] = chain(150, Lpipe, kappa)
# O1 relaxation volume to give 30 s residence after filter
extra = 30*Q - Vpipe
opts['O1: relaxation volume, 30 s residence'] = chain(150, Lpipe, kappa, extra_vol=extra)
opts['O2: rate cut to 75 m3/h'] = chain(75, Lpipe, kappa)
opts['O3: SDA to 50 pS/m'] = chain(150, Lpipe, 50)
opts['O4: nitrogen blanket (no change to charge)'] = chain(150, Lpipe, kappa)
for k, c in opts.items():
    c['Vpeak'] = peak_for(c)
out['extra_vol'] = extra
out['extra_pipe_len'] = extra/Apipe
out['opts'] = opts

# profiles for figure
prof = {k: prof_base*c['Qt']/base['Qt'] for k, c in opts.items() if not k.startswith('O4')}

# ---------------- economics (illustrative prices) ----------------
thru = 300_000.0                     # m3/y received
hours = thru/Qh
i, n = 0.10, 15
crf = i*(1+i)**n/((1+i)**n-1)
capex_O1 = 40_000.0                  # USD installed, relaxation vessel + piping (illustrative)
sda_rate = 2.0                       # mg/L = g/m3 (illustrative)
sda_price = 25.0                     # USD/kg (illustrative)
n2_ratio = 1.1                       # Nm3 N2 per m3 liquid withdrawn incl. breathing (illustrative)
n2_price = 0.15                      # USD/Nm3 (illustrative)
n2_capex = 60_000.0                  # O2 analysers, regulators, PVRV changes (illustrative)
econ = {
  'O1': dict(capex=capex_O1, opex=2_000.0),
  'O2': dict(capex=0.0, opex=None),
  'O3': dict(capex=15_000.0, opex=thru*sda_rate/1000*sda_price + 3_000.0),
  'O4': dict(capex=n2_capex, opex=thru*n2_ratio*n2_price + 4_000.0),
}
for k, e in econ.items():
    if e['opex'] is not None:
        e['annual'] = e['capex']*crf + e['opex']
out['econ'] = econ
out['crf'] = crf
out['hours'] = hours
# O2: extra hours of line occupancy; breakeven value of an hour vs O1
extra_hours = thru/75 - thru/150
out['O2_extra_hours'] = extra_hours
out['O2_breakeven_per_h'] = econ['O1']['annual']/extra_hours

# ---------------- isolated conductor ----------------
MIE = 0.22e-3
for C in (10e-12, 20e-12, 50e-12):
    out[f'Vspark_{int(C*1e12)}pF'] = math.sqrt(2*MIE/C)
out['E_10pF_25kV'] = 0.5*10e-12*25e3**2

# ---------------- earthing ----------------
C_tank = 1e-9      # F, order of magnitude for a tank shell (illustrative)
R_earth = 1e6
out['tank_RC'] = C_tank*R_earth
out['tank_V_at_1MOhm'] = base['I']*R_earth

json.dump(out, open('results.json', 'w'), indent=1, default=float)
np.savez('profiles.npz', levels=levels, slab=slab_base, **{k[:2]: v for k, v in prof.items()})

if __name__ == '__main__':
    print(f"A={A:.1f} m2 v={v:.2f} m/s Vpipe={Vpipe:.3f} m3")
    print(f"tau 1/3/10/50 pS/m: {tau(1):.1f} {tau(3):.2f} {tau(10):.2f} {tau(50):.3f} s")
    for k, c in opts.items():
        print(f"{k:45s} qf={c['qf']*1e6:6.1f} tres={c['tres']:5.1f}s qin={c['qin']*1e6:6.2f} I={c['I']*1e6:5.3f}uA Qt={c['Qt']*1e6:6.2f}uC Vpk={c['Vpeak']/1e3:6.1f} kV")
    print('rough', {k: (v/1e3 if k in ('slab','simple') else v) for k, v in out['rough'].items()})
    print('fd at 4 m', out['fd_at4']/1e3, 'geom', out['geom_factor4'])
    print('fd peak', out['fd_peak'], 'slab peak', out['slab_peak'])
    print('Qmax for 25 kV', Qmax)
    print('extra vol', extra, 'pipe len', extra/Apipe)
    print('econ', econ, 'crf', crf, 'hours', hours, 'O2 extra h', extra_hours, 'breakeven', out['O2_breakeven_per_h'])
    print('Vspark', {k: v for k, v in out.items() if k.startswith('Vspark')}, 'E10pF25kV', out['E_10pF_25kV'])
    print('tank RC', out['tank_RC'], 'V', out['tank_V_at_1MOhm'])
    for h, a, b in zip(levels, slab_base, prof_base):
        print(f"h={h:4.1f} slab={a/1e3:6.1f} fd={b/1e3:6.1f}")

# ---- isolated 10 pF float at the peak surface potential of each option ----
float_E = {k: 0.5*10e-12*c['Vpeak']**2 for k, c in opts.items()}
out['float_E_10pF'] = float_E
json.dump(out, open('results.json', 'w'), indent=1, default=float)
if __name__ == '__main__':
    for k, e in float_E.items():
        print(f"10 pF float energy {k}: {e*1e3:.3f} mJ")
