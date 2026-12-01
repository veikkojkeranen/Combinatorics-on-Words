"""Longer images for g: {a..f} -> {a,b,c}* on h6^omega.
compat_fast: pairwise compatibility of two pools by a join on Parikh vectors (no N x N x feature loop).
Every straddling square in g(x)g(y) with cut points st < st+h < st+2h is an equation between a vector
of the left word and a vector of the right word, so the bad pairs are found group by group.
Packed matrices are cached on disk in cache/ (bit j of row i = pool_B[j] may follow pool_A[i]).
run(): the same backtracking as csp3.run, but it reports a timeout separately from NO."""
import os, sys, time, itertools, numpy as np
from search_h6 import factors, prefix_counts
from aa2f_core import pool, is_aa2f, has_pure_square

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
os.makedirs(CACHE, exist_ok=True)
_pools = {}
def get_pool(L, rule):
    if (L, rule) not in _pools:
        _pools[(L, rule)] = [s for s in pool(L) if rule == 'aa2f' or not has_pure_square(s)]
    return _pools[(L, rule)]

def _code(V): return (V[:, 0].astype(np.int64) + 1000) * 4000 + (V[:, 1].astype(np.int64) + 1000)

def compat_fast(Aw, Bw, rule):
    """Boolean matrix ok[i, j]: g(x) = Aw[i], g(y) = Bw[j] gives no new abelian square of period >= 2."""
    La, Lb = len(Aw[0]), len(Bw[0])
    A = prefix_counts(Aw).astype(np.int32); B = prefix_counts(Bw).astype(np.int32)
    bad = np.zeros((len(Aw), len(Bw)), dtype=bool)
    for st in range(La):
        for h in range(2, (La + Lb - st) // 2 + 1):
            p1, p2 = st + h, st + 2 * h
            if p2 <= La: continue
            if p1 <= La:
                T = 2 * A[:, p1] - A[:, st] - A[:, La]; K = B[:, p2 - La]
            else:
                T = A[:, st] - A[:, La]; K = 2 * B[:, p1 - La] - B[:, p2 - La]
            tc, kc = _code(T), _code(K)
            common = np.intersect1d(tc, kc)
            for v in common:
                bad[np.ix_(np.nonzero(tc == v)[0], np.nonzero(kc == v)[0])] = True
    if rule == 'aa2fr':
        sa = np.array([s[-3:] for s in Aw]); pb = np.array([s[:3] for s in Bw])
        for u in np.unique(sa):
            for w in np.unique(pb):
                if has_pure_square(u + w):
                    bad[np.ix_(np.nonzero(sa == u)[0], np.nonzero(pb == w)[0])] = True
    return ~bad

def cached(La, Lb, rule):
    """Packed (ok, ok.T) for pools of lengths La, Lb; computed once and stored."""
    f = os.path.join(CACHE, f'{rule}_{La}_{Lb}')
    if not os.path.exists(f + '_T.npy'):
        ok = compat_fast(get_pool(La, rule), get_pool(Lb, rule), rule)
        np.save(f + '_M.npy', np.packbits(ok, axis=1, bitorder='little'))
        np.save(f + '_T.npy', np.packbits(ok.T, axis=1, bitorder='little'))
    return np.load(f + '_M.npy', mmap_mode='r'), np.load(f + '_T.npy', mmap_mode='r')

class Rows:
    """Lazy conversion of packed rows to Python int bitsets."""
    def __init__(self, P): self.P, self.d = P, {}
    def __getitem__(self, i):
        r = self.d.get(i)
        if r is None: r = self.d[i] = int.from_bytes(self.P[i].tobytes(), 'little')
        return r

_mats = {}
def mats(La, Lb, rule):
    if (La, Lb, rule) not in _mats:
        M, T = cached(La, Lb, rule); _mats[(La, Lb, rule)] = (Rows(M), Rows(T))
    return _mats[(La, Lb, rule)]

_canon = {}
def canon_set(L, rule):
    if (L, rule) not in _canon:
        m = 0
        for i, s in enumerate(get_pool(L, rule)):
            if min(s.translate(str.maketrans('abc', ''.join(p))) for p in itertools.permutations('abc')) == s: m |= 1 << i
        _canon[(L, rule)] = m
    return _canon[(L, rule)]

TWO = factors(2)
_close = {}
def run(lens, rule, F, maxsol=1, order='adfbce', timeout=600):
    """Returns (status, nodes, sols, seconds); status is 'yes', 'NO' or 'timeout'."""
    t0 = time.time()
    pools = {x: get_pool(lens[x], rule) for x in 'abcdef'}
    comp = {(x, y): mats(lens[x], lens[y], rule)[0] for x, y in TWO}
    compT = {(x, y): mats(lens[x], lens[y], rule)[1] for x, y in TWO}
    test = (lambda s: is_aa2f(s) and not has_pure_square(s)) if rule == 'aa2fr' else is_aa2f
    if (order, F) not in _close:
        pos = {x: i for i, x in enumerate(order)}; close = {d: [] for d in range(6)}
        for k in range(3, F + 1):
            for f in factors(k): close[max(pos[c] for c in f)].append(f)
        _close[(order, F)] = close
    close = _close[(order, F)]
    nodes = [0] * 6; sols = []; g = {}; gi = {}; out = [False]
    def rec(d):
        if len(sols) >= maxsol: return
        if time.time() - t0 > timeout: out[0] = True; return
        if d == 6: sols.append(dict(g)); return
        x = order[d]; P = pools[x]
        cand = canon_set(lens[x], rule) if d == 0 else (1 << len(P)) - 1
        for (u, v) in TWO:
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
            if out[0] or len(sols) >= maxsol: return
    rec(0)
    status = 'yes' if sols else ('timeout' if out[0] else 'NO')
    return status, nodes, sols, time.time() - t0

if __name__ == '__main__':
    rule, F = sys.argv[1], int(sys.argv[2])
    lens = dict(zip('abcdef', map(int, sys.argv[3:9])))
    timeout = int(sys.argv[9]) if len(sys.argv) > 9 else 600
    st, nodes, sols, t = run(lens, rule, F, 1, timeout=timeout)
    print(rule, 'F =', F, 'lens', sys.argv[3:9], st, 'nodes', nodes, f'{t:.1f}s', flush=True)
    for s in sols: print('   ', ' '.join(s[x] for x in 'abcdef'))
