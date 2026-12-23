"""P6: does the emotion of a meeting decide whether a place stays bounded or escapes?

Reads a two-layer recording (kaleido -2). A place in layer A and the same place in
layer B are partners: a pair. As in render_emotion.py, every STEP moments a pair
MEETS when both are alive with close frequencies (render_colours.py). AHEAD moments
later its mean pressure has either
  fallen: relief (toward null)      or     risen: pressure (away from null).
Escape: a place goes from alive to inert (its pressure reached the escape level).
A pair escapes when either partner escapes after the pair's first meeting.
Bounded: neither partner escapes after the first meeting, to the end of the run.

So that escape itself is not counted as feeling, readings that end within
GUARD moments of the pair's escape are left out.
Pairs with at least MIN_READ readings are kept.
  relief share = relief readings / all readings
  relief pairs: share above 0.5     pressure pairs: share below 0.5
Scores:
  bounded difference = bounded rate of relief pairs - bounded rate of pressure pairs
  escape ratio       = median moments from first meeting to escape, pressure pairs / relief pairs
A group with fewer than MIN_GROUP pairs makes its score unscorable.
Also writes an escape-time map (.npy): per pair, moments from first meeting to escape;
-1 bounded; -2 never met.

Usage: python3 scripts/escape_emotion.py world.bin N [map.npy]
"""
import sys
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from render_colours import Spectra, CLOSE, STEP

AHEAD, GUARD, MIN_READ, MIN_GROUP = 10, 50, 10, 20

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    y0, y1 = N // 2 - L // 2, N // 2 + L // 2
    def layers(k):
        v = np.asarray(d[k, 1:]).reshape(N, N)[y0:y1]
        return v[:, :L], v[:, L:]
    T = len(d)
    SA, SB = Spectra((L, L)), Spectra((L, L))
    first_meet = np.full((L, L), -1, np.int64)
    esc = np.full((L, L), -1, np.int64)           # first escape of either partner after first meeting
    reads_k, reads_s = [], []                      # per sample: moment, sign (+1 relief, -1 pressure, 0 none)
    pa = pb = None
    for k in range(T):
        a, b = layers(k)
        fa, la = SA.step(a); fb, lb = SB.step(b)
        if pa is not None:
            e = ((pa >= 0) & (a == -2)) | ((pb >= 0) & (b == -2))
            new = e & (first_meet >= 0) & (esc < 0)
            esc[new] = k
        pa, pb = a.copy(), b.copy()
        if k % STEP or k + AHEAD >= T:
            continue
        meet = la & lb & (np.abs(fa - fb) < CLOSE)
        first_meet[meet & (first_meet < 0)] = k
        a2, b2 = layers(k + AHEAD)
        ok = meet & (a2 >= 0) & (b2 >= 0)
        dp = (a2 + b2) / 2 - (a + b) / 2
        s = np.zeros((L, L), np.int8); s[ok & (dp < 0)] = 1; s[ok & (dp > 0)] = -1
        reads_k.append(k); reads_s.append(s)
    K = np.array(reads_k); S = np.array(reads_s)                 # samples x L x L
    limit = np.where(esc >= 0, esc - GUARD, T)                   # readings must end before this
    valid = (K[:, None, None] + AHEAD) < limit[None]
    rel = ((S == 1) & valid).sum(0); pre = ((S == -1) & valid).sum(0)
    n = rel + pre
    keep = (n >= MIN_READ) & (first_meet >= 0)
    share = np.where(n > 0, rel / np.maximum(n, 1), 0.5)
    rp, pp = keep & (share > 0.5), keep & (share < 0.5)
    bounded = esc < 0
    etime = np.where(esc >= 0, esc - first_meet, -1)
    def rate(m):
        return bounded[m].mean() if m.sum() >= MIN_GROUP else float("nan")
    br, bp = rate(rp), rate(pp)
    er = etime[rp & ~bounded]; ep = etime[pp & ~bounded]
    ratio = (np.median(ep) / np.median(er)) if len(er) >= MIN_GROUP and len(ep) >= MIN_GROUP and np.median(er) > 0 else float("nan")
    print("%s  kept %d  relief pairs %d (bounded %.3f)  pressure pairs %d (bounded %.3f)  bounded difference %+.3f  "
          "escaped: relief %d pressure %d  escape ratio %.3f  mean relief share %.3f"
          % (path, keep.sum(), rp.sum(), br, pp.sum(), bp, br - bp, len(er), len(ep), ratio, share[keep].mean() if keep.any() else float("nan")))
    if len(sys.argv) > 3:
        m = np.where(first_meet < 0, -2, etime)
        np.save(sys.argv[3], np.stack([m, np.where(keep, share, np.nan)]))

if __name__ == "__main__":
    main()
