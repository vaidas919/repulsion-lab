"""A census of freak conditions across many worlds.

Every world holds every condition possible; rare ones show only when enough
worlds are run. From each recorded world this counts:

  inner      a living piece with no empty side, inside a living group: its
             neighbours carry its need on to pieces that do have empty sides.
  entombed   a living piece walled in by inert material only: no empty side and
             no living neighbour. Nothing can relieve it; it can only creep
             towards breaking. Counted once per spell, with how long it lasted.
  locked     a living piece whose pressure does not change at all for LOCK
             units in a row: stuck, neither relieved nor rising.
  cascade    a moment where at least CASCADE pieces stop being active at once
             (escape or burnout), measured against the world's living pieces.
  sealed     a stretch where the world holds no void at all.

Use:  python3 scripts/freaks.py N world1.bin [world2.bin ...]
"""
import sys
import numpy as np

LOCK = 50
CASCADE = 0.25

def census(path, N, wrap=True):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    t = d[:, 0]; v = d[:, 1:].reshape(-1, N, N)
    act = v >= 0; void = v == -1
    def around(m):
        if wrap:
            return sum(np.roll(m, s, axis=a).astype(int) for a in (1, 2) for s in (1, -1))
        p = np.pad(m, ((0, 0), (1, 1), (1, 1)), constant_values=False)
        return p[:, :-2, 1:-1].astype(int) + p[:, 2:, 1:-1] + p[:, 1:-1, :-2] + p[:, 1:-1, 2:]
    emptyn = around(void); livingn = around(act)
    inner = act & (emptyn == 0) & (livingn > 0)
    tomb = act & (emptyn == 0) & (livingn == 0)
    # entombed spells: per place, runs of moments entombed while alive
    tomb_runs, run = [], np.zeros((N, N), int)
    for k in range(len(t)):
        ended = (run > 0) & ~tomb[k]
        tomb_runs += run[ended].tolist()
        run = np.where(tomb[k], run + 1, 0)
    tomb_runs += run[run > 0].tolist()
    # locked: unchanged pressure while alive
    same = act[1:] & act[:-1] & (v[1:] == v[:-1])
    lock_runs, run = [], np.zeros((N, N), int)
    for k in range(len(same)):
        ended = (run > 0) & ~same[k]
        lock_runs += run[ended].tolist()
        run = np.where(same[k], run + 1, 0)
    lock_runs += run[run > 0].tolist()
    locks = [r for r in lock_runs if r >= LOCK]
    # cascades
    alive = act.sum((1, 2))
    stopped = (act[:-1] & ~act[1:]).sum((1, 2))
    casc = int(np.sum((alive[:-1] >= 20) & (stopped >= CASCADE * alive[:-1])))
    sealed = int(np.sum(void.sum((1, 2)) == 0))
    return {"inner": int(inner.sum()), "entombed": len(tomb_runs), "entombed_long": max(tomb_runs) if tomb_runs else 0,
            "locked": len(locks), "locked_long": max(locks) if locks else 0,
            "cascades": casc, "sealed": sealed, "moments": len(t)}

if __name__ == "__main__":
    N = int(sys.argv[1]); rows = [census(p, N) for p in sys.argv[2:]]
    n = len(rows)
    print("%d worlds" % n)
    for key, label in (("inner", "inner moments (no empty side, living group)"), ("entombed", "entombed spells (walled in by inert only)"), ("locked", "locked pieces (unchanged %d+ units)" % LOCK),
                       ("cascades", "cascades (a quarter or more stop at once)"), ("sealed", "moments sealed (no void)")):
        vals = np.array([r[key] for r in rows])
        print("  %-44s in %3d of %d worlds; total %d; most in one world %d" % (label, int((vals > 0).sum()), n, int(vals.sum()), int(vals.max())))
    print("  longest entombed spell: %d units; longest lock: %d units" % (max(r["entombed_long"] for r in rows), max(r["locked_long"] for r in rows)))
