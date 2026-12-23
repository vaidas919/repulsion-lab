"""P17: score lineage.py results by the pass lines in PREDICTIONS.md.  Usage: python3 scripts/p17_score.py OUTDIR"""
import sys, re, glob, os, numpy as np
rows = {}
for f in glob.glob(os.path.join(sys.argv[1], "r_*.txt")):
    _, n, s = os.path.basename(f)[:-4].split("_"); t = open(f).read()
    g = lambda p: float(re.search(p, t).group(1))
    rows[(int(n), int(s))] = dict(conc=g(r"concentration \(top 10% of lineages\) ([\d.]+|nan)"), sj=g(r"split/join ([\d.]+|nan)"), gini=g(r"gini ([\d.]+|nan)"))
ok1 = ok2 = True; med = {}
for n in (64, 128):
    r = [rows[(n, s)] for s in (7, 8, 9, 10) if (n, s) in rows]
    p1 = sum(x["conc"] >= 0.5 for x in r); p2 = sum(x["sj"] >= 1.2 for x in r)
    med[n] = float(np.median([x["gini"] for x in r]))
    print("size %3d  concentration %s -> %d of 4  split/join %s -> %d of 4  gini %s (median %.3f)" % (
        n, " ".join("%.3f" % x["conc"] for x in r), p1, " ".join("%.3f" % x["sj"] for x in r), p2, " ".join("%.3f" % x["gini"] for x in r), med[n]))
    ok1 &= p1 >= 3; ok2 &= p2 >= 3
d = abs(med[64] - med[128])
print("P1 few founders hold most shapes: %s" % ("PASS" if ok1 else "FAIL"))
print("P2 splits outnumber joins: %s" % ("PASS" if ok2 else "FAIL"))
print("P3 same form at both sizes: gini medians differ by %.3f (at most 0.10): %s" % (d, "PASS" if d <= 0.10 else "FAIL"))
