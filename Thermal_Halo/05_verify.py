from pathlib import Path
import math,csv
def read(n,t,hot=False):
    p=Path(n+'.log')
    out=p.with_suffix('.out').read_text(errors='replace')
    assert 'ATLAS> quit' in out and not p.with_suffix('.err').stat().st_size
    lines=p.read_text(errors='replace').splitlines()
    assert any(l.startswith('z ') and float(l.split()[-1])==t for l in lines)
    a=[list(map(float,l.split()[1:])) for l in lines if l.startswith('d ')]
    assert all(len(r)==(12 if hot else 9) and all(map(math.isfinite,r)) and r[0]==0 for r in a)
    print(n,len(a),'max KCL residual A',max(abs(r[2]+r[5]+r[8]) for r in a))
    return a
def cross(a,i):
    for x,y in zip(a,a[1:]):
        if 0<x[8]<=i<=y[8]:
            return x[3]+(y[3]-x[3])*math.log(i/x[8])/math.log(y[8]/x[8])
    raise ValueError(i)
def peak(n):
    xy={}; pts=[]
    for l in Path(n+'.str').read_text(errors='replace').splitlines():
        if l.startswith('c '):
            _,k,x,y,_=l.split()
            xy[int(k)-1]=float(x)*1000,float(y)*1000
        if l.startswith('s '): idx=l.split()[2:].index('124')+3
        if l.startswith('n '):
            r=l.split()
            pts.append((float(r[idx]),*xy[int(r[1])],r[2],r[3]))
    print('max K,x_nm,y_nm,region,material',max(pts),'min',min(pts))
    return max(pts)[0]
with open('05_temperature.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('K Ioff_A Ion_uA Vth_V SS_mV_dec off_residual_A'.split())
    for t in [250,300,350,400]:
        a=read('01_idvg_%dK'%t,t)
        assert len(a)==41 and all(abs(r[3]-k*.025)<1e-6 and r[6]==1 for k,r in enumerate(a))
        y=[t,a[0][8],a[-1][8]*1e6,cross(a,1e-7),500*(cross(a,1e-8)-cross(a,1e-10)),abs(a[0][2]+a[0][8])]
        print(y);w.writerow(y)
        if t==300: ref=a[-1][8]
base=read('02_isothermal',300)
assert abs(base[-1][8]/ref-1)<1e-4
with open('05_heat.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('case Vd_V Iiso_uA Ihot_uA Tmax_K Tmid_K Tfoot_K P_uW rise_K reduction_pct Rth_K_W'.split())
    for n in ['03_selfheat','04_drain_sink']:
        a=read(n,300,True)
        assert len(a)==len(base)==22 and abs(peak(n)-a[-1][9])<.001
        for x,r,v in zip(base,a,[0,.025]+[k*.05 for k in range(1,21)]):
            assert x[3]==r[3]==1 and abs(x[6]-v)<1e-6 and abs(r[6]-v)<1e-6
            assert r[9]>=max(r[10:])-.001 and r[9]>=299.999
            p=v*r[8];dt=r[9]-300
            y=[n,v,x[8]*1e6,r[8]*1e6,*r[9:],p*1e6,dt,100*(1-r[8]/x[8]) if v else '',dt/p if v else '']
            w.writerow(y)
        print(y)
