"""P13: score mirror.py results by the pass line in PREDICTIONS.md.
Usage: python3 scripts/p13_score.py OUTDIR
"""
import sys, re, glob, os
pat = re.compile(r"shapes: rising (\d+) runs constancy ([\d.]+|nan) rate ([\d.]+|nan)\s+falling (\d+) runs constancy ([\d.]+|nan) rate ([\d.]+|nan)")
rows = {}
for f in glob.glob(os.path.join(sys.argv[1], "r_*.txt")):
    _, n, cfg, seed = os.path.basename(f)[:-4].split("_")
    m = pat.search(open(f).read())
    rows[(int(n), cfg, int(seed))] = tuple(float(x) for x in m.groups()) if m else None
def ok(r):
    if r is None or r[0] < 30 or r[3] < 30: return None
    return 0.85 <= r[1] <= 1.15 and 0.85 <= r[4] <= 1.15
cells = 0
for n in (128, 256):
    for cfg in ("coupled", "apart"):
        res = [(s, rows.get((n, cfg, s))) for s in (7, 8, 9, 10)]
        p = sum(1 for _, r in res if ok(r)); nn = sum(1 for _, r in res if ok(r) is None)
        cells += p >= 3
        print("size %3d %-7s" % (n, cfg))
        for s, r in res:
            print("   seed %2d  " % s + ("rising %d runs constancy %.3f rate %.4f | falling %d runs constancy %.3f rate %.4f  %s"
                  % (r + ({True: "pass", False: "fail", None: "no number"}[ok(r)],)) if r else "no result"))
        print("   %d of 4 seeds pass (%d no number)  cell %s" % (p, nn, "PASS" if p >= 3 else "fail"))
print("cells passing %d of 4, needed 3: %s" % (cells, "PASS" if cells >= 3 else "FAIL"))
