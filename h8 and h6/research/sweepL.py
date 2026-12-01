"""Sweep image-length vectors in {LO..HI}^6 for g on h6^omega at a fixed F (lcsp.run), in parallel.
Output: one JSON line per vector with status yes / NO / timeout, the search nodes per level, and g."""
import sys, itertools, json, time
from multiprocessing import Pool
import lcsp
RULE, F, LO, HI = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
NP = int(sys.argv[5]) if len(sys.argv) > 5 else 28
TO = int(sys.argv[6]) if len(sys.argv) > 6 else 1200
def job(v):
    st, nodes, sols, t = lcsp.run(dict(zip('abcdef', v)), RULE, F, 1, timeout=TO)
    return {'lens': v, 'status': st, 'nodes': nodes, 'g': ' '.join(sols[0][x] for x in 'abcdef') if sols else '', 't': round(t, 1)}
if __name__ == '__main__':
    t0 = time.time()
    for La in range(LO, HI + 1):
        for Lb in range(LO, HI + 1): lcsp.cached(La, Lb, RULE)
    print('caches ready', round(time.time() - t0), 's', flush=True)
    vs = list(itertools.product(range(LO, HI + 1), repeat=6)); cnt = {'yes': 0, 'NO': 0, 'timeout': 0}
    with open(f'sweepL_{RULE}_F{F}_{LO}_{HI}.jsonl', 'w') as out, Pool(NP) as p:
        for n, r in enumerate(p.imap_unordered(job, vs, chunksize=4), 1):
            out.write(json.dumps(r) + '\n'); out.flush(); cnt[r['status']] += 1
            if n % 100 == 0 or r['status'] != 'NO':
                print(n, 'of', len(vs), cnt, round(time.time() - t0), 's', r['lens'] if r['status'] != 'NO' else '', r['g'], flush=True)
    print('finished', RULE, 'F', F, cnt, round(time.time() - t0), 's', flush=True)
