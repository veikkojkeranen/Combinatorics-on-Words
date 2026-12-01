import sys, collections
from csp2 import run
from aa2f_core import is_aa2f
def squares(s):
    out = []
    for st in range(len(s)):
        for h in range(2, (len(s) - st) // 2 + 1):
            if sorted(s[st:st+h]) == sorted(s[st+h:st+2*h]): out.append((st, h))
    return out
for L in map(int, sys.argv[1:]):
    _, sols, _, _ = run(L, 'aa2f', 5, maxsol=5000)
    shapes = collections.Counter()
    for g in sols:
        s = ''.join(g[c] for c in 'acebce')
        for st, h in squares(s):
            shapes[(f'start {st//L}:{st%L}', f'half {h//L}L+{h%L}')] += 1
    print(L, len(sols), shapes.most_common(6), flush=True)
