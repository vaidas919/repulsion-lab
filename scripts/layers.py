"""Two layered worlds: do overlapping hieroglyphs move together, and more so when alike? (PREDICTIONS.md, P2)

The grid holds two layers side by side (kaleido -2): the left half and the right
half, each N/2 wide and N tall. Place (x, y) of the left lies over (x, y) of the right.

In each layer every hieroglyph that holds for at least LIFE units is followed, and
its mean pressure at each recorded moment is its beat. A pair, one from each layer,
overlaps if their places at the last moment both were alive share at least one place.
For overlapping pairs alive together for at least LIFE units, the changes of their
beats are correlated over their shared life, and the pairs are split by: the same
hieroglyph or not, and shared places 1 to 2 or 3 and more.

Use:  python3 scripts/layers.py N world.bin
"""
import sys, os
from collections import defaultdict
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import canonical

LIFE = 60

def follow(frames, times):
    live, done, nid = {}, [], 0
    for t, v in zip(times, frames):
        lab, n = ndimage.label(v >= 0)
        now = []
        for k, sl in enumerate(ndimage.find_objects(lab), 1):
            if sl is None:
                continue
            m = lab[sl] == k
            if m.sum() > 12:
                continue
            ys, xs = np.nonzero(m)
            cells = frozenset(zip((xs + sl[1].start).tolist(), (ys + sl[0].start).tolist()))
            now.append((cells, canonical(cells), float(v[sl][m].mean())))
        new = {}
        for cells, kd, p in now:
            mt = next((i for i, h in live.items() if h["kind"] == kd and h["cells"] & cells and i not in new), None)
            if mt is not None:
                h = live[mt]; h["cells"] = cells; h["beat"].append(p); h["end"] = t; new[mt] = h
            else:
                new[nid] = {"cells": cells, "kind": kd, "born": t, "end": t, "beat": [p]}; nid += 1
        done += [h for i, h in live.items() if i not in new]
        live = new
    done += list(live.values())
    return [h for h in done if len(h["beat"]) >= LIFE]

def together(a, b):
    s = max(a["born"], b["born"]); e = min(a["end"], b["end"])
    n = int(round(e - s)) + 1
    if n < LIFE:
        return None
    x = np.array(a["beat"][int(round(s - a["born"])):][:n]); y = np.array(b["beat"][int(round(s - b["born"])):][:n])
    m = min(len(x), len(y))
    dx, dy = np.diff(x[:m]), np.diff(y[:m])
    if len(dx) < 2 or dx.std() == 0 or dy.std() == 0:
        return None
    return float(np.corrcoef(dx, dy)[0, 1])

if __name__ == "__main__":
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    t = np.array(d[:, 0])
    A = follow((np.asarray(r[1:]).reshape(N, N)[:, :L] for r in d), t)
    B = follow((np.asarray(r[1:]).reshape(N, N)[:, L:] for r in d), t)
    rows = defaultdict(list); allr = []
    for a in A:
        for b in B:
            shared = len(a["cells"] & b["cells"])
            if shared == 0:
                continue
            r = together(a, b)
            if r is None:
                continue
            allr.append(r)
            rows[("same hieroglyph" if a["kind"] == b["kind"] else "different", "1 to 2" if shared <= 2 else "3 and more")].append(r)
    print("%s: %d and %d stable hieroglyphs; %d overlapping pairs, mean correlation %+.3f" % (path, len(A), len(B), len(allr), np.mean(allr) if allr else float("nan")))
    for same in ("same hieroglyph", "different"):
        for sh in ("1 to 2", "3 and more"):
            r = rows[(same, sh)]
            print("  %-16s shared %-11s pairs %4d   mean %+.3f" % (same, sh, len(r), np.mean(r) if r else float("nan")))
