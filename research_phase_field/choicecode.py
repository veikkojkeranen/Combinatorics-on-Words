"""Choice code of an aa2f word: at each position, list the letters that keep the prefix aa2f
(squares ending at the new letter, periods >= 2) in the order a<b<c; record the index of the chosen letter
when there are 2 or 3 options. Decoding rebuilds the word. Also: lags with a near miss |z| = sqrt 3."""
import numpy as np, json
from field import prefix, load, zrow
E=np.eye(3,dtype=np.int32)
def options(P,j):
    nmax=(j+1)//2
    if nmax<2: return [0,1,2]
    ns=np.arange(2,nmax+1); R=P[j][None,:]-2*P[j+1-ns]+P[j+1-2*ns]
    return [x for x in range(3) if not np.all(R==-E[x],axis=1).any()]
def encode(w):
    P=prefix(w); code=[]
    for j,ch in enumerate(w):
        o=options(P,j); x=ord(ch)-97; assert x in o
        if len(o)>1: code.append(str(o.index(x)))
    return ''.join(code)
def decode(code,N):
    P=np.zeros((N+1,3),np.int32); w=[]; k=0
    for j in range(N):
        o=options(P,j)
        if len(o)==1: x=o[0]
        else: x=o[int(code[k])]; k+=1
        w.append(chr(97+x)); P[j+1]=P[j]+E[x]
    return ''.join(w)
if __name__=='__main__':
    D='../research_4to3/data/'; out={}
    for name,f in [('aa2fr1928','len1928.txt'),('aa2fr2107','len2107.txt'),('aa2fr2392','len2392.txt'),('aa2fr2500','len2500.txt'),('aa2fr3140','len3140.txt'),('aa2fr3252','len3252.txt'),('aa2fr3268','len3268.txt'),('aa2f15796','len15796.txt'),('aa2f25379','len25379.txt')]:
        w=load(D+f); c=encode(w)
        if len(w)<5000: assert decode(c,len(w))==w
        P=prefix(w); nm=0; rows=0
        for n in range(2,len(w)//2):
            z,_=zrow(P,n); rows+=1; nm+= (np.abs(z).min()<1.8)
        out[name]=dict(N=len(w),code=c)
        print(name,len(w),'choice digits',len(c),'twos',c.count('2'),'lags with a near miss |z|=sqrt3: %d of %d'%(nm,rows),flush=True)
    json.dump(out,open('choicecodes.json','w'))
