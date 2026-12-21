/*
 * Kaleidoscope: a closed world that forms itself and views itself.
 *
 * Nothing is imported: no ground, no sun, no light, no direction. Only the
 * engine, one seed, and what the world makes of itself.
 *
 *   forming   a node under tension (premise 14) divides into an empty
 *             neighbouring place, splitting its pressure: that is all material
 *   the void  where there is no material there is nothing; a node bordering
 *             emptiness hands pressure into it, so edges are where relief is
 *   random    every node gets a small random push each step: the string is never still
 *   viewing   each node is linked to its mirror images (-k 4 or 8 mirrors);
 *             the world feels its own reflections through ordinary handover
 *
 * Material decays last: when its pressure escapes, its activity stops, but the
 * material stays, inert, holding its place. It gives no relief, it blocks growth,
 * and it is not void. Only much later does it dissolve back into the void. The
 * world simply goes on. There is no restart. A world that does not settle
 * keeps vibrating and decaying, and the decay may be the work that leads to a new
 * stable set later.
 *
 * The run watches two things:
 *   - whether the world ever settles into equilibrium with itself, and when
 *   - the world's total, as only the top node feels it: a cycle there is a
 *     pattern of the whole that no part can see from inside
 *
 * Usage: ./kaleido [-k 0|4|8] [-s seed] [-t time] [-a] [-e every] [-v void_relief] [-z noise] [-D decay_time]
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "engine.h"

#define N 41               /* places: an index, not a scene */
#define C (N / 2)
#define BOUND 50.0
static double VOID_RELIEF = 0.04;   /* share of pressure handed into the void per empty side, per unit time */
static double NOISE = 0.02;         /* size of the random push each step */
static double DECAY = 1e12;         /* time inert material takes to dissolve: far beyond any run.
                                       Material outlasts the activity that made it. */
static double dead_since[N][N];
static double now;

static const Chem CHEM = { 0.08, 0.05, 5.0 };   /* finite escape: material can dissolve */

static Node *at[N][N];
static Node *world;
static int mirrors = 8;
static double rnd(void) { return (double)rand() / RAND_MAX; }
static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};

static Node *make(int x, int y, double p) {
    char k[16]; snprintf(k, sizeof k, "m_%d_%d", x, y);
    Node *n = node_new(k, world);
    node_unit(n, &CHEM, "p", p);
    at[y][x] = n;
    return n;
}

/* mirror images of a place, through the centre */
static int images(int x, int y, int ix[8], int iy[8]) {
    int dx = x - C, dy = y - C, k = 0;
    if (mirrors >= 4) {
        int c4[4][2] = {{-dx, dy}, {dx, -dy}, {-dx, -dy}, {dx, dy}};
        for (int i = 0; i < 3; i++) { ix[k] = C + c4[i][0]; iy[k] = C + c4[i][1]; k++; }
    }
    if (mirrors >= 8) {
        int c8[4][2] = {{dy, dx}, {-dy, dx}, {dy, -dx}, {-dy, -dx}};
        for (int i = 0; i < 4; i++) { ix[k] = C + c8[i][0]; iy[k] = C + c8[i][1]; k++; }
    }
    return k;
}

/* the void: no material here, or inert material that has dissolved */
static int is_void(int x, int y) {
    Node *n = at[y][x];
    return !n || (!n->alive && now - dead_since[y][x] > DECAY);
}
static int inert(int x, int y) { return at[y][x] && !at[y][x]->alive && !is_void(x, y); }

static int count(void) {
    int c = 0;
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) c += at[y][x] && at[y][x]->alive;
    return c;
}

static void draw(double t) {
    static const char *shade = " .:-=+*#%@";
    for (int y = 0; y < N; y++) {
        for (int x = 0; x < N; x++) {
            Node *n = at[y][x];
            if (!n || is_void(x, y)) { printf("  "); continue; }
            if (inert(x, y)) { printf(". "); continue; }
            double r = log(n->u[0].p / CHEM.base) / log(BOUND / CHEM.base);
            int i = 1 + (int)(r * 8.99);
            char ch = shade[i < 1 ? 1 : i > 9 ? 9 : i];
            printf("%c%c", ch, ch);
        }
        putchar('\n');
    }
    int in = 0;
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) in += inert(x, y);
    printf("t %7.1f  active material %d   inert material %d\n", t, count(), in);
}

int main(int argc, char **argv) {
    int c, seed = 1, animate = 0, every = 50;
    double tmax = 2000;
    while ((c = getopt(argc, argv, "k:s:t:ae:v:z:D:")) != -1) {
        if (c == 'k') mirrors = atoi(optarg);
        else if (c == 's') seed = atoi(optarg);
        else if (c == 't') tmax = atof(optarg);
        else if (c == 'a') animate = 1;
        else if (c == 'e') every = atoi(optarg);
        else if (c == 'v') VOID_RELIEF = atof(optarg);
        else if (c == 'z') NOISE = atof(optarg);
        else if (c == 'D') DECAY = atof(optarg);
        else { fprintf(stderr, "usage: %s [-k 0|4|8] [-s seed] [-t time] [-a] [-e every] [-v void_relief] [-z noise] [-D decay_time]\n", argv[0]); return 1; }
    }
    srand((unsigned)seed);
    world = node_new("world", NULL);
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) dead_since[y][x] = -1;
    make(C, C, 0.5);                                   /* one seed */

    double dt = 0.1;
    long steps = (long)(tmax / dt), step = 0;
    enum { MAXS = 2000 };
    static int hist[MAXS]; int nh = 0;
    long every_s = steps / MAXS > 0 ? steps / MAXS : 1;
    if (animate) printf("\033[2J");

    for (; step < steps; step++) {
        now = step * dt;
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)   /* note when activity stopped */
            if (at[y][x] && !at[y][x]->alive && dead_since[y][x] < 0) dead_since[y][x] = now;
        /* links: touching material, and (viewing) each place's mirror images */
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) if (at[y][x]) node_clear_links(at[y][x]);
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive) continue;
                if (x + 1 < N && at[y][x + 1] && at[y][x + 1]->alive) node_link(n, at[y][x + 1]);
                if (y + 1 < N && at[y + 1][x] && at[y + 1][x]->alive) node_link(n, at[y + 1][x]);
                int ix[8], iy[8], k = images(x, y, ix, iy);
                for (int i = 0; i < k; i++) {
                    Node *m = at[iy[i]][ix[i]];
                    /* link each pair once: only from the place that comes first */
                    if (m && m->alive && m != n && (iy[i] * N + ix[i]) > (y * N + x)) node_link(n, m);
                }
            }
        /* the void and the randomness: contact for every piece of material */
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive) continue;
                int empty = 0;
                for (int d = 0; d < 4; d++) {
                    int nx = x + DX[d], ny = y + DY[d];
                    empty += nx < 0 || ny < 0 || nx >= N || ny >= N || is_void(nx, ny);   /* inert material is not void */
                }
                n->contact[0] += -fmin(empty * VOID_RELIEF * n->u[0].p * dt, unit_take_limit(&n->u[0], &CHEM));
                n->contact[0] += (rnd() - 0.5) * NOISE * dt;
            }
        engine_step(world, &CHEM, dt);

        /* forming: a node under tension divides into an empty neighbouring place */
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive || node_problem(n, &CHEM) < 0 || rnd() >= 0.3 * dt) continue;
                int d = rand() % 4, nx = x + DX[d], ny = y + DY[d];
                if (nx < 0 || ny < 0 || nx >= N || ny >= N) continue;
                if (!is_void(nx, ny)) continue;          /* only the void can take new material */
                double half = n->u[0].p / 2;
                n->u[0].p = half;                         /* division splits the pressure */
                if (at[ny][nx]) { at[ny][nx]->alive = 1; unit_init(&at[ny][nx]->u[0], &CHEM, half); }
                else make(nx, ny, half);
                dead_since[ny][nx] = -1;
            }
        if (step % every_s == 0 && nh < MAXS) hist[nh++] = count();   /* the top node's view: all material */
        if (animate && step % every == 0) { printf("\033[H"); draw(step * dt); fflush(stdout); usleep(20000); }
    }

    /* observation, from the top: is the whole steady, and is there a real cycle in it? */
    double mean = 0, var = 0;
    for (int i = 0; i < nh; i++) mean += hist[i];
    mean /= nh;
    for (int i = 0; i < nh; i++) var += (hist[i] - mean) * (hist[i] - mean);
    /* steady: from some point on, a rolling average of 50 samples stays within 5% of the final level */
    int W = 50, settled_at = -1;
    double final = 0;
    for (int i = nh - W; i < nh; i++) final += hist[i];
    final /= W;
    for (int i = 0; i + W <= nh && final > 0; i++) {
        int ok = 1;
        for (int j = i; j + W <= nh && ok; j += W / 5) {
            double m = 0;
            for (int q = j; q < j + W; q++) m += hist[q];
            m /= W;
            if (fabs(m - final) > 0.05 * final) ok = 0;
        }
        if (ok) { settled_at = i; break; }
    }
    /* a real cycle: the correlation must fall below zero and then come back up */
    int best_lag = 0; double best_r = 0, r_prev = 1;
    int crossed = 0;
    if (var > 0)
        for (int lag = 1; lag < nh / 3; lag++) {
            double cov = 0;
            for (int i = 0; i + lag < nh; i++) cov += (hist[i] - mean) * (hist[i + lag] - mean);
            double r = cov / var * nh / (nh - lag);
            if (r < 0) crossed = 1;
            if (crossed && r > best_r && r > r_prev) { best_r = r; best_lag = lag; }
            r_prev = r;
        }
    if (animate) printf("\033[H");
    draw(tmax);
    printf("\nmaterial over time (top view, %d samples):\n  ", nh);
    int hi = 1; for (int i = 0; i < nh; i++) if (hist[i] > hi) hi = hist[i];
    for (int col = 0; col < 72; col++) {
        int i = col * nh / 72;
        putchar(" _.-~=*#"[hist[i] * 7 / hi]);
    }
    printf("\n\nmirrors %d, void %.3g, noise %.3g\n", mirrors, VOID_RELIEF, NOISE);
    if (settled_at >= 0)
        printf("  whole steady from t %.0f at about %.0f pieces of material (parts keep dissolving and regrowing)\n",
               settled_at * every_s * dt, final);
    else
        printf("  whole never steady: still drifting at the end, %d pieces of material\n", hist[nh - 1]);
    if (best_r > 0.3)
        printf("  cycle in the whole: period about %.0f time units (correlation %.2f), seen only from the top\n",
               best_lag * every_s * dt, best_r);
    else
        printf("  no cycle in the whole (after falling, the correlation never came back above 0.3)\n");
    return 0;
}
