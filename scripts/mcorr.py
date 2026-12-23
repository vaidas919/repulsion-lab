"""P15: do correlated worlds make a shape of their own, and does it echo the set?

Runs a grid of worlds as in mset.py (64 wide, seed 3, two coupled layers under one whole;
the setting is the void relief of layer A and of layer B), recorded every 10 units, and
keeps each world's BEAT: the share of all its places that are alive, at each record.
Saved row by row, so a stopped run resumes.

Usage: python3 scripts/mcorr.py A0 A1 B0 B1 SIDE T out.npz
  out.npz holds: beat (SIDE x SIDE x records), escape (SIDE x SIDE; -1 bounded), A, B
"""
import sys, os, subprocess, tempfile
import numpy as np
from multiprocessing import Pool

N = 64

def run(args):
    a, b, T = args
    fd, path = tempfile.mkstemp(suffix=".bin", dir="/tmp"); os.close(fd)
    try:
        subprocess.run(["/tmp/k64", "-s", "3", "-t", str(T), "-v", "%.6f" % a, "-z", "0", "-g", "0.5", "-w",
                        "-D", "1000", "-2", "%.6f" % b, "-k", "2", "-e", "100", "-f", path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        d = np.fromfile(path, np.float32).reshape(-1, N * N + 1)
        alive = (d[:, 1:] >= 0).mean(1)
        dead = np.nonzero(alive == 0)[0]
        esc = float(d[dead[0], 0]) if len(dead) else -1.0
        beat = np.zeros(T // 10); beat[:len(alive)] = alive[:T // 10]
        return beat, esc
    finally:
        os.remove(path)

def main():
    A0, A1, B0, B1 = map(float, sys.argv[1:5]); S, T, out = int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    A = np.linspace(A0, A1, S); B = np.linspace(B0, B1, S)
    part = out + ".rows.npz"
    if os.path.exists(part):
        z = np.load(part); beat, esc, done = z["beat"], z["escape"], list(z["done"])
    else:
        beat = np.zeros((S, S, T // 10)); esc = np.zeros((S, S)); done = [False] * S
    with Pool(2) as p:
        for r, b in enumerate(B):
            if done[r]:
                continue
            res = p.map(run, [(a, b, T) for a in A], chunksize=4)
            beat[r] = [x[0] for x in res]; esc[r] = [x[1] for x in res]; done[r] = True
            np.savez(part, beat=beat, escape=esc, done=np.array(done))
    np.savez(out, beat=beat, escape=esc, A=A, B=B)
    print("%s  bounded %d of %d" % (out, int((esc < 0).sum()), S * S))

if __name__ == "__main__":
    main()
