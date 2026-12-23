"""P9 (from P8's crossover.py, resonance fixed): crossovers - does a crystal in one world appear in the other?

Reads a two-layer recording (kaleido -2). Patches and crystals as in crystal.py,
in each layer on its own (frequency = turns over WINDOW moments; patch = connected
group of at least MIN_SIZE alive places with one frequency step; followed when the
step differs by at most 1 and they overlap by half the smaller; crystal = followed
for at least LIFE moments).

Every SAMPLE moments from T0, each crystal in either layer is a CHANCE. Measured
over the crystal's places, at that moment:
  resonance = share of its places where the other layer is alive with a frequency
              step within 1 of the crystal's
  pressure  = mean pressure of both layers over those places that are alive
              (the drive toward null)
  (resonance is how the two layers move together there, not whether their steps
  are equal, so that it does not already contain the crossing)
  resonance = correlation, over the last WINDOW moments, of the mean pressure of
              the crystal's places in its own layer and in the other layer
  cover     = share of the crystal's places covered, in the other layer, by patches
              with a step within 1 of the crystal's
Only chances with cover below 0.25 count (nothing has crossed yet).
The chance CROSSES if cover is at least 0.5 at the next sample and still at least
0.5 KEEP moments later.
Chances are split at the run's medians of resonance and pressure (high = above the
median) into: both high, resonance only, pressure only, both low.
A quarter with fewer than MIN_CH chances is unscorable.

Usage: python3 scripts/crossover.py world.bin N
"""
import sys
import numpy as np
from scipy import ndimage

WINDOW, SAMPLE, T0, MIN_SIZE, LIFE, KEEP, MIN_CH = 40, 10, 500, 4, 100, 50, 20

class Layer:
    def __init__(self, N, L):
        self.vals = np.full((WINDOW, N, L), np.nan, np.float32)
        self.turns = np.zeros((WINDOW, N, L), np.uint8)
        self.prev = self.dprev = None
        self.prev_lab = None; self.prev_ids = {}; self.prev_steps = {}
        self.tracks = {}
    def feed(self, k, v):
        alive = v >= 0; s = k % WINDOW
        self.vals[s] = np.where(alive, v, np.nan)
        t = np.zeros(v.shape, np.uint8)
        if self.prev is not None:
            dd = np.where(alive & (self.prev >= 0), np.sign(v - self.prev), 0)
            if self.dprev is not None:
                t = ((self.dprev > 0) & (dd <= 0) & alive).astype(np.uint8)
            self.dprev = dd
        self.prev = v; self.turns[s] = t
    def sample(self, v, nid):
        alive = v >= 0
        full = ~np.isnan(self.vals).any(0)
        step = self.turns.sum(0).astype(np.int16)
        ok = full & alive
        lab = np.zeros(v.shape, np.int32); count = 0
        for st in np.unique(step[ok]):
            l, n = ndimage.label(ok & (step == st))
            if n:
                sizes = ndimage.sum(np.ones_like(l), l, np.arange(1, n + 1))
                big = np.zeros(n + 1, bool); big[1:] = sizes >= MIN_SIZE
                keep = big[l]; lab[keep] = l[keep] + count; count += n
        ids, steps, new = {}, {}, []
        for lb in np.unique(lab[lab > 0]):
            m = lab == lb; st = int(step[m][0]); size = int(m.sum())
            match = None
            if self.prev_lab is not None:
                o, c = np.unique(self.prev_lab[m & (self.prev_lab > 0)], return_counts=True); best = 0
                for oo, cc in zip(o, c):
                    tid = self.prev_ids.get(oo)
                    if tid is None or abs(self.prev_steps[oo] - st) > 1:
                        continue
                    if cc >= 0.5 * min(size, self.tracks[tid]["size"]) and cc > best:
                        best, match = cc, tid
            if match is None or match in ids.values():
                match = nid[0]; nid[0] += 1
                self.tracks[match] = dict(life=0, size=size)
                new.append((match, m, st))
            else:
                self.tracks[match]["life"] += SAMPLE; self.tracks[match]["size"] = size
            ids[lb] = match; steps[lb] = st
        self.prev_lab, self.prev_ids, self.prev_steps = lab, ids, steps
        crystals = [(lab == lb, steps[lb]) for lb in ids if self.tracks[ids[lb]]["life"] >= LIFE]
        return step, ok, crystals, new, lab

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    lay = [Layer(N, L), Layer(N, L)]; nid = [0]
    chances = []               # [resonance, pressure, crossed]
    pending = []               # (index, other layer, mask, step, sample to check, stage)
    for k in range(len(d)):
        v = np.asarray(d[k, 1:]).reshape(N, N)
        vs = (v[:, :L].copy(), v[:, L:].copy())
        lay[0].feed(k, vs[0]); lay[1].feed(k, vs[1])
        if k < T0 or k % SAMPLE:
            continue
        res = [lay[i].sample(vs[i], nid) for i in (0, 1)]
        def cover(o, mask, st):
            ostep, lab = res[o][0], res[o][4]
            return ((lab[mask] > 0) & (np.abs(ostep[mask] - st) <= 1)).mean()
        still = []
        for idx, o, mask, st, due, stage in pending:
            if due != k:
                still.append((idx, o, mask, st, due, stage)); continue
            if cover(o, mask, st) < 0.5:
                continue
            if stage == 0:
                still.append((idx, o, mask, st, k + KEEP, 1))
            else:
                chances[idx][2] = True
        pending = still
        for i in (0, 1):
            o = 1 - i
            for mask, st in res[i][2]:
                if cover(o, mask, st) >= 0.25:
                    continue
                with np.errstate(all="ignore"):
                    ma = np.nanmean(lay[i].vals[:, mask].astype(np.float64), 1)
                    mb = np.nanmean(lay[o].vals[:, mask].astype(np.float64), 1)
                okm = np.isfinite(ma) & np.isfinite(mb)
                rs = np.nan                      # no number: left out of the quarters, and counted
                if okm.sum() >= 10:
                    xa, xb = ma[okm] - ma[okm].mean(), mb[okm] - mb[okm].mean()
                    den = np.sqrt((xa * xa).sum() * (xb * xb).sum())
                    if den > 1e-12:
                        rs = float((xa * xb).sum() / den)
                a, b = vs[i][mask], vs[o][mask]
                pv = np.concatenate([a[a >= 0], b[b >= 0]])
                chances.append([rs, pv.mean() if len(pv) else 0.0, False])
                pending.append((len(chances) - 1, o, mask, st, k + SAMPLE, 0))
    C = np.array([[c[0], c[1]] for c in chances]) if chances else np.zeros((0, 2))
    crossed = np.array([c[2] for c in chances], bool)
    if not len(C):
        print(path, "no chances"); return
    has = np.isfinite(C[:, 0])
    mr, mp = np.median(C[has, 0]) if has.any() else np.nan, np.median(C[:, 1])
    hr, hp = has & (C[:, 0] > mr), C[:, 1] > mp
    lo_r = has & ~(C[:, 0] > mr)
    q = {"both high": hr & hp, "resonance only": hr & ~hp, "pressure only": lo_r & hp, "both low": lo_r & ~hp}
    rate = {kk: (crossed[m].mean() if m.sum() >= MIN_CH else float("nan"), int(m.sum())) for kk, m in q.items()}
    side = max(rate["resonance only"][0], rate["pressure only"][0])
    ratio = rate["both high"][0] / side if side > 0 else float("nan")
    print("%s  no resonance number %d  chances %d  crossed %d  rate %.5f  medians: resonance %.3f pressure %.3f  " % (path, int((~has).sum()), len(C), crossed.sum(), crossed.mean(), mr, mp)
          + "  ".join("%s %.5f (%d)" % (kk, r, n) for kk, (r, n) in rate.items()) + "  both-high / best single %.3f" % ratio)

if __name__ == "__main__":
    main()
