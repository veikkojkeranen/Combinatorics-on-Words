"""Letter-by-letter backtracking for words of the form

    m0 u1 m1 u2 m2 ... un mn,

where m0, m1, ... are the molecules (maximal runs) of a skeleton word, and every inserted
word u_i has the same Parikh vector P.  The result must be aa2f (or aa2fr).

Usage: python block_dfs.py <aa2f|aa2fr> <Pa> <Pb> <Pc> <skeleton key or word> [seed] [budget] [tag]
"""
import sys, json, random, time
import numpy as np
from aa2f_lib import IDX, runs, is_aa2f, pure_square
from insert_dfs import Word


def search(mode, P, skel, seed=1, budget=3_000_000, log_every=500, save=None):
    restricted = mode == 'aa2fr'
    n0 = sum(P)
    rnd = random.Random(seed)
    W = Word(len(skel) * (n0 + 3) + 10, restricted)
    assert W.push(skel[0])
    # slots: for block i (1-based) n0 letter slots, then the molecule skel[i]
    nslots = (len(skel) - 1) * (n0 + 1)
    frames = []            # (word length before slot, options, next option index)
    cnt = [0, 0, 0]        # letters used in the current block
    s = 0                  # current slot
    pushes, best, best_word, t0 = 0, 0, '', time.time()
    while s < nslots and pushes < budget:
        blk, t = divmod(s, n0 + 1)
        if len(frames) <= s:
            if t < n0:
                opts = [x for x in 'abc' if cnt[IDX[x]] < P[IDX[x]]]
                rnd.shuffle(opts)
            else:
                opts = [skel[blk + 1]]
            frames.append([W.n, opts, 0])
        fr = frames[s]
        ok = False
        while fr[2] < len(fr[1]):
            x = fr[1][fr[2]]; fr[2] += 1; pushes += 1
            if W.push(x):
                ok = True; break
        if ok:
            if t < n0:
                cnt[IDX[x]] += 1
            else:
                cnt = [0, 0, 0]
            s += 1
            if s > best:
                best = s
                if (blk + 1) % log_every == 0 and t == n0:
                    print(f'  block {blk + 1}/{len(skel) - 1}  length {W.n}  pushes {pushes}  {time.time() - t0:.0f}s', flush=True)
                    if save:
                        open(save, 'w').write(W.text())
                if W.n > len(best_word) + 2000 or s == nslots:
                    best_word = W.text()
        else:
            frames.pop()
            if not frames:
                break
            s -= 1
            blk, t = divmod(s, n0 + 1)
            # undo the letter (or molecule) chosen at slot s
            W.pop_to(frames[s][0])
            if t < n0:
                # recount the letters of the current block
                start = frames[blk * (n0 + 1)][0]
                seg = W.w[start:W.n]
                cnt = [seg.count('a'), seg.count('b'), seg.count('c')]
            else:
                start = frames[blk * (n0 + 1)][0]
                cnt = [0, 0, 0]
                seg = W.w[start:W.n]
                cnt = [seg.count('a'), seg.count('b'), seg.count('c')]
    if W.n > len(best_word):
        best_word = W.text()
    return best_word, s, pushes, time.time() - t0


def split_blocks(word, skel, n0):
    """Recover u1, ..., un from a result word built on skeleton skel."""
    out, i = [], len(skel[0])
    for m in skel[1:]:
        if i + n0 + len(m) > len(word):
            break
        out.append(word[i:i + n0]); i += n0 + len(m)
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    P = tuple(int(v) for v in sys.argv[2:5])
    src = sys.argv[5]
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    budget = int(sys.argv[7]) if len(sys.argv) > 7 else 3_000_000
    tag = sys.argv[8] if len(sys.argv) > 8 else ''
    Wd = json.load(open('words.json'))
    skel_word = Wd[src][0] if src in Wd else src
    skel = runs(skel_word)
    name = f'res_{mode}_P{P[0]}-{P[1]}-{P[2]}_{src[:10]}_s{seed}{tag}.txt'
    print(f'{mode}, P = {P}, skeleton {src[:30]} with {len(skel)} molecules, seed {seed}', flush=True)
    w, s, pushes, dt = search(mode, P, skel, seed, budget, save=name)
    n0 = sum(P)
    open(name, 'w').write(w)
    blocks = split_blocks(w, skel, n0)
    print(f'length {len(w)}, complete blocks {len(blocks)} of {len(skel) - 1}, distinct {len(set(blocks))}, pushes {pushes}, {dt:.0f}s')
    print('saved', name)
