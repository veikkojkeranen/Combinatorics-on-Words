import numpy as np, random, json
from field import prefix, load, zrow
D='../research_4to3/data/'
random.seed(7)
ws={'aa2f25379':load(D+'len25379.txt'),'aa2f15796':load(D+'len15796.txt'),'aa2fr3268':load(D+'len3268.txt'),'random25379':''.join(random.choice('abc') for _ in range(25379))}
ns=np.unique(np.round(np.exp(np.linspace(np.log(2),np.log(6000),40))).astype(int))
out={}
for k,w in ws.items():
    P=prefix(w); m=[]; z0=[]
    for n in ns:
        if 2*n+50>len(w): break
        z,Dv=zrow(P,n); a=np.abs(z); m.append(float(np.sqrt((a**2).mean()))); z0.append(float((a<1e-9).mean()))
    nn=ns[:len(m)]; sel=(nn>=20)&(nn<=len(w)/8)
    slope=np.polyfit(np.log(nn[sel]),np.log(np.array(m)[sel]),1)[0]
    print(k,'rms|z_n| exponent (20<=n<=N/8): %.3f'%slope, 'rms at n=10,100,1000:',[round(m[list(nn).index(x)],1) if x in nn else None for x in (10,100,1000)])
    out[k]=dict(n=nn.tolist(),rms=m,zero=z0)
json.dump(out,open('growth.json','w'))
