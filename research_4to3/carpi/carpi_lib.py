"""Enhanced Carpi test for 4-letter morphisms (experiments, Nov 2026).

For a morphism g with blocks X = g(x), x in {a,b,c,d}, and linearly independent Parikh
vectors psi(X), every abelian square uv in g(w) whose three cut points lie in three
different blocks X0 U X1 V X2 (X_i = g(x_i), U = g(u'), V = g(v')) is described by a
*cut triple* (x0,o0), (x1,o1), (x2,o2): o_i is the offset of the cut in X_i,
X_i = p_i s_i with |p_i| = o_i, u = s0 U p1, v = s1 V p2.  Then

    Delta  = psi(p0) - 2 psi(p1) + psi(p2)          (Carpi's second difference)
    lambda = psi(s1 p2) - psi(s0 p1) = psi(X1) - psi(X0) + Delta,

and uv is an abelian square  iff  psi(U) - psi(V) = lambda.  Writing lambda = c . M
(M = matrix of block vectors), this needs an integer vector c and a preimage word
x0 u' x1 v' x2 with psi(u') - psi(v') = c.  The class (x0,x1,x2,c) is *trivial* when c
is one of Carpi's eight delta-forms (then x0 u' x1 v' x2 always has an abelian square),
*dangerous* when an a2f word x0 u' x1 v' x2 realises it, and otherwise *undecided*.
"""
import itertools, json
import numpy as np

LET = 'abcd'
IDX = {x: i for i, x in enumerate(LET)}
PERMS = list(itertools.permutations(range(4)))

G85A = 'abcacdcbcdcadcdbdabacabadbabcbdbcbacbcdcacbabdabacadcbcdcacdbcbacbcdcacdcbdcdadbdcbca'
G98A = 'abcacdcbcdcadbdcbdbabcbdcacbabdbabcabdadcdadbdcbdbabdbcbacbcdbabdcdbdcacdbcbacbcdcacdcbdcdadbdcbca'
P16 = 'abcacdcbcdcadcdb'
U27 = 'badacdadbdcdbdabdbcbabcbdcb'
S59 = 'bdcdadcdbcbabcbdcbcacdcacbadabcbdcbcadbabcbabdbcdbdadbdcbca'
W4 = ['abcd', 'abdc', 'adbc', 'dabc']
W3 = ['acd', 'adc', 'cad']
A109 = [P16 + a + U27 + b + S59 for a in W4 for b in W3]


def shift(s, k=1):
    return ''.join(LET[(IDX[x] + k) % 4] for x in s)


def cyclic(imgA, step=1):
    m = {'a': imgA}
    for i, x in enumerate('bcd'):
        m[x] = shift(m[LET[i]], step)
    return m


g85 = cyclic(G85A)
g98 = cyclic(G98A, -1)
g109 = cyclic(A109[0])


def apply(m, w):
    return ''.join(m[x] for x in w)


def psi(s):
    v = [0, 0, 0, 0]
    for x in s:
        v[IDX[x]] += 1
    return v


def prefix_table(s):
    P = np.zeros((len(s) + 1, 4), dtype=np.int64)
    for i, x in enumerate(s):
        P[i + 1] = P[i]
        P[i + 1, IDX[x]] += 1
    return P


def all_squares(s, maxp=None, first=False):
    """Abelian squares (start, half-length) in s."""
    P = prefix_table(s)
    n = len(s)
    res = []
    for p in range(1, n // 2 + 1):
        if maxp and p > maxp:
            break
        d = P[p:n - p + 1] - P[:n - 2 * p + 1] - (P[2 * p:] - P[p:n - p + 1])
        hit = np.nonzero(~d.any(axis=1))[0]
        for st in hit:
            res.append((int(st), p))
            if first:
                return res
    return res


def is_a2f(s):
    return not all_squares(s, first=True)


def canon(x0, x1, x2, c):
    best = None
    for (y0, y1, y2, cc) in ((x0, x1, x2, tuple(c)), (x2, x1, x0, tuple(-t for t in c))):
        for p in PERMS:
            key = (p[y0], p[y1], p[y2]) + tuple(cc[p.index(j)] for j in range(4))
            if best is None or key < best:
                best = key
    return best


def key_str(k):
    return LET[k[0]] + LET[k[1]] + LET[k[2]] + ':' + ','.join(map(str, k[3:]))


def trivial_forms(x0, x1, x2):
    e = np.eye(4, dtype=np.int64)
    e0, e1, e2 = e[x0], e[x1], e[x2]
    forms = [e1 - e0, e1 + e2 - e0, -e0 - e1, e2 - e0 - e1, e1, e1 + e2, -e1, e2 - e1]
    return {tuple(int(t) for t in f) for f in forms}


def pattern(x0, x1, x2):
    if x0 == x1 == x2:
        return 'XXX'
    if x0 == x1:
        return 'XXY'
    if x1 == x2:
        return 'XYY'
    if x0 == x2:
        return 'XYX'
    return 'XYZ'


SPAN = {'XXX': 1, 'XXY': 2, 'XYY': 2, 'XYX': 3, 'XYZ': 3}


def block_matrix(m):
    return np.array([psi(m[x]) for x in LET], dtype=np.int64)


def integral_triples(m, cyclic=False):
    """Yield (x0,x1,x2, o0,o1,o2 arrays, c array) for all cut triples with integral c."""
    M = block_matrix(m)
    det = int(round(np.linalg.det(M)))
    if det == 0:
        raise ValueError('block vectors are linearly dependent')
    adj = np.rint(np.linalg.inv(M) * det).astype(np.int64)
    PT = {x: prefix_table(m[x])[:-1] for x in LET}  # proper prefixes, offsets 0..|X|-1
    for x0, x1, x2 in itertools.product(range(1 if cyclic else 4), range(4), range(4)):
        P0, P1, P2 = PT[LET[x0]], PT[LET[x1]], PT[LET[x2]]
        base = M[x1] - M[x0]
        D = P0[:, None, None, :] - 2 * P1[None, :, None, :] + P2[None, None, :, :] + base
        num = D @ adj
        ok = ~(num % det).any(axis=-1)
        if not ok.any():
            continue
        o0, o1, o2 = np.nonzero(ok)
        c = num[o0, o1, o2] // det
        yield x0, x1, x2, o0, o1, o2, c


def condition_i(m):
    """Blocks a2f and g(xy) a2f for x != y."""
    bad = []
    for x in LET:
        for y in LET:
            if x != y and not is_a2f(m[x] + m[y]):
                bad.append(x + y)
    return bad


def analyse(m, realizable, long_words=(), max_window=800, cyclic=False):
    """Classify all integral cut triples of m."""
    classes = {}
    for x0, x1, x2, o0, o1, o2, c in integral_triples(m, cyclic):
        triv = trivial_forms(x0, x1, x2)
        for t in range(len(o0)):
            ct = tuple(int(v) for v in c[t])
            key = (x0, x1, x2) + ct
            e = classes.get(key)
            if e is None:
                e = classes[key] = {'n': 0, 'cuts': [], 'trivial': ct in triv}
            e['n'] += 1
            if len(e['cuts']) < 6:
                e['cuts'].append((int(o0[t]), int(o1[t]), int(o2[t])))
    for key, e in classes.items():
        x0, x1, x2 = key[:3]
        e['pattern'] = pattern(x0, x1, x2)
        e['canon'] = key_str(canon(x0, x1, x2, key[3:]))
        if e['trivial']:
            e['status'] = 'trivial'
            continue
        wit = None
        r = realizable.get(e['canon'])
        if r:
            wit = map_witness(r[1], r[2], key)
        if wit is None:
            for lw in long_words:
                wit = search_long(lw, key, max_window)
                if wit:
                    break
        if wit:
            e['status'] = 'dangerous'
            e['witness'] = wit
            e['verified'] = verify(m, key, e['cuts'][0], wit)
        else:
            e['status'] = 'undecided'
    return classes


def map_witness(word, k, key):
    """The stored witness realises the canonical class; find a letter permutation
    (and possibly reversal) turning it into a witness for the raw class key."""
    x0, x1, x2 = key[:3]
    c = np.array(key[3:])
    for rev in (False, True):
        w = word[::-1] if rev else word
        kk = len(word) - 1 - k if rev else k
        for p in PERMS:
            ww = ''.join(LET[p[IDX[t]]] for t in w)
            if IDX[ww[0]] != x0 or IDX[ww[kk]] != x1 or IDX[ww[-1]] != x2:
                continue
            cc = np.array(psi(ww[1:kk])) - np.array(psi(ww[kk + 1:-1]))
            if (cc == c).all():
                return (ww, kk)
    return None


def search_long(lw, key, max_window):
    """Find i < k < j in the a2f word lw with lw[i]=x0, lw[k]=x1, lw[j]=x2 and
    psi(lw[i+1:k]) - psi(lw[k+1:j]) = c."""
    x0, x1, x2 = key[:3]
    c = np.array(key[3:], dtype=np.int64)
    W, P = lw
    n = len(W)
    K = np.nonzero(W == x1)[0]
    for k in K:
        lo = max(0, k - max_window)
        I = np.nonzero(W[lo:k] == x0)[0] + lo
        if len(I) == 0:
            continue
        T = P[k + 1] + P[k] - P[I + 1] - c
        j = T.sum(axis=1)
        good = (j > k) & (j < n)
        if not good.any():
            continue
        I, T, j = I[good], T[good], j[good]
        hit = (P[j] == T).all(axis=1) & (W[j] == x2)
        if hit.any():
            t = np.nonzero(hit)[0][-1]
            i, jj = int(I[t]), int(j[t])
            s = ''.join(LET[v] for v in W[i:jj + 1])
            return (s, int(k - i))
    return None


def long_word(s):
    W = np.array([IDX[x] for x in s], dtype=np.int64)
    return (W, prefix_table(s))


def verify(m, key, cut, wit):
    """Build g(witness) and check the predicted abelian square directly."""
    word, k = wit
    o0, o1, o2 = cut
    pos = [0]
    for x in word:
        pos.append(pos[-1] + len(m[x]))
    s = apply(m, word)
    st = pos[0] + o0
    mid = pos[k] + o1
    en = pos[len(word) - 1] + o2
    if mid - st != en - mid:
        return False
    return psi(s[st:mid]) == psi(s[mid:en]) and is_a2f(word)


def load_realizable(path):
    return json.load(open(path))
