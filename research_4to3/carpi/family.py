import sys, json, time, collections
from carpi_lib import *

def test_family(muts, R, LW, log=True):
    out = []
    t0 = time.time()
    for kind, i, a in muts:
        m = cyclic(a)
        rec = {'kind': kind, 'pos': i, 'a': a}
        if not is_a2f(a):
            rec['result'] = 'block'          # g(a) itself contains an abelian square
            sq = all_squares(a, first=True)[0]
            rec['square'] = sq
            out.append(rec); continue
        bad = condition_i(m)
        if bad:
            rec['result'] = 'pair'           # g(xy) contains an abelian square
            rec['pairs'] = bad
            out.append(rec); continue
        M = block_matrix(m)
        if round(np.linalg.det(M)) == 0:
            rec['result'] = 'dependent'; out.append(rec); continue
        cl = analyse(m, R, LW, cyclic=True)
        dang = [(k, e) for k, e in cl.items() if e['status'] == 'dangerous']
        und = [(k, e) for k, e in cl.items() if e['status'] == 'undecided']
        rec['nclasses'] = len(cl)
        rec['patterns_dangerous'] = sorted({e['pattern'] for k, e in dang})
        rec['patterns_undecided'] = sorted({e['pattern'] for k, e in und})
        rec['dangerous'] = [{'key': ''.join(LET[t] for t in k[:3]), 'c': list(k[3:]), 'pattern': e['pattern'],
                             'n': e['n'], 'cuts': e['cuts'][:3], 'witness': e['witness'][0], 'k': e['witness'][1],
                             'verified': e['verified']} for k, e in dang]
        rec['undecided'] = [{'key': ''.join(LET[t] for t in k[:3]), 'c': list(k[3:]), 'pattern': e['pattern'],
                             'n': e['n'], 'cuts': e['cuts'][:3]} for k, e in und]
        rec['result'] = 'fails' if dang else ('undecided' if und else 'passes')
        out.append(rec)
        if log: print(kind, i, rec['result'], rec['patterns_dangerous'], rec['patterns_undecided'], round(time.time() - t0), flush=True)
    
    return out
