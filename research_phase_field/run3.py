import numpy as np, random
from field import *
D='../research_4to3/data/'
def wr(x): return (x + np.pi) % (2*np.pi) - np.pi
def vortices(w, nmin=2, nmax=None):
    P=prefix(w); N=len(w); nmax=nmax or N//2-1
    out=[]; prev=None; amb=0
    for n in range(nmin, nmax+1):
        z,_=zrow(P,n); th=np.angle(z); 
        if prev is not None:
            pz,pth=prev; m=len(th)-1
            d=[wr(pth[1:m+1]-pth[:m]), wr(th[1:m+1]-pth[1:m+1]), wr(th[:m]-th[1:m+1]), wr(pth[:m]-th[:m])]
            s=np.rint(sum(d)/2/np.pi).astype(int)
            bad = np.zeros(m,bool)
            for x in d: bad |= np.abs(x)>np.pi*0.999
            zero = (np.abs(pz[:m])<1e-9)|(np.abs(pz[1:m+1])<1e-9)|(np.abs(z[:m])<1e-9)|(np.abs(z[1:m+1])<1e-9)
            amb+=int(bad.sum())
            for i in np.nonzero((s!=0)&~zero)[0]: out.append((n-1,int(i),int(s[i]), float(np.abs(pz[i]))))
        prev=(z,th)
    return out, amb
random.seed(2)
ws=[('aa2fr3268',load(D+'len3268.txt')),('aa2f15796',load(D+'len15796.txt')),('aa2f25379',load(D+'len25379.txt')),('random3268',''.join(random.choice('abc') for _ in range(3268)))]
for name,w in ws:
    for n0 in [2,6,8,10,12,16]:
        v,amb=vortices(w,n0)
        N=len(w)
        near_end = sum(1 for (n,i,s,a) in v if i > N-2*n-8)
        print(name,'n>=',n0,'vortices',len(v),'(+%d -%d)'%(sum(1 for x in v if x[2]>0),sum(1 for x in v if x[2]<0)),'ambiguous cells',amb,'near right edge',near_end, flush=True)
        if n0==10 and name.startswith('aa2f'): print('   first ones', v[:12])
