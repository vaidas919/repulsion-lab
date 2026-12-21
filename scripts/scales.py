"""Are the hieroglyphs of a world the same at every scale?

Reads a recorded world (kaleido -f), takes every moment with active material,
and coarsens it: each k x k block of places becomes one place. A block counts as
active when at least `share` of its places are active. Then it finds the
hieroglyphs at each scale, the same way census.py does, and compares them.

Nothing in the model changes. This is only a way of reading what it wrote.

Use:  python3 scripts/scales.py world.bin [N] [share]
"""
import sys, os
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import groups, canonical

NAMES = {((0, 0),): "single", ((0, 0), (0, 1)): "bar of 2",
         ((0, 0), (0, 1), (0, 2)): "bar of 3", ((0, 0), (0, 1), (1, 0)): "L of 3"}

def name(k):
    return NAMES.get(k, "%d pieces" % len(k))

def coarsen(active, k, share):
    n = active.shape[0] // k
    a = active[:n * k, :n * k].reshape(n, k, n, k).mean(axis=(1, 3))
    return a >= share

def read(path, N, share, scales=(1, 2, 4)):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    counts = {k: Counter() for k in scales}
    for row in d:
        act = row[1:].reshape(N, N) >= 0
        if act.sum() < 40:
            continue
        for k in scales:
            m = coarsen(act, k, share)
            if m.sum() == 0 or m.all():
                continue
            cells = {(int(x), int(y)) for y, x in zip(*np.nonzero(m))}
            for g in groups(cells):
                counts[k][canonical(g)] += 1
    return counts

if __name__ == "__main__":
    path = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 41
    share = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    for k, c in read(path, N, share).items():
        tot = sum(c.values()) or 1
        top = ", ".join("%s %d%%" % (name(h), round(100 * n / tot)) for h, n in c.most_common(5))
        print("scale %dx%d: %s" % (k, k, top))
