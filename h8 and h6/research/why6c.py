import sys, collections
from csp3 import run
from search_h6 import factors
from aa2f_core import is_aa2f
def first_sq(s):
    for e in range(4, len(s)+1):
        for h in range(2, e//2+1):
            if sorted(s[e-2*h:e-h]) == sorted(s[e-h:e]): return e-2*h, h
f6 = factors(6); kill = collections.Counter(); tot = 0
for v in ['445566','545656','456345','566455','364536','634563','353535','636363']:
    lens = dict(zip('abcdef', map(int, v)))
    _, sols, _, _ = run(lens, 'aa2f', 5, maxsol=20000, timeout=300)
    k = collections.Counter()
    for g in sols:
        for f in f6:
            if not is_aa2f(''.join(g[c] for c in f)): k[f] += 1; break
    print(v, len(sols), k.most_common(4), flush=True)
