/*
 * Burn: a fuel mixture with no walls, in the model's own material.
 *
 * A round field of mixture in open void. Each piece starts with stored need
 * (`charge`): the fuel's potential. The material is the worlds' own: pressure
 * grows on its own (0.08), each empty side gives relief to the void (0.07 per
 * side), pressure passes between touching pieces, and a piece that breaks
 * becomes inert material, which gives no relief. With `spark` above 0, one
 * release of that size is dropped into the middle at the start.
 *
 * Lab rule for the mixture: when a piece breaks, what it held passes in equal
 * shares to the four places around it. A share that lands on a living piece
 * raises it; a share that lands on void or on spent mixture leaves into the void,
 * unmeasured. So one release can carry the next.
 *
 * Output, once per unit of time: time, pieces breaking in that unit, pieces still
 * holding, and the distance of the furthest break from the spark.
 *
 * Usage: ./burn charge radius spark time > burn.txt   (BURN_STEP=1: a line every step instead of every unit)
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "engine.h"

#define N 201
#define C (N / 2)

static const Chem FUEL  = { 0.08, 0.05, 1e12 };       /* the engine never breaks a piece here: */
#define BREAK 5.0                                          /* breaking is handled below, so what it held passes on */
#define VOID_RELIEF 0.07
static const Chem WHOLE = { 0.0, 0.05, INFINITY };
static Node *at[N][N];
static double give[N][N];
static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s charge radius spark time\n", argv[0]); return 1; }
    double charge = atof(argv[1]), radius = atof(argv[2]), spark = atof(argv[3]), tmax = atof(argv[4]);
    Node *world = node_new("world", NULL);
    world->chem = &WHOLE; world->conduct = 0;               /* no whole acting here: only touch */
    node_unit(world, &WHOLE, "p", WHOLE.base);
    for (int y = 0; y < N; y++)
        for (int x = 0; x < N; x++) {
            if (hypot(x - C, y - C) > radius) continue;       /* open void around the mixture: no walls */
            char k[16]; snprintf(k, sizeof k, "f_%d_%d", x, y);
            at[y][x] = node_new(k, world);
            at[y][x]->conduct = 0.2;
            node_unit(at[y][x], &FUEL, "p", charge);
        }
    for (int y = 0; y < N; y++)
        for (int x = 0; x < N; x++) {
            if (!at[y][x]) continue;
            if (x + 1 < N && at[y][x + 1]) node_link(at[y][x], at[y][x + 1]);
            if (y + 1 < N && at[y + 1][x]) node_link(at[y][x], at[y + 1][x]);
        }
    if (spark > 0) at[C][C]->u[0].p += spark;                /* the spark: a release from outside */
    double dt = 0.1; int broke_unit = 0; double reach = 0;
    for (long s = 0; s * dt <= tmax; s++) {
        for (int y = 0; y < N; y++)                            /* first, what reached each piece last step */
            for (int x = 0; x < N; x++) {
                if (at[y][x] && at[y][x]->alive) at[y][x]->u[0].p += give[y][x];
                give[y][x] = 0;
            }
        for (int y = 0; y < N; y++)                            /* then, every piece past its breaking point breaks */
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive) continue;
                if (n->u[0].p > BREAK) {                /* it breaks: what it held passes on, next step */
                    double share = n->u[0].p / 4;
                    for (int d = 0; d < 4; d++) {
                        int nx = x + DX[d], ny = y + DY[d];
                        if (nx >= 0 && ny >= 0 && nx < N && ny < N && at[ny][nx] && at[ny][nx]->alive && at[ny][nx]->u[0].p <= BREAK)
                            give[ny][nx] += share;
                    }
                    n->alive = 0; n->u[0].alive = 0; broke_unit++;
                    double r = hypot(x - C, y - C); if (r > reach) reach = r;
                }
            }
        for (int y = 0; y < N; y++)                            /* relief from empty sides only; inert material gives none */
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive) continue;
                int empty = 0;
                for (int d = 0; d < 4; d++) { int nx = x + DX[d], ny = y + DY[d]; empty += nx < 0 || ny < 0 || nx >= N || ny >= N || !at[ny][nx]; }
                n->contact[0] -= fmin(empty * VOID_RELIEF * n->u[0].p * dt, unit_take_limit(&n->u[0], &FUEL));
            }
        engine_step(world, &FUEL, dt);
        if (getenv("BURN_STEP") || s % 10 == 9) {
            int holding = 0;
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) holding += at[y][x] && at[y][x]->alive;
            printf("%.1f %d %d %.1f\n", (s + 1) * dt, broke_unit, holding, reach);
            broke_unit = 0;
            if (holding == 0) break;
        }
    }
    return 0;
}
