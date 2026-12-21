"""A harmonics video of an engine built from held need and its release.

Reads the output of engine_v with ENGINE_ALL=1 (the crank's work, then each
cylinder's pressure, once per degree) and draws: the cylinders filling with held
need and releasing in firing order, the crank turning, the crank's work as a
trace, and the harmonic spectrum by engine order, built from all the work so far.

Record:  ENGINE_ALL=1 ./engine_v 12 0 120 240 360 480 600 > six.txt
Test:    python3 scripts/render_engine.py test six.txt 300
Video:   python3 scripts/render_engine.py full six.txt out.mp4
"""
import sys, os, math, subprocess
import numpy as np
import cairocffi as cairo

W, H = 1920, 1080
BG = (0.055, 0.075, 0.09)
TEAL, AMBER = (0.16, 0.72, 0.66), (0.95, 0.70, 0.20)
FIRING = [1, 5, 3, 6, 2, 4]          # the cylinder that fires at 0, 120, 240 ... degrees
STEP = 6                              # degrees per frame
ORDERS = [0.5 * k for k in range(1, 13)]
BASE, TOP = 0.05, 0.55

def mix(a, b, f):
    return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))

def text(ctx, s, x, y, size, col=(0.93, 0.95, 0.96), bold=False):
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size); ctx.set_source_rgb(*col); ctx.move_to(x, y); ctx.show_text(s)

def spectrum(work):
    x = work - work.mean()
    F = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    fr = np.fft.rfftfreq(len(x), 1.0) * 360
    vals = []
    for o in ORDERS:
        k = np.argmin(abs(fr - o)); vals.append(F[max(k - 1, 0):k + 2].max())
    v = np.array(vals); return v / (v.sum() + 1e-12)

def draw(ctx, data, k):
    work, p = data[:, 0], data[:, 1:]
    ctx.set_source_rgb(*BG); ctx.paint()
    text(ctx, "An inline six, built from held need and its release", 80, 80, 36, bold=True)
    text(ctx, "Each cylinder holds need, then releases it at once when it fires. All of it goes to one crank.", 80, 118, 20, (0.65, 0.7, 0.72))
    # cylinders, in their places along the engine
    for slot in range(6):
        cyl = slot + 1; col_i = FIRING.index(cyl)
        x = 110 + slot * 150; y0, h, w = 170, 380, 90
        f = min(max((p[k, col_i] - BASE) / (TOP - BASE), 0), 1)
        drop = p[k - 1, col_i] - p[k, col_i] if k > 0 else 0
        ctx.set_source_rgb(0.12, 0.15, 0.17); ctx.rectangle(x, y0, w, h); ctx.fill()
        c = mix(TEAL, AMBER, f)
        if drop > 0.01: c = mix(c, (1, 1, 1), 0.6)          # releasing now
        ctx.set_source_rgb(*c); ctx.rectangle(x, y0 + h * (1 - f), w, h * f); ctx.fill()
        ctx.set_source_rgb(0.35, 0.4, 0.42); ctx.set_line_width(2); ctx.rectangle(x, y0, w, h); ctx.stroke()
        text(ctx, str(cyl), x + 36, y0 + h + 34, 24, bold=True)
    text(ctx, "firing order 1-5-3-6-2-4, one firing every 120 degrees", 110, 610, 18, (0.6, 0.65, 0.67))
    # crank
    deg = k % 720; cx, cy, r = 1330, 360, 150
    ctx.new_path(); ctx.set_source_rgb(0.35, 0.4, 0.42); ctx.set_line_width(3); ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.stroke()
    a = math.radians(deg) - math.pi / 2
    ctx.set_source_rgb(*AMBER); ctx.set_line_width(6); ctx.move_to(cx, cy); ctx.line_to(cx + r * math.cos(a), cy + r * math.sin(a)); ctx.stroke()
    text(ctx, "crank  %3d of 720 degrees" % deg, cx - 140, cy + r + 50, 22)
    # trace of the crank's work, last 720 degrees
    x0, y0, w, h = 110, 690, 850, 260
    ctx.set_source_rgb(0.1, 0.12, 0.14); ctx.rectangle(x0, y0, w, h); ctx.fill()
    seg = work[max(0, k - 719):k + 1]; top = work.max()
    ctx.new_path(); ctx.set_source_rgb(*TEAL); ctx.set_line_width(2)
    for i, v in enumerate(seg):
        xx = x0 + w * (720 - len(seg) + i) / 720; yy = y0 + h - h * v / top
        (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
    ctx.stroke()
    text(ctx, "the crank's work, last 720 degrees", x0, y0 - 14, 20)
    # spectrum by engine order
    x0, y0, w, h = 1130, 690, 700, 260
    text(ctx, "its harmonics, from all the work so far (beats per crank turn)", x0, y0 - 14, 20)
    if k >= 360:
        sp = spectrum(work[:k + 1]); bw = w / len(ORDERS)
        for i, (o, v) in enumerate(zip(ORDERS, sp)):
            c = AMBER if o == 3 else (TEAL if o == 6 else (0.4, 0.45, 0.47))
            ctx.set_source_rgb(*c); ctx.rectangle(x0 + i * bw + 6, y0 + h - h * v, bw - 12, h * v); ctx.fill()
            text(ctx, ("%g" % o), x0 + i * bw + bw / 2 - 10, y0 + h + 26, 16, (0.7, 0.74, 0.76))
    text(ctx, "Six releases, evenly spaced, cancel everything but the 3rd order: one beat every 120 degrees.", 80, 1050, 22)

if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    data = np.loadtxt(path)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if mode == "test":
        for k in map(int, sys.argv[3:]):
            draw(ctx, data, k); surf.write_to_png("engine_%d.png" % k)
        sys.exit()
    out = sys.argv[3]; tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    last = min(len(data) - 1, 5400)
    for k in list(range(1, last, STEP)) + [last - 1] * 60:
        draw(ctx, data, k); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() == 0:
        os.replace(tmp, out)
