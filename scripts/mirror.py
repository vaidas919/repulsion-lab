"""P13: do whole shapes rise and fall as mirrored exponentials, as their units do?

In one unit this is built in: pressure grows as p * exp(growth * dt), and void relief
takes a share of p per empty side, so both rise and fall are exponential. A shape is a
group of units; its total pressure is not bound by the code to be exponential.

Reads a two-layer recording (kaleido -2); each layer on its own.
Stable shapes as in material.py: every STEP moments, a group of touching living places
of at most MAX_CELLS places, with the same places at this reading and the HOLD before it.
Each stable shape is read once, when first found stable, over the moments it has held:
  P(t) = the total pressure of its places, each moment of that span
  runs = stretches where ln P only rises, or only falls, at least MIN_RUN moments long
  each run: its log-rate (slope of ln P against time) in its first half and its second
  half; in an exponential the log-rate is constant, so CONSTANCY = second / first is 1
  (a straight-line rise gives clearly below 1). The rate is the slope over the whole run.
Also, as a reference, the same for single places (built in, so expected near 1).
Per run of the script: for rising and for falling runs, the count, the median constancy
and the median |rate|.

Usage: python3 scripts/mirror.py world.bin N
"""
import sys
import numpy as np
from scipy import ndimage

STEP, HOLD, MAX_CELLS, MIN_RUN = 5, 4, 40, 6
SPAN = STEP * HOLD + 1

def runs_of(y):
    """split a series into maximal stretches that only rise or only fall"""
    out, start = [], 0
    d = np.sign(np.diff(y))
    for i in range(1, len(d) + 1):
        if i == len(d) or d[i] != d[start] or d[i] == 0:
            if d[start] != 0 and i - start + 1 >= MIN_RUN:
                out.append((int(d[start]), y[start:i + 1]))
            start = i
    return out

def fit(y):
    z = np.log(y); h = len(z) // 2
    rate = np.polyfit(np.arange(len(z)), z, 1)[0]
    s1 = np.polyfit(np.arange(h + 1), z[:h + 1], 1)[0]
    s2 = np.polyfit(np.arange(len(z) - h), z[h:], 1)[0]
    return rate, (s2 / s1) if s1 != 0 else np.nan

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    shape_fits = {1: [], -1: []}; unit_fits = {1: [], -1: []}
    rng = np.random.default_rng(0)
    for layer in (0, 1):
        ring = np.zeros((SPAN, N, L), np.float32)
        hist, seen = [], set()
        for k in range(len(d)):
            v = np.asarray(d[k, 1:]).reshape(N, N)[:, layer * L:(layer + 1) * L]
            ring[k % SPAN] = v
            if k % STEP:
                continue
            lab, n = ndimage.label(v >= 0)
            cur = {}
            for i, sl in enumerate(ndimage.find_objects(lab)):
                m = lab[sl] == i + 1
                if m.sum() <= MAX_CELLS:
                    cur[(sl[0].start, sl[1].start, m.shape, m.tobytes())] = (sl, m)
            hist.append(set(cur))
            if len(hist) <= HOLD or k < SPAN:
                continue
            keep = set(cur)
            for h in hist[-HOLD - 1:-1]:
                keep &= h
            hist = hist[-HOLD - 1:]
            order = [(k - j) % SPAN for j in range(SPAN - 1, -1, -1)]
            series = ring[order]                                  # SPAN x N x L, oldest first
            for key in keep - seen:
                sl, m = cur[key]
                block = series[:, sl[0], sl[1]][:, m]             # SPAN x cells
                if (block < 0).any():
                    continue
                P = block.sum(1).astype(np.float64)
                for sign, y in runs_of(P):
                    shape_fits[sign].append(fit(y))
                c = rng.integers(block.shape[1])                  # one place of it, as reference
                for sign, y in runs_of(block[:, c].astype(np.float64)):
                    unit_fits[sign].append(fit(y))
            seen |= keep
    def summary(f):
        a = np.array(f) if f else np.zeros((0, 2))
        a = a[np.isfinite(a).all(1)] if len(a) else a
        return len(a), (np.median(a[:, 1]) if len(a) else np.nan), (np.median(np.abs(a[:, 0])) if len(a) else np.nan)
    sr, sf, ur, uf = summary(shape_fits[1]), summary(shape_fits[-1]), summary(unit_fits[1]), summary(unit_fits[-1])
    print("%s  shapes: rising %d runs constancy %.4f rate %.4f  falling %d runs constancy %.4f rate %.4f  |  "
          "places: rising %d constancy %.4f rate %.4f  falling %d constancy %.4f rate %.4f"
          % ((path,) + sr + sf + ur + uf))

if __name__ == "__main__":
    main()
