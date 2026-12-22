import math, json
R=8314.46
# PROPS (Cranium)
PROPS={
 "N2_rho":(7.5057,"kg/m3","293.15 K","651 kPa","estimate","Peng-Robinson EOS"),
 "N2_c":(349.52,"m/s","293.15 K","651 kPa","estimate","Thermodynamic definition (PR)"),
 "M":(16.043,"kg/kmol","-","-","data","Daubert + Danner (1992)"),
 "cp_ig_309.7":(2252.57,"J/(kg K)","309.718 K","ideal gas","data","Esper et al. (1995)"),
 "cp_ig_331.4":(2310.72,"J/(kg K)","331.357 K","ideal gas","data","Esper et al. (1995)"),
 "mu_100psi":(1.189e-5,"Pa s","125 F","100 psi","data","Baron, Roof & Wells (1959)"),
 "mu_500psi":(1.233e-5,"Pa s","125 F","500 psi","data","Baron, Roof & Wells (1959)"),
 "rho":(7.3156,"kg/m3","323.15 K","1201 kPa","estimate","Peng-Robinson EOS"),
 "c":(461.31,"m/s","323.15 K","1201 kPa","estimate","Thermodynamic definition (PR)"),
}
M=16.043; T=323.15
cp=2252.57+(T-309.718)*(2310.72-2252.57)/(331.357-309.718)
cv=cp-R/M; g=cp/cv
Pset_g=10.0; Patm=1.013
P1=(Pset_g*1.10+Patm)*1e5   # relieving, 10% overpressure
rho_ig=P1*M/(R*T)
Z=rho_ig/7.3156*(P1/1201e3)  # rho estimate at 1201 kPa
Z=(1201e3*M/(R*T))/7.3156
rho=P1*M/(Z*R*T)
psig_abs=P1/6894.76  # psia ~174 ; treat Baron psi as psia
mu=1.189e-5+(psig_abs-100)/400*(1.233e-5-1.189e-5)
c=461.31
phi=(2/(g+1))**((g+1)/(2*(g-1)))
Kd=0.975; A_o=830.3e-6  # J orifice 1.287 in2
W=Kd*A_o*P1*math.sqrt(g*M/(Z*R*T))*phi   # kg/s
print(f"cp={cp:.1f} g={g:.4f} Z={Z:.4f} rho={rho:.3f} mu={mu:.3e} phi={phi:.4f}")
print(f"W={W:.3f} kg/s = {W*3600:.0f} kg/h")
def fric(Re,eps,D):
    # Colebrook iterate
    f=0.02
    for _ in range(50):
        f=(-2*math.log10(eps/D/3.7+2.51/(Re*math.sqrt(f))))**-2
    return f
eps=4.6e-5
def loss(D,L,K,Wflow=W):
    A=math.pi*D**2/4; v=Wflow/(rho*A); Re=rho*v*D/mu; f=fric(Re,eps,D)
    N=f*L/D+K; dp=N*rho*v**2/2
    return dict(v=v,Re=Re,f=f,N=N,dp=dp,pct=dp/(Pset_g*1e5)*100,Ma=v/c)
D3=0.0779; D4=0.1023
cases={
 "A: original 3-in, 1.2 m, sharp entrance":(D3,1.2,0.5),
 "B: revamp 3-in, 9 m, entrance + 2 elbows + tee run":(D3,9.0,0.5+2*0.3+0.2),
 "C: revamp 4-in, 9 m, same fittings + reducer":(D4,9.0,0.5+2*0.3+0.2),
}
res={}
for k,(D,L,K) in cases.items():
    r=loss(D,L,K); res[k]=r
    print(k, {a:round(b,4) for a,b in r.items()})
# simple rule check: dp/P ~ N*g/2*Ma^2 (using P1 abs)
for k,(D,L,K) in cases.items():
    r=res[k]; Ma_est=Kd*(A_o/(math.pi*D**2/4))*phi
    print(k,"Ma est",round(Ma_est,4),"Ma",round(r['Ma'],4),"dp/P1 rule %",round(r['N']*g/2*Ma_est**2*100,3),"dp/P1 actual %",round(r['dp']/P1*100,3))
# blowdown
bd=0.07
print("blowdown margin bar", bd*Pset_g)
# acoustic critical length
for t in (0.010,0.020,0.030):
    print("t_open",t,"Lcrit m",c*t/2)
# oversize: required flow 30% of rated -> loss at required
for k,(D,L,K) in cases.items():
    print(k,"loss at 30% flow %",round(loss(D,L,K,0.3*W)['pct'],3))
json.dump({"W":W,"g":g,"Z":Z,"rho":rho,"mu":mu,"phi":phi,"res":res},open("results.json","w"),indent=1)

# ---------------- engineering analysis (force balance screening) ----------------
import sys; sys.path.insert(0,'/home/claude/cheme-lessons/tools')
import figstyle as fs, matplotlib.pyplot as plt, numpy as np
t_open=0.015; Lcrit=c*t_open/2
Pset=Pset_g*1e5; bd_bar=0.07*Pset
D6=0.1541
A_H=506.5e-6
W_H=W*A_H/A_o
K9=0.5+2*0.3+0.2
opts=[
 ("Original: 3-in, 1.2 m (J valve)",D3,1.2,0.5,W),
 ("Revamp as built: 4-in, 9 m (J valve)",D4,9.0,K9,W),
 ("Same route in 3-in, 9 m (J valve)",D3,9.0,K9,W),
 ("Fix 1: 6-in, 9 m (J valve)",D6,9.0,K9,W),
 ("Fix 2: 4-in, 9 m, smaller H valve",D4,9.0,K9,W_H),
]
rows=[]
for name,D,L,K,Wf in opts:
    r=loss(D,L,K,Wf); dpw=rho*c*r['v']*min(1.0,L/Lcrit)   # Michaud-type reduction on short lines
    margin=bd_bar-r['dp']-dpw
    rows.append(dict(name=name,D=D,L=L,v=r['v'],fric_pct=r['dp']/Pset*100,wave_pct=dpw/Pset*100,
                     wave_full_pct=rho*c*r['v']/Pset*100,margin_bar=margin/1e5,ok=margin>0,f=r['f'],N=r['N']))
print(f"Lcrit={Lcrit:.2f} m (t_open {t_open*1000:.0f} ms); W_H={W_H*3600:.0f} kg/h")
for r in rows: print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()})
json.dump(dict(W=W,W_H=W_H,g=g,Z=Z,rho=rho,mu=mu,phi=phi,c=c,Lcrit=Lcrit,rows=rows),open("results.json","w"),indent=1)

def out(f,n):
    f.savefig(f'L24-att{n}.png',dpi=150,bbox_inches='tight'); fs.save(f,f'L24-att{n}.svg')
# Figure 2: pressure budget at the valve inlet
f,ax=fs.fig(7.2,4.3)
labels=["Original\n3-in, 1.2 m","Revamp\n4-in, 9 m","3-in, 9 m","Fix 1\n6-in, 9 m","Fix 2\n4-in, 9 m,\nH valve"]
fr=[r['fric_pct'] for r in rows]; wv=[r['wave_pct'] for r in rows]
x=np.arange(len(rows))
ax.bar(x,fr,0.55,color=fs.PETROL,label="Friction loss (Darcy-Weisbach)")
ax.bar(x,wv,0.55,bottom=fr,color=fs.AMBER,label="Opening pressure wave (reduced in proportion on lines shorter than critical)")
ax.axhline(7,color=fs.RED,lw=1.8,ls='--',label="Blowdown, 7 % of set: the valve recloses below this")
ax.axhline(3,color=fs.GREY,lw=1.4,ls=':',label="3 % rule (friction only)")
for i,r in enumerate(rows): ax.text(i,fr[i]+wv[i]+(-1.3 if 5<fr[i]+wv[i]<7 else 0.35),f"{fr[i]+wv[i]:.1f} %",ha='center',fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=9.5); ax.set_ylabel("Pressure lost at valve inlet, % of set")
ax.set_ylim(0,28); ax.legend(loc='upper left',fontsize=9.5)
out(f,2)
# Figure 3: critical line length vs opening time
f,ax=fs.fig(7.2,3.9)
t=np.linspace(5,50,100)
ax.plot(t,c*t/1000/2,color=fs.PETROL,label="Critical length, methane at 12 bar, 50 °C")
ax.axhline(9,color=fs.RED,lw=1.6,ls='-.'); ax.text(26,9.3,"revamp line, 9 m",ha='left',color=fs.RED,fontsize=10.5)
ax.axhline(1.2,color=fs.GREY,lw=1.4,ls=':'); ax.text(49,0.5,"original line, 1.2 m",ha='right',color=fs.GREY,fontsize=10.5)
ax.axvspan(7,24,color=fs.AMBER,alpha=0.15); ax.text(15.5,10.6,"opening times\nmeasured at\n250 psig",ha='center',fontsize=9.5,color=fs.MUTED)
ax.set_xlabel("Valve opening time, ms"); ax.set_ylabel("Critical inlet line length, m")
ax.set_ylim(0,14); ax.set_xlim(5,50); ax.legend(loc='upper left',fontsize=9.5)
out(f,1)

# challenge check (not published)
rhoN,cN=7.5057,349.52
print("challenge wave % of set", rhoN*cN*30/5e5*100, "Lcrit", cN*0.02/2)
print("pipe area 4in mm2", math.pi*D4**2/4*1e6, "ratio", A_o/(math.pi*D4**2/4))
print("wave/abs", g*0.0577*100, "fric/abs", 2.7645*g/2*0.0577**2*100, "t_open for 9m", 2*9/c*1000)

for tt in (0.007,0.010,0.015,0.030):
    Lc=c*tt/2; dpw=rho*c*45.831*min(1,1.2/Lc); print("orig t",tt,"margin bar",(bd_bar-5920.5-dpw)/1e5)
# challenge friction
rhoN,cN,muN=7.5057,349.52,1.76e-5
Re=rhoN*30*D3/muN; fN=fric(Re,eps,D3); NN=fN*6/D3+1.1; print("chal fric %",NN*rhoN*30**2/2/5e5*100)
