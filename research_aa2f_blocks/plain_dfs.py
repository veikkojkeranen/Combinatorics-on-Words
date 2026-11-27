"""Baseline: plain letter-by-letter backtracking for aa2f (aa2fr) words, time-bounded."""
import sys, random, time
from insert_dfs import Word

def search(mode, seconds, seed=1):
    W = Word(400000, mode == 'aa2fr'); rnd = random.Random(seed)
    stack, best, t0 = [], 0, time.time()
    opts = lambda: rnd.sample('abc', 3)
    stack.append([0, opts(), 0])
    while stack and time.time() - t0 < seconds:
        fr = stack[-1]
        if fr[2] < 3:
            x = fr[1][fr[2]]; fr[2] += 1
            W.pop_to(fr[0])
            if W.push(x):
                best = max(best, W.n); stack.append([W.n, opts(), 0])
        else:
            stack.pop()
    return best

if __name__ == '__main__':
    for mode in ['aa2f', 'aa2fr']:
        print(mode, 'plain backtracking reaches length', search(mode, float(sys.argv[1])), flush=True)
