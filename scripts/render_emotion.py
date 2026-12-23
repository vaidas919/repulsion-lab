"""Forming of emotion in a matching set: what a meeting does next.

Same reading as render_colours.py: where both coupled worlds are alive at a place with
close frequencies, they meet, in the colour of their shared frequency. Then the same
place is followed AHEAD moments on. Its pressure (mean of both layers) either
  falls: toward null           - shown in its colour, left panel; sounds in the left ear
  rises: away from null        - shown in its colour, right panel; sounds in the right ear
  breaks or empties: gone      - not drawn, silent
Sound: each meeting sounds at its shared frequency x K (as sonify_colours.py),
loudness = how many places, one scale for the whole recording.
Pull is not in the model yet, so "away from null" is only that: pressure rising.

Usage: python3 scripts/render_emotion.py world.bin 256 out.mp4
"""
import sys, os, subprocess, wave
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(__file__))
from render_colours import Spectra, FMIN, FMAX, CLOSE, STEP, W, H, R, BG, scope, hue_image, put

AHEAD = 10
K, BINS, RATE, FPS, HOLD = 1500.0, 96, 48000, 30, 60

def main():
    path, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    y0, y1 = N // 2 - L // 2, N // 2 + L // 2
    SA, SB = Spectra((L, L)), Spectra((L, L))
    edges = np.linspace(FMIN, FMAX, BINS + 1)
    def layers(k):
        v = np.asarray(d[k, 1:]).reshape(N, N)[y0:y1]
        return v[:, :L], v[:, L:]
    tmpv = out[:-4] + ".video.part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", tmpv],
                          stdin=subprocess.PIPE)
    hl, hr, hist, last = [], [], [], None
    end = len(d) - AHEAD
    for k in range(end):
        a, b = layers(k)
        fa, la = SA.step(a); fb, lb = SB.step(b)
        if k % STEP:
            continue
        meet = la & lb & (np.abs(fa - fb) < CLOSE)
        fm = (fa + fb) / 2
        a2, b2 = layers(k + AHEAD)
        alive2 = (a2 >= 0) & (b2 >= 0)
        dp = (a2 + b2) / 2 - (a + b) / 2
        down = meet & alive2 & (dp < 0)
        up = meet & alive2 & (dp > 0)
        hl.append(np.histogram(fm[down], edges)[0]); hr.append(np.histogram(fm[up], edges)[0])
        nd, nu = int(down.sum()), int(up.sum()); hist.append((nd, nu))
        img = np.empty((H, W, 3), np.uint8); img[:] = BG
        put(img, "A meeting, and what it does next", (60, 70), 1.4, bold=2)
        put(img, "Where two coupled worlds meet, in the colour of their shared frequency. %d moments later, does that place fall toward null, or rise away from it?" % AHEAD,
            (60, 112), 0.66, (170, 175, 178))
        turn = (k // STEP) * 0.004
        panels = [(hue_image(fm, down * 1.0), "toward null: pressure falls  (left ear)"),
                  (hue_image(fm, meet * 0.9), "where they meet"),
                  (hue_image(fm, up * 1.0), "away from null: pressure rises  (right ear)")]
        for col, (flat, label) in enumerate(panels):
            x = 60 + col * (2 * R + 40); y = 160
            img[y:y + 2 * R, x:x + 2 * R] = scope(cv2.resize(flat, (L, L), interpolation=cv2.INTER_NEAREST), turn)
            put(img, label, (x, y + 2 * R + 40), 0.68)
        # running count of both, drawn as two lines
        gx, gy, gw, gh = 60, 830, 1200, 150
        cv2.rectangle(img, (gx, gy), (gx + gw, gy + gh), (45, 42, 38), 1)
        tot = (end // STEP) + 1
        mx = max(1, max(max(p) for p in hist))
        for col_, j in (((120, 200, 255), 0), ((255, 160, 120), 1)):
            pts = np.array([[gx + int(gw * i / tot), gy + gh - int(gh * p[j] / mx)] for i, p in enumerate(hist)], np.int32)
            if len(pts) > 1:
                cv2.polylines(img, [pts], False, col_, 2, cv2.LINE_AA)
        put(img, "toward null  %d places" % nd, (gx + gw + 30, gy + 40), 0.68, (120, 200, 255))
        put(img, "away from null  %d places" % nu, (gx + gw + 30, gy + 80), 0.68, (255, 160, 120))
        put(img, "The mirrors are only our view. Pull is not yet in the model.", (gx + gw + 30, gy + 130), 0.56, (150, 155, 158))
        put(img, "t %4.0f" % d[k, 0], (W - 220, 70), 1.0, bold=2)
        last = img; ff.stdin.write(img.tobytes())
    for _ in range(HOLD):
        ff.stdin.write(last.tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("video failed")
    fade = np.linspace(1, 0, HOLD)[:, None]
    A = np.vstack([np.array(hl, float), np.repeat(np.array(hl[-1:], float), HOLD, 0) * fade])
    B = np.vstack([np.array(hr, float), np.repeat(np.array(hr[-1:], float), HOLD, 0) * fade])
    scale = max(A.sum(1).max(), B.sum(1).max(), 1)
    spf = RATE // FPS; n = len(A) * spf
    tf = (np.arange(n) + 0.5) / spf - 0.5; tt = np.arange(n) / RATE
    hz = (edges[:-1] + edges[1:]) / 2 * K
    chans = []
    for M in (A, B):
        s = np.zeros(n)
        for j in range(BINS):
            if M[:, j].any():
                s += np.interp(tf, np.arange(len(M)), M[:, j] / scale) * np.sin(2 * np.pi * hz[j] * tt)
        chans.append(s)
    st = np.stack(chans, 1); st *= 0.9 / max(np.abs(st).max(), 1e-9)
    wav = out[:-4] + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((st * 32767).astype(np.int16).tobytes())
    tmp = out[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp], check=True)
    os.replace(tmp, out); os.remove(tmpv); os.remove(wav)
    h = np.array(hist); print("done", out, "toward null total", h[:, 0].sum(), "away total", h[:, 1].sum())

if __name__ == "__main__":
    main()
