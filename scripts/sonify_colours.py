"""The sound of where two worlds meet.

Same reading as render_colours.py: for every place, its frequency is the number of
turns of its pressure over the last WINDOW moments, per unit of time. A place sounds
only where both layers are alive with frequencies closer than CLOSE, at their shared
frequency. Nothing else makes sound.

Pitch: the shared frequency times one fixed number, K. So the world's own ratios are
kept: two places an octave apart in the world sound an octave apart.
Loudness: how many places meet at that frequency, one scale for the whole recording.

Usage:  python3 scripts/sonify_colours.py world.bin 256 out.wav
Timing matches render_colours.py (one video frame per STEP moments, 30 fps, 2 s hold).
"""
import sys, wave
import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
from render_colours import Spectra, FMIN, FMAX, CLOSE, STEP

K = 1500.0          # 0.10..0.32 turns per unit of time -> 150..480 Hz
BINS = 96
RATE = 48000
FPS = 30
HOLD = 60

def main():
    path, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; L = N // 2
    d = np.memmap(path, dtype=np.float32, mode="r").reshape(-1, N * N + 1)
    y0, y1 = N // 2 - L // 2, N // 2 + L // 2
    SA, SB = Spectra((L, L)), Spectra((L, L))
    edges = np.linspace(FMIN, FMAX, BINS + 1)
    centres = (edges[:-1] + edges[1:]) / 2
    frames = []
    for k in range(len(d)):
        v = np.asarray(d[k, 1:]).reshape(N, N)[y0:y1]
        fa, la = SA.step(v[:, :L]); fb, lb = SB.step(v[:, L:])
        if k % STEP:
            continue
        meet = la & lb & (np.abs(fa - fb) < CLOSE)
        f = ((fa + fb) / 2)[meet]
        frames.append(np.histogram(f, edges)[0].astype(np.float64))
    amp = np.array(frames)                                  # video frames x bins
    amp = np.vstack([amp, np.repeat(amp[-1:], HOLD, 0) * np.linspace(1, 0, HOLD)[:, None]])
    amp /= max(amp.sum(1).max(), 1)                          # loudest moment: full scale
    spf = RATE // FPS
    n = len(amp) * spf
    t_frames = (np.arange(n) + 0.5) / spf - 0.5
    hz = centres * K
    sig = np.zeros(n)
    for b in range(BINS):
        if not amp[:, b].any():
            continue
        a = np.interp(t_frames, np.arange(len(amp)), amp[:, b])
        sig += a * np.sin(2 * np.pi * hz[b] * np.arange(n) / RATE)
    sig *= 0.9 / max(np.abs(sig).max(), 1e-9)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm.tobytes())
    meets = amp.sum(1)
    print("frames %d  seconds %.1f  pitch %.0f..%.0f Hz  silent frames %d" %
          (len(amp), n / RATE, hz[0], hz[-1], int((meets == 0).sum())))

if __name__ == "__main__":
    main()
