import numpy as np, json
# PROPS (Cranium, measured data)
PROPS = [
 dict(name="water cp liquid", value=4178.5, units="J/kg K", T="30 C", P="sat", kind="data", ref="Osborne + Stimson + Ginnings (1939)"),
 dict(name="water cp liquid", value=4178.6, units="J/kg K", T="40 C", P="sat", kind="data", ref="Osborne + Stimson + Ginnings (1939)"),
]
cpw = (4178.5+4178.6)/2/1000  # kJ/kgK
# Streams: name, Ts, Tt, CP kW/K
S = [("H1 reactor effluent",250,40,15.0,'hot'),
     ("H2 column bottoms",200,80,25.0,'hot'),
     ("C1 reactor feed",20,180,20.0,'cold'),
     ("C2 recycle to reactor",140,230,30.0,'cold')]
def duty(s): return abs(s[1]-s[2])*s[3]
for s in S: print(s[0], duty(s))
Hh=sum(duty(s) for s in S if s[4]=='hot'); Hc=sum(duty(s) for s in S if s[4]=='cold')
print("hot total",Hh,"cold total",Hc,"surplus",Hh-Hc)
def pta(dtmin, verbose=False):
    sh=[]
    for n,ts,tt,cp,k in S:
        d = -dtmin/2 if k=='hot' else dtmin/2
        sh.append((n,ts+d,tt+d,cp,k))
    bounds=sorted(set([x[1] for x in sh]+[x[2] for x in sh]),reverse=True)
    rows=[];cum=0;cas=[0]
    for i in range(len(bounds)-1):
        hi,lo=bounds[i],bounds[i+1]
        cph=sum(x[3] for x in sh if x[4]=='hot' and max(x[1],x[2])>=hi and min(x[1],x[2])<=lo)
        cpc=sum(x[3] for x in sh if x[4]=='cold' and max(x[1],x[2])>=hi and min(x[1],x[2])<=lo)
        dH=(cph-cpc)*(hi-lo)
        cum+=dH;cas.append(cum)
        rows.append((hi,lo,cph,cpc,dH,cum))
    QH=-min(cas); flows=[c+QH for c in cas]; QC=flows[-1]
    ip=int(np.argmin(flows)); Tp=bounds[ip]
    if verbose:
        for r,f in zip(rows,flows[1:]): print("%5.0f-%5.0f CPh %4.0f CPc %4.0f dH %6.0f cum %6.0f flow %6.0f"%(*r,f))
    return QH,QC,Tp,bounds,flows,rows
QH,QC,Tp,b,fl,rows=pta(10,True)
print("QHmin",QH,"QCmin",QC,"shifted pinch",Tp,"hot",Tp+5,"cold",Tp-5)
rec=Hc-QH; print("recovered",rec)
# cooling water flow at QCmin, 10 K rise
mcw=QC/(cpw*10); print("CW kg/s",mcw,"m3/h approx",mcw*3.6/0.994)
# above/below pinch balances
def split(Tp_h,Tp_c):
    ab=0;be=0
    for n,ts,tt,cp,k in S:
        Tp_ = Tp_h if k=='hot' else Tp_c
        hi,lo=max(ts,tt),min(ts,tt)
        a=cp*max(0,hi-max(lo,Tp_)); bb=cp*max(0,min(hi,Tp_)-lo)
        sign=1 if k=='hot' else -1
        print(n,"above",a,"below",bb)
split(Tp+5,Tp-5)
# dTmin sweep
out=[]
for dt in [5,10,15,20,25,30,40]:
    q=pta(dt); out.append((dt,q[0],q[1],q[2]))
    print("dT",dt,"QH",q[0],"QC",q[1],"pinch shifted",q[2])
json.dump(dict(QH=QH,QC=QC,Tp=Tp),open('res.json','w'))

# ---------- area target (Bath formula, uniform h) ----------
def composite(dtmin):
    QH,QC,Tp,*_=pta(dtmin)
    hot=[(s[1],s[2],s[3]) for s in S if s[4]=='hot']
    cold=[(s[1],s[2],s[3]) for s in S if s[4]=='cold']
    def curve(streams):
        Ts=sorted(set([t for s in streams for t in s[:2]]))
        H=[0]
        for a,b in zip(Ts[:-1],Ts[1:]):
            cp=sum(s[2] for s in streams if min(s[0],s[1])<=a and max(s[0],s[1])>=b)
            H.append(H[-1]+cp*(b-a))
        return np.array(Ts,float),np.array(H)
    Th,Hh_=curve(hot); Tc,Hc_=curve(cold)
    return Th,Hh_,Tc,Hc_+QC,QH,QC
def area(dtmin,h=0.8,Tsteam=260.0,cw=(30.0,40.0)):
    Th,Hh_,Tc,Hc_,QH,QC=composite(dtmin)
    # balanced: add steam to hot side top, CW to cold side bottom
    Htot=Hh_[-1]+QH
    Hh_b=np.append(Hh_,Htot); Th_b=np.append(Th,Tsteam)  # steam modelled as flat
    Th_b[-1]=Tsteam; 
    Hc_b=np.insert(Hc_,0,0.0); Tc_b=np.insert(Tc,0,cw[0]); Tc_b[1]=Tc[0]
    # cw: cold-side segment from 0 to QC rising 30->40, then cold streams start at QC
    Hc_b=np.array([0.0,QC]+list(Hc_[1:])); Tc_b=np.array([cw[0],cw[1]]+list(Tc[1:]))
    # cold streams start at Tc[0] at H=QC: insert step (CW top 40 -> process start 20 jump isn't monotonic). handle by piecewise eval
    def Thot(H):
        if H<=Hh_[-1]: return np.interp(H,Hh_,Th)
        return Tsteam
    def Tcold(H):
        if H<=QC: return cw[0]+(cw[1]-cw[0])*H/QC
        return np.interp(H,Hc_,Tc)
    bps=sorted(set(list(Hh_)+list(Hc_)+[0,QC,Htot]))
    A=0
    for a,b in zip(bps[:-1],bps[1:]):
        if b-a<1e-9: continue
        e=1e-6
        d1=Thot(a+e)-Tcold(a+e); d2=Thot(b-e)-Tcold(b-e)
        lm=d1 if abs(d1-d2)<1e-6 else (d1-d2)/np.log(d1/d2)
        A+= (b-a)*(2/h)/lm
    return A,QH,QC
usd=3.75
fuel_usd=3.0; eff=0.85; hours=8000
c_hot=hours*3.412e-3/eff*fuel_usd*usd  # SAR per kW·y (3412 Btu/kWh)
c_cw=40.0  # SAR per kW·y, illustrative
c_area=800*usd*0.20  # SAR per m2·y
print("c_hot SAR/kWy",c_hot)
rows3=[]
for dt in [2.5,5,7.5,10,12.5,15,20,25,30,40]:
    A,qh,qc=area(dt)
    E=qh*c_hot+qc*c_cw; C=A*c_area
    rows3.append((dt,A,qh,qc,E,C,E+C)); print("dT %4.1f A %6.0f QH %5.0f E %8.0f C %8.0f T %8.0f"%(dt,A,qh,E,C,E+C))
json.dump(rows3,open('rows3.json','w'))

# ---------- costs at $8 ----------
c_hot8=hours*3.412e-3/eff*8.0*usd
best={}
for lab,ch in [("3",c_hot),("8",c_hot8)]:
    tots=[]
    for dt in np.arange(2.5,40.1,0.5):
        A,qh,qc=area(dt); tots.append((qh*ch+qc*c_cw+A*c_area,dt))
    m=min(tots); best[lab]=m; print("gas",lab,"opt dT",m[1],"cost",m[0], "flat band within 2%:",[t[1] for t in tots if t[0]<=1.02*m[0]][0],[t[1] for t in tots if t[0]<=1.02*m[0]][-1])
print("c_hot8",c_hot8)
# ---------- field scenario ----------
a1=25*(170-150); a2=20*(140-120)
print("penalties",a1,a2,"steam",QH+a1+a2,"cw",QC+a1+a2)
Tout=140+a1/30; d1=170-Tout; d2=150-140; lm=(d1-d2)/np.log(d1/d2); U=0.4; Anew=a1/(U*lm)
print("C2 out",Tout,"lmtd",lm,"area",Anew)
sav=a1*c_hot+a1*c_cw; sav8=a1*c_hot8+a1*c_cw
print("saving SAR/y",sav,sav8)
for inst in [0.3e6,1.0e6]: print("payback",inst/sav,inst/sav8)
# second fix
d1b=150-140; Hout=150-a2/25; d2b=Hout-120; lmb=(d1b-d2b)/np.log(d1b/d2b); print("fix2 H2 out",Hout,"lmtd",lmb,"area",a2/(U*lmb))

# ================= FIGURES =================
import figstyle, matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from PIL import Image
P=figstyle
def savepng(f,name):
    f.savefig(name+'.png',dpi=110,bbox_inches='tight',pad_inches=0.12)
    im=Image.open(name+'.png').convert('RGB').quantize(colors=14); im.save(name+'.png',optimize=True)
def both(f,name):
    savepng(f,name); figstyle.save(f,name+'.svg')
figstyle.apply()
# Fig 1: heat cascade, target vs 500 kW across the pinch
_,_,_,bnd,flows,rws=pta(10)
f,axs=plt.subplots(1,2,figsize=(6.4,8.2),sharey=True)
H=0.78  # box height
for k,(ax,alpha,title) in enumerate(zip(axs,[0,500],["Best possible","500 kW across\nthe pinch"])):
    ax.set_axis_off(); ax.set_xlim(-1.5,10.3); ax.set_ylim(-1.7,len(rws)*1.25+2.0)
    n=len(rws)
    ys=[(n-1-i)*1.25+0.6 for i in range(n)]
    ax.text(5,n*1.25+1.3,title,ha='center',va='center',fontsize=14,fontweight='bold',color=P.INK)
    # hot utility in
    ax.add_patch(FancyArrowPatch((5,n*1.25+0.75),(5,ys[0]+H/2+0.02),arrowstyle='-|>',mutation_scale=18,lw=2.4,color=P.RED))
    ax.text(5.35,n*1.25+0.45,f"steam\n{750+alpha:,.0f} kW",ha='left',va='center',fontsize=13,color=P.RED)
    for i,(r,y) in enumerate(zip(rws,ys)):
        hi,lo,cph,cpc,dH,cum=r
        fc="#DCE9EB" if dH>0 else "#F6E3D3"
        ax.add_patch(Rectangle((1.6,y-H/2),6.8,H,fc=fc,ec=P.INK,lw=1.1))
        word="surplus" if dH>0 else "deficit"
        ax.text(5,y,f"{'+' if dH>0 else '−'}{abs(dH):,.0f} kW",ha='center',va='center',fontsize=14)
        if k==0:
            ax.text(1.5,y+H/2+0.14,f"{hi+5:.0f}/{hi-5:.0f}",ha='right',va='center',fontsize=11,color=P.GREY)
            if i==n-1: ax.text(1.5,y-H/2-0.14,f"{lo+5:.0f}/{lo-5:.0f}",ha='right',va='center',fontsize=11,color=P.GREY)
        fl=flows[i+1]+alpha
        ybot=y-H/2; ynext=(ys[i+1]+H/2) if i<n-1 else ybot-0.95
        col=P.PETROL if fl>0 else P.RED
        if i<n-1:
            if fl>0:
                ax.add_patch(FancyArrowPatch((5,ybot-0.01),(5,ynext+0.01),arrowstyle='-|>',mutation_scale=12,lw=1.6,color=P.PETROL))
            ax.text(5.3,(ybot+ynext)/2,f"{fl:,.0f}",ha='left',va='center',fontsize=13,color=P.PETROL if fl>0 else P.RED,fontweight='bold' if abs(lo-145)<1e-6 else None,bbox=dict(fc='white',ec='none',pad=1.2))
        else:
            ax.add_patch(FancyArrowPatch((5,ybot-0.01),(5,ybot-0.75),arrowstyle='-|>',mutation_scale=18,lw=2.4,color=P.PETROL))
            ax.text(5.35,ybot-0.95,f"cooling\n{fl:,.0f} kW",ha='left',va='center',fontsize=13,color=P.PETROL)
        if abs(lo-145)<1e-6:
            yp=(ybot+ynext)/2
            ax.plot([-1.2,10.2],[yp,yp],ls='--',lw=1.4,color=P.RED)
            ax.text(10.2,yp-0.12,"pinch",ha='right',va='top',fontsize=12,color=P.RED)
axs[0].text(-1.4,len(rws)*1.25+0.45,"hot/cold\n°C",fontsize=11,color=P.GREY,ha='left')
f.subplots_adjust(wspace=0.02)
both(f,'L26-att0')
# Fig 2: composite curves
Th,Hh_,Tc,Hc_,QHt,QCt=composite(10)
f,ax=figstyle.fig(6.4,4.3)
ax.plot(Hh_/1000,Th,color=P.RED,label='Hot composite (heat to give)')
ax.plot(Hc_/1000,Tc,color=P.PETROL,label='Cold composite (heat to take)')
ax.annotate('',xy=(Hh_[-1]/1000,252),xytext=(Hc_[-1]/1000,252),arrowprops=dict(arrowstyle='<->',color=P.RED,lw=1.3))
ax.text((Hh_[-1]+Hc_[-1])/2000,258,'steam\n750 kW',ha='center',va='bottom',fontsize=10,color=P.RED)
ax.annotate('',xy=(0,10),xytext=(QCt/1000,10),arrowprops=dict(arrowstyle='<->',color=P.PETROL,lw=1.3))
ax.text(QCt/2000,2,'cooling 1,000 kW',ha='left',va='top',fontsize=10,color=P.PETROL)
hp=np.interp(150,Th,Hh_)/1000
ax.plot([hp,hp],[140,150],color=P.INK,lw=2.6)
ax.annotate('pinch: 150 °C hot,\n140 °C cold (10 K apart)',xy=(hp,145),xytext=(hp+1.0,95),fontsize=10,arrowprops=dict(arrowstyle='->',color=P.INK))
ax.text(3.6,190,'recovered\n5,150 kW',ha='center',fontsize=10,color=P.GREY)
ax.set_xlabel('Heat flow (MW)'); ax.set_ylabel('Temperature (°C)'); ax.set_ylim(-28,285); ax.set_xlim(0,7.2)
ax.legend(loc='upper left')
both(f,'L26-att1')
# Fig 3: yearly cost vs dTmin
dts=np.arange(2.5,40.1,0.5); E3=[];C3=[]
for dt in dts:
    A,qh,qc=area(dt); E3.append((qh*c_hot+qc*c_cw)/1e3); C3.append(A*c_area/1e3)
E3=np.array(E3);C3=np.array(C3);T3=E3+C3
f,ax=figstyle.fig(6.4,4.2)
ax.plot(dts,T3,color=P.INK,label='Total yearly cost')
ax.plot(dts,E3,color=P.RED,ls='--',label='Energy (steam and cooling water)')
ax.plot(dts,C3,color=P.PETROL,ls=':',label='Exchanger area (capital charge)')
i=int(np.argmin(T3)); band=dts[T3<=1.02*T3[i]]
ax.axvspan(band[0],band[-1],color='#E8F3F4',zorder=0)
ax.text((band[0]+band[-1])/2,1080,'within 2 %\nof lowest',ha='center',fontsize=9.5,color=P.PETROL)
ax.set_xlabel('Minimum approach ΔTmin (K)'); ax.set_ylabel('Yearly cost (SAR thousand)'); ax.set_ylim(0,1250); ax.set_xlim(0,40)
ax.legend(loc='upper right',bbox_to_anchor=(1.0,0.86))
both(f,'L26-att2')
print("fig3 band",band[0],band[-1],"opt",dts[i])
