"""Worlds perceived through a kaleidoscope of their translated hieroglyphs.

Each world's material is coloured by translation (render_translated.py): every
hieroglyph by the group of its closest match in our table. A wedge of that flat
picture is then folded by three mirrors at 60 degrees, as in a kaleidoscope, and
the wedge slowly turns. The mirrors belong only to the view: in the model there
are none. This is how a person can take in a whole world at a glance.

Test:   python3 scripts/render_kaleidoscope.py test N dictionary.csv frame name=world.bin ...
Video:  python3 scripts/render_kaleidoscope.py full N dictionary.csv out.mp4 name=world.bin ...
"""
import sys, os, subprocess, math
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate_worlds import load_dictionary, matcher
from render_translated import colours, put, COL, MASS, INERT, BG

W, H = 1920, 1080
R = 220                       # radius of each kaleidoscope, pixels
STEP = 2
WEDGE = math.pi / 3           # three mirrors at 60 degrees

yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
RAD = np.sqrt(xx ** 2 + yy ** 2)
ANG = np.arctan2(yy, xx)
INSIDE = RAD < R

def fold(turn):
    a = np.mod(ANG, WEDGE)
    a = np.where(a > WEDGE / 2, WEDGE - a, a) + turn       # mirror inside the wedge
    return a

def scope(flat, turn):
    """flat: N x N colour picture of the world; returns a 2R x 2R kaleidoscope"""
    src = cv2.resize(flat, (4 * flat.shape[1], 4 * flat.shape[0]), interpolation=cv2.INTER_NEAREST)
    c = src.shape[0] / 2
    a = fold(turn)
    mx = (c + RAD * np.cos(a) * (c * 0.95 / R)).astype(np.float32)
    my = (c + RAD * np.sin(a) * (c * 0.95 / R)).astype(np.float32)
    out = cv2.remap(src, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
    out[~INSIDE] = BG
    return out

def frame(worlds, i, N, cache, best):
    img = np.empty((H, W, 3), np.uint8); img[:] = BG
    put(img, "Four worlds seen through a kaleidoscope of their hieroglyphs", (40, 60), 1.15, bold=2)
    turn = i * 0.004
    t = 0
    for k, (name, d) in enumerate(worlds):
        j = min(i * STEP, len(d) - 1); t = d[j, 0]
        flat = colours(d[j, 1:].reshape(N, N), N, cache, best)
        x = 60 + (k % 2) * (2 * R + 70); y = 90 + (k // 2) * (2 * R + 30)
        img[y:y + 2 * R, x:x + 2 * R] = scope(flat, turn)
        put(img, name, (x, y + 2 * R + 28), 0.75)
    lx = 60 + 2 * (2 * R + 70)
    put(img, "t %4.0f" % t, (lx, 160), 1.0, bold=2)
    for n, (c, label) in enumerate([(COL[1], "compact, short-lived"), (COL[2], "open, the ones that hold"),
                                     (COL[3], "single piece"), (COL[4], "rare long or crossed"),
                                     (MASS, "mass of more than 12"), (INERT, "inert material")]):
        yy0 = 230 + n * 44
        cv2.rectangle(img, (lx, yy0 - 20), (lx + 26, yy0 + 6), c, -1)
        put(img, label, (lx + 40, yy0), 0.7)
    for n, line in enumerate(["colour: the group of the closest", "hieroglyph in our table",
                              "", "the mirrors are only our view;", "the worlds have none"]):
        put(img, line, (lx, 540 + n * 30), 0.62, (150, 155, 158))
    return img

if __name__ == "__main__":
    mode, N, dic_path, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    best = matcher(load_dictionary(dic_path)); cache = {}
    worlds = [(a.split("=", 1)[0], np.fromfile(a.split("=", 1)[1], dtype=np.float32).reshape(-1, N * N + 1)) for a in sys.argv[5:]]
    n = max(len(d) for _, d in worlds) // STEP
    if mode == "test":
        i = int(out); cv2.imwrite("kaleido_%d.png" % i, frame(worlds, i, N, cache, best)); sys.exit()
    tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    for i in list(range(n)) + [n - 1] * 60:
        ff.stdin.write(frame(worlds, i, N, cache, best).tobytes())
    ff.stdin.close()
    if ff.wait() == 0:
        os.replace(tmp, out)
