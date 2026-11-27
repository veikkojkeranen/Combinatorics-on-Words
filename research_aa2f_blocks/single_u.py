"""One fixed block u; the backtracking chooses only the molecules (x or xxx) between copies of u."""
import sys, random, time, json
from insert_dfs import Word
from pool import pool

MOLS = ('a', 'b', 'c', 'aaa', 'bbb', 'ccc')

def grow(u, restricted=False, seconds=5, maxblocks=10**6, mols=MOLS, start='a', seed=1):
    rnd = random.Random(seed)
    W = Word(maxblocks * (len(u) + 3) + 10, restricted); W.push(start)
    stack, need, best, t0 = [], True, (0, start), time.time()
    while time.time() - t0 < seconds and len(stack) < maxblocks:
        if need:
            base, c = W.n, []
            if W.push(u):
                b2 = W.n
                for m in mols:
                    if W.push(m): c.append(m)
                    W.pop_to(b2)
            W.pop_to(base); rnd.shuffle(c); stack.append([base, c, 0]); need = False
        fr = stack[-1]
        if fr[2] < len(fr[1]):
            m = fr[1][fr[2]]; fr[2] += 1
            W.pop_to(fr[0]); W.push(u); W.push(m); need = True
            if len(stack) > best[0]: best = (len(stack), W.text())
        else:
            stack.pop()
            if not stack: break
            W.pop_to(stack[-1][0])
    return best

if __name__ == '__main__':
    P = tuple(int(v) for v in sys.argv[1:4]); r = len(sys.argv) > 4 and sys.argv[4] == 'r'
    nsample = int(sys.argv[5]) if len(sys.argv) > 5 else 200
    L = pool(P, r); rnd = random.Random(7); S = rnd.sample(L, min(nsample, len(L)))
    res = []
    t0 = time.time()
    for u in S:
        nb, w = grow(u, r, seconds=0.5, maxblocks=60)
        res.append((nb, u))
    res.sort(reverse=True)
    print(P, 'aa2fr' if r else 'aa2f', 'pool', len(L), 'top', res[:6], f'{time.time()-t0:.0f}s')
    json.dump(res, open(f'single_{"r" if r else "f"}_{P[0]}-{P[1]}-{P[2]}.json', 'w'))
