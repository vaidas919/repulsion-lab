"""P14: the same map as mset.py, saved row by row so a stopped run can resume.
Uses mset.escape unchanged; rows and columns in the same order as mset.py, so the
finished grid is the one mset.py would give.
Usage: python3 scripts/p14_resume.py A0 A1 B0 B1 SIDE T out.npy
"""
import sys, os
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from mset import escape
A0, A1, B0, B1 = map(float, sys.argv[1:5]); S, T, out = int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
A = np.linspace(A0, A1, S); B = np.linspace(B0, B1, S)
part = out + ".rows.npy"
grid = np.load(part) if os.path.exists(part) else np.full((S, S), np.nan)
with Pool(2) as p:
    for r, b in enumerate(B):
        if np.isfinite(grid[r]).all():
            continue
        grid[r] = p.map(escape, [(a, b, T) for a in A], chunksize=4)
        np.save(part, grid)
np.save(out, grid)
print("%s  bounded %d of %d" % (out, int((grid < 0).sum()), S * S))
