"""P17: the lineage tree of shapes in a world - founders, splits, joins.

Reads a two-layer recording (kaleido -2); each layer on its own.
Every STEP moments: a shape is a group of touching living places (4-neighbour).
A shape now and a shape STEP moments ago are LINKED if they share at least one place.
  founder = a shape with no link to any shape before it (including every shape at the
            first reading): foundation material
  split   = a shape before that links to 2 or more shapes now
  join    = a shape now that links to 2 or more shapes before
Each shape takes the founder of the earlier shape it shares the most places with (its
main line), or is its own founder. The lineage of a founder = all shapes on its line.
  concentration = share of all shapes held by the largest 10% of lineages
  splits / joins over the whole run
  gini = Gini coefficient of lineage sizes (0 all equal, near 1 a few hold nearly all)

Usage: python3 scripts/lineage.py world.bin N
"""
import sys
import numpy as np
from scipy import ndimage

STEP = 5

def gini(x):
    x = np.sort(np.asarray(x, float)); n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum())) if n and x.sum() > 0 else float("nan")

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    sizes_all = []; splits = joins = founders = nodes = 0
    for layer in (0, 1):
        prev_lab = None; prev_found = None
        line = {}
        for k in range(0, len(d), STEP):
            v = np.asarray(d[k, 1:]).reshape(N, N)[:, layer * L:(layer + 1) * L]
            lab, n = ndimage.label(v >= 0)
            found = np.zeros(n + 1, np.int64)
            if prev_lab is None or n == 0:
                for i in range(1, n + 1):
                    found[i] = (k, layer, i).__hash__(); line[found[i]] = 1
                founders += n
            else:
                both = (lab > 0) & (prev_lab > 0)
                pair = prev_lab[both].astype(np.int64) * (n + 1) + lab[both]
                u, c = np.unique(pair, return_counts=True)
                pa, ch = u // (n + 1), u % (n + 1)
                splits += int((np.bincount(pa, minlength=prev_lab.max() + 1) >= 2).sum())
                joins += int((np.bincount(ch, minlength=n + 1) >= 2).sum())
                best = {}
                for p_, c_, cnt in zip(pa, ch, c):
                    if c_ not in best or cnt > best[c_][1]:
                        best[c_] = (p_, cnt)
                for i in range(1, n + 1):
                    if i in best:
                        found[i] = prev_found[best[i][0]]
                    else:
                        found[i] = (k, layer, i).__hash__(); founders += 1
                    line[found[i]] = line.get(found[i], 0) + 1
            nodes += n
            prev_lab, prev_found = lab, found
        sizes_all += list(line.values())
    s = np.sort(np.array(sizes_all))[::-1]
    top = max(1, int(np.ceil(0.1 * len(s))))
    conc = s[:top].sum() / s.sum() if s.sum() else float("nan")
    print("%s  shapes %d  founders %d  splits %d  joins %d  split/join %.3f  concentration (top 10%% of lineages) %.3f  gini %.3f  largest lineage %d"
          % (path, nodes, founders, splits, joins, splits / joins if joins else float("nan"), conc, gini(s), s[0] if len(s) else 0))

if __name__ == "__main__":
    main()
