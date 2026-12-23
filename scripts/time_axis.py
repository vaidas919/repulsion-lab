"""P18: does the world's own layout follow the order of becoming, and only within a window
of fluctuation?

Reads a recording of the D-dimensional world (kaleido_nd, D=8, SIDE=4).
Places alive in at least a fifth of the records are kept; each one's series is its
pressure when alive and 0 otherwise, standardised. The layout is a spectral embedding
into 3 dimensions of the 15-nearest-neighbour graph by correlation (affinity 1 - distance).
  time strength  = the largest |rank correlation| between a layout axis and the places'
                   birth record (first record alive)
  space strength = the largest |rank correlation| between a layout axis and the places'
                   distance in steps from the seed's place
  control        = time strength of the same places with each series shuffled in time
                   (fixed generator, seed 18)
A world with fewer than 20 kept places gives "no world".

Usage: python3 scripts/time_axis.py world.bin
"""
import sys, warnings
import numpy as np
from scipy.stats import spearmanr
from sklearn.manifold import SpectralEmbedding
from sklearn.neighbors import NearestNeighbors
warnings.filterwarnings("ignore")
S, Dm = 4, 8; NP = S ** Dm

def layout(X):
    A = NearestNeighbors(n_neighbors=15, metric="correlation").fit(X).kneighbors_graph(X, mode="distance")
    A.data = np.maximum(0, 1 - A.data); A = 0.5 * (A + A.T)
    return SpectralEmbedding(n_components=3, affinity="precomputed", random_state=0).fit_transform(A)

d = np.fromfile(sys.argv[1], np.float32).reshape(-1, NP + 1)
V = d[:, 1:].T; keep = (V >= 0).mean(1) >= 0.2
if keep.sum() < 20:
    print("%s  kept %d  no world" % (sys.argv[1], keep.sum())); sys.exit()
X = np.where(V >= 0, V, 0)[keep].astype(float)
X = (X - X.mean(1, keepdims=True)) / (X.std(1, keepdims=True) + 1e-12)
birth = np.argmax(V[keep] >= 0, axis=1)
idx = np.nonzero(keep)[0]; co = np.stack([(idx // S ** a) % S for a in range(Dm)], 1)
dist = np.abs(co - S // 2).sum(1)
E = layout(X)
ts = max(abs(spearmanr(E[:, j], birth)[0]) for j in range(3))
ss = max(abs(spearmanr(E[:, j], dist)[0]) for j in range(3))
rng = np.random.default_rng(18)
Ec = layout(np.array([rng.permutation(r) for r in X]))
tc = max(abs(spearmanr(Ec[:, j], birth)[0]) for j in range(3))
print("%s  kept %d  time strength %.3f  space strength %.3f  control time strength %.3f" % (sys.argv[1], keep.sum(), ts, ss, tc))
