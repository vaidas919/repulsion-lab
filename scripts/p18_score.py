"""P18: score time_axis.py results by the pass lines in PREDICTIONS.md.  Usage: python3 scripts/p18_score.py OUTDIR"""
import sys, re, glob, os, numpy as np
G = ["0", "0.1", "0.25", "0.5", "0.75", "1", "1.5"]
rows = {}
for f in glob.glob(os.path.join(sys.argv[1], "r_*.txt")):
    _, g, s = os.path.basename(f)[:-4].split("_"); t = open(f).read()
    m = re.search(r"time strength ([\d.]+)  space strength ([\d.]+)  control time strength ([\d.]+)", t)
    rows[(g, int(s))] = tuple(map(float, m.groups())) if m else None
med = {}; spmax = {}
for g in G:
    r = [rows.get((g, s)) for s in (3, 4, 5, 6)]
    ts = [x[0] if x else 0.0 for x in r]; med[g] = float(np.median(ts))
    sp = [x[1] for x in r if x]; spmax[g] = float(np.median(sp)) if sp else float("nan")
    print("fluctuation %-4s  time strength %s  median %.3f  | space median %s  | control %s" % (
        g, " ".join("-" if x is None else "%.3f" % x[0] for x in r), med[g],
        "-" if not sp else "%.3f" % spmax[g], " ".join("-" if x is None else "%.3f" % x[2] for x in r)))
peak = max(G, key=lambda g: med[g])
ok1 = peak not in ("0", "1.5") and med[peak] >= 0.6 and med["0"] < 0.4 and med["0.1"] < 0.4 and med["1.5"] < 0.4
ok2 = all(spmax[g] <= 0.2 for g in G if spmax[g] == spmax[g])
print("peak at fluctuation %s, median %.3f" % (peak, med[peak]))
print("P1 a window of fluctuation for time: %s" % ("PASS" if ok1 else "FAIL"))
print("P2 space does not shape the layout: %s" % ("PASS" if ok2 else "FAIL"))
