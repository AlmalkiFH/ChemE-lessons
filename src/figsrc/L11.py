import math, json, sys
sys.path.insert(0,'/home/claude/cheme-lessons/tools')
from iapws import IAPWS97
R=json.load(open('results.json')) if False else {}
# ---- basis
Pg=10.0; Patm=1.01325; P1=(Pg+Patm)*1e5  # Pa abs
sat=IAPWS97(P=P1/1e6,x=1); satl=IAPWS97(P=P1/1e6,x=0)
T1=sat.T; hg=sat.h; hf1=satl.h
a2l=IAPWS97(P=Patm/10,x=0); a2v=IAPWS97(P=Patm/10,x=1)
hf2=a2l.h; hfg2=a2v.h-a2l.h; vg2=a2v.v
k=1.3; Rw=8.314462/0.018015*1000/1000  # J/kgK
Rw=461.5
Psi=math.sqrt(k/(Rw*T1))*(2/(k+1))**((k+1)/(2*(k-1)))
crit=(2/(k+1))**(k/(k-1))
Cd=0.72; d=3.2e-3; A=math.pi/4*d**2
m=Cd*A*P1*Psi  # kg/s
mh=m*3600; t=8760; myr=mh*t/1000  # t/y
# Napier check
napier=1/70*0.45359/(6.4516e-4*6894.757)
# DOE table check 1/8in 150 psig
A8=math.pi/4*(0.125*0.0254)**2; P150=(150+14.696)*6894.757
T150=IAPWS97(P=P150/1e6,x=1).T
Psi150=math.sqrt(k/(Rw*T150))*(2/(k+1))**((k+1)/(2*(k-1)))
doe=0.72*A8*P150*Psi150*3600/0.45359
# flash
x=(hf1-hf2)/hfg2
cond102=400.0
flash102=x*cond102
vol102=flash102*vg2; vol101=mh*vg2
# steam cost
Tfw=105+273.15; hfw=IAPWS97(T=Tfw,P=P1/1e6).h
eta=0.85; GJ_per_MMBtu=1.055056
fuel_GJ_per_t=(hg-hfw)/eta/1000  # GJ per t  (kJ/kg /1000 = GJ/t)
MMBtu_per_t=fuel_GJ_per_t/GJ_per_MMBtu
SAR=3.75; water=6.0  # SAR/t illustrative
prices=[2.15,8.0]
cs={p: MMBtu_per_t*p*SAR for p in prices}   # SAR/t fuel part
L={p: myr*(cs[p]+water) for p in prices}     # SAR/y per failed-open trap
# rough number
rough_m=0.72*8e-6*1.1e6*1.45e-3*3600
rough_tpy=rough_m*8760/1000
rough_fuel_MMBtu=rough_tpy*2.75/1.055
# survey economics
S=40.0; lam=0.06; N=600
def cost(T,p): return S/T+lam*L[p]*T/2
Topt={p: math.sqrt(2*S/(lam*L[p])) for p in prices}
cases={}
for p in prices:
  for T in [1/12,0.25,0.5,1.0,3.0,Topt[p]]:
    cases[(p,round(T,4))]=cost(T,p)
# fleet totals
fleet={}
for p in prices:
  fleet[p]={'annual':N*cost(1.0,p),'3y':N*cost(3.0,p),'opt':N*cost(Topt[p],p),'Topt_months':Topt[p]*12,
            'open_at_opt':N*lam*Topt[p]/2,'open_3y':N*lam*3/2,'open_1y':N*lam/2}
out=dict(P1_bara=P1/1e5,T1_C=T1-273.15,hg=hg,hf1=hf1,hf2=hf2,hfg2=hfg2,vg2=vg2,Psi=Psi,crit=crit,napier=napier,
 A_m2=A,m_kgh=mh,m_tpy=myr,doe_check_lbh=doe,x=x,flash102=flash102,vol102=vol102,vol101=vol101,hfw=hfw,
 fuel_GJ_per_t=fuel_GJ_per_t,MMBtu_per_t=MMBtu_per_t,cs=cs,L=L,fuel_MMBtu_yr=myr*MMBtu_per_t,
 rough_m=rough_m,rough_tpy=rough_tpy,rough_fuel=rough_fuel_MMBtu,
 Topt=Topt,fleet=fleet,cases={f"{k[0]}|{k[1]}":v for k,v in cases.items()},
 Pback_return_bara=3.01325, ratio_return=3.01325e5/P1)
for p in prices:
  out[f'usd_{p}']=myr*MMBtu_per_t*p
json.dump(out,open('results.json','w'),indent=1,default=str)
print(json.dumps(out,indent=1,default=str))

# ---------- figures
import figstyle, matplotlib.pyplot as plt, numpy as np
from figstyle import PETROL, RED, AMBER, GREY, PETROL_L
# Fig 2: leak rate vs pressure for orifice sizes, with DOE table points
f,ax=figstyle.fig(7.2,4.0)
Pg_r=np.linspace(1,21,100)
cols=[PETROL_L,PETROL,AMBER,RED]
for dmm,c in zip([1.6,3.2,4.8,6.4],cols):
  Aa=math.pi/4*(dmm/1000)**2
  ys=[]
  for pg in Pg_r:
    pa=(pg+Patm)*1e5; Ts=IAPWS97(P=pa/1e6,x=1).T
    ps=math.sqrt(k/(Rw*Ts))*(2/(k+1))**((k+1)/(2*(k-1)))
    ys.append(Cd*Aa*pa*ps*3600)
  ax.plot(Pg_r,ys,color=c,label=f"{dmm:.1f} mm seat")
# DOE points (psig -> barg, lb/h -> kg/h)
doe_pts={1/16:[3.4,13.2,18.9,36.2],1/8:[13.7,52.8,75.8,145],3/16:[30.7,119,170,326],1/4:[54.7,211,303,579]}
ps=[15,100,150,300]
first=True
for dd,vals in doe_pts.items():
  ax.scatter([p*0.0689476 for p in ps],[v*0.45359 for v in vals],s=22,facecolor='white',edgecolor=GREY,zorder=5,label='DOE Tip Sheet 1 table' if first else None); first=False
ax.scatter([Pg],[mh],s=60,color=RED,zorder=6,marker='D')
ax.annotate(f"ST-101: {mh:.0f} kg/h",(Pg,mh),xytext=(10.4,mh+22),arrowprops=dict(arrowstyle="-",color=RED,lw=0.8),fontsize=10.5,color=RED)
ax.set_xlabel("Steam pressure upstream of the trap (barg)"); ax.set_ylabel("Live steam lost (kg/h)")
ax.set_xlim(0,22); ax.set_ylim(0,280); ax.legend(loc='upper left',fontsize=9.5)
figstyle.save(f,'L11-att1.svg'); 
# Fig 3: cost per trap vs survey interval
f,ax=figstyle.fig(7.2,4.0)
Ts=np.linspace(0.05,3.0,300)
for p,c in zip(prices,[PETROL,RED]):
  ax.plot(Ts*12,[cost(T,p) for T in Ts],color=c,label=f"Gas at ${p:.2f}/MMBtu")
  ax.scatter([Topt[p]*12],[cost(Topt[p],p)],color=c,zorder=5)
  ax.annotate(f"optimum ≈ {Topt[p]*12:.0f} months",(Topt[p]*12,cost(Topt[p],p)),xytext=(Topt[p]*12+(0.3 if p>3 else 2),cost(Topt[p],p)+(520 if p>3 else -110)),fontsize=10,color=c)
ax.set_xlabel("Months between surveys"); ax.set_ylabel("Survey + lost steam (SAR per trap per year)")
ax.set_xlim(0,36); ax.set_ylim(0,2500); ax.legend(loc='upper right')
figstyle.save(f,'L11-att2.svg')
# ---- economics table rows
rows=[]
for lab,T in [("Monthly",1/12),("Quarterly",0.25),("Every 6 months",0.5),("Annually",1.0),("Every 3 years",3.0)]:
  r=[lab]
  for p in prices:
    sv=S/T; ls=lam*L[p]*T/2; r+= [sv,ls,sv+ls,N*(sv+ls)/1000]
  rows.append(r)
for r in rows: print(" | ".join(f"{v:,.0f}" if isinstance(v,float) else v for v in r))
for p in prices: print(p,'opt',Topt[p]*12, cost(Topt[p],p), N*cost(Topt[p],p)/1000, 'S/T',S/Topt[p])
print('fuelSAR', {p: myr*MMBtu_per_t*p*SAR for p in prices}, 'waterSAR', myr*water)
print('Psi*A*P', A*P1*Psi*Cd)
