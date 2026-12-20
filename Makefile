CC     ?= cc
CFLAGS ?= -O2 -Wall -Wextra -std=gnu11
LDLIBS  = -lm
F       = fundamentals/src

all: ladybird genesis life

ladybird: src/model.c
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

genesis: src/genesis.c
	$(CC) $(CFLAGS) -o $@ $<

life: src/life.c $(F)/unit.c $(F)/unit.h
	$(CC) $(CFLAGS) -I$(F) -o $@ src/life.c $(F)/unit.c $(LDLIBS)

sweep: life
	python3 scripts/sweep.py levels/level0.kv

facts:
	python3 scripts/gather_flowers.py

clean:
	rm -f ladybird genesis life

.PHONY: all sweep facts clean
