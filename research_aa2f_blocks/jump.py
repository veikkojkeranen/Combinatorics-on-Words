"""Block search with random backjumps (incomplete but escapes dead regions).

Blocks: all aa2f (aa2fr) words whose Parikh vector lies in a given set; molecules x or xxx.
When no progress is made for `patience` steps, backtrack a random number of blocks (up to `jump`).
Usage: python jump.py <mode> <rule equal|cyclic|permuted|near> Pa Pb Pc seconds [seed] [patience] [jump]"""
import sys, random, time
from insert_dfs import Word
from pool import pool
from relax import rule_sets, MOLS
from aa2f_lib import is_aa2f, is_aa2fr


def candidates(W, L, mols):
    base, c = W.n, []
    for u in L:
        if W.push(u):
            b2 = W.n
            for m in mols:
                if W.push(m):
                    c.append((u, m))
                W.pop_to(b2)
        W.pop_to(base)
    return c


def run(mode, Ps, seconds, seed=1, patience=300, jump=12, mols=MOLS, save=None, log=True):
    restricted = mode == 'aa2fr'
    L = [u for P in Ps for u in pool(P, restricted)]
    rnd = random.Random(seed)
    W = Word(2_000_000, restricted); W.push('a')
    stack = []          # [base length, candidates, index]
    need, best, since, t0, steps = True, 'a', 0, time.time(), 0
    nextlog = 1000
    while time.time() - t0 < seconds:
        if need:
            c = candidates(W, L, mols); rnd.shuffle(c)
            stack.append([W.n, c, 0]); need = False
        fr = stack[-1]
        steps += 1; since += 1
        if fr[2] < len(fr[1]):
            u, m = fr[1][fr[2]]; fr[2] += 1
            W.pop_to(fr[0]); W.push(u); W.push(m); need = True
            if W.n > len(best):
                best = W.text(); since = 0
                if log and W.n >= nextlog:
                    print(f'  length {W.n}  blocks {len(stack)}  {time.time() - t0:.0f}s', flush=True)
                    nextlog += 1000
                    if save: open(save, 'w').write(best)
        else:
            stack.pop()
            if not stack:
                break
            W.pop_to(stack[-1][0])
        if since > patience and len(stack) > 2:
            d = rnd.randint(2, min(jump, len(stack) - 1))
            del stack[len(stack) - d:]
            W.pop_to(stack[-1][0]); stack[-1][2] = len(stack[-1][1]) and rnd.randrange(len(stack[-1][1]))
            since = 0
    return best, time.time() - t0, len(L)


if __name__ == '__main__':
    mode, rule = sys.argv[1], sys.argv[2]
    P = tuple(int(v) for v in sys.argv[3:6]); secs = float(sys.argv[6])
    seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    pat = int(sys.argv[8]) if len(sys.argv) > 8 else 300
    jmp = int(sys.argv[9]) if len(sys.argv) > 9 else 12
    Ps = rule_sets(P)[rule]
    name = f'jump_{mode}_{rule}_P{P[0]}{P[1]}{P[2]}_s{seed}.txt'
    w, dt, nl = run(mode, Ps, secs, seed, pat, jmp, save=name)
    ok = (is_aa2fr if mode == 'aa2fr' else is_aa2f)(w)
    open(name, 'w').write(w)
    print(f'{mode} {rule} P={P} vectors {Ps} pool {nl}: length {len(w)} in {dt:.0f}s, verified {ok}; saved {name}', flush=True)
