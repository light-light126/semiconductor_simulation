from pathlib import Path
import csv,math,importlib,runpy
names=importlib.import_module('07_profiles').names
def at(a,i):
    for u,v in zip(a,a[1:]):
        if u[8]<=i<=v[8]:
            return u[3]+(v[3]-u[3])*math.log(i/u[8])/math.log(v[8]/u[8])
    raise ValueError(i)
results=[]
with open('08_metrics.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('case Vd Vth_V shift_mV I_at_Vg1_uA reduction_pct SS_mV_dec peak_gm_uS Ioff_A KCL_max_A'.split())
    for j,n in enumerate(names):
        vd=1 if j in (2,3) else .05
        out=Path(n+'.out').read_text(errors='replace')
        assert 'ATLAS> quit' in out and not Path(n+'.err').stat().st_size
        assert not any(s in out.lower() for s in ('cannot trap','aborted','error:','warning:'))
        assert ('BQPn' in out)==(j not in (0,2))
        a=[list(map(float,l.split()[1:])) for l in Path(n+'.log').read_text().splitlines() if l.startswith('d ')]
        assert len(a)==41 and all(len(r)==9 and all(map(math.isfinite,r)) and r[0]==0 and abs(r[3]-.025*k)<1e-6 and r[6]==vd and r[8]>0 for k,r in enumerate(a))
        assert all(x[8]<y[8] for x,y in zip(a,a[1:]))
        for suffix,k in [('mid',20),('on',40)]:
            b=next(list(map(float,l.split()[1:])) for l in Path(n+'_'+suffix+'.str').read_text().splitlines() if l.startswith('d '))
            assert b[3]==a[k][3] and b[6]==vd and abs(b[8]/a[k][8]-1)<1e-5
        vt=at(a,1e-7);ion=a[-1][8]*1e6;results.append((vt,ion))
        ref=results[0 if vd<1 else 2]
        gm=max((v[8]-u[8])/.025 for u,v in zip(a,a[1:]))*1e6
        row=[n,vd,vt,(vt-ref[0])*1000,ion,(1-ion/ref[1])*100,500*(at(a,1e-8)-at(a,1e-10)),gm,a[0][8],max(abs(r[2]+r[5]+r[8]) for r in a)]
        w.writerow(row);print(*row)
for j in (0,1):print('DIBL mV/V',names[j],1000*(results[j][0]-results[j+2][0])/.95)
runpy.run_path('07_profiles.py',run_name='__main__')
