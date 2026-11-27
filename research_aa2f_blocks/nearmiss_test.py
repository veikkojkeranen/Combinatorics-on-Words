"""Do equal-Parikh block words die at near misses that sit on the block grid?

Model: W = m0 u1 m1 u2 m2 ..., psi(u_i) = P, m0 = 'a', m_i in {x, xxx}; aa2f (or aa2fr).

Test 1 (killers).  Randomised depth-first search.  Every time a candidate u m is rejected, take the
abelian squares (half >= 2) that end at the first bad letter.  Each has cuts c0 < c1 < c2.  The
junctions of the word are the block starts and ends.  A junction near miss is a triple of junctions
J0 < J1 < J2 with |psi(W[J0:J1]) - psi(W[J1:J2])|_1 <= 2; this covers the uv near misses (one letter
exchanged) and the uxv near misses (the single letter x attached to one half).  The rejection is
"at distance d" if some killing square has |c_k - J_k| <= d for k = 0, 1, 2 for some junction near
miss.  Control: for the same word, an abelian-square-shaped triple (c0, c0 + h, c0 + 2h) with c2 at
the bad letter and random h; the same distance is measured.

Usage: python nearmiss_test.py aa2f 15 | aa2fr 15 | chains | density

Test 2 (chains).  For the longest words found and for factors of aa2f23379 of the same length:
the share of near misses (uxv or uv, half length h) whose second half is the first half of
another near miss of the same kind, up to one letter (start of the second half and end of the
second half both within 1).
"""
import sys, json, random, time
from pool import pool
from aa2f_lib import is_aa2f, is_aa2fr

MOLS = ('a', 'b', 'c', 'aaa', 'bbb', 'ccc')
IX = {'a': 0, 'b': 1, 'c': 2}


class Word:
    def __init__(self, restricted):
        self.w = []; self.P = [(0, 0, 0)]; self.r = restricted

    def push(self, x):
        """Append x; return the list of halves h of abelian squares ending at the new letter."""
        p = list(self.P[-1]); p[IX[x]] += 1; self.P.append(tuple(p)); self.w.append(x)
        e = len(self.w); P = self.P; bad = []
        for h in range(2, e // 2 + 1):
            A, B, C = P[e - 2 * h], P[e - h], P[e]
            if all(2 * B[k] == A[k] + C[k] for k in range(3)):
                bad.append(h)
        if self.r and e >= 4:
            w = self.w
            if w[-3] == w[-2] and w[-4] != w[-3] and w[-1] != w[-2]:
                bad.append(0)                       # pure square yxxz
        return bad

    def pop_to(self, n):
        del self.w[n:]; del self.P[n + 1:]


def junction_nearmiss(P, J, c, d):
    """Is there J0<J1<J2 in J with |J_k - c_k| <= d and |psi(J0:J1) - psi(J1:J2)|_1 <= 2 ?"""
    cand = [[j for j in J if abs(j - ck) <= d] for ck in c]
    for j0 in cand[0]:
        for j1 in cand[1]:
            if j1 <= j0:
                continue
            for j2 in cand[2]:
                if j2 <= j1:
                    continue
                s = sum(abs((P[j1][k] - P[j0][k]) - (P[j2][k] - P[j1][k])) for k in range(3))
                if s <= 2:
                    return True
    return False


def near_dist(P, J, c, dmax=6):
    """Smallest d <= dmax with a junction near miss within d of the cuts c (only c0, c1 are moved;
    the end cut c2 is the rejected letter and is compared with every point, junction or not)."""
    for d in range(dmax + 1):
        if junction_nearmiss(P, J + [c[2]], c, d):
            return d
    return None


def align(J, e, h):
    """How far the start and middle cuts (e - 2h, e - h) are from the nearest junctions."""
    return max(min(abs(j - c) for j in J) for c in (e - 2 * h, e - h))


def killers(P, restricted, seconds, seed):
    rnd = random.Random(seed)
    blocks = pool(P, restricted)
    n0 = sum(P)
    W = Word(restricted); W.push('a')
    J = [1]                                   # junctions (block starts and ends) of placed blocks
    stack, need = [], True
    rec = []                                  # per rejection: (span, d_killer, d_control)
    best, t0 = '', time.time()
    while time.time() - t0 < seconds:
        if need:
            n = len(W.w); cands = []
            for u in blocks:
                for m in MOLS:
                    ok = True
                    for i, x in enumerate(u + m):
                        bad = W.push(x)
                        if bad:
                            ok = False
                            e = len(W.w)
                            Jx = sorted(set(J + [n] + ([n + len(u)] if i >= len(u) else [])))
                            sq = [h for h in bad if h > 0]
                            if sq:
                                h = max(sq)               # the longest killing abelian square
                                span = sum(1 for j in Jx if e - 2 * h < j < e)
                                dk = align(Jx, e, h)
                                h2 = h + rnd.choice((-3, -2, -1, 1, 2, 3))
                                dc = align(Jx, e, h2) if 2 <= h2 <= e // 2 else None
                                rec.append((span, h, dk, dc))
                            break
                    W.pop_to(n)
                    if ok:
                        cands.append((u, m))
            rnd.shuffle(cands)
            stack.append([n, len(J), cands]); need = False
        n, nj, cands = stack[-1]
        W.pop_to(n); del J[nj:]
        if cands:
            u, m = cands.pop()
            for x in u + m:
                W.push(x)
            J += [n + len(u), n + len(u) + len(m)]
            if len(W.w) > len(best):
                best = ''.join(W.w)
            need = True
        else:
            stack.pop()
            if not stack:
                break
    return rec, best, n0


# ---------------------------------------------------------------- test 2: chains of near misses
def prefix(w):
    P = [(0, 0, 0)]
    for x in w:
        p = list(P[-1]); p[IX[x]] += 1; P.append(tuple(p))
    return P


def nearmisses(w, h):
    """uxv: (i, 'x') with psi(w[i:i+h]) = psi(w[i+h+1:i+2h+1]);  uv: (i, 'v') with a one-letter exchange."""
    P = prefix(w); n = len(w); out = set()
    d = lambda a, b, c: [(P[b][k] - P[a][k]) - (P[c][k] - P[b][k]) for k in range(3)]
    for i in range(n - 2 * h):
        if not any(d(i, i + h, i + 2 * h + 1)[k] + (P[i + h + 1][k] - P[i + h][k]) for k in range(3)):
            out.add((i, 'x'))
    for i in range(n - 2 * h + 1):
        if sum(abs(t) for t in d(i, i + h, i + 2 * h)) == 2:
            out.add((i, 'v'))
    return out


def chain_share(w, h):
    """Share of near misses of half length h whose second half starts (within 1) a further near miss."""
    S = nearmisses(w, h)
    if not S:
        return 0, 0
    starts = {i for i, _ in S}
    ch = 0
    for i, t in S:
        s2 = i + h + (1 if t == 'x' else 0)     # start of the second half
        ch += any(s2 + e in starts for e in (-1, 0, 1))
    return ch, len(S)


def compare_chains(mode, nfac=100):
    """Test 2 for the longest words of test 1 against random factors of a known word."""
    W = json.load(open('words.json'))
    A = W['23379' if mode == 'aa2f' else '3268'][0]
    assert (is_aa2f if mode == 'aa2f' else is_aa2fr)(A)
    R = json.load(open(f'nearmiss_killers_{mode}.json')); out = {}
    for P, row in R.items():
        w = row['best']; n0 = sum(eval(P)); n = len(w)
        c = t = 0
        for h in (n0, n0 + 1):
            a, b = chain_share(w, h); c += a; t += b
        rnd = random.Random(1); cc = tt = 0
        for _ in range(nfac):
            s = rnd.randrange(len(A) - n); f = A[s:s + n]
            for h in (n0, n0 + 1):
                a, b = chain_share(f, h); cc += a; tt += b
        out[P] = dict(len=n, block=t, block_chained=c / max(t, 1), known=tt / nfac, known_chained=cc / max(tt, 1))
        print(mode, P, out[P], flush=True)
    json.dump(out, open(f'nearmiss_chains_{mode}.json', 'w'), indent=1)


def compare_density(word_file, mode='aa2f', starts=(0, 5000, 10000, 15000, 20000)):
    """Near misses by half length in a long block word and in factors of aa2f23379 of the same length."""
    w = open(word_file).read().strip(); n = len(w)
    A = json.load(open('words.json'))['23379'][0]
    bands = [(2, 9), (10, 49), (50, 199), (200, 10 ** 6)]
    def count(x):
        res = []
        for lo, hi in bands:
            S = [nearmisses(x, h) for h in range(lo, min(hi, len(x) // 2) + 1)]
            res.append((sum(1 for s in S for i, t in s if t == 'x'), sum(1 for s in S for i, t in s if t == 'v')))
        return res
    print(word_file, n, count(w))
    for s in starts:
        print(f'aa2f23379[{s}:{s + n}]', count(A[s:s + n]))


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'chains':
    compare_chains('aa2f'); compare_chains('aa2fr')
elif __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'density':
    compare_density('var_perm321+432_runs_long_aa2f_s1.txt')
elif __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'aa2f'
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 20
    restricted = mode == 'aa2fr'
    Ps = [(1, 1, 1), (2, 1, 1), (2, 2, 1), (2, 2, 2), (3, 2, 1), (3, 3, 2), (3, 3, 3), (4, 3, 2)]
    res = {}
    for P in Ps:
        rec, best, n0 = killers(P, restricted, secs, seed=1)
        assert (is_aa2fr if restricted else is_aa2f)(best)
        N = len(rec)
        local = sum(1 for r in rec if r[0] <= 2)
        far = [r for r in rec if r[0] >= 3]
        def share(rows, k, d):
            return sum(1 for r in rows if r[k] is not None and r[k] <= d) / max(1, len(rows))
        row = dict(rejections=N, best_len=len(best), best=best, local=local / N, far=len(far),
                   killer={d: share(far, 2, d) for d in range(4)}, control={d: share(far, 3, d) for d in range(4)})
        res[str(P)] = row
        print(P, mode, f'rej {N} best {len(best)} local {100 * local / N:.0f}% far {len(far)} ',
              ' '.join(f'd{d}: {100 * row["killer"][d]:.0f}/{100 * row["control"][d]:.0f}' for d in range(4)), flush=True)
    json.dump(res, open(f'nearmiss_killers_{mode}.json', 'w'), indent=1)
