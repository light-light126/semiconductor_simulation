from pathlib import Path
from math import isfinite, log
import csv
def crossing(a,t):
    for x,y in zip(a,a[1:]):
        if x[8]<t<=y[8]:
            return x[6]+(y[6]-x[6])*log(t/x[8])/log(y[8]/x[8])
    return None
with open('07_summary.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('name points Id_at_Vg0_or_fixed_Vd1_A last_Vd last_Id_A V_1nA V_100nA V_1uA max_KCL_A'.split())
    for n,g in [('01_off',0),('02_btbt',0),('03_gate_neg',-.2),('04_gate_pos',.2),('05_gate',None),('06_refine',0)]:
        p=Path(n)
        out=p.with_suffix('.out').read_text(errors='replace')
        assert 'ATLAS> quit' in out and 'Cannot trap' not in out and not p.with_suffix('.err').stat().st_size
        a=[list(map(float,l.split()[1:])) for l in p.with_suffix('.log').read_text().splitlines() if l.startswith('d ')]
        assert all(len(r)==9 and all(map(isfinite,r)) and r[0]==0 and r[5]==0 and r[8]>0 for r in a)
        if g is None:
            assert len(a)==41 and all(r[6]==1 and abs(r[3]-(.5-.025*k))<1e-7 for k,r in enumerate(a))
            print('gate minimum V,A',min(a,key=lambda r:r[8])[3::5],'Vg=-0.5',a[-1][8])
            i=a[20][8];v=[None]*3
        else:
            assert all(r[3]==g for r in a) and all(0<y[6]-x[6]<.050001 for x,y in zip(a,a[1:]))
            assert a[0][6]==.05
            if n=='01_off':assert a[-1][6]==8
            else:assert 'Compliance reached' in out and a[-2][8]<1e-6<=a[-1][8]
            i=next(r[8] for r in a if r[6]==1)
            v=[crossing(a,t) for t in [1e-9,1e-7,1e-6]]
        row=[n,len(a),i,a[-1][6],a[-1][8],*v,max(abs(r[2]+r[5]+r[8]) for r in a)]
        print(*row);w.writerow(row)
xy={};pts=[]
for l in Path('06_refine.str').read_text().splitlines():
    r=l.split()
    if l.startswith('c '):xy[int(r[1])-1]=tuple(float(u)*1000 for u in r[2:4])
    if l.startswith('s '):j=r[2:].index('103')+3
    if l.startswith('n ') and r[3]=='1':pts.append((float(r[j]),xy[int(r[1])]))
print('Si max field V/cm, (x,y) nm',max(pts))
