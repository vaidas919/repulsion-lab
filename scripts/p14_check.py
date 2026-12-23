"""P14: run 16 points of a map again and say whether each gives the same escape moment
(the worlds are deterministic, so a rough edge is not run-to-run noise if all match).
Points are drawn with a fixed generator (seed 14) from the boundary cells.
Usage: python3 scripts/p14_check.py map.npy A0 A1 B0 B1 T
"""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from mset import escape
from mset_score import boundary
g = np.load(sys.argv[1]); A0, A1, B0, B1 = map(float, sys.argv[2:6]); T = int(sys.argv[6]); S = g.shape[0]
A = np.linspace(A0, A1, S); B = np.linspace(B0, B1, S)
ys, xs = np.nonzero(boundary(g))
pick = np.random.default_rng(14).choice(len(ys), size=min(16, len(ys)), replace=False)
same = 0
for i in pick:
    e = escape((A[xs[i]], B[ys[i]], T))
    same += e == g[ys[i], xs[i]]
print("repeat check: %d of %d points gave the same escape moment" % (same, len(pick)))
