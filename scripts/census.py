"""A census of hieroglyphs in one universe over time.

Hieroglyphs are the shapes a world's material settles into. They are never placed: they are found in the recorded material. A shape is a
group of touching active pieces; the same shape turned around counts once.
Each shape is followed from frame to frame by the pieces it shares, so we see
when it appears, how long it lasts, and when it is gone.

Record:  ./kaleido -s 1 -t 3000 -v 0.07 -z 0.02 -g 0.5 -e 50 -f universe.bin
Census:  python3 scripts/census.py universe.bin
"""
import itertools
import sys
from collections import Counter

import numpy as np

N = 41


def canonical(cells):
    best = None
    for sx, sy, swap in itertools.product((1, -1), (1, -1), (False, True)):
        pts = [((y if swap else x) * sx, (x if swap else y) * sy) for x, y in cells]
        mx, my = min(p[0] for p in pts), min(p[1] for p in pts)
        key = tuple(sorted((x - mx, y - my) for x, y in pts))
        if best is None or key < best:
            best = key
    return best


def groups(active):
    """touching active pieces form one shape"""
    seen, out = set(), []
    for c in active:
        if c in seen:
            continue
        stack, g = [c], set()
        while stack:
            x, y = stack.pop()
            if (x, y) in seen or (x, y) not in active:
                continue
            seen.add((x, y)); g.add((x, y))
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        out.append(frozenset(g))
    return out


def draw(shape):
    w = max(x for x, _ in shape) + 1
    h = max(y for _, y in shape) + 1
    s = set(shape)
    return ["".join("■ " if (x, y) in s else "  " for x in range(w)) for y in range(h)]


def main(path):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    ts = d[:, 0]
    live = {}                       # id -> (cells, kind, born)
    lifetimes = []                  # (kind, born, died)
    next_id = 0
    timeline = []
    for t, row in zip(ts, d[:, 1:]):
        v = row.reshape(N, N)
        active = {(int(x), int(y)) for y, x in zip(*np.nonzero(v >= 0))}
        now = groups(active)
        new_live = {}
        for g in now:
            match = next((i for i, (cells, _, _) in live.items() if cells & g and i not in new_live), None)
            kind = canonical(g)
            if match is not None and live[match][1] == kind:
                new_live[match] = (g, kind, live[match][2])
            else:
                new_live[next_id] = (g, kind, t)
                next_id += 1
        for i, (cells, kind, born) in live.items():
            if i not in new_live:
                lifetimes.append((kind, born, t))
        live = new_live
        timeline.append((t, len(now), len(active), int((v == -2).sum())))
    for i, (cells, kind, born) in live.items():
        lifetimes.append((kind, born, None))

    print("universe over time (time, hieroglyphs alive, active pieces, inert pieces):")
    step = max(1, len(timeline) // 12)
    for t, n, a, inert in timeline[::step]:
        print("  t %6.0f   hieroglyphs %3d   active %4d   inert %4d" % (t, n, a, inert))

    kinds = Counter(k for k, _, _ in lifetimes)
    print("\n%d hieroglyphs appeared in all, of %d different kinds" % (len(lifetimes), len(kinds)))
    still = sum(1 for _, _, died in lifetimes if died is None)
    print("%d still alive at the end\n" % still)
    end = ts[-1]
    for kind, n in kinds.most_common(6):
        lives = [((died if died is not None else end) - born) for k, born, died in lifetimes if k == kind]
        alive = sum(1 for k, _, died in lifetimes if k == kind and died is None)
        print("  %d pieces: appeared %d times, %d alive at the end, typical life %.0f time units"
              % (len(kind), n, alive, float(np.median(lives))))
        for line in draw(kind):
            print("      " + line)
        print()


if __name__ == "__main__":
    main(sys.argv[1])
