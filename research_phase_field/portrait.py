"""Phase portrait of a ternary word: pixel (column ~ position i, row ~ lag n on a log scale)
hue = argument of z_n(i), lightness grows with |z_n(i)| / sqrt(n); black = abelian square (z=0)."""
import numpy as np, colorsys, sys, random
from PIL import Image
from field import *
def hsl_img(H, L, mask):
    # vectorised HSL -> RGB
    h=H; l=L; s=np.full_like(h,0.85)
    q=np.where(l<0.5, l*(1+s), l+s-l*s); p=2*l-q
    def f(t):
        t=t%1.0
        return np.where(t<1/6, p+(q-p)*6*t, np.where(t<1/2, q, np.where(t<2/3, p+(q-p)*(2/3-t)*6, p)))
    rgb=np.stack([f(h+1/3), f(h), f(h-1/3)], -1)
    rgb[~mask]=1.0
    return (rgb*255).astype(np.uint8)
def portrait(word, W=1100, H=360, out='p.png', bg=255, nmin=1):
    # row r (from the bottom) shows the lag n = round(exp(r/(H-1) * log nmax)): an exact logarithmic scale,
    # small lags are repeated over several rows
    P=prefix(word); N=len(word); nmax=N//2
    ns=np.round(np.exp(np.linspace(np.log(nmin), np.log(nmax), H))).astype(int)
    Hh=np.zeros((len(ns),W)); Ll=np.zeros((len(ns),W)); M=np.zeros((len(ns),W),bool)
    edges=np.linspace(0,N,W+1).astype(int)
    cache={}
    for r,n in enumerate(ns):
        if n in cache:
            Hh[r],Ll[r],M[r]=cache[n]; continue
        z,_=zrow(P,n); a=np.abs(z); L=len(z)
        for c in range(W):
            lo,hi=edges[c],min(edges[c+1],L)
            if lo>=hi: continue
            seg=a[lo:hi]; k=lo+int(np.argmin(seg))
            M[r,c]=True; Hh[r,c]=(np.angle(z[k])/(2*np.pi))%1.0
            v=a[k]/np.sqrt(n)
            Ll[r,c]=0.0 if a[k]==0 else 0.18+0.62*(1-np.exp(-1.2*v))
        cache[n]=(Hh[r].copy(),Ll[r].copy(),M[r].copy())
    img=hsl_img(Hh,Ll,M)[::-1]
    Image.fromarray(img).save(out, optimize=True)
    return ns
if __name__=='__main__':
    D='../research_4to3/data/'
    random.seed(3)
    for name,path,w in [('aa2f25379',D+'len25379.txt',None),('aa2f15796',D+'len15796.txt',None),('aa2fr3268',D+'len3268.txt',None),('aa2fr1928',D+'len1928.txt',None),('random3268',None,''.join(random.choice('abc') for _ in range(3268)))]:
        w=w or load(path)
        portrait(w,out=f"img/portrait_{name}.png", W=1100, H=460)
        from PIL import Image as I; import os
        I.open(f'img/portrait_{name}.png').convert('RGB').save(f'img/portrait_{name}.jpg',quality=86,optimize=True); os.remove(f'img/portrait_{name}.png')
        print(name,flush=True)
