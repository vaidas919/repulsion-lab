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

## P5. Amplification from whole-number steps between coupled worlds

**Written before the runs.** The script is fixed and both files are fingerprinted before running.

**Question.** Colour and sound both come from places where two worlds meet. Does amplification come from the worlds' own interaction: places in whole-number step with their partner swinging harder, and that step spreading? No rule for amplification is added; only what the recordings hold is read.

**Worlds.** The P4 recordings, unchanged: seeds 3, 4, 5 and 6, each coupled (`-k 2`) and apart (`-k 0`), 256 by 256, two layers, run to t 1,500, recorded every unit.

**Measure** (`scripts/aligned.py`, fixed before the runs). A place in layer A and the same place in layer B are partners. Over the last 40 recorded moments, each place has a frequency (turns from rising to falling per unit of time, as in the colours video) and a swing (highest minus lowest pressure). From t 500, every 10 moments, each pair alive for the whole window with both frequencies above zero is read.
- Ratio: higher frequency over lower. **Aligned** if within 5% of 1, 2, 3, 3/2 or 4/3. **Unaligned** if more than 15% from all of them. Pairs in between are left out.
- **Amplification:** median swing of aligned pairs over median swing of unaligned pairs.
- **Clustering:** share of aligned pairs among the four neighbours of aligned pairs, over the same share around unaligned pairs.
- **Growth:** share of read pairs that are aligned in the later half of the readings, over the earlier half.
- Printed but not scored: amplification without the 1:1 ratio.

**Predictions.**
1. In the coupled worlds, aligned pairs swing harder. Pass: amplification at least 1.10 in at least 3 of the 4 coupled runs.
2. In the apart worlds, which do not interact, there is no such amplification. Pass: amplification below 1.10 in at least 3 of the 4 apart runs.
3. In the coupled worlds, alignment gathers and spreads. Pass (a): clustering at least 1.10 in at least 3 of 4 coupled runs. Pass (b): growth at least 1.05 in at least 3 of 4 coupled runs.

**Limits, stated before the runs.**
- The world and whole-pair beats are slower than these runs (outcome 41: a fundamental of about 1,143 units), so they cannot be read with a 40-unit window in 1,500 units. Only the place-to-partner level is scored. Hieroglyph and material levels are not scored here.
- A 40-moment window reads frequency in steps of 0.025, so ratios are coarse.
- Neighbours wrap at the edge of each layer's square.

**Result.** (added after the runs, as `scripts/aligned.py` gives it)

| seed | coupled: aligned / unaligned pairs | amplification | without 1:1 | clustering | growth | apart: aligned / unaligned |
|---|---|---|---|---|---|---|
| 3 | 4,561 / 4 | 0.000 | 0.001 (596) | 0.999 | 0.999 | 0 / 0 |
| 4 | 3,091 / 59 | 1.368 | 3.726 (546) | 1.172 | 0.977 | 1 / 0 |
| 5 | 3,089 / 4 | 0.355 | 1.094 (212) | 0.998 | 0.998 | 0 / 0 |
| 6 | 2,565 / 16 | 0.027 | 144.574 (505) | 1.564 | 0.995 | 1 / 0 |

- **Prediction 1 fails.** Amplification reached 1.10 in 1 of the 4 coupled runs (seed 4).
- **Prediction 2 cannot be scored.** The apart runs gave 0 or 1 readable pairs: almost no place in them was alive and turning for a whole window in both layers.
- **Prediction 3a fails.** Clustering reached 1.10 in 2 of 4 coupled runs (1.172, 1.564).
- **Prediction 3b fails.** Growth reached 1.05 in none (0.977 to 0.999).

**Limit of the measure, seen in the result.** In the coupled runs almost every readable pair was aligned, nearly all at 1:1; only 4 to 59 were unaligned. The comparison rests on very few unaligned pairs, so the medians swing wildly (0.000 to 144.574). The measure did not do what it was set to do.

**Claude's interpretation, marked as such.** Coupling locks partners into step almost completely: alignment is not something that gathers over time here, it is there from the start and stays. A fair test of amplification needs pairs that are free to fall out of step, such as weaker coupling or layers seeded in different places.

## P6. Emotion of a meeting, and staying bounded or escaping

**Written before the runs.** The script is fixed and both files are fingerprinted before running.

**Mapping, agreed before the runs.** Unpleasant is pressure rising, away from null. Pleasant is relief, pressure falling toward null. Pull is not yet in the model, so pleasant here means relief only. The Mandelbrot rule is taken as itself: a point is in the set if its repeated rule stays bounded and outside if it escapes. Our places have the same rule built in: a unit stays bounded below escape, or reaches escape and breaks into inert material. No Mandelbrot shape is matched.

**Worlds.** The P4 recordings, unchanged: seeds 3, 4, 5 and 6, coupled and apart.

**Measure** (`scripts/escape_emotion.py`, fixed before the runs). A place in each layer and its partner form a pair. Every 2 moments a pair meets when both are alive with close frequencies, as in the colours video. 10 moments later, its mean pressure has fallen (relief) or risen (pressure). A pair escapes when either partner turns inert after the pair's first meeting; it is bounded if neither does by the end of the run.
- So that escape is not counted as its own feeling, readings that end within 50 moments of the pair's escape are left out.
- Pairs with at least 10 readings are kept. **Relief pairs** have more than half their readings in relief; **pressure pairs** fewer than half.
- **Bounded difference:** bounded rate of relief pairs minus that of pressure pairs.
- **Escape ratio:** among pairs that escape, median time from first meeting to escape, pressure pairs over relief pairs.
- A group of fewer than 20 pairs makes that score unscorable in that run.
- Also kept: an escape-time map per run, for the video.

**Predictions.**
1. Pairs that meet mostly in relief stay bounded more often. Pass: bounded difference at least +0.05 in at least 3 of the 4 coupled runs.
2. Pairs that meet mostly in pressure escape sooner. Pass: escape ratio at most 0.90 in at least 3 of the 4 coupled runs.
The apart runs are reported, not scored.

**Limit, stated before the runs.** The colours video showed meeting places flipping between relief and pressure together, so many pairs may sit near half and half, and the groups may be small or alike.

**Result.** (added after the runs, as `scripts/escape_emotion.py` gives it)

| seed | coupled: kept pairs | relief / pressure pairs | bounded rate, relief / pressure | escaped, relief / pressure | mean relief share | apart: kept, relief / pressure |
|---|---|---|---|---|---|---|
| 3 | 111 | 51 / 54 | 1.000 / 1.000 | 0 / 0 | 0.508 | 23, 21 / 2 |
| 4 | 144 | 0 / 144 | – / 1.000 | 0 / 0 | 0.210 | 37, 33 / 4 |
| 5 | 77 | 54 / 19 | 1.000 / – | 0 / 0 | 0.514 | 46, 37 / 9 |
| 6 | 346 | 0 / 346 | – / 0.801 | 0 / 69 | 0.041 | 72, 41 / 31 |

- **Prediction 1 fails.** It was scorable in one coupled run only (seed 3), with a bounded difference of +0.000. In the other three, one group had fewer than 20 pairs.
- **Prediction 2 cannot be scored.** No coupled run had 20 escaped pairs in both groups.
- Apart, reported: seed 6 was the only run scorable for bounded difference, at −0.041.

**What the result shows, without interpretation.** Few pairs met often enough to be kept: 77 to 346 of 16,384 places. In seeds 4 and 6 every kept pair met mostly in pressure. In seed 6, 69 of them escaped and none of the relief side existed to compare with. Most kept pairs stayed bounded.

**Claude's interpretation, marked as such.** Within a coupled run, the meetings lean one way as a whole (mostly relief in seeds 3 and 5, mostly pressure in 4 and 6), so the split by pair does not find two groups to compare. The world, not the single pair, seems to carry the feeling. The only escapes in the coupled runs came in the world whose meetings were almost all pressure (seed 6). That is one run, not a test.

## P7. Crystals: same-frequency material holding together

**Written before the runs.** The script is fixed and both files are fingerprinted before running.

**Idea.** Material lasts longer than shapes. If frequencies pull alike material together, it should crystallise: patches of one frequency that hold, grow by taking in their own frequency, and steady themselves. Each level still feels pull or null by the fundamentals and adjusts its action, so the crystal is also read as a level of its own: a dimension.

**Worlds.** New, longer recordings, with the same settings as P4 (checked: the first 60 moments of seed 3 coupled reproduce the P4 recording exactly). Seeds 3, 4, 5 and 6, each coupled (`-k 2`) and apart (`-k 0 -n`), run to t 6,000, recorded every unit:
`k256 -s SEED -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 -k 2 -e 10 -f c_SEED.bin` (apart: `-k 0 -n`)

**Measure** (`scripts/crystal.py`, fixed before the runs). Each layer is read on its own. A place's frequency is its turns over the last 40 moments (steps of 1/40), and its swing is highest minus lowest pressure over them. Every 10 moments from t 500:
- **Patch:** a connected group of at least 4 alive places with the same frequency step.
- A patch is the **same** as one 10 moments earlier if its step differs by at most 1 and they overlap by at least half of the smaller one.
- **Crystal:** a patch followed for at least 100 moments.
- **Joining:** of the alive places beside a crystal, the share inside it 10 moments later. Same-frequency neighbours (within 1 step) are set against different ones (3 steps or more away).
- **Calm:** median swing inside crystals over median swing of alive places in no patch.
- **Dimension, reported, not scored:** at the crystal's own level, each step its mean pressure fell (relief) or rose (pressure). Reported: the share of following steps in which the crystal grew, after relief and after pressure.

**Predictions.**
1. Coupled worlds crystallise more. Pass: in at least 3 of the 4 seeds, the coupled world has both more crystals and a longer median crystal life than the apart world.
2. Crystals take in their own frequency. Pass: same-frequency joining at least 1.5 times different-frequency joining, in at least 3 of the 4 coupled runs.
3. Crystals are calmer than free material. Pass: calm at most 0.90 in at least 3 of the 4 coupled runs.

**Limits, stated before the runs.** Patches do not wrap at the edge of a layer. Frequency steps are coarse (1/40). A patch of one step can include places whose pressures are unrelated; only the frequency is shared.

**Result.** (added after the runs, as `scripts/crystal.py` gives it)

| seed | world | crystals | median life | joining same / different (ratio) | calm | grew after relief | grew after pressure |
|---|---|---|---|---|---|---|---|
| 3 | coupled | 2,049 | 120 | 0.2400 / 0.0008 (288.7) | 0.831 | 0.027 | 0.029 |
| 3 | apart | 1,516 | 900 | 0.2107 / 0.0000 (–) | – | 0.131 | 0.102 |
| 4 | coupled | 465 | 100 | 0.2748 / 0.0000 (–) | 13,018.6 | 0.035 | 0.053 |
| 4 | apart | 1,741 | 940 | 0.2347 / 0.0676 (3.5) | – | 0.153 | 0.119 |
| 5 | coupled | 1,134 | 110 | 0.2465 / 0.0026 (94.9) | 0.921 | 0.004 | 0.013 |
| 5 | apart | 1,624 | 820 | 0.2059 / 0.0684 (3.0) | – | 0.136 | 0.100 |
| 6 | coupled | 221 | 100 | 0.2235 / 0.0000 (–) | 101.1 | 0.003 | 0.047 |
| 6 | apart | 1,608 | 940 | 0.2079 / 0.0270 (7.7) | – | 0.150 | 0.100 |

(– : the script gave no number, because the divisor was zero.)

- **Prediction 1 fails.** In no seed did the coupled world have both more crystals and longer-lived ones. Apart worlds kept crystals far longer: median 820 to 940 moments, against 100 to 120 coupled.
- **Prediction 2 fails as scored.** The ratio reached 1.5 in 2 of the 4 coupled runs (288.7 and 94.9). In the other two (seeds 4 and 6), no different-frequency neighbour ever joined, so the script gave no ratio. Same-frequency neighbours joined at 0.22 to 0.27 in every run, coupled and apart.
- **Prediction 3 fails.** Calm was at most 0.90 in 1 of 4 coupled runs (0.831). In seeds 4 and 6 free material barely swung at its median, which gave very large ratios. Apart, free material's median swing was zero, so no ratio.

**Dimension, reported.** Every apart world: crystals grew more often after relief than after pressure (0.131 vs 0.102, 0.153 vs 0.119, 0.136 vs 0.100, 0.150 vs 0.100). Every coupled world: the reverse, more often after pressure (0.029 vs 0.027, 0.053 vs 0.035, 0.013 vs 0.004, 0.047 vs 0.003), and growth there was rare.

**Claude's interpretation, marked as such.** Crystals do take in their own frequency: it held in all eight worlds, often with no other frequency joining at all. What I got wrong was the direction of coupling: coupling breaks crystals up quickly, and worlds left alone keep them nearly ten times longer. At the crystal's own level, relief goes with growth when a world is alone. When it is coupled to another, the crystal grows after pressure, as if the other world's push, not its own relief, drives its action.

## P8. Crossovers: does a crystal of one world appear in the other?

**Written before the runs.** The script is fixed and both files are fingerprinted before running.

**Idea.** Anomalies do not come from one world alone. They come where worlds meet, when what has formed in one crosses into the other. That should happen only where the two resonate and the drive toward null is high at the same time.

**Worlds.** The P7 long recordings: seeds 3, 4, 5 and 6, coupled and apart, to t 6,000.

**Measure** (`scripts/crossover.py`, fixed before the runs). Patches and crystals as in P7, in each layer. Every 10 moments from t 500, each crystal in either layer is a chance, measured over its places:
- **Resonance:** the correlation, over the last 40 moments, of the mean pressure of those places in the crystal's own layer and in the other layer: how the two move together there. Step equality is left out of it so that it does not already contain the crossing.
- **Pressure:** the mean pressure of both layers over those places that are alive: the drive toward null.
- **Cover:** the share of the crystal's places covered, in the other layer, by patches within 1 step of the crystal's frequency. Only chances with cover below 0.25 count (nothing has crossed yet).
- The chance **crosses** if cover is at least 0.5 at the next sample and still at least 0.5 fifty moments later.
- Chances are split at the run's medians of resonance and pressure (high is above the median) into four quarters: both high, resonance only, pressure only, both low. A quarter with fewer than 20 chances is unscorable.

**Predictions.**
1. In coupled worlds, crossing needs both. Pass: the crossing rate with both high is at least twice the higher of resonance only and pressure only, in at least 3 of the 4 coupled runs.
2. Apart worlds hardly cross. Pass: the overall crossing rate apart is at most half that of the coupled world of the same seed, in at least 3 of the 4 seeds.

**Change made before any run, stated.** The first version of the script, checked on made-up data, missed a planted crossing: patches drift through neighbouring frequency steps as they form, so following them by identity lost the moment they crossed. Crossing is now read by cover over the crystal's places. This was found and changed on made-up data only.

**Limits, stated before the runs.** Apart worlds share their geometry and may run similar courses (P3, P4), so some coincidental crossings are expected there. Many chances come from the same crystal at successive moments and are not independent.

**Result.** (added after the runs, as `scripts/crossover.py` gives it)

| seed | coupled: chances / crossed | apart: chances / crossed (rate) | resonance median, coupled / apart | pressure median |
|---|---|---|---|---|
| 3 | 7,341 / 0 | 119,633 / 30 (0.00025) | none / none | 0.050 / 0.051 |
| 4 | 702 / 0 | 146,634 / 30 (0.00020) | 0.000 / none | 0.056 / 0.051 |
| 5 | 7,078 / 0 | 118,837 / 21 (0.00018) | 0.000 / none | 0.050 / 0.051 |
| 6 | 322 / 0 | 139,283 / 28 (0.00020) | 0.000 / none | 0.050 / 0.051 |

- **Prediction 1 is not met in any run.** No coupled world had a single crossing, so the script gave no ratio.
- **Prediction 2 fails in all 4 seeds.** The apart worlds crossed (21 to 30 times each) and the coupled worlds never did.

**Faults in the measure, seen in the result.** The resonance median came out as no number in five of the eight runs, so the chances there could not be split by resonance. That is a fault in how I computed it, not a reading of the worlds. Pressure medians sat at 0.050 to 0.056, the base pressure: most crystals sit at the floor, so "high pressure" split them only by a hair.

**Claude's interpretation, marked as such.** In these worlds, coupling prevents crossing: what forms in one world does not appear in the other. The rare crossings between apart worlds (about 2 in 10,000 chances) are likely the coincidence stated before the runs, since apart worlds share their geometry and run similar courses. Crossing with high resonance and high drive toward null was not seen, because neither was ever high: these worlds are calm at the crystal level.

## P9. Crossovers between a pressured world and a calm one

**Written before the runs.** The worlds are recorded after this is written. The script is fixed and both files are fingerprinted before running.

**Why.** In P8 the drive toward null never rose above base pressure, so the conditions for crossing never arose. Here one world is made to hold high pressure.

**Pilot, before this was written.** Short runs (seed 3, to t 2,000) with layer B's void relief at 0.01 to 0.05, read only for alive counts and median pressure. Coupled to a calm layer A (relief 0.07), layer B burns up toward escape (median pressure above 3, peaks at 5), collapses, and forms again, about every 1,200 moments; layer A is dragged along. Relief 0.03 was chosen: B holds more pressure than A, and B survives best. No crossing was looked at.

**Worlds.** Seeds 3, 4, 5 and 6, each coupled and apart, to t 6,000, recorded every unit:
`k256 -s SEED -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.03 -k 2 -e 10 -f pc_SEED.bin` (apart: `-k 0 -n`)

**Measure** (`scripts/crossover2.py`). As P8, with the resonance fault fixed: the correlation is computed in double precision over at least 10 shared moments, and a chance with no number is left out of the quarters and counted, not given 0.

**Predictions.**
1. Pressure makes worlds cross when they are joined. Pass: the coupled world's crossing rate is higher than the apart world's, in at least 3 of the 4 seeds.
2. Crossing needs both. Pass: in coupled worlds the crossing rate with resonance and pressure both high is at least twice the higher of resonance only and pressure only, in at least 3 of the 4 coupled runs (a quarter of fewer than 20 chances is unscorable, as in P8).

**Limits, stated before the runs.** The pressured worlds collapse and re-form, so crystals may be few and short. Apart worlds share their geometry, so some coincidental crossings are expected. Chances from the same crystal at successive moments are not independent.

**Result.** (added after the runs, as `scripts/crossover2.py` gives it)

| seed | coupled: chances / crossed | apart: chances / crossed | apart: chances with no resonance number | apart: resonance median |
|---|---|---|---|---|
| 3 | 0 / 0 | 83,630 / 0 | 83,467 | −0.239 |
| 4 | 0 / 0 | 45,444 / 0 | 45,388 | 0.542 |
| 5 | 0 / 0 | 61,640 / 0 | 61,495 | 0.328 |
| 6 | 0 / 0 | 62,226 / 1 | 62,131 | 0.468 |

- **Prediction 1 is not met in any seed.** The coupled worlds gave no chances at all: no crystal formed in them. So there is no coupled rate to set against the apart one.
- **Prediction 2 cannot be scored.** There were no coupled chances.

**Run notes, stated.** A background time limit stopped the first recording of seed 6. It was recorded again with the same command. A clean-up step of mine, run at the same time, deleted the apart world of seed 6 as it was being written; it was recorded a third time. The recordings are deterministic (P7 checked this), so the same command gives the same world.

**What the worlds show, read after the runs, descriptive only.** Coupled, the pressured pair is alive only about a third of the time (any place alive in layer A at 28% to 31% of moments). The longest unbroken living stretch is about 350 moments, and nothing holds still long enough to become a crystal. Apart, layer A forms crystals, but layer B is mostly empty beneath them, so the resonance could not be computed for nearly all chances.

**Claude's interpretation, marked as such.** Where pressure is high and the worlds are joined, they burn out together and re-form, too fast for anything to crystallise. With nothing formed, nothing can cross. Across P8 and P9: calm joined worlds hold but do not cross; pressured joined worlds do not hold. A crossing would need something between the two: a world calm enough to form crystals, joined to one under rising pressure. None of the worlds tried so far did that.

## P10. Crossovers between a calm world and a pressured one, with no shared whole

**Written before the runs.** The worlds are recorded after this is written. The script is P9's, unchanged (`scripts/crossover2.py`, same fingerprint as P9: d09257e2…66b2).

**Pilot, before this was written (seed 3, to t 3,000, read only for alive counts and median pressure).** The rule set before looking: layer A alive in at least 90% of moments after t 500, layer B's median pressure at least 1.0 in at least half of them; of passing settings, the strongest coupling.
- With the shared whole, layer A dies with B at every coupling strength tried (0.1 to 1), and also with no coupling at all (whole only): A alive 24% to 28%. Pressure passes through the whole.
- With no whole (`-n`), A lives more, but no setting met the rule. The more pressure B holds, the less A stays alive: relief 0.03 gave A 30% to 36%; relief 0.05 gave 58% to 66%; relief 0.065 gave 86% to 88% with B pressured only 8% to 12%.
- **No setting met the rule.** The setting with the highest product of the two shares was chosen: B relief 0.055, coupling 1, no whole (A alive 66%, B pressured 48%). This choice is a compromise, stated as such.

**Worlds.** Seeds 3, 4, 5 and 6, each joined and apart, to t 6,000, recorded every unit:
`k256 -s SEED -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.055 -k 1 -n -e 10 -f qc_SEED.bin` (apart: `-k 0 -n`)

**Predictions.** As P9.
1. Joined worlds cross more than apart ones. Pass: the joined world's crossing rate is higher than the apart world's, in at least 3 of the 4 seeds.
2. Crossing needs both. Pass: in joined worlds, the crossing rate with resonance and pressure both high is at least twice the higher of resonance only and pressure only, in at least 3 of the 4 joined runs.

**Limits, stated before the runs.** Seed 3 was used to choose the setting. Layer A still collapses about a third of the time, so crystals may be few. Apart worlds share their geometry, so some coincidental crossings are expected.

**Result.** (added after the runs, as `scripts/crossover2.py` gives it)

| seed | joined: chances / with resonance number / crossed (rate) | apart: chances / with number / crossed (rate) | joined: both high / resonance only / pressure only / both low (chances) | joined ratio |
|---|---|---|---|---|
| 3 | 17,284 / 306 / 0 (0.00000) | 87,786 / 27 / 11 (0.00013) | 0.000 (146) / – (7) / 0.000 (141) / – (12) | – |
| 4 | 29,640 / 445 / 1 (0.00003) | 97,320 / 51 / 15 (0.00015) | 0.000 (214) / – (8) / 0.000 (191) / 0.031 (32) | – |
| 5 | 31,748 / 390 / 3 (0.00009) | 92,521 / 104 / 15 (0.00016) | 0.006 (165) / 0.000 (30) / 0.012 (172) / 0.000 (23) | 0.521 |
| 6 | 33,921 / 506 / 1 (0.00003) | 37,581 / 75 / 7 (0.00019) | 0.000 (229) / 0.000 (24) / 0.004 (223) / 0.000 (30) | 0.000 |

(–: a quarter of fewer than 20 chances, unscorable, as set.)

- **Prediction 1 fails in all 4 seeds.** Joined worlds crossed 0, 1, 3 and 1 times; apart worlds crossed more, 7 to 15 times, at a higher rate in every seed.
- **Prediction 2 fails.** Scorable in 2 joined runs: the ratio was 0.521 and 0.000, below 2. Unscorable in the other 2.

**What the result shows, without interpretation.** For the first time, joined worlds crossed: 5 crossings in total. Apart worlds crossed at 1.3 to 1.9 per 10,000 chances, close to P8's apart worlds (1.8 to 2.5). Where both layers were alive under a crystal, joined worlds moved together strongly (resonance median 0.97 to 0.98); for about 98% of chances the other layer was empty there, and no resonance number could be made. Pressure medians stayed at 0.051, the base.

**Claude's interpretation, marked as such.** Across P8, P9 and P10, joining two worlds never made crossing more likely than chance alignment between worlds that do not touch. The apart rate, steady at about 1 to 2 per 10,000, looks like a baseline of coincidence between worlds that share their geometry. No setting tried gave a crystal sitting over high pressure in the other world: pressure and crystals do not meet in the same places. With this measure, at the scale of patches, there is no demonstrable crossing.

## P11. The same outcomes at every size and every level of stacking

**Written before the runs.** The worlds are recorded after this is written. The runner, the scorer and this text are fingerprinted before running. The measures are the existing scripts, unchanged.

**Idea.** All levels run on the same fundamentals, and the set they belong to is self-similar. So what has held should keep its form whatever the size of the world and however its levels are stacked. Only outcomes that have already held are tested.

**Worlds.** New seeds 7, 8, 9 and 10, never run before. Three sizes: 64, 128 and 256 places wide (the same source, built with only its size changed; the 256 build reproduces the earlier recordings byte for byte). Three ways of stacking, all with two layers at void relief 0.07:
- **coupled:** one whole, layers coupled (`-k 2`), as in P7
- **nested:** wholes inside wholes (`-k 2 -H`)
- **apart:** no whole, no coupling (`-k 0 -n`)
Each world runs to t 6,000, recorded every unit:
`kSIZE -s SEED -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 FLAGS -e 10 -f world.bin`
36 worlds in all. Each recording is deleted after measuring; each can be rebuilt from its command.

**Measures** (`scripts/p11_world.sh` runs them; `scripts/p11_score.py` scores them).
- **Same-frequency joining** (`crystal.py`, P7): a seed passes if same-frequency neighbours join a crystal at least 1.5 times as often as different-frequency ones (different 0 with same above 0 passes; no crystals, or no different-frequency neighbours at all, gives no number).
- **Partners lock into step** (`aligned.py`, P5): a seed passes if at least 0.90 of readable partner pairs are aligned.
- **Coincidence between apart worlds** (`crossover.py`, P8): a seed passes if the crossing rate is between 0.5 and 5 per 10,000 chances.

A **cell** is one size with one way of stacking. A cell passes if at least 3 of its 4 seeds pass.

**Predictions.**
1. Same-frequency joining holds at every size and stacking. Pass: at least 8 of the 9 cells.
2. Partners lock into step whenever they are coupled, at every size. Pass: at least 5 of the 6 coupled and nested cells.
3. Apart worlds coincide at the same low rate at every size. Pass: all 3 apart cells.

**Limits, stated before the runs.**
- Nested wholes cover the whole grid, so their quarters hold parts of both layers: in nested worlds the layers are joined through the wholes as well as by coupling.
- Smaller worlds have fewer places, so counts are smaller and seeds may give no number.
- A short check on an unscored seed (99, size 64, to t 2,500) was run only to test the runner: by then its coupled world had no crystals yet.

**Result.** (added after the runs, as `scripts/p11_score.py` gives it)

The full score, as `scripts/p11_score.py` gives it, is in `results/p11/score.txt`; each world's raw measures are in `results/p11/r_SIZE_STACKING_SEED.txt`.

- **Prediction 1 fails: 7 of 9 cells, 8 needed.** Same-frequency joining held in every cell at 128 and 256 wide, coupled, nested and apart (4 of 4 seeds each), and in the apart worlds at 64. At 64 wide, coupled and nested worlds mostly formed no crystals, so 6 of their 8 seeds gave no number (one nested seed formed crystals that took in nothing).
- **Prediction 2 passes: 5 of 6 cells.** Partners locked into step in every coupled and nested world at 64 and 128 (aligned share 0.940 to 1.000) and every coupled world at 256 (0.968 to 0.998). Nested at 256 passed in 2 of 4 seeds (0.871, 0.918, 0.732, 0.933).
- **Prediction 3 fails: 1 of 3 cells.** At 256 wide all 4 apart worlds crossed at 1.06 to 3.32 per 10,000, as in P8 and P10. At 128 the rate ranged 1.29 to 12.23, and at 64 from 0 to 50.10, on far fewer chances (about 2,200 to 2,600 at 64, so one crossing moves the rate by 4 per 10,000).

**Run notes, stated.** The first launch ran nothing: the runner could not be executed from its folder, so it was called through `sh`, unchanged. The 128-wide build in use was an old one without layers, so all twelve 128 worlds refused to start; it was rebuilt from the current source, as the 64 and 256 builds were, and those twelve were run. No world was measured twice and no script was changed.

**Claude's interpretation, marked as such.** Two outcomes keep their form across sizes and stacking: partners lock into step whenever they are coupled, and material takes in its own frequency wherever crystals form. What breaks is at the small end: a 64-wide coupled world does not form crystals, and small worlds give too few chances for a steady coincidence rate. Nested wholes at 256 loosen the lock between partners. So the floor of scale is real for these measures: below about 128 wide the counts are too small, not the outcomes different.

## P12. Without pull, material does not coagulate (the control)

**Written before the runs.** The worlds are recorded after this is written. The measure, runner, scorer and this text are fingerprinted before running.

**Idea, from the model's author.** Shapes, stable or nearly so, are one level; material is the next level up, made of shapes. Crystals are dense because of pull inside them, so material eventually coagulates. Pull is not yet in the frozen fundamentals. So in these worlds, which have null only, material should not coagulate. This is the control; the same test is to be run again once pull has its premise.

**Pilot, before this was written.** One coupled world, 128 wide, unscored seed 11, to t 3,000, read only for shape counts and sizes: hundreds of small shapes (median 3 places) hold their exact places for 20 moments or more while the world grows (t 200 to 800); the world then dies and forms again as large groups. Coagulation was not looked at.

**Worlds.** Seeds 7, 8, 9 and 10, at 128 and 256 wide, coupled (`-k 2`) and apart (`-k 0 -n`), void relief 0.07 in both layers, to t 6,000, recorded every unit, then deleted after measuring:
`kSIZE -s SEED -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 FLAGS -e 10 -f world.bin`

**Measure** (`scripts/material.py`, run by `scripts/p12_world.sh`, scored by `scripts/p12_score.py`).
- Every 5 moments, a **shape** is a group of touching living places of at most 40 places, as in the census. A **stable shape** has the same places at this reading and the 4 before it (20 moments).
- **Packing:** the Clark–Evans ratio of stable shapes' centres on the wrapped layer: the mean distance to the nearest other centre, over what a random scatter of the same number would give. 1 is random; below 1 is clustered. It does not fall just because there are more shapes.
- Readings with at least 20 stable shapes count. **Packing change** is the median packing of the last third of those readings over that of the first third; below 1 means tighter.
- Reported, not scored: **material density**, stable shapes whose places grown by one touch, their places over their bounding box. On made-up data it did not see coagulation, because touching shapes merge into one; so it is not scored.
- Checked on made-up data only: stable shapes drifting into two clusters gave a packing change of 0.726.

**Prediction.** Without pull, material does not coagulate. A seed passes if its packing change is at least 0.95 (no tightening beyond 5%). A cell (one size, one stacking) passes if at least 3 of its 4 seeds pass. Pass: at least 3 of the 4 cells.

**Limits, stated before the runs.** Coupled worlds die and re-form, so stable shapes may exist only in short growth phases, and the first and last thirds may come from different phases. Shapes that touch merge, so coagulation that ends in merging shows as fewer shapes, not tighter packing.

**Result.** (added after the runs, as `scripts/p12_score.py` gives it)

The score, as `scripts/p12_score.py` gives it, is in `results/p12/score.txt`; each world's measures in `results/p12/r_SIZE_STACKING_SEED.txt`.

| cell | packing change, seeds 7 / 8 / 9 / 10 | seeds passing | cell |
|---|---|---|---|
| 128 coupled | 0.959 / 1.094 / 0.894 / 1.086 | 3 of 4 | pass |
| 128 apart | 0.960 / 1.033 / 1.060 / 1.056 | 4 of 4 | pass |
| 256 coupled | 1.163 / 0.963 / 1.146 / 1.074 | 4 of 4 | pass |
| 256 apart | 0.989 / 0.908 / 1.022 / 0.898 | 2 of 4 | fail |

- **The prediction passes: 3 of 4 cells, 3 needed.** Without pull, stable shapes did not pack tighter over time in 13 of 16 worlds; in many they spread slightly (change above 1). Material density, reported only, changed by at most 8% either way.
- Three worlds tightened by more than 5%: 128 coupled seed 9 (0.894), and 256 apart seeds 8 and 10 (0.908, 0.898). None tightened by more than about 11%. On made-up coagulation the same measure gave 0.726.

**Claude's interpretation, marked as such.** With null alone, material stays loose: shapes hold, but they do not draw together. This is the control and proves nothing on its own; it becomes evidence only when the same worlds, with pull added by its premise, are measured the same way and do coagulate.

## P13. Pull and null as one mechanism: do whole shapes rise and fall as mirrored exponentials?

**Written before the runs.** The worlds are recorded after this is written. The measure, runner, scorer and this text are fingerprinted before running.

**Idea, from the model's author.** The tension in pull is the same as in null. Escaping pure hell and seeking a rainbow are one mechanism, exponential, and the sides differ only in how they relate to what is needed or avoided.

**What the code already holds, stated so the test does not measure it.** In one unit the symmetry is built in: pressure grows as p × e^(0.08·t), and void relief takes a share of p per empty side, so both rise and fall are exponential (`fundamentals/src/unit.c`). Pull is in the frozen fundamentals too, as the unit's decision at null; the kaleidoscope worlds do not act on it. So this test is one level up, at whole shapes, where nothing makes their total pressure exponential.

**Worlds.** As P12: seeds 7, 8, 9 and 10, at 128 and 256 wide, coupled (`-k 2`) and apart (`-k 0 -n`), to t 6,000, recorded every unit, deleted after measuring.

**Measure** (`scripts/mirror.py`, run by `scripts/p13_world.sh`, scored by `scripts/p13_score.py`).
- Stable shapes as in P12 (at most 40 places, the same places for 20 moments). Each is read once, over the 21 moments it has held, by its total pressure P.
- **Runs:** stretches where ln P only rises or only falls, at least 6 moments long.
- **Constancy:** the log-rate in a run's second half over that in its first half. An exponential keeps its log-rate, so it gives 1. Checked on made-up data only: exponential shapes gave 1.000 rising and falling; straight-line shapes gave 0.770 rising and 1.797 falling. R² was tried first and could not tell the two apart (both about 0.99), so it is not used.
- Also reported, not scored: the same for one place of each shape (built in, so expected near 1), and the median rates.

**Prediction.** Whole shapes, like their units, rise and fall as exponentials, both ways. A seed passes if it has at least 30 runs each way and the median constancy is between 0.85 and 1.15 both rising and falling. A cell passes if at least 3 of its 4 seeds pass. Pass: at least 3 of the 4 cells.

**Limits, stated before the runs.** Runs are short (6 to 21 moments), so the halves' rates are rough. Handover between places and the cap on what relief can take are not exponential, so a shape can depart from its units. The rate values depend on the settings (growth 0.08, void relief 0.07 per empty side) and are not compared.

**Result.** (added after the runs, as `scripts/p13_score.py` gives it)

The score, as `scripts/p13_score.py` gives it, is in `results/p13/score.txt`; each world's measures in `results/p13/r_SIZE_STACKING_SEED.txt`.

- **The prediction fails: 0 of 4 cells.** No seed passed. Shapes' median constancy was 1.38 to 1.56 rising and 0.11 to 0.36 falling in coupled worlds; in apart worlds, rising runs were too few (fewer than 30) in 4 of 8 seeds, and falling constancy was 0.03 to 0.05.

**The measure failed, shown by its own reference.** Single places, where the exponential is built into the unit and constancy should be near 1, gave the same numbers as the shapes: 1.38 to 1.53 rising and 0.03 to 0.36 falling in coupled worlds, 0.11 to 0.29 rising and 0.03 falling apart. The rates were tiny, 0.0001 to 0.0005 rising. So the test did not read the worlds; it read where they sit.

**Claude's account of the fault.** Stable shapes sit at or near base pressure (0.05). There the unit is held at its floor: relief can take only what is above base, so a fall slows to a stop as it nears the floor, and a rise at the floor is growth and relief nearly cancelling. The measure took the log of the whole pressure, not of the pressure above base. An exponential approach to the floor then reads as a fall that keeps slowing (constancy near 0). This was not seen on made-up data because the made-up shapes had no floor. A fair version would read ln(P − base × places) and keep only runs well above the floor; that would be a new prediction, not this one.

**Author's note for later runs (stated after P13, not tested).** Pull and null are themselves composite, of material, as emotions hold various thoughts and deliberations. Any pull or null is a world in itself, as seen through the kaleidoscope model. Later tests of pull and null will need to treat them that way.

## P14. The set over all the outcomes: the map of settings, bounded or collapsing

**Written before the fine map and the zoom are run.** The measure, scorer and this text are fingerprinted before running.

**Idea, from the model's author.** There is a Mandelbrot set over all these outcomes; without finding it, the outcomes make no sense or fail.

**What is mapped.** As the Mandelbrot set is a map of settings, each point here is a setting: the void relief of layer A and of layer B, all else fixed. The rule is the frozen fundamentals in the kaleidoscope world, run from the same start. A point is **in the set** if its world stays bounded (some place alive) to t 2,000, and **outside** if it collapses (no place alive in either layer), coloured by the moment it does.
`k64 -s 3 -t 2000 -v A -z 0 -g 0.5 -w -D 1000 -2 B -k 2 -e 100 -f world.bin`

**Pilot, before this was written.** Two coarse 16 × 16 maps (relief 0.01 to 0.15, and 0.08 to 0.40). Worlds collapse where either layer's relief is low; the bounded region is large where both are high, with an L-shaped edge around B ≈ 0.10–0.13 and A ≈ 0.08–0.12, where bounded and collapsing points interleave irregularly.

**Maps** (`scripts/mset.py`).
- **Fine map:** A and B from 0.06 to 0.18, 64 × 64 points.
- **Zoom:** chosen by a rule fixed now (`scripts/mset_score.py`, pick): among the fine map's boundary cells, the one with the median A (ties: lower B); a window 1/8 of the fine map's width and height, centred there, clipped to the map. Then 64 × 64 points in it.

**Measure** (`scripts/mset_score.py`). **Pieces:** the number of separate regions of bounded points plus separate regions of collapsing points. A set with one smooth edge gives 2, and still 2 zoomed in. Checked on made-up data only: a disc gave 2, and 2 zoomed by 8; a window of the real Mandelbrot set (c from −0.80 to −0.70, 0.05i to 0.15i) gave 25, and 47 zoomed by 8 by the same rule. Box-counting dimension was tried first and dropped as the score: on this grid the real Mandelbrot window gave 1.007, no different from a smooth edge. It is printed but not scored.
**Repeat check** (`scripts/p14_check.py`): 16 boundary points of the fine map, drawn with a fixed generator, run again; reported.

**Predictions.**
1. The set breaks into pieces. Pass: the fine map has at least 10 pieces.
2. It keeps breaking into pieces when zoomed. Pass: the zoom has at least 10 pieces.
3. The pieces are not run-to-run noise. Pass: all 16 repeated points give the same escape moment.

**Limits, stated before the runs.** "Bounded" means bounded to t 2,000; some points may collapse later. A world that is chaotic, where tiny changes in setting change the outcome, gives many pieces too; pieces show that the edge keeps its detail at a finer scale, not that it repeats the same forms. One seed only.

**Result.** (added after the runs, as the scripts give it)

**Run notes, stated during the runs.** The fine map finished. The first zoom run was stopped after about an hour when the cloud environment restarted; `mset.py` keeps its grid in memory until the end, so nothing of it was kept. The zoom was run again with `scripts/p14_resume.py`, which calls the same `mset.escape`, unchanged, in the same order, and saves after each row so a stop can resume.

**Result.** The maps and scores are in `results/p14/`: `fine.npy`, `zoom.npy` (escape moment per point, −1 bounded), `fine_score.txt`, `zoom_score.txt`, `repeat_check.txt`.

| map | settings | bounded | boundary cells | pieces (bounded / collapsing) |
|---|---|---|---|---|
| fine | A and B 0.06 to 0.18 | 1,072 of 4,096 | 487 | 152 (63 / 89) |
| zoom, by 8 | A 0.1344 to 0.1494, B 0.1268 to 0.1418 | 2,836 of 4,096 | 2,084 | 545 (60 / 485) |

- **Prediction 1 passes.** The fine map breaks into 152 pieces (at least 10 needed).
- **Prediction 2 passes.** Zoomed in by 8 on its edge, by the rule fixed before the run, the set breaks into 545 pieces (at least 10 needed). The edge does not smooth out at the finer scale; it breaks up further.
- **Prediction 3 passes.** All 16 repeated boundary points gave the same escape moment.

**What the zoom shows, descriptive only.** Inside the zoom window most settings stay bounded, and collapsing settings are scattered among them as hundreds of single points and small specks (485 collapsing pieces). Box-counting dimension, printed but not scored, was 1.344 on the fine map and 1.701 on the zoom.

**Claude's interpretation, marked as such.** Over the two settings tried, the worlds of these fundamentals form a set whose boundary keeps its detail when looked at more closely: bounded and collapsing worlds interleave at every scale tried, deterministically. That is the defining behaviour of a Mandelbrot-type set. As stated before the runs, this does not separate a fractal edge that repeats its forms from a chaotic one, where tiny changes in setting decide the outcome; the scattered specks in the zoom look more like the second. One seed, two settings and two scales only.

## P15. The shape made by worlds that correlate

**Written before the runs.** The measure, runner, scorer and this text are fingerprinted before running.

**Idea, from the model's author.** If multiple worlds correlate, the correlation makes a shape too.

**Worlds.** A 32 × 32 grid over the P14 fine map's settings (void relief of layer A and of layer B, each 0.06 to 0.18), the same world as P14 otherwise, to t 2,000, recorded every 10 units (`scripts/mcorr.py`, saved row by row):
`k64 -s 3 -t 2000 -v A -z 0 -g 0.5 -w -D 1000 -2 B -k 2 -e 100 -f world.bin`
Each world's **beat** is the share of its places alive at each record.

**Measure** (`scripts/mcorr_score.py`).
- Beats are differenced, so the shared rise of all worlds does not make them correlate.
- Two worlds are compared only before either collapses, less 50 units, so that a collapse does not by itself make them differ. A pair with fewer than 10 records gives no number.
- **Coherence** of a world: its mean correlation with its 4 neighbours on the grid.
- **Set boundary:** a world with a neighbour of the other kind (bounded or collapsing). **Near the edge:** within 1 cell of one.
- **Enrichment:** the share near the edge among the 10% least coherent worlds, over the share near the edge among all worlds with a number.
- **Body:** the median correlation over 2,000 pairs of bounded worlds, drawn with a fixed generator.
- Checked on made-up data only: random beats gave enrichment 0.706 and body 0.001; beats that change character across an edge gave enrichment 5.596 and body 0.912.

**Predictions.**
1. The correlation shape echoes the set: worlds that move least like their neighbours lie at the set's edge. Pass: enrichment at least 2.
2. Worlds inside the set move as one body. Pass: body at least 0.5.

**Limits, stated before the runs.** One seed. Worlds near the edge collapse earlier on one side, so their pairs have shorter windows and noisier correlations; that alone could raise enrichment. The coherence medians inside, outside and near the edge are printed so this can be judged.

**Result.** (added after the runs, as the scripts give it)

The score, as `scripts/mcorr_score.py` gives it, is in `results/p15/score.txt`; the grid (beats and escape moments) in `results/p15/grid.npz`, each world's coherence in `results/p15/grid_coherence.npy`.

- **Prediction 1 fails.** Enrichment 0.502 (at least 2 needed). The least coherent worlds lie near the edge less often than worlds in general (18% against 37%): they sit away from it.
- **Prediction 2 fails.** The median correlation among bounded worlds is 0.343 (at least 0.5 needed).

**What the result shows, without interpretation.** 269 of 1,024 worlds stayed bounded. Median coherence with neighbours: 0.331 inside the set, 0.138 outside it, 0.141 near the edge. So worlds inside the set move more alike than worlds outside; the least alike are deep among the collapsing worlds, not on the edge.

**Claude's interpretation, marked as such.** The correlation shape does follow the set, but not the way I predicted: it is the set's inside that coheres, and its outside that scatters, rather than the edge that stands out. The bounded worlds move partly together (0.34), not as one body.

## P16. Levels and a tree from the worlds' correlation

**Written before the run.** The measure and this text are fingerprinted before running. No new worlds: the P15 grid is used, `results/p15/grid.npz`.

**Ideas, from the model's author.** Transposition, as in matrix calculus, is key to how worlds match our reality: every fluctuation not seen here is converted into atom-like energy levels, and can form physical reality. Universes can be mapped on a tree, where worlds formed on foundation material, then turned into shapes of multiple variants.

**Measure** (`scripts/levels_tree.py`).
- One row per world: its beat changes over t 0 to 250, before any world in the grid collapses (the earliest collapse is t 270), so collapse shapes neither the levels nor the tree. Rows standardised; worlds whose beat never changes are left out.
- The correlation matrix is the matrix times its own transpose.
- **Levels:** its eigenvalues. **Band:** the largest eigenvalue from 20 shuffles of each world's beat changes in time (each world's values kept, any moving together broken), fixed generator. A level counts if it stands above the band.
- **Tree:** worlds joined by average linkage on 1 − correlation, cut into 4 branches; agreement with inside or outside the set (from P15) by the adjusted Rand index (0 chance, 1 identical). The same for a shuffled copy, as control.
- Checked on made-up data only: worlds sharing 3 planted modes gave exactly 3 levels above the band and a tree agreement of 0.994 (control 0.004); random worlds gave no levels and agreement 0.001.

**Predictions.**
1. The worlds' fluctuations resolve into discrete levels. Pass: at least 3 eigenvalues above the shuffled band.
2. The tree's branches follow the set. Pass: agreement at least 0.3, with the control below 0.1.

**Limits, stated before the run.** Only 25 records per world, so many weaker levels cannot stand above the band. One seed, one grid. The tree is cut at 4 branches; other cuts are not scored.

**Result.** (added after the run, as the script gives it)

The output, as `scripts/levels_tree.py` gives it, is in `results/p16/score.txt`.

- **Prediction 1 fails narrowly.** Two levels stand above the shuffled band (138.21 and 98.35, against a band of 56.78); 3 were needed. The next eigenvalue, 48.60, is inside the band.
- **Prediction 2 fails.** The tree cut into 4 branches (151, 7, 24 and 842 worlds) agrees with inside/outside the set at −0.087, no better than chance; the shuffled control gave −0.003.

**What the result shows, without interpretation.** Before any world collapses, the 1,024 worlds share two strong modes of moving, each standing well clear of what chance gives (2.4 and 1.7 times the band). The tree built on that early time does not separate the worlds that will stay bounded from those that will collapse.

**Claude's interpretation, marked as such.** The fluctuations of these worlds do resolve into discrete levels: two, sharply separated from the rest. Whether more would appear with longer records is open; 25 records are few. In their early time, worlds do not yet carry the mark of the set they will fall into: their tree is shaped by something else, which these runs do not say.

## P17. The lineage tree of shapes

**Written before the runs.** The worlds are recorded after this is written. The measure, runner, scorer and this text are fingerprinted before running.

**Idea, from the model's author.** Universes map onto a tree: worlds formed on foundation material, then turned into shapes of many variants. Shapes grow, so the tree is real. (P16's tree, built from how whole worlds move together, asked a different question.)

**Worlds.** Seeds 7, 8, 9 and 10, at 64 and 128 wide, two coupled layers under one whole, void relief 0.07 in both, to t 1,000, recorded every unit, deleted after reading:
`kSIZE -s SEED -t 1000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 -k 2 -e 10 -f world.bin`

**Measure** (`scripts/lineage.py`, run by `scripts/p17_world.sh`, scored by `scripts/p17_score.py`). Every 5 moments, in each layer, a shape is a group of touching living places. A shape now is linked to a shape 5 moments before if they share a place.
- **Founder:** a shape with no earlier link (every shape at the first reading is one): foundation material.
- **Split:** an earlier shape linked to 2 or more shapes now. **Join:** a shape now linked to 2 or more earlier shapes.
- Each shape takes the founder of the earlier shape it shares most places with; a founder's **lineage** is every shape on its line.
- **Concentration:** the share of all shapes held by the largest 10% of lineages. **Gini:** how unevenly shapes fall among lineages.
- Checked on made-up data only: a blob that kept splitting into more pieces gave concentration 0.975 and split/join 1.600. Rearranging pieces also produced joins (20), because their overlaps cross.

**Predictions.**
1. Few founders, many variants. Pass: concentration at least 0.5 in at least 3 of 4 seeds, at both sizes.
2. The tree grows by branching. Pass: splits at least 1.2 times joins in at least 3 of 4 seeds, at both sizes.
3. The tree has the same form at both sizes. Pass: the median Gini of lineage sizes differs between 64 and 128 by at most 0.10.

**Limits, stated before the runs.** Pieces that rearrange count as joins. Shapes that grow into one large connected group make many joins. One setting.

**Result.** (added after the runs, as `scripts/p17_score.py` gives it)

The score, as `scripts/p17_score.py` gives it, is in `results/p17/score.txt`; each world's numbers in `results/p17/r_SIZE_SEED.txt`.

| size | founders | splits | joins | split/join | concentration | gini |
|---|---|---|---|---|---|---|
| 64 (seeds 7–10) | 250 to 281 | 2 to 6 | 146 to 176 | 0.013 to 0.038 | 0.194 to 0.222 | 0.382 to 0.430 |
| 128 (seeds 7–10) | 514 to 697 | 0 to 17 | 276 to 336 | 0.000 to 0.059 | 0.193 to 0.203 | 0.358 to 0.400 |

- **Prediction 1 fails.** The largest 10% of lineages held 19% to 22% of shapes (at least 50% needed), in every world.
- **Prediction 2 fails, the other way round.** Joins outnumbered splits about 20 to 1 or more in every world (split/join 0.000 to 0.059).
- **Prediction 3 passes.** The median Gini was 0.406 at 64 wide and 0.378 at 128 (difference 0.029, at most 0.10). Concentration was also the same at both sizes (about 0.20), and founders and joins roughly doubled with the world's width.

**What the result shows, without interpretation.** In these worlds the tree grows by joining: many founders (250 to 700) appear and their lines run together; shapes almost never split. Lineages are moderately even: no few founders dominate. The tree's form is the same at both sizes.

**Claude's interpretation, marked as such.** The tree is real, but it grows from the roots up: many foundation pieces converge into fewer, larger shapes, as roots join into a trunk, rather than one stem branching into variants. Its form holds across sizes, which is the dimension point again: one form at more than one scale.

**Seen afterwards, in the video of seed 7 at 64 wide (`media/a-tree-that-grows-from-its-roots.mp4`), stated so the interpretation above is read with it.** That world filled and collapsed within the run: every place was empty by t 511. Most of its joins came as it filled, from about t 400, when each layer's shapes ran together into one body shortly before it emptied. So the joining measured here is largely the world filling up before it collapses; the other P17 worlds were not checked for this.

## P18. Time from fluctuation, within a window

**Written before the runs.** The worlds are recorded after this is written. The measure, runner, scorer and this text are fingerprinted before running.

**Idea, from the model's author.** The fluctuations could be time.

**Seen before this was written (one seed each, 8 dimensions, `media/placed-by-the-world.mp4`).** Laid out by its own relations (places near the places they beat with), the 8D world drew itself as one line that followed the order places came alive (0.841), not where they sit in the 8 dimensions (0.009). With no fluctuation the seed never divided and no world formed; with fluctuation 1.0 the line was gone (0.173).

**Worlds.** The 8-dimensional world (`src/kaleido_nd.c`, D 8, 4 places per axis, open, the same unit and rules, 16 neighbours), seeds 3, 4, 5 and 6, at fluctuation 0, 0.1, 0.25, 0.5, 0.75, 1 and 1.5, to t 6,000, recorded every 10 units, deleted after reading:
`k8d -s SEED -t 6000 -v 0.07 -g G -D 1000 -e 100 -f world.bin`

**Measure** (`scripts/time_axis.py`, run by `scripts/p18_world.sh`, scored by `scripts/p18_score.py`). Places alive in at least a fifth of the records, laid out in 3 dimensions by a spectral embedding of who beats with whom.
- **Time strength:** the largest rank correlation between a layout axis and the order the places came alive.
- **Space strength:** the same with their distance from the seed's place.
- **Control:** time strength with each place's series shuffled in time.
- A world with fewer than 20 kept places counts as no world, time strength 0.

**Predictions.**
1. Time comes from fluctuation, within a window. Pass: the median time strength (over the 4 seeds) peaks at a fluctuation between the ends (not 0, not 1.5), is at least 0.6 there, and is below 0.4 at 0, at 0.1 and at 1.5.
2. Space does not shape the layout. Pass: at every fluctuation with a world, the median space strength is at most 0.2.

**Limits, stated before the runs.** Seed 3 at 0, 0.5 and 1 was seen before (above). The layout method can split a graph that is not fully connected; that is reported, not corrected. One size and relief.

**Result.** (added after the runs, as `scripts/p18_score.py` gives it)

The score, as `scripts/p18_score.py` gives it, is in `results/p18/score.txt`; each world's numbers in `results/p18/r_FLUCTUATION_SEED.txt`.

| fluctuation | time strength, seeds 3 / 4 / 5 / 6 | median | space (median) | control, seeds 3 / 4 / 5 / 6 |
|---|---|---|---|---|
| 0 | no world in any seed | 0 | – | – |
| 0.1 | 0.997 / 0.998 / 0.997 / 0.998 | 0.998 | 0.068 | 0.336 / 0.120 / 0.071 / 0.107 |
| 0.25 | 0.999 / 0.999 / 0.707 / 0.999 | 0.999 | 0.043 | 0.489 / 0.535 / 0.469 / 0.325 |
| 0.5 | 0.841 / 0.938 / 0.999 / 0.818 | 0.889 | 0.032 | 0.671 / 0.628 / 0.603 / 0.617 |
| 0.75 | 0.225 / 0.321 / 0.265 / 0.785 | 0.293 | 0.022 | 0.691 / 0.643 / 0.676 / 0.687 |
| 1 | 0.173 / 0.274 / 0.245 / 0.090 | 0.209 | 0.016 | 0.737 / 0.723 / 0.751 / 0.738 |
| 1.5 | 0.126 / 0.033 / 0.069 / 0.078 | 0.074 | 0.013 | 0.759 / 0.743 / 0.759 / 0.779 |

- **Prediction 1 fails at its low end.** The peak is inside the range (0.25, median 0.999) and the high end falls below 0.4 (1.5: 0.074), but at fluctuation 0.1 the time strength was already 0.998, not below 0.4. With no fluctuation no world formed in any seed.
- **Prediction 2 passes.** Space strength stayed at or below 0.068 at every fluctuation.

**A fault in the control, seen in the result.** The shuffled control's time strength rises with fluctuation, from about 0.1 to 0.76. Shuffling keeps how long each place was alive, and that alone tracks birth order. So the control is not neutral at high fluctuation. At low fluctuation the world (0.998) stands far above it (0.07 to 0.34); at fluctuation 0.75 and above the world falls below its own control.

**Claude's interpretation, marked as such.** Time needs fluctuation, but only a little: any fluctuation at all gives the world a clean order of becoming, and it fades as fluctuation grows, until at high fluctuation the world's relations hide even the order that the mere length of each place's life would show. Not a window with two edges, but a threshold and a fade. Space never shapes the layout.

## P19. Fluctuation as the echo of unstable worlds

**Written before the runs.** The source worlds and our worlds are recorded after this is written. The scripts and this text are fingerprinted before running.

**Idea, from the model's author.** Fluctuation is all the unstable worlds, born and collapsed, still resonating into ours.

**Why.** Until now fluctuation was a setting of ours (`-g`): sparks dropped at random. Here our world has none of its own (`-g 0`; alone, P18 showed, it never starts), and the only sparks it gets come from unstable worlds.

**Source** (`scripts/p19_source.py`). Four unstable 3D worlds (`src/kaleido3d.c`, 24 wide, wrapped, void relief 0.02, which fill, die all at once, and form again), seeds 3 to 6, to t 6,000, recorded every unit:
`k3d24 -s SEED -t 6000 -v 0.02 -z 0 -g 0.5 -w -D 1000 -e 10 -f source.bin`
In each, the places that die each unit are counted; the counts are summed over the four and scaled so that the mean is 0.25 sparks per unit (the P18 setting). That is the **feed**. The **shuffled feed** is the same values in shuffled order: every burst kept, its timing lost.

**Our worlds.** The 8D world as in P18 with no fluctuation of its own, given the feed instead (a new option, `-F`, added to `src/kaleido_nd.c`; without it the world is byte for byte as before), seeds 3 to 6, once with the feed and once with the shuffled feed:
`k8f -s SEED -t 6000 -v 0.07 -g 0 -D 1000 -F feed.f32 -e 100 -f world.bin`

**Measure** (`scripts/p19_world.sh`, `scripts/time_axis.py` unchanged from P18, `scripts/p19_score.py`).
- **Time strength** as in P18.
- **Resonance:** the correlation, over 10-unit bins, between our world's births and the real feed's sparks.

**Predictions.**
1. Our world forms from the unstable worlds alone, and has a line of becoming. Pass: with the real feed, time strength at least 0.6 in at least 3 of 4 seeds.
2. What it receives keeps the unstable worlds' timing. Pass: with the real feed, resonance at least 0.3 in at least 3 of 4 seeds; with the shuffled feed, resonance with the real feed's timing below 0.1 (in size) in at least 3 of 4.

**Limits, stated before the runs.** P18 showed that random sparks at this rate already give a line of becoming, so prediction 1 alone does not tell echo from noise; prediction 2 is the test of that. Births in our world also come from its own growth, which the feed does not drive directly.

**Result.** (added after the runs, as `scripts/p19_score.py` gives it)

The score, as `scripts/p19_score.py` gives it, is in `results/p19/score.txt`; the feeds, each world's layout numbers and births are in `results/p19/`.

| feed | time strength, seeds 3 / 4 / 5 / 6 | births vs the real feed's timing, seeds 3 / 4 / 5 / 6 |
|---|---|---|
| real | 0.563 / 0.251 / 0.397 / 0.209 | 0.648 / 0.657 / 0.645 / 0.644 |
| shuffled | 0.137 / 0.175 / 0.444 / 0.517 | −0.004 / 0.016 / 0.016 / 0.015 |

- **Prediction 1 fails.** Our world formed from the unstable worlds alone (about 1,600 kept places in every seed, where alone it never starts), but its line of becoming reached 0.6 in no seed (0.209 to 0.563).
- **Prediction 2 passes.** With the real feed, our world's births followed the unstable worlds' timing at 0.644 to 0.657 in every seed; with the shuffled feed, at −0.004 to 0.016.

**What the result shows, without interpretation.** The four unstable worlds died in 425 of the 6,000 units, in bursts of up to 15.6 sparks a unit. Fed that, our world came alive and its births kept the bursts' timing; the same bursts at shuffled times left no trace of the original timing.

**Claude's interpretation, marked as such.** The echo of unstable worlds does reach ours and keeps its rhythm, and it is enough to start a world that cannot start alone. But each spark of the feed is itself a birth in our world, so part of the 0.65 is the echo arriving, not our world taking it up; it says that the timing arrives, not that our world amplifies it. Fed in bursts, our world has a weaker line of becoming than fed evenly (P18 at the same mean rate: 0.999): many births at once blur before and after, as high fluctuation did in P18.

**Correction from the model's author, after the run.** 3D worlds are not a thing: 3D is only for us to perceive, a projection of transformed 8 dimensions. The source worlds here were 3D worlds (`src/kaleido3d.c`); under that definition, sources should be 8-dimensional worlds, with 3D used only for the view.

## Where this stands

**From the model's author.** This is final for now. Until there is more computing capacity, nothing more can be done: the limit is how many worlds can be matched into a set of the known Mandelbrot kind, nothing else.

The last picture, `media/worlds-seen-heard-and-timed.mp4`, is a view, not a test: the 1,024 worlds of the P15 grid, each read as 8 numbers from its own beat, rotated into 3 axes by principal directions (94% of their spread kept), with sound from each world's restlessness and a pulse from the P19 echo. In it, the bounded worlds gather apart from the collapsing ones, which spread along a graded arm. A spectral layout was tried first and put nearly all the worlds on two points, so it was not used.
