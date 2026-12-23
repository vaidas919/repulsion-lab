"""P5: do places in whole-number step with their partner swing harder, and does it spread?

Reads a two-layer recording (kaleido -2). Layer A is the left half, layer B the right;
a place in A and the same place in B are partners.

For every place, over the last WINDOW recorded moments:
  frequency = turns from rising to falling, per unit of time (as render_colours.py)
  swing     = highest minus lowest pressure while alive
A pair of partners is read every SAMPLE moments from T0 on, when both are alive for the
whole window and both frequencies are above zero.
  ratio  = higher frequency / lower frequency
  aligned   : within 5% of 1, 2, 3, 3/2 or 4/3
  unaligned : more than 15% from all of them
  (between: neither, left out)
Scores:
  amplification = median swing of aligned pairs / median swing of unaligned pairs
  clustering    = share aligned among the 4 neighbours of aligned pairs /
                  share aligned among the 4 neighbours of unaligned pairs
  growth        = share of read pairs aligned in the later half / in the earlier half
Also printed, not scored: amplification without the 1:1 ratio.

Usage: python3 scripts/aligned.py world.bin N
"""
import sys
import numpy as np

WINDOW, SAMPLE, T0 = 40, 10, 500
RATIOS = np.array([1.0, 2.0, 3.0, 1.5, 4.0 / 3.0])
NEAR, FAR = 0.05, 0.15

def main():
    path, N = sys.argv[1], int(sys.argv[2]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    y0, y1 = N // 2 - L // 2, N // 2 + L // 2
    vals = np.full((WINDOW, L, 2 * L), np.nan, np.float32)
    turns = np.zeros((WINDOW, L, 2 * L), np.uint8)
    prev = dprev = None
    rec = []                        # (time, swing, aligned, unaligned, ratio is 1:1, neighbour counts)
    end = len(d)
    mid = T0 + (end - T0) / 2
    for k in range(end):
        v = np.asarray(d[k, 1:]).reshape(N, N)[y0:y1].copy()
        alive = v >= 0
        slot = k % WINDOW
        vals[slot] = np.where(alive, v, np.nan)
        t = np.zeros(v.shape, np.uint8)
        if prev is not None:
            dd = np.where(alive & (prev >= 0), np.sign(v - prev), 0)
            if dprev is not None:
                t = ((dprev > 0) & (dd <= 0) & alive).astype(np.uint8)
            dprev = dd
        prev = v
        turns[slot] = t
        if k < T0 or k % SAMPLE:
            continue
        full = ~np.isnan(vals).any(0)
        freq = turns.sum(0) / WINDOW
        swing = np.nanmax(vals, 0) - np.nanmin(vals, 0)
        fa, fb = freq[:, :L], freq[:, L:]
        ok = full[:, :L] & full[:, L:] & (fa > 0) & (fb > 0)
        hi, lo = np.maximum(fa, fb), np.minimum(fa, fb)
        r = np.where(ok, hi / np.where(lo > 0, lo, 1), 0)
        dist = np.min(np.abs(r[..., None] / RATIOS - 1), -1)
        al = ok & (dist < NEAR)
        un = ok & (dist > FAR)
        one = ok & (np.abs(r - 1) < NEAR)
        sw = (swing[:, :L] + swing[:, L:]) / 2
        nb_al = sum(np.roll(al, s, a) for s in (1, -1) for a in (0, 1))
        nb_ok = sum(np.roll(al | un, s, a) for s in (1, -1) for a in (0, 1))
        rec.append((d[k, 0] if k < end else k, k >= mid, sw[al], sw[un], sw[al & ~one],
                    nb_al[al].sum(), nb_ok[al].sum(), nb_al[un].sum(), nb_ok[un].sum(),
                    al.sum(), (al | un).sum()))
    s_al = np.concatenate([x[2] for x in rec]); s_un = np.concatenate([x[3] for x in rec])
    s_al1 = np.concatenate([x[4] for x in rec])
    amp = np.median(s_al) / np.median(s_un) if len(s_al) and len(s_un) else float("nan")
    amp1 = np.median(s_al1) / np.median(s_un) if len(s_al1) and len(s_un) else float("nan")
    ca = sum(x[5] for x in rec) / max(sum(x[6] for x in rec), 1)
    cu = sum(x[7] for x in rec) / max(sum(x[8] for x in rec), 1)
    clus = ca / cu if cu > 0 else float("nan")
    early = [x for x in rec if not x[1]]; late = [x for x in rec if x[1]]
    se = sum(x[9] for x in early) / max(sum(x[10] for x in early), 1)
    sl = sum(x[9] for x in late) / max(sum(x[10] for x in late), 1)
    grow = sl / se if se > 0 else float("nan")
    print("%s  aligned %d  unaligned %d  amplification %.3f  (without 1:1 %.3f, n %d)  clustering %.3f  growth %.3f (%.3f -> %.3f)"
          % (path, len(s_al), len(s_un), amp, amp1, len(s_al1), clus, grow, se, sl))

if __name__ == "__main__":
    main()
