from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os,csv
os.chdir(Path(__file__).parent)
def read(tag,n,count):
    d=np.array([list(map(float,l.split()[1:])) for l in open(tag+'_'+n+'.log') if l.startswith('d ')])
    assert len(d)==count,(n,len(d))
    return d.T
def crossing(x,y,v):
    i=np.flatnonzero((y[1:]-v)*(y[:-1]-v)<=0)
    if not len(i):return np.nan
    i=i[0]
    return x[i]+(x[i+1]-x[i])*(v-y[i])/(y[i+1]-y[i])
fig,axs=plt.subplots(2,3,figsize=(13,7),layout='constrained')
a,b,c,d,e,g=axs.flat
rows=[]
fig2,(left,right)=plt.subplots(1,2,figsize=(10,4),layout="constrained")
for tag,label,color in [('ref','Halo','#106588'),('nh','No Halo','#d45b22')]:
    kw=dict(color=color,label=label,lw=2)
    vths=[]
    for n,vd,axis in [('idvg',.05,a),('idvg_1V',1,b)]:
        z=read(tag,n,41)
        v,i=z[3],abs(z[8])
        assert np.allclose(v,np.linspace(0,1,41)) and np.allclose(z[6],vd)
        vths.append(crossing(v,np.log10(i),-8))
        axis.semilogy(v,i,**kw)
        window=(v>=.1)&(v<=.3)
        print(tag,n,vths[-1],i[0],i[-1],1000/np.polyfit(v[window],np.log10(i[window]),1)[0])
    ss=1000*(crossing(v,np.log10(i),-8)-crossing(v,np.log10(i),-9))
    same=np.interp(vths[1]+.5,v,i)*1e6
    left.plot(v-vths[1],i*1e6,**kw)
    gm=np.gradient(i,v)
    c.plot(v,i*1e6,**kw)
    d.plot(v,gm*1e6,**kw)
    cv=read(tag,'cv_1V_1MHz',41)
    assert np.allclose(cv[3],v) and np.allclose(cv[5],1)
    cap=abs(cv[16])*1e18
    e.plot(v,cap,**kw)
    ac=read(tag,'cf_1V',71)
    f=ac[0]
    assert np.allclose(ac[3],1) and np.allclose(ac[5],1)
    h=20*np.log10(abs((ac[17]+2j*np.pi*f*ac[18])/(ac[15]+2j*np.pi*f*ac[16])))
    den=4*(ac[15]*ac[23]-ac[17]*ac[21])
    u=((ac[17]-ac[21])**2+(2*np.pi*f*(ac[18]-ac[22]))**2)/np.where(den>0,den,np.nan)
    ud=10*np.log10(u)
    fm=10**crossing(np.log10(f),ud,0)/1e12
    print('U',ud[58:],fm)
    np.savetxt(tag+'_gain.csv',np.column_stack((f,h,ud,den)),delimiter=',',header='Hz,h21_dB,U_dB,U_denominator',comments='')
    ft=10**crossing(np.log10(f),h,0)/1e9
    g.semilogx(f/1e9,h,**kw)
    av=20*np.log10(abs(cv[17,-1]/cv[23,-1]))
    rows.append([label,*vths,1000*(vths[0]-vths[1])/.95,i[0],i[-1],i[-1]/i[0],gm[-1]*1e6,cap[-1],ft,av,ss,same,fm])
    right.semilogx(f/1e12,ud,**kw)
    z0=read(tag,'idvg',41)
    vd=read(tag,'idvd',41)
    cv0=read(tag,'cv_005V_1MHz',41)
    assert np.allclose(vd[6],v) and np.allclose(cv0[3],v)
    np.savetxt(tag+'_curves.csv',np.column_stack((v,z0[8],i,v-vths[1],gm,cap,cv0[16]*(-1e18),v,vd[8])),delimiter=',',header='Vgs_V,Id_50mV_A,Id_1V_A,Vov_1V_V,gm_S,Cgg_1V_aF,Cgg_50mV_aF,Vds_V,Id_at_Vgs1V_A',comments='')
left.set(xlim=(0,.6),ylim=(0,19),xlabel="Gate overdrive (V)",ylabel="Drain current (µA)",title="Equal overdrive at VDS = 1 V")
left.axvline(.5,color="grey",ls=":")
right.set(xlim=(.5,3),ylim=(-15,15),xlabel="Frequency (THz)",ylabel="Mason U (dB)",title="Unilateral power gain")
right.set_xticks([.5,1,1.5,2,3],labels=["0.5","1","1.5","2","3"])
right.minorticks_off()
right.axhline(0,color="grey",ls=":")
for ax in (left,right):
    ax.legend()
    ax.grid(alpha=.2)
fig2.savefig("overdrive.png",dpi=165)
with open('metrics.csv','w',newline='') as file:
    w=csv.writer(file)
    w.writerow('case Vth_50mV_V Vth_1V_V DIBL_mV_V Ioff_A Ion_A ratio gm_uS Cgg_aF fT_GHz Av_dB SS_1to10nA_mV_dec Id_Vov0.5_uA fmax_local_THz'.split())
    w.writerows(rows)
for ax in (a,b):ax.axhline(1e-8,ls=':',color='grey')
g.axhline(0,ls=':',color='grey')
for ax,title,unit in zip(axs.flat,['Transfer at 0.05 V','Transfer at 1 V','Drive current','Transconductance','Gate capacitance at 1 MHz','Short-circuit current gain'],['Drain current (A)','Drain current (A)','Drain current (µA)','gm (µS)','|Cgg| (aF)','|h21| (dB)']):
    ax.set(title=title,ylabel=unit,xlabel='Frequency (GHz)' if ax is g else 'Gate voltage (V)')
    ax.grid(alpha=.18)
    ax.spines[['top','right']].set_visible(False)
a.legend()
fig.suptitle('Vertical GAAFET  |  Source-side boron implant comparison    •    VDS = 1 V unless marked',fontsize=14)
fig.savefig('comparison.png',dpi=180)
