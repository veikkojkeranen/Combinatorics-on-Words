"""CSP search: images g(x) (x in a..f) from a pool over {a,b,c}; constraint: g(f) is aa2f (aa2fr)
for every factor f of h6^omega with 2 <= |f| <= F. Each factor is checked once all its letters
have images. Reports the number of partial solutions per depth and the full solutions."""
import sys, time, itertools
from search_h6 import factors, compat_matrix
from aa2f_core import pool, is_aa2f, has_pure_square

def run(lengths, rule, F, maxsol=50, order='abcdef'):
    t0 = time.time()
    pools = {}
    for L in set(lengths.values()):
        ws = [s for s in pool(L) if rule == 'aa2f' or not has_pure_square(s)]
        pools[L] = ws
    facs = [f for k in range(3, F + 1) for f in factors(k)]
    two = factors(2)
    test = (lambda s: is_aa2f(s) and not has_pure_square(s)) if rule == 'aa2fr' else is_aa2f
    # constraints closing at depth d
    pos = {x: i for i, x in enumerate(order)}
    close = {d: [] for d in range(6)}
    for f in two + facs:
        close[max(pos[c] for c in f)].append(f)
    def canon(s):
        return min(s.translate(str.maketrans('abc', ''.join(p))) for p in itertools.permutations('abc')) == s
    nodes = [0] * 6; sols = []; g = {}
    def rec(d):
        if len(sols) >= maxsol: return
        if d == 6: sols.append(dict(g)); return
        x = order[d]
        for s in pools[lengths[x]]:
            if d == 0 and not canon(s): continue
            g[x] = s
            if all(test(''.join(g[c] for c in f)) for f in close[d]):
                nodes[d] += 1; rec(d + 1)
            del g[x]
    rec(0)
    return nodes, sols, time.time() - t0

if __name__ == '__main__':
    rule = sys.argv[1]; F = int(sys.argv[2]); Ls = [int(a) for a in sys.argv[3:]]
    for L in Ls:
        nodes, sols, t = run({x: L for x in 'abcdef'}, rule, F, order=sys.argv[0] and 'adfbce')
        print(f'{rule} F={F} L={L}: nodes per depth {nodes}, solutions {len(sols)}  ({t:.1f}s)', flush=True)
        for s in sols[:5]: print('    ', ' '.join(s[x] for x in 'abcdef'))
