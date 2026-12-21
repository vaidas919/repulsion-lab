"""Turn a world's material into a shape made of triangles.

Inside the model there is only material: pieces at places, each with a pressure.
Here every active piece becomes a unit block; where two pieces touch, the faces
between them are removed, so what remains is one solid skin of triangles.
Inert material, if any, becomes grey blocks.

Record:  ./kaleido -s 6 -t 60 -e 2 -f shape.bin
Export:  python3 scripts/shape.py export shape.bin shape     (writes shape.obj and shape.stl)
Video:   python3 scripts/shape.py video shape.bin shape.mp4
Needs:   numpy, cairocffi, ffmpeg
"""
import math
import subprocess
import sys

import numpy as np
import cairocffi as cairo

N = 41
W, H = 1280, 720
BASE, BOUND = 0.05, 50.0
BG = (0.055, 0.075, 0.09)

# the six faces of a unit block: direction to the neighbour, and the four corners
FACES = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
         ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
         ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]),
         ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
         ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]


def load(path):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    return d[:, 0], d[:, 1:].reshape(-1, N, N)


def pieces(v):
    """material at places: (x, y, value) with value -2 for inert"""
    out = {}
    for y, x in zip(*np.nonzero((v >= 0) | (v == -2))):
        out[(int(x), int(y))] = float(v[y, x])
    return out


def mesh(mat):
    """triangles of the outer skin: (three corners, normal, value)"""
    tris = []
    for (x, y), val in mat.items():
        for (dx, dy, dz), corners in FACES:
            if dz == 0 and (x + dx, y + dy) in mat:
                continue                          # touching material: no face between them
            q = [(x + cx, y + cy, cz) for cx, cy, cz in corners]
            n = (dx, dy, dz)
            tris.append(((q[0], q[1], q[2]), n, val))
            tris.append(((q[0], q[2], q[3]), n, val))
    return tris


def export(path, out):
    _, vs = load(path)
    mat = pieces(vs[-1])
    tris = mesh(mat)
    cx = sum(x for x, _ in mat) / len(mat) + 0.5
    cy = sum(y for _, y in mat) / len(mat) + 0.5
    def c(p):
        return (p[0] - cx, -(p[1] - cy), p[2])   # centre it; y up in 3D tools
    with open(out + ".obj", "w") as f:
        f.write("# shape made of triangles from %d pieces of material\n" % len(mat))
        for tri, _, _ in tris:
            for p in tri:
                f.write("v %.3f %.3f %.3f\n" % c(p))
        for i in range(len(tris)):
            f.write("f %d %d %d\n" % (3 * i + 1, 3 * i + 2, 3 * i + 3))
    with open(out + ".stl", "w") as f:
        f.write("solid shape\n")
        for tri, n, _ in tris:
            f.write("  facet normal %d %d %d\n    outer loop\n" % (n[0], -n[1], n[2]))
            for p in tri:
                f.write("      vertex %.3f %.3f %.3f\n" % c(p))
            f.write("    endloop\n  endfacet\n")
        f.write("endsolid shape\n")
    print("%d pieces, %d triangles -> %s.obj, %s.stl" % (len(mat), len(tris), out, out))


def colour(val):
    if val == -2:
        return (0.42, 0.44, 0.46)
    r = min(max(math.log(max(val, BASE) / BASE) / math.log(BOUND / BASE), 0), 1)
    a, b = (0.16, 0.72, 0.66), (0.95, 0.70, 0.20)
    return tuple(a[i] + (b[i] - a[i]) * min(r * 4, 1) for i in range(3))


def draw(ctx, t, mat, ang, caption, sub):
    ctx.set_source_rgb(*BG)
    ctx.paint()
    cx, cy = N / 2, N / 2
    el = math.radians(32)
    ca, sa = math.cos(ang), math.sin(ang)
    light = np.array((0.4, -0.5, 0.77))
    proj = []
    for tri, n, val in mesh(mat):
        pts = []
        for x, y, z in tri:
            px, py, pz = x - cx, y - cy, z - 0.5
            rx, ry = px * ca - py * sa, px * sa + py * ca
            yc = ry * math.cos(el) - pz * math.sin(el)
            zc = ry * math.sin(el) + pz * math.cos(el)
            depth = 12 + yc
            pts.append((W / 2 + 1400 * rx / depth, H * 0.55 - 1400 * zc / depth, depth))
        nx, ny, nz = n
        rnx, rny = nx * ca - ny * sa, nx * sa + ny * ca
        shade = 0.5 + 0.5 * max(0.0, rnx * light[0] + rny * light[1] + nz * light[2])
        proj.append((sum(p[2] for p in pts) / 3, pts, tuple(c * shade for c in colour(val))))
    proj.sort(key=lambda q: -q[0])
    ctx.set_line_width(1.0)
    for _, pts, col in proj:
        ctx.move_to(*pts[0][:2]); ctx.line_to(*pts[1][:2]); ctx.line_to(*pts[2][:2]); ctx.close_path()
        ctx.set_source_rgb(*col); ctx.fill_preserve()
        ctx.set_source_rgba(0, 0, 0, 0.25); ctx.stroke()
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(30); ctx.set_source_rgb(0.93, 0.95, 0.96)
    ctx.move_to(48, 70); ctx.show_text(caption)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(19); ctx.set_source_rgb(0.72, 0.76, 0.78)
    ctx.move_to(48, 102); ctx.show_text(sub)
    ctx.set_font_size(17)
    ctx.move_to(48, H - 40)
    ctx.show_text("t %5.1f    material %d    triangles %d" % (t, len(mat), len(mesh(mat))))


def video(path, out):
    ts, vs = load(path)
    final = len(pieces(vs[-1]))
    settled = next(i for i in range(len(ts)) if all(len(pieces(vs[j])) == final for j in range(i, len(ts))))
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", "%dx%d" % (W, H), "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    frames = [(ts[i], vs[i]) for i in range(settled + 1) for _ in range(3)] + [(ts[-1], vs[-1])] * 240   # forming shown slower
    for i, (t, v) in enumerate(frames):
        mat = pieces(v)
        if i < 3 * (settled + 1):
            cap, sub = "forming", "one seed divides into the void"
        else:
            cap, sub = "a shape", "the smallest stable set this world made: it holds"
        draw(ctx, t, mat, 0.5 + i * 0.012, cap, sub)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "video":
        video(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
