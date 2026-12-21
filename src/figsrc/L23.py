import sys, json, numpy as np
sys.path.insert(0,'/home/claude/cheme-lessons/tools'); import figstyle as fs
import L23_calc as C
import matplotlib.pyplot as plt
def out(f,n): f.savefig(f'L23-att{n}.png',dpi=150,bbox_inches='tight'); fs.save(f,f'L23-att{n}.svg')
F=C.FEED; case=json.load(open('case.json'))
# ---- Fig 3 (att2): conversion-temperature map
f,a=fs.fig(7.2,4.8)
Ts=np.linspace(380,700,300); Xe=[C.Xeq(t+273.15,F) for t in Ts]
a.axvspan(360,420,color='#EEF3F4',lw=0); a.axvspan(630,700,color='#F6E3DF',lw=0)
a.plot(Ts,Xe,color=fs.INK,lw=2.4)
Xo=np.linspace(0.45,0.985,40); To=[C.Topt(F,x)-273.15 for x in Xo]
a.plot(To,Xo,color=fs.AMBER,ls='--',lw=2)
for (b,tin,x0,x1,tout) in case['rows']:
    xs=np.linspace(x0,x1,50); ts=[C.T_adiab(F,x0,tin+273.15,x)-273.15 for x in xs]
    a.plot(ts,xs,color=fs.PETROL,lw=2.4); a.plot([tout],[x1],'o',color=fs.PETROL,ms=6)
    a.text(tin-4 if b==1 else tin+6,0.03 if b==1 else x0-0.055,f'bed {b}',color=fs.PETROL,ha='right' if b==1 else 'left',fontsize=10.5)
rows=case['rows']
for i in range(len(rows)-1):
    a.plot([rows[i][4],rows[i+1][1]],[rows[i][3]]*2,color=fs.PETROL_L,lw=1.6,ls=':')
a.set(xlim=(370,700),ylim=(0,1.02),xlabel='Gas temperature, °C',ylabel='Fraction of SO$_2$ converted')
a.text(588,0.93,'equilibrium limit',ha='left',fontsize=10.5)
a.text(507,0.55,'fastest\nrate',color='#9a5a16',ha='center',fontsize=10.5)
a.text(395,0.12,'catalyst\ntoo slow',ha='center',fontsize=10,color=fs.GREY)
a.text(665,0.12,'catalyst\ndamaged',ha='center',fontsize=10,color=fs.RED)
out(f,2)
# ---- Fig 2 (att1): rate vs temperature at fixed conversion (illustrative kinetics)
f,a=fs.fig(7.2,4.0)
cols=[fs.PETROL,fs.AMBER,fs.RED]
for X,c in zip((0.6,0.8,0.95),cols):
    te=C.Teq(F,X)-273.15; t=np.linspace(380,te,300); r=np.array([C.rate(F,X,v+273.15) for v in t])
    a.plot(t,r/r.max(),color=c); to=C.Topt(F,X)-273.15
    a.plot([to],[1],'o',color=c,ms=6); a.text(te+3,0.03,f'{int(X*100)} %',color=c,fontsize=10.5)
    print('X',X,'Topt',to,'Teq',te)
a.set(xlim=(380,690),ylim=(0,1.12),xlabel='Gas temperature, °C',ylabel='Net rate, relative to its peak')
a.text(386,1.05,'labels: fraction already converted (rate falls to zero at the equilibrium limit)',fontsize=9.5,color=fs.GREY)
out(f,1)
# ---- Fig 4: bed-1 inlet temperature scan
S=np.load('scan.npy')
f,(a,b)=plt.subplots(2,1,figsize=(7.2,5.2),sharex=True)
a.plot(S[:,0],S[:,2],color=fs.PETROL); a.set_ylabel('Bed 1 temperature\nrise, K')
a.set_ylim(0,230)
b.plot(S[:,0],100*S[:,1],color=fs.PETROL,label='illustrative bed'); b.plot(S[:,0],100*S[:,3],color=fs.INK,ls='--',lw=1.6,label='equilibrium ceiling')
b.set(ylabel='Bed 1 conversion, %',xlabel='Bed 1 inlet temperature, °C',ylim=(0,80)); b.legend(loc='lower right')
i=np.argmax(S[:,2]); 
for ax in (a,b): ax.axvline(S[i,0],color=fs.AMBER,lw=1.2,ls=':')
a.text(S[i,0]+2,30,'best inlet',color='#9a5a16',fontsize=10.5)
a.text(383,195,'too cold: rate-limited',fontsize=10,color=fs.GREY); a.text(458,140,'too hot: equilibrium-limited',fontsize=10,color=fs.GREY,ha='right')
out(f,3)
