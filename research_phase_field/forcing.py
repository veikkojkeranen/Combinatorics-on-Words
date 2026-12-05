import numpy as np, json, lzma, random, collections
from field import prefix, load
def analyse(word):
    P=prefix(word); N=len(word); E=np.eye(3,dtype=np.int32)
    idx=[ord(c)-97 for c in word]
    minkill=[]; choices=[]; allkill=collections.Counter(); free=[]
    for j in range(N):
        nmax=(j+1)//2
        if nmax<2: free.append(3); choices.append((3,idx[j],[0,1,2])); continue
        ns=np.arange(2,nmax+1)
        R=P[j][None,:]-2*P[j+1-ns]+P[j+1-2*ns]
        allowed=[]
        for x in range(3):
            hit=ns[np.all(R==-E[x],axis=1)]
            if len(hit): minkill.append(int(hit.min())); allkill[int(hit.min())]+=1
            else: allowed.append(x)
        assert idx[j] in allowed
        free.append(len(allowed)); choices.append((len(allowed),idx[j],allowed))
    return np.array(free), minkill, choices
D='../research_4to3/data/'
out={}
for name,f in [('aa2fr3268','len3268.txt'),('aa2f25379','len25379.txt')]:
    w=load(D+f); fr,mk,ch=analyse(w)
    mk=np.array(mk)
    qs=[int(np.percentile(mk,q)) for q in (50,75,90,99)]
    print(name,'killed letters',len(mk),'smallest-killing-lag quantiles 50/75/90/99:',qs,'max',mk.max())
    hist=np.bincount(np.minimum(mk,64)); print('  hist lags 2..20:',hist[2:21].tolist(),' >=64:',hist[64])
    # choice code: at positions with 2 allowed letters, bit = index of chosen among allowed; with 3 -> trit
    bits=''.join(str(c[2].index(c[1])) for c in ch if c[0]==2)
    trits=''.join(str(c[2].index(c[1])) for c in ch if c[0]==3)
    print('  binary choices',len(bits),'ones fraction %.3f'%(bits.count('1')/len(bits)),'ternary choices',len(trits))
    b=bytes(int(bits[i:i+8].ljust(8,'0'),2) for i in range(0,len(bits),8))
    rb=bytes(random.getrandbits(8) for _ in range(len(b)))
    print('  lzma size of choice bits: %d bytes (raw %d); random same length: %d'%(len(lzma.compress(b)),len(b),len(lzma.compress(rb))))
    print('  lzma of word itself: %d bytes; word bits log2(3)*N/8 = %d'%(len(lzma.compress(w.encode())), int(len(w)*1.585/8)))
    out[name]=dict(hist=np.bincount(mk).tolist(),bits=bits,free=''.join(map(str,fr.tolist())))
json.dump(out,open('forcing.json','w'))
