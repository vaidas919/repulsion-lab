/*
 * One unit alone: does it have a beat of its own, set by its need?
 *
 * A single unit from the fundamentals, with nothing around it but what a
 * piece of material gets in a world: relief from empty sides (0 to 4 of them),
 * a small random push, and optionally a steady inflow. Its pressure is written
 * once per unit of time, as the worlds are recorded, so the same reading
 * (scripts/flux.py's measures) applies.
 *
 * Usage: ./unitbeat sides inflow seed time [steps between readings] > beat.txt
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "unit.h"

static const Chem CHEM = { 0.08, 0.05, 5.0 };   /* the same material as the worlds */
#define VOID_RELIEF 0.07
#define NOISE 0.02

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s sides inflow seed time\n", argv[0]); return 1; }
    int sides = atoi(argv[1]); double inflow = atof(argv[2]);
    srand((unsigned)atoi(argv[3])); double tmax = atof(argv[4]);
    long every = argc > 5 ? atol(argv[5]) : 10;   /* steps between readings: 10 = once per unit of time, as the worlds */
    double dt = 0.1;
    Unit u; unit_init(&u, &CHEM, CHEM.base);
    long steps = (long)(tmax / dt);
    for (long s = 0; s < steps && u.alive; s++) {
        double contact = -fmin(sides * VOID_RELIEF * u.p * dt, unit_take_limit(&u, &CHEM));
        contact += ((double)rand() / RAND_MAX - 0.5) * NOISE * dt;
        unit_feel(&u, &CHEM, contact, inflow * dt, dt);
        if (s % every == 0) printf("%.6f\n", u.p);
    }
    if (!u.alive) fprintf(stderr, "escaped\n");
    return 0;
}
