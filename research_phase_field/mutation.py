"""Single-letter changes in place.  Replace the letter x at position p by y != x and ask whether the whole
word still avoids abelian squares of period >= 2.  Only factors uv that contain p change:  if p lies in u,
D = psi(v) - psi(u) changes by e_x - e_y;  if p lies in v, by e_y - e_x.  So the new word has an abelian
square through p exactly when some near miss with D = e_y - e_x has p in its first half (and letter x there),
or a near miss with D = e_x - e_y has p in its second half.  We mark these intervals with difference arrays,
one for each ordered pair (x, y)."""
import numpy as np, json, sys, time
from field import prefix, load
def mutation_table(word):
    P = prefix(word); N = len(word)
    idx = np.frombuffer(word.encode(), np.uint8) - 97
    diff = np.zeros((3, 3, N + 1), np.int64)      # diff[x, y]: change x -> y kills
    nm = 0
    for n in range(2, N // 2 + 1):
        D = P[2*n:] - 2*P[n:N-n+1] + P[:N-2*n+1]   # rows t = 0..N-2n
        nz = np.count_nonzero(D, axis=1)
        sel = np.nonzero((nz == 2) & (np.abs(D).sum(1) == 2))[0]
        if len(sel) == 0: continue
        nm += len(sel)
        for t in sel:
            d = D[t]; al = int(np.argmax(d)); be = int(np.argmin(d))   # D = e_al - e_be
            # p in u = [t, t+n): change be -> al gives D' = D + e_be - e_al = 0
            diff[be, al, t] += 1; diff[be, al, t + n] -= 1
            # p in v = [t+n, t+2n): change al -> be gives D' = D + e_be - e_al = 0
            diff[al, be, t + n] += 1; diff[al, be, t + 2*n] -= 1
    cov = np.cumsum(diff, axis=2)[:, :, :N]
    survive = []      # (p, y) single changes that keep the word aa2f
    for y in range(3):
        for x in range(3):
            if x == y: continue
            ps = np.nonzero((idx == x) & (cov[x, y] == 0))[0]
            survive += [(int(p), y) for p in ps]
    return sorted(survive), nm
if __name__ == '__main__':
    D = '../research_4to3/data/'; out = {}
    for name, f in [('aa2fr1928','len1928.txt'),('aa2fr2107','len2107.txt'),('aa2fr2392','len2392.txt'),('aa2fr2500','len2500.txt'),
                    ('aa2fr3140','len3140.txt'),('aa2fr3252','len3252.txt'),('aa2fr3268','len3268.txt'),('aa2f15796','len15796.txt'),('aa2f25379','len25379.txt')]:
        w = load(D + f); t0 = time.time(); s, nm = mutation_table(w)
        N = len(w); inner = [p for p, y in s if 20 <= p < N - 20]
        out[name] = dict(N=N, survive=s, near_misses=nm)
        print(name, N, 'near misses', nm, 'surviving single changes', len(s), 'positions', sorted(set(p for p,_ in s))[:30], 'inner', len(inner), '%.0fs' % (time.time()-t0), flush=True)
    json.dump(out, open('mutation.json', 'w'))
