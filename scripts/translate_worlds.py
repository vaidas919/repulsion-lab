"""Translate the hieroglyphs of other worlds into the closest ones we know.

Our dictionary is the table of hieroglyphs (media/hieroglyphs.csv), with its
IDs and groups. For each other world, every hieroglyph it writes is matched to
the dictionary entry it overlaps best, over every turn and mirror (shared places
over places in either; 1 is the same shape). The report says how much of what
that world writes is:

  the same      a hieroglyph we already have
  close         overlap of 0.7 or more
  loose         0.5 to 0.7
  untranslated  below 0.5: nothing here is like it

and which of our groups its writing falls into. A sheet shows each world's most
frequent hieroglyphs beside their closest match here.

Use:  python3 scripts/translate_worlds.py N dictionary.csv sheet.png name=world.bin [name=world.bin ...]
"""
import sys, os, csv
from collections import defaultdict, Counter
import numpy as np
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate import follow
from groups import raster, turns

def parse(shape):
    return tuple(sorted((x, y) for y, line in enumerate(shape.split("\n")) for x, ch in enumerate(line) if ch == "■"))

def load_dictionary(path):
    out = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            out.append({"id": int(r["ID"]), "group": int(r["Group"]), "kind": parse(r["Shape"])})
    return out

def matcher(dic):
    A = np.array([raster(d["kind"]) for d in dic], np.float32)
    sa = A.sum(1)
    def best(kind):
        B = np.array(turns(kind), np.float32)               # 8 x 256
        inter = A @ B.T                                     # n x 8
        iou = (inter / (sa[:, None] + B.sum(1)[None, :] - inter)).max(1)
        i = int(np.argmax(iou))
        return dic[i], float(iou[i])
    return best

def band(s):
    return "the same" if s >= 0.999 else "close" if s >= 0.7 else "loose" if s >= 0.5 else "untranslated"

def glyph(ctx, kind, x, y, box, col):
    w = max(a for a, _ in kind) + 1; h = max(b for _, b in kind) + 1
    c = min(9, box / max(w, h)); ox = x + (box - w * c) / 2; oy = y + (box - h * c) / 2
    for a, b in kind:
        ctx.rectangle(ox + a * c, oy + b * c, c - 1, c - 1)
    ctx.set_source_rgb(*col); ctx.fill()

def sheet(results, path, top=12):
    W = 1500; rowh = 200
    H = 110 + rowh * len(results)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.055, 0.075, 0.09); ctx.paint()
    ctx.select_font_face("DejaVu Sans"); ctx.set_font_size(30); ctx.set_source_rgb(0.93, 0.95, 0.96)
    ctx.move_to(40, 55); ctx.show_text("Other worlds' hieroglyphs, and the closest ones in ours")
    ctx.set_font_size(16); ctx.set_source_rgb(0.6, 0.65, 0.67)
    ctx.move_to(40, 85); ctx.show_text("Top: what that world writes most.  Below: our closest match, its ID and the overlap (1 = the same).")
    y = 110
    for name, items in results:
        ctx.set_font_size(20); ctx.set_source_rgb(0.9, 0.92, 0.94); ctx.move_to(40, y + 24); ctx.show_text(name)
        for i, (kind, n, d, s) in enumerate(items[:top]):
            x = 240 + i * 100
            glyph(ctx, kind, x, y + 6, 60, (0.95, 0.70, 0.20))
            glyph(ctx, d["kind"], x, y + 90, 60, (0.16, 0.72, 0.66) if s >= 0.7 else (0.6, 0.62, 0.64))
            ctx.set_font_size(12); ctx.set_source_rgb(0.55, 0.6, 0.62)
            ctx.move_to(x, y + 80); ctx.show_text("x%d" % n)
            ctx.move_to(x, y + 166); ctx.show_text("#%d  %.2f" % (d["id"], s))
        y += rowh
    surf.write_to_png(path)

if __name__ == "__main__":
    N, dic_path, png = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    dic = load_dictionary(dic_path); best = matcher(dic)
    results = []
    for arg in sys.argv[4:]:
        name, path = arg.split("=", 1)
        found = defaultdict(list); follow(path, N, found)
        seen = Counter({k: len(v) for k, v in found.items()})
        total = sum(seen.values()) or 1
        bands, groups, items = Counter(), Counter(), []
        for kind, n in seen.most_common():
            d, s = best(kind)
            bands[band(s)] += n
            if s >= 0.5:
                groups[d["group"]] += n
            items.append((kind, n, d, s))
        print("%s: %d hieroglyphs of %d kinds" % (name, total, len(seen)))
        print("  " + ", ".join("%s %d%%" % (b, round(100 * bands[b] / total)) for b in ("the same", "close", "loose", "untranslated")))
        g = sum(groups.values()) or 1
        print("  falls into our groups: " + ", ".join("%d: %d%%" % (k, round(100 * v / g)) for k, v in sorted(groups.items())))
        results.append((name, items))
    sheet(results, png)
    print("sheet:", png)
