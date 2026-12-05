"""Phase field of a ternary word.
D_n(i) = P(i+2n) - 2P(i+n) + P(i)  (Parikh vector of v minus Parikh vector of u for uv = w[i:i+2n]).
z_n(i) = D_a + D_b w + D_c w^2, w = exp(2 pi i/3). An abelian square of period n at i <=> z_n(i) = 0."""
import numpy as np, sys
W = np.exp(2j*np.pi/3)
def load(path, k=0):
    return open(path).read().split()[k]
def prefix(word):
    idx = np.frombuffer(word.encode(), dtype=np.uint8) - ord('a')
    E = np.eye(3, dtype=np.int32)[idx]
    P = np.zeros((len(word)+1, 3), np.int32); P[1:] = np.cumsum(E, 0)
    return P
def zrow(P, n):
    N = len(P)-1
    D = P[2*n:] - 2*P[n:N-n+1] + P[:N-2*n+1]
    return D[:,0] + D[:,1]*W + D[:,2]*W*W, D
def stats(word, nmax=None, nmin=2):
    P = prefix(word); N = len(word)
    nmax = nmax or N//2 - 1
    zeros = 0; vort_pos = 0; vort_neg = 0; amb = 0; minabs = []
    prev = None
    for n in range(nmin, nmax+1):
        z, D = zrow(P, n)
        zeros += int(np.sum(z == 0) if False else np.sum(np.all(D == 0, axis=1)))
        a = np.abs(z); minabs.append(a.min())
        th = np.angle(z)
        if prev is not None:
            m = len(th)-1   # cells i = 0..len(row n)-2
            t00 = prev[:m]; t01 = prev[1:m+1]; t11 = th[1:m+1]; t10 = th[:m]
            # row n is current, prev is row n-1; corners (n-1,i),(n-1,i+1),(n,i+1),(n,i)
            def wr(x): return (x + np.pi) % (2*np.pi) - np.pi
            d = [wr(t01-t00), wr(t11-t01), wr(t10-t11), wr(t00-t10)]
            s = np.rint(sum(d)/(2*np.pi)).astype(int)
            vort_pos += int((s > 0).sum()); vort_neg += int((s < 0).sum())
            amb += int(sum((np.abs(x) > np.pi*0.999).sum() for x in d))
        prev = th
    return dict(N=N, zeros=zeros, vpos=vort_pos, vneg=vort_neg, amb=amb, minabs=np.array(minabs))
if __name__ == '__main__':
    pass
