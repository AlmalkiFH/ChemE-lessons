import numpy as np, json
from scipy.optimize import brentq
# ---- Basis (illustrative)
MW=20.0; R=8.314; T1=313.15; Z=0.98; k=1.27
P1=5.0; P2=12.5; PR=P2/P1
m_d=20.0          # kg/s design mass flow
eta_d=0.78
def head(eta, PR=PR, MW=MW):
    a=(k-1)/(k*eta); npn=1/a
    return Z*R/MW*T1*npn*(PR**a-1)  # kJ/kg
H_d=head(eta_d)
P_gas_d=m_d*H_d/eta_d   # kW
mech=0.985; drive=0.95  # mechanical, motor+VSD eff
def elec(Pgas): return Pgas/mech/drive
print(f"Hd={H_d:.1f} kJ/kg, gas power={P_gas_d:.0f} kW, shaft={P_gas_d/mech:.0f}, elec={elec(P_gas_d):.0f}")
# ---- map (illustrative), dimensionless at speed n: h = n^2 f(q/n)
qs0=0.70; hs0=1.10
f=lambda x: hs0-(hs0-1)/(1-qs0)**2*(x-qs0)**2
eta=lambda x: eta_d-0.4*(1-x)**2
surge_q=lambda h: qs0*np.sqrt(h/hs0)   # surge line (fan law)
margin=0.10
def speed_for(q,h):
    return brentq(lambda n: n*n*f(q/n)-h, q/1.0+1e-6 if False else 0.3, 1.3)
# fixed-head K-102
res={}
for q in [1.0,0.9,0.8,0.7,0.6,0.5,0.4]:
    for name,hreq in [("K101",0.1+0.9*q*q),("K102",1.0)]:
        qmin=(1+margin)*surge_q(hreq)
        qm=max(q,qmin)
        n=speed_for(qm,hreq)
        x=qm/n
        Pg=m_d*qm*H_d*hreq/eta(x)
        res[(name,q)]=dict(q=q,h=hreq,qm=qm,n=n,x=x,eta=eta(x),Pg=Pg,Pe=elec(Pg),rec=qm-q)
for key,v in res.items():
    print(key, {a:round(b,4) for a,b in v.items()})
k1=res[("K101",0.5)]; k2=res[("K102",0.5)]
print("K101 power fraction at 50%:",k1['Pe']/elec(P_gas_d)," K102:",k2['Pe']/elec(P_gas_d))
# rough numbers
qs_at_d=surge_q(1.0); print("surge flow at design head",qs_at_d,"control",1.1*qs_at_d)
# fixed speed K-102 at control line (n=1): head on curve
x=1.1*qs_at_d; print("fixed speed head at control line",f(x))
Pg_fixed=m_d*x*H_d*f(x)/eta(x); print("fixed-speed elec",elec(Pg_fixed))
# recycle penalty for K102 at 50%: compare with power to compress only 0.5 at h=1 at design efficiency
P_need=elec(m_d*0.5*H_d/eta_d)
pen=k2['Pe']-P_need
print("K102 elec",k2['Pe'],"need-only",P_need,"penalty",pen)
hours=8400
for tar in (0.20,0.23):
    print("penalty cost SAR/y",tar, pen*hours*tar)
# option B: margin 5%
qmB=1.05*surge_q(1.0); nB=speed_for(qmB,1.0); PB=elec(m_d*qmB*H_d/eta(qmB/nB))
print("margin5 elec",PB,"saving kW",k2['Pe']-PB)
# option C: restage so that new map scaled: surge flow at design head moves to 0.40 of old design flow, new design point at q=0.55, eta 0.78 at q=0.5
# assume new wheel: peak efficiency at 0.55, eta at 0.5 = 0.77 ; no recycle at 0.5
PC=elec(m_d*0.5*H_d/0.77)
print("restaged elec",PC,"saving",k2['Pe']-PC)
# Economics
cap={'A':0,'B':0.6e6,'C':7.0e6}
P={'A':k2['Pe'],'B':PB,'C':PC}
def npv(save_kw,capex,years=10,r=0.10):
    v=-capex
    for y in range(1,years+1):
        tar=0.20 if y==0 else 0.23   # from 2027 onwards all years at 0.23
        v+=save_kw*hours*tar/(1+r)**y
    return v
econ={}
for o in 'ABC':
    s=k2['Pe']-P[o]
    ann23=P[o]*hours*0.23; ann20=P[o]*hours*0.20
    sav=s*hours*0.23
    econ[o]=dict(Pe=P[o],ann20=ann20,ann23=ann23,save_kw=s,save23=sav,capex=cap[o],payback=(cap[o]/sav if sav>0 else None),npv=npv(s,cap[o]))
    print(o,{a:(round(b,3) if b is not None else None) for a,b in econ[o].items()})
# lighter gas MW 17
H17=head(eta_d,MW=17.0); print("head MW17",H17,H17/H_d)
# where for scenario: speed needed at design flow
n17=speed_for(1.0,H17/H_d); print("speed for MW17 at design flow",n17)
# surge flow (vol) at new head
print("surge q at h", surge_q(H17/H_d), 1.1*surge_q(H17/H_d))
json.dump({'Hd':H_d,'Pgas':P_gas_d,'Pe_d':elec(P_gas_d),'k1':k1,'k2':k2,'econ':econ},open('results.json','w'),indent=1,default=float)

# fixed speed K-102 (n=1): min flow = 1.1*0.70, excess head throttled
def fixed(q):
    x=max(q,1.1*qs0); return elec(m_d*x*H_d*f(x)/eta(x))
print("fixed speed at 0.5:",fixed(0.5), fixed(0.5)/elec(P_gas_d))
# ---------------- charts
import sys; sys.path.insert(0,'/home/claude/cheme-lessons/tools')
import figstyle, matplotlib.pyplot as plt
from figstyle import PETROL, RED, AMBER, GREY, PETROL_L
qq=np.linspace(0.2,1.25,300)
f1,ax=figstyle.fig(7.2,4.6)
for n in [0.5,0.6,0.7,0.8,0.9,1.0]:
    xs=np.linspace(qs0,1.25,100); ax.plot(n*xs,n*n*f(xs),color='#B9C4C6',lw=1.1)
    ax.text(n*1.25+0.01,n*n*f(1.25),f"{int(n*100)} %",fontsize=9,color=GREY,va='center')
qsl=np.linspace(0.25,0.80,100)
ax.plot(qsl,hs0*(qsl/qs0)**2,color=RED,lw=2.2,label='Surge line')
ax.plot(1.1*qsl,hs0*(qsl/qs0)**2,color=RED,lw=1.4,ls='--',label='Control line (10 % flow margin)')
ax.plot(qq,0.1+0.9*qq**2,color=PETROL,lw=2.2,label='K-101 system (pipeline, friction)')
ax.plot(qq,np.ones_like(qq),color=AMBER,lw=2.2,label='K-102 system (fixed-pressure header)')
ax.plot([0.5],[0.325],'o',color=PETROL,ms=8); ax.annotate('K-101 at 50 %',(0.5,0.325),(0.52,0.06),fontsize=9.5,color=PETROL)
ax.plot([0.5],[1.0],'o',mfc='white',mec=AMBER,ms=8,mew=2); ax.annotate('K-102 demand 50 %\n(left of surge)',(0.5,1.0),(0.28,1.12),fontsize=9.5,color=AMBER)
ax.plot([0.734],[1.0],'o',color=AMBER,ms=8); ax.annotate('K-102 runs here\n(73 %, recycling)',(0.734,1.0),(0.80,1.12),fontsize=9.5,color=AMBER)
ax.set_xlim(0.2,1.4); ax.set_ylim(0,1.3)
ax.set_xlabel('Inlet volume flow, fraction of design'); ax.set_ylabel('Polytropic head, fraction of design')
ax.legend(loc='lower right',fontsize=9)
f1.savefig('L12-att1.png',dpi=110,bbox_inches='tight'); figstyle.save(f1,'L12-att1.svg')
# power chart
qd=np.linspace(0.3,1.0,71)
def pw(name,q):
    h=0.1+0.9*q*q if name=='K101' else 1.0
    qm=max(q,1.1*surge_q(h)); n=speed_for(qm,h); return elec(m_d*qm*H_d*h/eta(qm/n))
P0=elec(P_gas_d)/1000
f2,ax=figstyle.fig(7.2,4.2)
ax.plot(qd*100,[fixed(q)/1000 for q in qd],color=GREY,lw=1.6,ls='--',label='K-102 at fixed speed')
ax.plot(qd*100,[pw('K102',q)/1000 for q in qd],color=AMBER,label='K-102, variable speed (fixed head)')
ax.plot(qd*100,[pw('K101',q)/1000 for q in qd],color=PETROL,label='K-101, variable speed (pipeline)')
ax.plot(qd*100,[elec(m_d*q*H_d/eta_d)/1000 for q in qd],color=PETROL_L,lw=1.3,ls=':',label='Gas demanded, compressed at design efficiency')
ax.axvline(73.4,color=RED,lw=1,ls=':'); ax.text(74.5,0.12,'K-102 control line',rotation=90,fontsize=9,color=RED,ha='left')
ax.set_xlabel('Gas demanded by the process, % of design flow'); ax.set_ylabel('Electrical power, MW')
ax.set_ylim(0,4.8); ax.legend(loc='upper left',fontsize=9,ncol=2)
f2.savefig('L12-att2.png',dpi=110,bbox_inches='tight'); figstyle.save(f2,'L12-att2.svg')

from scipy.optimize import brentq as B
qx=B(lambda q:(0.1+0.9*q*q)-hs0*(q/1.1/qs0)**2,0.1,0.6); print("K101 meets control line at",qx)
