"""Several worlds side by side, flat, each hieroglyph coloured by its translation.

Each world is seen from above, one square per place. Every hieroglyph of up to
12 pieces is coloured by the group of its closest match in our table of
hieroglyphs (media/hieroglyphs.csv). Larger masses, inert material and void get
their own colours. Nothing in the worlds changes; this only shows how we read them.

Test:   python3 scripts/render_translated.py test N dictionary.csv frame name=world.bin ...
Video:  python3 scripts/render_translated.py full N dictionary.csv out.mp4 name=world.bin ...
"""
import sys, os, subprocess
import numpy as np
import cv2
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import canonical
from translate_worlds import load_dictionary, matcher

W, H = 1920, 1080
BG = (23, 19, 14)                                   # BGR
COL = {1: (51, 179, 242), 2: (168, 184, 41), 3: (225, 225, 230), 4: (200, 110, 170), 5: (200, 110, 170)}
MASS, INERT, VOID = (150, 120, 95), (66, 62, 60), (34, 28, 22)
LEGEND = [(1, "compact, short-lived"), (2, "open, the ones that hold"), (3, "single piece"),
          (4, "rare long or crossed"), (None, "mass of more than 12"), (0, "inert material")]
STEP = 2                                            # recorded moments per video frame

def colours(v, N, cache, best):
    img = np.empty((N, N, 3), np.uint8); img[:] = VOID
    img[v == -2] = INERT
    act = v >= 0
    lab, n = ndimage.label(act)
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        m = lab[sl] == k
        size = int(m.sum())
        if size > 12:
            img[sl][m] = MASS; continue
        ys, xs = np.nonzero(m)
        kind = canonical(list(zip(xs.tolist(), ys.tolist())))
        if kind not in cache:
            cache[kind] = best(kind)[0]["group"]
        img[sl][m] = COL.get(cache[kind], MASS)
    return img

def put(img, text, xy, size, col=(235, 240, 242), bold=1):
    cv2.putText(img, text, xy, cv2.FONT_HERSHEY_SIMPLEX, size, col, bold, cv2.LINE_AA)

def frame(worlds, i, N, cache, best):
    img = np.empty((H, W, 3), np.uint8); img[:] = BG
    put(img, "Four worlds, each hieroglyph coloured by its closest match in ours", (40, 60), 1.15, bold=2)
    cell = 3; side = N * cell
    pos = [(40, 110), (40 + side + 40, 110), (40, 110 + side + 70), (40 + side + 40, 110 + side + 70)]
    t = 0
    for (name, d), (x, y) in zip(worlds, pos):
        j = min(i * STEP, len(d) - 1); t = d[j, 0]
        v = d[j, 1:].reshape(N, N)
        img[y:y + side, x:x + side] = cv2.resize(colours(v, N, cache, best), (side, side), interpolation=cv2.INTER_NEAREST)
        put(img, name, (x, y + side + 32), 0.8)
    lx = 40 + 2 * (side + 40) + 20
    put(img, "t %4.0f" % t, (lx, 160), 1.0, bold=2)
    put(img, "colour = group of the closest", (lx, 220), 0.7, (170, 175, 178))
    put(img, "hieroglyph in our table", (lx, 250), 0.7, (170, 175, 178))
    for k, (g, label) in enumerate(LEGEND):
        c = COL[g] if g in COL else (MASS if g is None else INERT)
        yy = 300 + k * 44
        cv2.rectangle(img, (lx, yy - 20), (lx + 26, yy + 6), c, -1)
        put(img, label, (lx + 40, yy), 0.7)
    put(img, "one square = one place; nothing is placed,", (lx, 600), 0.62, (150, 155, 158))
    put(img, "every shape is found in the recorded numbers", (lx, 628), 0.62, (150, 155, 158))
    return img

if __name__ == "__main__":
    mode, N, dic_path, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    best = matcher(load_dictionary(dic_path)); cache = {}
    worlds = []
    for arg in sys.argv[5:]:
        name, p = arg.split("=", 1)
        worlds.append((name, np.fromfile(p, dtype=np.float32).reshape(-1, N * N + 1)))
    n = max(len(d) for _, d in worlds) // STEP
    if mode == "test":
        i = int(out); cv2.imwrite("translated_%d.png" % i, frame(worlds, i, N, cache, best)); sys.exit()
    tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    for i in list(range(n)) + [n - 1] * 60:
        ff.stdin.write(frame(worlds, i, N, cache, best).tobytes())
    ff.stdin.close()
    if ff.wait() == 0:
        os.replace(tmp, out)
