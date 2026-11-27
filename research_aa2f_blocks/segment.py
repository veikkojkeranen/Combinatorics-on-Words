"""Longest stretch of a given word of the form m0 u1 m1 u2 ... with psi(u_i) = P and molecules
m_i = x, xx or xxx (letter differing from the previous molecule's letter), by dynamic programming."""
import sys, json, collections
import numpy as np

def longest_chain(w, P, mol_lens=(1, 2, 3)):
    n0 = sum(P); N = len(w)
    A = np.zeros((N + 1, 3), dtype=np.int32)
    for i, x in enumerate(w):
        A[i + 1] = A[i]; A[i + 1, 'abc'.index(x)] += 1
    good = np.all(A[n0:] - A[:N + 1 - n0] == np.array(P), axis=1)   # good[p]: w[p:p+n0] has Parikh P
    # best[p][x]: number of blocks in the longest chain starting with a block at p, previous molecule letter x
    best = {}
    nxt = {}
    for p in range(N - 1, -1, -1):
        for prev in 'abc':
            b, arg = 0, None
            if p + n0 <= N and good[p]:
                q = p + n0
                for r in mol_lens:
                    m = w[q:q + r]
                    if len(m) == r and len(set(m)) == 1 and m[0] != prev:
                        val = 1 + best.get((q + r, m[0]), 0)
                        if val > b: b, arg = val, (q + r, m[0], r)
            best[(p, prev)] = b; nxt[(p, prev)] = arg
    # starts: right after a molecule at the beginning
    top = max(((best[(p, x)], p, x) for p in range(N) for x in 'abc' if p >= 1 and w[p - 1] == x), default=(0, 0, 'a'))
    return top, nxt

if __name__ == '__main__':
    Wd = json.load(open('words.json'))
    key = sys.argv[1]; w = Wd[key][0]
    lens = tuple(int(c) for c in sys.argv[2]) if len(sys.argv) > 2 else (1, 2, 3)
    for n0 in [6, 9, 12, 15, 18, 24, 30]:
        # most frequent Parikh vector of length n0
        C = collections.Counter(tuple(w[i:i + n0].count(x) for x in 'abc') for i in range(len(w) - n0 + 1))
        res = []
        for P, _ in C.most_common(6):
            (nb, p, x), _ = longest_chain(w, P, lens)
            res.append((nb, P))
        res.sort(reverse=True)
        print(key, 'n0', n0, 'molecule lengths', lens, 'best chains (blocks, P):', res[:3], flush=True)
