"""P16: levels and a tree from the worlds' correlation (P15 data, no new worlds).

Matrix: one row per world, its beat changes (differenced share of places alive) over
records 0 to RECS (t 0 to 250), before any world in the grid collapses (earliest t 270),
so collapse does not shape the result. Rows are standardised; worlds whose beat does not
change are left out. The correlation matrix is the matrix times its own transpose, over
the number of records.
LEVELS: its eigenvalues. Control: each world's beat changes shuffled in time on its own
(which keeps each world's values but breaks any moving together), SHUF times with a fixed
generator (seed 16); the band is the largest eigenvalue any shuffle gave.
  levels above the band = eigenvalues of the real matrix greater than the band
TREE: worlds joined step by step by average linkage on distance 1 - correlation. Cut into
K branches; agreement with inside/outside the set (from P15) by the adjusted Rand index
(0 is chance, 1 is the same split). The same for one shuffle, as control.

Usage: python3 scripts/levels_tree.py grid.npz
"""
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score

RECS, SHUF, K = 26, 20, 4

z = np.load(sys.argv[1]); beat, esc = z["beat"], z["escape"]
S = beat.shape[0]
X = np.diff(beat[:, :, :RECS], axis=2).reshape(S * S, -1)
inside = (esc < 0).reshape(-1)
keep = X.std(1) > 0
X, inside = X[keep], inside[keep]
Xs = (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)
T = Xs.shape[1]

def eig(M):
    return np.sort(np.linalg.eigvalsh(M @ M.T / T))[::-1]

ev = eig(Xs)
rng = np.random.default_rng(16)
band = 0.0
for _ in range(SHUF):
    Y = np.array([rng.permutation(r) for r in Xs])
    band = max(band, eig(Y)[0])
above = ev[ev > band]

def tree_ari(M):
    C = np.clip(M @ M.T / T, -1, 1)
    D = 1 - C; np.fill_diagonal(D, 0); D = (D + D.T) / 2
    L = linkage(squareform(D, checks=False), "average")
    lab = fcluster(L, K, "maxclust")
    return adjusted_rand_score(inside, lab), np.bincount(lab)[1:]

ari, sizes = tree_ari(Xs)
ari0, sizes0 = tree_ari(np.array([rng.permutation(r) for r in Xs]))
print("%s  worlds used %d of %d  records %d" % (sys.argv[1], len(Xs), S * S, T))
print("  levels: top eigenvalues %s" % np.round(ev[:8], 2))
print("  shuffled band (largest over %d shuffles) %.2f  levels above the band %d: %s" % (SHUF, band, len(above), np.round(above, 2)))
print("  tree cut into %d branches: sizes %s  agreement with inside/outside (adjusted Rand) %.3f" % (K, sizes, ari))
print("  control tree (shuffled): sizes %s  agreement %.3f" % (sizes0, ari0))
