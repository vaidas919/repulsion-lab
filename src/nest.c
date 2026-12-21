/*
 * Nest: worlds inside worlds.
 *
 * The closed world of kaleido.c, with one change: every piece of material holds
 * a world of its own, built the same way. Inside any set, other sets are embedded.
 *
 *   world (top: the whole, holding the sum)
 *    ├─ piece ── its own world (top: its whole) ── inner pieces ── ...
 *    ├─ piece ── ...
 *
 * Nothing new is added to the rules. Each world's whole is linked to its pieces
 * by the engine's ordinary parent-child handover, as in kaleido.c, so:
 *   - a piece feels the sum of the world inside it
 *   - the world inside feels the piece's tension from above
 * Lazy: the engine never computes what is inside inert material; it stays frozen.
 * Material decays last and outlasts the activity that made it.
 *
 * Usage: ./nest [-d depth] [-s seed] [-t time] [-z noise] [-c conduct] [-a] [-e every]
 *   -d 1  one level (like kaleido.c);  -d 2  every piece holds a world
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "engine.h"

#define BOUND 50.0
static const int SIZE[] = { 21, 7, 5 };      /* places per side at each depth: an index, not a scene */

static const Chem CHEM  = { 0.08, 0.05, 5.0 };        /* material: can stop being active */
static const Chem WHOLE = { 0.0, 0.05, INFINITY };    /* a whole: only what flows in; never dissolves */

static int    DEPTH = 2;
static double VOID_RELIEF = 0.04, NOISE = 0.02, WC = 0.02, DECAY = 1e12, now;
static double rnd(void) { return (double)rand() / RAND_MAX; }
static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};

typedef struct World World;
struct World {
    int     n, depth;
    Node   *top;           /* this world's whole */
    Node  **at;            /* n*n places, NULL where material never was */
    World **inner;         /* the world inside each piece */
    double *dead_since;
};

static World *new_world(Node *owner, int depth);

static void make(World *w, int x, int y, double p) {
    int i = y * w->n + x;
    char k[24]; snprintf(k, sizeof k, "m%d_%d_%d", w->depth, x, y);
    Node *n = node_new(k, w->top);
    node_unit(n, &CHEM, "p", p);
    w->at[i] = n;
    w->dead_since[i] = -1;
    if (w->depth + 1 < DEPTH) w->inner[i] = new_world(n, w->depth + 1);
}

static World *new_world(Node *owner, int depth) {
    World *w = calloc(1, sizeof *w);
    w->n = SIZE[depth]; w->depth = depth;
    w->top = node_new("whole", owner);
    w->top->chem = &WHOLE;
    w->top->conduct = WC;
    node_unit(w->top, &WHOLE, "p", WHOLE.base);
    w->at = calloc((size_t)(w->n * w->n), sizeof *w->at);
    w->inner = calloc((size_t)(w->n * w->n), sizeof *w->inner);
    w->dead_since = malloc(sizeof(double) * (size_t)(w->n * w->n));
    for (int i = 0; i < w->n * w->n; i++) w->dead_since[i] = -1;
    make(w, w->n / 2, w->n / 2, depth ? WHOLE.base : 0.5);   /* one seed */
    return w;
}

static int is_void(World *w, int x, int y) {
    Node *n = w->at[y * w->n + x];
    return !n || (!n->alive && now - w->dead_since[y * w->n + x] > DECAY);
}

static int frozen(World *w) { return w->top->parent && !w->top->parent->alive; }

/* before the engine step: touch links and contact (the void, the randomness) */
static void prepare(World *w, double dt) {
    if (frozen(w)) return;                      /* lazy: inside inert material */
    int n = w->n;
    for (int i = 0; i < n * n; i++) if (w->at[i]) node_clear_links(w->at[i]);
    for (int y = 0; y < n; y++)
        for (int x = 0; x < n; x++) {
            Node *a = w->at[y * n + x];
            if (!a || !a->alive) continue;
            if (x + 1 < n && w->at[y * n + x + 1] && w->at[y * n + x + 1]->alive) node_link(a, w->at[y * n + x + 1]);
            if (y + 1 < n && w->at[(y + 1) * n + x] && w->at[(y + 1) * n + x]->alive) node_link(a, w->at[(y + 1) * n + x]);
            int empty = 0;
            for (int d = 0; d < 4; d++) {
                int nx = x + DX[d], ny = y + DY[d];
                empty += nx < 0 || ny < 0 || nx >= n || ny >= n || is_void(w, nx, ny);
            }
            a->contact[0] += -fmin(empty * VOID_RELIEF * a->u[0].p * dt, unit_take_limit(&a->u[0], &CHEM));
            a->contact[0] += (rnd() - 0.5) * NOISE * dt;
            if (w->inner[y * n + x]) prepare(w->inner[y * n + x], dt);
        }
}

/* after the engine step: note when activity stopped, and let tension divide into the void */
static void settle(World *w, double dt) {
    if (frozen(w)) return;
    int n = w->n;
    for (int y = 0; y < n; y++)
        for (int x = 0; x < n; x++) {
            int i = y * n + x;
            Node *a = w->at[i];
            if (!a) continue;
            if (!a->alive) { if (w->dead_since[i] < 0) w->dead_since[i] = now; continue; }
            if (w->inner[i]) settle(w->inner[i], dt);
            if (node_problem(a, &CHEM) < 0 || rnd() >= 0.3 * dt) continue;   /* premise 14 */
            int d = rand() % 4, nx = x + DX[d], ny = y + DY[d];
            if (nx < 0 || ny < 0 || nx >= n || ny >= n || !is_void(w, nx, ny)) continue;
            double half = a->u[0].p / 2;
            a->u[0].p = half;
            Node *b = w->at[ny * n + nx];
            if (b) { b->alive = 1; unit_init(&b->u[0], &CHEM, half); w->dead_since[ny * n + nx] = -1; }
            else make(w, nx, ny, half);
        }
}

static void tally(World *w, int *active, int *inert) {
    for (int i = 0; i < w->n * w->n; i++)
        if (w->at[i]) { if (w->at[i]->alive) (*active)++; else (*inert)++; }
}

static void inner_tally(World *w, long *active, long *worlds) {
    for (int i = 0; i < w->n * w->n; i++)
        if (w->at[i] && w->at[i]->alive && w->inner[i]) {
            int a = 0, in = 0;
            tally(w->inner[i], &a, &in);
            *active += a; (*worlds)++;
        }
}

static void draw(World *w, double t) {
    static const char *shade = " .:-=+*#%@";
    for (int y = 0; y < w->n; y++) {
        for (int x = 0; x < w->n; x++) {
            Node *a = w->at[y * w->n + x];
            if (!a || is_void(w, x, y)) { printf("   "); continue; }
            if (!a->alive) { printf(" . "); continue; }
            double r = log(a->u[0].p / CHEM.base) / log(BOUND / CHEM.base);
            int i = 1 + (int)(r * 8.99);
            char ch = shade[i < 1 ? 1 : i > 9 ? 9 : i];
            int inner_n = 0, in = 0;
            if (w->inner[y * w->n + x]) tally(w->inner[y * w->n + x], &inner_n, &in);
            printf("%c%c ", ch, inner_n ? (inner_n > 9 ? '+' : '0' + inner_n) : ch);
        }
        putchar('\n');
    }
    int a = 0, in = 0; long ia = 0, iw = 0;
    tally(w, &a, &in); inner_tally(w, &ia, &iw);
    printf("t %7.1f  outer: active %d, inert %d   inner worlds: %ld, their active material %ld\n", t, a, in, iw, ia);
}

int main(int argc, char **argv) {
    int c, seed = 1, animate = 0, every = 50;
    double tmax = 2000;
    while ((c = getopt(argc, argv, "d:s:t:z:c:ae:")) != -1) {
        switch (c) {
        case 'd': DEPTH = atoi(optarg); if (DEPTH < 1) DEPTH = 1; if (DEPTH > 3) DEPTH = 3; break;
        case 's': seed = atoi(optarg); break;
        case 't': tmax = atof(optarg); break;
        case 'z': NOISE = atof(optarg); break;
        case 'c': WC = atof(optarg); break;
        case 'a': animate = 1; break;
        case 'e': every = atoi(optarg); break;
        default:
            fprintf(stderr, "usage: %s [-d depth] [-s seed] [-t time] [-z noise] [-c conduct] [-a] [-e every]\n", argv[0]);
            return 1;
        }
    }
    srand((unsigned)seed);
    World *world = new_world(NULL, 0);
    double dt = 0.1;
    long steps = (long)(tmax / dt);
    if (animate) printf("\033[2J");
    for (long s = 0; s < steps; s++) {
        now = s * dt;
        prepare(world, dt);
        engine_step(world->top, &CHEM, dt);
        settle(world, dt);
        if (animate && s % every == 0) { printf("\033[H"); draw(world, now); fflush(stdout); usleep(20000); }
    }
    if (animate) printf("\033[H");
    draw(world, tmax);
    printf("\ndepth %d, noise %.3g, whole conduct %.3g\n", DEPTH, NOISE, WC);
    printf("digits after a piece: active material in the world inside it (+ = more than 9)\n");
    return 0;
}
