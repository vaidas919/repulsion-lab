"""P14: the map of settings - which worlds stay bounded and which collapse.

Like the Mandelbrot set, each point of the map is a setting; the rule (the frozen
fundamentals, in the kaleidoscope world) is run from the same start, and the point is IN
the set if the world stays bounded, OUTSIDE if it collapses. Here:
  setting  = (void relief of layer A, void relief of layer B), all else fixed
  collapse = the first recorded moment at which no place in either layer is alive
  escape   = that moment; IN the set (bounded) = no collapse before the end
Worlds: 64 wide, seed 3, two layers coupled under one whole, recorded every 10 units:
  k64 -s 3 -t T -v A -z 0 -g 0.5 -w -D 1000 -2 B -k 2 -e 100 -f world.bin

Usage: python3 scripts/mset.py A0 A1 B0 B1 SIDE T out.npy
  maps a SIDE x SIDE grid: A from A0 to A1 (columns), B from B0 to B1 (rows).
  out.npy holds the escape moment per point; -1 means bounded (in the set).
"""
import sys, os, subprocess, tempfile
import numpy as np
from multiprocessing import Pool

N = 64

def escape(args):
    a, b, T = args
    fd, path = tempfile.mkstemp(suffix=".bin", dir="/tmp"); os.close(fd)
    try:
        subprocess.run(["/tmp/k64", "-s", "3", "-t", str(T), "-v", "%.6f" % a, "-z", "0", "-g", "0.5", "-w",
                        "-D", "1000", "-2", "%.6f" % b, "-k", "2", "-e", "100", "-f", path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        d = np.fromfile(path, np.float32).reshape(-1, N * N + 1)
        alive = (d[:, 1:] >= 0).any(1)
        dead = np.nonzero(~alive)[0]
        return float(d[dead[0], 0]) if len(dead) else -1.0
    finally:
        os.remove(path)

def main():
    A0, A1, B0, B1 = map(float, sys.argv[1:5]); S, T, out = int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    A = np.linspace(A0, A1, S); B = np.linspace(B0, B1, S)
    jobs = [(a, b, T) for b in B for a in A]
    with Pool(2) as p:
        res = p.map(escape, jobs, chunksize=4)
    grid = np.array(res).reshape(S, S)
    np.save(out, grid)
    print("%s  bounded %d of %d" % (out, int((grid < 0).sum()), S * S))

if __name__ == "__main__":
    main()
