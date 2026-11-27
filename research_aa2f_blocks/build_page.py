"""Build the working-notes page on equal-Parikh insertions.

Writes ../EqualParikhInsertions_aa2fAndAa2frWordsOver3Letters.html.  Every word shown on the page is
re-verified here (aa2f / aa2fr) and segmented into molecules and blocks.
"""
import itertools, html, json
from aa2f_lib import is_aa2f, is_aa2fr, runs

OUT = '../EqualParikhInsertions_aa2fAndAa2frWordsOver3Letters.html'
perm = lambda P: set(itertools.permutations(P))


def parikh(s):
    return (s.count('a'), s.count('b'), s.count('c'))


def segment(w, Ps, start_len=1):
    """Split w = m0 u1 m1 u2 m2 ... with psi(u_i) in Ps and m_i in {x, xxx} (m0 = w[:start_len])."""
    Ps = set(Ps); lens = sorted({sum(p) for p in Ps}); N = len(w)
    memo = {}

    def go(p):                         # parse block+molecule pairs from p to the end
        if p == N:
            return []
        if p in memo:
            return memo[p]
        res = None
        for L in lens:
            if p + L > N or parikh(w[p:p + L]) not in Ps:
                continue
            q = p + L
            for r in (1, 3):
                m = w[q:q + r]
                if len(m) == r and len(set(m)) == 1:
                    rest = go(q + r)
                    if rest is not None:
                        res = [(w[p:q], m)] + rest; break
            if res is not None:
                break
        memo[p] = res
        return res
    import sys
    sys.setrecursionlimit(100000)
    return w[:start_len], go(start_len)


def col(s):
    return ''.join(f'<span class="{x}">{x}</span>' for x in s)


def seg_html(m0, pairs):
    out = [f'<span class="mol">{col(m0)}</span>']
    for i, (u, m) in enumerate(pairs):
        out.append(f'<span class="blk{i % 2}">{col(u)}</span><span class="mol">{col(m)}</span>')
    return ''.join(out)


def check(w, mode):
    return (is_aa2fr if mode == 'aa2fr' else is_aa2f)(w)


# ---------------------------------------------------------------- words shown on the page
EX111_F = 'aacbbbcacccbcaaacbbbacaaabacccbabbbcbaaacbbbcacccbcaaacbb'
EX111_R = 'aacbbbcacccbcaaacbbbacaaabacccbabbbcbaaacbbbcacccbcaaacbc'
LONG_F = open('var_perm321+432_runs_long_aa2f_s1.txt').read().strip()
LONG_R = open('var_perm321+432_runs_long_aa2fr_s1.txt').read().strip()
PS2 = perm((3, 2, 1)) | perm((4, 3, 2))

words = {}
for key, w, mode, Ps in [('ex111f', EX111_F, 'aa2f', {(1, 1, 1)}), ('ex111r', EX111_R, 'aa2fr', {(1, 1, 1)}),
                         ('longf', LONG_F, 'aa2f', PS2), ('longr', LONG_R, 'aa2fr', PS2)]:
    assert check(w, mode), key
    m0, pairs = segment(w, Ps)
    assert pairs is not None, key
    assert m0 + ''.join(u + m for u, m in pairs) == w
    words[key] = dict(w=w, mode=mode, m0=m0, pairs=pairs, n=len(w), blocks=len(pairs),
                      skel=m0 + ''.join(m for _, m in pairs))
    print(key, len(w), 'blocks', len(pairs), 'verified')

# the example of the question fails by Lemma 1
EXQ = 'abaacccbcccacccbbba'

# ---------------------------------------------------------------- figures
INK = {'a': 'var(--la)', 'b': 'var(--lb)', 'c': 'var(--lc)'}


def fig_structure():
    """m0 u1 m1 u2 m2 u3 m3 schematic."""
    items = [('m', 'a'), ('u', 'u₁'), ('m', 'b'), ('u', 'u₂'), ('m', 'ccc'), ('u', 'u₃'), ('m', 'a'), ('u', 'u₄'), ('m', 'bbb')]
    x, s = 20, ''
    for kind, lab in items:
        if kind == 'u':
            wdt = 120
            s += f'<rect x="{x}" y="30" width="{wdt}" height="34" rx="3" fill="var(--panel)" stroke="var(--ink-faint)"/>'
            s += f'<text x="{x + wdt / 2}" y="52" text-anchor="middle" font-size="15" fill="var(--ink)">{lab}</text>'
            s += f'<text x="{x + wdt / 2}" y="84" text-anchor="middle" font-size="11.5" fill="var(--ink-soft)">ψ = P</text>'
        else:
            wdt = 18 * len(lab)
            s += f'<rect x="{x}" y="30" width="{wdt}" height="34" rx="3" fill="none" stroke="{INK[lab[0]]}" stroke-width="2"/>'
            s += f'<text x="{x + wdt / 2}" y="52" text-anchor="middle" font-size="15" font-weight="700" fill="{INK[lab[0]]}">{lab}</text>'
        x += wdt + 6
    s += f'<text x="20" y="18" font-size="12" fill="var(--ink-soft)">molecules m₀, m₁, … (runs of the skeleton) and inserted words u₁, u₂, … with one Parikh vector P</text>'
    return f'<svg viewBox="0 0 {x + 20} 96" width="{x + 20}" height="96">{s}</svg>'


def fig_lemma1():
    s = ''
    # blocks
    s += '<rect x="20" y="34" width="220" height="34" rx="3" fill="var(--panel)" stroke="var(--ink-faint)"/><text x="130" y="56" text-anchor="middle" font-size="15">uᵢ</text>'
    s += '<rect x="246" y="34" width="22" height="34" rx="3" fill="none" stroke="var(--la)" stroke-width="2"/><text x="257" y="56" text-anchor="middle" font-size="15" font-weight="700" fill="var(--la)">x</text>'
    s += '<rect x="270" y="34" width="22" height="34" rx="3" fill="none" stroke="var(--la)" stroke-width="2"/><text x="281" y="56" text-anchor="middle" font-size="15" font-weight="700" fill="var(--la)">x</text>'
    s += '<rect x="298" y="34" width="220" height="34" rx="3" fill="var(--panel)" stroke="var(--ink-faint)"/><text x="408" y="56" text-anchor="middle" font-size="15">uᵢ₊₁</text>'
    s += '<rect x="20" y="30" width="249" height="42" fill="var(--sq)"/><rect x="269" y="30" width="249" height="42" fill="var(--sq)" opacity=".6"/>'
    s += '<line x1="269" x2="269" y1="24" y2="80" stroke="var(--hl)" stroke-width="2.4"/>'
    s += '<path d="M20,80 L20,86 L268,86 L268,80" fill="none" stroke="var(--hl)" stroke-width="1.3"/><text x="144" y="102" text-anchor="middle" font-size="12.5" fill="var(--hl)">ψ(uᵢx) = P + ψ(x)</text>'
    s += '<path d="M270,80 L270,86 L518,86 L518,80" fill="none" stroke="var(--hl)" stroke-width="1.3"/><text x="394" y="102" text-anchor="middle" font-size="12.5" fill="var(--hl)">ψ(xuᵢ₊₁) = ψ(x) + P</text>'
    s += '<text x="20" y="16" font-size="12" fill="var(--ink-soft)">a molecule xx between two blocks: the two halves have the same Parikh vector</text>'
    return f'<svg viewBox="0 0 540 110" width="540" height="110">{s}</svg>'


def fig_nearmiss():
    """Near misses on the block grid and a killing abelian square aligned with it."""
    units = [('u', 'u₁'), ('m', 'a'), ('u', 'u₂'), ('m', 'b'), ('u', 'u₃'), ('m', 'ccc'), ('u', 'u₄'), ('m', 'a'), ('n', 'u₅')]
    x, s, pos = 20, '', []
    y0 = 104
    for kind, lab in units:
        if kind in 'un':
            wdt = 130
            dash = ' stroke-dasharray="5 4"' if kind == 'n' else ''
            s += f'<rect x="{x}" y="{y0}" width="{wdt}" height="32" rx="3" fill="var(--panel)" stroke="var(--ink-faint)"{dash}/>'
            s += f'<text x="{x + wdt / 2}" y="{y0 + 21}" text-anchor="middle" font-size="14.5">{lab}</text>'
        else:
            wdt = 17 * len(lab)
            s += f'<rect x="{x}" y="{y0}" width="{wdt}" height="32" rx="3" fill="none" stroke="{INK[lab[0]]}" stroke-width="2"/>'
            s += f'<text x="{x + wdt / 2}" y="{y0 + 21}" text-anchor="middle" font-size="14.5" font-weight="700" fill="{INK[lab[0]]}">{lab}</text>'
        pos.append((x, x + wdt)); x += wdt + 4
    W = x + 20
    # near misses above: u1 a u2, u2 b u3 (uxv), u3 ccc u4 as (u3 c) c (c u4), u4 a u5
    arcs = [(0, 2, 'u₁ a u₂'), (2, 4, 'u₂ b u₃'), (4, 6, '(u₃c) c (cu₄)')]
    for k, (i, j, lab) in enumerate(arcs):
        a, b = pos[i][0] + 4, pos[j][1] - 4
        yy = y0 - 10 - 34 * (k % 2)
        s += f'<path d="M{a},{y0 - 2} L{a},{yy} L{b},{yy} L{b},{y0 - 2}" fill="none" stroke="var(--fd)" stroke-width="1.6"/>'
        s += f'<text x="{(a + b) / 2}" y="{yy - 5}" text-anchor="middle" font-size="11.5" fill="var(--ink-soft)" stroke="var(--fig)" stroke-width="5" paint-order="stroke">{lab}</text>'
    s += f'<text x="20" y="18" font-size="12" fill="var(--ink-soft)">every junction carries a uxv near miss, and consecutive near misses share an inserted word</text>'
    # killing square below: first half from start of u2 to start of u4, second half into u5
    c0, c1 = pos[4][0], pos[6][0]
    c2 = c1 + (c1 - c0)
    yb = y0 + 44
    s += f'<rect x="{c0}" y="{y0 - 3}" width="{c1 - c0}" height="38" fill="var(--sq)"/><rect x="{c1}" y="{y0 - 3}" width="{c2 - c1}" height="38" fill="var(--sq)" opacity=".6"/>'
    for cx in (c0, c1, c2):
        s += f'<line x1="{cx}" x2="{cx}" y1="{y0 - 6}" y2="{yb + 4}" stroke="var(--hl)" stroke-width="2.2"/>'
    s += f'<text x="{c1 - 6}" y="{yb + 16}" text-anchor="end" font-size="12" fill="var(--hl)">first half: whole inserted words and molecules</text>'
    s += f'<text x="{c2 + 6}" y="{yb + 34}" text-anchor="end" font-size="12" fill="var(--hl)">second half: whole ones, then a prefix of the new word</text>'
    s += f'<text x="20" y="{yb + 60}" font-size="12" fill="var(--ink-soft)">a typical killing abelian square: start and middle cut at junctions, end cut inside the new inserted word u₅ (dashed)</text>'
    return f'<svg viewBox="0 0 {W} {yb + 72}" width="{W}" height="{yb + 72}">{s}</svg>'


def fig_bars():
    rows = [('plain letter-by-letter search', 3052, 1591, False),
            ('one P: exact maximum, P = (1,1,1)', 57, 57, True),
            ('one P = (4,4,4), connectors ≤ 5 letters', 155, 124, False),
            ('3 cyclic permutations of (4,3,2)', 381, 203, False),
            ('6 permutations of (4,3,2)', 351, 315, False),
            ('permutations of (4,3,2), connectors ≤ 6', 515, 439, False),
            ('permutations of (3,2,1) and (4,3,2)', 1553, 513, False)]
    W, x0, scale, y = 980, 330, 600 / 3100, 34
    s = (f'<rect x="{x0}" y="8" width="11" height="11" fill="var(--fd)"/><text x="{x0 + 16}" y="18" font-size="12" fill="var(--ink-soft)">aa2f</text>'
         f'<rect x="{x0 + 70}" y="8" width="11" height="11" fill="var(--fc)"/><text x="{x0 + 86}" y="18" font-size="12" fill="var(--ink-soft)">aa2fr</text>')
    for lab, f, r, exact in rows:
        s += f'<text x="{x0 - 10}" y="{y + 15}" text-anchor="end" font-size="12.5" fill="var(--ink)">{html.escape(lab)}</text>'
        for k, (v, c) in enumerate(((f, 'var(--fd)'), (r, 'var(--fc)'))):
            yy = y + k * 12
            s += f'<rect x="{x0}" y="{yy}" width="{max(2, v * scale):.1f}" height="10" fill="{c}"><title>{lab}: {v} letters</title></rect>'
            s += f'<text x="{x0 + max(2, v * scale) + 5:.1f}" y="{yy + 9}" font-size="11" fill="var(--ink-soft)">{v}{" (exact)" if exact else ""}</text>'
        y += 34
    for t in (0, 1000, 2000, 3000):
        s += f'<line x1="{x0 + t * scale:.1f}" x2="{x0 + t * scale:.1f}" y1="28" y2="{y - 6}" stroke="var(--rule)"/><text x="{x0 + t * scale:.1f}" y="{y + 8}" text-anchor="middle" font-size="11" fill="var(--ink-faint)">{t}</text>'
    return f'<svg viewBox="0 0 {W} {y + 16}" width="{W}" height="{y + 16}">{s}</svg>'


def _cells(s, x0, y, cw=22, ch=26):
    out = ''
    for k, c in enumerate(s):
        out += (f'<rect x="{x0 + k * cw}" y="{y}" width="{cw}" height="{ch}" fill="var(--panel)" stroke="var(--rule)"/>'
                f'<text x="{x0 + k * cw + cw / 2}" y="{y + 18}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK[c]}">{c}</text>')
    return out


def _brace(a, b, y, lab, color='var(--hl)', up=False, size=12):
    d = -6 if up else 6
    ty = y - 6 if up else y + 18
    return (f'<path d="M{a + 2},{y} L{a + 2},{y + d} L{b - 2},{y + d} L{b - 2},{y}" fill="none" stroke="{color}" stroke-width="1.4"/>'
            f'<text x="{(a + b) / 2}" y="{ty + (d if up else 0)}" text-anchor="middle" font-size="{size}" fill="{color}">{lab}</text>')


def fig_kinds():
    """The two kinds of near misses, with examples from aa2f23379 (half length h = 4)."""
    cw, x0, s = 30, 20, ''
    y = 30
    s += f'<text x="{x0}" y="{y - 12}" font-size="12.5" fill="var(--ink-soft)">uxv: ψ(u) = ψ(v); deleting x gives an abelian square</text>'
    s += _cells('acccbccca', x0, y, cw)
    s += _brace(x0, x0 + 4 * cw, y + 30, 'u (h = 4 letters)')
    s += _brace(x0 + 4 * cw, x0 + 5 * cw, y + 30, 'x', 'var(--fd)')
    s += _brace(x0 + 5 * cw, x0 + 9 * cw, y + 30, 'v (h = 4 letters)')
    s += f'<text x="{x0 + 9 * cw + 20}" y="{y + 18}" font-size="12.5" fill="var(--ink-soft)">ψ(u) = ψ(v) = (1, 0, 3)</text>'
    y = 130
    s += f'<text x="{x0}" y="{y - 12}" font-size="12.5" fill="var(--ink-soft)">uv: |u| = |v|, and the Parikh vectors differ by one exchanged letter</text>'
    s += _cells('acccbccc', x0, y, cw)
    s += _brace(x0, x0 + 4 * cw, y + 30, 'u (h = 4 letters)')
    s += _brace(x0 + 4 * cw, x0 + 8 * cw, y + 30, 'v (h = 4 letters)')
    s += f'<text x="{x0 + 9 * cw + 20}" y="{y + 18}" font-size="12.5" fill="var(--ink-soft)">ψ(u) = (1, 0, 3), ψ(v) = (0, 1, 3): one a exchanged for b</text>'
    return f'<svg viewBox="0 0 760 190" width="760" height="190">{s}</svg>'


def fig_dist():
    """Cuts, junctions and the distance d (schematic: one box per letter, n0 = 4)."""
    parts = [('m', 'a'), ('u', 'acbc'), ('m', 'b'), ('u', 'cabc'), ('m', 'aaa'), ('u', 'bcab'), ('m', 'c'), ('n', 'abca')]
    cw, x0, y = 38, 20, 132
    s, pos, J = '', 0, []
    for kind, t in parts:
        if kind in 'un':
            J.append(pos)
        for k, c in enumerate(t):
            xx = x0 + (pos + k) * cw
            fill = 'var(--panel)' if kind in 'un' else 'none'
            dash = ' stroke-dasharray="4 3"' if kind == 'n' else ''
            stroke = INK[c] if kind == 'm' else 'var(--ink-faint)'
            s += f'<rect x="{xx + 2}" y="{y}" width="{cw - 4}" height="26" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="{2 if kind == "m" else 1}"{dash}/>'
        pos += len(t)
        if kind == 'u':
            J.append(pos)
    for lab, a, b2 in [('u₁', 1, 5), ('u₂', 6, 10), ('u₃', 13, 17), ('new inserted word', 18, 22)]:
        s += f'<text x="{x0 + (a + b2) / 2 * cw}" y="{y + 44}" text-anchor="middle" font-size="12.5" fill="var(--ink-soft)">{lab}</text>'
    for j in J:
        xx = x0 + j * cw
        s += f'<line x1="{xx}" x2="{xx}" y1="{y - 6}" y2="{y + 32}" stroke="var(--fd)" stroke-width="3"/>'
    s += f'<text x="{x0}" y="{y + 66}" font-size="12.5" fill="var(--fd)">blue lines: junctions (an inserted word starts or ends there)</text>'

    def triple(c, yy, col, lab):
        out = f'<text x="{x0}" y="{yy - 22}" font-size="12.5" fill="{col}" stroke="var(--fig)" stroke-width="6" paint-order="stroke">{lab}</text>'
        for k, cc in enumerate(c):
            xx = x0 + cc * cw
            out += f'<line x1="{xx}" x2="{xx}" y1="{yy}" y2="{y}" stroke="{col}" stroke-width="2"/>'
            out += f'<text x="{xx}" y="{yy - 5}" text-anchor="middle" font-size="12.5" fill="{col}">c{"₀₁₂"[k]}</text>'
        out += f'<rect x="{x0 + c[0] * cw + 2}" y="{yy + 4}" width="{(c[1] - c[0]) * cw - 4}" height="7" fill="{col}" opacity=".45"/>'
        out += f'<rect x="{x0 + c[1] * cw + 2}" y="{yy + 4}" width="{(c[2] - c[1]) * cw - 4}" height="7" fill="{col}" opacity=".25"/>'
        return out
    s += triple((6, 13, 20), 40, 'var(--hl)', 'killing abelian square, half length h = 7: c₀ and c₁ are junctions, so d = 0')
    s += triple((10, 15, 20), 96, 'var(--ink-soft)', 'control, same end, h′ = 5: c₀ is a junction, c₁ is 2 letters from the nearest junction, so d = 2')
    import re as _re
    labs = _re.findall(r'<text[^>]*paint-order="stroke">[^<]*</text>', s)
    s = _re.sub(r'<text[^>]*paint-order="stroke">[^<]*</text>', '', s) + ''.join(labs)
    W = x0 + 22 * cw + 30
    return f'<svg viewBox="0 0 {W} {y + 76}" width="{W}" height="{y + 76}">{s}</svg>'


def fig_chain():
    """Definition of a chained near miss (schematic, h = 5)."""
    h, cw, x0 = 5, 30, 20
    s = ''

    def nm(start, y, kind, lab):
        out, p = '', start
        out += f'<rect x="{x0 + p * cw}" y="{y}" width="{h * cw}" height="26" fill="var(--panel)" stroke="var(--hl)"/><text x="{x0 + (p + h / 2) * cw}" y="{y + 18}" text-anchor="middle" font-size="13">first half</text>'
        p += h
        if kind == 'x':
            out += f'<rect x="{x0 + p * cw}" y="{y}" width="{cw}" height="26" fill="none" stroke="var(--fd)" stroke-width="2"/><text x="{x0 + (p + .5) * cw}" y="{y + 18}" text-anchor="middle" font-size="13" fill="var(--fd)">x</text>'
            p += 1
        out += f'<rect x="{x0 + p * cw}" y="{y}" width="{h * cw}" height="26" fill="var(--panel)" stroke="var(--hl)"/><text x="{x0 + (p + h / 2) * cw}" y="{y + 18}" text-anchor="middle" font-size="13">second half</text>'
        out += f'<text x="{x0 + (p + h) * cw + 12}" y="{y + 18}" font-size="12.5" fill="var(--ink-soft)">{lab}</text>'
        return out, p
    xs = x0 + (h + 1) * cw
    s += f'<rect x="{xs - cw}" y="36" width="{2 * cw}" height="96" fill="var(--sq)"/>'
    s += f'<line x1="{xs}" x2="{xs}" y1="36" y2="132" stroke="var(--hl)" stroke-width="1.6" stroke-dasharray="4 3"/>'
    a, s2 = nm(0, 44, 'x', 'a near miss uxv with half length h')
    b2, _ = nm(s2, 98, 'v', 'a near miss uv with the same h, starting at the second half')
    s += a + b2
    s += f'<text x="{xs - cw}" y="150" font-size="12.5" fill="var(--hl)">shaded: allowed starts of the next near miss (one letter before, at, or after the second half)</text>'
    s += f'<text x="{x0}" y="20" font-size="12.5" fill="var(--ink-soft)">the upper near miss is chained: a near miss of the same half length starts within one letter of its second half</text>'
    return f'<svg viewBox="0 0 960 162" width="960" height="162">{s}</svg>'


page = open('page_template.html', encoding='utf-8').read()
rep = {
    '{{FIG_STRUCT}}': fig_structure(),
    '{{FIG_L1}}': fig_lemma1(),
    '{{FIG_BARS}}': fig_bars(),
    '{{FIG_NM}}': fig_nearmiss(),
    '{{FIG_KINDS}}': fig_kinds(),
    '{{FIG_DIST}}': fig_dist(),
    '{{FIG_CHAIN}}': fig_chain(),
    '{{EXQ}}': col(EXQ),
}
for k in words:
    d = words[k]
    rep['{{SEG_' + k + '}}'] = seg_html(d['m0'], d['pairs'])
    rep['{{N_' + k + '}}'] = str(d['n'])
    rep['{{B_' + k + '}}'] = str(d['blocks'])
    rep['{{SK_' + k + '}}'] = col(d['skel'])
    rep['{{SKOK_' + k + '}}'] = 'aa2f' if is_aa2f(d['skel']) else 'not aa2f'
for a, b in rep.items():
    page = page.replace(a, b)
import re
page = re.sub(r'\((\d+), (\d+), (\d+)\)', lambda m: '(' + ',&nbsp;'.join(m.groups()) + ')', page)   # vectors never break
assert '{{' not in page, page[page.index('{{'):page.index('{{') + 40]
open(OUT, 'w', encoding='utf-8').write(page)
print('written', OUT, len(page))
