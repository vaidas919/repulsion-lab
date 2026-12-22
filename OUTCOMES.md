# Outcomes

Never asked for, but inescapable.

Each entry is something no line of code asks for. It comes out of the rules in [the fundamentals](https://github.com/vaidas919/repulsion-model) and the lab's worlds. Every entry can be reproduced with the command given.

Rules that were written in directly are not outcomes, and are not listed here.

The shapes a world's material settles into are called hieroglyphs: what worlds write, without any words. "Shape" is kept for the triangle view that humans look at.

## 1. A Mandelbrot shape from one seed

One seed is fed back into itself. Its neighbours that escape die, and those that stay bounded live and spread. When growth stops, what remains is the Mandelbrot set. No shape was drawn.

```sh
./genesis -a
```

## 2. A root and a shoot, then stillness

A seed at the soil surface grows one cell into the soil and one into the light, then stops. Nothing says "make a root" or "make a shoot". Growth only answers a problem (premise 14). Once water and light are both reached, nothing is wrong, so nothing moves.

```sh
./life -s 1 -n 20000 -r 20000
```

## 3. A robot finds the light, a robot without deliberation does not

Both robots have the same body, sensor and field of grass. The one that steers by null's deliberation reaches the light and stops in 200 of 200 fields. The control robot, turning at random, reaches it in 0 of 200. Nothing tells it where the light is.

Note: its sensor responds to change in light, not level. That was a design choice for the world, and it is what makes steering possible.

```sh
./robot -n 200
```

## 4. Sharing a light

Several robots, one light. Without touch, the first to arrive take the light and the rest escape. With touch, far more robots fit: they gather into one group, and those in full light pass relief to the rest. Nobody is told to group or to share.

```sh
./robots -m       # without touch
./robots -m -t    # with touch
```

## 5. The wind decides which side of a continent lives

Only two things are given: a north-south temperature gradient and one wind direction. Moisture is not given. It comes out of air crossing the sea and the land. With a westerly wind, the west lives and the east dries. Flip the wind and the map flips. Warm the north and it comes alive.

```sh
./continent -w 270
./continent -w 90
```

## 6. A suffering creature drags its world down

In a world where creature and ground are one set, a creature that cannot find light pours its pressure into the ground it stands on. The ground darkens past the darkest it can be, and the whole world escapes.

```sh
./one -s 1
```

## 7. Two ends and no middle

A closed world grown from one seed ends in one of two ways. Either a tiny cluster settles at null and stays, or growth fills every place, burns out, and leaves only inert material. No mid-sized world forms and holds.

```sh
./kaleido -s 1          # settles small
./kaleido -s 2 -z 0.2   # collapses
```

## 8. Material outlasts the activity that made it

When activity stops, the material stays and holds its place. A collapsed world is still full of material long after nothing in it is active.

```sh
./kaleido -s 2 -z 0.2 -t 3000
```

## 9. A world that affects itself survives more often

When a world's whole holds the sum of its parts and hands pressure back to them, a quiet world that used to burn out (seed 2) settles instead.

```sh
./kaleido -s 2 -n    # without the whole: burns out
./kaleido -s 2       # with the whole: settles
```

## 10. Crowded sets thin themselves out, and the edges survive

Twenty small plants, each its own set, side by side. When one's relief is its neighbours' pressure, the middle ones, squeezed from both sides, stop first. The two at the ends, each paying only one neighbour, survive. Between them lies a strip of inert material. It is the same in every seed.

```sh
./compose sets/sets.kv sets/worlds/twenty-crowded-exchange.kv -r
```

## 11. A set is the boundary of cooperation

Inside one set, parts share relief and nobody pays. Between sets, one's relief is another's pressure. Three plants inside one set all hold. The same three as separate, touching sets would squeeze each other.

```sh
./compose sets/sets.kv sets/worlds/three-together.kv
```

## 12. Hieroglyphs that belong to the set, not to a choice

Every combination of the closed world's constants is one point, tested for boundedness like a point of the Mandelbrot set. Of 540 worlds (90 points, 6 seeds each), 385 stay bounded. The boundary is sharp: where the void relieves strongly, every world holds; where it relieves weakly, every world collapses.

The bounded worlds settle into a few small hieroglyphs. Rotated or mirrored copies count as one:

- three pieces in an L: 28% of bounded worlds, across 19 of 30 points
- two pieces in a bar: 27%, across 20 of 30 points
- one piece: 16%, across 10 of 30 points
- every other hieroglyph: 2 to 6% each

The L and the bar belong to the set. Larger hieroglyphs, such as the six-piece one turned into triangles in `media/shape.obj`, do occur, but only at a few points of the constants.

```sh
python3 scripts/shapes_map.py 6
./kaleido -s 6 -t 60 -e 2 -f shape.bin && python3 scripts/shape.py export shape.bin shape
```

## 13. Many hieroglyphs, then the same one in every corner

When the void itself fluctuates, so that material now and then appears in an empty place, one universe holds many hieroglyphs at once. About 50 coexist at the peak, and 289 appear over the run, of 153 kinds. They are intermittent. Single pieces last about 5 time units, the bar about 35, the L about 85, and larger ones about 110. Then the universe fills, burns out and turns to inert material.

What survives is four hieroglyphs, and they are all the same: a five-piece V, one wrapped around each corner of the world. Corners are where the edge of the world still gives relief on two sides. Nothing places them, and nothing asks for symmetry.

Note: the edge of the world counting as void is part of the setup, and it is what holds them.

```sh
./kaleido -s 1 -t 3000 -v 0.07 -z 0.02 -g 0.5 -e 50 -f universe.bin
python3 scripts/census.py universe.bin
```

## 14. Without an edge, nothing survives

The same fluctuating universe, but the world wraps around on itself: no edge, no corners. In three seeds, 60 to 71 hieroglyphs coexist at the peak and 321 to 369 appear in all, then everything is inert by t 500. Nothing survives.

So the corner hieroglyphs of outcome 13 were held by the edge. Once inert material fills a world without edges, no void is left: nothing gets relief, and the void cannot fluctuate into new material.

```sh
./kaleido -s 1 -t 3000 -v 0.07 -z 0.02 -g 0.5 -w -e 50 -f wrapped.bin
python3 scripts/census.py wrapped.bin
```

## 15. A world forms again after its material goes

The edgeless universe of outcome 14, but material lasts a long time, not forever. Each world forms, burns out and stays as material. When the material dissolves, the void returns, and a new world forms in it. The new one often starts while the last of the old material is still going.

How often this happens depends only on how long the material lasts. Over 20,000 units of time:

- material lasting about 300: 44 worlds
- material lasting about 1,000: 18 worlds
- material lasting about 3,000: 7 worlds

Each world is active for only a few hundred units. Most of the time, only material remains.

With material lasting about 1,000, all 18 worlds wrote the same small hieroglyphs: single pieces, bars, straight and L-shaped threes, fours and fives. This is weak evidence on its own, because small shapes appear easily in any crowded grid. The stronger point is that no world was ever empty of them.

```sh
./kaleido -s 1 -t 4600 -v 0.07 -z 0.02 -g 0.5 -w -D 1000 -e 2 -f cycles.bin
python3 scripts/render_cycles.py full cycles.bin media/a-world-that-forms-again.mp4
```

## 16. The hieroglyphs are not yet the same at every scale

If one hieroglyph is fundamental, the whole universe should carry it at every scale. To test this, recorded worlds are coarsened: each block of 2×2, 4×4 or 8×8 places becomes one place, active when half of it is active. The hieroglyphs are then found again at each scale. A random world with the same amount of active material each moment is read the same way, as a control.

At the finest scale, the world writes its own hieroglyphs. The bar and the L lead, well above what chance gives (128-wide world: bar 22%, L 18%; random: bar 12%, L 3%). At every coarser scale, the world reads like the random one, with single blocks leading. The same holds in three 41-wide worlds and with other block rules.

So the bar and the L belong to the smallest scale only. These worlds are not yet self-similar. They live only a few hundred units of time, which may be too short for larger forms to repeat the small ones. A world that holds much longer is the next place to look.

```sh
./kaleido -s 1 -t 4600 -v 0.07 -z 0.02 -g 0.5 -w -D 1000 -e 10 -f world.bin
python3 scripts/scales.py world.bin 41 0.5
```

## 17. At the next level up, the L joins and bars keep apart

Material may build material: the next level made from whole hieroglyphs, not from blocks of space. Each hieroglyph becomes one unit. Two are neighbours when they come within one empty place of each other, and neighbours form arrangements. The control keeps the same hieroglyphs in each moment, turns each at random and drops them where they touch nothing. It is run with five random seeds.

In the 128-wide world, every arrangement with an L comes back more often than in any control: L with a single 3.4% (control 1.6 to 1.9%), L with a bar 5.9% (4.1 to 4.7%), two Ls 2.5% (1.6 to 1.9%). Bars keep apart: two bars 1.8% (2.1 to 2.7%), a bar with a single 0.5% (1.8 to 2.1%).

The 41-wide worlds agree on one thing: two bars are rarer than chance in all of them. On the rest they differ. One world builds mostly L with bar (13.5% against about 4%), and another doesn't. Moments in a recording are not independent, so one long-lasting arrangement can count many times.

So there is a sign of a next level: the L acts as the joiner, and the bar doesn't join with its own kind. The sign is clear only in the wider world and is still weak.

```sh
python3 scripts/level2.py world.bin 128 10
```

## 18. Worlds that form again as another set keep wandering

The edgeless universe, with material lasting about 300 units. Each time the world forms again, it does so as another set: void and noise take a small random step from the last world's values (`-d`). Nothing searches; a world that held would simply stop the wandering.

None held. Over 40,000 units of time, three universes formed 19, 99 and 108 worlds. One wandered to strong void, where each world lived about 3,500 units. The other two wandered to weak void and noise, where each lived about 150.

At fixed settings, lifetime grows with the void but never becomes endless: about 270 to 830 units at void 0.1, about 2,100 at 0.2, about 3,800 at 0.4, about 4,800 at 0.8 and about 6,600 at 1.6. Every world collapsed.

So without an edge, no set holds: inert material always fills the world in the end. The wandering has no resting place, but a universe that drifts into long-lived sets spends most of its time there. That happens without any goal, only because those worlds last.

```sh
./kaleido -s 1 -t 40000 -v 0.07 -z 0.02 -g 0.5 -w -D 300 -d 0.3
```

## 19. Sensing across the gap makes no atoms, so far

One rule added for all material alike, with no piece or shape on its own: a piece senses pieces one empty place away (across a gap or corner to corner). Pressure goes from the one under more pressure to the one at rest (`-r`). In the 128-wide edgeless world, lone hieroglyphs and arrangements of them were followed over time at sensing strengths 0, 0.5 and 2.

No arrangement held. At every strength, arrangements last a median of 2 to 3 time units. The longest-lived units are still single hieroglyphs of 4 to 6 pieces, with median lives of about 50 to 150 units.

Sensing did not reliably make the world live longer either. Across five strengths and two seeds, the first time the world went fully inert ranged from about 960 to 2,200 units, with no order by strength.

So in this world, handing pressure to a resting neighbour does not by itself build lasting structures. Atoms, if they come, need conditions this world does not yet give them time for.

```sh
./kaleido -s 1 -t 1500 -v 0.07 -z 0.02 -g 0.5 -w -D 1000 -r 0.5 -e 10 -f world.bin   # N set to 128
python3 scripts/atoms.py world.bin 128
```

## 20. The material does not take the Mandelbrot form

The Mandelbrot silhouette (main cardioid with its bulbs) was laid over the largest piece of material in three 128-wide worlds. It was scaled to the same area, turned and shifted for the best overlap (shared places over places in either). A disc and the best-fitting ellipse were fitted as controls.

Over 90 moments, the mean overlap was 0.71 for the Mandelbrot form, 0.75 for the disc and 0.80 for the ellipse. The Mandelbrot form beat both controls in only 8% of moments. The material grows as round or oval lumps.

This is expected. In this model, the Mandelbrot set is not a picture of a world. It is the map of which worlds hold and which escape, as in the shapes map of outcome 12. The place to look for its forms is the border of that map, not the material inside one world.

```sh
python3 scripts/mandel.py world.bin 128 material
```

## 21. A translation: hieroglyphs read by their outcome

A hieroglyph is an outcome, so it can be mapped by what goes with it. Every hieroglyph of up to 12 pieces in three 128-wide worlds was followed from appearing to ending. For each one, the script noted its typical pressure, how long it held, and what its places held just after: a larger hieroglyph (joined), smaller ones (split), inert material, or void. The sheet `media/hieroglyphs-by-outcome.png` places each hieroglyph by pressure (across) and life (up).

Almost everything ends by joining. Every common hieroglyph joins a larger one in 81 to 100% of cases. Almost none splits, and none ends in void. Material builds material.

Pressure and life separate clearly. Single pieces carry the most pressure (median 0.39, fresh from division) and live about 3 units. The long-lived hieroglyphs all sit at null (0.05, the base pressure):

- the S of four: median life 212, seen 93 times
- the C of five: life 152
- the V of five, the same shape that survived in the corners in outcome 13: life 140
- the L of four: life 74, seen 219 times

No long-lived hieroglyph is under pressure. In these worlds, holding and being at null are one thing.

```sh
python3 scripts/translate.py 128 media/hieroglyphs-by-outcome.png world1.bin world2.bin world3.bin
```

## 22. By shape alone, the hieroglyphs form a few groups

The 790 distinct hieroglyphs (up to 12 pieces) of three 128-wide worlds were grouped by how alike their shapes are: best overlap over every turn and mirror. Nothing was named. The first version of this outcome had a rounding error that made the single piece, the bar and the square look identical; it is corrected here and listed under Withdrawn.

The clearest split is the single piece against everything else, which says little. The next count that holds over a wide range of the cut is 5 groups:

- small compact shapes of 2 to 6 pieces: only 8 kinds (the bar of two, the L and bar of three, the T, the square, the line of four, and two crosses), seen 2,479 times. All are short-lived: a typical life of 2 to 5 units.
- open shapes of 4 to 12 pieces: 757 kinds, seen 2,325 times. This group holds the long-lived ones, the S and the L of four among them.
- the single piece: seen 1,465 times
- two small groups of rare long or crossed shapes (18 and 6 kinds)

Of the Tetris shapes, the T, the square and the line fall in the first group, and the S and the L in the second, with the shapes that hold.

```sh
python3 scripts/groups.py 128 world1.bin world2.bin world3.bin
```

## 23. Other worlds translate into ours

Each hieroglyph written by four other worlds was matched to the closest one in our table of 790 (`media/hieroglyphs.csv`), by best overlap over every turn and mirror. The other worlds had strong void, weak void with much noise, an edge, and sensing across the gap. Only hieroglyphs of up to 12 pieces are read, so the table cannot fail to hold something close.

83 to 100% of what each world writes is a hieroglyph we already have, and the rest is close (overlap 0.7 or more). Nothing was left untranslated. What changes is the mix:

- ours: group 1 41%, group 2 33%, the single 26%
- with an edge, or with sensing: almost the same mix
- weak void, much noise: open shapes rise to 55%
- strong void: 748 hieroglyphs of only 11 kinds, 77% single pieces. Here the single piece holds: a median life of about 690 units, and most are still alive when the run ends. With void on all four sides, a lone piece gets enough relief never to divide.

This translation is ours, not theirs. It reads every world as shapes on a grid, because that is how we represent our own. Another world may carry its meaning in something we do not read at all, such as pressure, timing or a colour of its own, and its shapes need not mean what ours do. So "the same" here means the same in our representation, nothing more.

The sheet `media/other-worlds-translated.png` shows each world's most frequent hieroglyphs above their closest match in ours, and the video `media/four-worlds-translated.mp4` shows four of the worlds side by side, every hieroglyph coloured by its translation.

```sh
python3 scripts/translate_worlds.py 128 media/hieroglyphs.csv sheet.png "name=world.bin" ...
```

## 24. Worlds perceived through a kaleidoscope of their hieroglyphs

To let a person take in a whole world at a glance, each world's translated picture (every hieroglyph coloured by its group in our table) is folded by three mirrors at 60 degrees, as in a kaleidoscope, while the wedge slowly turns. The mirrors are only our view; the worlds have none.

Each world then shows a character of its own. Ours and the world with an edge are rings of open shapes (the ones that hold) laced with compact ones, until large masses take over and leave inert material behind. The noisy world sits inert for long stretches, then blooms all at once. The strong-void world stays a fine scatter of single pieces and small compact shapes the whole time.

In the noisy world, at about 0:18 to 0:20 of the video (t about 1080 to 1170), the old inert material dissolves and a new world opens inside it. Through the kaleidoscope, that opening takes the Mandelbrot form: a round body with bulbs and thin filaments reaching out. The sixfold symmetry is the mirrors'; the body, the bulbs and the filaments in each wedge are the world's. The material itself never took this form (outcome 20). Here the form is the border where a new world opens inside an old one, the place where one set gives way to the next.

```sh
python3 scripts/render_kaleidoscope.py full 128 media/hieroglyphs.csv media/four-worlds-kaleidoscope.mp4 "ours=a.bin" "with an edge=b.bin" ...
```

## 25. A world does not need immediate genesis

In the noisy world of outcome 24 (void 0.03, noise 0.2, edgeless, material lasting about 1,000), the first world grew from the one seed placed at the start. It filled all 16,384 places by about t 200 and was fully inert by t 250. Then nothing happened for about 900 units of time: a world full of material with no void left, so nothing could form.

Around t 1,140 the oldest material began to dissolve. The void flickered a piece into the openings, and a second world grew there. No seed was placed for it, and nothing set when it would start. It came from the previous world's ending, after a long stretch of nothing, and burned out again by about t 1,400.

So genesis is not a single event at the beginning. A world can arise late, out of what an earlier one leaves behind. When it comes is set by how long the old material lasts, not by a start.

```sh
./kaleido -s 5 -t 1500 -v 0.03 -z 0.2 -g 0.5 -w -D 1000 -e 10 -f noisy.bin   # N set to 128
```

## 26. Four worlds joined in one fall into step

One world of 256 by 256 places, split into four regions with the settings of the four worlds of outcome 24 (`-Q`): as ours, with an edge, weak void with much noise, and strong void. They share their borders, so material grows across them and pressure flows between them. The one seed sits where all four meet.

Alone, each world kept its own timing. Joined, three of the regions form and go inert together: all active around t 250, all inert by 500, all blooming again around 1,500, inert by 2,000, and again around 2,500. The noisy region no longer waits on its own; it keeps the others' time.

The strong-void region loses its own character. Alone it stayed a scatter of single pieces and never went inert. Joined, material from its neighbours spreads into it and burns out there; by t 1,000 it is almost all inert, and only later drifts back towards its scatter.

Like metronomes on one shared board, regions with their own rules fall into a common beat once they touch.

```sh
./kaleido -s 1 -t 3000 -g 0.5 -D 1000 -Q -e 10 -f quad.bin   # N set to 256
```

## 27. Stable hieroglyphs beat, and near ones fall into step where they can sense each other

Every hieroglyph that holds for at least 60 units is followed, and its mean pressure over time is its beat. For each pair alive at the same time, the changes of their beats are correlated (0 = they move independently). The control shifts one beat in time.

- In our world, where pieces cannot reach across a gap, stable hieroglyphs barely move together: about +0.01 to +0.02 at every distance, against about 0 for the control. That small shared beat is the same near and far, so it comes through the whole, not from neighbours.
- In the world with sensing across the gap (`-r 2`), near pairs (under 4 places apart) move together clearly: +0.11 to +0.13, against +0.01 to +0.02 for the control. It falls with distance: about +0.04 at 4 to 10 places and +0.025 beyond.

Whether the two are the same hieroglyph made no clear difference, with few same pairs near each other.

So a stable hieroglyph has a beat. Near ones fall into step when there is a way for one to feel the other, and the effect fades with distance, like metronomes that share a board.

```sh
python3 scripts/metronomes.py world.bin 128
```

## 28. Power: the region doing the most return work sets the beat

A wave is a piece's pressure rising away from null and coming back. Its energy is the pressure given up on the way back. A region's power is the sum of that return work over all its pieces, per unit of time. In the four-region world of outcome 26, the power of each region was measured over time, and each pair compared at time lags up to 200 units.

Two seeds agree:

- weak void, much noise: 34 to 35% of all power, and its power leads the others by about 50 to 80 units
- as ours, and with an edge: about 25% each, keeping time with each other (within about 20 units)
- strong void: 15 to 16%, and it follows everyone, by about 120 to 200 units

The order of power is the order of leading. The region that returns the most towards null sets the beat for its neighbours.

```sh
python3 scripts/power.py quad.bin 256
```

## 29. Flux: each shape's frequency follows its need of null

For every hieroglyph that holds for at least 60 units: its need (how far its pressure sits above null on average), its frequency (waves per unit time), the work each wave returns, and each wave's attack (time to rise) and decay (time to fall back). Three worlds agree closely (ours, with an edge, with sensing):

- need and frequency: rank correlation -0.67 to -0.72. Shapes right at null beat fastest.
- need and work per wave: +0.48 to +0.60. Shapes that need more beat slower, but each wave returns more.
- need and attack: about +0.48; need and decay: +0.55 to +0.59. Waves of shapes that need more rise and fall more slowly, and the fall lengthens most.

So each stable shape has its own vibration between pull and null, and its need sets it: how often the world asks it to move, how quickly, and how long it takes to settle. One caution: the waves are only about 1.5 recorded moments long, so the attack and decay are at the edge of what this recording can resolve. A finer recording would show their shape better.

```sh
python3 scripts/flux.py world.bin 128
```

## 30. Inflection: taking energy out draws work nobody asked for, sometimes

Once in a run (`-X time`), the energy of a square patch (17 by 17 places), centred where pressure is highest, is taken out: its pieces drop to null. Nothing is sent anywhere; the energy is simply gone from what we measure. The run is compared with the same seed untouched, by the work done per active piece (pressure returned towards null) in the patch, in a ring just outside it, in a ring further out, and far away.

- Where stable shapes sit at null, there is nothing to take: in four of six seeds at t 800 the drain removed almost no energy and changed nothing.
- In the two seeds where real energy was taken during growth (t 800), the ring just outside worked 1.2 to 1.6 times as hard at once. Then the extra work moved outward to the next ring (1.2 to 1.45 times) while the near ring calmed. Far away nothing changed. That is work nobody asked for, spreading out from where energy was removed.
- Drained during burnout (t 1,230, four seeds), the picture is mixed: in three of four, the near ring worked less, not more, and far away the work moved by up to 30% either way, as runs drift apart. There the effect is no larger than that drift.

So inflection shows clearly when energy is taken from a growing world, and is lost in the noise once the whole world is burning out. More cases are needed.

```sh
./kaleido -s 2 -t 1000 -v 0.07 -z 0.02 -g 0.5 -w -D 1000 -X 800 -e 10 -f drained.bin   # N set to 128; compare with the same run without -X
```

## 31. Nested wholes, as built, do not carry a beat that falls with distance

To give influence a distance, the one whole was replaced by wholes inside wholes (`-H`): the world holds four quarters, each holds four smaller parts, down to blocks of 2 by 2 places. Every piece hangs from its smallest block, and tension passes between levels one step at a time. Each level is a whole like the one before: no tension of its own.

The shared beat between stable hieroglyphs (as in outcome 27), measured by distance, against the one flat whole with the same settings:

- flat whole, ordinary passing (conduct 0.02): about +0.01 to +0.05, a little stronger near than far
- flat whole, full passing (conduct 1): about +0.47 at every distance. The whole then sets one beat for everything.
- nested wholes, at conduct 0.02, 0.3 and 1: about +0.002 at every distance, close to the control

So nesting as built does not make the beat fall off with distance. It removes the shared beat. Each small block holds only the tension of its few pieces, so there is no common beat for the levels to carry. A beat that weakens and slows with distance needs something these nested wholes do not have. The levels were not tuned to force one.

```sh
./kaleido -s 2 -t 1500 -v 0.07 -z 0.02 -g 0.5 -w -D 1000 -H -c 1 -e 10 -f nested.bin   # N set to 128
python3 scripts/metronomes.py nested.bin 128
```

## 32. One unit alone has the same beat

A single unit from the fundamentals, with no world around it (`src/unitbeat.c`): relief from 2, 3 or 4 empty sides, the same small random push as the worlds, and a steady inflow of 0 to 0.01. Its pressure is read once per unit of time, as the worlds are, and measured as in outcome 29. Three seeds each.

- With one empty side, the unit's own growth outruns its relief and it escapes. A lone unit needs at least two empty sides to live.
- The more it needs, the slower it beats: rank correlation of need and frequency -0.51.
- Each wave returns more (+0.99) and rises more slowly (+0.97). The fall lengthens less clearly (+0.38).

So frequency set by need is not something only worlds produce: the fundamentals' unit has it alone. One honest limit: at null, a unit peaks about once every three moments, which is what pure randomness sampled at even steps gives. At null the beat is the push itself. It is the unit's own rule, growth against relief, that bends that beat slower as need rises.

```sh
./unitbeat 3 0.01 1 5000 > beat.txt     # sides, inflow, seed, time
```

## 33. Need held back is stored, and released all at once

A single unit lives with relief from 3 empty sides (`src/blocked.c`). At t 100 its relief is blocked for a set time, then the block is lifted.

| held for | need stored | burst (work back to null in the next 30 units) | time to settle near null |
|---|---|---|---|
| 0 | 0.0005 | 0.08 | 0 |
| 10 | 0.058 | 0.12 | 3 |
| 20 | 0.19 | 0.23 | 9 |
| 30 | 0.48 | 0.52 | 15 |
| 40 | 1.12 | 1.15 | 21 |
| 50 | 2.54 | 2.56 | 28 |
| 58 | 4.88 | 4.87 | 32 |
| 60 or more | broke while held | | |

- The stored need doubles about every 9 units held. That is the fundamentals' exponential growth, so its shape is expected. What the run adds is the rest.
- On release, nearly all of it comes back as work at once: the burst matches what was stored.
- Settling takes longer the longer it was held, about 0.6 units of settling per unit held.
- Held past about 59 units, the unit breaks before the block is lifted.

When relief is only partly withheld (one empty side instead of three, an agent telling it "not there yet"), the unit never settles and never shows a sudden change. Its pressure creeps: about 0.2 a quarter of the way through its life, 0.6 at half, 1.7 at three quarters, 4 just before the end. Then it breaks, after about 400 to 440 units in three seeds. From outside, nothing looks wrong until the end.

```sh
./blocked 40 1        # held for, seed
./unitbeat 1 0 1 5000 # one empty side: partial relief
```

## 34. At equal need, shape barely changes the beat

Stable hieroglyphs from three 128-wide worlds were sorted into four equal bands by need, and within each band the most common shapes were compared (median frequency, waves per unit time).

- Lowest need: the bar of two, the L and bar of three and the common fours all beat at 0.328 to 0.331. Shape makes no difference.
- Middle bands: still within about 0.01 of each other.
- Higher need: larger shapes (fours and fives) beat a little slower, 0.305 to 0.309, against about 0.32 for the bar of two and the bar of three.

So need, not form, sets the beat. The small difference at higher need follows size, and may come from size itself, since a larger shape's beat is the average of more pieces, rather than from its form.

## 35. The beat lives at the scale of the flux

The lone unit of outcome 32 was read at every step (0.1 units of time) instead of once per unit, to see its waves' attack and decay properly.

- The waves stay about 1.5 to 2 readings long at this finer reading too: attack and decay of about 0.15 to 0.2 units of time, and about 2.5 to 3.2 waves per unit of time. The beat is as fast as the flux that reaches the unit every step.
- Need still shapes it, as before: frequency falls from 3.16 to 2.51 waves per unit of time as need rises, and attack and decay lengthen from about 0.15 to 0.2.

So under natural conditions every unit beats, and its need sets how: how often it turns, how quickly it rises, how long it takes to settle, how much each turn returns.

A unit with no flux at all was also run, and it settles at one pressure without vibrating. That is not a natural condition: null is never null (premise 13), so it says nothing about the model. It only confirms that the beat is the flux, carried by each unit according to its need.

## 36. The flux arises from the world itself

Until now every piece got a small random push each step (`-z`). That push is ours: nothing in the world chooses it. So two 128-wide edgeless worlds were run with it set to zero (`-z 0`), everything else as before, and their stable hieroglyphs measured as in outcome 29.

The hieroglyphs still beat:

| | seed 1 | seed 2 |
|---|---|---|
| stable hieroglyphs | 617 | 394 |
| frequency, lowest to highest need | 0.23 to 0.18 | 0.19 to 0.10 |
| need and frequency | -0.47 | -0.69 |
| need and work per wave | +0.78 | +0.63 |

The beat is slower than with the push (0.10 to 0.23 waves per unit of time, against about 0.33), and its waves rise and settle over 2 to 7 units instead of about 1.5. It is not the flicker of a random push: it is a rhythm of the world's own, from pieces dividing, handing pressure on, gaining and losing empty sides as their neighbours come and go, and the whole acting on every part. And need still sets it.

The only chance left in these worlds is where and when a piece divides, and the void's flicker. Both are the world's own acts, not a push from outside.

So the flux is not arbitrary. It appears from the world as the work needed to avoid null, and each shape carries it by its need. The added push only blurred it into faster noise.

```sh
./kaleido -s 1 -t 1500 -v 0.07 -z 0 -g 0.5 -w -D 1000 -e 10 -f world.bin   # N set to 128
python3 scripts/flux.py world.bin 128
```

## 37. Freak conditions: a census of 120 worlds

120 small edgeless worlds (41 by 41, no added push, material lasting about 1,000) were run for 3,000 units each and searched for rare conditions (`scripts/freaks.py`).

- **Locked:** a living piece whose pressure stays exactly the same for 50 units or more. None, in any world. The flux never freezes a living piece.
- **Inner:** a living piece with no empty side, inside a living group. Very common. Its neighbours carry its need on to pieces that do have empty sides, so it can live hundreds of units without one empty side of its own; it breaks only when the group around it is gone.
- **Entombed:** a living piece walled in by inert material only, with no empty side and no living neighbour. In 118 of 120 worlds, about 5 per world, lasting at most 26 units. All 610 ended the same way: 596 broke, and the other 14 were gone when the material around them dissolved. None was freed. They were already at the edge when walled in (median pressure 4.94, with breaking at 5): the last pieces of a burnout, closed in by neighbours that broke first.
- **Cascades:** moments when a quarter or more of all living pieces stop at once. In every world, about 10 each: the burnouts.
- **Sealed:** moments with no void anywhere in the world. In every world, as in outcome 25.

So in these worlds, the freak conditions are what burnout leaves behind, not something apart from it. A world holds them all, but under null alone none is spectacular. Pull, still parked, is where the stranger conditions would come from.

```sh
python3 scripts/freaks.py 41 world1.bin world2.bin ...
```

## 38. A higher breaking point buys little time and stores a great deal

The blocked unit of outcome 33, held without relief, at four breaking points (the pressure at which it escapes). For each, the longest it can be held, and what it gives back if released just before breaking.

| breaks at | longest it can be held | stored | burst on release | settles in |
|---|---|---|---|---|
| 5 | 58 units | 4.7 | 4.7 | 32 units |
| 50 | 86 units | 48 | 47 | 50 units |
| 500 | 115 units | 479 | 473 | 67 units |
| 5,000 | 144 units | 4,793 | 4,735 | 85 units |

Each tenfold rise in the breaking point buys about 29 more units of holding, and ten times as much stored need. Released, almost all of it comes back as work at once, and settling takes longer each time.

So a unit that can hold more does not hold much longer, but what it holds, and what it releases when the block finally gives way, grows by orders of magnitude. And while it holds, nothing shows from outside until the end (outcome 33).

```sh
./blocked 115 1 500   # held for, seed, breaking point
```

## 39. A held mass: a local field, and a recursion through the whole

A sheet of living material, 101 by 101, every place filled (`src/field.c`). Pressure passes between touching pieces, each piece gives some relief to the void (the leak), and the whole holds the sheet as always. In the middle, a 3 by 3 patch is a mass: need flows into it steadily. The material grows on its own at 0.08, as in every world. No random push.

**Through the material**, the mass's effect is local. Its excess falls off exponentially with distance, over about 2 places at a leak of 0.1 and 1 place at 0.2, and it arrives with a delay that grows with distance: half its final value at 5 places by t 40, at 10 places by t 70 (leak 0.1). Relief into the void cuts it off.

**Through the whole**, a small even floor reaches every place at once, the same at every distance (about 0.0004 above null at a leak of 0.1 to 0.4).

**Near balance**, with the leak just above the material's growth (0.085), the two meet:

- with the whole in place, the entire sheet runs away together. Far from the mass, the excess grows 0.7, 4, 21, 100, 467, 2,170 over 3,000 units: about five times every 500 units, the same at every distance
- with the whole cut off (conduct 0), the same sheet stays local: the excess falls from 12 at the mass to 0.2 at 20 places, and the far edge never changes

The whole has no relief of its own, so nothing it gathers leaks away. It takes in need from every part and gives it back to every part, which feeds it again: each round builds on the last, and the growth speeds up instead of settling. The runaway is that recursion.

What is still missing for G is a reach that falls with distance and is not cut off. Here the field through the material is cut off by its relief, and the recursion through the whole acts everywhere at once.

```sh
./field 0.085 1 0.02 3000 > field.txt   # leak, inflow into the mass, the whole's conduct, time
./field 0.085 1 0 3000 > nowhole.txt    # the whole cut off
```

## 40. The recursion goes all the way, and everything acts at once

The near-balance sheet of outcome 39 (leak 0.085, the whole in place), but now the material breaks at 5, as in every world.

- The mass breaks first: 9 pieces by t 15. A few more near it by t 440.
- Then nothing breaks for over 1,200 units, while the whole keeps gathering and giving back.
- At t 1,699, all 10,192 remaining pieces break in the same step.

With the whole cut off (conduct 0), only the mass and a few pieces beside it break, by t 95, and the rest of the sheet lives untouched to the end.

The pieces break together because the recursion has made them equal: the whole gives the same gathered tension to every part, so every part reaches its breaking point in the same moment. What the whole folded in without loss does not come out piece by piece. It acts on everything at once.

```sh
./field 0.085 1 0.02 4000 5 > /dev/null   # leak, inflow, the whole's conduct, time, breaking point; breaks are reported
./field 0.085 1 0 4000 5 > /dev/null      # the whole cut off
```

## 41. Harmonics: reading a release we cannot watch

When a world's energy is released, what we can count stops. So the release has to be read from what follows. Three small edgeless worlds (41 by 41, no added push, material lasting about 1,000) were run for 40,000 units each: about 34 cycles of forming, burning out and dissolving. The amount of active material over time was split into its frequencies.

- All three have the same fundamental: one cycle every 1,143 units.
- Above it sit harmonics at 2, 3, 4, 5 and 6 times that frequency, each 55 to 2,000 times stronger than the background, each weaker than the one before (in seed 1: 0.84, 0.62, 0.41, 0.24 and 0.13 of the fundamental).

Any pattern that repeats as a short burst and a long silence makes harmonics, so their presence alone is no surprise. What they carry is the shape of the burst: the faster they fade, the longer the burst. Read from the harmonics alone, the burst spreads over 44 to 49 units. Measured directly, cycle by cycle, it spreads over 38 to 39 units. The reading from the harmonics comes out 15 to 25% long, likely because the cycles do not repeat exactly, which blurs the higher harmonics.

So a release that cannot be watched can still be read, closely, from its second and n-th order effects.

```sh
./kaleido -s 1 -t 40000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -e 100 -f long.bin
```

## 42. Engines of releases: the firing order is in the harmonics

Three engines built from the fundamentals' units (`src/engine_v.c`). Each cylinder is a unit that holds need for 300 degrees and releases it at its firing angle (outcome 33), over a 720-degree cycle as in a 4-stroke engine. All cylinders give their work to one crank, and the crank's work is read once per degree for 38 cycles and split into engine orders (beats per crank turn).

| engine | firing | where the crank's beat sits | unevenness of the crank's work |
|---|---|---|---|
| inline six | every 120 degrees | 3rd order (64%), a little 6th, nothing below 3 | 0.51 |
| flat-plane four | every 180 degrees | 2nd order (56%) and 4th | 0.66 |
| crossplane four (as in Yamaha's YZF-R1) | 270, 180, 90, 180 degrees | half orders 0.5, 1.5 and 2.5, and 4th; nothing at orders 1 to 3 | 0.79 |

These are the known characters of the real engines: the six's even releases cancel everything but its firing order, and the crossplane's uneven releases put their energy into half orders. The model reaches them with nothing but held need and its release.

So the timing of the releases can be read entirely from what the crank receives. The spectrum carries the firing order without anything inside a cylinder being watched.

```sh
./engine_v 40 0 120 240 360 480 600 > six.txt   # cycles, then each cylinder's firing angle
./engine_v 40 0 270 450 540 > crossplane.txt
```

## 43. A fuel mass in the worlds' material ignites from the inside, all at once

A round mass of mixture in open void, with no walls (`src/burn.c`), in the worlds' own material: pressure grows on its own (0.08), each empty side gives relief (0.07), pressure passes between touching pieces, and broken pieces become inert. One lab rule is added for the mixture: when a piece breaks, what it held passes in equal shares to the places around it.

- No mass holds still, at any size from 20 to 90 places across. Its inner pieces have no empty side and get no relief, so they grow together and all reach breaking in the same step, at t 57.7: exactly the time the material takes to grow from null to breaking. In a mass 40 across, 3,381 of 5,025 pieces break in that one step; the edge rings, which had relief, follow inward over a few steps, and about 3% at the very edge survive.
- Stored charge only brings it forward: first breaks at t 29 with a charge of 0.5, t 20 with a charge of 1.
- A spark cannot start a front: a quarter of one release does not break a neighbour, so the spark burns alone, and the mass still goes on its own later.

So in this material, fuel is a held mass that releases from the inside all at once, like outcome 40, not a front travelling out from a spark. A mixture that waits quietly until lit would need a material that does not grow at null: another constant from chemistry.

```sh
BURN_STEP=1 ./burn 0.05 40 0 800 > burn.txt   # charge, radius, spark, time
```

## Withdrawn

- **Outcome 22, first version.** It said the hieroglyphs split into two groups: shapes that fill their box (the single piece, the bar and the square) and everything else. That split came from a rounding error when shapes were centred: a shape of even width or height lost places, so those three looked identical. Corrected above.

- **A cycle in the whole.** It was reported once from the closed world, seen only from the top. On checking, the correlation never came back after falling. The detector had been reporting its own starting point. There is no cycle in any run so far.
