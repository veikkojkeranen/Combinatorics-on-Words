"""Family SLOT: A = p16 w4 u27 w3 s59 with arbitrary w4 in {a,b,c,d}^4, w3 in {a,b,c,d}^3."""
import json, itertools, collections, time
from carpi_lib import *
from family import test_family
R = load_realizable('realizable_23.json')
LW = [long_word(apply(g85, apply(g85, 'a')))]
cands = []; stats = collections.Counter(); t = time.time()
for w4 in itertools.product(LET, repeat=4):
    for w3 in itertools.product(LET, repeat=3):
        a = P16 + ''.join(w4) + U27 + ''.join(w3) + S59
        if not is_a2f(a): stats['block'] += 1; continue
        m = cyclic(a)
        if condition_i(m): stats['pair'] += 1; continue
        if round(np.linalg.det(block_matrix(m))) == 0: stats['dependent'] += 1; continue
        stats['pass_i'] += 1
        cands.append(('S', ''.join(w4) + '|' + ''.join(w3), a))
print(dict(stats), round(time.time() - t), flush=True)
res = test_family(cands, R, LW, log=False)
json.dump({'stats': stats, 'res': res}, open('familySlot.json', 'w'))
print(collections.Counter(r['result'] for r in res))
for r in res:
    print(r['pos'], r['result'], r.get('patterns_dangerous'), r.get('patterns_undecided'), flush=True)
