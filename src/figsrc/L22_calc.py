"""L22 steam ejectors: every number in the lesson."""
import math, numpy as np
from iapws import IAPWS97
MM=1.33322  # mbar per mmHg
# ---- PROPS (Cranium, measured data: Munday, Mullins & Edie 1980, water vapour pressure, Pa)
PV={301.58:3874.349,312.24:7035.423,322.11:11703.04}
def pv(tc):
    """interpolate ln P in 1/T between neighbouring points -> mbar"""
    T=tc+273.15; ks=sorted(PV); lo,hi=(ks[0],ks[1]) if T<=ks[1] else (ks[1],ks[2])
    f=(1/T-1/lo)/(1/hi-1/lo); return math.exp(math.log(PV[lo])*(1-f)+math.log(PV[hi])*f)/100
for t in (33,35,38,40,41,43,46): print('Pv',t,round(pv(t),1),'IAPWS',round(IAPWS97(T=t+273.15,x=0).P*1e4,1))
if __name__=='__main__':
    # jet velocity
    s=IAPWS97(P=1.1,x=1); 
    e=IAPWS97(P=20*MM/1e4,s=s.s); dh=s.h-e.h; print('dh',dh,'v',math.sqrt(2000*dh),'x',e.x)
    s2=IAPWS97(P=(140*6.89476+101.3)/1000,x=1); e2=IAPWS97(P=20*MM/1e4,s=s2.s);print('140psig v',math.sqrt(2000*(s2.h-e2.h)))
    for x in (0.5,1): print('mix v at load/steam',x, 1200/(1+x))
    # condenser slope
    d=(pv(47)-pv(45))/2; print('dP/dT 46C',d,'mbar/K ; rule 2 mmHg/F =',2*MM*1.8)
    for t in (33,46): print(t,pv(t))
    # sat carryover at 105 mbar, air
    for P in (105,):
        for t in (33,35,38,40,41,42,43): print(t,'kg steam/kg air',round(18.015/28.97*pv(t)/(P-pv(t)),2))
    # survey
    S={'design':(20,83,79,292,277),'c1':(50,96,92,285,275),'c2':(62,102,98,320,305),'c3':(30,80,77,280,271),'c4':(56,108,104,280,272)}
    for k,v in S.items(): print(k,[round(x*MM) for x in v],'CR',round(v[1]/v[0],2),round(v[3]/v[2],2))
    print('3rd CR',(4.8+14.7)/14.696*760/277)
    print('dp cond1 case1',(285-275)/285, (96-92)/96)
    # leak test
    V=300;dp=1000;dt=600;T=313.15;print('leak kg/h',V*.02897*dp/(8.314*T)/dt*3600, 'steam with it @40C,105', )
    print('money',150000*.03*15*30/1e6)
    print('INFORM',6*MM,25*MM,'T',(80-32)/1.8,(85-32)/1.8, 'p',165/14.504,125/14.504,'flow ratio',(165+14.7)/(125+14.7))
    print('HP: 85F',(85-32)/1.8,'15->35mmHg',15*MM,35*MM,'5mmHg',5*MM,'20',20*MM)
    print('stages', math.log(1013/27)/math.log(4))
    print('91F',(91-32)/1.8,'115F',(115-32)/1.8,'76mm',76*MM,'50F',50/1.8)
    print('LRVP 45mmHg',45*MM,'33 mbar; Pv35,40',pv(35),pv(40))
    print('baro leg m at 101.3-? ',(1013-100)*100/(992*9.81))
