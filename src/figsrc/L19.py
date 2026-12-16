import sys, numpy as np
sys.path.insert(0,'/home/claude/cheme-lessons/tools'); import figstyle as fs
F=96485.33; Vm=22.414
# Cranium: (value, unit, kind, reference)
PROPS={'H2 LFL in air':(4,'vol%','data','Spencer + Colonna (2002)'),'H2 UFL in air':(75,'vol%','data','Spencer + Colonna (2002)')}
N,I=240,10000.
h2=N*I/(2*F); o2=h2/2; nm=lambda n:n*Vm*3.6
H2,O2=nm(h2),nm(o2); print('H2,O2 Nm3/h',H2,O2,'MW at 1.95V',N*I*1.95/1e6)
O2f=500.; y0=.6; X=y0/100*O2f; print('crossover Nm3/h',X,'% of H2',X/1000*100)
for L in (1,.5,.3,.2,.15,.1): print(L,O2f*L,X/(O2f*L)*100)
print('min load at 16 bar',y0/2,' 8 bar',y0/2*.5,' 30 bar',y0/2*30/16, 'full-load HTO at 30',y0*30/16)
G=4*16/1.01325*273.15/353.15; print('holdup Nm3',G)
for L in (.5,.3,.2,.1):
    tau=G/(O2f*L)*60; ys=y0/L
    f=lambda y:-np.log((ys-y)/(ys-y0))*tau if ys>y else None
    print('L',L,'tau min',tau,'ys',ys,'t to 2%',f(2),'t to 4%',f(4))
# scenario: 4 stacks, 25% power
tau=G/125*60
print('scenario tau',tau,'healthy ss',.6/.25,'sick',.8/.25,'t 1.4->2 on sick',-np.log((3.2-2)/(3.2-1.4))*tau, 'sick min load',.8/2)
print('3 stacks@33',.6/(1/3),'2@50',.6/.5,'sick@50',.8/.5,'plant min',.3/4)
# data digitised from Brauns & Turek Fig 6b (mixed) / 6a
m1=np.array([(.05,2.15),(.1,1.18),(.15,.80),(.2,.62),(.3,.42),(.4,.31),(.5,.25),(.6,.21),(.7,.18)])
m10=np.array([(.3,2.86),(.5,1.98),(.7,1.47)]); m20=np.array([(.7,2.57)])
s1=np.array([(.05,.145),(.1,.083),(.15,.056),(.2,.046),(.3,.037),(.4,.030),(.5,.026),(.6,.022),(.7,.018)])
for n,a in(('1',m1),('10',m10),('20',m20)): print(n,'k=y*j',a[:,0]*a[:,1])
print('exponent 1bar',np.polyfit(np.log(m1[:,0]),np.log(m1[:,1]),1),' mixed/sep 1bar',m1[:,1]/s1[:,1],'10/1 at .5',1.98/.25)
print('challenge: 0.5% at 10 bar; at 30',1.5,'min load',.75)
# Fig A
f,a=fs.fig(7.2,4.1); j=np.linspace(.03,.72,300)
for d,c,mk,l,lx,ly in((m1,fs.PETROL,'o','1 bar',.115,1.42),(m10,fs.AMBER,'s','10 bar',.39,2.62),(m20,fs.INK,'^','20 bar',.60,3.15)):
    k=np.mean(d[:,0]*d[:,1]); a.plot(j,k/j,color=c,lw=1.4,alpha=.8); a.plot(d[:,0],d[:,1],mk,color=c,ms=7); a.text(lx,ly,l,color=fs.INK,fontsize=11)
a.axhline(2,color=fs.RED,ls='--',lw=1.5); a.text(.715,2.07,'trip limit, 2 %',color=fs.RED,ha='right',va='bottom',fontsize=10)
a.axhline(4,color=fs.RED,lw=1.5); a.text(.715,4.07,'flammable from about 4 %',color=fs.RED,ha='right',va='bottom',fontsize=10)
a.set(xlim=(0,.73),ylim=(0,4.5),xlabel='Current density, A/cm²',ylabel='Hydrogen in oxygen, vol %'); f.savefig('a1.png',dpi=200,bbox_inches='tight'); fs.save(f,'a1.svg')
# Fig B envelope
f,a=fs.fig(7.2,4.1); p=np.linspace(1,32,200); lim=y0/2*100*p/16; lf=y0/4*100*p/16
a.fill_between(p,0,lf,color=fs.RED,alpha=.30,lw=0); a.fill_between(p,lf,lim,color=fs.AMBER,alpha=.28,lw=0); a.fill_between(p,lim,100,color=fs.PETROL_L,alpha=.18,lw=0)
a.plot(p,lim,color=fs.AMBER); a.plot(p,lf,color=fs.RED)
a.text(8,62,'Safe to run steadily',ha='center',fontsize=11.5); a.text(31.4,37,'settles above 2 %: trip',ha='right',fontsize=10); a.text(31.4,11,'settles above 4 %: flammable',ha='right',fontsize=10)
a.plot([16,16],[0,100],color=fs.GREY,lw=1,ls=':'); a.plot([8],[15],'o',color=fs.INK,ms=7); a.plot([16],[30],'o',color=fs.INK,ms=7)
a.annotate('16 bar: 30 % load',(16,30),(17,72),arrowprops=dict(arrowstyle='-',color=fs.GREY),fontsize=10); a.annotate('8 bar: 15 % load',(8,15),(2.2,38),arrowprops=dict(arrowstyle='-',color=fs.GREY),fontsize=10)
a.set(xlim=(1,32),ylim=(0,100),xlabel='Operating pressure, bar',ylabel='Load, % of full current'); a.grid(False); f.savefig('a2.png',dpi=200,bbox_inches='tight'); fs.save(f,'a2.svg')
# Fig C drift
f,a=fs.fig(7.2,4.1); t=np.linspace(0,120,400)
for L,c,yy in((.5,fs.PETROL,1.28),(.3,fs.PETROL_L,2.08),(.2,fs.AMBER,3.05),(.1,fs.RED,None)):
    tau=G/(O2f*L)*60; ys=y0/L; y=ys-(ys-y0)*np.exp(-t/tau); a.plot(t,y,color=c)
    a.text(122 if yy else 98,(y[-1] if yy else 4.62),f'{int(L*100)} % load',color=fs.INK,va='center',fontsize=10)
a.axhline(2,color=fs.RED,ls='--',lw=1.3); a.axhline(4,color=fs.RED,lw=1.3)
a.text(119,2.07,'trip limit, 2 %',color=fs.RED,fontsize=10,va='bottom',ha='right'); a.text(1,4.07,'lower flammable limit, about 4 %',color=fs.RED,fontsize=10,va='bottom')
a.set(xlim=(0,120),ylim=(0,5),xlabel='Minutes after the load is cut from 100 %',ylabel='Hydrogen in oxygen at separator, vol %'); f.savefig('a3.png',dpi=200,bbox_inches='tight'); fs.save(f,'a3.svg')
