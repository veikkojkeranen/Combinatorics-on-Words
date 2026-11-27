"""All aa2f (aa2fr) words with a given Parikh vector, by depth-first enumeration."""
import sys, json
from aa2f_lib import IDX


def ok_end(w):
    """No abelian square of half length >= 2 ends at the end of w."""
    n = len(w)
    ca = [0] * (n + 1); cb = [0] * (n + 1)
    for i, x in enumerate(w):
        ca[i + 1] = ca[i] + (x == 'a'); cb[i + 1] = cb[i] + (x == 'b')
    for h in range(2, n // 2 + 1):
        if 2 * ca[n - h] == ca[n] + ca[n - 2 * h] and 2 * cb[n - h] == cb[n] + cb[n - 2 * h]:
            return False
    return True


def pure_end(w):
    """w ends with yxxz (y != x != z)."""
    return len(w) >= 4 and w[-3] == w[-2] and w[-4] != w[-3] and w[-1] != w[-2]


def pool(P, restricted=False):
    out = []
    w = []
    cnt = [0, 0, 0]

    def rec():
        if cnt == list(P):
            out.append(''.join(w)); return
        for x in 'abc':
            i = IDX[x]
            if cnt[i] < P[i]:
                w.append(x); cnt[i] += 1
                s = ''.join(w)
                if ok_end(s) and not (restricted and pure_end(s)):
                    rec()
                w.pop(); cnt[i] -= 1
    rec()
    return out


if __name__ == '__main__':
    P = tuple(int(v) for v in sys.argv[1:4])
    r = len(sys.argv) > 4 and sys.argv[4] == 'r'
    L = pool(P, r)
    print(P, 'aa2fr' if r else 'aa2f', len(L))
    json.dump(L, open(f'pool_{"r" if r else "f"}_{P[0]}-{P[1]}-{P[2]}.json', 'w'))
