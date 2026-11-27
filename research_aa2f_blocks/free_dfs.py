"""Block-level backtracking with a free skeleton: after each block u (Parikh vector P) any
molecule from MOLS may follow.  Usage: python free_dfs.py <aa2f|aa2fr> Pa Pb Pc [seed] [seconds] [1 = single letters only]"""
import sys, random, time
from aa2f_lib import is_aa2f, is_aa2fr
from insert_dfs import Word
from pool import pool


def search(mode, P, seed=1, seconds=100, mols=('a', 'b', 'c', 'aaa', 'bbb', 'ccc'), log=True, start='a'):
    restricted = mode == 'aa2fr'
    L = pool(P, restricted); rnd = random.Random(seed)
    W = Word(400000, restricted); assert W.push(start)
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
            W.pop_to(fr[0]); assert W.push(u) and W.push(m); need = True
            if W.n > len(best[1]):
                best = (len(stack), W.text())
                if log and len(stack) % 25 == 0:
                    print(f'  blocks {len(stack)} length {W.n} nodes {nodes} {time.time() - t0:.0f}s', flush=True)
        else:
            stack.pop()
            if not stack:
                break
            W.pop_to(stack[-1][0])
    return best, nodes, time.time() - t0, len(L)


if __name__ == '__main__':
    mode = sys.argv[1]; P = tuple(int(v) for v in sys.argv[2:5])
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    secs = float(sys.argv[6]) if len(sys.argv) > 6 else 100
    mols = ('a', 'b', 'c') if (len(sys.argv) > 7 and sys.argv[7] == '1') else ('a', 'b', 'c', 'aaa', 'bbb', 'ccc')
    (nb, w), nodes, dt, nl = search(mode, P, seed, secs, mols)
    chk = (is_aa2fr if mode == 'aa2fr' else is_aa2f)(w)
    print(f'{mode} P={P} pool {nl}: blocks {nb}, length {len(w)}, nodes {nodes}, {dt:.0f}s, verified {chk}')
    open(f'free_{mode}_P{P[0]}-{P[1]}-{P[2]}_s{seed}.txt', 'w').write(w)
