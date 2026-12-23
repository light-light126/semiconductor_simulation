from pathlib import Path
from math import isfinite
def cross(col,val,start,sign):
    for a,b in zip(rows,rows[1:]):
        if b[0]>=start and sign*(a[col]-val)<0<=sign*(b[col]-val):
            return a[0]+(b[0]-a[0])*(val-a[col])/(b[col]-a[col])
    raise ValueError((col,val,start))
for i,name in enumerate(['01_turn_on','02_turn_off','03_delay','04_gate_charge']):
    p=Path(name+'.log')
    if not p.exists(): continue
    lines=p.read_text(encoding='ascii',errors='replace').splitlines()
    assert any(l.split()=='p 10 61 2 601 20 3 602 21 4 603 22'.split() for l in lines)
    rows=[list(map(float,l.split()[1:])) for l in lines if l.startswith('d ')]
    for r in rows:
        assert len(r)==10 and all(map(isfinite,r))
        r[0]*=1e12
    assert all(0<b[0]-a[0]<0.501 for a,b in zip(rows,rows[1:]))
    print(name,len(rows),'end ps',rows[-1][0])
    if abs(rows[-1][0]-[40,40,120,80][i])>1e-5: print('unfinished');continue
    assert p.with_suffix('.err').stat().st_size==0
    assert max(abs(r[4]-r[5]) for r in rows)<1e-6
    if i!=2: assert all(abs(r[8]-1)<1e-6 for r in rows)
    if i<2:
        lo,hi=sorted([rows[0][9],rows[-1][9]])
        s=1-2*i
        v=cross(4,0.1 if not i else 0.9,2,s)
        a,b=[cross(9,lo+x*(hi-lo),2,s) for x in ([.1,.9] if not i else [.9,.1])]
        print('Id low high A',lo,hi,'Vg start, Id first/last, delay, edge, total ps',v,a,b,a-v,b-a,b-v)
        print('Id min max',min(r[9] for r in rows),max(r[9] for r in rows))
    elif i==2:
        print('drain columns at 60 ps',min(rows,key=lambda r:abs(r[0]-60))[7:])
        print('R residual V',max(abs(1-r[8]-1e5*r[9]) for r in rows))
        for start,s in [(2,1),(60,-1)]:
            a=cross(4,.5,start,s)
            b=cross(8,.5,start,-s)
            print('input output delay ps',a,b,b-a)
    else:
        q=0
        with open('05_charge.csv','w') as f:
            print('time_ps,Vg_V,Ig_A,Q_aC',file=f)
            for a,b in zip(rows,rows[1:]):
                q+=(b[0]-a[0])*(a[6]+b[6])*5e5
                print(b[0],b[4],b[6],q,sep=',',file=f)
                if abs(b[0]-40)<1e-6: up=q
        print('charge discharge net aC',up,q-up,q)
