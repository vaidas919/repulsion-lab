# Predictions

Every test is written here before it runs: the prediction, the exact measure, and the line between pass and fail. The measuring script is fixed at the same time. The result is added afterwards, as the script gives it, and the predictions above it are never changed.

Where a prediction is Claude's own expectation, it says so. A mismatch is recorded, not explained away.

---

## P1. A gallery of 36 worlds

**Worlds.** 128 by 128, edgeless (`-w`), no added push (`-z 0`), seed 1, run to t 3,000, recorded every unit (`-e 10`). Every combination of:

- void relief `-v`: 0.03, 0.07, 0.2
- void flicker `-g`: 0.1, 0.5, 2
- material lasting `-D`: 300, or for good (1e12)
- sensing across the gap `-r`: 0 or 2

**Measure** (`scripts/classify.py`, fixed before the runs). Count the active pieces at each recorded moment after t 100. A world is:

- **never takes hold** if active pieces never reach 500
- **holds** if they reach 500 and never fall below 50 again before t 3,000
- **forms again** if they reach 500, fall below 50, and reach 500 again
- **burns out once** if they reach 500, fall below 50, and never reach 500 again

**Predictions** (Claude's own, from outcomes 13 to 19):

1. Material lasting for good, void relief 0.03 or 0.07: **burns out once.** Without an edge, inert material fills the world and nothing forms again (outcome 14).
2. Material lasting 300, void relief 0.03 or 0.07: **forms again.** The material dissolves and the void flickers a new world into it (outcome 15).
3. Void relief 0.2, any setting: **holds.** Relief strong enough to keep pieces from burning out, as the single pieces held in the strong-void world (outcome 23).
4. Sensing across the gap does not change any world's class (outcome 19).
5. Flicker changes how soon a world forms again, not its class.

**Pass line.** Each prediction is scored separately, world by world: the share of its worlds whose class matches.

**Result.** (added after the runs, as `scripts/classify.py` gave it)

| prediction | matched |
|---|---|
| 1. lasting material, relief 0.03 or 0.07: burns out once | 10 of 12 |
| 2. material lasting 300, relief 0.03 or 0.07: forms again | 10 of 12 |
| 3. relief 0.2: holds | 12 of 12 |
| 4. sensing does not change the class | 18 of 18 pairs |
| 5. flicker does not change the class | 8 of 12 sets |

All four misses are the same worlds: relief 0.07 with the slowest flicker (0.1), with either material and either sensing. They were classed **holds**, not burns out once or forms again.

What those worlds did (read after classing, the class unchanged): they grew slowly and steadily the whole run, 215 active pieces at t 500 and 978 at t 3,000, with no inert material at all. They had not burned out by the end of the run. The relief-0.2 worlds that "hold" also grew slowly (513 active by t 3,000).

**Claude's interpretation, marked as such.** "Holds" in this measure includes worlds that were still growing when the run stopped, so it does not separate a world that holds from one that is slow. The measure should have said so before the runs; it is recorded here as a limit of P1, not corrected.

---

## P2. Two worlds on top of each other: do similar shapes resonate?

**Worlds.** One grid of 256 by 256 holds two layers side by side (`-2`): each layer is its own edgeless world, 128 wide and 256 tall, seeded once. Place (x, y) of one layer lies over place (x, y) of the other. With coupling (`-k 2`), each piece senses the piece directly above or below it, and pressure passes from the higher to the lower, as sensing across the gap does (outcome 27). Without coupling (`-k 0`) the layers are fully apart: the control. No added push (`-z 0`), flicker 0.5, material lasting 1,000, run to t 1,500, recorded every unit.

Two pairs of worlds, each with and without coupling, seeds 1 and 2:
- **alike:** both layers with void relief 0.07
- **unalike:** relief 0.07 over relief 0.2

**Measure** (`scripts/layers.py`, fixed before the runs). In each layer, every hieroglyph that holds for at least 60 units is followed, and its mean pressure over time is its beat (as in outcome 27). A pair, one from each layer, *overlaps* if their places share at least one place at the last moment both were alive. For each overlapping pair alive together for at least 60 units, the changes of their beats are correlated over their shared life. Pairs are split by whether they are the same hieroglyph (similar) or not, and by how many places they share (1 to 2, or 3 and more).

**Predictions** (Claude's own):

1. Without coupling, overlapping pairs do not move together: mean correlation within ±0.02.
2. With coupling, overlapping pairs move together: mean correlation at least 0.05 above the control's.
3. With coupling and the same number of shared places, similar shapes move together no more than different shapes: the difference is below 0.05. (My expectation: the coupling works place by place, so only the shared places matter, not the shape.)

**Pass line.** For 3, a difference of 0.05 or more, similar over different, in both the 1 to 2 and the 3-and-more groups, would mean similar shapes resonate, and prediction 3 fails.

**Result.** (added after the runs, as `scripts/layers.py` gave it)

Mean correlation of overlapping pairs:

| layers | seed | apart (`-k 0`) | coupled (`-k 2`) |
|---|---|---|---|
| alike (0.07 over 0.07) | 1 | +0.352 | +0.495 |
| alike | 2 | +0.045 | +0.584 |
| unalike (0.07 over 0.2) | 1 | +0.084 | +0.506 |
| unalike | 2 | +0.049 | +0.590 |

Similar against different, coupled, shared places 1 to 2 (pairs in brackets):

| layers | seed | same hieroglyph | different |
|---|---|---|---|
| alike | 1 | none | +0.438 (12) |
| alike | 2 | +0.146 (5) | +0.598 (116) |
| unalike | 1 | +0.750 (5) | +0.478 (74) |
| unalike | 2 | +0.949 (4) | +0.551 (66) |

With 3 or more shared places, no coupled run had a single pair of the same hieroglyph.

- **Prediction 1 fails.** Apart, overlapping pairs still moved together: +0.045 to +0.352, all above the ±0.02 line.
- **Prediction 2 passes, 4 of 4.** Coupled, they moved together +0.14 to +0.55 more than apart.
- **Prediction 3 cannot be scored.** The pass line needs both groups, and the 3-and-more group held no similar pairs. In the 1 to 2 group, similar pairs moved together more than different ones in two runs (by +0.27 and +0.40) and less in one (by -0.45), from only 4 or 5 similar pairs each.

**Claude's interpretation, marked as such.** The layers in the control were not fully apart: both hang from one whole, and the whole carries a shared beat (outcome 27), which may be why prediction 1 failed. A cleaner control would cut the whole as well (`-c 0`). Prediction 3 needs a test built to find many overlapping pairs of the same hieroglyph before it can say anything.

---

## P3. Two worlds on top of each other: does similar material resonate?

Shapes come and go; material lasts. So this compares where and when each layer lays down material.

**Worlds.** As in P2: two layers side by side on a 256 by 256 grid (`-2`), each its own edgeless world, 128 wide and 256 tall. No added push, flicker 0.5, material lasting 1,000, run to t 2,500, recorded every unit. Seeds 1 and 2. For each pair of layers:

- **alike:** both layers with void relief 0.07
- **unalike:** relief 0.07 over relief 0.2

and three couplings:

- **apart:** no coupling and no whole (`-k 0 -n`): nothing links the layers at all
- **whole only:** no coupling, the whole as usual (`-k 0`)
- **coupled:** coupling 2 (`-k 2`), the whole as usual

**Measure** (`scripts/materials.py`, fixed before the runs). For every place, the first time it turns to inert material in each layer. Over the places that turn to material in both layers before t 2,500: the rank correlation of the two times (1 means the same places turn to material in the same order in both layers). Also the share of places that turn to material in both layers, against the share expected if the two layers were unrelated.

**Predictions** (Claude's own):

1. Apart: the timing correlation is near zero, within ±0.1.
2. Coupled: the timing correlation is at least 0.3 above apart's, in every pair.
3. Coupled, alike layers correlate at least 0.1 more than unalike layers, in both seeds. (My expectation: the relief-0.2 layer holds and lays down little material, so unalike layers have less material to share.)

**Pass line.** As written in each prediction; scored per seed.

**Result.** (added after the runs, as `scripts/materials.py` gave it)

The script's own usage line gives its arguments as `N world.bin`, but its code reads `world.bin N`. It was called the way its code reads; the script itself was not changed.

Timing correlation (places that turned to material in both layers):

| layers | seed | apart | whole only | coupled |
|---|---|---|---|---|
| alike | 1 | -0.540 | -0.103 | +0.792 |
| alike | 2 | -0.788 | +0.010 | +0.966 |
| unalike | 1 | no material in either layer | -0.008 | +0.889 |
| unalike | 2 | no material in either layer | -0.102 | +0.940 |

In every run with material, nearly every place turned to material in both layers by t 2,500 (share 0.997 to 1.000), except the first alike run apart (layer B 0.469).

- **Prediction 1 fails.** Apart, the alike layers were far from zero: -0.540 and -0.788. The unalike layers apart laid down no material at all, so they cannot be scored.
- **Prediction 2 passes where it can be scored, 2 of 2.** Coupled, the alike layers were +1.33 and +1.75 above apart. (Against whole only, every coupled pair was +0.80 to +1.07 higher.)
- **Prediction 3 fails, in both seeds.** Coupled, the alike layers correlated no more than the unalike ones: +0.792 against +0.889 in seed 1, and +0.966 against +0.940 in seed 2. My expectation behind it was also wrong: coupled, the relief-0.2 layer did not hold. It laid down material everywhere, as the other layer did.

**Claude's interpretation, marked as such.** Apart, the two layers still share their geometry: the same shape of world and a seed in the same place. That alone seems to tie their timing, strongly and negatively here, with nothing linking them. Coupled, the layers lay down their material in nearly the same places in the same order, whatever their own settings: the coupling pulls the strong-relief layer into the other's course, as the strong-void region was pulled in outcome 26. Through material, coupled worlds resonate much more strongly than through their shapes' beats in P2 (+0.79 to +0.97 against +0.50 to +0.59).

---

## P4. Spectra: does resonance between worlds select by frequency?

If colour is resonance between worlds, what passes between two coupled worlds should depend on how closely their frequencies match, not only on touching.

**Worlds.** As in P2: two layers side by side on a 256 by 256 grid (`-2`), both with void relief 0.07, no added push, flicker 0.5, material lasting 1,000, run to t 1,500, recorded every unit. New seeds 3, 4, 5 and 6, each run twice:

- **coupled:** coupling 2, the whole as usual (`-k 2`)
- **apart:** no coupling and no whole (`-k 0 -n`)

**Measure** (`scripts/spectra.py`, fixed before the runs). In each layer, every hieroglyph that holds for at least 60 units is followed, and its mean pressure over time is its beat (as in P2). Its frequency is its waves per unit of time (as in outcome 29: turns from rising to falling). Overlapping pairs, one from each layer, are found and correlated as in P2. Each pair's frequency gap is the difference of the two frequencies. Pairs are split at the median gap of all overlapping pairs in that run into **matched** (gap below the median) and **unmatched** (gap at or above it), and by shared places (1 to 2, or 3 and more).

**Predictions** (Claude's own):

1. Coupled, with 1 to 2 shared places: matched pairs move together no more than unmatched pairs; the difference is below 0.05. (My expectation: the coupling acts place by place, not by frequency, and P3 found alike and unalike layers resonating equally.)
2. Apart: overlapping pairs do not move together, mean within ±0.05.

**Pass line.** If matched pairs move together at least 0.05 more than unmatched in at least 3 of the 4 coupled runs (1 to 2 shared places), resonance selects by frequency, and prediction 1 fails.

**Result.** (added after the runs, as `scripts/spectra.py` gave it)

Coupled, mean correlation of overlapping pairs (pairs in brackets):

| seed | matched, 1 to 2 shared | unmatched, 1 to 2 shared | difference | matched, 3+ | unmatched, 3+ |
|---|---|---|---|---|---|
| 3 | +0.710 (57) | +0.568 (62) | +0.142 | +0.776 (7) | +0.877 (3) |
| 4 | +0.657 (60) | +0.576 (68) | +0.081 | +0.818 (11) | +0.718 (3) |
| 5 | +0.681 (60) | +0.642 (61) | +0.039 | +0.865 (4) | +0.819 (3) |
| 6 | +0.688 (39) | +0.533 (41) | +0.155 | +0.934 (7) | +0.726 (5) |

Apart: only 4 or 5 overlapping pairs per run, with means of +0.345 to +0.787.

- **Prediction 1 fails.** Matched pairs moved together at least 0.05 more than unmatched in 3 of the 4 coupled runs (+0.142, +0.081, +0.155; the fourth +0.039). By the pass line, resonance between the coupled worlds selects by frequency. With 3 or more shared places, matched pairs also led in 3 of 4 runs, from few pairs.
- **Prediction 2 fails.** Apart, the few overlapping pairs moved together strongly, +0.345 to +0.787.

**Claude's interpretation, marked as such.** The selection by frequency is real by the line set in advance but modest: matched pairs move together about 0.04 to 0.16 more than unmatched ones, with 40 to 68 pairs in each group. The apart runs found so few overlapping pairs, and so often with identical frequencies (median gap 0), that the two layers may be running much the same course when nothing links them and they share their geometry, as in P3. A control with the layers seeded in different places would settle that.
