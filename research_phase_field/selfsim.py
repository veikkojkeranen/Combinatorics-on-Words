"""Is the lag field self-similar?  For a k-uniform morphism with Parikh matrix M, z_{kn}(ki) = lambda z_n(i) exactly
(a real-linear map z -> alpha z + beta conj(z) covers every Parikh matrix).  We fit lambda by least squares on a grid and report the
relative residual, for every offset s (i -> k i + s)."""
import numpy as np, random
from field import prefix, load, zrow
D='../research_4to3/data/'
random.seed(11)
ws={'aa2f25379':load(D+'len25379.txt'),'random':''.join(random.choice('abc') for _ in range(25379))}
for name,w in ws.items():
    P=prefix(w); N=len(w); res=[]
    for k in [2,3,4,5,6,7,8,9,10,11,12,13]:
        best=(9,None)
        for s in range(k):
            X=[];Y=[]
            for n in [3,5,8,13,21,34]:
                z1,_=zrow(P,n); z2,_=zrow(P,k*n)
                i=np.arange(0,len(z1)); i=i[k*i+s<len(z2)]
                X.append(z1[i]); Y.append(z2[k*i+s])
            X=np.concatenate(X);Y=np.concatenate(Y)
            A=np.stack([X,np.conj(X)],1); lam,*_=np.linalg.lstsq(A,Y,rcond=None)
            r=np.linalg.norm(Y-A@lam)/np.linalg.norm(Y); lam=lam[0]
            if r<best[0]: best=(r,lam,s)
        res.append((k,round(best[0],3),np.round(best[1],2),best[2]))
    print(name,res)
