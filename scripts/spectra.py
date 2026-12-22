"""Two layered worlds: does resonance between them select by frequency? (PREDICTIONS.md, P4)

Same following and pairing as scripts/layers.py. Each stable hieroglyph's frequency
is its waves per unit of time (turns from rising to falling). Each overlapping
pair's frequency gap is the difference of the two frequencies. Pairs are split at
the run's median gap into matched (below) and unmatched (at or above), and by
shared places (1 to 2, or 3 and more), and the mean correlation of their beats'
changes is reported for each group.

Use:  python3 scripts/spectra.py world.bin N
"""
import sys, os
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layers import follow, together

def freq(beat):
    d = np.diff(np.array(beat))
    return float(np.sum((d[:-1] > 0) & (d[1:] <= 0))) / len(beat)

if __name__ == "__main__":
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    t = np.array(d[:, 0])
    A = follow((np.asarray(r[1:]).reshape(N, N)[:, :L] for r in d), t)
    B = follow((np.asarray(r[1:]).reshape(N, N)[:, L:] for r in d), t)
    pairs = []
    for a in A:
        for b in B:
            shared = len(a["cells"] & b["cells"])
            if shared == 0:
                continue
            r = together(a, b)
            if r is None:
                continue
            pairs.append((abs(freq(a["beat"]) - freq(b["beat"])), shared, r))
    if not pairs:
        print("%s\tno overlapping pairs" % path); sys.exit()
    med = float(np.median([p[0] for p in pairs]))
    groups = defaultdict(list)
    for gap, shared, r in pairs:
        groups[("matched" if gap < med else "unmatched", "1 to 2" if shared <= 2 else "3 and more")].append(r)
    print("%s\t%d overlapping pairs, mean %+.3f, median gap %.3f" % (path, len(pairs), np.mean([p[2] for p in pairs]), med))
    for m in ("matched", "unmatched"):
        for sh in ("1 to 2", "3 and more"):
            g = groups[(m, sh)]
            print("  %-10s shared %-11s pairs %4d   mean %+.3f" % (m, sh, len(g), np.mean(g) if g else float("nan")))
