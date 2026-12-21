/*
 * Blocked: a unit is kept from its relief for a while, then let go.
 *
 * It lives as in unitbeat.c (relief from 3 empty sides, a small random push).
 * At time 100 its relief is blocked for B units of time: no empty side helps.
 * Then the block is lifted. We note the pressure it stored, the work it gives
 * back towards null in the 30 units after release (the burst), how long it takes
 * to settle near null, and whether it broke (escaped) while held.
 *
 * Usage: ./blocked B seed [escape]   (escape: the pressure at which the unit breaks, 5 by default)
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "unit.h"

static Chem CHEM = { 0.08, 0.05, 5.0 };
#define VOID_RELIEF 0.07
#define NOISE 0.02

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s B seed\n", argv[0]); return 1; }
    double B = atof(argv[1]); srand((unsigned)atoi(argv[2]));
    if (argc > 3) CHEM.escape = atof(argv[3]);
    double dt = 0.1, t = 0, stored = 0, burst = 0, settled = -1;
    Unit u; unit_init(&u, &CHEM, CHEM.base);
    for (; t < 100 + B + 400 && u.alive; t += dt) {
        int blocked = t >= 100 && t < 100 + B;
        int sides = blocked ? 0 : 3;
        double before = u.p;
        double contact = -fmin(sides * VOID_RELIEF * u.p * dt, unit_take_limit(&u, &CHEM));
        contact += ((double)rand() / RAND_MAX - 0.5) * NOISE * dt;
        unit_feel(&u, &CHEM, contact, 0, dt);
        if (fabs(t - (100 + B)) < dt / 2) stored = before - CHEM.base;
        if (t >= 100 + B && t < 130 + B && u.p < before) burst += before - u.p;
        if (t >= 100 + B && settled < 0 && u.p < CHEM.base * 1.5) settled = t - (100 + B);
    }
    if (!u.alive) printf("%g broke while held\n", B);
    else printf("%g %.6f %.6f %.1f\n", B, stored, burst, settled);
    return 0;
}
