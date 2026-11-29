# Builds the page on the near miss  c u_4975 b v_4975 a  of aa2f25379.
# Usage:  python build_page.py      (run from this folder or anywhere)
# Reads   ../research_4to3/data/len25379.txt
# Writes  ../TheLongNearMiss_cU4975bV4975a_InAa2f25379-MirroredParikhDifferences.html
import math, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORD = os.path.join(ROOT, 'research_4to3', 'data', 'len25379.txt')
TEMPLATE = os.path.join(HERE, 'page_template.html')
OUT = os.path.join(ROOT, 'TheLongNearMiss_cU4975bV4975a_InAa2f25379-MirroredParikhDifferences.html')

IDX = {'a': 0, 'b': 1, 'c': 2}
LV = {'a': 'var(--la)', 'b': 'var(--lb)', 'c': 'var(--lc)'}
SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')


def f(x):
    return ('%.1f' % x).rstrip('0').rstrip('.')


def halo(fs=12):
    return 'stroke="var(--fig)" stroke-width="%d" paint-order="stroke"' % (5 if fs < 14 else 6)


# ------------------------------------------------------------------ data
w = open(WORD).read().strip()
assert len(w) == 25379 and set(w) == set('abc')
L = 4975
P = [(0, 0, 0)]
for ch in w:
    p = list(P[-1]); p[IDX[ch]] += 1; P.append(tuple(p))


def psi(i, j):  # Parikh vector of w[i:j]
    return tuple(P[j][t] - P[i][t] for t in range(3))


# find the near miss of half length L again (and check that none is longer)
hits = [i for i in range(len(w) - 2 * L) if psi(i, i + L) == psi(i + L + 1, i + 2 * L + 1)]
assert hits == [2342], hits
longer = [(h, i) for h in range(L + 1, len(w) // 2) for i in range(len(w) - 2 * h)
          if psi(i, i + h) == psi(i + h + 1, i + 2 * h + 1)]
assert longer == []
i0 = 2342                                  # 0-based start of u
u, x, v = w[i0:i0 + L], w[i0 + L], w[i0 + L + 1:i0 + 2 * L + 1]
left, right = w[i0 - 1], w[i0 + 2 * L + 1]
assert x == 'b' and u[0] == 'c' and v[-1] == 'c' and left == 'c' and right == 'a'
PU = tuple(u.count(ch) for ch in 'abc'); assert PU == tuple(v.count(ch) for ch in 'abc')
# the notebook position {1343, 11293} refers to the middle part w[1000:24379]
assert w[1000:24379].find(u + x + v) + 1 == 1343
pos_c, pos_u, pos_b, pos_v, pos_a = i0, i0 + 1, i0 + L + 1, i0 + L + 2, i0 + 2 * L + 2  # 1-based
# aa2f sanity on the factor's frame: b u b v and u b v b would be abelian squares
assert psi(i0 - 1, i0 + L) != psi(i0 + L, i0 + 2 * L + 1)

ur = u[::-1]
D = [(0, 0, 0)]
for k in range(L):
    d = list(D[-1]); d[IDX[v[k]]] += 1; d[IDX[ur[k]]] -= 1; D.append(tuple(d))
assert D[L] == (0, 0, 0)
zeros = [k for k in range(L + 1) if D[k] == (0, 0, 0)]
assert zeros == [0, 4967, 4973, 4974, 4975], zeros
Dnext = tuple(D[L][t] + (t == IDX[right]) - (t == IDX[left]) for t in range(3))
same = sum(ur[k] == v[k] for k in range(L))
pairs = collections.Counter((ur[k], v[k]) for k in range(L))
ext = {t: (min(range(L + 1), key=lambda k: D[k][t]), max(range(L + 1), key=lambda k: D[k][t])) for t in range(3)}
# forward reading for comparison
F = [(0, 0, 0)]
for k in range(L):
    d = list(F[-1]); d[IDX[v[k]]] += 1; d[IDX[u[k]]] -= 1; F.append(tuple(d))
fzeros = [k for k in range(L + 1) if F[k] == (0, 0, 0)]
supD = [max(abs(t) for t in p) for p in D]
supF = [max(abs(t) for t in p) for p in F]
kmaxD = max(range(L + 1), key=lambda k: supD[k]); kmaxF = max(range(L + 1), key=lambda k: supF[k])

print('factor ok: u at', pos_u, 'b at', pos_b, 'a at', pos_a, 'psi', PU)
print('zeros', zeros, 'same-letter steps', same, 'extremes', {('abc'[t]): (D[ext[t][0]][t], D[ext[t][1]][t]) for t in range(3)})

# ------------------------------------------------------------------ figure 1: overview rainbow
def fig_overview():
    W, H = 1000, 452
    N = 2 * L + 3                     # c u b v a
    y0 = 352
    X = lambda p: 40 + p * 920 / (N - 1)   # p = 0 .. N-1 inside the factor
    s = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="Overview of the factor c u b v a">' % (W, H, W, H)]
    s.append('<text x="20" y="20" font-size="12.5" fill="var(--ink-soft)">the j-th a, b and c met on the left of the middle b, joined to the j-th a, b and c met on its right (every 6th pair drawn)</text>')
    pb = L + 1                        # factor index of the middle b
    for ch in 'abc':
        lft = [pb - 1 - k for k in range(L) if ur[k] == ch]
        rgt = [pb + 1 + k for k in range(L) if v[k] == ch]
        assert len(lft) == len(rgt)
        d = []
        for j in range(0, len(lft), 6):
            x1, x2 = X(lft[j]), X(rgt[j]); r = (x2 - x1) / 2
            d.append('M%s %sA%s %s 0 0 1 %s %s' % (f(x1), y0, f(r), f(r * 0.64), f(x2), y0))
        s.append('<path d="%s" fill="none" stroke="%s" stroke-width=".8" opacity=".62"/>' % (''.join(d), LV[ch]))
    # the whole near miss: u and v as one arc centred at b
    x1, x2 = X(1), X(N - 2); r = (x2 - x1) / 2
    s.append('<path d="M%s %sA%s %s 0 0 1 %s %s" fill="none" stroke="var(--ink)" stroke-width="1.8"/>' % (f(x1), y0, f(r), f(r * 0.64), f(x2), y0))
    top = y0 - r * 0.64
    s.append('<text x="500" y="%s" text-anchor="middle" font-size="13" fill="var(--ink)" %s>ψ(u₄₉₇₅) = ψ(v₄₉₇₅) = (%d, %d, %d)</text>' % (f(top - 8), halo(13), *PU))
    # bands for u and v
    s.append('<rect x="58" y="%d" width="424" height="14" rx="3" fill="var(--panel)" stroke="var(--ink-faint)"/>' % y0)
    s.append('<rect x="518" y="%d" width="424" height="14" rx="3" fill="var(--panel)" stroke="var(--ink-faint)"/>' % y0)
    s.append('<text x="270" y="%d" text-anchor="middle" font-size="13.5" fill="var(--ink)">u₄₉₇₅ (read from the b to the left)</text>' % (y0 + 34))
    s.append('<text x="730" y="%d" text-anchor="middle" font-size="13.5" fill="var(--ink)">v₄₉₇₅ (read from the b to the right)</text>' % (y0 + 34))
    s.append('<text x="64" y="%d" font-size="11" font-weight="700" fill="var(--lc)">c</text>' % (y0 + 11))
    s.append('<text x="936" y="%d" text-anchor="end" font-size="11" font-weight="700" fill="var(--lc)">c</text>' % (y0 + 11))
    # arrows of the reading directions
    s.append('<path d="M470 %d L80 %d M86 %d L80 %d L86 %d" fill="none" stroke="var(--ink-faint)" stroke-width="1.2"/>' % (y0 + 46, y0 + 46, y0 + 42, y0 + 46, y0 + 50))
    s.append('<path d="M530 %d L920 %d M914 %d L920 %d L914 %d" fill="none" stroke="var(--ink-faint)" stroke-width="1.2"/>' % (y0 + 46, y0 + 46, y0 + 42, y0 + 46, y0 + 50))
    # the three separating letters, dramatic tiles
    for xc, ch, lab in ((40, 'c', '%d' % pos_c), (500, 'b', '%d' % pos_b), (960, 'a', '%d' % pos_a)):
        s.append('<rect x="%d" y="%d" width="34" height="34" rx="6" fill="var(--fig)" stroke="%s" stroke-width="3.2"/>' % (xc - 17, y0 - 10, LV[ch]))
        s.append('<text x="%d" y="%d" text-anchor="middle" font-size="24" font-weight="700" fill="%s">%s</text>' % (xc, y0 + 15, LV[ch], ch))
        s.append('<text x="%d" y="%d" text-anchor="middle" font-size="11" fill="var(--ink-soft)">%s</text>' % (xc, y0 + 76, lab))
    s.append('<text x="500" y="%d" text-anchor="middle" font-size="11" fill="var(--ink-faint)">positions in aa2f25379</text>' % (y0 + 94))
    s.append('</svg>')
    return ''.join(s)


# ------------------------------------------------------------------ figure 2: the main curves
def fig_main():
    W, H = 1000, 540
    x0, x1 = 84, 884
    X = lambda k: x0 + k * (x1 - x0) / L
    lo, hi = -90, 95
    yt, yb = 74, 444
    Y = lambda d: yt + (hi - d) * (yb - yt) / (hi - lo)
    s = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="Running difference of Parikh vectors">' % (W, H, W, H)]
    for g in (-80, -40, 0, 40, 80):
        s.append('<line x1="%d" x2="%d" y1="%s" y2="%s" stroke="%s" stroke-width="%s"/>' % (x0, x1, f(Y(g)), f(Y(g)), 'var(--ink-faint)' if g == 0 else 'var(--rule)', '1.2' if g == 0 else '1'))
        s.append('<text x="%d" y="%s" text-anchor="end" font-size="11.5" fill="var(--ink-soft)">%s</text>' % (x0 - 8, f(Y(g) + 4), ('−%d' % -g) if g < 0 else g))
    for t in (1000, 2000, 3000, 4000):
        s.append('<line x1="%s" x2="%s" y1="%d" y2="%d" stroke="var(--rule)"/>' % (f(X(t)), f(X(t)), yt, yb))
        s.append('<text x="%s" y="%d" text-anchor="middle" font-size="11.5" fill="var(--ink-soft)">%d</text>' % (f(X(t)), yb + 18, t))
    s.append('<text x="%s" y="%d" text-anchor="middle" font-size="12" fill="var(--ink-soft)">k, the number of letters read on each side of the middle b</text>' % (f((x0 + x1) / 2), yb + 40))
    for t, ch in enumerate('abc'):
        pts = ' '.join('%s,%s' % (f(X(k)), f(Y(D[k][t]))) for k in range(L + 1))
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.3" stroke-linejoin="round"/>' % (pts, LV[ch]))
    # legend
    lx = 84
    for t, ch in enumerate('abc'):
        s.append('<line x1="%d" x2="%d" y1="26" y2="26" stroke="%s" stroke-width="3"/>' % (lx, lx + 22, LV[ch]))
        s.append('<text x="%d" y="30" font-size="12.5" fill="var(--ink)">D<tspan font-size="9.5" dy="3">%s</tspan><tspan dy="-3">(k)</tspan></text>' % (lx + 28, ch))
        lx += 108
    s.append('<text x="410" y="30" font-size="12" fill="var(--ink-soft)">D(k) = ψ(first k letters of v) − ψ(first k letters of u read backwards)</text>')
    # extremes
    lab = [(0, 0, 'min'), (2, 1, 'max'), (1, 1, 'max')]
    for t, which, nm in lab:
        k = ext[t][which]; d = D[k][t]
        dy = -12 if which == 1 else 20
        s.append('<circle cx="%s" cy="%s" r="3.2" fill="%s"/>' % (f(X(k)), f(Y(d)), LV['abc'[t]]))
        s.append('<text x="%s" y="%s" text-anchor="middle" font-size="11.5" fill="%s" %s>%s at k = %d</text>' % (f(X(k)), f(Y(d) + dy), LV['abc'[t]], halo(), ('−%d' % -d) if d < 0 else d, k))
    # the middle b: a tall green rule and a big tile
    s.append('<line x1="%d" x2="%d" y1="%d" y2="%d" stroke="var(--lb)" stroke-width="3"/>' % (x0, x0, yt - 6, yb))
    s.append('<rect x="%d" y="%d" width="34" height="34" rx="6" fill="var(--fig)" stroke="var(--lb)" stroke-width="3.2"/>' % (x0 - 17, yt - 40 + 0))
    s.append('<text x="%d" y="%d" text-anchor="middle" font-size="24" font-weight="700" fill="var(--lb)">b</text>' % (x0, yt - 15))
    s.append('<text x="%d" y="%d" font-size="11.5" fill="var(--lb)" %s>k = 0: start at the middle b</text>' % (x0 + 24, yt - 18, halo()))
    # the end: u and v cancel, and the outer letters c and a
    xe = X(L)
    s.append('<line x1="%s" x2="%s" y1="%d" y2="%d" stroke="var(--hl)" stroke-width="3"/>' % (f(xe), f(xe), yt - 6, yb))
    s.append('<circle cx="%s" cy="%s" r="5" fill="var(--fig)" stroke="var(--hl)" stroke-width="2.4"/>' % (f(xe), f(Y(0))))
    s.append('<text x="%s" y="%d" text-anchor="end" font-size="11.5" fill="var(--hl)" %s>k = 4975: D = (0, 0, 0)</text>' % (f(xe - 8), yt - 18, halo()))
    s.append('<line x1="%s" x2="%s" y1="%s" y2="%s" stroke="var(--ink-faint)" stroke-dasharray="3 3"/>' % (f(xe), f(xe + 26), f(Y(0)), f(Y(0))))
    bx = 930
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="11" fill="var(--ink-soft)">next letters</text>' % (bx, f(Y(0) - 80)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="11" fill="var(--ink-soft)">left</text>' % (bx, f(Y(0) - 62)))
    s.append('<rect x="%d" y="%s" width="34" height="34" rx="6" fill="var(--fig)" stroke="var(--lc)" stroke-width="3.2"/>' % (bx - 17, f(Y(0) - 54)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="24" font-weight="700" fill="var(--lc)">c</text>' % (bx, f(Y(0) - 29)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="12" font-weight="700" fill="var(--hl)">≠</text>' % (bx, f(Y(0) + 4)))
    s.append('<rect x="%d" y="%s" width="34" height="34" rx="6" fill="var(--fig)" stroke="var(--la)" stroke-width="3.2"/>' % (bx - 17, f(Y(0) + 20)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="24" font-weight="700" fill="var(--la)">a</text>' % (bx, f(Y(0) + 45)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="11" fill="var(--ink-soft)">right</text>' % (bx, f(Y(0) + 70)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="11" fill="var(--ink-soft)">D(4976) =</text>' % (bx, f(Y(0) + 96)))
    s.append('<text x="%d" y="%s" text-anchor="middle" font-size="11" fill="var(--ink-soft)">(1, 0, −1)</text>' % (bx, f(Y(0) + 111)))
    s.append('</svg>')
    return ''.join(s)


# ------------------------------------------------------------------ figures 3 and 4: zooms with letters
def fig_zoom(k0, k1, start):
    # columns k = k0+1 .. k1, plus a frame column (the b at the start, or the outer letters at the end)
    n = k1 - k0
    cw = 14
    W = 1000
    x0 = 100 if start else 76
    s = []
    ys = [D[k][t] for k in range(k0, k1 + 1) for t in range(3)]
    if not start:
        ys += list(Dnext)
    lo, hi = min(ys + [0]) - 1, max(ys + [0]) + 1
    yt, yb = 110, 290
    Y = lambda d: yt + (hi - d) * (yb - yt) / (hi - lo)
    X = lambda k: x0 + (k - k0) * cw            # right edge of column k
    H = 340
    s.append('<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img">' % (W, H, W, H))
    ru, rv = 30, 62                              # rows of the letters
    s.append('<text x="%d" y="%d" text-anchor="end" font-size="12.5" fill="var(--ink-soft)">ū</text>' % (x0 - (34 if start else 8), ru + 13))
    s.append('<text x="%d" y="%d" text-anchor="end" font-size="12.5" fill="var(--ink-soft)">v</text>' % (x0 - (34 if start else 8), rv + 13))
    for k in range(k0 + 1, k1 + 1):
        xc = X(k) - cw / 2
        for row, ch in ((ru, ur[k - 1]), (rv, v[k - 1])):
            s.append('<rect x="%s" y="%d" width="%d" height="18" rx="2" fill="var(--panel)"/>' % (f(X(k) - cw + 1), row, cw - 2))
            s.append('<text x="%s" y="%d" text-anchor="middle" font-size="12" font-weight="700" fill="%s">%s</text>' % (f(xc), row + 13, LV[ch], ch))
        if ur[k - 1] == v[k - 1]:
            s.append('<line x1="%s" x2="%s" y1="%d" y2="%d" stroke="var(--ink-faint)" stroke-width="1"/>' % (f(xc), f(xc), ru + 19, rv - 1))
    # grid and zero line
    for g in range(math.ceil(lo), math.floor(hi) + 1):
        if g % (2 if hi - lo < 16 else 5) == 0:
            s.append('<line x1="%d" x2="%s" y1="%s" y2="%s" stroke="%s"/>' % (x0, f(X(k1) + (cw if not start else 0)), f(Y(g)), f(Y(g)), 'var(--ink-faint)' if g == 0 else 'var(--rule)'))
            s.append('<text x="%d" y="%s" text-anchor="end" font-size="11" fill="var(--ink-soft)">%s</text>' % (x0 - 6, f(Y(g) + 4), ('−%d' % -g) if g < 0 else g))
    # step curves
    for t, ch in enumerate('abc'):
        d = ['M%s %s' % (f(X(k0)), f(Y(D[k0][t])))]
        for k in range(k0 + 1, k1 + 1):
            d.append('V%sH%s' % (f(Y(D[k][t])), f(X(k)))) if False else d.append('H%sV%s' % (f(X(k) - cw / 2), f(Y(D[k][t]))))
            d.append('H%s' % f(X(k)))
        s.append('<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" opacity=".95" transform="translate(0 %s)"/>' % (''.join(d), LV[ch], f((t - 1) * 1.6)))
        if not start:
            s.append('<path d="M%s %s H%s V%s H%s" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="3 3" transform="translate(0 %s)"/>' % (f(X(k1)), f(Y(D[k1][t])), f(X(k1) + cw / 2), f(Y(Dnext[t])), f(X(k1) + cw), LV[ch], f((t - 1) * 1.6)))
    # zeros
    for k in zeros:
        if k0 <= k <= k1:
            s.append('<circle cx="%s" cy="%s" r="4.5" fill="none" stroke="var(--hl)" stroke-width="2"/>' % (f(X(k)), f(Y(0))))
    # tick labels
    for k in range(k0, k1 + 1):
        nearz = any(abs(k - z) <= 3 for z in zeros if z != k)
        if (k in zeros and k != 4974) or (k % 10 == 0 and not (nearz and not start)) or (k == k1 and start):
            s.append('<text x="%s" y="%d" text-anchor="middle" font-size="10.5" fill="var(--ink-soft)">%d</text>' % (f(X(k)), yb + 18, k))
    s.append('<text x="%s" y="%d" text-anchor="middle" font-size="12" fill="var(--ink-soft)">k</text>' % (f(X(k1) + (cw if not start else 0) + 14), yb + 18))
    if start:
        xb = x0 - 15
        s.append('<rect x="%d" y="%d" width="28" height="50" rx="6" fill="var(--fig)" stroke="var(--lb)" stroke-width="3.2"/>' % (xb - 14, ru))
        s.append('<text x="%d" y="%d" text-anchor="middle" font-size="24" font-weight="700" fill="var(--lb)">b</text>' % (xb, ru + 34))
        s.append('<line x1="%d" x2="%d" y1="%d" y2="%d" stroke="var(--lb)" stroke-width="3"/>' % (x0, x0, ru + 52, yb))
    else:
        xo = X(k1)
        s.append('<line x1="%s" x2="%s" y1="%d" y2="%d" stroke="var(--hl)" stroke-width="3"/>' % (f(xo), f(xo), ru - 8, yb))
        for row, ch in ((ru, left), (rv, right)):
            s.append('<rect x="%s" y="%d" width="22" height="26" rx="5" fill="var(--fig)" stroke="%s" stroke-width="3"/>' % (f(xo + 4), row - 4, LV[ch]))
            s.append('<text x="%s" y="%d" text-anchor="middle" font-size="18" font-weight="700" fill="%s">%s</text>' % (f(xo + 15), row + 15, LV[ch], ch))
        s.append('<text x="%s" y="%d" font-size="11.5" fill="var(--hl)" %s>outer letters</text>' % (f(xo + 32), ru + 13, halo()))
        s.append('<text x="%s" y="%d" font-size="11.5" fill="var(--hl)" %s>c ≠ a: it stops</text>' % (f(xo + 32), rv + 13, halo()))
    s.append('</svg>')
    return ''.join(s)


# ------------------------------------------------------------------ figure 5: the walk in the plane
def fig_walk():
    e = {0: (0.0, -1.0), 1: (-math.sqrt(3) / 2, 0.5), 2: (math.sqrt(3) / 2, 0.5)}
    pts = [(sum(p[t] * e[t][0] for t in range(3)), sum(p[t] * e[t][1] for t in range(3))) for p in D]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    W, H = 760, 620
    sc = min(560 / (max(xs) - min(xs)), 470 / (max(ys) - min(ys)))
    cx = 380 - sc * (max(xs) + min(xs)) / 2; cy = 330 - sc * (max(ys) + min(ys)) / 2
    T = lambda p: (cx + sc * p[0], cy + sc * p[1])
    s = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="The difference D(k) as a closed walk in the plane">' % (W, H, W, H)]
    ox, oy = T((0, 0))
    for t, ch in enumerate('abc'):
        ex, ey = e[t]
        s.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="var(--rule)" stroke-width="1.2"/>' % (f(ox - ex * 600), f(oy - ey * 600), f(ox + ex * 600), f(oy + ey * 600)))
    s.append('<rect x="0" y="0" width="%d" height="%d" fill="none"/>' % (W, H))
    # gradient along k: blue -> violet -> orange
    stops = [(0x3D, 0x8B, 0xF2), (0x9A, 0x5F, 0xD8), (0xE0, 0x6A, 0x3A)]
    def col(tf):
        if tf < .5:
            a, b, q = stops[0], stops[1], tf * 2
        else:
            a, b, q = stops[1], stops[2], tf * 2 - 1
        return '#%02X%02X%02X' % tuple(round(a[i] + (b[i] - a[i]) * q) for i in range(3))
    seg = 50
    for j in range(seg):
        k1, k2 = j * L // seg, (j + 1) * L // seg
        pp = ' '.join('%s,%s' % tuple(f(c) for c in T(pts[k])) for k in range(k1, k2 + 1))
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/>' % (pp, col((j + .5) / seg)))
    # axis labels: direction in which D_x grows
    for t, ch in enumerate('abc'):
        ex, ey = e[t]
        lx, ly = ox + ex * 250, oy + ey * 250
        lx = min(max(lx, 30), W - 30); ly = min(max(ly, 22), H - 60)
    lab = {0: (ox, 22, 'middle'), 1: (40, None, 'start'), 2: (W - 40, None, 'end')}
    for t, ch in enumerate('abc'):
        ex, ey = e[t]
        if t == 0:
            lx, ly = ox + 12, 30
        else:
            r = (330 if t == 1 else W - 40 - ox) / abs(ex)
            r = min(r, (H - 70 - oy) / ey)
            lx, ly = ox + ex * r, oy + ey * r
        s.append('<text x="%s" y="%s" text-anchor="%s" font-size="12.5" font-weight="700" fill="%s" %s>more %s in v</text>' % (f(lx), f(ly), 'start' if t == 0 else ('start' if t == 1 else 'end'), LV[ch], halo(), ch))
    # extreme point and the origin
    far = max(range(L + 1), key=lambda k: pts[k][0] ** 2 + pts[k][1] ** 2)
    fx, fy = T(pts[far])
    s.append('<circle cx="%s" cy="%s" r="4" fill="var(--ink)"/>' % (f(fx), f(fy)))
    s.append('<text x="%s" y="%s" text-anchor="%s" font-size="11.5" fill="var(--ink)" %s>k = %d, D = (%s)</text>' % (f(fx + (10 if fx < 380 else -10)), f(fy + 4), 'start' if fx < 380 else 'end', halo(), far, ', '.join(str(t).replace('-', '−') for t in D[far])))
    s.append('<circle cx="%s" cy="%s" r="7" fill="var(--fig)" stroke="var(--lb)" stroke-width="3"/>' % (f(ox), f(oy)))
    s.append('<text x="%s" y="%s" font-size="11.5" fill="var(--ink)" %s>origin: k = 0 (the b) and k = 4975</text>' % (f(ox + 12), f(oy + 20), halo()))
    # colour key for k
    kx, ky = 40, H - 26
    for j in range(40):
        s.append('<rect x="%s" y="%d" width="5.2" height="10" fill="%s"/>' % (f(kx + j * 5), ky, col((j + .5) / 40)))
    s.append('<text x="%d" y="%d" font-size="11" fill="var(--ink-soft)">0</text>' % (kx, ky - 4))
    s.append('<text x="%d" y="%d" text-anchor="end" font-size="11" fill="var(--ink-soft)">4975</text>' % (kx + 200, ky - 4))
    s.append('<text x="%d" y="%d" font-size="11" fill="var(--ink-soft)">k along the walk</text>' % (kx + 212, ky + 9))
    s.append('</svg>')
    return ''.join(s), far


# ------------------------------------------------------------------ figure 6: two readings compared
def fig_compare():
    W, H = 1000, 270
    x0, x1 = 84, 960
    X = lambda k: x0 + k * (x1 - x0) / L
    hi = 90
    yt, yb = 40, 210
    Y = lambda d: yb - d * (yb - yt) / hi
    s = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img">' % (W, H, W, H)]
    for g in (0, 30, 60, 90):
        s.append('<line x1="%d" x2="%d" y1="%s" y2="%s" stroke="var(--rule)"/>' % (x0, x1, f(Y(g)), f(Y(g))))
        s.append('<text x="%d" y="%s" text-anchor="end" font-size="11.5" fill="var(--ink-soft)">%d</text>' % (x0 - 8, f(Y(g) + 4), g))
    for t in (0, 1000, 2000, 3000, 4000, 4975):
        s.append('<text x="%s" y="%d" text-anchor="middle" font-size="11.5" fill="var(--ink-soft)">%d</text>' % (f(X(t)), yb + 18, t))
    s.append('<polyline points="%s" fill="none" stroke="var(--ink-faint)" stroke-width="1.3"/>' % ' '.join('%s,%s' % (f(X(k)), f(Y(supF[k]))) for k in range(L + 1)))
    s.append('<polyline points="%s" fill="none" stroke="var(--hl)" stroke-width="1.5"/>' % ' '.join('%s,%s' % (f(X(k)), f(Y(supD[k]))) for k in range(L + 1)))
    s.append('<line x1="%d" x2="%d" y1="20" y2="20" stroke="var(--hl)" stroke-width="3"/><text x="%d" y="24" font-size="12" fill="var(--ink)">mirrored reading: u backwards, v forwards (from the b)</text>' % (x0, x0 + 22, x0 + 28))
    s.append('<line x1="%d" x2="%d" y1="20" y2="20" stroke="var(--ink-faint)" stroke-width="3"/><text x="%d" y="24" font-size="12" fill="var(--ink)">plain reading: u and v both forwards</text>' % (x0 + 470, x0 + 492, x0 + 498))
    s.append('<text x="%s" y="%d" text-anchor="middle" font-size="12" fill="var(--ink-soft)">k</text>' % (f((x0 + x1) / 2), yb + 40))
    s.append('</svg>')
    return ''.join(s)


# ------------------------------------------------------------------ assemble
def wcol(word):
    return ''.join('<span class="%s">%s</span>' % (ch, ch) for ch in word)


walk_svg, far = fig_walk()
rows = []
for k in zeros[1:]:
    ol, orr = (ur + left)[k], (v + right)[k]
    rows.append('<tr><td class="n">%d</td><td class="n">%d</td><td class="n">%d</td><td class="n">%d</td><td class="w">%s&nbsp;&nbsp;%s</td><td>%s</td></tr>' % (
        k, 2 * k + 1, pos_b - k, pos_b + k, wcol(ol), wcol(orr),
        'equal outer letters: it extends' if ol == orr else 'outer letters differ: maximal'))
ptab = []
for a1 in 'abc':
    ptab.append('<tr><th class="w %s">%s</th>%s<td class="n">%d</td></tr>' % (a1, a1, ''.join('<td class="n">%d</td>' % pairs[(a1, b1)] for b1 in 'abc'), sum(pairs[(a1, b1)] for b1 in 'abc')))
ptab.append('<tr><th>total</th>%s<td class="n">%d</td></tr>' % (''.join('<td class="n">%d</td>' % sum(pairs[(a1, b1)] for a1 in 'abc') for b1 in 'abc'), L))

subs = {
    'FIG_OVERVIEW': fig_overview(),
    'FIG_MAIN': fig_main(),
    'FIG_START': fig_zoom(0, 60, True),
    'FIG_END': fig_zoom(L - 50, L, False),
    'FIG_WALK': walk_svg,
    'FIG_COMPARE': fig_compare(),
    'ZERO_ROWS': ''.join(rows),
    'PAIR_ROWS': ''.join(ptab),
    'U_HEAD': wcol(u[:40]), 'U_TAIL': wcol(u[-40:]), 'V_HEAD': wcol(v[:40]), 'V_TAIL': wcol(v[-40:]),
    'POS_C': str(pos_c), 'POS_U': str(pos_u), 'POS_U_END': str(pos_u + L - 1), 'POS_B': str(pos_b),
    'POS_V': str(pos_v), 'POS_V_END': str(pos_v + L - 1), 'POS_A': str(pos_a),
    'PA': str(PU[0]), 'PB': str(PU[1]), 'PC': str(PU[2]),
    'SAME': str(same), 'SAME_PCT': '%.1f' % (100 * same / L),
    'AMIN': '−%d' % -D[ext[0][0]][0], 'AMIN_K': str(ext[0][0]), 'AMAX': str(D[ext[0][1]][0]),
    'BMIN': '−%d' % -D[ext[1][0]][1], 'BMAX': str(D[ext[1][1]][1]), 'BMAX_K': str(ext[1][1]),
    'CMIN': '−%d' % -D[ext[2][0]][2], 'CMAX': str(D[ext[2][1]][2]), 'CMAX_K': str(ext[2][1]),
    'FAR_K': str(far), 'FAR_D': '(' + ',&nbsp;'.join(str(t).replace('-', '−') for t in D[far]) + ')',
    'SUPD': str(supD[kmaxD]), 'SUPD_K': str(kmaxD), 'SUPF': str(supF[kmaxF]), 'SUPF_K': str(kmaxF),
    'FZEROS': str(len(fzeros) - 1),
}
html = open(TEMPLATE, encoding='utf8').read()
for key, val in subs.items():
    html = html.replace('{{%s}}' % key, val)
assert '{{' not in html, html[html.index('{{'):html.index('{{') + 40]
open(OUT, 'w', encoding='utf8', newline='\n').write(html)
print('wrote', OUT, len(html), 'bytes')
print(subs['FAR_K'], subs['FAR_D'], 'supD', subs['SUPD'], subs['SUPD_K'], 'supF', subs['SUPF'], subs['SUPF_K'], 'fzeros', fzeros)
