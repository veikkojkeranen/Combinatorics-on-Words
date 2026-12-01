"""Non-uniform CSP: letter x gets an image of length lens[x]. Pairwise compatibility bitsets for
every 2-factor xy of h6^omega (straddling abelian squares in g(x)g(y)), then factors of length
3..F are tested when complete.  Usage: py csp3.py rule F la lb lc ld le lf [maxsol] [timeout]"""
import sys, time, itertools, numpy as np
from search_h6 import factors, prefix_counts
from aa2f_core import pool, is_aa2f, has_pure_square

def compat2(A_words, B_words, rule):
    La, Lb = len(A_words[0]), len(B_words[0])
    A = prefix_counts(A_words); B = prefix_counts(B_words); rows = []
    for i in range(len(A_words)):
        def C(p): return A[i, p][None, :] if p <= La else A[i, La][None, :] + B[:, p - La]
        ok = np.ones(len(B_words), dtype=bool)
        for st in range(La):
            for h in range(2, (La + Lb - st) // 2 + 1):
                if st + 2 * h <= La: continue
                ok &= ~np.all(2 * C(st + h) == C(st) + C(st + 2 * h), axis=1)
        if rule == 'aa2fr':
            for j in np.nonzero(ok)[0]:
                if has_pure_square(A_words[i][-3:] + B_words[j][:3]): ok[j] = False
        rows.append(int(''.join('1' if b else '0' for b in ok[::-1]), 2))
    return rows

def run(lens, rule, F, maxsol=1, order='adfbce', timeout=3600):
    t0 = time.time()
    pools = {L: [s for s in pool(L) if rule == 'aa2f' or not has_pure_square(s)] for L in set(lens.values())}
    two = factors(2)
    comp = {}                 # comp[(x,y)][i]: bitset over pool[lens[y]] compatible after pool[lens[x]][i]
    for x, y in two:
        comp[(x, y)] = compat2(pools[lens[x]], pools[lens[y]], rule)
    compT = {}
    for (x, y), rows in comp.items():
        T = [0] * len(pools[lens[y]])
        for i, r in enumerate(rows):
            while r:
                low = r & -r; j = low.bit_length() - 1; r ^= low; T[j] |= 1 << i
        compT[(x, y)] = T
    tc = time.time() - t0
    test = (lambda s: is_aa2f(s) and not has_pure_square(s)) if rule == 'aa2fr' else is_aa2f
    pos = {x: i for i, x in enumerate(order)}
    close = {d: [] for d in range(6)}
    for k in range(3, F + 1):
        for f in factors(k): close[max(pos[c] for c in f)].append(f)
    def canon_set(words):
        m = 0
        for i, s in enumerate(words):
            if min(s.translate(str.maketrans('abc', ''.join(p))) for p in itertools.permutations('abc')) == s: m |= 1 << i
        return m
    nodes = [0] * 6; sols = []; g = {}; gi = {}
    def rec(d):
        if len(sols) >= maxsol or time.time() - t0 > timeout: return
        if d == 6: sols.append(dict(g)); return
        x = order[d]; P = pools[lens[x]]
        cand = canon_set(P) if d == 0 else (1 << len(P)) - 1
        for (u, v) in two:
            if v == x and u in gi and u != x: cand &= comp[(u, v)][gi[u]]
            if u == x and v in gi and v != x: cand &= compT[(u, v)][gi[v]]
        selfloop = (x, x) in comp
        while cand:
            low = cand & -cand; j = low.bit_length() - 1; cand ^= low
            if selfloop and not (comp[(x, x)][j] >> j) & 1: continue
            g[x] = P[j]; gi[x] = j
            if all(test(''.join(g[c] for c in f)) for f in close[d]):
                nodes[d] += 1; rec(d + 1)
            del g[x]; del gi[x]
    rec(0)
    return nodes, sols, tc, time.time() - t0

if __name__ == '__main__':
    rule, F = sys.argv[1], int(sys.argv[2])
    lens = dict(zip('abcdef', map(int, sys.argv[3:9])))
    maxsol = int(sys.argv[9]) if len(sys.argv) > 9 else 1
    timeout = int(sys.argv[10]) if len(sys.argv) > 10 else 3600
    nodes, sols, tc, t = run(lens, rule, F, maxsol, timeout=timeout)
    print(f'{rule} F={F} lens={"".join(sys.argv[3:9]) if max(lens.values())<10 else sys.argv[3:9]}: {"yes" if sols else "NO"} nodes {nodes} compat {tc:.1f}s total {t:.1f}s', flush=True)
    for s in sols[:5]: print('      ', ' '.join(s[x] for x in 'abcdef'), flush=True)
