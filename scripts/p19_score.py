"""P19: score the fed worlds.  Usage: python3 scripts/p19_score.py OUTDIR
Reads r_{real,shuffled}_SEED.txt (time_axis.py output) and births_{real,shuffled}_SEED.npy,
and the feed (feed.f32). Resonance = correlation, per 10 units, between the world's births
and the real feed's sparks (both counted over the same 10-unit bins)."""
import sys, re, os, numpy as np
o = sys.argv[1]
feed = np.fromfile(o + "/feed.f32", np.float32)
fb = feed[:len(feed) // 10 * 10].reshape(-1, 10).sum(1)
res = {}
for kind in ("real", "shuffled"):
    ts, rc = [], []
    for s in (3, 4, 5, 6):
        t = open("%s/r_%s_%d.txt" % (o, kind, s)).read()
        m = re.search(r"time strength ([\d.]+)", t); ts.append(float(m.group(1)) if m else 0.0)
        b = np.load("%s/births_%s_%d.npy" % (o, kind, s)); n = min(len(b), len(fb))
        rc.append(float(np.corrcoef(b[1:n], fb[1:n])[0, 1]) if b[1:n].std() > 0 else float("nan"))
    res[kind] = (ts, rc)
    print("%-8s  time strength %s   births vs the real feed's timing %s" % (kind, " ".join("%.3f" % x for x in ts), " ".join("%.3f" % x for x in rc)))
ok1 = sum(x >= 0.6 for x in res["real"][0]) >= 3
ok2 = sum(x >= 0.3 for x in res["real"][1]) >= 3 and sum(abs(x) < 0.1 for x in res["shuffled"][1]) >= 3
print("P1 our world forms from the unstable worlds alone, with a line of becoming: %s" % ("PASS" if ok1 else "FAIL"))
print("P2 its births keep the unstable worlds' timing (and the shuffled feed's do not): %s" % ("PASS" if ok2 else "FAIL"))
