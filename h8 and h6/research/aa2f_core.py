"""Core tests for aa2f / aa2fr over {a,b,c}: no abelian square uv with |u| = |v| >= 2;
aa2fr additionally forbids a run of exactly two equal letters inside the word."""
def new_square(s, cnt):
    """cnt[i] = (#a,#b) in s[:i]. True if some abelian square with half >= 2 ends at len(s)."""
    n = len(s); e = cnt[n]
    for h in range(2, n // 2 + 1):
        m = cnt[n - h]; b = cnt[n - 2 * h]
        if 2 * m[0] == e[0] + b[0] and 2 * m[1] == e[1] + b[1]:
            return True
    return False

def is_aa2f(s):
    cnt = [(0, 0)]
    for i, x in enumerate(s):
        a, b = cnt[-1]
        cnt.append((a + (x == 'a'), b + (x == 'b')))
        if new_square(s[:i + 1], cnt):
            return False
    return True

def has_pure_square(s):
    return any(s[i+1] == s[i+2] and s[i] != s[i+1] and s[i+3] != s[i+1] for i in range(len(s) - 3))

def pool(L, rule='aa2f'):
    out = []
    def rec(s, cnt):
        if len(s) == L:
            out.append(s); return
        for x in 'abc':
            t = s + x; a, b = cnt[-1]
            c2 = cnt + [(a + (x == 'a'), b + (x == 'b'))]
            if not new_square(t, c2):
                rec(t, c2)
    rec('', [(0, 0)])
    return out
if __name__ == '__main__':
    for L in range(2, 17):
        p = pool(L); print(L, len(p), sum(1 for s in p if not has_pure_square(s)))
