"""Search uniform g: {a..f} -> {a,b,c}^L such that g(h6^omega) is aa2f (or aa2fr).
Stage 1: pairwise compatibility along the 2-factors of h6^omega (numpy, straddling squares only).
Stage 2: backtracking over the six letters with bitsets.
Stage 3: all factors of h6^omega up to length F; Stage 4: long prefix check."""
import sys, time, itertools, numpy as np
from aa2f_core import pool, is_aa2f, has_pure_square

H6 = {'a': 'ace', 'b': 'adf', 'c': 'bdf', 'd': 'bdc', 'e': 'afe', 'f': 'bce'}
def h6word(n):
    w = 'a'
    while len(w) < n: w = ''.join(H6[x] for x in w)
    return w[:n]
W = h6word(200000)
def factors(k): return sorted(set(W[i:i + k] for i in range(len(W) - k)))
EDGES = factors(2)

def prefix_counts(words):
    L = len(words[0]); A = np.zeros((len(words), L + 1, 2), dtype=np.int16)
    for i, s in enumerate(words):
        for p, x in enumerate(s):
            A[i, p + 1] = A[i, p]; A[i, p + 1, 0] += x == 'a'; A[i, p + 1, 1] += x == 'b'
    return A

def compat_matrix(words, rule):
    N = len(words); L = len(words[0]); A = prefix_counts(words)
    def C(i, p):          # prefix counts of words[i] + words[j] for all j at position p
        return A[i, p][None, :] if p <= L else A[i, L][None, :] + A[:, p - L]
    rows = []
    for i in range(N):
        ok = np.ones(N, dtype=bool)
        for st in range(0, L):
            for h in range(2, L + 1):
                if st + 2 * h > 2 * L: break
                if st + 2 * h <= L: continue       # lies inside words[i]
                bad = np.all(2 * C(i, st + h) == C(i, st) + C(i, st + 2 * h), axis=1)
                ok &= ~bad
        if rule == 'aa2fr':          # no run of exactly two across the junction
            s = words[i]
            for j in np.nonzero(ok)[0]:
                t = s[-3:] + words[j][:3]
                if has_pure_square(t): ok[j] = False
        rows.append(int(''.join('1' if b else '0' for b in ok[::-1]), 2))
    return rows

def canonical(s):   # smallest relabelling of the alphabet
    return min(s.translate(str.maketrans('abc', ''.join(p))) for p in itertools.permutations('abc'))

def run(L, rule, F=6, prefix=3000, limit=10**6):
    t0 = time.time()
    words = [s for s in pool(L) if rule == 'aa2f' or not has_pure_square(s)]
    N = len(words); comp = compat_matrix(words, rule)
    print(f'L={L} {rule}: pool {N}, compat built in {time.time()-t0:.1f}s', flush=True)
    full = (1 << N) - 1
    canon = 0
    for i, s in enumerate(words):
        if canonical(s) == s: canon |= 1 << i
    letters = 'abcdef'
    out_n = {x: [e[1] for e in EDGES if e[0] == x] for x in letters}
    in_n = {x: [e[0] for e in EDGES if e[1] == x] for x in letters}
    longF = [f for k in range(3, F + 1) for f in factors(k)]
    stage2 = []; g = {}
    def rec(k):
        if len(stage2) >= limit: return
        if k == 6:
            stage2.append(dict(g)); return
        x = letters[k]
        cand = canon if k == 0 else full
        if x in out_n[x]: pass
        for y in out_n[x]:
            if y in g: cand &= comp[g[y]][0] if False else cand
        # rows: comp[i] has bit j set iff words[i]+words[j] ok
        for y in in_n[x]:
            if y in g: cand &= comp[g[y]]
        if x in in_n[x] and x in out_n[x]: pass
        j = 0
        while cand:
            low = cand & -cand; j = low.bit_length() - 1; cand ^= low
            if any(y in g and not (comp[j] >> g[y]) & 1 for y in out_n[x]): continue
            if x in out_n[x] and not (comp[j] >> j) & 1: continue
            g[x] = j; rec(k + 1); del g[x]
    rec(0)
    print(f'  stage 2 (2-factors): {len(stage2)}{" (limit)" if len(stage2)>=limit else ""}  {time.time()-t0:.1f}s', flush=True)
    test = (lambda s: is_aa2f(s) and not has_pure_square(s)) if rule == 'aa2fr' else is_aa2f
    stage3 = []
    for gg in stage2:
        img = {x: words[i] for x, i in gg.items()}
        if all(test(''.join(img[c] for c in f)) for f in longF):
            stage3.append(img)
    print(f'  stage 3 (factors up to {F}): {len(stage3)}  {time.time()-t0:.1f}s', flush=True)
    return stage3

if __name__ == '__main__':
    L = int(sys.argv[1]); rule = sys.argv[2] if len(sys.argv) > 2 else 'aa2f'
    res = run(L, rule)
    for img in res[:10]: print('   ', ' '.join(img[x] for x in 'abcdef'))
