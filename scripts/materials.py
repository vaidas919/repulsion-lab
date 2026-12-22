"""Two layered worlds: do they lay down their material in the same places at the same times? (PREDICTIONS.md, P3)

The grid holds two layers side by side (kaleido -2). For every place, the first
recorded time it is inert material (-2) in each layer. Over the places that turn
to material in both layers: the rank correlation of the two times. Also the share
of places that turn to material in both, against the share expected if the layers
were unrelated (the product of the two layers' own shares).

Use:  python3 scripts/materials.py N world.bin
"""
import sys
import numpy as np
from scipy.stats import spearmanr

if __name__ == "__main__":
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    t = np.array(d[:, 0])
    first = np.full((N, N), np.inf)
    for k in range(len(d)):
        v = np.asarray(d[k, 1:]).reshape(N, N)
        new = (v == -2) & np.isinf(first)
        first[new] = t[k]
    a, b = first[:, :L], first[:, L:]
    ia, ib = np.isfinite(a), np.isfinite(b)
    both = ia & ib
    sa, sb, sab = ia.mean(), ib.mean(), both.mean()
    if both.sum() >= 10:
        r = spearmanr(a[both], b[both]).correlation
    else:
        r = float("nan")
    print("%s\tmaterial: layer A %.3f, layer B %.3f, both %.3f (unrelated would give %.3f)\ttiming correlation %+.3f over %d places"
          % (path, sa, sb, sab, sa * sb, r, both.sum()))
