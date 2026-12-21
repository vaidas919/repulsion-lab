"""Does any world's material take the form of the Mandelbrot set's known shapes?

The Mandelbrot set is drawn the usual way, and its silhouette (main cardioid
with its bulbs) is laid over the largest piece of material in a recorded world.
The silhouette is scaled to the same area, turned at 36 angles and shifted to
fit best. The fit is the overlap: shared places over places in either (1 = the
same form). A plain disc of the same area is fitted too, as the control: any
round lump fits a disc, so the Mandelbrot form only counts where it fits better.

The roughness of the material's border is also measured (box counting), with the
Mandelbrot silhouette and a disc at the same size read the same way.

Nothing in the model changes; this only reads what a world recorded.

Use:  python3 scripts/mandel.py world.bin [N] [what]
      what: active (default) or material (active and inert together)
"""
import sys
import numpy as np
import cv2
from scipy import ndimage

def mandelbrot(res=600, it=200):
    x = np.linspace(-2.1, 0.7, res); y = np.linspace(-1.4, 1.4, res)
    c = x[None, :] + 1j * y[:, None]
    z = np.zeros_like(c); m = np.ones(c.shape, bool)
    for _ in range(it):
        z[m] = z[m] * z[m] + c[m]
        m &= np.abs(z) <= 2
    return m

def fit(blob, shape_hi, angles=36):
    """best overlap of a high-resolution form laid over the blob at equal area"""
    A = blob.sum()
    cy, cx = ndimage.center_of_mass(blob)
    h, w = blob.shape
    best = 0.0
    s0 = np.sqrt(A / shape_hi.sum())
    for k in range(angles):
        ang = 360.0 * k / angles
        sh = cv2.resize(shape_hi.astype(np.uint8) * 255, None, fx=s0, fy=s0, interpolation=cv2.INTER_AREA)
        M = cv2.getRotationMatrix2D((sh.shape[1] / 2, sh.shape[0] / 2), ang, 1.0)
        big = max(sh.shape) * 2
        M[0, 2] += big / 2 - sh.shape[1] / 2; M[1, 2] += big / 2 - sh.shape[0] / 2
        r = cv2.warpAffine(sh, M, (big, big)) > 127
        if r.sum() == 0:
            continue
        ry, rx = ndimage.center_of_mass(r)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                oy, ox = int(round(cy - ry)) + dy, int(round(cx - rx)) + dx
                canvas = np.zeros_like(blob)
                y0, x0 = max(oy, 0), max(ox, 0)
                y1, x1 = min(oy + big, h), min(ox + big, w)
                if y1 <= y0 or x1 <= x0:
                    continue
                canvas[y0:y1, x0:x1] = r[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
                inter = (canvas & blob).sum(); uni = (canvas | blob).sum()
                best = max(best, inter / uni)
    return best

def roughness(mask):
    """box-counting dimension of the border: 1 for a smooth curve, towards 2 for the roughest"""
    edge = mask & ~ndimage.binary_erosion(mask)
    sizes, counts = [], []
    for s in (1, 2, 4, 8):
        h, w = edge.shape[0] // s * s, edge.shape[1] // s * s
        b = edge[:h, :w].reshape(h // s, s, w // s, s).any(axis=(1, 3)).sum()
        if b > 0:
            sizes.append(s); counts.append(b)
    return -np.polyfit(np.log(sizes), np.log(counts), 1)[0]

def disc_hi(res=600):
    y, x = np.mgrid[:res, :res]
    return (x - res / 2) ** 2 + (y - res / 2) ** 2 <= (res / 2.2) ** 2

def same_size(shape_hi, area, n):
    s = np.sqrt(area / shape_hi.sum())
    r = cv2.resize(shape_hi.astype(np.uint8) * 255, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) > 127
    out = np.zeros((n, n), bool)
    h, w = min(r.shape[0], n), min(r.shape[1], n)
    out[:h, :w] = r[:h, :w]
    return out

if __name__ == "__main__":
    path = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 41
    what = sys.argv[3] if len(sys.argv) > 3 else "active"
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    M, D = mandelbrot(), disc_hi()
    rows = []
    step = max(1, len(d) // 60)
    for row in d[::step]:
        v = row[1:].reshape(N, N)
        mask = (v >= 0) if what == "active" else (v != -1)
        lab, n = ndimage.label(mask)
        if n == 0:
            continue
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        blob = lab == (1 + int(np.argmax(sizes)))
        if blob.sum() < 150 or blob.sum() > 0.6 * N * N:
            continue
        rows.append((row[0], blob.sum(), fit(blob, M), fit(blob, D), roughness(blob)))
    if not rows:
        print("no moment with a piece of material between 150 places and 60% of the world"); sys.exit()
    print("   time  size  Mandelbrot fit  disc fit  border roughness")
    for t, a, fm, fd, r in rows[:: max(1, len(rows) // 12)]:
        print("  %5.0f %5d     %.2f          %.2f      %.2f" % (t, a, fm, fd, r))
    rows = np.array(rows)
    better = (rows[:, 2] > rows[:, 3]).mean()
    print("\nMandelbrot fits better than a disc in %d%% of %d moments; best Mandelbrot fit %.2f"
          % (round(100 * better), len(rows), rows[:, 2].max()))
    a = int(np.median(rows[:, 1]))
    print("border roughness: world %.2f, Mandelbrot at the same size %.2f, disc %.2f"
          % (np.median(rows[:, 4]), roughness(same_size(M, a, N)), roughness(same_size(D, a, N))))
