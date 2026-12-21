"""Do stable hieroglyphs beat like metronomes, and do near ones fall into step?

Every hieroglyph that holds for at least LIFE units is followed, and its mean
pressure is taken at each recorded moment: that is its beat. For every pair that
lives at the same time, the beats are compared over their shared life
(correlation of their changes, so slow drifts do not count). Pairs are sorted by
how far apart they are, and by whether they are the same hieroglyph or not.

Control: the same pairs, with one beat shifted in time by a random amount
within its own life. If near pairs move together more than the control does,
they are falling into step.

Use:  python3 scripts/metronomes.py world.bin [N]
"""
import sys, os, random
from collections import defaultdict
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import canonical

LIFE = 60

def beats(path, N):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    live, done, nid = {}, [], 0
    for row in d:
        t = float(row[0]); v = row[1:].reshape(N, N)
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
                h = live[mt]; h["cells"] = cells; h["beat"].append(p); new[mt] = h
            else:
                new[nid] = {"cells": cells, "kind": kd, "born": t, "beat": [p]}; nid += 1
        for i, h in live.items():
            if i not in new:
                done.append(h)
        live = new
    done += list(live.values())
    out = []
    for h in done:
        if len(h["beat"]) >= LIFE:
            xs = [x for x, _ in h["cells"]]; ys = [y for _, y in h["cells"]]
            out.append({"kind": h["kind"], "born": int(round(h["born"])), "beat": np.array(h["beat"]),
                        "at": (np.mean(xs), np.mean(ys))})
    return out

def together(a, b, shift=0):
    s = max(a["born"], b["born"]); e = min(a["born"] + len(a["beat"]), b["born"] + len(b["beat"]))
    if e - s < LIFE:
        return None
    x = a["beat"][s - a["born"]:e - a["born"]]
    y = b["beat"][s - b["born"]:e - b["born"]]
    if shift:
        y = np.roll(y, shift % len(y))
    dx, dy = np.diff(x), np.diff(y)
    if dx.std() == 0 or dy.std() == 0:
        return None
    return float(np.corrcoef(dx, dy)[0, 1])

if __name__ == "__main__":
    path = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 41
    hs = beats(path, N); rnd = random.Random(1)
    print("%d hieroglyphs held for %d units or more" % (len(hs), LIFE))
    rows = defaultdict(lambda: ([], []))
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            a, b = hs[i], hs[j]
            dist = np.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1])
            dist = min(dist, np.hypot(N - abs(a["at"][0] - b["at"][0]), N - abs(a["at"][1] - b["at"][1])))
            r = together(a, b)
            if r is None:
                continue
            c = together(a, b, rnd.randrange(5, LIFE))
            band = "near (under 4 places)" if dist < 4 else "close (4 to 10)" if dist < 10 else "mid (10 to 24)" if dist < 24 else "far (over 24)"
            key = (band, "same hieroglyph" if a["kind"] == b["kind"] else "different")
            rows[key][0].append(r); rows[key][1].append(c if c is not None else 0.0)
    print("\nhow much pairs move together (correlation of their beats' changes; 0 = not at all):")
    for band in ("near (under 4 places)", "close (4 to 10)", "mid (10 to 24)", "far (over 24)"):
        for same in ("same hieroglyph", "different"):
            r, c = rows[(band, same)]
            if r:
                print("  %-22s %-16s pairs %5d   together %+.3f   control %+.3f" % (band, same, len(r), np.mean(r), np.mean(c)))
