"""Lesson 25 calculation: economic pipe diameter. All numbers, tables and charts come from here."""
import numpy as np, json, figstyle
from scipy.optimize import minimize_scalar
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
PROPS = {  # Cranium, measured data
 "water_rho_35C": dict(value=994.06, units="kg/m3", T="35 C", P="1 atm", kind="data", ref="Al-Azzawi + Awwad + Al-Dujaili + Al-Noori (1990)"),
 "water_mu_35C":  dict(value=0.0007195, units="Pa s", T="35 C", P="1 atm", kind="data", ref="Korson + Drost-Hansen + Millero (1969)"),
 "glyc_rho_40C":  dict(value=1249.4, units="kg/m3", T="313.15 K", P="1 atm", kind="data", ref="Ge + Ma + Chu (2010)"),
 "glyc_mu_40C":   dict(value=0.2959, units="Pa s", T="313.15 K", P="1 atm", kind="data", ref="Ge + Ma + Chu (2010)"),
}
rho=PROPS["water_rho_35C"]["value"]; mu=PROPS["water_mu_35C"]["value"]
Q0=400/3600; L=2000.0; eps=0.045e-3
price=0.23; hours=8000; eta=0.75*0.95; a=0.15
k=110.0; n=1.2; pumpcap=4000.0
cE = lambda p=price,h=hours: p*h + a*pumpcap   # SAR per kW per year
sizes={8:0.2027,10:0.2545,12:0.3048,14:0.3366,16:0.3874,18:0.4382}
def fric(Re,D):
    if Re<2300: return 64/Re
    return 0.25/np.log10(eps/(3.7*D)+5.74/Re**0.9)**2
def line(D,Q=Q0,p=price,h=hours,rho=rho,mu=mu,nps=None,LL=L):
    v=Q/(np.pi*D**2/4); Re=rho*v*D/mu; f=fric(Re,D)
    dP=f*LL/D*rho*v**2/2; kW=Q*dP/eta/1000
    nps=nps if nps else D/0.0254
    cap=k*nps**n*LL
    return dict(v=v,Re=Re,f=f,dP=dP/1e5,kW=kW,energy=kW*h*p,pumpchg=a*pumpcap*kW,cap=cap,capyr=a*cap,
                power=kW*cE(p,h),total=a*cap+kW*cE(p,h))
def opt(**kw):
    o=minimize_scalar(lambda D: line(D,**kw)['total'],bounds=(0.02,1.5),method='bounded',options={'xatol':1e-5})
    return o.x, line(o.x,**kw)
out={}
print("cE base",cE(), "tripled",cE(0.69))
for p in [0.23,0.69]:
    tots={s:line(D,p=p,nps=s)['total'] for s,D in sizes.items()}; m=min(tots.values())
    out[p]={s:(t, 100*(t/m-1)) for s,t in tots.items()}
    print(p,{s:f"{t/1e3:.0f}k {pc:+.1f}%" for s,(t,pc) in out[p].items()})
print("Base table:")
for s,D in sizes.items():
    r=line(D,nps=s); print(f"{s}in v={r['v']:.2f} dP={r['dP']:.2f} bar kW={r['kW']:.1f} pipe/yr={r['capyr']/1e3:.0f}k power/yr={r['power']/1e3:.0f}k total={r['total']/1e3:.0f}k cap={r['cap']/1e6:.2f}M Re={r['Re']:.3g} f={r['f']:.4f}")
for p in [0.23,0.46,0.69]:
    D,r=opt(p=p); print(f"opt p={p}: D={D*1000:.0f} mm v={r['v']:.2f} power/pipe={r['power']/r['capyr']:.3f}")
# local exponent m of dP vs D
D1,D2=0.25,0.30; m_loc=-np.log(line(D2)['dP']/line(D1)['dP'])/np.log(D2/D1); print("m local",m_loc, "1/(m+n)",1/(m_loc+n))
print("triple ->",3**(1/(m_loc+n)),"double ->",2**(1/(m_loc+n)))
# 10 vs 12 mechanism
r10,r12=line(sizes[10],nps=10),line(sizes[12],nps=12)
print("12 vs 10: D",sizes[12]/sizes[10],"area",(sizes[12]/sizes[10])**2,"v",r12['v']/r10['v'],"dP",r12['dP']/r10['dP'],"cost/m",(12/10)**n)
# Quick estimates: flow, hours, density
for Qh in [40,400,4000]:
    D,r=opt(Q=Qh/3600); print(f"Q={Qh}: Dopt={D*1000:.0f} mm v={r['v']:.2f}")
for h in [8000,2000,1000]:
    D,r=opt(h=h); print(f"hours={h}: Dopt={D*1000:.0f} v={r['v']:.2f}")
for kf in [1,3]:
    kk=k; k=k*kf; D,r=opt(); print(f"pipe cost x{kf}: D={D*1000:.0f} v={r['v']:.2f}"); k=kk
D,r=opt(rho=10.0,mu=1.2e-5); print(f"light fluid rho=10: D={D*1000:.0f} v={r['v']:.2f}")
# glycerol
gr,gm=PROPS["glyc_rho_40C"]["value"],PROPS["glyc_mu_40C"]["value"]
D,r=opt(rho=gr,mu=gm); print(f"glycerol: D={D*1000:.0f} v={r['v']:.2f} Re={r['Re']:.0f} power/pipe={r['power']/r['capyr']:.3f}")
for s,Dd in sizes.items():
    rr=line(Dd,rho=gr,mu=gm,nps=s); print(f"  gly {s}in v={rr['v']:.2f} Re={rr['Re']:.0f} dP={rr['dP']:.1f} kW={rr['kW']:.0f} total={rr['total']/1e3:.0f}k")
# viscosity sweep (density 1000)
mus=np.logspace(np.log10(5e-4),np.log10(2.0),60); vopt=[]; reopt=[]
for x in mus:
    D,r=opt(rho=1000.0,mu=x); vopt.append(r['v']); reopt.append(r['Re'])
# Debottleneck scenario: 10in at 520 m3/h
Qn=520/3600
a10=line(sizes[10],Q=Qn,nps=10); b10=line(sizes[10],nps=10)
print(f"debottleneck 10in: v={a10['v']:.2f} dP={a10['dP']:.2f} kW={a10['kW']:.1f} vs {b10['kW']:.1f} extra energy SAR/y={(a10['kW']*hours*price):.0f} extra friction={a10['dP']-b10['dP']:.2f}")
for s in [12]:
    r=line(sizes[s],Q=Qn,nps=s); print(f" new 12in at 520: v={r['v']:.2f} dP={r['dP']:.2f} kW={r['kW']:.1f} cap={r['cap']/1e6:.2f}M energy/yr={r['kW']*hours*price/1e3:.0f}k")
# parallel 8in loop with 10in: split by equal dP
from scipy.optimize import brentq
def dpdiff(q1): return line(sizes[10],Q=q1,nps=10)['dP']-line(sizes[8],Q=Qn-q1,nps=8)['dP']
q1=brentq(dpdiff,0.01,Qn-0.001); lp=line(sizes[10],Q=q1,nps=10); l8=line(sizes[8],Q=Qn-q1,nps=8)
print(f" loop: 10in {q1*3600:.0f} m3/h, 8in {(Qn-q1)*3600:.0f}, dP={lp['dP']:.2f} kW={Qn*lp['dP']*1e5/eta/1000:.1f} cap8={l8['cap']/1e6:.2f}M")
rho_c=1200 # placeholder not used
# greenfield optimum at 520
D,r=opt(Q=Qn); print(f"greenfield 520 opt D={D*1000:.0f} v={r['v']:.2f}")
for s,Dd in sizes.items():
    rr=line(Dd,Q=Qn,nps=s); print(f"  520 {s}in total={rr['total']/1e3:.0f}k")
# Joukowsky surge for instant stop, c=1200 m/s illustrative effective wave speed in steel water line
c=1200
print("surge 2.18->", rho*c*b10['v']/1e5, " at 520 ->", rho*c*a10['v']/1e5)
json.dump(dict(vopt=list(map(float,vopt)),mus=list(map(float,mus))),open('sweep.json','w'))

# ---------------- FIGURES ----------------
figstyle.apply()
# Fig 1 mechanism: one size up (stacked for phones)
f,ax=plt.subplots(figsize=(5.4,5.6)); ax.set_axis_off(); ax.set_xlim(0,10); ax.set_ylim(0,11)
def pipe(y0,Dmm,label,v,dp,cost,col):
    h=Dmm/304.8*2.2
    ax.add_patch(Rectangle((0.3,y0-h/2),5.4,h,fc=figstyle.PETROL_L if col else "#DCE9EB",ec=figstyle.INK,lw=1.4))
    ax.add_patch(FancyArrowPatch((0.8,y0),(0.8+4.4*v/2.3,y0),arrowstyle='-|>',mutation_scale=20,color=figstyle.INK,lw=2.4))
    ax.text(0.3,y0+h/2+0.2,label,ha='left',va='bottom',fontsize=15,fontweight='bold')
    ax.text(6.1,y0+0.75,f"{v:.2f} m/s",ha='left',va='center',fontsize=14)
    ax.text(6.1,y0,f"{dp:.2f} bar friction",ha='left',va='center',fontsize=14)
    ax.text(6.1,y0-0.75,f"SAR {cost:,.0f}/m",ha='left',va='center',fontsize=14)
pipe(8.3,254.5,"10-inch",r10['v'],r10['dP'],k*10**n,False)
pipe(3.9,304.8,"12-inch",r12['v'],r12['dP'],k*12**n,True)
ax.text(5.0,0.9,"Same 400 m³/h over 2 km\ndiameter +20 %  ·  cost per metre +24 %  ·  friction −60 %",ha='center',va='center',fontsize=12.5,color=figstyle.RED)
figstyle.save(f,'L25-att0.svg')
# Fig 2 cost vs size, % above lowest, two prices
f,ax=figstyle.fig(6.0,4.0)
xs=list(sizes.keys())
for p,col,mk,lab in [(0.23,figstyle.PETROL,'o','Power at SAR 0.23/kWh'),(0.69,figstyle.RED,'s','Power at three times that price')]:
    ys=[out[p][s][1] for s in xs]; ax.plot(xs,ys,marker=mk,color=col,label=lab)
    i=int(np.argmin(ys)); ax.annotate('lowest',(xs[i],ys[i]),xytext=(xs[i],ys[i]+14),ha='center',color=col,arrowprops=dict(arrowstyle='->',color=col))
ax.set_xlabel('Nominal pipe size (inch)'); ax.set_ylabel('Yearly cost above the lowest (%)'); ax.set_xticks(xs); ax.set_ylim(-3,90); ax.legend(loc='upper center')
figstyle.save(f,'L25-att1.svg')
# Fig 3 economic velocity vs hours of use, carbon steel vs 3x pipe cost
f,ax=figstyle.fig(6.0,4.0)
hs=np.linspace(500,8760,40); res={}
for kf,col,lab in [(1,figstyle.PETROL,'Carbon steel (base cost)'),(3,figstyle.RED,'Pipe three times dearer (alloy)')]:
    kk=k; k=k*kf; vs=[opt(h=h)[1]['v'] for h in hs]; res[kf]=vs; k=kk
    ax.plot(hs,vs,color=col,label=lab)
ax.axvline(8000,color=figstyle.GREY,lw=1,ls='--'); ax.text(7900,0.45,'8,000 h/y\n(base case)',ha='right',fontsize=9.5,color=figstyle.GREY)
ax.set_xlabel('Hours of flow per year'); ax.set_ylabel('Economic velocity (m/s)'); ax.set_ylim(0,6); ax.set_xlim(0,8760); ax.legend(loc='upper right')
figstyle.save(f,'L25-att2.svg')
for kf in [1,3]:
    print('hours fig', kf, [(int(h),round(v,2)) for h,v in zip(hs,res[kf])][::8], 'at 1000h', round(float(np.interp(1000,hs,res[kf])),2))
