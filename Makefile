CC     ?= cc
CFLAGS ?= -O2 -Wall -Wextra -std=gnu11
LDLIBS  = -lm
F       = fundamentals/src
ENG     = src/engine.c src/engine.h $(F)/unit.c $(F)/unit.h

all: ladybird continent robot robots one ladybird-v1 genesis life null kaleido nest

ladybird: src/ladybird.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/ladybird.c src/engine.c $(F)/unit.c $(LDLIBS)

continent: src/continent.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/continent.c src/engine.c $(F)/unit.c $(LDLIBS)

robot: src/robot.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/robot.c src/engine.c $(F)/unit.c $(LDLIBS)

robots: src/robots.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/robots.c src/engine.c $(F)/unit.c $(LDLIBS)

one: src/one.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/one.c src/engine.c $(F)/unit.c $(LDLIBS)

ladybird-v1: src/model.c
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

genesis: src/genesis.c
	$(CC) $(CFLAGS) -o $@ $<

life: src/life.c $(F)/unit.c $(F)/unit.h
	$(CC) $(CFLAGS) -I$(F) -o $@ src/life.c $(F)/unit.c $(LDLIBS)

null: src/null.c $(F)/unit.c $(F)/unit.h
	$(CC) $(CFLAGS) -I$(F) -o $@ src/null.c $(F)/unit.c $(LDLIBS)

sweep: life
	python3 scripts/sweep.py levels/level0.kv

nullmap: null
	python3 scripts/nullmap.py levels/thale-cress/null0.kv

facts:
	python3 scripts/gather_flowers.py

clean:
	rm -f ladybird continent robot robots one ladybird-v1 genesis life null

.PHONY: all sweep nullmap facts clean

kaleido: src/kaleido.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/kaleido.c src/engine.c $(F)/unit.c $(LDLIBS)

nest: src/nest.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -o $@ src/nest.c src/engine.c $(F)/unit.c $(LDLIBS)

unitbeat: src/unitbeat.c $(F)/unit.c $(F)/unit.h
	$(CC) $(CFLAGS) -I$(F) -o $@ src/unitbeat.c $(F)/unit.c $(LDLIBS)

blocked: src/blocked.c $(F)/unit.c $(F)/unit.h
	$(CC) $(CFLAGS) -I$(F) -o $@ src/blocked.c $(F)/unit.c $(LDLIBS)

field: src/field.c $(ENG)
	$(CC) $(CFLAGS) -I$(F) -Isrc -o $@ src/field.c src/engine.c $(F)/unit.c $(LDLIBS)

engine_v: src/engine_v.c $(F)/unit.c $(F)/unit.h
	$(CC) $(CFLAGS) -I$(F) -o $@ src/engine_v.c $(F)/unit.c $(LDLIBS)
