import sys, itertools, json, time
from multiprocessing import Pool
from csp3 import run
RULE = sys.argv[1]; LO, HI = int(sys.argv[2]), int(sys.argv[3])
def job(v):
    lens = dict(zip('abcdef', v))
    nodes, sols, _, t = run(lens, RULE, 6, 1, timeout=600)
    res = {'lens': v, 'F6': bool(sols), 'nodes': nodes, 't': round(t, 1)}
    if sols:
        F = 6; best = sols[0]
        while F < 10:
            n2, s2, _, _ = run(lens, RULE, F + 1, 1, timeout=600)
            if not s2: break
            F += 1; best = s2[0]
        res['maxF'] = F; res['g'] = ' '.join(best[x] for x in 'abcdef')
    return res
if __name__ == '__main__':
    vs = list(itertools.product(range(LO, HI + 1), repeat=6))
    out = open(f'sweep_{RULE}_{LO}{HI}.jsonl', 'w'); t0 = time.time(); k = 0
    with Pool(6) as p:
        for r in p.imap_unordered(job, vs):
            out.write(json.dumps(r) + '\n'); out.flush(); k += 1
            if r['F6']: print('HIT', r, flush=True)
            if k % 200 == 0: print(k, 'done', round(time.time() - t0), 's', flush=True)
    print('finished', k, round(time.time() - t0), 's', flush=True)
