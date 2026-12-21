"""Does material build material? Hieroglyphs as the units of the next level.

Each hieroglyph found in a recorded world becomes one unit. Two hieroglyphs
are neighbours when they come within one empty place of each other (no closer
is possible: touching ones are a single hieroglyph). Neighbouring hieroglyphs
form arrangements, the next level up.

The control keeps the same hieroglyphs in each moment, each turned at random,
and drops them at random places where they do not touch. If arrangements in
the world come back more often than in the control, the world is building with
its hieroglyphs. Nothing is placed in the world itself; this only reads it.

Use:  python3 scripts/level2.py world.bin [N] [every]
"""
import sys, os, random
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import groups, canonical

KIND = {((0, 0),): "single", ((0, 0), (0, 1)): "bar", ((0, 0), (0, 1), (0, 2)): "bar3",
        ((0, 0), (0, 1), (1, 0)): "L"}

def kind(g):
    k = canonical(g)
    return KIND.get(k, "%d" % len(k))

def neighbours(gs):
    """pairs of hieroglyphs within one empty place (Chebyshev distance 2)"""
    owner = {}
    for i, g in enumerate(gs):
        for c in g:
            owner[c] = i
    pairs = set()
    for i, g in enumerate(gs):
        for (x, y) in g:
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    j = owner.get((x + dx, y + dy))
                    if j is not None and j != i:
                        pairs.add((min(i, j), max(i, j)))
    return pairs

def arrangements(gs, pairs):
    """connected arrangements of hieroglyphs, each as the sorted list of its kinds"""
    parent = list(range(len(gs)))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for i, j in pairs:
        parent[find(i)] = find(j)
    comp = {}
    for i in range(len(gs)):
        comp.setdefault(find(i), []).append(kind(gs[i]))
    return [tuple(sorted(c)) for c in comp.values() if len(c) > 1]

def scatter(gs, N, rnd):
    """the same hieroglyphs, turned at random, dropped where they touch nothing"""
    taken, out = set(), []
    for g in sorted(gs, key=len, reverse=True):
        pts = [tuple(p) for p in g]
        for _ in range(2000):
            r = rnd.randrange(8)
            q = [(y, x) if r & 4 else (x, y) for x, y in pts]
            q = [(-x if r & 1 else x, -y if r & 2 else y) for x, y in q]
            mx, my = min(p[0] for p in q), min(p[1] for p in q)
            ox, oy = rnd.randrange(N), rnd.randrange(N)
            cand = [(x - mx + ox, y - my + oy) for x, y in q]
            if any(x >= N or y >= N for x, y in cand):
                continue
            if any((x + dx, y + dy) in taken for x, y in cand for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            taken.update(cand); out.append(cand); break
    return out

def read(path, N, every, seed=1):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    rnd = random.Random(seed)
    world, ctrl = {"pairs": Counter(), "arr": Counter()}, {"pairs": Counter(), "arr": Counter()}
    for n, row in enumerate(d):
        if n % every:
            continue
        act = row[1:].reshape(N, N) >= 0
        if act.sum() < 100 or act.mean() > 0.35:
            continue
        cells = {(int(x), int(y)) for y, x in zip(*np.nonzero(act))}
        gs = [list(g) for g in groups(cells)]
        for gl, store in ((gs, world), (scatter(gs, N, rnd), ctrl)):
            pr = neighbours(gl)
            for i, j in pr:
                store["pairs"][tuple(sorted((kind(gl[i]), kind(gl[j]))))] += 1
            for a in arrangements(gl, pr):
                store["arr"][a] += 1
    return world, ctrl

def show(title, w, c, top=8):
    tw, tc = sum(w.values()) or 1, sum(c.values()) or 1
    print(title, "(world %d, control %d)" % (tw, tc))
    for k, n in w.most_common(top):
        r = (n / tw) / max(c[k] / tc, 1e-9)
        print("  %-28s world %5.1f%%  control %5.1f%%  x%.1f" % (" + ".join(k), 100 * n / tw, 100 * c[k] / tc, r))

if __name__ == "__main__":
    path = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 41
    every = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    w, c = read(path, N, every)
    show("neighbouring pairs of hieroglyphs", w["pairs"], c["pairs"])
    show("whole arrangements", w["arr"], c["arr"])
