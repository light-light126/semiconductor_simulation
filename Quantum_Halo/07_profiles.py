from pathlib import Path
import math,csv
def radial(path):
    coords={};a=[]
    for l in Path(path).read_text().splitlines():
        r=l.split()
        if l.startswith('c '): coords[int(r[1])-1]=[float(x)*1e3 for x in r[2:4]]
        elif l.startswith('s '): idx=r[2:].index('106')+3
        elif l.startswith('n ') and r[2:4]==['3','1']:
            x,y=coords[int(r[1])]
            if abs(y-40)<1e-6 and x<8.00001:a.append((x,float(r[idx])))
    a.sort()
    assert a[0][0]==0 and abs(a[-1][0]-8)<1e-6 and all(n>0 for x,n in a)
    return a

names=['01_classic_low','02_bqp_low','03_classic_high','04_bqp_high','05_gamma08','06_gamma12']
def moment(a,k):
    # Integrate piecewise-linear n(r) times r**k, r in nm.
    total=0
    for (x,y),(u,v) in zip(a,a[1:]):
        m=(v-y)/(u-x)
        total+=(y-m*x)*(u**(k+1)-x**(k+1))/(k+1)+m*(u**(k+2)-x**(k+2))/(k+2)
    return total
if __name__=='__main__':
    with open('07_profiles.csv','w',newline='') as f,open('07_centroids.csv','w',newline='') as h:
        w=csv.writer(f);q=csv.writer(h)
        w.writerow(['case','r_nm','n_cm-3'])
        q.writerow(['case','n_surface_cm-3','peak_radius_nm','peak_cm-3','mean_depth_nm','electrons_per_nm'])
        for name in names:
            for state in ('mid','on'):
                tag=name+'_'+state
                a=radial(tag+'.str')
                w.writerows((tag,*row) for row in a)
                peak=max(a,key=lambda r:r[1])
                row=[tag,a[-1][1],*peak,8-moment(a,2)/moment(a,1),2*math.pi*moment(a,1)*1e-21]
                q.writerow(row);print(*row)
                if name in names[:2]:
                    method='Classic' if name==names[0] else 'BQP'
                    vg='0.5' if state=='mid' else '1.0'
                    with open('07_'+method+'_'+state+'.dat','w') as p:
                        print('Electron density at y=40 nm, Vd=0.05 V, Vg='+vg+' V',file=p)
                        print(len(a),2,2,file=p)
                        print('Radius (nm)\nElectron density (cm-3)',file=p)
                        for r,n in a:print(r,n,file=p)

