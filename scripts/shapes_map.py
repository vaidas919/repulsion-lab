"""Which shapes belong to the set of worlds, not to one choice of constants?

Every combination of the closed world's constants is one point, tested the way
the Mandelbrot set tests a point: run the world, and ask whether it stays bounded
(settles) or escapes (collapses into inert material). For each world that
settles, record the shape its material settled into. Shapes are compared up to
rotation and mirroring, so the same shape turned around counts once.

A shape that appears across much of the set belongs to the set, not to a choice.

Usage: python3 scripts/shapes_map.py [seeds]
Needs: ./kaleido built, numpy
"""
import itertools
import os
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KALEIDO = os.path.join(ROOT, "kaleido")
N = 41
T = 2000

VOIDS = [0.03, 0.04, 0.05, 0.07, 0.10, 0.14]       # how strongly the void relieves edges
NOISES = [0.005, 0.01, 0.02, 0.04, 0.08]          # how restless the string is
CONDUCT = [0.005, 0.02, 0.08]                     # how strongly the whole exchanges with its parts


def canonical(cells):
    """the same shape under any rotation or mirror gets the same name"""
    best = None
    for sx, sy, swap in itertools.product((1, -1), (1, -1), (False, True)):
        pts = [((y if swap else x) * sx, (x if swap else y) * sy) for x, y in cells]
        mx, my = min(p[0] for p in pts), min(p[1] for p in pts)
        key = tuple(sorted((x - mx, y - my) for x, y in pts))
        if best is None or key < best:
            best = key
    return best


def run(args):
    v, z, c, seed = args
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
        path = f.name
    steps = int(T / 0.1)
    subprocess.run([KALEIDO, "-s", str(seed), "-t", str(T), "-v", str(v), "-z", str(z), "-c", str(c),
                    "-e", str(steps - 1), "-f", path], capture_output=True, check=True)
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    os.unlink(path)
    last = d[-1, 1:].reshape(N, N)
    active = [(int(x), int(y)) for y, x in zip(*np.nonzero(last >= 0))]
    inert = int((last == -2).sum())
    bounded = len(active) > 0 and inert == 0 and float(last[last >= 0].max()) < 50
    return (v, z, c, seed, bounded, canonical(active) if bounded else None)


def draw(shape):
    w = max(x for x, _ in shape) + 1
    h = max(y for _, y in shape) + 1
    s = set(shape)
    return ["".join("■ " if (x, y) in s else "  " for x in range(w)) for y in range(h)]


def main():
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    jobs = [(v, z, c, s) for v in VOIDS for z in NOISES for c in CONDUCT for s in range(1, seeds + 1)]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        results = list(ex.map(run, jobs))

    total = len(results)
    inside = [r for r in results if r[4]]
    print("%d worlds run (%d constant points x %d seeds); %d stayed bounded, %d collapsed\n"
          % (total, total // seeds, seeds, len(inside), total - len(inside)))

    print("share of worlds that stay bounded (rows: void relief, columns: restlessness)")
    print("  void   " + "".join("%7g" % z for z in NOISES))
    for v in VOIDS:
        row = []
        for z in NOISES:
            rs = [r for r in results if r[0] == v and r[1] == z]
            row.append("%6.0f%%" % (100 * sum(r[4] for r in rs) / len(rs)))
        print("  %-6g " % v + "".join(row))

    counts = Counter(r[5] for r in inside)
    print("\nshapes the bounded worlds settled into (same shape turned around counts once)\n")
    for shape, n in counts.most_common(8):
        pts = {(r[0], r[1]) for r in inside if r[5] == shape}
        print("  %d pieces, in %d worlds (%.0f%% of bounded), across %d of %d constant points"
              % (len(shape), n, 100 * n / len(inside), len(pts), len(VOIDS) * len(NOISES)))
        for line in draw(shape):
            print("      " + line)
        print()


if __name__ == "__main__":
    main()
