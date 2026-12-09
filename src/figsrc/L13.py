import sys, json, math
sys.path.insert(0,'/home/claude/cheme-lessons/tools')
import figstyle as fs
import numpy as np
PSI=0.0689476  # bar per psi
F2C=lambda f:(f-32)*5/9
R=8.314
out={}
# Tesoro (CSB): design 504 F, 291 psia H2; CSB limit 400 F, 50 psia
out['tes_T_C']=F2C(504); out['tes_pH2_bar']=291*PSI
out['csb_T_C']=F2C(400); out['csb_pH2_bar']=50*PSI
out['ratio_p']=291/50; out['ratio_sq']=(291/50)**2
out['dT_120F_K']=120*5/9
out['hours_38y']=333108/8766
# illustrative Arrhenius
E_ill=100e3; T=out['tes_T_C']+273.15
out['doubling_K']=math.log(2)*R*T**2/E_ill
T2=T-out['dT_120F_K']
out['rate_ratio_67K']=math.exp(-E_ill/R*(1/T2-1/T))
# time scaling: if life ~ 1/rate, a 20-y curve point moved 67 K colder ->
out['life_67K_y']=20/out['rate_ratio_67K']
# scenario E-201 (illustrative)
P=33.0; y=0.80
out['scn_pH2_bar']=y*P; out['scn_pH2_psia']=y*P/PSI
out['scn_T_C']=240; out['scn_T_F']=240*9/5+32
out['scn_ratio_sq']=(y*P/(50*PSI))**2
# purity drop to 0.70 / pressure
out['scn_pH2_070']=0.70*P
out['scn_sq_drop']=(0.70/0.80)**2
for k,v in out.items(): print(f"{k:16s} {v:.3f}")
json.dump(out,open('numbers.json','w'),indent=1)

# FIG att0: square law
f,ax=fs.fig(7.2,4.0)
p=np.linspace(0,30,300); r=p/out['csb_pH2_bar']
ax.plot(p,r,color=fs.GREY,label='Hydrogen partial pressure (× the 50 psia level)')
ax.plot(p,r**2,color=fs.PETROL,label='Methane driving pressure, square law (× its value at 50 psia)')
for pp,lab,c in [(out['csb_pH2_bar'],'CSB limit\n50 psia (3.4 bar)',fs.AMBER),(out['tes_pH2_bar'],'Tesoro design\n291 psia (20.1 bar)',fs.RED)]:
    ax.axvline(pp,color=c,ls='--',lw=1.4)
    ax.annotate(lab,(pp,(pp/out['csb_pH2_bar'])**2),xytext=(pp+0.6,(pp/out['csb_pH2_bar'])**2+8),fontsize=10,color=c)
ax.plot([out['tes_pH2_bar']],[out['ratio_sq']],'o',color=fs.RED)
ax.set_xlabel('Hydrogen partial pressure, bar a'); ax.set_ylabel('Relative to the value at 50 psia')
ax.set_xlim(0,30); ax.set_ylim(0,80); ax.legend(loc='upper left',fontsize=9.5)
fs.save(f,'L13-att0.svg'); 
# FIG att1: map
f,ax=fs.fig(7.2,4.2)
ax.add_patch(__import__('matplotlib.patches',fromlist=['x']).Rectangle((out['csb_T_C'],out['csb_pH2_bar']),400-out['csb_T_C'],40,color=fs.RED,alpha=0.10,lw=0))
ax.axvline(out['csb_T_C'],color=fs.RED,lw=1.4); ax.axhline(out['csb_pH2_bar'],color=fs.RED,lw=1.4)
ax.text(282,9.5,'CSB 2014/2016: no carbon steel\nabove 400 °F (204 °C) and\n50 psia (3.4 bar) hydrogen',color=fs.RED,fontsize=10,va='top')
ax.plot(out['tes_T_C'],out['tes_pH2_bar'],'o',color=fs.INK,ms=8)
ax.annotate('Tesoro E-6600E design basis\n504 °F (262 °C), 291 psia (20.1 bar)',(out['tes_T_C'],out['tes_pH2_bar']),xytext=(272,25),fontsize=10,arrowprops=dict(arrowstyle='-',color=fs.GREY))
ax.plot(240,out['scn_pH2_bar'],'s',color=fs.PETROL,ms=8)
ax.annotate('E-201 (illustrative scenario)\n240 °C, 26.4 bar',(240,out['scn_pH2_bar']),xytext=(105,21),fontsize=10,color=fs.PETROL,arrowprops=dict(arrowstyle='-',color=fs.PETROL))
ax.set_xlim(100,400); ax.set_ylim(0,35)
ax.set_xlabel('Temperature, °C'); ax.set_ylabel('Hydrogen partial pressure, bar a')
fs.save(f,'L13-att2.svg')
# FIG att2: Arrhenius illustrative
f,ax=fs.fig(7.2,3.9)
Tc=np.linspace(150,300,300); rel=np.exp(-E_ill/R*(1/(Tc+273.15)-1/T))
ax.semilogy(Tc,rel,color=fs.PETROL)
ax.axvline(out['tes_T_C'],color=fs.INK,ls='--',lw=1.2); ax.axvline(out['tes_T_C']-out['dT_120F_K'],color=fs.AMBER,ls='--',lw=1.2)
ax.annotate('reference: 262 °C = 1',(out['tes_T_C'],1),xytext=(266,0.25),fontsize=10)
ax.annotate(f"67 K colder:\nabout 1/{1/out['rate_ratio_67K']:.0f} of the rate",(out['tes_T_C']-out['dT_120F_K'],out['rate_ratio_67K']),xytext=(150,0.15),fontsize=10,color=fs.AMBER,arrowprops=dict(arrowstyle='-',color=fs.AMBER))
ax.plot(out['tes_T_C']-out['dT_120F_K'],out['rate_ratio_67K'],'o',color=fs.AMBER)
ax.set_xlabel('Metal temperature, °C'); ax.set_ylabel('Relative rate (log scale)')
ax.set_title('Illustrative thermally activated rate, activation energy 100 kJ/mol',fontsize=10.5)
fs.save(f,'L13-att1.svg')
