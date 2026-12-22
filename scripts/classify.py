"""Classify a recorded world by the course of its active material (PREDICTIONS.md, P1).

After t 100, count the active pieces at each recorded moment:
  never takes hold  never reaches 500
  holds             reaches 500 and never falls below 50 again
  forms again       reaches 500, falls below 50, and reaches 500 again
  burns out once    reaches 500, falls below 50, and never reaches 500 again
Also reports how many times the world reached 500 (its formings).

Use:  python3 scripts/classify.py N world.bin [world.bin ...]
"""
import sys
import numpy as np

HIGH, LOW, START = 500, 50, 100

def classify(path, N):
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    t = np.array(d[:, 0])
    act = np.array([(np.asarray(row[1:]) >= 0).sum() for row in d])
    act = act[t > START]
    formings, up = 0, False
    fell = False
    for a in act:
        if not up and a >= HIGH:
            formings += 1; up = True
        elif up and a < LOW:
            up = False; fell = True
    if formings == 0:
        return "never takes hold", 0
    if formings >= 2:
        return "forms again", formings
    return ("burns out once" if fell else "holds"), formings

if __name__ == "__main__":
    N = int(sys.argv[1])
    for p in sys.argv[2:]:
        c, f = classify(p, N)
        print("%s\t%s\t%d" % (p, c, f))
