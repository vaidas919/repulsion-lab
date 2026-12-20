#!/usr/bin/env python3
"""
Run every world in a level file through ./life and report which pass.

Fit test (premise 10, stated in premise terms only):
  1. it stays inside the set: still alive at the end of the run
  2. by its own actions: it grew beyond the seed (peak > 1 node)
A world passes when at least half of its seeds pass.

Usage: python3 scripts/sweep.py levels/level0.kv
Python 3.8+ standard library only.
"""
import itertools
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIFE = os.path.join(ROOT, "life")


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


def run(light, water, temp, temp_null, seed, steps, extra=()):
    out = subprocess.run(
        [LIFE, "-Q", "-s", str(seed), "-n", str(int(steps)),
         "-L", str(light), "-W", str(water), "-T", str(temp), "-N", str(temp_null)] + list(extra),
        capture_output=True, text=True, check=True).stdout
    m = dict(re.findall(r"(\w+)=(-?\d+)", out))
    return int(m["alive"]) == 1 and int(m["peak"]) > 1, int(m["alive"]), int(m["peak"])


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/sweep.py levels/level0.kv")
    if not os.path.exists(LIFE):
        sys.exit("build first: make life")
    lv = read_level(sys.argv[1])
    seeds, steps, tn = int(lv["seeds"]), lv["steps"], lv["temp_null"]
    guess = tuple(lv.get("guess", []))
    worlds = list(itertools.product(lv["light"], lv["water"], lv["temperature"]))
    extra = []
    if "photoperiod" in lv:          # indoor: lamps on a fixed day length
        extra += ["-P", str(lv["photoperiod"])]
    if "water_every" in lv:          # indoor: watering on a schedule
        extra += ["-E", str(lv["water_every"])]

    jobs = [(w, s) for w in worlds for s in range(1, seeds + 1)]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        results = list(ex.map(lambda j: run(*j[0], tn, j[1], steps, extra), jobs))

    print("%-6s %-6s %-6s  %-8s %-8s %-6s" % ("light", "water", "temp", "alive", "grew", "pass"))
    passed = 0
    for i, w in enumerate(worlds):
        r = results[i * seeds:(i + 1) * seeds]
        alive = sum(a for _, a, _ in r)
        grew = sum(1 for ok, _, _ in r if ok)
        ok = grew * 2 >= seeds
        passed += ok
        mark = "  <- guessed null" if w == guess else ""
        print("%-6g %-6g %-6g  %d/%-6d %d/%-6d %-6s%s" % (
            w[0], w[1], w[2], alive, seeds, grew, seeds, "yes" if ok else "no", mark))
    print("\n%d of %d worlds pass (%d seeds each, %d steps)" % (passed, len(worlds), seeds, steps))


if __name__ == "__main__":
    main()
