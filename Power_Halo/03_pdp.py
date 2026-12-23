from pathlib import Path
import csv,math
def read(name,trans=True):
    p=Path(name+'.log')
    lines=p.read_text(errors='replace').splitlines()
    assert ('p 10 61 ' if trans else 'p 9 ')+'2 601 20 3 602 21 4 603 22' in [l.strip() for l in lines]
    assert not p.with_suffix('.err').stat().st_size and 'ATLAS> quit' in p.with_suffix('.out').read_text(errors='replace')
    data=[]
    for line in lines:
        if not line.startswith('d '): continue
        r=list(map(float,line.split()[1:]))
        if not trans:r.insert(0,0)
        assert len(r)==10 and all(map(math.isfinite,r))
        t,_,_,_,g,_,ig,v,o,i=r
        assert v==1 and abs(v-o-i*1e5)<1e-7
        data.append((t*1e12,g,o,i*1e6,ig*1e6))
    print(name,len(data))
    return data
dc=read('01_static',False)
assert all(abs(g-k*.05)<1e-7 for k,(_,g,*_) in enumerate(dc)) and len(dc)==21
for _,g,o,i,ig in dc[::20]:
    print('DC Vg,Vo, supply,R,device (uW)',g,o,i,(1-o)*i,o*i+g*ig)
def baseline(g):
    k=min(19,int(g*20))
    return dc[k][3]+(dc[k+1][3]-dc[k][3])*(g*20-k)
def measure(name,step,save=False):
    d=read(name)
    assert abs(d[-1][0]-120)<1e-6 and all(0<b[0]-a[0]<=step+.00001 for a,b in zip(d,d[1:]))
    def cross(col,s):
        for a,b in zip(d,d[1:]):
            if s*(a[col]-.5)<0<=s*(b[col]-.5):
                return a[0]+(.5-a[col])*(b[0]-a[0])/(b[col]-a[col])
        raise ValueError('missing crossing')
    hl=cross(2,-1)-cross(1,1)
    lh=cross(2,1)-cross(1,-1)
    delay=(hl+lh)/2
    print('HL LH mean ps',hl,lh,delay)
    x=[(0,*dc[0][1:])]+d
    rows=[]
    for t,g,o,i,ig in x:
        rows.append([t,g,o,i,g*ig,(1-o)*i,o*i+g*ig,baseline(g),i+g*ig-baseline(g)])
    def area(j):
        return sum((b[0]-a[0])*(b[j]+a[j])/2 for a,b in zip(rows,rows[1:]))
    supply,gate,resistor,device,base,dyn=map(area,range(3,9))
    assert abs(supply+gate-resistor-device)<1e-6
    print('aJ supply gate resistor device DCbaseline dynamic',supply,gate,resistor,device,base,dyn)
    power=(supply+gate)/120
    print('uW total dynamic',power,dyn/120,'PDP aJ',power*delay)
    if save:
        with open('02_power.csv','w',newline='') as f:
            w=csv.writer(f)
            w.writerow('ps Vg Vo supply_uW gate_uW resistor_uW device_uW DC_uW excess_uW'.split())
            w.writerows(rows)
    return power,delay
if __name__=='__main__':
    measure('../Transient_Halo/03_delay',.5)
    measure('02_dynamic',.25,True)
