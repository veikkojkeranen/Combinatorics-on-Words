"""Enhanced Carpi test on one-step mutants of g85 (cyclic morphisms).

Mutants: (T) swap two adjacent different letters of g85(a); (S) replace one letter of
g85(a) by another letter.  The images of b, c, d are the cyclic shifts, as for g85.
Output: mutants.json with, for every mutant, the outcome of the test.
"""
import sys, json, time, collections
from carpi_lib import *

R = load_realizable(sys.argv[1] if len(sys.argv) > 1 else 'realizable_20.json')
LW = [long_word(apply(g85, apply(g85, 'a')))]

muts = []
s = G85A
for i in range(len(s) - 1):
    if s[i] != s[i + 1]:
        muts.append(('T', i, s[:i] + s[i + 1] + s[i] + s[i + 2:]))
for i in range(len(s)):
    for y in LET:
        if y != s[i]:
            muts.append(('S', i, s[:i] + y + s[i + 1:]))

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
    print(kind, i, rec['result'], rec['patterns_dangerous'], rec['patterns_undecided'], round(time.time() - t0), flush=True)

json.dump(out, open('mutants.json', 'w'))
print(collections.Counter(r['result'] for r in out))
