"""Realizability table for the enhanced Carpi test.

A class (x0, x1, x2, c) with letters x_i and c in Z^4 is *realizable* if there is an
abelian square-free word w = x0 u x1 v x2 over {a,b,c,d} with psi(u) - psi(v) = c.

A morphism g with linearly independent block vectors fails to be a2f (through a square
whose three cut points lie in three different blocks) exactly when some cut triple gives a
realizable class.  This script enumerates all a2f words up to length L (starting with 'ab',
then closes under the 24 letter permutations) and records, for every class, the shortest
witness.  Output: realizable_L.json  {canonical key: [min length, witness word]}.
"""
import sys, json, time, itertools

L = int(sys.argv[1]) if len(sys.argv) > 1 else 18
LET = 'abcd'
PERMS = list(itertools.permutations(range(4)))


def canon(x0, x1, x2, c):
    """Canonical form of a class under letter permutations and reversal."""
    best = None
    for (y0, y1, y2, cc) in ((x0, x1, x2, c), (x2, x1, x0, tuple(-t for t in c))):
        for p in PERMS:  # p[i] = image of letter i
            key = (p[y0], p[y1], p[y2]) + tuple(cc[p.index(j)] for j in range(4))
            if best is None or key < best:
                best = key
    return best


def key_str(k):
    return LET[k[0]] + LET[k[1]] + LET[k[2]] + ':' + ','.join(map(str, k[3:]))


def main():
    raw = {}  # (x0,x1,x2,c) -> (len, word) for words starting 'ab'
    P = [[0, 0, 0, 0]]
    w = []

    def ok():
        n = len(w); Pn = P[n]
        for p in range(1, n // 2 + 1):
            A = P[n - p]; B = P[n - 2 * p]
            if (Pn[0] - A[0] == A[0] - B[0] and Pn[1] - A[1] == A[1] - B[1]
                    and Pn[2] - A[2] == A[2] - B[2] and Pn[3] - A[3] == A[3] - B[3]):
                return False
        return True

    def record():
        n = len(w)
        if n < 3:
            return
        x0, x2 = w[0], w[-1]
        P1, Pl = P[1], P[n - 1]
        for k in range(1, n - 1):
            Pk, Pk1 = P[k], P[k + 1]
            c = (Pk[0] - P1[0] - Pl[0] + Pk1[0], Pk[1] - P1[1] - Pl[1] + Pk1[1],
                 Pk[2] - P1[2] - Pl[2] + Pk1[2], Pk[3] - P1[3] - Pl[3] + Pk1[3])
            key = (x0, w[k], x2) + c
            if key not in raw or raw[key][0] > n:
                raw[key] = n, ''.join(LET[t] for t in w), k

    def dfs():
        record()
        if len(w) == L:
            return
        for x in range(4):
            if w and w[-1] == x:
                continue
            q = P[-1][:]; q[x] += 1; P.append(q); w.append(x)
            if ok():
                dfs()
            w.pop(); P.pop()

    t = time.time()
    w.extend([0, 1]); P.append([1, 0, 0, 0]); P.append([1, 1, 0, 0])
    dfs()
    out = {}
    for key, (n, word, k) in raw.items():
        ck = key_str(canon(key[0], key[1], key[2], key[3:]))
        if ck not in out or out[ck][0] > n:
            out[ck] = [n, word, k]
    json.dump(out, open(f'realizable_{L}.json', 'w'))
    print(len(raw), 'raw classes,', len(out), 'canonical classes, time', round(time.time() - t, 1))


if __name__ == '__main__':
    main()
