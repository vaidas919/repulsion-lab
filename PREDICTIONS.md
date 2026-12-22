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
