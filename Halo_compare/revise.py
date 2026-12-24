from profile_data import *
from pathlib import Path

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
U=.025852
def vt(fn):
 a=np.array([list(map(float,l.split()[1:])) for l in open(fn+'.log') if l.startswith('d ')])
 return np.interp(-8,np.log10(a[:,8]),a[:,3])
v0=vt('ref_idvg')
def coef(d):
 return np.array([data(d+str(i))[:,7] for i in (375,400)])
low=coef('psi_low')
half=coef('half')
full=coef('psi_high')
z=np.linspace(20,60,401)
def score(P,v,vd,mode):
 u=(v-.375)/.025
 a=P[0]*(1-u)+P[1]*u
 if len(a)!=len(z):a=np.interp(z,x,a)
 return (min(a) if mode<2 else -U*np.log(np.trapezoid(np.exp(-a/U),z)))+(U*np.log(-np.expm1(-vd/U)) if mode else 0)
def run(label,L,H,vd=1):
 for mode in range(3):
  target=score(L,v0,.05,mode)
  a,b=.35,.41
  for _ in range(42):
   v=(a+b)/2
   if score(H,v,vd,mode)>target:b=v
   else:a=v
  print(label,mode,round(v,7),round((v0-v)*1000/(vd-.05),4))
def ideal(vd):
 a=U*np.log(1e20/1.45e10)
 return np.array([solve(v,a,a+vd)[1] for v in [.375,.4]])
run('paper',ideal(.05),ideal(1))
run('project',low,low+(half-low)*.95/.45)
run('actual',low,full)
print(v0,vt('ref_idvg_1V'),vt('half'))
def F(v):return U*np.log(-np.expm1(-v/U))
def D(P,v):return score(P,v,1,2)-F(1)
vm=vt('half')
def predict(P,vd):
 B=low+(half-low)*((vd-.05)/.45)
 target=D(low,v0)+F(.05)
 a,b=.35,.41
 for _ in range(45):
  v=(a+b)/2
  if D(low,v)+P*(D(B,v)-D(low,v))+F(vd)>target:b=v
  else:a=v
 return v
P=(D(low,v0)-D(low,vm)+F(.05)-F(.5))/(D(half,vm)-D(low,vm))
print('alpha',P,'half',predict(P,.5))
for r in [1,P]:
 v=predict(r,1)
 print(v,(v0-v)*1000/.95,100*((v0-v)/(v0-vt('ref_idvg_1V'))-1))
with open('DIBL_check.csv','w') as f:
 w=csv.writer(f);w.writerow(['Vds','Vth_ref','Vth_model','DIBL_ref','DIBL_model','error_percent'])
 for vd,n in [(.25,'check25'),(.5,'half'),(.75,'check75'),(1,'ref_idvg_1V')]:
  v=predict(P,vd);t=vt(n)
  row=[vd,t,v,(v0-t)*1000/(vd-.05),(v0-v)*1000/(vd-.05),100*abs((v0-v)/(v0-t)-1)]
  print(np.round(row,6));w.writerow(row)
