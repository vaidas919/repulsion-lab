"""P7: crystals - same-frequency material that holds together.

Reads a two-layer recording (kaleido -2). Each layer is read on its own.
Frequency of a place: turns from rising to falling over the last WINDOW moments (as
render_colours.py), so in steps of 1/WINDOW. Swing: highest minus lowest pressure in
that window.

Every SAMPLE moments from T0:
  patch   = a 4-connected group of at least MIN_SIZE alive places with the same frequency step
  follow  = a patch is the same as one SAMPLE moments earlier if its step differs by at most 1
            and they overlap by at least half of the smaller
  crystal = a patch followed for at least LIFE moments
Scores per run:
  crystals         = number of crystals;  median life = their median life in moments
  joining          = among alive places beside a crystal (4-neighbour, not in it), the share
                     inside it SAMPLE moments later: same-frequency neighbours (step within 1)
                     over different-frequency neighbours (step 3 or more away)
  calm             = median swing of places inside crystals / of alive places in no patch
Dimension, reported, not scored: at the crystal's own level, each step its mean pressure
either fell (relief) or rose (pressure); the share of next steps in which it grew, after
relief and after pressure.
Limits: patches do not wrap at the edge of a layer.

Usage: python3 scripts/crystal.py world.bin N
"""
import sys
import numpy as np
from scipy import ndimage

WINDOW, SAMPLE, T0, MIN_SIZE, LIFE = 40, 10, 500, 4, 100

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    T = len(d)
    out = {}
    for layer in (0, 1):
        x0 = layer * L
        vals = np.full((WINDOW, N, L), np.nan, np.float32)
        turns = np.zeros((WINDOW, N, L), np.uint8)
        prev = dprev = None
        tracks = {}                 # id -> dict(step, life, sizes, press, born)
        prev_lab, prev_ids, prev_steps = None, {}, {}
        nid = 0
        join_same = [0, 0]; join_diff = [0, 0]
        sw_in, sw_free = [], []
        pending = None              # (crystal masks of last sample, neighbour masks) for joining
        for k in range(T):
            v = np.asarray(d[k, 1:]).reshape(N, N)[:, x0:x0 + L].copy()
            alive = v >= 0
            s = k % WINDOW
            vals[s] = np.where(alive, v, np.nan)
            t = np.zeros(v.shape, np.uint8)
            if prev is not None:
                dd = np.where(alive & (prev >= 0), np.sign(v - prev), 0)
                if dprev is not None:
                    t = ((dprev > 0) & (dd <= 0) & alive).astype(np.uint8)
                dprev = dd
            prev = v; turns[s] = t
            if k < T0 or k % SAMPLE:
                continue
            full = ~np.isnan(vals).any(0)
            step = turns.sum(0).astype(np.int16)
            swing = np.where(full, np.nanmax(np.where(full, vals, 0), 0) - np.nanmin(np.where(full, vals, 0), 0), np.nan)
            ok = full & alive
            lab = np.zeros((N, L), np.int32); count = 0
            for st in np.unique(step[ok]):
                l, n = ndimage.label(ok & (step == st))
                if n:
                    sizes = ndimage.sum(np.ones_like(l), l, np.arange(1, n + 1))
                    big = np.zeros(n + 1, bool); big[1:] = sizes >= MIN_SIZE
                    keep = big[l]
                    lab[keep] = l[keep] + count
                    count += n
            ids = {}; steps = {}
            labels = np.unique(lab[lab > 0])
            # joining, from the previous sample's crystals
            if pending is not None:
                for mask, nb_same, nb_diff in pending:
                    joined = np.zeros_like(mask)
                    over = np.unique(lab[mask & (lab > 0)])
                    for o in over:
                        joined |= lab == o
                    join_same[0] += (nb_same & joined).sum(); join_same[1] += nb_same.sum()
                    join_diff[0] += (nb_diff & joined).sum(); join_diff[1] += nb_diff.sum()
            pending = []
            for lb in labels:
                m = lab == lb
                st = int(step[m][0]); size = int(m.sum()); press = float(v[m].mean())
                match = None
                if prev_lab is not None:
                    o, c = np.unique(prev_lab[m & (prev_lab > 0)], return_counts=True)
                    best = 0
                    for oo, cc in zip(o, c):
                        tid = prev_ids.get(oo)
                        if tid is None or abs(prev_steps[oo] - st) > 1:
                            continue
                        if cc >= 0.5 * min(size, tracks[tid]["sizes"][-1]) and cc > best:
                            best, match = cc, tid
                if match is None or match in ids.values():
                    match = nid; nid += 1
                    tracks[match] = dict(life=0, sizes=[], press=[])
                else:
                    tracks[match]["life"] += SAMPLE
                tracks[match]["sizes"].append(size); tracks[match]["press"].append(press)
                ids[lb] = match; steps[lb] = st
                if tracks[match]["life"] >= LIFE:
                    sw_in.append(swing[m])
                    ring = ndimage.binary_dilation(m) & ~m & ok
                    pending.append((m, ring & (np.abs(step - st) <= 1), ring & (np.abs(step - st) >= 3)))
            free = ok & (lab == 0)
            sw_free.append(swing[free])
            prev_lab, prev_ids, prev_steps = lab, ids, steps
        cr = [tr for tr in tracks.values() if tr["life"] >= LIFE]
        grow_after = {1: [0, 0], -1: [0, 0]}
        for tr in cr:
            p, z = tr["press"], tr["sizes"]
            for i in range(1, len(p) - 1):
                sign = 1 if p[i] < p[i - 1] else -1 if p[i] > p[i - 1] else 0
                if sign:
                    grow_after[sign][0] += z[i + 1] > z[i]; grow_after[sign][1] += 1
        si = np.concatenate(sw_in) if sw_in else np.array([]); sf = np.concatenate(sw_free) if sw_free else np.array([])
        out[layer] = dict(n=len(cr), lives=[tr["life"] for tr in cr],
                          js=join_same, jd=join_diff, si=si[~np.isnan(si)], sf=sf[~np.isnan(sf)], ga=grow_after)
    n = out[0]["n"] + out[1]["n"]
    lives = out[0]["lives"] + out[1]["lives"]
    js = [out[0]["js"][i] + out[1]["js"][i] for i in (0, 1)]
    jd = [out[0]["jd"][i] + out[1]["jd"][i] for i in (0, 1)]
    rs = js[0] / js[1] if js[1] else float("nan"); rd = jd[0] / jd[1] if jd[1] else float("nan")
    si = np.concatenate([out[0]["si"], out[1]["si"]]); sf = np.concatenate([out[0]["sf"], out[1]["sf"]])
    calm = np.median(si) / np.median(sf) if len(si) and len(sf) and np.median(sf) > 0 else float("nan")
    ga = {s: [out[0]["ga"][s][i] + out[1]["ga"][s][i] for i in (0, 1)] for s in (1, -1)}
    gr = lambda s: ga[s][0] / ga[s][1] if ga[s][1] else float("nan")
    print("%s  crystals %d  median life %s  joining same %.4f / different %.4f = %.3f  calm %.3f  "
          "dimension: grew after relief %.3f (%d)  after pressure %.3f (%d)"
          % (path, n, ("%.0f" % np.median(lives)) if lives else "-", rs, rd, rs / rd if rd else float("nan"),
             calm, gr(1), ga[1][1], gr(-1), ga[-1][1]))

if __name__ == "__main__":
    main()
