"""Compiled (numba) searches for aa2f / aa2fr words.

block_search: words m0 u1 m1 u2 m2 ... where every u_i comes from a pool of aa2f (aa2fr) words
              (for example all words whose Parikh vector is a permutation of P) and every m_i is
              x or xxx (free skeleton), with backtracking and random backjumps.
plain_search: letter-by-letter backtracking with the same backjumps (baseline).

Letters are 0, 1, 2 for a, b, c.
"""
import time
import numpy as np
from numba import njit

MOL_STR = ['a', 'b', 'c', 'aaa', 'bbb', 'ccc']


@njit(cache=True)
def push(w, P, n, x, restricted):
    """Append letter x at position n; return True if no abelian square (half >= 2) ends there."""
    w[n] = x
    P[n + 1, 0] = P[n, 0] + (x == 0)
    P[n + 1, 1] = P[n, 1] + (x == 1)
    e = n + 1
    if restricted and e >= 4:
        if w[e - 3] == w[e - 2] and w[e - 4] != w[e - 3] and w[e - 1] != w[e - 2]:
            return False
    pa = P[e, 0]; pb = P[e, 1]
    for h in range(2, e // 2 + 1):
        if 2 * P[e - h, 0] == pa + P[e - 2 * h, 0] and 2 * P[e - h, 1] == pb + P[e - 2 * h, 1]:
            return False
    return True


@njit(cache=True)
def push_str(w, P, n, s, ln, restricted):
    """Append s[:ln]; return new length, or -1 on failure."""
    for i in range(ln):
        if not push(w, P, n + i, s[i], restricted):
            return -1
    return n + ln


@njit(cache=True)
def block_search(pool, plen, mols, mlen, start, cap, budget, patience, jump, restricted, seed, cmax=1 << 30):
    np.random.seed(seed)
    K = pool.shape[0]; M = mols.shape[0]
    w = np.zeros(cap, np.int8); P = np.zeros((cap + 1, 2), np.int32)
    n = 0
    for i in range(start.shape[0]):
        n = push_str(w, P, n, start[i:], 1, restricted)
    maxdepth = cap // 2
    # candidate storage
    cand = np.zeros(maxdepth * 64, np.int32)      # grows by reallocation
    off = np.zeros(maxdepth + 1, np.int64)        # start of frame d's candidates in cand
    cnt = np.zeros(maxdepth, np.int32)
    idx = np.zeros(maxdepth, np.int32)
    base = np.zeros(maxdepth, np.int32)
    best = np.zeros(cap, np.int8); bestn = n
    best[:n] = w[:n]
    depth = 0; need = True; steps = 0; since = 0
    while steps < budget:
        if need:
            if depth >= maxdepth - 1 or n + 200 >= cap:
                break
            base[depth] = n
            o = off[depth]
            need_sz = min(K * M, cmax)
            if o + need_sz >= cand.shape[0]:
                nc = np.zeros(cand.shape[0] * 2 + need_sz, np.int32); nc[:cand.shape[0]] = cand; cand = nc
            c = 0
            kperm = np.random.permutation(K)
            mperm = np.random.permutation(M)
            for kk in range(K):
                if c >= cmax:
                    break
                k = kperm[kk]
                n1 = push_str(w, P, n, pool[k], plen[k], restricted)
                steps += 1
                if n1 < 0:
                    continue
                for mm in range(M):
                    m = mperm[mm]
                    n2 = push_str(w, P, n1, mols[m], mlen[m], restricted)
                    if n2 >= 0:
                        cand[o + c] = k * M + m; c += 1
                        if c >= cmax:
                            break
            # shuffle
            for i in range(c - 1, 0, -1):
                j = np.random.randint(0, i + 1)
                t = cand[o + i]; cand[o + i] = cand[o + j]; cand[o + j] = t
            cnt[depth] = c; idx[depth] = 0; off[depth + 1] = o + c
            need = False
        d = depth
        steps += 1; since += 1
        if idx[d] < cnt[d]:
            km = cand[off[d] + idx[d]]; idx[d] += 1
            k = km // M; m = km % M
            n = push_str(w, P, base[d], pool[k], plen[k], restricted)
            n = push_str(w, P, n, mols[m], mlen[m], restricted)
            depth += 1; need = True
            if n > bestn:
                bestn = n; best[:n] = w[:n]; since = 0
        else:
            if depth == 0:
                break
            depth -= 1; n = base[depth]
        if since > patience and depth > 3:
            dj = np.random.randint(2, min(jump, depth - 1) + 1)
            depth -= dj
            n = base[depth]
            if cnt[depth] > 0:
                idx[depth] = np.random.randint(0, cnt[depth])
            need = False
            # after the jump, frame `depth` is current again; its later frames are discarded
            off[depth + 1] = off[depth] + cnt[depth]
            since = 0
    return best[:bestn].copy(), steps


@njit(cache=True)
def plain_search(cap, budget, patience, jump, restricted, seed):
    np.random.seed(seed)
    w = np.zeros(cap, np.int8); P = np.zeros((cap + 1, 2), np.int32)
    order = np.zeros((cap, 3), np.int8); idx = np.zeros(cap, np.int8)
    best = np.zeros(cap, np.int8); bestn = 0
    n = 0; steps = 0; since = 0
    perm = np.array([0, 1, 2], np.int8)
    np.random.shuffle(perm); order[0] = perm; idx[0] = 0
    while steps < budget and n < cap - 1:
        steps += 1; since += 1
        if idx[n] < 3:
            x = order[n, idx[n]]; idx[n] += 1
            if push(w, P, n, x, restricted):
                n += 1
                np.random.shuffle(perm); order[n] = perm; idx[n] = 0
                if n > bestn:
                    bestn = n; best[:n] = w[:n]; since = 0
        else:
            if n == 0:
                break
            n -= 1
        if since > patience and n > 10:
            n -= np.random.randint(2, min(jump, n - 1) + 1)
            since = 0
    return best[:bestn].copy(), steps


def to_str(a):
    return ''.join('abc'[int(x)] for x in a)


def make_pool(words):
    n0 = max(len(u) for u in words)
    A = np.zeros((len(words), n0), np.int8); L = np.zeros(len(words), np.int64)
    for i, u in enumerate(words):
        A[i, :len(u)] = ['abc'.index(x) for x in u]; L[i] = len(u)
    return A, L


def mol_arrays(mols=MOL_STR):
    return make_pool(mols)
