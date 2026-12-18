import sys, numpy as np
from scipy.optimize import brentq
sys.path.insert(0,'/home/claude/cheme-lessons/tools'); import figstyle as fs
g=9.81
# Cranium: value, unit, condition, kind, reference
PROPS={
'Pc':(3.797e6,'Pa','','data','Ambrose (1980)'),
'P353':(None,'Pa','353.14 K, interpolated','data','Holldorff + Knapp (1988)'),
'rhoL':(499.7,'kg/m3','353.14 K sat','data','Warowny (1996)'),
'rhoV':(25.15,'kg/m3','353.14 K sat','data','Warowny (1996)'),
'hfg':(290954.,'J/kg','353.14 K','estimate','DIPPR Equation 106'),
'sig':(0.0059299,'N/m','353.14 K','estimate','Somayajulu'),
'kv':(None,'W/mK','interp 100-125 C','data','Smith + Durbin + Kobayashi (1960)'),
'muv':(None,'Pa s','100-120 C','data','Titani (1930)'),
'water P':(None,'Pa','383-433 K','data','Yan + Wang + Chen + Han (2001)'),
'water hfg':(None,'J/kg','130 C','data','Osborne + Stimson + Ginnings (1939)')}
T=353.14; rl,rv,hfg,sg=499.7,25.15,290954.,.0059299
lnP=lambda t,A:np.exp(np.interp(1/t,[1/x[0] for x in A][::-1],[np.log(x[1]) for x in A][::-1]))
B=[(347.25,888460),(352.9,1006950),(356.97,1098550)]
P=lnP(T,B); pr=P/3.797e6
dP=(1098550-888460)/(356.97-347.25); cc=T*dP*(1/rv-1/rl)
print('P',P/1e5,'pr',pr,'hfg Clapeyron',cc,'est',hfg, cc/hfg)
W=[(373.42,102450),(394.19,205420),(407.32,304930),(416.49,397240),(424.86,497520),(432.97,615740)]
Pw=lambda tc:lnP(tc+273.15,W)/1e5
Z=.131*hfg*rv**.5*(sg*g*(rl-rv))**.25
meas=305*3.2*pr**.45*(1-pr)**1.2
print('Zuber',Z/1e3,'Gorenflo from measured 305',meas)
print('peak rel at pr .1,.2,.3,.5,.8,.9',[round(3.2*p**.45*(1-p)**1.2,2) for p in(.01,.03,.1,.2,.27,.3,.5,.8,.9)])
print('bundle 25%',Z*.25/1e3)
kv=np.interp(110,[100,125],[.0242672,.02748888]); mu=np.interp(110,[100,120],[9.47e-6,9.98e-6])
D=.0254; 
def hf(dt): return .62*(kv**3*rv*(rl-rv)*g*(hfg*1.0+.4*2000*dt)/(mu*D*dt))**.25
dtmin=50.; qmin=hf(50)*50  # illustrative location of the minimum; flux from Bromley
print('qmin',qmin,'dTmin',dtmin,'hfilm60',hf(60),'kv,mu',kv,mu)
qp,dc=90e3,14.
def q(dt):
    dt=np.asarray(dt,float); nb=qp*(dt/dc)**3; tr=qp*(dt/dc)**(np.log(qmin/qp)/np.log(dtmin/dc)); fl=np.vectorize(hf)(np.maximum(dt,1))*dt
    return np.where(dt<=dc,nb,np.where(dt<=dtmin,tr,fl))
print('vapour-gap: k/h film thickness mm',kv/hf(60)*1e3)
x=np.linspace(.01,150,60000); Q=q(x)
C,Fo=3e-4,7e-4
def ops(dT,R):
    y=Q-(dT-x)/R; i=np.where(np.sign(y[:-1])!=np.sign(y[1:]))[0]; return [(round(x[k],1),round(Q[k]/1e3,1)) for k in i]
for n,R in(('clean',C),('fouled',Fo)):
    dt60=60e3*R+dc*(2/3)**(1/3); dtp=qp*R+dc
    print(n,'60 kW dT',dt60,'Ts',80+dt60,'Pabs',Pw(80+dt60),'| peak dT',dtp,'Ts',80+dtp,'P',Pw(80+dtp) if dtp<77.5 else None)
    print('   max dT window (both sides)',end=' ')
    # total dT along curve
    tot=x+Q*R; m=tot[x<dc*1.0001].max(); lo=tot[x>dc].min(); k=np.argmin(np.where(x>dc,tot,1e9)); print('upper',m,'lower (rewet)',lo,'Ts',80+lo,'P',Pw(80+lo) if lo>21 else None,'q there',Q[k])
    for dT in (30,35,40,42,45,50,54,60,68): print('   ',dT,ops(dT,R))
print('54/30 steam P',Pw(134),Pw(110),Pw(121),Pw(120),Pw(148), Pw(105))
print('sat P 3.5barg->T',brentq(lambda t:Pw(t)-4.513,100,155))
A=100; print('duty',60e3*A/1e6,'MW steam t/h',60e3*A/2177150*3.6)
qfilm=ops(54.2,C); print('film op at old steam',qfilm, 'steam t/h',[b*1e3*A/2177150*3.6 for a,b in qfilm])
print('U before/after', 60e3/54.2, qfilm[-1][1]*1e3/54.2)
print('Kern',12000*3.15459,20000*3.15459,30000*3.15459,'pentane',100000*3.15459/1e3,3500*3.15459/1e3)
print('condensate: 1.4 bara - ')
# split of dT at 60
# ---- Fig 2 boiling curve
import matplotlib.ticker as mt
f,a=fs.fig(7.2,4.3); xx=np.geomspace(5,150,500); qq=q(xx)/1e3
for lo_,hi,c in((5,dc,fs.PETROL),(dc,dtmin,fs.AMBER),(dtmin,150,fs.RED)):
    m=(xx>=lo_*.99)&(xx<=hi*1.01); a.plot(xx[m],qq[m],color=c,lw=2.8)
a.plot([dc],[90],'o',color=fs.INK,ms=7); a.plot([dtmin],[qmin/1e3],'o',color=fs.INK,ms=7)
a.set_xscale('log'); a.set_yscale('log'); a.set(xlim=(5,150),ylim=(3,200),xlabel='Wall temperature above boiling point, K (log scale)',ylabel='Heat flux, kW/m² (log scale)')
for ax,t in((a.xaxis,[5,10,20,50,100]),(a.yaxis,[3,10,30,100])): ax.set_major_locator(mt.FixedLocator(t)); ax.set_major_formatter(mt.FuncFormatter(lambda v,_:f'{v:g}')); ax.set_minor_locator(mt.NullLocator())
a.text(dc,108,'peak heat flux',ha='center',fontsize=10.5); a.text(dtmin,qmin/1e3*.62,'minimum',ha='center',fontsize=10.5)
a.text(5.4,34,'nucleate\nboiling',ha='left',fontsize=11,color=fs.PETROL); a.text(6.4,17.2,'',fontsize=9)
a.text(27,50,'transition boiling',fontsize=11,color='#9a5a16'); a.text(112,36,'film\nboiling',fontsize=11,color=fs.RED,ha='center')
f.savefig('a1.png',dpi=200,bbox_inches='tight'); fs.save(f,'a1.svg')
# ---- Fig 3 flux vs overall dT
f,a=fs.fig(7.2,4.3)
for R,c,n in((C,fs.PETROL,'clean'),(Fo,fs.AMBER,'fouled')):
    tot=x+Q*R; i=x<=dc; k=np.argmin(np.where(x>dc,tot,1e9)); j=(np.arange(len(x))>=k)&(tot<95)
    a.plot(tot[i],Q[i]/1e3,color=c,lw=2.8); a.plot(tot[j],Q[j]/1e3,color=c,lw=2.8)
    up=tot[i].max(); ud=np.argmin(abs(np.where(x>=x[k],tot,1e9)-up)); a.annotate('',(up,Q[ud]/1e3+1),(up,89),arrowprops=dict(arrowstyle='->',color=c,ls='--',lw=1.4))
    l=tot[k]; un=np.argmin(abs(np.where(x<=dc,tot,1e9)-l)); a.annotate('',(l,Q[un]/1e3-1),(l,Q[k]/1e3+1),arrowprops=dict(arrowstyle='->',color=c,ls=':',lw=1.6))
a.axhline(60,color=fs.GREY,lw=1,ls=':'); a.text(1,62,'duty needed',fontsize=10,color=fs.GREY)
a.plot([30.2],[60],'o',color=fs.PETROL,ms=8); a.plot([54.2],[60],'o',color=fs.AMBER,ms=8); a.plot([54.2],[qfilm[-1][1]],'s',color=fs.RED,ms=8)
a.text(34,96,'clean',color=fs.PETROL,fontsize=11.5,ha='right'); a.text(74,96,'fouled',color='#9a5a16',fontsize=11.5,ha='right')
a.text(52,2.2,'clean tubes at the old steam setting',fontsize=10,color=fs.RED,ha='left')
a.set(xlim=(0,95),ylim=(0,108),xlabel='Steam temperature minus boiling temperature, K',ylabel='Heat flux, kW/m²'); f.savefig('a2.png',dpi=200,bbox_inches='tight'); fs.save(f,'a2.svg')
print('--- scenario')
for Pt in (4.0,3.4,3.0,2.8,2.5,2.2,2.0,1.8,1.76,1.7,1.4):
    t=brentq(lambda t:Pw(t)-Pt,100.5,155); o=ops(t-80,C); print(Pt,'bara T',round(t,1),'dT',round(t-80,1),'low-flux steam t/h',round(o[-1][1]*A/2177.15*3.6,1),'nb t/h',round(o[0][1]*A/2177.15*3.6,1),o)
print('split clean 60:',60*.3,dc*(2/3)**(1/3),'fouled',60*.7)
