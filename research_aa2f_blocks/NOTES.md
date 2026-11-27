# Inserting equal-Parikh words between molecules (22 November 2026)

Question: are there aa2f (aa2fr) words u1, ..., un with one common Parikh vector P such that
m0 u1 m1 u2 ... un mn is aa2f (aa2fr) and very long? Here the molecules m_i are x, xx or xxx.

## Findings so far

1. **Even molecules are impossible between two blocks.** If m_i = xx, then (u_i x)(x u_{i+1}) is an
   abelian square, because ψ(u_i) = ψ(u_{i+1}). More generally, x^{2r} between two blocks fails.
   So the example skeleton abaacccbcccacccbbba (aa in the middle) cannot be filled for any P.
   Between blocks, only x and xxx can occur, which is the run structure of aa2fr words.
2. **Block-aligned abelian squares are excluded by the skeleton.** Suppose the start, middle and end of
   an abelian square all lie in molecules, and both halves contain the same number of blocks. Deleting
   the blocks then leaves an abelian square of the skeleton m0 m1 ... mn. So an aa2f skeleton whose runs
   have length 1 or 3 rules these squares out. Halves with different numbers of blocks need at least
   about n0/2 blocks per half, where n0 = |P|.
3. **The squares that remain cut through blocks.** For cuts at offsets o0, o1, o2 in blocks u, u', u'',
   with prefix Parikh vectors q, the condition is q(o0) − 2q'(o1) + q''(o2) = −D. Here D is the Parikh
   difference of the two skeleton segments. Both sides are small vectors, so they coincide very often.
4. **Experiments** (Python, scripts in this folder):
   - Exhaustive search over all blocks with Parikh vector P and a free skeleton (molecules x, xxx).
     Maximum numbers of blocks:
     - aa2f: (1,1,1) 12, (2,1,1) 8, (1,2,1) 8, (2,2,1) 8, (3,1,1) 8, (3,2,1) 7; (2,2,2) at least 12 (not exhausted).
     - aa2fr: (1,1,1) 12, (2,1,1) 4, (2,2,1) 4, (3,1,1) 7, (2,2,2) 5, (3,3,3) 4.
   - With the skeleton aa2fr3268, P = (3,3,3) is impossible beyond 5 molecules (exhaustive).
     P = (8,8,8) with blocks taken from the long words gets no further than 5 molecules.
   - In aa2f25379 and aa2fr3268, the longest stretch of the form m u m u ... (any P, n0 ≤ 30)
     has 2–5 blocks.
   - A single repeated block u (a morphism-like choice) fails after 1–2 blocks for all samples tried.

Scripts: aa2f_lib.py (tests), pool.py (all blocks with Parikh vector P), block_dfs.py,
pool_dfs.py, free_dfs.py, insert_dfs.py (searches), segment.py (stretches in known words).

## Relaxed block rules (22 November 2026)

Free skeleton (molecules x, xxx), blocks = all aa2f (aa2fr) words with Parikh vector in a set.
Same Python backtracking, 40 s per run ("ex." = exhausted, so the number is the exact maximum).

| P | rule | aa2f blocks / length | aa2fr blocks / length |
|---|---|---|---|
| (3,2,1) | equal | 7 / 52 ex. | 4 / 31 ex. |
| (3,2,1) | cyclic (3 vectors) | 24 / 185 | 12 / 87 |
| (3,2,1) | all permutations | 20 / 155 | 37 / 272 |
| (3,2,1) | near (P + e_i − e_j) | 28 / 213 | 12 / 101 |
| (3,3,2) | equal | 7 / 66 | 5 / 48 ex. |
| (3,3,2) | cyclic = permutations | 18 / 175 | 31 / 306 |
| (3,3,2) | near | 26 / 261 | 24 / 239 |
| (4,3,2) | equal | 7 / 73 | 3 / 31 ex. |
| (4,3,2) | cyclic | 17 / 179 | 18 / 193 |
| (4,3,2) | permutations | 21 / 229 | 19 / 203 |
| (4,3,2) | near | 13 / 139 | 11 / 119 |
| (3,3,3) | equal (= cyclic = permutations) | 6 / 67 | 4 / 41 ex. |
| (3,3,3) | near | 19 / 201 | – |

Fixed-middle slot families (P = (4,4,4), first and last 3 letters free): 2–4 blocks, exhausted.
Random backjumps: aa2f cyclic (3,2,1) length 246 in 100 s; aa2fr cyclic (3,3,2) 304 in 50 s.
Baseline, plain letter-by-letter backtracking, same code: aa2f 706, aa2fr 586 letters in 40 s.

## Compiled searches (numba 0.68.1, fast.py, sweep.py; 22 November 2026)

Same model (free skeleton x / xxx, blocks from the pool of the rule), backtracking with random backjumps.

- Plain letter-by-letter search: aa2f 3052 letters in 11 s, aa2fr 1591 letters in 6 s (verified).
- Blocks of length 6, three cyclic permutations of (3,2,1): every setting stops at 225–320 letters
  (12 backjump settings, 17–24 s each).
- Blocks of length 9 and 12, all verified:

| P | rule | aa2f | aa2fr |
|---|---|---|---|
| (4,3,2) | cyclic | 381 | 203 |
| (4,3,2) | permutations | 351 | 315 |
| (4,3,2) | near | 331 | 163 |
| (5,4,3) | cyclic | 206 | 124 |
| (5,4,3) | permutations | 338 | 225 |
| (5,4,3) | near | 230 | 193 |

Conclusion so far: with equal-length blocks and molecules x / xxx, the searches stay at a few hundred
letters, about ten times shorter than unstructured search with the same code.

## Variants that break the regular grid (variants.py; 22 November 2026)

Connectors "aa2f k" = all aa2f (aa2fr) words of length 1..k that are not abelian squares themselves.
Blocks of several lengths = Parikh vectors from several classes. All words verified.

| variant | aa2f | aa2fr |
|---|---|---|
| single P = (4,4,4), connectors up to length 5 | 155 | 124 |
| P ∈ {(3,3,3), (4,4,4)}, connectors up to 3 | 134 | 163 |
| cyclic permutations of (4,3,2), connectors up to 4 | 425 | 246 |
| permutations of (4,3,2), connectors up to 6 | 515 | 439 |
| permutations of (3,2,1) and (4,3,2), connectors up to 3 | 822 | 432 |
| permutations of (3,2,1) and (4,3,2), runs x / xxx | 1143 | 403 |
| same, 4× budget, 2 seeds | 1274, 1553 | 480, 513 |
| permutations of (3,2,1), (4,3,2), (5,4,3), runs, 2 seeds | 902, 961 | 428, 466 |

Plain search with the same code: aa2f 3052 letters in 11 s, aa2fr 1591 in 6 s.
A single Parikh vector stays at about 150 letters even with hundreds of connectors. Mixing block
lengths helps most, but every variant stays well below unstructured search.

## Near misses on the block grid (nearmiss_test.py; 23 November 2026)

Prompted by the near-miss page on aa2f23379 (uxv with ψ(u) = ψ(v), uv with one exchanged letter).

- Density: the 1553-letter aa2f block word (permutations of (3,2,1), (4,3,2)) and five factors of
  aa2f23379 of the same length have about the same numbers of near misses in every band of half
  lengths (2–9, 10–49, 50–199, ≥ 200). Number alone is not the obstacle.
- Killers (`python nearmiss_test.py aa2f 15`, `aa2fr 15`; nm_aa2f.log, nm_aa2fr.log): equal-P DFS,
  15 s per P. 27–94% of rejections are local (killing abelian square contains ≤ 2 junctions).
  Long killers have start and middle cut within 1 letter of junctions about twice as often as a
  control with half length ±1..3 (e.g. (4,3,2) aa2f 53% vs 18%; exactly at junctions 31% vs 3%).
  A first version that also required the end cut near a junction showed no effect (end cut =
  rejected letter, wherever the new word fails). An earlier run also had a model bug (molecule
  forbidden to repeat the last letter of the block); fixed, and the best lengths now match the exact maxima.
- Chains (`python nearmiss_test.py chains`; nm_chains.log): at h = n0, n0+1, the equal-P words have
  up to ~5x more near misses than random factors of aa2f23379 / aa2fr3268, and for n0 ≥ 6 a larger
  share is chained: 59–74% vs 33–54% (aa2f), 47–75% vs 8–24% (aa2fr).
- Page: new section 7 "Near misses on the block grid" with a figure and three tables.
