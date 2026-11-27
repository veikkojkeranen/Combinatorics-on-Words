"""Slot relaxation: blocks with Parikh vector P that share one fixed middle part (positions k .. n0-k);
only the first k and last k letters vary.  Usage: python slots.py <mode> Pa Pb Pc k seconds nfamilies"""
import sys, collections, time
from pool import pool
import relax
from aa2f_lib import is_aa2f, is_aa2fr

mode = sys.argv[1]; P = tuple(int(v) for v in sys.argv[2:5]); k = int(sys.argv[5])
secs = float(sys.argv[6]); nf = int(sys.argv[7])
L = pool(P, mode == 'aa2fr'); n0 = sum(P)
fam = collections.defaultdict(list)
for u in L:
    fam[u[k:n0 - k]].append(u)
top = sorted(fam.items(), key=lambda t: -len(t[1]))[:nf]
for mid, F in top:
    # run relax.search on this family by monkeypatching the pool
    relax.pool = lambda Pv, r, F=F: F
    (nb, w), nodes, dt, nl, exh = relax.search(mode, [P], secs)
    ok = (is_aa2fr if mode == 'aa2fr' else is_aa2f)(w)
    print(f'{mode} P={P} slots k={k} middle {mid}: family {len(F)}, blocks {nb}, length {len(w)}, '
          f'{"exhausted" if exh else "time limit"}, verified {ok}', flush=True)
