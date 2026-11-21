import itertools, json, collections, sys
from carpi_lib import *
R=load_realizable(sys.argv[1])
pats={'XXX':(0,0,0),'XXY':(0,0,1),'XYY':(0,1,1),'XYX':(0,1,0),'XYZ':(0,1,2)}
out={}
for name,(x0,x1,x2) in pats.items():
    by=collections.defaultdict(collections.Counter); cells=[]
    for c in itertools.product(range(-4,5),repeat=4):
        n1=sum(map(abs,c))
        if n1>8: continue
        triv=tuple(c) in trivial_forms(x0,x1,x2)
        r=R.get(key_str(canon(x0,x1,x2,c)))
        s='trivial' if triv else ('real' if r else 'not')
        by[n1][s]+=1
        cells.append([list(c), s, r[0] if r else None, r[1] if r else None, r[2] if r else None])
    out[name]=cells
    print(name, {k:dict(v) for k,v in sorted(by.items())})
json.dump(out,open('atlas.json','w'))
