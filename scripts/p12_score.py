"""P12: score material.py results by the pass line in PREDICTIONS.md.
Usage: python3 scripts/p12_score.py OUTDIR
"""
import sys, re, glob, os
rows = {}
for f in glob.glob(os.path.join(sys.argv[1], "r_*.txt")):
    _, n, cfg, seed = os.path.basename(f)[:-4].split("_")
    m = re.search(r"packing change ([\d.]+|nan)\s+density change ([\d.]+|nan)", open(f).read())
    rows[(int(n), cfg, int(seed))] = (float(m.group(1)), float(m.group(2))) if m else (float("nan"), float("nan"))
cells = 0
for n in (128, 256):
    for cfg in ("coupled", "apart"):
        vals = [rows.get((n, cfg, s), (float("nan"),) * 2) for s in (7, 8, 9, 10)]
        ok = sum(1 for p, _ in vals if p == p and p >= 0.95)
        nn = sum(1 for p, _ in vals if p != p)
        cells += ok >= 3
        print("size %3d %-7s packing change %s  density change %s  -> %d of 4 seeds pass (%d no number)  cell %s"
              % (n, cfg, " ".join("%.3f" % p for p, _ in vals), " ".join("%.3f" % d for _, d in vals), ok, nn, "PASS" if ok >= 3 else "fail"))
print("cells passing %d of 4, needed 3: %s" % (cells, "PASS" if cells >= 3 else "FAIL"))
