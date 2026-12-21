"""Do hieroglyphs that sense each other hold together longer, like atoms?

Follows, over time, both lone hieroglyphs and arrangements: hieroglyphs within
one empty place of each other (see level2.py). An arrangement keeps its identity
while it shares pieces with the one before and keeps the same make-up. Reports
how long each kind lasts. Only moments before the world gets crowded are read;
lives still going at that point are left out.

Use:  python3 scripts/atoms.py world.bin [N]
"""
import sys, os
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import groups
from level2 import kind, neighbours

def units(active):
    """lone hieroglyphs and arrangements, each as (cells, make-up)"""
    gs = [list(g) for g in groups(active)]
    parent = list(range(len(gs)))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for i, j in neighbours(gs):
        parent[find(i)] = find(j)
    comp = defaultdict(list)
    for i in range(len(gs)):
        comp[find(i)].append(i)
    out = []
    for members in comp.values():
        cells = frozenset(c for i in members for c in gs[i])
        out.append((cells, tuple(sorted(kind(gs[i]) for i in members))))
    return out

def lives(path, N):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    live, done = {}, []
    nid = 0
    for row in d:
        t = float(row[0]); act = row[1:].reshape(N, N) >= 0
        if act.mean() > 0.35:
            break                       # crowded from here: stop reading
        cells = {(int(x), int(y)) for y, x in zip(*np.nonzero(act))}
        new = {}
        for c, mk in units(cells):
            m = next((i for i, (pc, pm, _) in live.items() if pm == mk and pc & c and i not in new), None)
            if m is not None:
                new[m] = (c, mk, live[m][2])
            else:
                new[nid] = (c, mk, t); nid += 1
        for i, (c, mk, born) in live.items():
            if i not in new:
                done.append((mk, t - born))
        live = new
    return done

def report(done, top=10):
    by = defaultdict(list)
    for mk, L in done:
        by[mk].append(L)
    rows = sorted(by.items(), key=lambda kv: -len(kv[1]))[:top]
    for mk, Ls in rows:
        Ls = np.array(Ls)
        print("  %-22s seen %5d   median life %5.1f   longest 10%% from %5.1f"
              % (" + ".join(mk), len(Ls), np.median(Ls), np.percentile(Ls, 90)))

if __name__ == "__main__":
    report(lives(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 41))
