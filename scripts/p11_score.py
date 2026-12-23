"""P11: score the results of p11_world.sh, by the pass lines written in PREDICTIONS.md.
Usage: python3 scripts/p11_score.py OUTDIR
"""
import sys, re, glob, os

def num(pat, s):
    m = re.search(pat, s)
    return float(m.group(1)) if m else None

rows = {}
for f in glob.glob(os.path.join(sys.argv[1], "r_*.txt")):
    _, n, cfg, seed = os.path.basename(f)[:-4].split("_")
    t = open(f).read()
    rows[(int(n), cfg, int(seed))] = dict(
        same=num(r"joining same ([\d.]+)", t), diff=num(r"/ different ([\d.]+)", t),
        al=num(r"aligned (\d+)", t), un=num(r"unaligned (\d+)", t),
        ch=num(r"chances (\d+)", t), cr=num(r"crossed (\d+)", t))

def join_ok(r):            # P1: same at least 1.5 x different; different 0 with same above 0 passes
    if r["same"] is None or r["diff"] is None: return None
    return r["same"] > 0 and r["same"] >= 1.5 * r["diff"]
def lock_ok(r):            # P2: at least 0.90 of readable pairs aligned
    if r["al"] is None or r["un"] is None or r["al"] + r["un"] == 0: return None
    return r["al"] / (r["al"] + r["un"]) >= 0.90
def coin_ok(r):            # P3: apart crossing rate 0.5 to 5 per 10,000 chances
    if not r["ch"]: return None
    return 0.5e-4 <= r["cr"] / r["ch"] <= 5e-4

def cell(test, n, cfg):
    res = [test(rows[(n, cfg, s)]) for s in (7, 8, 9, 10) if (n, cfg, s) in rows]
    return sum(1 for x in res if x), len(res), sum(1 for x in res if x is None)

sizes = (64, 128, 256)
print("seed-level numbers")
for k in sorted(rows):
    r = rows[k]
    extra = ("aligned share %.3f" % (r["al"] / (r["al"] + r["un"]))) if r["al"] is not None and (r["al"] + r["un"]) else \
            ("crossing rate per 10,000 %.2f (%d / %d)" % (1e4 * r["cr"] / r["ch"], r["cr"], r["ch"])) if r["ch"] else ""
    print("  %3d %-7s seed %2d  joining same %s / different %s  %s" % (k[0], k[1], k[2], r["same"], r["diff"], extra))
verdict = {}
for name, test, cfgs, need in (("P1 same-frequency joining", join_ok, ("coupled", "nested", "apart"), 8),
                               ("P2 partners lock into step", lock_ok, ("coupled", "nested"), 5),
                               ("P3 coincidence between apart worlds", coin_ok, ("apart",), 3)):
    passed = 0; total = 0
    print(name)
    for n in sizes:
        for cfg in cfgs:
            p, t, nn = cell(test, n, cfg); ok = p >= 3; passed += ok; total += 1
            print("  size %3d %-7s  %d of %d seeds pass (%d no number)  cell %s" % (n, cfg, p, t, nn, "PASS" if ok else "fail"))
    print("  cells passing %d of %d, needed %d: %s" % (passed, total, need, "PASS" if passed >= need else "FAIL"))
