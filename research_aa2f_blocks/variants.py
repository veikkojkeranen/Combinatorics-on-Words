"""Parallel runs of block_search for general variants.
A variant: name, mode, list of block Parikh vectors, connector spec, budget, cmax, seed.
Connector spec: 'runs' (x, xxx) or 'aa2f<k>' (all aa2f/aa2fr words of length 1..k that are not
abelian squares themselves; xx is excluded by the even-molecule lemma)."""
import sys, json, time, itertools
import numpy as np
from multiprocessing import Pool


def connectors(spec, restricted):
    from aa2f_lib import is_aa2f, pure_square
    if spec == 'runs':
        return ['a', 'b', 'c', 'aaa', 'bbb', 'ccc']
    k = int(spec[4:]); out = []
    for n in range(1, k + 1):
        for t in itertools.product('abc', repeat=n):
            s = ''.join(t)
            if not is_aa2f(s) or (restricted and pure_square(s) is not None):
                continue
            if n % 2 == 0 and sorted(s[:n // 2]) == sorted(s[n // 2:]):
                continue          # (u c1)(c2 u') would be an abelian square
            out.append(s)
    return out


def job(v):
    from fast import block_search, to_str, make_pool
    from pool import pool
    from aa2f_lib import is_aa2f, is_aa2fr
    r = v['mode'] == 'aa2fr'
    L = [u for p in v['P'] for u in pool(tuple(p), r)]
    C = connectors(v['conn'], r)
    A, Ln = make_pool(L); Mo, Ml = make_pool(C)
    t = time.time()
    w, s = block_search(A, Ln, Mo, Ml, np.array([0], np.int8), 300000, v['budget'], 5000, 20, r, v['seed'], v['cmax'])
    x = to_str(w)
    ok = (is_aa2fr if r else is_aa2f)(x) if len(x) < 8000 else None
    open(f"var_{v['name']}_{v['mode']}_s{v['seed']}.txt", 'w').write(x)
    return dict(name=v['name'], mode=v['mode'], blocks=len(L), connectors=len(C), length=len(x),
                secs=round(time.time() - t, 1), verified=ok)


if __name__ == '__main__':
    V = json.load(open(sys.argv[1]))
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 12) as p:
        for res in p.imap_unordered(job, V):
            print(json.dumps(res), flush=True)
