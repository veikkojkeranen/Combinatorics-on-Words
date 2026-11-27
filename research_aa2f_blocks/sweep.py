"""Parallel runs of the compiled searches.  Each job: (kind, mode, rule, P, budget, patience, jump, seed)."""
import sys, json, time, itertools
import numpy as np
from multiprocessing import Pool


def job(args):
    kind, mode, rule, P, budget, pat, jmp, seed = args
    from fast import block_search, plain_search, to_str, make_pool, mol_arrays
    from pool import pool
    from relax import rule_sets
    from aa2f_lib import is_aa2f, is_aa2fr
    r = mode == 'aa2fr'
    t = time.time()
    if kind == 'plain':
        w, s = plain_search(200000, budget, pat, jmp, r, seed)
    else:
        Ps = rule_sets(tuple(P))[rule]
        L = [u for p in Ps for u in pool(p, r)]
        A, Ln = make_pool(L); Mo, Ml = mol_arrays()
        w, s = block_search(A, Ln, Mo, Ml, np.array([0], np.int8), 200000, budget, pat, jmp, r, seed)
    x = to_str(w)
    ok = (is_aa2fr if r else is_aa2f)(x) if len(x) < 6000 else None
    name = f'fw_{kind}_{mode}_{rule}_{"".join(map(str, P))}_p{pat}_j{jmp}_s{seed}.txt'
    open(name, 'w').write(x)
    return dict(kind=kind, mode=mode, rule=rule, P=P, pat=pat, jump=jmp, seed=seed, length=len(x),
                secs=round(time.time() - t, 1), verified=ok, file=name)


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    jobs = [tuple(j) for j in spec]
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 10) as p:
        for res in p.imap_unordered(job, jobs):
            print(json.dumps(res), flush=True)
