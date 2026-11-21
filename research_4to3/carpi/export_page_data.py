"""Collect the data that the HTML page embeds: page_data.json."""
import json, collections
from carpi_lib import *

R = load_realizable('realizable_23.json')
LW = [long_word(apply(g85, apply(g85, 'a')))]


def morph_record(name, m, note, cyclic_sym=True):
    cl = analyse(m, R, LW, cyclic=cyclic_sym)
    rows = []
    for k, e in cl.items():
        rows.append({'x': ''.join(LET[t] for t in k[:3]), 'c': list(k[3:]), 'p': e['pattern'], 'n': e['n'],
                     'cuts': e['cuts'][:4], 's': e['status'],
                     'w': e['witness'][0] if 'witness' in e else None,
                     'k': e['witness'][1] if 'witness' in e else None})
    rows.sort(key=lambda r: ({'dangerous': 0, 'undecided': 1, 'trivial': 2}[r['s']], SPAN[r['p']], r['p'], -r['n']))
    return {'name': name, 'note': note, 'blocks': m, 'classes': rows,
            'det': int(round(np.linalg.det(block_matrix(m)))), 'M': block_matrix(m).tolist()}


data = {'morphisms': []}
data['morphisms'].append(morph_record('g85', g85, 'a2f endomorphism (Keränen 1992), cyclic a→b→c→d→a'))
data['morphisms'].append(morph_record('g98', g98, 'endomorphism of 2002, cyclic a→d→c→b→a; not a2f'))
data['morphisms'].append(morph_record('g109,1', g109, 'first of the 12 cyclic endomorphisms behind σ109 (w4 = abcd, w3 = acd)'))

fam109 = json.load(open('family109.json'))
famS = json.load(open('familySlot.json'))
PF = json.load(open('pairfail.json'))
SP = {'XXX': 1, 'XXY': 2, 'XYY': 2, 'XYX': 3, 'XYZ': 3}
picked, seen = [], set()
for r in PF:
    sp = min((SP[p] for p in r['dang']), default=0)
    if sp and sp not in seen and r['fam'] in ('W4', 'SLOT'):
        seen.add(sp); picked.append((r, sp))
for r, sp in sorted(picked, key=lambda t: t[1]):
    if r['fam'] == 'W4':          # name the rewritten letters of g85(a), positions counted from 1
        A0, A1 = g85[0] if isinstance(g85, list) else g85['a'], r['a']
        d = [j for j in range(len(A0)) if A0[j] != A1[j]]
        nm = 'g85 (%s→%s at %d–%d)' % (A0[d[0]:d[-1] + 1], A1[d[0]:d[-1] + 1], d[0] + 1, d[-1] + 1)
    else:
        nm = 'g109 slot ' + str(r['pos'])
    data['morphisms'].append(morph_record(nm, cyclic(r['a']), 'candidate with an a2f block that fails condition (i); smallest dangerous span %d' % sp))
data['atlas'] = {p: [[c, s, l] for c, s, l, *_ in v] for p, v in json.load(open('atlas.json')).items()}
mut = json.load(open('mutants.json'))
data['families'] = {
  'mut': dict(collections.Counter(r['result'] for r in mut)),
  'f109': dict(collections.Counter(r['result'] for r in fam109)),
  'slot': dict(famS['stats']) | {'passes': sum(r['result'] == 'passes' for r in famS['res'])},
}
data['pairfail'] = [{'fam': r['fam'], 'pos': r['pos'], 'dang': r['dang'], 'npairs': len(r['pairs']),
                     'span': min((SP[p] for p in r['dang']), default=0), 'ex': r['ex'][:3]} for r in PF]
json.dump(data, open('page_data.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
print('written', len(json.dumps(data)))
