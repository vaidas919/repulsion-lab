/* kaleido3d: the kaleidoscope world in three dimensions.
   The same frozen unit, the same rules as kaleido.c, with six neighbours in place of four:
   links to touching material, void relief per empty side, the random push, growth into an
   empty neighbouring place. One seed at the centre. Layers, quads, drift, sensing, nesting
   and drains of the 2D world are not carried over.
   Record (-f): per frame, the time, then N*N*N values (-1 void, -2 inert, else pressure). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include "engine.h"

#ifndef N
#define N 24
#endif
#define C (N / 2)
static double VOID_RELIEF = 0.04, NOISE = 0.02, SPONTANEOUS = 0, DECAY = 1e12, now;
static int WRAP = 0, whole = 1;
static double whole_conduct = 0.02;
static const Chem CHEM = { 0.08, 0.05, 5.0 };
static const Chem WHOLE = { 0.0, 0.05, INFINITY };
static Node *at[N][N][N];
static double dead_since[N][N][N];
static Node *world;
static const int DX[6] = {1, -1, 0, 0, 0, 0}, DY[6] = {0, 0, 1, -1, 0, 0}, DZ[6] = {0, 0, 0, 0, 1, -1};
static double rnd(void) { return (double)rand() / RAND_MAX; }

static int step_to(int x, int y, int z, int d, int *ox, int *oy, int *oz) {
    int nx = x + DX[d], ny = y + DY[d], nz = z + DZ[d];
    if (WRAP) { nx = (nx + N) % N; ny = (ny + N) % N; nz = (nz + N) % N; }
    else if (nx < 0 || ny < 0 || nz < 0 || nx >= N || ny >= N || nz >= N) return 0;
    *ox = nx; *oy = ny; *oz = nz; return 1;
}
static Node *make(int x, int y, int z, double p) {
    char k[24]; snprintf(k, sizeof k, "m_%d_%d_%d", x, y, z);
    Node *n = node_new(k, world);
    node_unit(n, &CHEM, "p", p);
    at[z][y][x] = n; return n;
}
static int is_void(int x, int y, int z) { Node *n = at[z][y][x]; return !n || (!n->alive && now - dead_since[z][y][x] > DECAY); }
static int inert(int x, int y, int z) { return at[z][y][x] && !at[z][y][x]->alive && !is_void(x, y, z); }

int main(int argc, char **argv) {
    int c, seed = 1, every = 50; double tmax = 2000; FILE *rec = NULL;
    while ((c = getopt(argc, argv, "ns:t:e:v:z:D:f:g:w")) != -1) {
        if (c == 'n') whole = 0; else if (c == 's') seed = atoi(optarg); else if (c == 't') tmax = atof(optarg);
        else if (c == 'e') every = atoi(optarg); else if (c == 'v') VOID_RELIEF = atof(optarg); else if (c == 'z') NOISE = atof(optarg);
        else if (c == 'D') DECAY = atof(optarg); else if (c == 'g') SPONTANEOUS = atof(optarg); else if (c == 'w') WRAP = 1;
        else if (c == 'f') rec = fopen(optarg, "wb");
        else { fprintf(stderr, "usage: %s [-n] [-s seed] [-t time] [-e every] [-v void_relief] [-z noise] [-D decay] [-g fluctuation] [-w] [-f file]\n", argv[0]); return 1; }
    }
    srand((unsigned)seed);
    world = node_new("world", NULL);
    if (whole) { world->chem = &WHOLE; world->conduct = whole_conduct; node_unit(world, &WHOLE, "p", WHOLE.base); }
    for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) dead_since[z][y][x] = -1;
    make(C, C, C, 0.5);
    double dt = 0.1; long steps = (long)(tmax / dt);
    static float f[N * N * N + 1];
    for (long step = 0; step < steps; step++) {
        now = step * dt;
        for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
            Node *n = at[z][y][x];
            if (n && !n->alive && dead_since[z][y][x] < 0) dead_since[z][y][x] = now;
            if (n) node_clear_links(n);
        }
        for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
            Node *n = at[z][y][x]; if (!n || !n->alive) continue;
            for (int d = 0; d < 6; d += 2) {          /* +x, +y, +z: each touching pair linked once */
                int ax, ay, az;
                if (step_to(x, y, z, d, &ax, &ay, &az) && (ax != x || ay != y || az != z) && at[az][ay][ax] && at[az][ay][ax]->alive) node_link(n, at[az][ay][ax]);
            }
        }
        for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
            Node *n = at[z][y][x]; if (!n || !n->alive) continue;
            int empty = 0;
            for (int d = 0; d < 6; d++) { int nx, ny, nz; empty += !step_to(x, y, z, d, &nx, &ny, &nz) || is_void(nx, ny, nz); }
            n->contact[0] += -fmin(empty * VOID_RELIEF * n->u[0].p * dt, unit_take_limit(&n->u[0], &CHEM));
            n->contact[0] += (rnd() - 0.5) * NOISE * dt;
        }
        engine_step(world, &CHEM, dt);
        if (SPONTANEOUS > 0 && rnd() < SPONTANEOUS * dt) {
            int x = rand() % N, y = rand() % N, z = rand() % N;
            if (is_void(x, y, z)) {
                if (at[z][y][x]) { at[z][y][x]->alive = 1; unit_init(&at[z][y][x]->u[0], &CHEM, 0.5); } else make(x, y, z, 0.5);
                dead_since[z][y][x] = -1;
            }
        }
        for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
            Node *n = at[z][y][x];
            if (!n || !n->alive || node_problem(n, &CHEM) < 0 || rnd() >= 0.3 * dt) continue;
            int d = rand() % 6, nx, ny, nz;
            if (!step_to(x, y, z, d, &nx, &ny, &nz) || !is_void(nx, ny, nz)) continue;
            double half = n->u[0].p / 2; n->u[0].p = half;
            if (at[nz][ny][nx]) { at[nz][ny][nx]->alive = 1; unit_init(&at[nz][ny][nx]->u[0], &CHEM, half); } else make(nx, ny, nz, half);
            dead_since[nz][ny][nx] = -1;
        }
        if (rec && step % every == 0) {
            f[0] = (float)now;
            for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
                f[1 + (z * N + y) * N + x] = is_void(x, y, z) ? -1.0f : inert(x, y, z) ? -2.0f : (float)at[z][y][x]->u[0].p;
            fwrite(f, sizeof f, 1, rec);
        }
    }
    int alive = 0; for (int z = 0; z < N; z++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) alive += at[z][y][x] && at[z][y][x]->alive;
    printf("t %.0f  alive %d of %d\n", tmax, alive, N * N * N);
    if (rec) fclose(rec);
    return 0;
}
