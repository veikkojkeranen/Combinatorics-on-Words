import sys, time
from csp_h6 import run
rule = sys.argv[1]
for L in [int(a) for a in sys.argv[2:]]:
    F = 3
    while F <= 14:
        nodes, sols, t = run({x: L for x in 'abcdef'}, rule, F, maxsol=1, order='adfbce')
        print(f'{rule} L={L} F={F}: {"yes" if sols else "NO"}  nodes {nodes}  {t:.1f}s', flush=True)
        if not sols: break
        print('      ', ' '.join(sols[0][x] for x in 'abcdef'), flush=True)
        F += 1
