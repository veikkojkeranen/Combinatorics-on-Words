"""Candidates whose block A is a2f but some g(xy) is not: does the triple test (with its
one-block layer) also see the failure, and in which pattern?"""
import json, collections
from carpi_lib import *
R = load_realizable('realizable_23.json')
LW = [long_word(apply(g85, apply(g85, 'a')))]
cands = [('W4', i, a) for i, (a, bad) in enumerate(json.load(open('win4_cands.json')))]
for fam, f in (('F109', 'family109.json'), ('MUT', 'mutants.json')):
    for r in json.load(open(f)):
        if r['result'] == 'pair': cands.append((fam, r['pos'], r['a']))
for r in json.load(open('familySlot.json'))['res']: pass
import itertools
for w4 in itertools.product(LET, repeat=4):
    for w3 in itertools.product(LET, repeat=3):
        a = P16 + ''.join(w4) + U27 + ''.join(w3) + S59
        if is_a2f(a) and condition_i(cyclic(a)): cands.append(('SLOT', ''.join(w4) + '|' + ''.join(w3), a))
out = []
for fam, pos, a in cands:
    m = cyclic(a)
    cl = analyse(m, R, LW, cyclic=True)
    dang = sorted({e['pattern'] for e in cl.values() if e['status'] == 'dangerous'})
    und = sorted({e['pattern'] for e in cl.values() if e['status'] == 'undecided'})
    ver = all(e['verified'] for e in cl.values() if e['status'] == 'dangerous')
    ex = [(''.join(LET[t] for t in k[:3]), list(k[3:]), e['pattern'], e['n'], e['cuts'][0], e['witness'][0], e['witness'][1])
          for k, e in cl.items() if e['status'] == 'dangerous'][:8]
    out.append({'fam': fam, 'pos': pos, 'a': a, 'pairs': condition_i(m), 'dang': dang, 'und': und, 'verified': ver, 'ex': ex})
    print(fam, pos, condition_i(m), dang, und, ver, flush=True)
json.dump(out, open('pairfail.json', 'w'))
print(collections.Counter(tuple(r['dang']) for r in out))
