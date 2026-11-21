"""Two test families for the enhanced Carpi test.

F109: the 24 x 6 cyclic morphisms A = p16 w4 u27 w3 s59 with w4 any permutation of abcd
      and w3 any permutation of acd (the paper's 12 a2f ones are among them).
RAND: random cyclic candidates g(a) of modulus m (m = 20..60) that pass Carpi's
      condition (i).  No cyclic a2f morphism of modulus < 85 exists, so each of these must
      fail; the test shows where.
"""
import sys, json, random, itertools, collections
from carpi_lib import *
from family import test_family

R = load_realizable(sys.argv[1] if len(sys.argv) > 1 else 'realizable_23.json')
LW = [long_word(apply(g85, apply(g85, 'a')))]

f109 = []
for a in itertools.permutations('abcd'):
    for b in itertools.permutations('acd'):
        f109.append(('F', ''.join(a) + '|' + ''.join(b), P16 + ''.join(a) + U27 + ''.join(b) + S59))
res109 = test_family(f109, R, LW, log=False)
json.dump(res109, open('family109.json', 'w'))
print('F109', collections.Counter(r['result'] for r in res109))

# random a2f words that pass condition (i) as cyclic morphisms
random.seed(2026)


def random_a2f(m):
    w = []
    P = [[0, 0, 0, 0]]
    steps = 0
    def ok():
        n = len(w); Pn = P[n]
        for p in range(1, n // 2 + 1):
            A = P[n - p]; B = P[n - 2 * p]
            if all(Pn[t] - A[t] == A[t] - B[t] for t in range(4)):
                return False
        return True
    def dfs():
        nonlocal steps
        steps += 1
        if steps > 20000:
            return False
        if len(w) == m:
            return True
        for x in random.sample(range(4), 4):
            if w and w[-1] == x:
                continue
            q = P[-1][:]; q[x] += 1; P.append(q); w.append(x)
            if ok() and dfs():
                return True
            w.pop(); P.pop()
        return False
    w.append(0); P.append([1, 0, 0, 0])
    return ''.join(LET[t] for t in w) if dfs() else None


cands = []
tries = collections.Counter()
for m in range(20, 61, 2):
    got = 0
    for _ in range(4000):
        a = random_a2f(m)
        if not a:
            continue
        tries[m] += 1
        mm = cyclic(a)
        if condition_i(mm):
            continue
        if round(np.linalg.det(block_matrix(mm))) == 0:
            continue
        cands.append(('R', m, a)); got += 1
        if got >= 12:
            break
print('random candidates', len(cands), dict(tries))
resR = test_family(cands, R, LW, log=False)
json.dump(resR, open('familyRand.json', 'w'))
print('RAND', collections.Counter(r['result'] for r in resR))
for r in resR:
    print(r['pos'], r['result'], r.get('patterns_dangerous'), r.get('patterns_undecided'))
