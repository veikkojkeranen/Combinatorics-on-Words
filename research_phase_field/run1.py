import numpy as np, random, time
from field import *
D='../research_4to3/data/'
ws = {'aa2fr1928':load(D+'len1928.txt'),'aa2fr3268':load(D+'len3268.txt'),'aa2f15796':load(D+'len15796.txt'),'aa2f25379':load(D+'len25379.txt')}
random.seed(1)
ws['random3268'] = ''.join(random.choice('abc') for _ in range(3268))
for k,w in ws.items():
    t=time.time(); s=stats(w)
    ma=s['minabs']
    print(k, s['N'], 'zeros',s['zeros'],'vort+',s['vpos'],'vort-',s['vneg'],'amb',s['amb'],
          'rows with min|z|<=1: ', int((ma<=1.0001).sum()), 'of', len(ma), 'min|z| n=2..6', np.round(ma[:5],2), '%.1fs'%(time.time()-t), flush=True)
