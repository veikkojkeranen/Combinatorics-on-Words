"""Sweep all length vectors in {LO..HI}^6 at a fixed F; prints the vectors with a solution."""
import sys, itertools, json, time
from multiprocessing import Pool
from csp3 import run
RULE, F, LO, HI = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
def job(v):
    nodes, sols, _, t = run(dict(zip('abcdef', v)), RULE, F, 1, timeout=600)
    return {'lens': v, 'ok': bool(sols), 'g': ' '.join(sols[0][x] for x in 'abcdef') if sols else '', 't': round(t, 1)}
if __name__ == '__main__':
    vs = list(itertools.product(range(LO, HI + 1), repeat=6)); t0 = time.time()
    with open(f'sweepF{F}_{RULE}_{LO}{HI}.jsonl', 'w') as out, Pool(12) as p:
        n = 0
        for r in p.imap_unordered(job, vs):
            out.write(json.dumps(r) + '\n'); n += r['ok']
    print('finished F', F, 'vectors with solutions:', n, 'of', len(vs), round(time.time() - t0), 's', flush=True)
