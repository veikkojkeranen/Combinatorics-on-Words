import numpy as np, random
from field import prefix, load, zrow
def count_sq(w, nmax=60):
    P=prefix(w); c=0
    for n in range(2,min(nmax,len(w)//2-1)+1):
        z,D=zrow(P,n); c+=int(np.all(D==0,axis=1).sum())
    return c
D='../research_4to3/data/'
w=load(D+'len25379.txt'); random.seed(5)
r=''.join(random.choice('abc') for _ in range(len(w)))
# shuffled-run control: same letters, same run structure (permute runs)
import re
runs=re.findall(r'a+|b+|c+',w)
print('k  r  aa2f25379  random   (abelian squares of period 2..60 per 1000 letters in the decimation w[r::k])')
for k in [2,3,4,5,6,7]:
    for rr in range(min(k,2)):
        a=w[rr::k]; b=r[rr::k]
        print(k,rr,'%.1f'%(1000*count_sq(a)/len(a)),'%.1f'%(1000*count_sq(b)/len(b)))
