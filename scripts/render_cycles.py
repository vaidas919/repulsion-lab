"""Render a world that forms, burns out, lasts as material, dissolves, and forms again.

The same triangle view as render_world.py. Only the viewing is new: time runs
slowly while anything is active or dissolving, and fast through the long stretch
where only material remains. Nothing in the model changes.

Record:  ./kaleido -s 1 -t 4600 -v 0.07 -z 0.02 -g 0.5 -w -D 1000 -e 2 -f cycles.bin
Test:    python3 scripts/render_cycles.py test cycles.bin 200 400 700
Video:   python3 scripts/render_cycles.py full cycles.bin out.mp4
Needs:   numpy, cairocffi, ffmpeg
"""
import sys, os, subprocess
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_world as rw

rw.PHASES = [("forming", "the void fluctuates: material appears and divides"),
             ("many hieroglyphs", "pieces join into shapes that hold for a while, then break"),
             ("burning out", "pressures escape, activity stops, material stays"),
             ("material remains", "nothing active is left; the material outlasts it"),
             ("material dissolves", "after a long time the material goes, and the void returns")]
ACTIVE_STEP = 10          # while anything moves, show every 10th recorded moment
QUIET_STEP = 100          # while only material remains, ten times faster

def plan(path):
    ts, vs = rw.load(path)
    out, world, prev_ine, low = [], 0, 0, True
    for i, (t, v) in enumerate(zip(ts, vs)):
        act = int((v >= 0).sum()); ine = int((v == -2).sum())
        if act > 0 and low: world += 1; low = False
        if act == 0: low = True
        if act > 0:
            cap = 2 if ine > act else (0 if act < 60 and ine == 0 else 1)
            if ine > 0 and ine < prev_ine: cap = 0          # forming while the old material dissolves
        else:
            cap = 4 if ine < prev_ine else 3
        quiet = act == 0 and ine == prev_ine and ine > 0
        if i % (QUIET_STEP if quiet else ACTIVE_STEP) == 0:
            out.append((t, v, cap, (act, ine), max(world, 1), QUIET_STEP // ACTIVE_STEP if quiet else 1))
        prev_ine = ine
    return out

def frame(ctx, i, item):
    t, v, cap, cnt, world, speed = item
    rw.draw(ctx, t, v, 0.6 + i * 0.003, cap, cnt)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(26); ctx.set_source_rgb(0.93, 0.95, 0.96)
    ctx.move_to(rw.W - 200, 70); ctx.show_text("world %d" % world)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(17); ctx.set_source_rgb(0.55, 0.6, 0.62)
    ctx.move_to(rw.W - 200, 100); ctx.show_text("time ×%d" % speed if speed > 1 else "time slowed")

if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    fr = plan(path)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, rw.W, rw.H); ctx = cairo.Context(surf)
    if mode == "test":
        print(len(fr), "frames")
        for idx in map(int, sys.argv[3:]):
            frame(ctx, idx, fr[idx]); surf.write_to_png("cycle_%d.png" % idx)
            print("frame", idx, "t", fr[idx][0], rw.PHASES[fr[idx][2]][0], fr[idx][3], "world", fr[idx][4])
    else:
        out = sys.argv[3]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                               "-s", f"{rw.W}x{rw.H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i, item in enumerate(fr + [fr[-1]] * 60):
            frame(ctx, i, item); surf.flush()
            ff.stdin.write(bytes(surf.get_data()))
        ff.stdin.close(); sys.exit(ff.wait())
