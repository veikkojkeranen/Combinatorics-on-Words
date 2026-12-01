"""Faster CSP: pairwise compatibility bitsets (both directions) prune candidates; then every
factor of h6^omega of length 3..F is tested when its last letter gets its image.
Usage: py csp2.py rule F L [maxsol]"""
import sys, time, itertools
from search_h6 import factors, compat_matrix
from aa2f_core import pool, is_aa2f, has_pure_square

def run(L, rule, F, maxsol=1, order='adfbce', timeout=3600):
    t0 = time.time()
    words = [s for s in pool(L) if rule == 'aa2f' or not has_pure_square(s)]
    N = len(words)
    comp = compat_matrix(words, rule)            # bit j of comp[i]: words[i]+words[j] ok
    compT = [0] * N
    for i, r in enumerate(comp):
        x = r
        while x:
            low = x & -x; j = low.bit_length() - 1; x ^= low
            compT[j] |= 1 << i                    # bit i of compT[j]: words[i]+words[j] ok
    tc = time.time() - t0
    test = (lambda s: is_aa2f(s) and not has_pure_square(s)) if rule == 'aa2fr' else is_aa2f
    two = factors(2); pos = {x: i for i, x in enumerate(order)}
    close = {d: [] for d in range(6)}
    for k in range(3, F + 1):
        for f in factors(k): close[max(pos[c] for c in f)].append(f)
    canon = 0
    for i, s in enumerate(words):
        if min(s.translate(str.maketrans('abc', ''.join(p))) for p in itertools.permutations('abc')) == s:
            canon |= 1 << i
    full = (1 << N) - 1
    nodes = [0] * 6; sols = []; g = {}; gi = {}
    def rec(d):
        if len(sols) >= maxsol or time.time() - t0 > timeout: return
        if d == 6: sols.append(dict(g)); return
        x = order[d]
        cand = canon if d == 0 else full
        for e in two:
            if e[1] == x and e[0] in gi and e[0] != x: cand &= comp[gi[e[0]]]
            if e[0] == x and e[1] in gi and e[1] != x: cand &= compT[gi[e[1]]]
        selfloop = x + x in two
        while cand:
            low = cand & -cand; j = low.bit_length() - 1; cand ^= low
            if selfloop and not (comp[j] >> j) & 1: continue
            g[x] = words[j]; gi[x] = j
            if all(test(''.join(g[c] for c in f)) for f in close[d]):
                nodes[d] += 1; rec(d + 1)
            del g[x]; del gi[x]
    rec(0)
    return nodes, sols, tc, time.time() - t0

if __name__ == '__main__':
    rule, F, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    maxsol = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    nodes, sols, tc, t = run(L, rule, F, maxsol)
    print(f'{rule} F={F} L={L}: {"yes" if sols else "NO"} nodes {nodes} compat {tc:.1f}s total {t:.1f}s', flush=True)
    for s in sols[:5]: print('      ', ' '.join(s[x] for x in 'abcdef'), flush=True)
