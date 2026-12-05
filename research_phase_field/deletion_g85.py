"""Delete one letter from g85^3(a) (and from the images of b, c, d) and test whether the result is still abelian
square-free.  Only factors that start at or before the deleted position are new, so for a deletion at p we test
all factors x_t..x_{t+2n-1} of the new word with t <= p."""
import numpy as np, sys
G85A = 'abcacdcbcdcadcdbdabacabadbabcbdbcbacbcdcacbabdabacadcbcdcacdbcbacbcdcacdcbdcdadbdcbca'
img = [np.array([(ord(ch) - 97 + x) % 4 for ch in G85A], np.int8) for x in range(4)]
def g85(w): return np.concatenate([img[x] for x in w])
def prefix(w):
    P = np.zeros((len(w) + 1, 4), np.int32); P[1:] = np.cumsum(np.eye(4, dtype=np.int32)[w], 0); return P
def free_from_start(w, tmax):
    """True if no abelian square (any period) starts at a position t <= tmax."""
    P = prefix(w); N = len(w)
    for t in range(tmax + 1):
        n = np.arange(1, (N - t) // 2 + 1)
        D = P[t + 2*n] - 2*P[t + n] + P[t]
        if (np.abs(D).sum(1) == 0).any(): return False
    return True
if __name__ == '__main__':
  for x in range(4):
    w = g85(g85(g85(np.array([x], np.int8))))
    good = [p for p in range(0, 200) if free_from_start(np.delete(w, p), p)]
    print('g85^3(%s)' % 'abcd'[x], len(w), 'deletable positions (1-based) among the first 200:', [(p + 1, 'abcd'[w[p]]) for p in good], flush=True)
