"""Insert equal-Parikh blocks between the molecules (runs) of a skeleton word, by backtracking.

result = m0 u1 m1 u2 m2 ... un mn,   u_i in L,  psi(u_i) = P for all i.

Usage: python insert_dfs.py <mode aa2f|aa2fr> <block length> <skeleton source> [seed] [max molecules]
"""
import sys, json, random, time, collections
import numpy as np
from aa2f_lib import IDX, runs, parikh, is_aa2f, pure_square


class Word:
    """Growing word with an incremental test for abelian squares of half length >= 2."""

    def __init__(self, cap, restricted=False):
        self.P = np.zeros((cap + 1, 2), dtype=np.int32)
        self.w = []
        self.n = 0
        self.restricted = restricted

    def push(self, s):
        """Append s; return True if the word stays aa2f (aa2fr); otherwise restore and return False."""
        n0, P, w = self.n, self.P, self.w
        for x in s:
            e = self.n + 1
            P[e] = P[e - 1]
            if x != 'c':
                P[e, IDX[x]] += 1
            w.append(x); self.n = e
            if self.restricted and e >= 4 and w[-3] == w[-2] and w[-4] != w[-3] and w[-1] != w[-2]:
                self.pop_to(n0); return False
            if e >= 4:
                L = np.arange(2, e // 2 + 1)
                d = 2 * P[e - L] - P[e] - P[e - 2 * L]
                if np.any((d[:, 0] == 0) & (d[:, 1] == 0)):
                    self.pop_to(n0); return False
        return True

    def pop_to(self, n):
        del self.w[n:]
        self.n = n

    def text(self):
        return ''.join(self.w)


def blocks_from(words, n, restricted):
    C = collections.defaultdict(set)
    for w in words:
        for i in range(len(w) - n + 1):
            C[parikh(w[i:i + n])].add(w[i:i + n])
    P, S = max(C.items(), key=lambda t: len(t[1]))
    return P, sorted(S)


def run(mode, n, skel, L, seed=1, max_tries=3000, budget=2_000_000, log=True):
    restricted = mode == 'aa2fr'
    rnd = random.Random(seed)
    W = Word(len(skel) * (n + 3) + 10, restricted)
    assert W.push(skel[0])
    stack = []                      # per inserted block: (word length before it, candidate list, next index)
    best, tries, t0, i = 0, 0, time.time(), 1
    while i < len(skel) and tries < budget:
        if len(stack) < i:          # entering position i: choose candidates
            cand = rnd.sample(L, min(max_tries, len(L)))
            stack.append([W.n, cand, 0])
        base, cand, j = stack[-1]
        ok = False
        while j < len(cand):
            u = cand[j]; j += 1; tries += 1
            if W.push(u):
                if W.push(skel[i]):
                    ok = True; break
                W.pop_to(base)
        stack[-1][2] = j
        if ok:
            i += 1
            if i > best:
                best = i
                if log and best % 5 == 0:
                    print(f'  molecules {best}/{len(skel)}  length {W.n}  tries {tries}  {time.time() - t0:.0f}s', flush=True)
        else:                       # dead end: backtrack one block
            stack.pop()
            if not stack:
                break
            W.pop_to(stack[-1][0])
            i -= 1
    return W.text(), i, tries


if __name__ == '__main__':
    mode, n, src = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    maxmol = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
    Wd = json.load(open('words.json'))
    if mode == 'aa2f':
        bsrc = [Wd['15796'][0]] + Wd['13796'] + [Wd['25379'][0]] + Wd['23379']
    else:
        bsrc = [w for k in ['1928', '2107', '2392', '2500', '3140', '3252', '3268'] for w in Wd[k]]
    P, L = blocks_from(bsrc, n, mode == 'aa2fr')
    skel_word = Wd[src][0] if src in Wd else src
    skel = runs(skel_word)[:maxmol]
    print(f'{mode}: {len(L)} blocks of length {n} with Parikh vector {P}; skeleton {src}, {len(skel)} molecules', flush=True)
    t0 = time.time()
    res, reached, tries = run(mode, n, skel, L, seed)
    print(f'reached {reached}/{len(skel)} molecules, length {len(res)}, tries {tries}, {time.time() - t0:.0f}s')
    out = f'result_{mode}_n{n}_{src[:12]}_s{seed}.txt'
    open(out, 'w').write(res)
    print('saved', out)
