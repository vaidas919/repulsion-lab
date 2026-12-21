"""Flux: each stable hieroglyph's own frequency, and what sets it.

For every hieroglyph that holds for at least 60 units (as in metronomes.py):
  need       how far its pressure sits above null on average (base pressure 0.05)
  frequency  waves per unit time: a wave is a rise away from null and a fall back,
             counted at each turn from rising to falling
  work       the pressure each wave returns on its way down, on average
  attack     how long a wave takes to rise, from its low to its peak
  decay      how long it takes to fall back, from its peak to the next low

Hieroglyphs are sorted into four equal bands by need, and the bands compared.
If frequency follows need, a shape's beat is set by how much it needs null.

Use:  python3 scripts/flux.py world.bin N
"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metronomes import beats

BASE = 0.05

def describe(beat):
    d = np.diff(beat)
    peaks = int(np.sum((d[:-1] > 0) & (d[1:] <= 0)))
    falls = float(np.sum(np.maximum(-d, 0)))
    up = d > 0                                     # runs of rising and falling steps, one unit each
    runs, cur, n = [], up[0], 0
    for u in up:
        if u == cur: n += 1
        else: runs.append((cur, n)); cur, n = u, 1
    runs.append((cur, n))
    attack = np.mean([n for u, n in runs if u]) if any(u for u, _ in runs) else 0
    decay = np.mean([n for u, n in runs if not u]) if any(not u for u, _ in runs) else 0
    return float(np.mean(beat - BASE)), peaks / len(beat), falls / max(peaks, 1), attack, decay

if __name__ == "__main__":
    path, N = sys.argv[1], int(sys.argv[2])
    rows = np.array([describe(h["beat"]) for h in beats(path, N)])
    print("%d stable hieroglyphs" % len(rows))
    order = np.argsort(rows[:, 0]); bands = np.array_split(order, 4)
    print("  %-24s %10s %12s %12s %8s %8s" % ("band by need", "need", "frequency", "work/wave", "attack", "decay"))
    for k, b in enumerate(bands):
        r = rows[b]
        print("  %-24s %10.4f %12.3f %12.5f %8.2f %8.2f" % (("lowest need", "low", "high", "highest need")[k],
              np.median(r[:, 0]), np.median(r[:, 1]), np.median(r[:, 2]), np.median(r[:, 3]), np.median(r[:, 4])))
    rho = np.corrcoef(np.argsort(np.argsort(rows[:, 0])), np.argsort(np.argsort(rows[:, 1])))[0, 1]
    print("rank correlation of need and frequency: %+.2f" % rho)
    rho2 = np.corrcoef(np.argsort(np.argsort(rows[:, 0])), np.argsort(np.argsort(rows[:, 2])))[0, 1]
    print("rank correlation of need and work per wave: %+.2f" % rho2)
    for c, name in ((3, "attack"), (4, "decay")):
        r = np.corrcoef(np.argsort(np.argsort(rows[:, 0])), np.argsort(np.argsort(rows[:, c])))[0, 1]
        print("rank correlation of need and %s: %+.2f" % (name, r))
