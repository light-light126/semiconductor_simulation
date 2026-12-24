from profile_data import *
from pathlib import Path
import matplotlib.pyplot as plt
import csv
import os
os.chdir(Path(__file__).parent)
def data(n):
 p=np.array(sorted(profile(n)))
 return p[(p[:,0]>=19.999)&(p[:,0]<=60.001)]
p=data('ref_08_eq')
x=p[:,0]
k=np.sqrt(2/(3*8**2*np.log(10/8)))
print(k,1/k)
def solve(v,a,b,N=400):
 z=np.linspace(20,60,N+1)
 h=40/N
 Q=1.602176634e-19*np.interp(z,x,-p[:,1])*1e-12/(11.7*8.8541878128e-12)
 rhs=(k*k*(v+.06)-Q[1:-1])*h*h
 rhs[0]+=a;rhs[-1]+=b
 diag=np.full(N-1,2+(k*h)**2)
 for j in range(1,N-1):
  diag[j]-=1/diag[j-1];rhs[j]+=rhs[j-1]/diag[j-1]
 for j in range(N-2,-1,-1):rhs[j]=(rhs[j]+(rhs[j+1] if j<N-2 else 0))/diag[j]
 return z,np.r_[a,rhs,b]
fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
rows=[]; curves=[];m={}
for ax,(name,vd) in zip(axs,[('low',.05),('high',1)]):
 for vg in [200,225,375,400]:
  y=data('psi_'+name+str(vg))[:,7]
  vals=[min(y)]
  if vg==200:ax.plot(x,y,'o',ms=4,label='ATLAS',color='#192c4b')
  for mode,(a,b) in enumerate([(.025852*np.log(1e20/1.45e10),.025852*np.log(1e20/1.45e10)+vd),(y[0],y[-1])]):
   z,u=solve(vg/1000,a,b)
   t=np.interp(x,z,u);err=t-y
   vals.append(min(u))
   rows.append([vd,vg/1000,mode,min(y),min(u),1000*(min(u)-min(y)),1000*np.sqrt(np.mean(err**2)),z[u.argmin()],x[y.argmin()]])
   curves.extend(zip([vd]*len(x),[vg/1000]*len(x),[mode]*len(x),x,y,t))
   if vg==200:ax.plot(z,u,label=['Ideal S/D','ATLAS endpoints'][mode],color=['#cc602a','#008782'][mode])
  m[name,vg]=np.array(vals)
 ax.set(title=f'VDS = {vd} V    |    VGS = 0.20 V',xlabel='Depth (nm)',ylabel='Surface potential (V)')
 ax.legend();ax.grid(alpha=.2)
fig.savefig('potential.png',dpi=180)
for file,head,body in [('psi_metrics','Vds Vgs mode ATLAS_min_V model_min_V delta_mV RMSE_mV model_y_nm ATLAS_y_nm',rows),('psi_curves','Vds Vgs mode depth_nm ATLAS_V model_V',curves)]:
 with open(file+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(body)
print(np.round(rows,4))
for name in ['low','high']:
 print('SS',name,59.53*.025/(m[name,225]-m[name,200]))
s=(m['high',400]-m['high',375])/.025
th=.375+(m['low',375]+(.3929008-.375)*(m['low',400]-m['low',375])/.025-m['high',375])/s
print('th',th,'DIBL',(.3929008-th)*1000/.95)
for fn in ['ref_idvg','ref_idvg_1V']:
 a=np.array([list(map(float,l.split()[1:])) for l in open(fn+'.log') if l.startswith('d ')])
 print(25/np.log10(a[9,8]/a[8,8]))
for n in [200,400,800]:
 print(n,[solve(.2,.585,.585+v,n)[1].min() for v in [.05,1]])
