"""P12: does material coagulate? Shapes, and how tightly they pack over time.

Reads a two-layer recording (kaleido -2). Each layer is read on its own.
Every STEP moments:
  shape        = a group of touching living places (4-neighbour), at most MAX_CELLS
                 places, as in census.py
  stable shape = the same places, as one shape, at this moment and at the 4
                 readings before it (held for 20 moments)
  packing      = Clark-Evans ratio of the stable shapes' centres: mean distance to the
                 nearest other centre, over 0.5 / sqrt(count / area), on the wrapped
                 layer. 1 is a random scatter; below 1, shapes sit closer together.
  material     = stable shapes whose places, grown by one place, touch: at least 2
                 shapes. Material density = its shapes' places / its bounding box.
A reading counts when it has at least MIN_SHAPES stable shapes. The counting readings
of a run are cut into thirds by order; early = first third, late = last third.
  packing change = median packing late / early   (below 1: packing tighter)
  density change = median material density late / early
Both are given per layer; the run's value is the mean of its two layers'
(a layer with fewer than 6 counting readings is left out; none left: no number).

Usage: python3 scripts/material.py world.bin N
"""
import sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

STEP, HOLD, MAX_CELLS, MIN_SHAPES = 5, 4, 40, 20

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    res = []
    for layer in (0, 1):
        hist = []
        pack, dens = [], []
        for k in range(0, len(d), STEP):
            v = np.asarray(d[k, 1:]).reshape(N, N)[:, layer * L:(layer + 1) * L]
            lab, n = ndimage.label(v >= 0)
            cur = {}
            for i, sl in enumerate(ndimage.find_objects(lab)):
                m = lab[sl] == i + 1
                if m.sum() <= MAX_CELLS:
                    cur[(sl[0].start, sl[1].start, m.shape, m.tobytes())] = (sl, m)
            hist.append(set(cur))
            if len(hist) <= HOLD:
                continue
            keep = set(cur)
            for h in hist[-HOLD - 1:-1]:
                keep &= h
            hist = hist[-HOLD - 1:]
            if len(keep) < MIN_SHAPES:
                continue
            cen = []; mask = np.zeros((N, L), bool)
            for key in keep:
                sl, m = cur[key]
                ys, xs = np.nonzero(m)
                cen.append((ys.mean() + sl[0].start, xs.mean() + sl[1].start))
                mask[sl] |= m
            cen = np.array(cen) % [N, L]
            tree = cKDTree(cen, boxsize=[N, L])
            dist, _ = tree.query(cen, k=2)
            pack.append(dist[:, 1].mean() / (0.5 / np.sqrt(len(cen) / (N * L))))
            grown, gn = ndimage.label(ndimage.binary_dilation(mask))
            ds = []
            for j, sl in enumerate(ndimage.find_objects(grown)):
                inside = mask[sl] & (grown[sl] == j + 1)
                nshapes = ndimage.label(inside)[1]
                if nshapes >= 2:
                    ds.append(inside.sum() / inside.size)
            dens.append(np.median(ds) if ds else np.nan)
        if len(pack) >= 6:
            t = len(pack) // 3
            pc = np.median(pack[-t:]) / np.median(pack[:t])
            de, dl = np.array(dens[:t]), np.array(dens[-t:])
            dc = (np.nanmedian(dl) / np.nanmedian(de)) if np.isfinite(de).any() and np.isfinite(dl).any() else np.nan
            res.append((pc, dc, len(pack), np.median(pack[:t]), np.median(pack[-t:])))
            print("  layer %d  readings %d  packing early %.3f late %.3f  change %.3f  density change %.3f"
                  % (layer, len(pack), res[-1][3], res[-1][4], pc, dc))
        else:
            print("  layer %d  readings %d  too few" % (layer, len(pack)))
    if res:
        pc = np.mean([r[0] for r in res])
        dcs = [r[1] for r in res if np.isfinite(r[1])]
        dc = np.mean(dcs) if dcs else float("nan")
        print("%s  packing change %.3f  density change %.3f" % (path, pc, dc))
    else:
        print("%s  packing change nan  density change nan" % path)

if __name__ == "__main__":
    main()
