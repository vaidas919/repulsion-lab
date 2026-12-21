"""Group hieroglyphs by how alike their shapes are, without naming any group.

Two hieroglyphs are alike by their best overlap: laid on each other centre to
centre, in each of their 8 turns and mirrors, shared places over places in
either. They are grouped step by step (average linkage). How many groups there
are depends on where the grouping is cut, so the script lists the counts that
hold over the widest ranges of the cut: those are the groups the hieroglyphs
form by themselves.

Use:  python3 scripts/groups.py N world1.bin [world2.bin ...]
"""
import sys, os
from collections import defaultdict
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate import follow
from census import draw

S = 16

def raster(pts):
    pts = np.array(pts, float); c = pts.mean(0); im = np.zeros((S, S), bool)
    for x, y in pts:
        im[int(np.floor(y - c[1] + 0.5)) + S // 2, int(np.floor(x - c[0] + 0.5)) + S // 2] = True   # floor keeps every place distinct
    return im.ravel()

def turns(k):
    out = []
    for r in range(8):
        q = [(y, x) if r & 4 else (x, y) for x, y in k]
        out.append(raster([(-x if r & 1 else x, -y if r & 2 else y) for x, y in q]))
    return out

def apart(kinds):
    A = np.array([raster(k) for k in kinds], np.float32)
    B = np.array([turns(k) for k in kinds], np.float32)
    sz = A.sum(1)
    inter = np.einsum("ip,jop->ijo", A, B)
    iou = (inter / (sz[:, None, None] + sz[None, :, None] - inter)).max(2)
    iou = np.maximum(iou, iou.T); np.fill_diagonal(iou, 1)
    return 1 - iou

if __name__ == "__main__":
    N = int(sys.argv[1]); found = defaultdict(list)
    for p in sys.argv[2:]:
        follow(p, N, found)
    kinds = list(found); D = apart(kinds)
    Z = linkage(squareform(D, checks=False), "average")
    runs, prev = [], None
    for t in np.arange(0.05, 0.95, 0.01):
        c = len(set(fcluster(Z, t, "distance")))
        if c == prev: runs[-1][1] = t
        else: runs.append([t, t, c])
        prev = c
    print("%d hieroglyphs. Group counts that hold over the widest ranges of the cut:" % len(kinds))
    for a, b, c in sorted(runs, key=lambda r: r[0] - r[1])[:6]:
        print("  %3d groups for cuts %.2f to %.2f" % (c, a, b))
    lab = fcluster(Z, 0.6, "distance")
    print("\nat the cut 0.6:")
    for g in sorted(set(lab), key=lambda g: -(lab == g).sum()):
        idx = np.where(lab == g)[0]
        rep = idx[np.argmin(D[np.ix_(idx, idx)].mean(1))]
        print("  %d hieroglyphs, seen %d times, most typical:" % (len(idx), sum(len(found[kinds[i]]) for i in idx)))
        for line in draw(kinds[rep]):
            print("      " + line)
