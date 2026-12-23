"""P19: build the fluctuation fed into our world from unstable worlds.
Reads 3D recordings (kaleido3d, 24 wide, one record per unit of time), counts in each the
places that die (alive one unit, inert the next), sums them over the worlds, and scales the
sum so that its mean is MEAN sparks per unit (the P18 setting 0.25). Writes feed.f32 (one
float per unit), and feed_shuffled.f32: the same values in a shuffled order (fixed
generator, seed 19), which keeps every burst's size and loses its timing.
Usage: python3 scripts/p19_source.py OUTDIR world3d.bin [...]
"""
import sys, numpy as np
MEAN, N = 0.25, 24
out = sys.argv[1]; total = None
for f in sys.argv[2:]:
    d = np.memmap(f, np.float32, "r").reshape(-1, N ** 3 + 1)
    deaths = np.zeros(len(d))
    prev = np.asarray(d[0, 1:]) >= 0
    for k in range(1, len(d)):
        cur = np.asarray(d[k, 1:]); deaths[k] = (prev & (cur == -2)).sum(); prev = cur >= 0
    total = deaths if total is None else total + deaths
    print("%s  deaths %d  in bursts (units with deaths) %d" % (f, deaths.sum(), (deaths > 0).sum()))
feed = (total * MEAN / total.mean()).astype(np.float32)
feed.tofile(out + "/feed.f32")
np.random.default_rng(19).permutation(feed).astype(np.float32).tofile(out + "/feed_shuffled.f32")
print("feed: %d units, mean %.3f, max %.1f, units above zero %d" % (len(feed), feed.mean(), feed.max(), (feed > 0).sum()))
