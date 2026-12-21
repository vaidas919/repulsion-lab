# Repulsion lab

The modelling side of [repulsion-model](https://github.com/vaidas919/repulsion-model).

The fundamentals repo holds the premises and the smallest unit. This lab runs models built on them and looks for proof. It runs until that proof is found.

## One rule

Outcomes never change the fundamentals.

The fundamentals are a pinned, read-only submodule in `fundamentals/`. The lab builds on them at a fixed commit. If a run fails, the lab changes, not the premises.

## The void is not looked into

The void takes without measure and gives without account. Pressure handed to it is never tracked, and what appears from it is not what went in.

So nothing in the lab measures the void itself. Like dark matter, it is seen only through what it does to the material around it: the relief it gives, and the work material does when energy leaves.

## Programs

| Program | What it is |
|---|---|
| `src/engine.c` | The shared engine: one rule set for every scale. Nodes hold the fundamentals' units; feeling, handover, insisting and pull work the same everywhere. |
| `src/ladybird.c` | The ladybird on the shared engine. Insisting comes from the engine, not from her. |
| `src/continent.c` | A continent on the same engine. Two coarse inputs, temperature and wind; moisture emerges. |
| `src/robot.c` | A robot with a light sensor crossing grass blades to reach light, on the same engine, beside a control robot with no deliberation. |
| `src/robots.c` | Several robots, one light. Each world works only if every pressure stays bounded. Maps worlds that work over robots and light, with touch off or on. |
| `src/one.c` | A creature and its environment as one set: sun, ground and creature are all engine nodes. Light spreads through the ground by handover. `-a` animates it. |
| `src/kaleido.c` | A closed world: one seed forms its own material; the whole, held by the top node, affects every part and every part affects it. It either settles or decays. Material outlasts the activity that made it. `-a` animates it. |
| `src/nest.c` | Worlds inside worlds: every piece of material holds a world of its own, on the same rules. The engine never computes what is inside inert material. |
| `src/compose.c` | Worlds composed from symbols, with no words in the model. `sets/sets.kv` says what each symbol is; `sets/legend.kv` is for humans only and never read. |
| `src/null.c` | A thriving plant is null: one set, four coarse conditions, no shape. Reports distance from null. |
| `scripts/nullmap.py` | Maps distance from null for every world in a null level file. |
| `src/life.c` | Nodes built from the unit alone, in an open world of soil, water and sun. |
| `src/genesis.c` | One seed, fed back into itself. What stays bounded survives. |
| `src/model.c` | The first ladybird, with hand-written rules, kept for history (`ladybird-v1`). |
| `web/index.html` | The ladybird in the browser. |
| `scripts/sweep.py` | Runs every world in a level file and reports which pass the fit test. |
| `levels/level0.kv` | Level 0: three coarse world parameters (light, water, temperature) and the guessed null. |
| `scripts/gather_flowers.py` | Gathers open facts about real flowers into `data/facts/flowers/`. |

## Run

```sh
git clone --recurse-submodules https://github.com/vaidas919/repulsion-lab
cd repulsion-lab
make            # build everything
./life -r 2000  # a colony from one seed, drawn every 2000 steps
./genesis -a    # watch the set grow from one seed
./ladybird      # the ladybird on the shared engine
./continent -m  # a continent: westerly wind; try -w 90 for an easterly
./robot -n 200  # pull-null robot vs control across 200 fields; -s 3 draws one path
./robots -m     # map of worlds that work; add -t for touch between robots
./one -a        # the one-set world, animated in the terminal
./kaleido -a    # a closed world forming itself from one seed
./nest -d 2 -a  # worlds inside worlds
./compose sets/sets.kv sets/worlds/twenty-crowded.kv -r   # a world built from symbols
make facts      # gather open flower facts into data/facts/
make sweep      # run every world in levels/level0.kv
make nullmap    # map thale cress conditions by distance from null
```

## One rule set, every scale

The ladybird and the continent are not two models. They are the same engine at two zoom levels. A patch of land drying under the wind and a ladybird's legs tiring on the grass are the same unit, in different places in the tree.

The engine holds every rule. Worlds only say what contact each unit gets. If a world ever needs a rule the engine does not have, a premise has failed.

## Levels

The lab searches the constants, never the rules. It starts with the fewest, coarsest parameters: light, water in soil and temperature. For each, we guess where a flower sits at null.

A world passes the fit test when, in at least half its seeds, the colony is still alive at the end and grew beyond the seed. That is premise 10: staying inside the set by its own actions.

When a level passes, the next one adds a parameter or splits a coarse one into finer ones.

## Facts are markers, not parameters

Facts grow as the work needs them. Each domain gets its own script and folder: flowers now, then soil, precipitation, environment and more, under `data/facts/<domain>/`. None of them needs to be complete.

The flower facts come from GBIF, Wikidata (CC0) and Wikipedia (CC BY-SA), each stored with its source and licence. The models never read them. They exist so a human can check whether an outcome matches something real.

`data/` stays out of git, so the CC BY-SA text does not mix with the code.

## The ladybird

A ladybird climbs a blade of grass with segments at different inclines.

- Leg tiredness grows faster on steep segments.
- She insists while legs are below tolerance + hunger. Above that, the legs win and she rests.
- At the tip, the legs get sudden relief and flight unlocks. The wings take over.
- At the flower she eats. Food is the end of suffering.
- With nothing to relieve, pull is free. Then a new blade starts.

Options for `./ladybird`: `-k` leg growth, `-t` tolerance, `-g` hunger growth, `-s` max blade angle, `-x` time speed, `-d` duration, `-f` fast, `-q` quiet.

The numbers are starting guesses for the model, not measured ladybird biology.
