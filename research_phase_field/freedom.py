"""Freedom profile: for each prefix w[:j], which letters x keep w[:j]x free of abelian squares of period >= 2
(checking only the squares that end at the new letter), and the killing lags."""
import numpy as np, json, sys
from field import prefix, load
def freedom(word, record_kill=False):
    P=prefix(word); N=len(word); F=np.zeros(N,np.int8); kills=[]
    E=np.eye(3,dtype=np.int32)
    for j in range(N+1):
        nmax=(j+1)//2
        if nmax<2: 
            if j<N: F[j]=3
            continue
        ns=np.arange(2,nmax+1)
        R=P[j][None,:]-2*P[j+1-ns]+P[j+1-2*ns]
        ok=[]; kl=[]
        for x in range(3):
            hit=np.all(R==-E[x],axis=1)
            ok.append(not hit.any()); kl.append(ns[hit].tolist())
        if j<N: F[j]=sum(ok)
        if record_kill and (j==N or j%1==0 and False): pass
        if j==N: kills=kl
    return F, kills
if __name__=='__main__':
    D='../research_4to3/data/'
    res={}
    for name,f in [('aa2fr1928','len1928.txt'),('aa2fr2107','len2107.txt'),('aa2fr2392','len2392.txt'),('aa2fr2500','len2500.txt'),('aa2fr3140','len3140.txt'),('aa2fr3252','len3252.txt'),('aa2fr3268','len3268.txt'),('aa2f15796','len15796.txt'),('aa2f25379','len25379.txt')]:
        w=load(D+f); F,k=freedom(w)
        # also left side: reverse word
        Fr,kr=freedom(w[::-1])
        c=np.bincount(F,minlength=4)
        res[name]=dict(N=len(w),counts=c.tolist(),kill_right=k,kill_left=kr,F=''.join(map(str,F.tolist())),Fl=''.join(map(str,Fr.tolist())))
        print(name,len(w),'freedom counts (0,1,2,3):',c.tolist(),' killers at right end a,b,c:',[ (len(x), x[:6]) for x in k],' left:',[ (len(x), x[:6]) for x in kr],flush=True)
    json.dump(res,open('freedom.json','w'))
