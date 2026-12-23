"""P14: score a map from mset.py - does the set keep breaking into pieces at every scale?

pieces = the number of separate 4-connected regions of bounded points plus the number of
  separate regions of collapsing points. A set with one smooth edge gives 2, and still 2
  when zoomed in; the Mandelbrot set keeps showing islands and filaments, so more.
(box-counting dimension is printed too, but not scored: on a 64-cell grid a piece of
 the real Mandelbrot set gave 1.007, no different from a smooth edge.)

boundary cell = a bounded point (in the set) with at least one 4-neighbour that collapses
box-counting dimension: for box sides 1, 2, 4, 8 (in grid cells), count the boxes that
  hold at least one boundary cell; the dimension is the slope of log(count) against
  log(1 / side), fitted by least squares. A smooth line gives about 1; a rough,
  space-filling edge gives more, up to 2.
zoom window (for mode "pick"): among boundary cells of the map, the one with the median
  A value (ties: the lower B); a window of 1/8 of the map's width and height, centred on
  it, clipped to the map. Printed as A0 A1 B0 B1.

Usage: python3 scripts/mset_score.py map.npy A0 A1 B0 B1 [pick]
"""
import sys
import numpy as np
from scipy import ndimage

def boundary(g):
    inn = g < 0
    out = ~inn
    nb = np.zeros_like(inn)
    nb[1:, :] |= out[:-1, :]; nb[:-1, :] |= out[1:, :]; nb[:, 1:] |= out[:, :-1]; nb[:, :-1] |= out[:, 1:]
    return inn & nb

def dimension(b):
    sides, counts = [], []
    for s in (1, 2, 4, 8):
        h, w = b.shape[0] // s, b.shape[1] // s
        boxes = b[:h * s, :w * s].reshape(h, s, w, s).any((1, 3))
        sides.append(s); counts.append(boxes.sum())
    x = np.log(1 / np.array(sides, float)); y = np.log(np.maximum(counts, 1))
    return np.polyfit(x, y, 1)[0], counts

def main():
    g = np.load(sys.argv[1]); A0, A1, B0, B1 = map(float, sys.argv[2:6])
    S = g.shape[0]
    b = boundary(g)
    dim, counts = dimension(b)
    pin = ndimage.label(g < 0)[1]; pout = ndimage.label(g >= 0)[1]
    print("%s  bounded %d of %d  boundary cells %d  pieces %d (bounded %d, collapsing %d)  dimension %.3f (not scored)"
          % (sys.argv[1], int((g < 0).sum()), g.size, int(b.sum()), pin + pout, pin, pout, dim))
    if len(sys.argv) > 6 and sys.argv[6] == "pick":
        A = np.linspace(A0, A1, S); B = np.linspace(B0, B1, S)
        ys, xs = np.nonzero(b)
        order = np.lexsort((ys, xs))                  # by A (column), then B (row)
        i = order[len(order) // 2]
        ca, cb = A[xs[i]], B[ys[i]]
        wa, wb = (A1 - A0) / 8, (B1 - B0) / 8
        za0 = min(max(ca - wa / 2, A0), A1 - wa); zb0 = min(max(cb - wb / 2, B0), B1 - wb)
        print("zoom %.6f %.6f %.6f %.6f" % (za0, za0 + wa, zb0, zb0 + wb))

if __name__ == "__main__":
    main()
