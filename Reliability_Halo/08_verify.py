from pathlib import Path
from math import isfinite, log10
import csv
def read(n,k):
    path=Path(n+'.log')
    deck=n.removesuffix('_return')
    out=Path(deck+'.out').read_text(errors='replace')
    assert 'ATLAS> quit' in out and not Path(deck+'.err').stat().st_size and 'Cannot trap' not in out
    lines=path.read_text(errors='replace').splitlines()
    a=[list(map(float,l.split()[1:])) for l in lines if l.startswith('d ')]
    assert all(len(r)==k and all(map(isfinite,r)) for r in a)
    assert any(l.startswith('f 3 "source" "gate" "drain"') for l in lines)
    if k==11:
        assert any(l.startswith('o 1 Fmid') for l in lines)
        bad=[r for r in a if not 0<=r[10]<=1]
        if bad:
            print('WARNING raw ramp overshoot',n,len(bad),'max',max(r[10] for r in bad))
            assert all(1e-9<r[0]<11e-9 and r[10]>1 for r in bad)
    print(n,len(a),'max KCL residual A',max(abs(sum(r[(2 if k==9 else 3):10:3])) for r in a))
    return a
def interp(a,x,y,t):
    for u,v in zip(a,a[1:]):
        if (u[x]-t)*(v[x]-t)<=0 and u[x]!=v[x]:
            return u[y]+(v[y]-u[y])*(t-u[x])/(v[x]-u[x])
    raise ValueError(t)
with open('08_dc.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('case Vth_V shift_mV Ion_uA loss_pct SS_mV_dec gm_peak_uS Id0_A'.split())
    for n in ['01_fresh','02_q5','03_q10','04_traps']:
        a=read(n,9)
        assert len(a)==41 and all(abs(r[3]-.025*i)<1e-6 and r[6]==1 and r[8]>0 and r[0]==0 for i,r in enumerate(a))
        b=[(r[3],log10(r[8])) for r in a]
        vt=interp(b,1,0,-7);ion=a[-1][8]*1e6
        if n=='01_fresh':v0=vt;i0=ion
        ss=500*(interp(b,1,0,-8)-interp(b,1,0,-10))
        gm=max((v[8]-u[8])/(v[3]-u[3]) for u,v in zip(a,a[1:]))*1e6
        w.writerow([n,vt,(vt-v0)*1000,ion,100*(1-ion/i0),ss,gm,a[0][8]])
with open('08_pulse.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('case initial_pA stress_uA read_10ns_pA read_1us_pA final_pA initial_F stress_F final_F half_recovery_us'.split())
    for n in ['05_pulse','06_control','07_fine']:
        k=10 if n=='06_control' else 11
        a=read(n,k);b=read(n+'_return',k)
        assert all(u[0]<v[0] for u,v in zip(a+b,(a+b)[1:]))
        assert all(r[1]==0 and r[7]==.05 for r in a+b)
        assert a[0][4]==b[-1][4]==.25 and a[-1][4]==1 and a[-1][0]==1e-6 and b[-1][0]==11e-6
        post=[r for r in b if r[0]>=1.01e-6 and abs(r[4]-.25)<1e-7]
        z=[n,a[0][9]*1e12,a[-1][9]*1e6,interp(post,0,9,1.02e-6)*1e12,interp(post,0,9,2.01e-6)*1e12,b[-1][9]*1e12]
        if k==11:
            mid=(a[0][10]+a[-1][10])/2
            z.extend([a[0][10],a[-1][10],b[-1][10],(interp(post,10,0,mid)-1.01e-6)*1e6])
        else:z+=['']*4
        w.writerow(z)

