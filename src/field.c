/*
 * Field: how the effect of a held mass of need spreads through material.
 *
 * A sheet of living material, every place filled, all under the same rules:
 * pressure passes between touching pieces (the engine's handover), each piece
 * gives some relief to the void around the sheet (`leak`), and the whole holds
 * the sheet as always. In the middle, one patch is a mass: need flows into it
 * steadily, as into something that holds and keeps holding.
 *
 * The program writes, at chosen times, each piece's pressure above null along a
 * line out from the mass, so we can see how the effect falls with distance and
 * how fast it arrives. No random push: the field is the world's own.
 *
 * Usage: ./field leak inflow conduct time [escape] > field.txt
 *        escape: the pressure at which material breaks (by default it does not)
 *        leak: relief to the void per piece, per unit of pressure and time
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "engine.h"

#define N 101
#define C (N / 2)

static Chem MAT = { 0.08, 0.05, 1e9 };            /* the worlds' material; it breaks only if escape is given */
static const Chem WHOLE = { 0.0, 0.05, INFINITY };
static Node *at[N][N];

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s leak inflow conduct time\n", argv[0]); return 1; }
    double leak = atof(argv[1]), inflow = atof(argv[2]), conduct = atof(argv[3]), tmax = atof(argv[4]);
    if (argc > 5) MAT.escape = atof(argv[5]);
    int alive_before = N * N;
    Node *world = node_new("world", NULL);
    world->chem = &WHOLE; world->conduct = conduct;
    node_unit(world, &WHOLE, "p", WHOLE.base);
    for (int y = 0; y < N; y++)
        for (int x = 0; x < N; x++) {
            char k[16]; snprintf(k, sizeof k, "m_%d_%d", x, y);
            at[y][x] = node_new(k, world);
            node_unit(at[y][x], &MAT, "p", MAT.base);
        }
    for (int y = 0; y < N; y++)
        for (int x = 0; x < N; x++) {
            if (x + 1 < N) node_link(at[y][x], at[y][x + 1]);
            if (y + 1 < N) node_link(at[y][x], at[y + 1][x]);
        }
    double dt = 0.1;
    long steps = (long)(tmax / dt);
    for (long s = 0; s <= steps; s++) {
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                n->contact[0] -= fmin(leak * n->u[0].p * dt, unit_take_limit(&n->u[0], &MAT));
                if (abs(x - C) <= 1 && abs(y - C) <= 1) n->contact[0] += inflow * dt;   /* the mass */
            }
        engine_step(world, &MAT, dt);
        if (argc > 5) {                                       /* when pieces break, and how many at once */
            int alive = 0;
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) alive += at[y][x]->alive;
            if (alive < alive_before) { fprintf(stderr, "t %.1f: %d broke, %d left\n", s * dt, alive_before - alive, alive); }
            alive_before = alive;
            if (alive == 0) break;
        }
        if (s % 100 == 0) {                                  /* every 10 units: the line from the mass outward */
            printf("%.0f", s * dt);
            for (int x = C; x < N; x++) printf(" %.6g", at[C][x]->u[0].p - MAT.base);
            printf("\n");
        }
    }
    return 0;
}
