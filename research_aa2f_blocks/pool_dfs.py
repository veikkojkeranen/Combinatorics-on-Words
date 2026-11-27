"""Block-level backtracking with the complete pool of aa2f (aa2fr) words of Parikh vector P.

At skeleton position i, all blocks u of the pool with  ... m_{i-1} u m_i  still aa2f (aa2fr)
are computed, shuffled and tried in turn; dead ends are backtracked.

Usage: python pool_dfs.py <aa2f|aa2fr> Pa Pb Pc <skeleton key or word> [seed] [seconds] [maxmol]
"""
import sys, json, random, time
from aa2f_lib import runs, is_aa2f, is_aa2fr
from insert_dfs import Word
from pool import pool


def fits(W, L, m):
    base, out = W.n, []
    for u in L:
        if W.push(u) and W.push(m):
            out.append(u)
        W.pop_to(base)
    return out


def search(mode, P, skel, seed=1, seconds=100, log=True, L=None):
    restricted = mode == 'aa2fr'
    if L is None:
        L = pool(P, restricted)
    n0 = sum(P)
    rnd = random.Random(seed)
    W = Word(len(skel) * (n0 + 3) + 10, restricted)
    assert W.push(skel[0])
    stack = []
    best_i, best_word, t0, i, nodes = 1, skel[0], time.time(), 1, 0
    while 1 <= i < len(skel) and time.time() - t0 < seconds:
        if len(stack) < i:
            c = fits(W, L, skel[i]); rnd.shuffle(c)
            stack.append([W.n, c, 0])
        fr = stack[-1]
        if fr[2] < len(fr[1]):
            u = fr[1][fr[2]]; fr[2] += 1; nodes += 1
            W.pop_to(fr[0])
            assert W.push(u) and W.push(skel[i])
            i += 1
            if i > best_i:
                best_i, best_word = i, W.text()
                if log and i % 50 == 0:
                    print(f'  molecules {i}/{len(skel)}  length {W.n}  nodes {nodes}  {time.time() - t0:.0f}s', flush=True)
        else:
            stack.pop(); i -= 1
            if stack:
                W.pop_to(stack[-1][0])
    return best_word, best_i, nodes, time.time() - t0, len(L)


if __name__ == '__main__':
    mode = sys.argv[1]
    P = tuple(int(v) for v in sys.argv[2:5])
    src = sys.argv[5]
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    secs = float(sys.argv[7]) if len(sys.argv) > 7 else 100
    maxmol = int(sys.argv[8]) if len(sys.argv) > 8 else 10 ** 9
    Wd = json.load(open('words.json'))
    skel = runs(Wd[src][0] if src in Wd else src)[:maxmol]
    w, bi, nodes, dt, nl = search(mode, P, skel, seed, secs)
    chk = (is_aa2fr if mode == 'aa2fr' else is_aa2f)(w)
    print(f'{mode} P={P} pool {nl}: molecules {bi}/{len(skel)}, length {len(w)}, nodes {nodes}, {dt:.0f}s, verified {chk}')
    open(f'pres_{mode}_P{P[0]}-{P[1]}-{P[2]}_{src[:10]}_s{seed}.txt', 'w').write(w)
