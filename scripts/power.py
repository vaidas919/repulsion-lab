"""Power: the cumulative work of every return towards null, region by region.

A wave is a piece's pressure rising away from null and coming back. Its energy
is the pressure given up on the way back down. Between two recorded moments,
every piece that stays active and loses pressure adds that loss; the sum over a
region per unit of time is the region's power.

Then each pair of regions is compared: the power of one is correlated with the
power of the other at time lags from -LAG to +LAG. A peak at a positive lag
means the first region's power comes before the second's: it leads.

Use:  python3 scripts/power.py world.bin N
      (for a world made with -Q: four regions, as in kaleido)
"""
import sys
import numpy as np

NAMES = ["as ours", "with an edge", "weak void, much noise", "strong void"]
LAG = 200

def regions(N):
    h = N // 2
    return [(slice(0, h), slice(0, h)), (slice(0, h), slice(h, N)), (slice(h, N), slice(0, h)), (slice(h, N), slice(h, N))]

def power(path, N):
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    t = np.array(d[:, 0]); dt = np.diff(t)
    out = np.zeros((4, len(d) - 1)); waves = np.zeros(4)
    prev = np.array(d[0, 1:]).reshape(N, N)
    for k in range(1, len(d)):
        cur = np.array(d[k, 1:]).reshape(N, N)
        both = (prev >= 0) & (cur >= 0)
        drop = np.where(both, np.maximum(prev - cur, 0), 0)
        for q, (ys, xs) in enumerate(regions(N)):
            out[q, k - 1] = drop[ys, xs].sum() / dt[k - 1]
        prev = cur
    return t[1:], out

def lead(a, b):
    a = (a - a.mean()) / (a.std() + 1e-12); b = (b - b.mean()) / (b.std() + 1e-12)
    best, at = -2, 0
    for L in range(-LAG, LAG + 1):
        x, y = (a[:len(a) - L], b[L:]) if L >= 0 else (a[-L:], b[:len(b) + L])
        r = float(np.mean(x * y))
        if r > best:
            best, at = r, L
    return at, best

if __name__ == "__main__":
    path, N = sys.argv[1], int(sys.argv[2])
    t, P = power(path, N)
    print("power of each region (pressure returned towards null per unit time):")
    print("  %-22s %10s %10s %10s" % ("", "mean", "peak", "share"))
    tot = P.sum()
    for q in range(4):
        print("  %-22s %10.1f %10.1f %9.0f%%" % (NAMES[q], P[q].mean(), P[q].max(), 100 * P[q].sum() / tot))
    print("\nwho leads whom (lag of best match; positive: the first comes before the second):")
    for i in range(4):
        for j in range(i + 1, 4):
            L, r = lead(P[i], P[j])
            who = "%s leads by %d" % (NAMES[i], L) if L > 0 else "%s leads by %d" % (NAMES[j], -L) if L < 0 else "together"
            print("  %-22s & %-22s match %.2f   %s" % (NAMES[i], NAMES[j], r, who))
