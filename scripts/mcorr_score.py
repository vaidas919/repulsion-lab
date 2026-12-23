"""P15: score the correlation shape of a grid of worlds (from mcorr.py).

Beat changes: each world's beat (share of places alive, every 10 units) is differenced,
so the shared rise of all worlds does not make them correlate.
Pair window: two worlds are compared only on the records before either collapses, less
5 records (50 units), so that a collapse does not by itself make them differ. A pair
with fewer than 10 records in its window gives no number.
  coherence of a world = mean correlation of its beat changes with its 4 neighbours
  set boundary = a world whose 4-neighbour is of the other kind (bounded vs collapsing)
  near the edge = within 1 cell (in any direction) of a boundary world
  enrichment = share near the edge among the 10% least coherent worlds /
               share near the edge among all worlds with a coherence number
  body = median correlation of beat changes over 2,000 pairs of bounded worlds drawn
         with a fixed generator (seed 15)
Also printed, not scored: coherence inside the set, outside it, and near the edge.

Usage: python3 scripts/mcorr_score.py grid.npz
"""
import sys
import numpy as np
from scipy import ndimage

def corr(x, y, n):
    if n < 10:
        return np.nan
    a, b = np.diff(x[:n]), np.diff(y[:n])
    if a.std() == 0 or b.std() == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])

def window(e1, e2, R):
    ends = [R if e < 0 else int(e // 10) for e in (e1, e2)]
    return min(ends) - 5

z = np.load(sys.argv[1]); beat, esc = z["beat"], z["escape"]; S, _, R = beat.shape
coh = np.full((S, S), np.nan)
for y in range(S):
    for x in range(S):
        cs = []
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < S and 0 <= xx < S:
                c = corr(beat[y, x], beat[yy, xx], window(esc[y, x], esc[yy, xx], R))
                if c == c: cs.append(c)
        if cs: coh[y, x] = np.mean(cs)
inn = esc < 0
opp = np.zeros_like(inn)
opp[1:] |= inn[1:] != inn[:-1]; opp[:-1] |= inn[1:] != inn[:-1]
opp[:, 1:] |= inn[:, 1:] != inn[:, :-1]; opp[:, :-1] |= inn[:, 1:] != inn[:, :-1]
near = ndimage.binary_dilation(opp, np.ones((3, 3), bool))
has = np.isfinite(coh)
cut = np.quantile(coh[has], 0.10)
low = has & (coh <= cut)
enrich = near[low].mean() / near[has].mean() if near[has].mean() > 0 else np.nan
ys, xs = np.nonzero(inn); rng = np.random.default_rng(15)
pairs = [rng.choice(len(ys), 2, replace=False) for _ in range(2000)] if len(ys) > 1 else []
body = np.nanmedian([corr(beat[ys[i], xs[i]], beat[ys[j], xs[j]], R) for i, j in pairs]) if pairs else np.nan
print("%s  worlds %d  bounded %d  with coherence %d  near the edge %d" % (sys.argv[1], S * S, int(inn.sum()), int(has.sum()), int(near.sum())))
print("  coherence median: inside %.3f  outside %.3f  near the edge %.3f  all %.3f"
      % (np.nanmedian(coh[inn & ~near]), np.nanmedian(coh[~inn & ~near]), np.nanmedian(coh[near]), np.nanmedian(coh)))
print("  least coherent 10%%: %d worlds, %.3f near the edge; all: %.3f near the edge  enrichment %.3f"
      % (int(low.sum()), near[low].mean(), near[has].mean(), enrich))
print("  body: median correlation of beat changes among bounded worlds %.3f" % body)
np.save(sys.argv[1][:-4] + "_coherence.npy", coh)
