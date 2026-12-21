"""L23 Reversible exothermic reactors (SO2 converter): every number in the lesson."""
import math, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
R=8.314
# ---------------- PROPS (Cranium) ----------------
# name, value, units, T(K), P, comp, kind, reference/method
PROPS=[
 ("SO2 enthalpy of formation, ideal gas", -4632950.90923281,"J/kg",298.15,"-","pure","data","Cox, Wagman & Medvedev (1989) CODATA Key Values"),
 ("SO2 absolute entropy, ideal gas", 3872.84788886287,"J/kg K",298.15,"1 bar","pure","data","Cox, Wagman & Medvedev (1989)"),
 ("O2 absolute entropy, ideal gas", 6411.20035001094,"J/kg K",298.15,"1 bar","pure","data","Cox, Wagman & Medvedev (1989)"),
]
CP_O2={600:1002.97164450073,650:1017.48841220754,700:1030.84921873101,800:1054.13303570403,900:1073.40409176923,1000:1089.4966642465}  # J/kg K, estimate DIPPR Eq.107
CP_N2={600:1074.71327991798,650:1085.86496944256,700:1097.67137256409,800:1121.92042407725,900:1145.45298257983,1000:1167.19112862765}
for T,v in CP_O2.items(): PROPS.append(("O2 Cp ideal gas",v,"J/kg K",T,"ideal","pure","estimate","Cp,id(T): DIPPR Equation 107 (Daubert & Danner 1992)"))
for T,v in CP_N2.items(): PROPS.append(("N2 Cp ideal gas",v,"J/kg K",T,"ideal","pure","estimate","Cp,id(T): DIPPR Equation 107 (Daubert & Danner 1992)"))
MW={'SO2':64.064,'SO3':80.063,'O2':31.999,'N2':28.014}
def interp(d,T):
    ks=sorted(d); return float(np.interp(T,ks,[d[k] for k in ks]))
cpO2=lambda T: interp(CP_O2,T)*MW['O2']/1000
cpN2=lambda T: interp(CP_N2,T)*MW['N2']/1000
# NIST Shomate 298-1200 K (Chase 1998)
SH={'SO2':(21.43049,74.35094,-57.75217,16.35534,0.086731),'SO3':(24.02503,119.4607,-94.38686,26.96237,-0.117517)}
def shom(sp,T):
    A,B,C,D,E=SH[sp]; t=T/1000; return A+B*t+C*t*t+D*t**3+E/t/t
cpf={'SO2':lambda T:shom('SO2',T),'SO3':lambda T:shom('SO3',T),'O2':cpO2,'N2':cpN2}
# checks against NIST/JANAF
print('Cp O2 700 (Cranium est) %.2f  JANAF 32.98'%cpO2(700),' N2 700 %.2f JANAF 30.75'%cpN2(700))
dHf_SO2=PROPS[0][1]*MW['SO2']/1e6   # kJ/mol
dHf_SO3=-395.77                     # NIST
dH298=dHf_SO3-dHf_SO2
S_SO2=PROPS[1][1]*MW['SO2']/1000; S_O2=PROPS[2][1]*MW['O2']/1000; S_SO3=256.77
dS298=S_SO3-S_SO2-0.5*S_O2
print('dHf SO2 Cranium %.2f kJ/mol; dH298 rxn %.2f kJ/mol; dS298 %.2f J/molK'%(dHf_SO2,dH298,dS298))
# equilibrium constant: JANAF log Kf (bar)
LKF={600:(29.830,26.144),700:(24.801,22.345),800:(21.019,19.482),900:(18.007,17.182),1000:(15.338,15.081)}
Tj=np.array(sorted(LKF)); lK=np.array([LKF[t][0]-LKF[t][1] for t in Tj])
def K(T):  # bar^-1/2, ln K linear in 1/T between JANAF points
    return 10**np.interp(1/np.atleast_1d(T),(1/Tj)[::-1],lK[::-1]) if np.ndim(T) else float(10**np.interp(1/T,(1/Tj)[::-1],lK[::-1]))
for t in Tj: print('K(%d K)= %.1f  Fogler %.1f  vant Hoff-298 %.1f'%(t,K(t),math.exp(11830/t-11.24),math.exp(-(dH298*1000-t*dS298)/(R*t))))
dHJ={600:(-403.675+304.694),700:(-405.014+306.291),800:(-406.068+307.667)}
dHrxn=lambda T: float(np.interp(T,sorted(dHJ),[dHJ[k] for k in sorted(dHJ)]))*1000  # J/mol
print('dHrxn 700 K JANAF',dHrxn(700))
# ---------------- feed and pressure (illustrative) ----------------
P=1.3   # bar abs, illustrative
FEED={'SO2':0.10,'O2':0.11,'N2':0.79,'SO3':0.0}
def moles(f,X):
    a=f['SO2']+f['SO3']; x0=f['SO3']/a if a else 0  # X counts total conversion of sulfur oxides in this feed
    # here X = conversion of the SO2 fed to this bed set (f has SO3 already accounted via X)
    return None
def comp(f0,X):
    a=f0['SO2']; n={'SO2':a*(1-X),'SO3':f0['SO3']+a*X,'O2':f0['O2']-0.5*a*X,'N2':f0['N2']}
    return n
def Xeq(T,f0,P=P):
    def g(X):
        n=comp(f0,X); nt=sum(n.values()); p={k:v/nt*P for k,v in n.items()}
        return p['SO3']/(p['SO2']*p['O2']**0.5)-K(T)
    return brentq(g,1e-9,1-1e-9)
def cpmix(n,T): return sum(n[k]*cpf[k](T) for k in n)
TG=np.arange(600.0,1000.01,0.5)
HG={}
for k in cpf:
    y=np.array([cpf[k](t) for t in TG]); HG[k]=np.concatenate([[0],np.cumsum(0.5*(y[1:]+y[:-1])*np.diff(TG))])
def Hs(k,T): return float(np.interp(T,TG,HG[k]))
def T_adiab(f0,X0,T0,X):
    """outlet T after converting from X0 to X adiabatically; heat released at T0, products heated T0->T (600-900 K data range)"""
    q=f0['SO2']*(X-X0)*(-dHrxn(T0)); n=comp(f0,X)
    return brentq(lambda T: sum(n[k]*(Hs(k,T)-Hs(k,T0)) for k in n)-q, T0, 1000.0)
# adiabatic temperature rise per % conversion
dT60=T_adiab(FEED,0,693.15,0.6)-693.15
print('dT for 0->60%% from 420 C: %.0f K -> %.2f K per %%'%(dT60,dT60/60))
c0=cpmix(comp(FEED,0),750); print('mean cp feed 750 K %.2f J/molK; simple dTad %.0f'%(c0,0.10*98.9e3/c0))
# equilibrium conversions for scale
for tc in (420,500,600,630): print('Xeq at %d C: %.3f'%(tc,Xeq(tc+273.15,FEED)))
print('K ratio 700/900 K: %.0f'%(K(700)/K(900)))
def ceiling(f0,X0,Tin):
    """intersection of adiabatic line from (X0,Tin) with equilibrium curve"""
    def h(X): return Xeq(T_adiab(f0,X0,Tin,X),f0)-X
    def tx(X):
        n=comp(f0,X); q=f0['SO2']*(X-X0)*(-dHrxn(Tin)); return sum(n[k]*(Hs(k,999.9)-Hs(k,Tin)) for k in n)-q
    Xm=brentq(tx,X0+1e-6,0.999999) if tx(0.999999)<0 else 0.999999
    X=brentq(h,X0+1e-6,Xm); return X,T_adiab(f0,X0,Tin,X)
# ---------------- illustrative kinetics ----------------
E=90e3   # J/mol, ILLUSTRATIVE (vanadium catalyst activation energies are commonly quoted ~80-130 kJ/mol)
def rate(f0,X,T,k0=1.0):
    n=comp(f0,X); nt=sum(n.values()); p={k:v/nt*P for k,v in n.items()}
    return k0*math.exp(-E/(R*T))*(p['SO2']*p['O2']**0.5-p['SO3']/K(T))
def bed(f0,X0,Tin,Wk):
    """adiabatic bed: dX/dw = rate/F_SO2 ; Wk lumps k0*W/F (illustrative)"""
    Xc,_=ceiling(f0,X0,Tin); xg=np.linspace(X0,Xc,300); tg=np.array([T_adiab(f0,X0,Tin,x) for x in xg])
    def rhs(w,y):
        X=min(y[0],Xc); T=float(np.interp(X,xg,tg)); return [max(rate(f0,X,T),0)/f0['SO2']]
    s=solve_ivp(rhs,(0,Wk),[X0],method='LSODA',rtol=1e-7); X=s.y[0][-1]; return X,T_adiab(f0,X0,Tin,X),s
def Topt(f0,X):
    return brentq(lambda T: (rate(f0,X,T+0.5)-rate(f0,X,T-0.5)), 600, Teq(f0,X)-0.01)
def Teq(f0,X): return brentq(lambda T: Xeq(T,f0)-X,600,1000)
if __name__=='__main__':
    print('\n--- Optimum: Q/K = E/(E+|dH|) = %.2f'%(E/(E+98.9e3)))
    for X in (0.7,0.8,0.9,0.95,0.97):
        te=Teq(FEED,X); to=Topt(FEED,X); print('X %.2f  Teq %.0f C  Topt %.0f C  gap %.0f K'%(X,te-273.15,to-273.15,te-to))
    print('\n--- Worked case: equilibrium ceilings (DCDA 3+1)')
    Tins=[420,440,435]; X0=0; rows=[]
    for i,tc in enumerate(Tins):
        X,T=ceiling(FEED,X0,tc+273.15); rows.append((i+1,tc,X0,X,T-273.15)); print('bed %d in %d C: X %.3f -> %.3f, T_out %.0f C'%(i+1,tc,X0,X,T-273.15)); X0=X
    Xc=X0
    # single absorption: bed 4 at 425 C on same gas
    X4s,T4s=ceiling(FEED,Xc,425+273.15); print('single absorption bed 4 ceiling: %.4f (T %.0f C)'%(X4s,T4s-273.15))
    # interpass absorption: remove SO3
    a=FEED['SO2']*(1-Xc); f2={'SO2':a,'O2':FEED['O2']-0.5*FEED['SO2']*Xc,'N2':FEED['N2'],'SO3':0.0}
    tot=sum(f2.values()); f2n={k:v/tot for k,v in f2.items()}
    print('after IPA gas: SO2 %.2f%%, O2 %.2f%%'%(100*f2n['SO2'],100*f2n['O2']))
    X4,T4=ceiling(f2n,0,425+273.15); overall=1-(1-Xc)*(1-X4)
    print('bed 4 (after IPA) in 425 C: X %.3f, T_out %.0f C ; overall %.4f'%(X4,T4-273.15,overall))
    # emissions: kg SO2 per t acid
    for ov in (Xc,X4s,overall,0.997):
        print('conv %.4f -> %.1f kg SO2/t H2SO4'%(ov,(1-ov)/ov*64.064/98.079*1000))
    # single big adiabatic bed from 420 C
    X1,T1=ceiling(FEED,0,420+273.15); print('one bed ceiling %.3f at %.0f C'%(X1,T1-273.15))
    # ---- Puzzle / finite bed: calibrate Wk so that bed-1 at 420 C reaches 97% of ceiling? choose value
    Xc1,_=ceiling(FEED,0,693.15)
    def gap(lw):
        X,_,_=bed(FEED,0,693.15,10**lw); return X-(Xc1-0.01)
    lw=brentq(gap,3,12); Wk=10**lw; print('\nWk calibrated (bed1 ends 1 point short of ceiling at 420 C): %.3e'%Wk)
    res=[]
    for tc in range(380,461,5):
        X,T,_=bed(FEED,0,tc+273.15,Wk); Xce,_=ceiling(FEED,0,tc+273.15); res.append((tc,X,T-273.15-tc,Xce))
        print('inlet %d C: X %.3f rise %.0f K  ceiling %.3f'%(tc,X,T-273.15-tc,Xce))
    np.save('scan.npy',np.array(res)); np.save('wk.npy',np.array([Wk]))
    import json; json.dump({'rows':rows,'Xc':Xc,'X4':X4,'overall':overall,'X4s':X4s},open('case.json','w'))
