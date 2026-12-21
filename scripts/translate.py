"""A translation of hieroglyphs: each one read by its outcome.

A hieroglyph is an outcome, so it can be mapped by what goes with it. For every
hieroglyph in a recorded world, this follows it from appearing to ending and notes:

  pressure   its pieces' typical pressure while it lives (low: near null)
  life       how long it holds
  ending     what its places hold just after it ends:
               joined   part of a larger hieroglyph
               split    two or more smaller ones
               inert    material that stays, no longer active
               void     gone: escaped or dissolved

The result is a dictionary (one line per hieroglyph) and a 2D sheet: each
hieroglyph drawn at its typical pressure (across) and typical life (up),
coloured by how it usually ends. Nothing is named by us; the sheet only places
each hieroglyph by what happens with it.

Use:  python3 scripts/translate.py N sheet.png world1.bin [world2.bin ...]
"""
import sys, os, math
from collections import defaultdict, Counter
import numpy as np
from scipy import ndimage
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census import canonical

ENDINGS = ("joined", "split", "inert", "void")
COLOUR = {"joined": (0.16, 0.72, 0.66), "split": (0.95, 0.70, 0.20), "inert": (0.62, 0.64, 0.66), "void": (0.90, 0.30, 0.25)}

def follow(path, N, out):
    d = np.fromfile(path, dtype=np.float32).reshape(-1, N * N + 1)
    live = {}                                   # id -> [cells, kind, born, pressures]
    nid = 0
    prev_lab = None
    for row in d:
        t = float(row[0]); v = row[1:].reshape(N, N)
        act = v >= 0
        lab, n = ndimage.label(act)
        objs = ndimage.find_objects(lab)
        bins = np.bincount(lab.ravel())
        now = []
        for k, sl in enumerate(objs, 1):
            if sl is None:
                continue
            ys, xs = np.nonzero(lab[sl] == k)
            cells = frozenset(zip((xs + sl[1].start).tolist(), (ys + sl[0].start).tolist()))
            if len(cells) > 12:
                continue                        # large masses are not read as hieroglyphs
            now.append((cells, canonical(cells), float(np.median(v[sl][lab[sl] == k]))))
        new = {}
        for cells, kd, p in now:
            m = next((i for i, (pc, pk, _, _) in live.items() if pk == kd and pc & cells and i not in new), None)
            if m is not None:
                new[m] = [cells, kd, live[m][2], live[m][3] + [p]]
            else:
                new[nid] = [cells, kd, t, [p]]; nid += 1
        for i, (cells, kd, born, ps) in live.items():
            if i in new:
                continue
            xs = [x for x, _ in cells]; ys = [y for _, y in cells]
            vals = v[ys, xs]
            if (vals == -2).mean() > 0.5:
                end = "inert"
            elif (vals == -1).mean() > 0.5:
                end = "void"
            else:
                ids = set(lab[ys, xs][lab[ys, xs] > 0].tolist())
                sizes = [int(bins[j]) for j in ids]
                end = "joined" if any(s > len(cells) for s in sizes) else "split"
            out[kd].append((float(np.median(ps)), t - born, end))
        live = new
    for cells, kd, born, ps in live.values():          # still alive at the end: counted, life so far
        out[kd].append((float(np.median(ps)), t - born, "alive"))

def draw_glyph(ctx, kind, cx, cy, size, col):
    w = max(x for x, _ in kind) + 1; h = max(y for _, y in kind) + 1
    for x, y in kind:
        ctx.rectangle(cx + (x - w / 2) * size, cy + (y - h / 2) * size, size - 1, size - 1)
    ctx.set_source_rgb(*col); ctx.fill()

def sheet(table, path, W=1400, H=900):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.055, 0.075, 0.09); ctx.paint()
    L, R, T, B = 110, W - 60, 90, H - 90
    ps = [math.log10(max(r["p"], 1e-3)) for r in table]; ls = [math.log10(max(r["life"], 1)) for r in table]
    p0, p1 = min(ps) - 0.1, max(ps) + 0.1; l0, l1 = 0, max(ls) + 0.2
    ctx.set_source_rgb(0.35, 0.4, 0.42); ctx.set_line_width(1)
    ctx.move_to(L, B); ctx.line_to(R, B); ctx.move_to(L, B); ctx.line_to(L, T); ctx.stroke()
    ctx.select_font_face("DejaVu Sans"); ctx.set_font_size(18); ctx.set_source_rgb(0.75, 0.78, 0.8)
    ctx.move_to(L, H - 40); ctx.show_text("typical pressure while it lives  →  (left: near null, right: under pressure)")
    ctx.save(); ctx.move_to(50, B); ctx.rotate(-math.pi / 2); ctx.show_text("typical life  →  (log)"); ctx.restore()
    ctx.set_font_size(26); ctx.set_source_rgb(0.93, 0.95, 0.96)
    ctx.move_to(L, 55); ctx.show_text("hieroglyphs, placed by their outcome")
    lx = W - 520
    ctx.set_font_size(16)
    for k, e in enumerate(ENDINGS):
        ctx.set_source_rgb(*COLOUR[e]); ctx.rectangle(lx + k * 120, 40, 14, 14); ctx.fill()
        ctx.set_source_rgb(0.75, 0.78, 0.8); ctx.move_to(lx + k * 120 + 20, 53); ctx.show_text("ends " + e)
    for r, p, l in zip(table, ps, ls):
        x = L + (p - p0) / (p1 - p0) * (R - L - 40) + 20
        y = B - (l - l0) / (l1 - l0) * (B - T - 40) - 20
        size = 7 if len(r["kind"]) > 6 else 10
        draw_glyph(ctx, r["kind"], x, y, size, COLOUR[r["end"]])
    surf.write_to_png(path)

if __name__ == "__main__":
    N, png = int(sys.argv[1]), sys.argv[2]
    found = defaultdict(list)
    for p in sys.argv[3:]:
        follow(p, N, found)
    table = []
    for kd, rows in found.items():
        if len(rows) < 8:
            continue
        ends = Counter(e for _, _, e in rows)
        table.append({"kind": kd, "n": len(rows), "p": float(np.median([r[0] for r in rows])),
                      "life": float(np.median([r[1] for r in rows])), "end": ends.most_common(1)[0][0], "ends": ends})
    table.sort(key=lambda r: -r["n"])
    print("pieces  seen  pressure  life   ends: joined split inert void")
    for r in table[:20]:
        e = r["ends"]; n = r["n"]
        print("  %2d   %5d   %6.2f  %5.0f        %3d%%  %3d%%  %3d%%  %3d%%"
              % (len(r["kind"]), n, r["p"], r["life"], *(round(100 * e[x] / n) for x in ENDINGS)))
    sheet(table, png)
    print("\nsheet:", png, "(%d hieroglyphs seen at least 8 times)" % len(table))
