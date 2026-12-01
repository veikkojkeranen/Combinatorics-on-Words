"""At which h6-factor do long-image searches die?  For lens L (uniform), go to depth 3 (a, d, f placed),
then for every b passing the pairwise test record the first factor (length <= F, in {a,b,d,f}) whose image
is not aa2f, together with the period of the shortest abelian square found."""
import sys, collections, itertools
import lcsp
from search_h6 import factors
from aa2f_core import is_aa2f
L, F = int(sys.argv[1]), int(sys.argv[2]); rule = 'aa2f'
P = lcsp.get_pool(L, rule); M, T = lcsp.mats(L, L, rule)
two = lcsp.TWO; order = 'adfb'
fs = [f for k in range(3, F + 1) for f in factors(k) if set(f) <= set(order)]
print('factors over adfb:', fs)
def first_square(s):
    n = len(s)
    for h in range(2, n // 2 + 1):
        for i in range(n - 2 * h + 1):
            if sorted(s[i:i+h]) == sorted(s[i+h:i+2*h]): return (i, h)
kill = collections.Counter(); placed = 0; ex = {}
def cand_for(x, gi):
    c = (1 << len(P)) - 1
    for u, v in two:
        if v == x and u in gi and u != x: c &= M[gi[u]]
        if u == x and v in gi and v != x: c &= T[gi[v]]
    if (x, x) in two: c = sum(1 << j for j in range(len(P)) if (c >> j) & 1 and (M[j] >> j) & 1)
    return c
def bits(c):
    while c:
        low = c & -c; yield low.bit_length() - 1; c ^= low
gi = {}
for ia in bits(lcsp.canon_set(L, rule) & cand_for('a', gi)):
    gi['a'] = ia
    for idd in bits(cand_for('d', gi)):
        gi['d'] = idd
        for i_f in bits(cand_for('f', gi)):
            gi['f'] = i_f
            g = {x: P[gi[x]] for x in gi}
            if not all(is_aa2f(''.join(g[c] for c in f)) for f in fs if set(f) <= set(g)): del gi['f']; continue
            placed += 1
            for ib in bits(cand_for('b', gi)):
                g['b'] = P[ib]
                for f in fs:
                    w = ''.join(g[c] for c in f)
                    if not is_aa2f(w):
                        kill[f] += 1; ex.setdefault(f, (dict(g), first_square(w))); break
                else: kill['SURVIVES'] += 1
            del gi['f']
        del gi['d']
    del gi['a']
    if placed > 3000: break
print('adf placed:', placed); print(kill.most_common())
for f, (g, sq) in ex.items(): print(f, sq, ' '.join(g[x] for x in 'adfb'))
