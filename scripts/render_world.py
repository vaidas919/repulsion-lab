"""Render a recorded world as a 3D triangle surface and encode it as a video.

Inside the model there is nothing visual: only numbers per place. This is
only how we view them. Each piece of material becomes part of a triangle
surface: height and colour from its pressure, inert material low and grey,
the void left as holes.

Record:  ./kaleido -s 2 -z 0.2 -t 1000 -e 10 -f frames.bin
Test:    python3 scripts/render_world.py test frames.bin 120 182
Video:   python3 scripts/render_world.py full frames.bin out.mp4
Needs:   numpy, cairocffi, ffmpeg
"""
import sys, math, subprocess
import numpy as np
import cairocffi as cairo

N = 41
W, H = 1280, 720
BASE, BOUND = 0.05, 50.0
BG = (0.055, 0.075, 0.09)

def load(path):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    return d[:, 0], d[:, 1:].reshape(-1, N, N)

def heights(v):
    """cell height: void none, inert low, active by log pressure"""
    h = np.full(v.shape, np.nan)
    h[v == -2] = 0.12
    act = v >= 0
    r = np.clip(np.log(np.maximum(v[act], BASE) / BASE) / math.log(BOUND / BASE), 0, 1)
    h[act] = 0.3 + 5.0 * r
    return h

def colour(val):
    if val == -2:
        return (0.42, 0.44, 0.46)                  # inert material: grey
    r = min(max(math.log(max(val, BASE) / BASE) / math.log(BOUND / BASE), 0), 1)
    # near null: teal -> under pressure: amber -> escaping: red
    stops = [(0.0, (0.16, 0.72, 0.66)), (0.5, (0.95, 0.70, 0.20)), (1.0, (0.90, 0.20, 0.16))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if r <= b:
            f = (r - a) / (b - a)
            return tuple(ca[i] + (cb[i] - ca[i]) * f for i in range(3))
    return stops[-1][1]

def vertex_heights(h):
    """height at grid corners: mean of the cells with material that touch it"""
    pad = np.full((N + 2, N + 2), np.nan); pad[1:-1, 1:-1] = h
    corners = np.stack([pad[:-1, :-1], pad[:-1, 1:], pad[1:, :-1], pad[1:, 1:]])
    import warnings
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        vh = np.nanmean(corners, axis=0)
    return np.nan_to_num(vh, nan=0.0)               # (N+1, N+1)

def project(px, py, pz, ang):
    """orbiting camera, perspective"""
    c, s = math.cos(ang), math.sin(ang)
    x = (px * c - py * s); y = (px * s + py * c)
    el = math.radians(38)
    yc = y * math.cos(el) - pz * math.sin(el)
    zc = y * math.sin(el) + pz * math.cos(el)
    depth = 70 + yc
    f = 980.0
    return W / 2 + f * x / depth, H * 0.53 - f * zc / depth, depth

PHASES = [("forming", "one seed divides into the void"),
          ("spreading", "tension drives growth into every empty place"),
          ("burning out", "pressures escape, activity stops, material stays"),
          ("material remains", "nothing active is left; the material outlasts it")]

def phase(act, ine, peak_seen):
    if act == 0 and ine > 0: return 3
    if ine > act and ine > 50: return 2
    if peak_seen: return 2 if ine > 0 else 1
    return 0 if act < 40 else 1

def draw(ctx, t, v, ang, cap, counts):
    ctx.set_source_rgb(*BG); ctx.paint()
    h = heights(v); vh = vertex_heights(h)
    S = 1.0; off = N / 2
    tris = []
    for y in range(N):
        for x in range(N):
            if np.isnan(h[y, x]): continue
            col = colour(float(v[y, x]))
            P = [((x - off) * S, (y - off) * S, vh[y, x]), ((x + 1 - off) * S, (y - off) * S, vh[y, x + 1]),
                 ((x + 1 - off) * S, (y + 1 - off) * S, vh[y + 1, x + 1]), ((x - off) * S, (y + 1 - off) * S, vh[y + 1, x])]
            for tri in ((P[0], P[1], P[2]), (P[0], P[2], P[3])):
                a, b, c = (np.array(p) for p in tri)
                n = np.cross(b - a, c - a); n = n / (np.linalg.norm(n) + 1e-9)
                light = 0.55 + 0.45 * max(0.0, float(np.dot(n, (0.35, -0.45, 0.82))))
                pts = [project(*p, ang) for p in tri]
                tris.append((sum(p[2] for p in pts) / 3, pts, tuple(ci * light for ci in col)))
    tris.sort(key=lambda q: -q[0])
    ctx.set_line_width(0.6)
    for _, pts, col in tris:
        ctx.move_to(pts[0][0], pts[0][1]); ctx.line_to(pts[1][0], pts[1][1]); ctx.line_to(pts[2][0], pts[2][1]); ctx.close_path()
        ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.stroke()
    # captions
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(30); ctx.set_source_rgb(0.93, 0.95, 0.96)
    ctx.move_to(48, 70); ctx.show_text(PHASES[cap][0])
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(19); ctx.set_source_rgb(0.72, 0.76, 0.78)
    ctx.move_to(48, 102); ctx.show_text(PHASES[cap][1])
    ctx.set_font_size(17)
    ctx.move_to(48, H - 40)
    ctx.show_text("t %4.0f    active %4d    inert %4d" % (t, counts[0], counts[1]))
    ctx.move_to(W - 470, H - 40); ctx.set_source_rgb(0.55, 0.6, 0.62)
    ctx.show_text("teal at null · amber under pressure · grey inert")

def frames(path):
    ts, vs = load(path)
    peak = False
    out = []
    for i, (t, v) in enumerate(zip(ts, vs)):
        act = int((v >= 0).sum()); ine = int((v == -2).sum())
        if act > 200: peak = True
        out.append((t, v, phase(act, ine, peak), (act, ine)))
    return out

if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    fr = frames(path)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if mode == "test":
        for idx in map(int, sys.argv[3:]):
            t, v, cap, cnt = fr[idx]
            draw(ctx, t, v, 0.6 + idx * 0.004, cap, cnt)
            surf.write_to_png("test_%d.png" % idx)
            print("frame", idx, "t", t, "phase", PHASES[cap][0], cnt)
    else:
        out = sys.argv[3]
        hold = 90                                       # 3 s on the final state
        seq = fr + [fr[-1]] * hold
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                               "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i, (t, v, cap, cnt) in enumerate(seq):
            draw(ctx, t, v, 0.6 + i * 0.004, cap, cnt)
            surf.flush()
            ff.stdin.write(bytes(surf.get_data()))
        ff.stdin.close(); sys.exit(ff.wait())
