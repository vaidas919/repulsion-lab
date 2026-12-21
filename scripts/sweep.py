#!/usr/bin/env python3
"""
Run every world in a level file through ./life and report which pass.

Fit test (premise 10, stated in premise terms only):
  from a seed:
    1. it stays inside the set: still alive at the end of the run
    2. by its own actions: it grew beyond the seed (peak > 1 node)
  from a thriving plant (level has start => [height, depth, width]):
    1. still alive at the end of the run
    2. stable: final size within the level's band of the start size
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
BAND = (0.5, 1.5)   # stable = final size between these multiples of the start size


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


def run(world, temp_null, seed, steps, extra=()):
    light, water, temp = world[:3]
    args = ["-L", str(light), "-W", str(water), "-T", str(temp), "-N", str(temp_null)]
    if len(world) > 3:               # fourth coarse parameter: air humidity
        args += ["-A", str(world[3])]
    out = subprocess.run(
        [LIFE, "-Q", "-s", str(seed), "-n", str(int(steps))] + args + list(extra),
        capture_output=True, text=True, check=True).stdout
    m = {k: int(v) for k, v in re.findall(r"(\w+)=(-?\d+)", out)}
    if m["start"] > 1:               # started as a plant: must stay alive and stable
        lo, hi = BAND
        ok = m["alive"] == 1 and lo * m["start"] <= m["nodes"] <= hi * m["start"]
    else:                            # started as a seed: must stay alive and grow
        ok = m["alive"] == 1 and m["peak"] > 1
    return ok, m["alive"], m["nodes"]


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/sweep.py levels/level0.kv")
    if not os.path.exists(LIFE):
        sys.exit("build first: make life")
    lv = read_level(sys.argv[1])
    seeds, steps, tn = int(lv["seeds"]), lv["steps"], lv["temp_null"]
    guess = tuple(lv.get("guess", []))
    axes = [lv["light"], lv["water"], lv["temperature"]]
    if "air" in lv:
        axes.append(lv["air"])
    worlds = list(itertools.product(*axes))
    extra = []
    if "photoperiod" in lv:          # indoor: lamps on a fixed day length
        extra += ["-P", str(lv["photoperiod"])]
    if "water_every" in lv:          # indoor: watering on a schedule
        extra += ["-E", str(lv["water_every"])]
    if lv.get("coarse"):             # conditions hold steady: soil humidity is not drained
        extra += ["-C"]
    if "air_null" in lv:
        extra += ["-B", str(lv["air_null"])]
    if "start" in lv:                # begin from a thriving plant, not a seed
        extra += ["-S", ",".join(str(int(v)) for v in lv["start"])]
    global BAND
    if "stable" in lv:
        BAND = tuple(lv["stable"])

    jobs = [(w, s) for w in worlds for s in range(1, seeds + 1)]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        results = list(ex.map(lambda j: run(j[0], tn, j[1], steps, extra), jobs))

    col = "stable" if "start" in lv else "grew"
    hdr = ("light", "soil", "temp") + (("air",) if "air" in lv else ())
    print(" ".join("%-6s" % h for h in hdr) + "  %-8s %-8s %-6s" % ("alive", col, "pass"))
    passed = 0
    for i, w in enumerate(worlds):
        r = results[i * seeds:(i + 1) * seeds]
        alive = sum(a for _, a, _ in r)
        grew = sum(1 for ok, _, _ in r if ok)
        ok = grew * 2 >= seeds
        passed += ok
        mark = "  <- guessed null" if w == guess else ""
        print(" ".join("%-6g" % v for v in w) + "  %d/%-6d %d/%-6d %-6s%s" % (
            alive, seeds, grew, seeds, "yes" if ok else "no", mark))
    print("\n%d of %d worlds pass (%d seeds each, %d steps)" % (passed, len(worlds), seeds, steps))


if __name__ == "__main__":
    main()
