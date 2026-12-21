#!/usr/bin/env python3
"""
Map how far each set of conditions pushes a thriving plant from null.

A thriving plant is null. ./null runs it under steady conditions and reports
each unit's mean pressure as a multiple of null (1.0 = stays at null).

Prints:
  1. one condition at a time: the others held at the guess
  2. every world in the level, closest to null first
Deterministic: no seeds needed.

Usage: python3 scripts/nullmap.py levels/thale-cress/null0.kv
Python 3.8+ standard library only.
"""
import itertools
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NULL = os.path.join(ROOT, "null")
CONDS = ["soil", "air", "temp", "light"]


def read_level(path):
    level = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if "=>" not in line:
                continue
            key, val = (p.strip() for p in line.split("=>", 1))
            if val.startswith("["):
                level[key] = [float(v) for v in val.strip("[]").split(",") if v.strip()]
            else:
                level[key] = float(val)
    return level


def run(world, fixed):
    args = ["%s=%g" % (c, v) for c, v in zip(CONDS, world)] + fixed
    out = subprocess.run([NULL] + args, capture_output=True, text=True, check=True).stdout
    m = dict(re.findall(r"(\w+)=(\S+)", out))
    return {k: float(v) for k, v in m.items()}


def fmt(x):
    return "dead" if x == float("inf") else "%.2f" % x


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/nullmap.py levels/<organism>/null0.kv")
    if not os.path.exists(NULL):
        sys.exit("build first: make null")
    lv = read_level(sys.argv[1])
    fixed = ["%s=%g" % (k, v) for k, v in lv.items()
             if not isinstance(v, list) and (k.endswith("_null") or k.endswith("_w")
                                             or k in ("photoperiod", "warm", "days"))]
    guess = [lv[c + "_null"] for c in CONDS]

    print("One condition at a time, the others at the guess (1.00 = stays at null):\n")
    for i, c in enumerate(CONDS):
        cells = []
        for v in lv[c]:
            w = list(guess); w[i] = v
            r = run(w, fixed)
            cells.append("%g: %s" % (v, fmt(r[c])))
        print("  %-6s %s" % (c, "   ".join(cells)))

    worlds = list(itertools.product(*(lv[c] for c in CONDS)))
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        results = list(ex.map(lambda w: run(w, fixed), worlds))
    ranked = sorted(zip(worlds, results), key=lambda p: p[1]["distance"])
    dead = sum(1 for _, r in ranked if r["distance"] == float("inf"))
    near = sum(1 for _, r in ranked if r["distance"] < 1.5)

    print("\nAll %d worlds: %d stay near null (distance < 1.5), %d die.\n" % (len(worlds), near, dead))
    print("  %-6s %-6s %-6s %-6s  %-8s" % ("soil", "air", "temp", "light", "distance"))
    show = ranked[:5] + ([None] if len(ranked) > 10 else []) + ranked[-5:]
    for p in show:
        if p is None:
            print("  ...")
            continue
        w, r = p
        print("  %-6g %-6g %-6g %-6g  %s" % (*w, fmt(r["distance"])))


if __name__ == "__main__":
    main()
