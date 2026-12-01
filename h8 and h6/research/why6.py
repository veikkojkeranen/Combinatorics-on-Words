import sys, collections
from csp2 import run
from search_h6 import factors
from aa2f_core import is_aa2f
def first_sq(s):
    for e in range(4, len(s) + 1):
        for h in range(2, e // 2 + 1):
            u, v = s[e-2*h:e-h], s[e-h:e]
            if sorted(u) == sorted(v): return e - 2*h, h
L = int(sys.argv[1])
nodes, sols, _, _ = run(L, 'aa2f', 5, maxsol=3000)
f6 = factors(6); kill = collections.Counter(); kinds = collections.Counter()
for g in sols:
    for f in f6:
        s = ''.join(g[c] for c in f)
        if not is_aa2f(s):
            st, h = first_sq(s); kill[f] += 1
            kinds[(st % L, (st + h) % L, (st + 2*h) % L, 'aligned' if st % L == 0 and h % L == 0 else '')] += 1
            break
print(len(sols), 'F=5 solutions'); print(kill.most_common(12)); print(kinds.most_common(12))
