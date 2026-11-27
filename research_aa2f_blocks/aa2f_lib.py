"""Basic tools for aa2f / aa2fr words over {a, b, c}.

aa2f  : no abelian square uv with |u| = |v| >= 2 (xx and xxx are allowed).
aa2fr : aa2f, and no pure square xx of a letter, i.e. no factor yxxz with y != x != z
        (runs of one letter have length 1 or 3, except possibly at the two ends).
"""
import numpy as np

IDX = {'a': 0, 'b': 1, 'c': 2}
MOLS = ['a', 'b', 'c', 'aa', 'bb', 'cc', 'aaa', 'bbb', 'ccc']


def prefix_parikh(w):
    P = np.zeros((len(w) + 1, 2), dtype=np.int32)     # counts of a and b suffice for equal lengths
    for i, x in enumerate(w):
        P[i + 1] = P[i]
        if x != 'c':
            P[i + 1, IDX[x]] += 1
    return P


def first_abelian_square(w, minhalf=2):
    """Return (start, half) of an abelian square with half >= minhalf ending earliest, or None."""
    P = prefix_parikh(w)
    for e in range(2 * minhalf, len(w) + 1):
        L = np.arange(minhalf, e // 2 + 1)
        d = 2 * P[e - L] - P[e] - P[e - 2 * L]
        z = np.nonzero((d[:, 0] == 0) & (d[:, 1] == 0))[0]
        if len(z):
            h = int(L[z[0]])
            return e - 2 * h, h
    return None


def pure_square(w):
    """Position of a factor yxxz (y != x != z), or None."""
    for i in range(len(w) - 3):
        if w[i + 1] == w[i + 2] and w[i] != w[i + 1] and w[i + 3] != w[i + 1]:
            return i
    return None


def is_aa2f(w):
    return first_abelian_square(w) is None


def is_aa2fr(w):
    return pure_square(w) is None and is_aa2f(w)


def runs(w):
    out, i = [], 0
    while i < len(w):
        j = i
        while j < len(w) and w[j] == w[i]:
            j += 1
        out.append(w[i:j]); i = j
    return out


def parikh(w):
    return (w.count('a'), w.count('b'), w.count('c'))
