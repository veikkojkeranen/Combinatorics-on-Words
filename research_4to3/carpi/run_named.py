import sys, json, time, collections
from carpi_lib import *
R = load_realizable(sys.argv[1] if len(sys.argv)>1 else 'realizable_20.json')
L85 = apply(g85, apply(g85,'a'))
LW = [long_word(L85)]
assert is_a2f(G85A) and len(A109[0])==109
for name, m in [('g85', g85), ('g98', g98), ('g109', g109)]:
    t=time.time()
    print('==', name, 'cond(i) bad:', condition_i(m), 'det', int(round(np.linalg.det(block_matrix(m)))))
    cl = analyse(m, R, LW)
    cnt = collections.Counter((e['pattern'], e['status']) for e in cl.values())
    ntr = collections.Counter((e['pattern'], e['status']) for e in cl.values() for _ in range(e['n']))
    print(' classes', len(cl), dict(cnt)); print(' triples', dict(ntr), round(time.time()-t,1),'s')
    for k,e in cl.items():
        if e['status']!='trivial':
            print('  ', LET[k[0]]+LET[k[1]]+LET[k[2]], k[3:], e['pattern'], e['status'], e['n'], e['cuts'][:3], e.get('witness'), e.get('verified'), e['canon'])
