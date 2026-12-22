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
 *   the whole the top node carries the same unit as everything else, so the
 *             engine's ordinary parent-child handover links every part with the
 *             whole: the string affecting itself (-w on, the default; -n off)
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
 * Usage: ./kaleido [-n] [-c conduct] [-s seed] [-t time] [-a] [-e every] [-v void_relief] [-z noise] [-D decay_time] [-f file]
 *   -f  record every frame's numbers to a file (float32: time, then one value per place)
 *   -g  the void fluctuates: chance per unit time that a piece of material appears in an empty place
 *   -w  the world wraps around on itself: no edge and no corners to lean on
 *   -r  every piece of material senses pieces across one empty place, and hands pressure to the one at rest
 *   -X  at the given time, take the energy out of a square patch where pressure is highest (its pieces drop to null)
 *   -H  nested wholes: the world holds four quarters, each holds four smaller parts, and so on down to
 *       blocks of 2 by 2 places; tension travels between them one level at a time
 *   -2  two worlds on top of each other (left and right halves of the grid), the second with this void relief
 *   -k  how strongly the two layers sense each other, place over place
 *   -Q  one world of four regions, each with the settings of one earlier world, all sharing their borders
 *   -d  each time the world forms again, it does so as another set: void and noise take a small random step
 *   -n  no whole: the top node is empty (the string does not affect itself)
 *   -c  how readily the whole exchanges with each part (default 0.02)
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
static int    WRAP = 0;            /* -w: the world wraps around on itself: no edge, no corners */
static double SPONTANEOUS = 0;
static double SENSE = 0;            /* -r: material senses material across one empty place; pressure goes to the one at rest */
static double DRIFT = 0;
static int    NESTED = 0;          /* -H: wholes inside wholes, from the world down to blocks of 2 by 2, in place of one whole */
static Node  *block[16][256 * 256 / 4];   /* the wholes at each level, by level and block */
static int    nlevels = 0;
static double DRAIN_AT = -1;        /* -X: at this time, energy is taken out of a patch: its pieces drop to null */
static int    QUAD = 0;            /* -Q: one world, four regions with other settings, sharing their borders */
static double VR[N][N], NZ[N][N];   /* void relief and noise, place by place */
static int    LAYERS = 0;          /* -2: two worlds lying on top of each other: the left half and the right half of the grid */
static double RELIEF_B = 0.07;     /* -2 value: the void relief of the second layer */
static double COUPLE = 0;          /* -k: a piece senses the piece directly above or below it; pressure passes from higher to lower */
static int region(int x, int y) { return (y >= N / 2) * 2 + (x >= N / 2); }
/* one step from (x,y): 0 where the world ends here. With -Q, the region "with an edge" does not wrap round. */
static int step_to(int x, int y, int dx, int dy, int *ox, int *oy) {
    if (LAYERS) {                                 /* each layer is its own edgeless world */
        int L = N / 2, half = x >= L;
        *ox = half * L + ((x - half * L + dx) % L + L) % L; *oy = ((y + dy) % N + N) % N; return 1;
    }
    int nx = x + dx, ny = y + dy;
    if (nx < 0 || ny < 0 || nx >= N || ny >= N) {
        if (!WRAP || (QUAD && region(x, y) == 1)) return 0;
        nx = (nx + N) % N; ny = (ny + N) % N;
        if (QUAD && region(nx, ny) == 1) return 0;
    }
    *ox = nx; *oy = ny; return 1;
}            /* -d: each world that forms again does so as another set: void and noise take a random step of this size (in log) */      /* -g: chance per unit time that the void itself fluctuates into a piece of material */
static double DECAY = 1e12;         /* time inert material takes to dissolve: far beyond any run.
                                       Material outlasts the activity that made it. */
static double dead_since[N][N];
static double now;

static const Chem CHEM = { 0.08, 0.05, 5.0 };   /* finite escape: material can dissolve */

static Node *at[N][N];
static Node *world;
static int whole = 1;
static double whole_conduct = 0.02;
static const Chem WHOLE = { 0.0, 0.05, INFINITY };    /* the whole: no tension of its own, only what flows in; it does not dissolve */
static double rnd(void) { return (double)rand() / RAND_MAX; }
static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};

static Node *holder(int x, int y) {               /* the whole a piece hangs from: the world, or its smallest block */
    if (!NESTED || nlevels == 0) return world;
    int side = N >> nlevels;                      /* the finest level's block size */
    return block[nlevels - 1][(y / side) * (N / side) + x / side];
}

static Node *make(int x, int y, double p) {
    char k[16]; snprintf(k, sizeof k, "m_%d_%d", x, y);
    Node *n = node_new(k, holder(x, y));
    node_unit(n, &CHEM, "p", p);
    at[y][x] = n;
    return n;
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
    FILE *rec = NULL;          /* -f: record the numbers of every frame (no pictures: only values) */
    double tmax = 2000;
    while ((c = getopt(argc, argv, "nc:s:t:ae:v:z:D:f:g:wd:r:QX:H2:k:")) != -1) {
        if (c == 'n') whole = 0;
        else if (c == 'c') whole_conduct = atof(optarg);
        else if (c == 's') seed = atoi(optarg);
        else if (c == 't') tmax = atof(optarg);
        else if (c == 'a') animate = 1;
        else if (c == 'e') every = atoi(optarg);
        else if (c == 'v') VOID_RELIEF = atof(optarg);
        else if (c == 'z') NOISE = atof(optarg);
        else if (c == 'D') DECAY = atof(optarg);
        else if (c == 'g') SPONTANEOUS = atof(optarg);
        else if (c == 'w') WRAP = 1;
        else if (c == 'd') DRIFT = atof(optarg);
        else if (c == 'r') SENSE = atof(optarg);
        else if (c == 'Q') { QUAD = 1; WRAP = 1; }
        else if (c == 'X') DRAIN_AT = atof(optarg);
        else if (c == 'H') NESTED = 1;
        else if (c == '2') { LAYERS = 1; WRAP = 1; RELIEF_B = atof(optarg); }
        else if (c == 'k') COUPLE = atof(optarg);
        else if (c == 'f') rec = fopen(optarg, "wb");
        else { fprintf(stderr, "usage: %s [-n] [-c conduct] [-s seed] [-t time] [-a] [-e every] [-v void_relief] [-z noise] [-D decay_time] [-f file] [-g fluctuation] [-w] [-d drift] [-r sense] [-Q] [-X time] [-H] [-2 relief_b] [-k couple]\n", argv[0]); return 1; }
    }
    srand((unsigned)seed);
    for (int y = 0; y < N; y++)
        for (int x = 0; x < N; x++) {
            VR[y][x] = (LAYERS && x >= N / 2) ? RELIEF_B : VOID_RELIEF; NZ[y][x] = NOISE;
            if (QUAD) {
                static const double QV[4] = {0.07, 0.07, 0.03, 0.8}, QZ[4] = {0.02, 0.02, 0.2, 0.02};
                VR[y][x] = QV[region(x, y)]; NZ[y][x] = QZ[region(x, y)];
            }
        }
    world = node_new("world", NULL);
    if (whole) {                                       /* the string affecting itself */
        world->chem = &WHOLE;
        world->conduct = whole_conduct;
        node_unit(world, &WHOLE, "p", WHOLE.base);
    }
    if (NESTED && whole) {                             /* wholes inside wholes, each like the one whole: no tension of its own */
        Node **prev = &world; int nprev = 1;
        for (int side = N / 2; side >= 2 && nlevels < 16; side /= 2, nlevels++) {
            int per = N / side;
            for (int by = 0; by < per; by++)
                for (int bx = 0; bx < per; bx++) {
                    int up = (by / 2) * (per / 2) + bx / 2;
                    char k[24]; snprintf(k, sizeof k, "w%d_%d_%d", nlevels, bx, by);
                    Node *b = node_new(k, prev[nprev == 1 ? 0 : up]);
                    b->chem = &WHOLE; b->conduct = whole_conduct;
                    node_unit(b, &WHOLE, "p", WHOLE.base);
                    block[nlevels][by * per + bx] = b;
                }
            prev = block[nlevels]; nprev = per * per;
        }
    }
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) dead_since[y][x] = -1;
    if (LAYERS) { make(N / 4, C, 0.5); make(3 * N / 4, C, 0.5); }   /* one seed in each layer */
    else make(C, C, 0.5);                              /* one seed */

    double dt = 0.1;
    long steps = (long)(tmax / dt), step = 0;
    enum { MAXS = 2000 };
    static int hist[MAXS]; int nh = 0;
    long every_s = steps / MAXS > 0 ? steps / MAXS : 1;
    if (animate) printf("\033[2J");
    int worlds = 1, down = 0; double born = 0;     /* -d: the worlds that form one after another */
    if (DRIFT > 0) printf("world 1 from t 0: void %.4f noise %.4f\n", VOID_RELIEF, NOISE);

    for (; step < steps; step++) {
        now = step * dt;
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)   /* note when activity stopped */
            if (at[y][x] && !at[y][x]->alive && dead_since[y][x] < 0) dead_since[y][x] = now;
        /* links: touching material (the whole reaches every part through the tree) */
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) if (at[y][x]) node_clear_links(at[y][x]);
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive) continue;
                int ax, ay;
                if (step_to(x, y, 1, 0, &ax, &ay) && ax != x && at[ay][ax] && at[ay][ax]->alive) node_link(n, at[ay][ax]);
                if (step_to(x, y, 0, 1, &ax, &ay) && ay != y && at[ay][ax] && at[ay][ax]->alive) node_link(n, at[ay][ax]);
            }
        /* the void and the randomness: contact for every piece of material */
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive) continue;
                int empty = 0;
                for (int d = 0; d < 4; d++) {
                    int nx, ny;
                    empty += !step_to(x, y, DX[d], DY[d], &nx, &ny) || is_void(nx, ny);   /* inert material is not void */
                }
                n->contact[0] += -fmin(empty * VR[y][x] * n->u[0].p * dt, unit_take_limit(&n->u[0], &CHEM));
                n->contact[0] += (rnd() - 0.5) * NZ[y][x] * dt;
            }
        /* sensing across the gap: the same rule for every piece of material, no piece and no shape on its own.
           A piece under more pressure senses a piece at rest one empty place away, and its relief lands there. */
        if (LAYERS && COUPLE > 0)                       /* the two layers sense each other, place over place */
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N / 2; x++) {
                    Node *a = at[y][x], *b = at[y][x + N / 2];
                    if (!a || !b || !a->alive || !b->alive) continue;
                    Node *hi = a->u[0].p > b->u[0].p ? a : b, *lo = hi == a ? b : a;
                    double flow = fmin(COUPLE * (hi->u[0].p - lo->u[0].p) * 0.5 * dt, unit_take_limit(&hi->u[0], &CHEM));
                    if (flow > 0) { hi->contact[0] -= flow; lo->contact[0] += flow; }
                }
        if (SENSE > 0)
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++) {
                    Node *n = at[y][x];
                    if (!n || !n->alive) continue;
                    static const int GX[4] = {2, 0, 1, 1}, GY[4] = {0, 2, 1, -1};   /* across a gap, or corner to corner */
                    for (int d = 0; d < 4; d++) {
                        int ox, oy, bx, by, cx, cy;
                        int adx = GX[d] == 2 ? 1 : 0, ady = GY[d] == 2 ? 1 : 0;              /* the empty place between */
                        int bdx = GX[d] == 1 ? 1 : adx, bdy = GX[d] == 1 ? 0 : ady;
                        int cdx = GX[d] == 1 ? 0 : adx, cdy = GX[d] == 1 ? GY[d] : ady;
                        if (!step_to(x, y, GX[d], GY[d], &ox, &oy) || !step_to(x, y, bdx, bdy, &bx, &by) || !step_to(x, y, cdx, cdy, &cx, &cy)) continue;
                        if (!is_void(bx, by) || !is_void(cx, cy)) continue;           /* touching material is handled by the tree */
                        Node *m = at[oy][ox];
                        if (!m || !m->alive) continue;
                        Node *hi = n->u[0].p > m->u[0].p ? n : m, *lo = hi == n ? m : n;
                        double flow = fmin(SENSE * (hi->u[0].p - lo->u[0].p) * 0.5 * dt, unit_take_limit(&hi->u[0], &CHEM));
                        if (flow <= 0) continue;
                        hi->contact[0] -= flow; lo->contact[0] += flow;
                    }
                }
        engine_step(world, &CHEM, dt);
        if (DRAIN_AT >= 0 && now >= DRAIN_AT && now < DRAIN_AT + dt / 2) {   /* the energy of a patch is taken out, once */
            int h = N / 16, cx = C, cy = C; double top = -1, taken = 0;
            for (int y = 0; y < N; y++)                       /* the patch is centred where there is most energy to take */
                for (int x = 0; x < N; x++)
                    if (at[y][x] && at[y][x]->alive && at[y][x]->u[0].p > top) { top = at[y][x]->u[0].p; cx = x; cy = y; }
            for (int y = cy - h; y <= cy + h; y++)
                for (int x = cx - h; x <= cx + h; x++) {
                    int px = (x + N) % N, py = (y + N) % N;
                    if (at[py][px] && at[py][px]->alive) { taken += at[py][px]->u[0].p - CHEM.base; at[py][px]->u[0].p = CHEM.base; }
                }
            printf("drained at t %.0f: patch centred on %d %d, energy taken %.3f\n", now, cx, cy, taken);
        }

        /* the string is never still: the void itself may fluctuate into material */
        for (int layer = 0; layer < (LAYERS ? 2 : 1); layer++)
        if (SPONTANEOUS > 0 && rnd() < SPONTANEOUS * dt) {
            int x = LAYERS ? layer * (N / 2) + rand() % (N / 2) : rand() % N, y = rand() % N;
            if (is_void(x, y)) {
                if (at[y][x]) { at[y][x]->alive = 1; unit_init(&at[y][x]->u[0], &CHEM, 0.5); }
                else make(x, y, 0.5);
                dead_since[y][x] = -1;
            }
        }
        /* forming: a node under tension divides into an empty neighbouring place */
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                Node *n = at[y][x];
                if (!n || !n->alive || node_problem(n, &CHEM) < 0 || rnd() >= 0.3 * dt) continue;
                int d = rand() % 4, nx, ny;
                if (!step_to(x, y, DX[d], DY[d], &nx, &ny)) continue;
                if (!is_void(nx, ny)) continue;          /* only the void can take new material */
                double half = n->u[0].p / 2;
                n->u[0].p = half;                         /* division splits the pressure */
                if (at[ny][nx]) { at[ny][nx]->alive = 1; unit_init(&at[ny][nx]->u[0], &CHEM, half); }
                else make(nx, ny, half);
                dead_since[ny][nx] = -1;
            }
        if (DRIFT > 0) {                                  /* a world that does not hold forms again as another set */
            int active = 0;
            for (int y = 0; y < N && !active; y++) for (int x = 0; x < N; x++) if (at[y][x] && at[y][x]->alive) { active = 1; break; }
            if (!active && !down) { down = 1; printf("  collapsed at t %.0f, lived %.0f\n", now, now - born); }
            if (active && down) {
                down = 0; born = now; worlds++;
                double g1 = sqrt(-2 * log(rnd() + 1e-12)) * cos(6.283185307 * rnd());
                double g2 = sqrt(-2 * log(rnd() + 1e-12)) * cos(6.283185307 * rnd());
                VOID_RELIEF *= exp(DRIFT * g1); NOISE *= exp(DRIFT * g2);
                printf("world %d from t %.0f: void %.4f noise %.4f\n", worlds, now, VOID_RELIEF, NOISE);
            }
        }
        if (step % every_s == 0 && nh < MAXS) hist[nh++] = count();   /* the top node's view: all material */
        if (rec && step % every == 0) {              /* per place: -1 void, -2 inert, else pressure */
            float f[N * N + 1];
            f[0] = (float)(step * dt);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                    f[1 + y * N + x] = is_void(x, y) ? -1.0f : inert(x, y) ? -2.0f : (float)at[y][x]->u[0].p;
            fwrite(f, sizeof f, 1, rec);
        }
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
    if (rec) fclose(rec);
    if (DRIFT > 0 && !down) printf("world %d still holds at the end, after %.0f\n", worlds, tmax - born);
    printf("\n\nwhole %s (conduct %.3g), void %.3g, noise %.3g", whole ? "on" : "off", whole_conduct, VOID_RELIEF, NOISE);
    if (whole) printf(", whole's pressure %.3g", world->u[0].p);
    printf("\n");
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
