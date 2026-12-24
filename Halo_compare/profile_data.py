import numpy as np
def profile(file):
 c=[]
 for l in open(file+'.str'):
  if l.startswith('c '):c.append(np.array(l.split()[2:4],float)*1000)
  if l.startswith('n '):
   a=l.split()
   x,y=c[int(a[1])]
   if a[2]=='3' and abs(x-8)<.01 and 18<=y<=62:yield [y,*map(float,a[4:])]
if __name__=='__main__':
 p=np.array(sorted(profile('ref_08_eq')))
 print(p.shape,p[10]);print(p[::4,:9])
