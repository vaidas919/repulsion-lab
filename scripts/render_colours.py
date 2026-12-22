"""How colours are born: two coupled worlds, each place coloured by its own frequency.

Reads a two-layer recording (kaleido -2 ... -k 2). For every place, its local
frequency is the number of turns from rising to falling in its pressure over the
last WINDOW recorded moments, per unit of time. Hue runs from red (slow) to violet
(fast). Three kaleidoscopes: layer A's spectrum, layer B's spectrum, and their
meeting, where a place lights only if both layers are alive there with close
frequencies, in the hue of their shared frequency. The mirrors are only our view.

Test:   python3 scripts/render_colours.py test world.bin 256 frame
Video:  python3 scripts/render_colours.py full world.bin 256 out.mp4
"""
import sys, os, math, subprocess
import numpy as np
import cv2

W, H = 1920, 1080
BG = (23, 19, 14)
WINDOW = 40
FMIN, FMAX = 0.10, 0.32
CLOSE = 0.06                       # frequencies this close count as meeting
R = 280
STEP = 2

yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
RAD = np.sqrt(xx ** 2 + yy ** 2); ANG = np.arctan2(yy, xx); INSIDE = RAD < R
WEDGE = math.pi / 3

def scope(flat, turn):
    n = flat.shape[0]
    a = np.mod(ANG, WEDGE); a = np.where(a > WEDGE / 2, WEDGE - a, a) + turn
    c = n / 2
    mx = (c + RAD * np.cos(a) * (c * 0.95 / R)).astype(np.float32)
    my = (c + RAD * np.sin(a) * (c * 0.95 / R)).astype(np.float32)
    out = cv2.remap(flat, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
    out[~INSIDE] = BG
    return out

def hue_image(freq, value):
    """freq and value: arrays of the same shape; returns a BGR image"""
    h = (np.clip((freq - FMIN) / (FMAX - FMIN), 0, 1) * 135).astype(np.uint8)   # OpenCV hue 0..135: red to violet
    hsv = np.dstack([h, np.full_like(h, 230), (np.clip(value, 0, 1) * 255).astype(np.uint8)])
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def put(img, text, xy, size, col=(235, 240, 242), bold=1):
    cv2.putText(img, text, xy, cv2.FONT_HERSHEY_SIMPLEX, size, col, bold, cv2.LINE_AA)

class Spectra:
    def __init__(self, shape):
        self.prev = None; self.dprev = None
        self.ring = np.zeros((WINDOW,) + shape, np.uint8); self.k = 0; self.sum = np.zeros(shape, np.int32)
    def step(self, v):
        alive = v >= 0
        turn = np.zeros(v.shape, np.uint8)
        if self.prev is not None:
            d = np.where(alive & (self.prev >= 0), np.sign(v - self.prev), 0)
            if self.dprev is not None:
                turn = ((self.dprev > 0) & (d <= 0) & alive).astype(np.uint8)
            self.dprev = d
        self.prev = v.copy()
        self.sum += turn.astype(np.int32) - self.ring[self.k]; self.ring[self.k] = turn; self.k = (self.k + 1) % WINDOW
        return self.sum / WINDOW, alive

def main():
    mode, path, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    y0, y1 = N // 2 - L // 2, N // 2 + L // 2               # the square around the seeds
    SA, SB = Spectra((L, L)), Spectra((L, L))
    def frame_at(k, i):
        v = np.asarray(d[k, 1:]).reshape(N, N)[y0:y1]
        a, b = v[:, :L], v[:, L:]
        fa, la = SA.step(a); fb, lb = SB.step(b)
        img_a = hue_image(fa, la * 0.95); img_a[a == -2] = (60, 62, 66)
        img_b = hue_image(fb, lb * 0.95); img_b[b == -2] = (60, 62, 66)
        meet = la & lb & (np.abs(fa - fb) < CLOSE)
        img_m = hue_image((fa + fb) / 2, meet * 1.0)
        img = np.empty((H, W, 3), np.uint8); img[:] = BG
        put(img, "How colours are born", (60, 70), 1.4, bold=2)
        put(img, "Two worlds lying on each other, coupled place over place. Each place is coloured by its own frequency.", (60, 112), 0.72, (170, 175, 178))
        turn = i * 0.004
        for col, (flat, label) in enumerate([(img_a, "world A: its spectrum"), (img_b, "world B: its spectrum"),
                                              (img_m, "where they meet: the same place, close frequencies")]):
            x = 60 + col * (2 * R + 40); y = 160
            img[y:y + 2 * R, x:x + 2 * R] = scope(cv2.resize(flat, (L, L), interpolation=cv2.INTER_NEAREST), turn)
            put(img, label, (x, y + 2 * R + 40), 0.72)
        bar_x, bar_y = 60, 860
        for j in range(600):
            f = FMIN + (FMAX - FMIN) * j / 599
            c = hue_image(np.array([[f]]), np.array([[1.0]]))[0, 0].tolist()
            cv2.line(img, (bar_x + j, bar_y), (bar_x + j, bar_y + 24), c, 1)
        put(img, "slow", (bar_x, bar_y + 52), 0.6, (170, 175, 178)); put(img, "fast", (bar_x + 560, bar_y + 52), 0.6, (170, 175, 178))
        put(img, "frequency: turns of a place's pressure per unit of time", (bar_x + 640, bar_y + 18), 0.62, (170, 175, 178))
        put(img, "grey: material that has gone inert.   The mirrors are only our view.", (bar_x, bar_y + 100), 0.62, (150, 155, 158))
        put(img, "t %4.0f" % d[k, 0], (W - 220, 70), 1.0, bold=2)
        put(img, "Colour appears only where the two worlds' frequencies meet.", (bar_x, bar_y + 150), 0.85, (235, 240, 242), 2)
        return img
    if mode == "test":
        target = int(sys.argv[4]); img = None
        for i, k in enumerate(range(0, target * STEP + 1, 1)):
            if k % STEP == 0 or k == target * STEP:
                pass
            img = frame_at(k, k // STEP) if k == target * STEP else (SA.step(np.asarray(d[k, 1:]).reshape(N, N)[y0:y1][:, :L]), SB.step(np.asarray(d[k, 1:]).reshape(N, N)[y0:y1][:, L:]))
        cv2.imwrite("colours_%d.png" % target, img); return
    out = sys.argv[4]; tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    last = None
    for k in range(len(d)):
        if k % STEP == 0:
            last = frame_at(k, k // STEP); ff.stdin.write(last.tobytes())
        else:
            v = np.asarray(d[k, 1:]).reshape(N, N)[y0:y1]; SA.step(v[:, :L]); SB.step(v[:, L:])
    for _ in range(60):
        ff.stdin.write(last.tobytes())
    ff.stdin.close()
    if ff.wait() == 0:
        os.replace(tmp, out)

if __name__ == "__main__":
    main()
