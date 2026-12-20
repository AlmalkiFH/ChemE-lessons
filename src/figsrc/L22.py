import sys, numpy as np
sys.path.insert(0,'/home/claude/cheme-lessons/tools'); import figstyle as fs
from L22_calc import pv, MM
import matplotlib.pyplot as plt, matplotlib.ticker as mt
def out(f,n): f.savefig(f'a{n}.png',dpi=200,bbox_inches='tight'); fs.save(f,f'a{n}.svg')
# Fig 2: inside an ejector (shape illustrative; end points are the published survey values)
fs.apply(); f,(b,a)=plt.subplots(2,1,figsize=(7.2,5.2),gridspec_kw={'height_ratios':[1,2.6]},sharex=True)
b.axis('off'); b.set_ylim(-1.25,1.5)
xo=[0,3.2,5.2,6.6,10]; h=[.95,.95,.38,.38,.85]
b.fill_between(xo,h,[-v for v in h],color='#EEF3F4'); b.plot(xo,h,color=fs.INK,lw=1.8); b.plot(xo,[-v for v in h],color=fs.INK,lw=1.8)
xn=[0,.6,1.1,2.1]; hn=[.34,.34,.12,.3]; b.fill_between(xn,hn,[-v for v in hn],color='#E9B89F'); b.plot(xn,hn,color='#a34a28',lw=1.4); b.plot(xn,[-v for v in hn],color='#a34a28',lw=1.4)
b.annotate('',(4.6,0),(2.2,0),arrowprops=dict(arrowstyle='-|>',color='#a34a28',lw=2))
for x,t in((1.05,'steam nozzle'),(4.05,'mixing'),(5.9,'throat'),(8.4,'diffuser')): b.text(x,1.12,t,ha='center',fontsize=10.5,color=fs.GREY)
x1=np.array([2.1,3.2,4.4,5.6,5.85,6.6,8,10]); y1=np.array([22,27,30,34,80,92,104,111])
x2=np.array([2.1,3.2,4.4,5.6,6.6,8,10]); y2=np.array([67,69,75,86,98,117,128])
from scipy.interpolate import PchipInterpolator as P
g=np.linspace(2.1,10,600); a.plot(g,P(x1,y1)(g),color=fs.PETROL); a.plot(g,P(x2,y2)(g),color=fs.RED,ls='--')
a.set(ylim=(0,145),xlim=(0,10),ylabel='Pressure, mbar absolute',xlabel='Distance along the ejector'); a.set_xticks([])
a.text(4.1,12,'healthy: gas enters at 27',color=fs.PETROL,ha='center'); a.text(3.1,90,'broken: gas enters at 67',color=fs.RED,ha='center')
a.annotate('shock: pressure\njumps here',(5.78,58),(7.0,42),fontsize=10.5,arrowprops=dict(arrowstyle='->',color=fs.GREY),va='center')
a.text(9.9,86,'leaves at 111',color=fs.PETROL,ha='right'); a.text(9.0,132,'leaves at 128',color=fs.RED,ha='right')
out(f,1)
# Fig 3: survey points
f,a=fs.fig(7.2,4.2)
a.axvspan(111,150,color='#F6E3DF',lw=0); a.axvline(111,color=fs.RED,lw=1.4,ls='--')
a.plot([85,111],[27,27],color=fs.PETROL,lw=3)
a.plot([111],[27],'o',color=fs.PETROL,ms=9); a.plot([128,136,144],[67,83,75],'s',color=fs.RED,ms=9); a.plot([107],[40],'D',color=fs.AMBER,ms=9)
a.set(xlim=(85,150),ylim=(0,100),xlabel='Pressure at the first ejector’s outlet, mbar absolute',ylabel='Pressure at its inlet, mbar absolute')
a.text(87,17,'design: inlet holds at 27',color=fs.PETROL); a.text(106,47,'too much load',color='#9a5a16',ha='right')
a.text(130.5,52,'three broken systems',color=fs.RED,ha='center'); a.text(112.5,6,'above its limit',color=fs.RED); a.text(109.5,92,'limit 111',color=fs.RED,ha='right')
out(f,2)
# Fig 4: steam carried by gas
f,a=fs.fig(7.2,4.0); t=np.linspace(29,43,200); w=np.array([18.015/28.97*pv(x)/(105-pv(x)) for x in t])
a.plot(t,w,color=fs.PETROL)
for x,l in((35,'0.7'),(38,'1.1'),(41,'1.8')):
    y=18.015/28.97*pv(x)/(105-pv(x)); a.plot([x],[y],'o',color=fs.RED,ms=8); a.text(x-.3,y+.12,l,ha='right',fontsize=11.5,color=fs.RED); print(x,y)
a.set(xlim=(29,43),ylim=(0,3),xlabel='Temperature of the gas leaving the condenser, °C',ylabel='Steam carried, kg per kg of air')
out(f,3)
