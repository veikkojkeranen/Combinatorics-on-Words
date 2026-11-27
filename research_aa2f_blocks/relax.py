"""Free-skeleton block search with relaxed block rules.

A rule is a set of Parikh vectors; every block must be an aa2f (aa2fr) word whose Parikh vector is in
the set.  Molecules between blocks: x or xxx.  Reports how far a time-bounded backtracking gets.
"""
import sys, random, time, itertools
from insert_dfs import Word
from pool import pool
from aa2f_lib import is_aa2f, is_aa2fr

MOLS = ('a', 'b', 'c', 'aaa', 'bbb', 'ccc')


def rule_sets(P):
    a, b, c = P
    cyc = sorted({(a, b, c), (b, c, a), (c, a, b)})
    allperm = sorted(set(itertools.permutations(P)))
    near = sorted({tuple(P[k] + (k == i) - (k == j) for k in range(3)) for i in range(3) for j in range(3)})
    return {'equal': [tuple(P)], 'cyclic': cyc, 'permuted': allperm, 'near': near}


def search(mode, Ps, seconds=60, seed=1, mols=MOLS, start='a', log=False):
    restricted = mode == 'aa2fr'
    L = [u for P in Ps for u in pool(P, restricted)]
    rnd = random.Random(seed)
    W = Word(400000, restricted); W.push(start)
    stack, need, best, t0, nodes = [], True, (0, start), time.time(), 0
    while time.time() - t0 < seconds:
        if need:
            base, c = W.n, []
            for u in L:
                if W.push(u):
                    b2 = W.n
                    for m in mols:
                        if W.push(m):
                            c.append((u, m))
                        W.pop_to(b2)
                W.pop_to(base)
            rnd.shuffle(c); stack.append([base, c, 0]); need = False
        fr = stack[-1]
        if fr[2] < len(fr[1]):
            u, m = fr[1][fr[2]]; fr[2] += 1; nodes += 1
            W.pop_to(fr[0]); W.push(u); W.push(m); need = True
            if W.n > len(best[1]):
                best = (len(stack), W.text())
                if log and len(stack) % 20 == 0:
                    print(f'   blocks {len(stack)} length {W.n} {time.time() - t0:.0f}s', flush=True)
        else:
            stack.pop()
            if not stack:
                return best, nodes, time.time() - t0, len(L), True
            W.pop_to(stack[-1][0])
    return best, nodes, time.time() - t0, len(L), False


if __name__ == '__main__':
    mode = sys.argv[1]; P = tuple(int(v) for v in sys.argv[2:5]); secs = float(sys.argv[5])
    for name, Ps in rule_sets(P).items():
        (nb, w), nodes, dt, nl, exh = search(mode, Ps, secs)
        ok = (is_aa2fr if mode == 'aa2fr' else is_aa2f)(w)
        print(f'{mode} P={P} {name:9s} {len(Ps)} vectors, pool {nl:6d}: blocks {nb:4d}, length {len(w):5d}, '
              f'{"exhausted" if exh else "time limit"}, verified {ok}', flush=True)
