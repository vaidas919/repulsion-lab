"""A gallery of worlds, each through the same kaleidoscope (PREDICTIONS.md, P1).

36 worlds in a 6 by 6 grid. Rows: void relief (0.03, 0.07, 0.2), each with material
lasting 300 and for good. Columns: void flicker (0.1, 0.5, 2), each without and
with sensing across the gap. Every world is coloured by translation (render_translated.py)
and folded by three mirrors (render_kaleidoscope.py). The mirrors are only our view.

Use:  python3 scripts/render_gallery.py dictionary.csv folder out.mp4 [test frame]
      folder holds w_<relief>_<flicker>_<lasting>_<sensing>.bin, 128 by 128
"""
import sys, os, math, subprocess
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate_worlds import load_dictionary, matcher
from render_translated import colours, put, COL, MASS, INERT, BG

W, H, N = 1920, 1080, 128
R = 72
STEP = 3
RELIEF, FLICKER, LASTING, SENSING = ["0.03", "0.07", "0.2"], ["0.1", "0.5", "2"], ["300", "1e12"], ["0", "2"]

yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
RAD = np.sqrt(xx ** 2 + yy ** 2); ANG = np.arctan2(yy, xx); INSIDE = RAD < R
WEDGE = math.pi / 3

def scope(flat, turn):
    a = np.mod(ANG, WEDGE); a = np.where(a > WEDGE / 2, WEDGE - a, a) + turn
    c = N / 2
    mx = (c + RAD * np.cos(a) * (c * 0.95 / R)).astype(np.float32)
    my = (c + RAD * np.sin(a) * (c * 0.95 / R)).astype(np.float32)
    out = cv2.remap(flat, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
    out[~INSIDE] = BG
    return out

def main():
    dic, folder, out = sys.argv[1], sys.argv[2], sys.argv[3]
    test = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[4] == "test" else None
    best = matcher(load_dictionary(dic)); cache = {}
    grid = []
    for v in RELIEF:
        for D in LASTING:
            row = []
            for g in FLICKER:
                for r in SENSING:
                    p = os.path.join(folder, "w_%s_%s_%s_%s.bin" % (v, g, D, r))
                    row.append(np.memmap(p, dtype=np.float32, mode="r").reshape(-1, N * N + 1))
            grid.append(row)
    n = min(len(d) for row in grid for d in row) // STEP
    x0, y0, cw, ch = 250, 120, 158, 156
    def frame(i):
        img = np.empty((H, W, 3), np.uint8); img[:] = BG
        put(img, "36 worlds, each through the same kaleidoscope", (40, 55), 1.1, bold=2)
        t = 0
        for ri, row in enumerate(grid):
            v, D = RELIEF[ri // 2], LASTING[ri % 2]
            put(img, "relief %s" % v, (40, y0 + ri * ch + 70), 0.6)
            put(img, "lasts %s" % ("300" if D == "300" else "for good"), (40, y0 + ri * ch + 94), 0.55, (170, 175, 178))
            for ci, d in enumerate(row):
                j = min(i * STEP, len(d) - 1); t = d[j, 0]
                flat = colours(np.asarray(d[j, 1:]).reshape(N, N), N, cache, best)
                x, y = x0 + ci * cw, y0 + ri * ch
                img[y:y + 2 * R, x:x + 2 * R] = scope(flat, i * 0.004)
        for ci in range(6):
            g, r = FLICKER[ci // 2], SENSING[ci % 2]
            put(img, "flicker %s" % g, (x0 + ci * cw + 20, y0 - 30), 0.55)
            put(img, "sensing" if r == "2" else "no sensing", (x0 + ci * cw + 20, y0 - 8), 0.5, (170, 175, 178))
        lx = x0 + 6 * cw + 40
        put(img, "t %4.0f" % t, (lx, 170), 1.0, bold=2)
        for k, (c, label) in enumerate([(COL[1], "compact, short-lived"), (COL[2], "open, the ones that hold"),
                                         (COL[3], "single piece"), (COL[4], "rare long or crossed"),
                                         (MASS, "mass of more than 12"), (INERT, "inert material")]):
            yk = 240 + k * 40
            cv2.rectangle(img, (lx, yk - 18), (lx + 24, yk + 4), c, -1)
            put(img, label, (lx + 36, yk), 0.62)
        for k, line in enumerate(["colour: the group of the closest", "hieroglyph in our table", "",
                                  "no added push; 128 by 128;", "no edges", "",
                                  "the mirrors are only our view"]):
            put(img, line, (lx, 520 + k * 28), 0.56, (150, 155, 158))
        return img
    if test is not None:
        cv2.imwrite("gallery_%d.png" % test, frame(test)); return
    tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    for i in list(range(n)) + [n - 1] * 60:
        ff.stdin.write(frame(i).tobytes())
    ff.stdin.close()
    if ff.wait() == 0:
        os.replace(tmp, out)

if __name__ == "__main__":
    main()
