/* kaleido_nd: the kaleidoscope world in D dimensions, SIDE places along each.
   The same frozen unit and rules as kaleido.c and kaleido3d.c, with 2*D neighbours:
   links to touching material, void relief per empty side, the random push, growth into
   an empty neighbouring place. One seed at the centre. Open by default; -w wraps.
   Record (-f): per frame, the time, then SIDE^D values (-1 void, -2 inert, else pressure),
   index = sum over axes of coordinate * SIDE^axis. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <unistd.h>
#include "engine.h"
#ifndef D
#define D 8
#endif
#ifndef SIDE
#define SIDE 4
#endif
static long NP = 1;
static long STRIDE[D];
static double VOID_RELIEF = 0.07, NOISE = 0, SPONTANEOUS = 0, DECAY = 1e12, now;
static int WRAP = 0, whole = 1;
static const Chem CHEM = { 0.08, 0.05, 5.0 };
static const Chem WHOLE = { 0.0, 0.05, INFINITY };
static Node **at; static double *dead_since; static Node *world;
static float *FEED = NULL; static long NFEED = 0;   /* -F: sparks per unit of time, one value per unit, from outside this world */
static double rnd(void) { return (double)rand() / RAND_MAX; }
static long step_to(long i, int axis, int dir) {          /* neighbour index, or -1 past an open edge */
    long c = (i / STRIDE[axis]) % SIDE, nc = c + dir;
    if (nc < 0 || nc >= SIDE) { if (!WRAP) return -1; nc = (nc + SIDE) % SIDE; }
    return i + (nc - c) * STRIDE[axis];
}
static Node *make(long i, double p) { char k[24]; snprintf(k, sizeof k, "m_%ld", i); Node *n = node_new(k, world); node_unit(n, &CHEM, "p", p); at[i] = n; return n; }
static int is_void(long i) { Node *n = at[i]; return !n || (!n->alive && now - dead_since[i] > DECAY); }
static int inert(long i) { return at[i] && !at[i]->alive && !is_void(i); }
int main(int argc, char **argv) {
    int c, seed = 1, every = 50; double tmax = 2000; FILE *rec = NULL;
    while ((c = getopt(argc, argv, "ns:t:e:v:z:D:f:g:wF:")) != -1) {
        if (c == 'n') whole = 0; else if (c == 's') seed = atoi(optarg); else if (c == 't') tmax = atof(optarg);
        else if (c == 'e') every = atoi(optarg); else if (c == 'v') VOID_RELIEF = atof(optarg); else if (c == 'z') NOISE = atof(optarg);
        else if (c == 'D') DECAY = atof(optarg); else if (c == 'g') SPONTANEOUS = atof(optarg); else if (c == 'w') WRAP = 1;
        else if (c == 'f') rec = fopen(optarg, "wb");
        else if (c == 'F') { FILE *q = fopen(optarg, "rb"); fseek(q, 0, SEEK_END); NFEED = ftell(q) / sizeof(float); rewind(q); FEED = malloc(NFEED * sizeof(float)); if (fread(FEED, sizeof(float), NFEED, q) != (size_t)NFEED) return 1; fclose(q); }
        else return 1;
    }
    for (int a = 0; a < D; a++) { STRIDE[a] = NP; NP *= SIDE; }
    at = calloc(NP, sizeof *at); dead_since = malloc(NP * sizeof *dead_since);
    for (long i = 0; i < NP; i++) dead_since[i] = -1;
    srand((unsigned)seed);
    world = node_new("world", NULL);
    if (whole) { world->chem = &WHOLE; world->conduct = 0.02; node_unit(world, &WHOLE, "p", WHOLE.base); }
    long centre = 0; for (int a = 0; a < D; a++) centre += (SIDE / 2) * STRIDE[a];
    make(centre, 0.5);
    double dt = 0.1; long steps = (long)(tmax / dt);
    float *f = malloc((NP + 1) * sizeof *f);
    for (long step = 0; step < steps; step++) {
        now = step * dt;
        for (long i = 0; i < NP; i++) if (at[i]) { if (!at[i]->alive && dead_since[i] < 0) dead_since[i] = now; node_clear_links(at[i]); }
        for (long i = 0; i < NP; i++) {
            Node *n = at[i]; if (!n || !n->alive) continue;
            for (int a = 0; a < D; a++) { long j = step_to(i, a, 1); if (j >= 0 && j != i && at[j] && at[j]->alive) node_link(n, at[j]); }
        }
        for (long i = 0; i < NP; i++) {
            Node *n = at[i]; if (!n || !n->alive) continue;
            int empty = 0;
            for (int a = 0; a < D; a++) for (int s = -1; s <= 1; s += 2) { long j = step_to(i, a, s); empty += j < 0 || is_void(j); }
            n->contact[0] += -fmin(empty * VOID_RELIEF * n->u[0].p * dt, unit_take_limit(&n->u[0], &CHEM));
            n->contact[0] += (rnd() - 0.5) * NOISE * dt;
        }
        engine_step(world, &CHEM, dt);
        {   /* sparks: the world's own fluctuation (-g), and any fed from outside (-F) */
            double want = SPONTANEOUS * dt;
            if (FEED && (long)now < NFEED) want += FEED[(long)now] * dt;
            int sparks = (int)want; if (rnd() < want - sparks) sparks++;
            for (int q = 0; q < sparks; q++) {
                long i = (long)(rnd() * NP) % NP;
                if (is_void(i)) { if (at[i]) { at[i]->alive = 1; unit_init(&at[i]->u[0], &CHEM, 0.5); } else make(i, 0.5); dead_since[i] = -1; }
            }
        }
        for (long i = 0; i < NP; i++) {
            Node *n = at[i];
            if (!n || !n->alive || node_problem(n, &CHEM) < 0 || rnd() >= 0.3 * dt) continue;
            int r = rand() % (2 * D); long j = step_to(i, r / 2, r % 2 ? 1 : -1);
            if (j < 0 || !is_void(j)) continue;
            double half = n->u[0].p / 2; n->u[0].p = half;
            if (at[j]) { at[j]->alive = 1; unit_init(&at[j]->u[0], &CHEM, half); } else make(j, half);
            dead_since[j] = -1;
        }
        if (rec && step % every == 0) {
            f[0] = (float)now;
            for (long i = 0; i < NP; i++) f[1 + i] = is_void(i) ? -1.0f : inert(i) ? -2.0f : (float)at[i]->u[0].p;
            fwrite(f, sizeof *f, NP + 1, rec);
        }
    }
    long alive = 0; for (long i = 0; i < NP; i++) alive += at[i] && at[i]->alive;
    printf("t %.0f  alive %ld of %ld  (%d dimensions, side %d)\n", tmax, alive, NP, D, SIDE);
    if (rec) fclose(rec);
    return 0;
}
