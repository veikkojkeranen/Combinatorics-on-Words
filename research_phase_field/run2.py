import numpy as np, random
from field import *
D='../research_4to3/data/'
def wr(x): return (x + np.pi) % (2*np.pi) - np.pi
for name,w in [('aa2fr3268',load(D+'len3268.txt')),('aa2f25379',load(D+'len25379.txt'))]:
    P=prefix(w); N=len(w)
    rows=[2,3,4,5,10,50,100,500,1000]
    for n in rows:
        z,_=zrow(P,n); th=np.angle(z); d=wr(np.diff(th))
        print(name,'n',n,'row winding',round(d.sum()/2/np.pi,2),'len',len(z),'|dth|>=pi*0.99:',int((np.abs(d)>np.pi*.99).sum()),
              'distinct z', len(set(np.round(z,6))) , 'mean|z|', round(np.abs(z).mean(),2))
