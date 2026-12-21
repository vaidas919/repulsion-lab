/*
 * Sets: worlds composed from symbols, with no words inside the model.
 *
 * A symbol is any token (◦, ◇, ✿, ...). sets.kv says what each symbol is:
 *   an atom carries units:           ◦ => [units => [w, l, t]]
 *   a set is made of other sets:     ◇ => [kids => [◦ @ 0 0, ◦ @ 0 -1]]
 * Offsets place kids relative to the set (x right, y down).
 *
 * A world file places symbols:
 *   world => [size => [80, 36], ground => 22, light_hours => 16, soil => 0.8, warmth => 0.8,
 *             place => [◇ @ 40 22, ◇ @ 30 22]]
 * Conditions: soil and warmth relieve when positive, add pressure when negative (-1..1).
 * exchange => 1: one's pull is another's null. Relief a cell takes lands as pressure on
 * the touching cells of other sets. Within a set, nothing is taken from each other.
 *
 * legend.kv says what humans call each symbol. The engine never reads it.
 *
 * Every placed set becomes a node holding its parts, like the whole holds its
 * pieces in kaleido.c: the set and its parts hand pressure to each other through
 * the engine's ordinary parent-child rule. Atoms are cells in the world: water in
 * the soil, light from above, temperature everywhere, as in life.c. Growth answers
 * a problem (premise 14): a cell grows toward where its problem is relieved more,
 * and the new cell belongs to the same set.
 *
 * A world holds if every placed set is still alive at the end, every pressure is
 * bounded, and the world's size is steady and at least what was placed.
 *
 * Usage: ./compose sets/sets.kv sets/worlds/one.kv [-t time] [-s seed] [-r]
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "engine.h"

#define MAXSYM 32
#define MAXKID 64
#define MAXW 120
#define MAXH 60
#define MAXPLACE 256
#define BOUND 50.0

static const Chem CHEM  = { 0.08, 0.05, 5.0 };
static const Chem WHOLE = { 0.0, 0.05, INFINITY };

typedef struct { char sym[16]; int dx, dy; } Kid;
typedef struct { char sym[16]; int nu; char units[MAXU][8]; int nk; Kid kids[MAXKID]; } SetDef;
static SetDef defs[MAXSYM]; static int ndefs;

static int W = 80, H = 36, GROUND = 22, nplace;
static double LIGHT_HOURS = 16, SOIL = 0.8, WARMTH = 0.8;   /* the world's conditions (world file) */
static int EXCHANGE = 0;   /* 1: one's pull is another's null: relief a cell takes lands as pressure
                              on the touching cells of other sets (world file: exchange => 1) */
static Kid place[MAXPLACE];

static Node  *cell[MAXH][MAXW];
static int    owner[MAXH][MAXW];          /* index of the placed set a cell belongs to */
static Node  *top[MAXPLACE];              /* the node of each placed set */
static Node  *world;
static double rnd(void) { return (double)rand() / RAND_MAX; }

/* ---- a tiny reader for key => value files with symbols as keys ---- */

static char *src; static int pos;
static void ws(void) { while (src[pos] && (src[pos] == ' ' || src[pos] == '\t' || src[pos] == '\n' || src[pos] == '\r' || src[pos] == '#')) {
    if (src[pos] == '#') { while (src[pos] && src[pos] != '\n') pos++; } else pos++; } }
static int tok(char *out, int max) {           /* a symbol, word or number */
    ws(); int n = 0;
    while (src[pos] && !strchr(" \t\r\n[],#", src[pos]) && !(src[pos] == '=' && src[pos + 1] == '>')) {
        if (n < max - 1) out[n++] = src[pos];
        pos++;
    }
    out[n] = 0; return n;
}
static int eat(const char *s) { ws(); if (!strncmp(src + pos, s, strlen(s))) { pos += (int)strlen(s); return 1; } return 0; }

static char *slurp(const char *path) {
    FILE *f = fopen(path, "rb"); if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    char *b = malloc((size_t)n + 1); if (fread(b, 1, (size_t)n, f) != (size_t)n) exit(1); b[n] = 0; fclose(f); return b;
}

/* kids or places: [sym @ dx dy, sym @ dx dy] */
static int read_refs(Kid *out, int max) {
    int n = 0; char a[16], b[16];
    if (!eat("[")) return 0;
    while (!eat("]")) {
        if (n >= max) { fprintf(stderr, "too many entries\n"); exit(1); }
        tok(out[n].sym, sizeof out[n].sym);
        if (!eat("@")) { fprintf(stderr, "expected @ after %s\n", out[n].sym); exit(1); }
        tok(a, sizeof a); tok(b, sizeof b);
        out[n].dx = atoi(a); out[n].dy = atoi(b); n++;
        eat(",");
    }
    return n;
}

static void load_sets(const char *path) {
    src = slurp(path); pos = 0;
    for (;;) {
        ws(); if (!src[pos]) break;
        SetDef *d = &defs[ndefs++];
        tok(d->sym, sizeof d->sym);
        if (!eat("=>") || !eat("[")) { fprintf(stderr, "bad set %s\n", d->sym); exit(1); }
        while (!eat("]")) {
            char key[16]; tok(key, sizeof key);
            if (!eat("=>")) { fprintf(stderr, "expected => after %s\n", key); exit(1); }
            if (!strcmp(key, "units")) {
                eat("[");
                while (!eat("]")) { tok(d->units[d->nu++], 8); eat(","); }
            } else if (!strcmp(key, "kids")) d->nk = read_refs(d->kids, MAXKID);
            eat(",");
        }
    }
}

static void load_world(const char *path) {
    src = slurp(path); pos = 0;
    char w[16]; tok(w, sizeof w); eat("=>"); eat("[");
    while (!eat("]")) {
        char key[16], a[16], b[16]; tok(key, sizeof key); eat("=>");
        if (!strcmp(key, "size")) { eat("["); tok(a, 16); eat(","); tok(b, 16); eat("]"); W = atoi(a); H = atoi(b); }
        else if (!strcmp(key, "ground")) { tok(a, 16); GROUND = atoi(a); }
        else if (!strcmp(key, "place")) nplace = read_refs(place, MAXPLACE);
        else if (!strcmp(key, "light_hours")) { tok(a, 16); LIGHT_HOURS = atof(a); }
        else if (!strcmp(key, "soil")) { tok(a, 16); SOIL = atof(a); }
        else if (!strcmp(key, "warmth")) { tok(a, 16); WARMTH = atof(a); }
        else if (!strcmp(key, "exchange")) { tok(a, 16); EXCHANGE = atoi(a); }
        eat(",");
    }
    if (W > MAXW) W = MAXW;
    if (H > MAXH) H = MAXH;
}

static SetDef *def(const char *sym) {
    for (int i = 0; i < ndefs; i++) if (!strcmp(defs[i].sym, sym)) return &defs[i];
    fprintf(stderr, "unknown symbol %s\n", sym); exit(1);
}

/* ---- building: every set is a node holding its parts ---- */

static void build(const char *sym, int x, int y, Node *parent, int who) {
    SetDef *d = def(sym);
    if (d->nu) {                                   /* an atom: a cell in the world */
        if (x < 0 || y < 0 || x >= W || y >= H || cell[y][x]) return;
        Node *n = node_new(sym, parent);
        for (int i = 0; i < d->nu; i++) node_unit(n, &CHEM, d->units[i], CHEM.base);
        cell[y][x] = n; owner[y][x] = who;
        return;
    }
    Node *n = node_new(sym, parent);               /* a set: holds its parts */
    n->chem = &WHOLE; n->conduct = 0.02;
    SetDef *a = d;                                  /* the set carries the units of its first atom */
    while (!a->nu && a->nk) a = def(a->kids[0].sym);
    for (int i = 0; i < a->nu; i++) node_unit(n, &WHOLE, a->units[i], WHOLE.base);
    if (!parent || parent == world) top[who] = n;
    for (int k = 0; k < d->nk; k++) build(d->kids[k].sym, x + d->kids[k].dx, y + d->kids[k].dy, n, who);
}

/* ---- the world: soil water, light from above, a mild temperature ---- */

static double comfort_contact(const Unit *u, double comfort, double dt) {
    if (comfort < -1) comfort = -1;
    return comfort > 0 ? -fmin(comfort * 0.12 * dt * 10, unit_take_limit(u, &CHEM)) : -comfort * 0.05 * dt * 10;
}

static void step(long t, double dt) {
    static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};
    double L = fmod((double)t, 240) < 240 * LIGHT_HOURS / 24 ? 1.0 : 0.0;   /* hours of light in 24 */
    static double light[MAXH][MAXW];
    for (int x = 0; x < W; x++) {
        double l = L;
        for (int y = 0; y < H; y++) {
            light[y][x] = y >= GROUND ? 0 : l;
            if (y < GROUND && cell[y][x] && cell[y][x]->alive) l *= 0.5;
        }
    }
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            Node *n = cell[y][x];
            if (!n) continue;
            node_clear_links(n);
        }
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            Node *n = cell[y][x];
            if (!n || !n->alive) continue;
            if (x + 1 < W && cell[y][x + 1] && cell[y][x + 1]->alive) node_link(n, cell[y][x + 1]);
            if (y + 1 < H && cell[y + 1][x] && cell[y + 1][x]->alive) node_link(n, cell[y + 1][x]);
            int w = node_ui(n, "w"), l = node_ui(n, "l"), tt = node_ui(n, "t");
            if (w >= 0 && y >= GROUND) n->contact[w] += comfort_contact(&n->u[w], SOIL, dt);   /* water only in soil */
            if (l >= 0) n->contact[l] += light[y][x] > 0 ? comfort_contact(&n->u[l], light[y][x], dt) : 0;
            if (tt >= 0) n->contact[tt] += comfort_contact(&n->u[tt], WARMTH, dt);
        }
    if (EXCHANGE) {                          /* relief taken here is pressure on the others it touches */
        static double extra[MAXH][MAXW][MAXU];
        memset(extra, 0, sizeof extra);
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                Node *n = cell[y][x];
                if (!n || !n->alive) continue;
                int others[4][2], no = 0;
                for (int d = 0; d < 4; d++) {
                    int nx = x + DX[d], ny = y + DY[d];
                    if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
                    Node *m = cell[ny][nx];
                    if (m && m->alive && owner[ny][nx] != owner[y][x]) { others[no][0] = nx; others[no][1] = ny; no++; }
                }
                for (int k = 0; k < n->nu && no; k++)
                    if (n->contact[k] < 0)
                        for (int o = 0; o < no; o++) {
                            Node *m = cell[others[o][1]][others[o][0]];
                            int j = node_ui(m, n->ukey[k]);
                            if (j >= 0) extra[others[o][1]][others[o][0]][j] += -n->contact[k] / no;
                        }
            }
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++)
            if (cell[y][x] && cell[y][x]->alive)
                for (int k = 0; k < cell[y][x]->nu; k++) cell[y][x]->contact[k] += extra[y][x][k];
    }
    engine_step(world, &CHEM, dt);
    /* growth answers a problem: toward where it is relieved more; the new cell joins the same set */
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            Node *n = cell[y][x];
            if (!n || !n->alive || rnd() >= 0.4 * dt) continue;
            int k = node_problem(n, &CHEM);
            if (k < 0) continue;
            const char *need = n->ukey[k];
            double here = !strcmp(need, "w") ? (y >= GROUND) : !strcmp(need, "l") ? light[y][x] : -1;
            if (here < 0) continue;                             /* nowhere to move for temperature */
            int bx = -1, by = -1; double best = here;
            for (int d = 0; d < 4; d++) {
                int nx = x + DX[d], ny = y + DY[d];
                if (nx < 0 || ny < 0 || nx >= W || ny >= H || cell[ny][nx]) continue;
                double r = !strcmp(need, "w") ? (ny >= GROUND) : light[ny][nx];
                if (r > best) { best = r; bx = nx; by = ny; }
            }
            if (bx < 0) continue;
            Node *m = node_new(n->key, n->parent);              /* the same set grows */
            for (int i = 0; i < n->nu; i++) { node_unit(m, &CHEM, n->ukey[i], n->u[i].p); unit_spend(&n->u[i], 0.15); }
            cell[by][bx] = m; owner[by][bx] = owner[y][x];
        }
}

static int set_alive(int who) {
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++)
        if (cell[y][x] && cell[y][x]->alive && owner[y][x] == who) return 1;
    return 0;
}

static int active_cells(void) {
    int c = 0;
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) c += cell[y][x] && cell[y][x]->alive;
    return c;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s sets.kv world.kv [-t time] [-s seed] [-r]\n", argv[0]); return 1; }
    load_sets(argv[1]); load_world(argv[2]);
    int c, seed = 1, draw = 0; double tmax = 2000;
    optind = 3;
    while ((c = getopt(argc, argv, "t:s:r")) != -1) {
        if (c == 't') tmax = atof(optarg); else if (c == 's') seed = atoi(optarg); else if (c == 'r') draw = 1;
    }
    srand((unsigned)seed);
    world = node_new("world", NULL);
    for (int i = 0; i < nplace; i++) build(place[i].sym, place[i].dx, place[i].dy, world, i);
    int placed = active_cells();

    double dt = 0.1; long steps = (long)(tmax / dt);
    int hist[64], nh = 0;
    for (long t = 0; t < steps; t++) {
        step(t, dt);
        if (t % (steps / 64 > 0 ? steps / 64 : 1) == 0 && nh < 64) hist[nh++] = active_cells();
    }

    int alive_sets = 0; double worst = 0;
    for (int i = 0; i < nplace; i++) alive_sets += set_alive(i);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++)
        if (cell[y][x] && cell[y][x]->alive)
            for (int k = 0; k < cell[y][x]->nu; k++) if (cell[y][x]->u[k].p > worst) worst = cell[y][x]->u[k].p;
    int now_cells = active_cells(), lo = now_cells, hi = now_cells;
    for (int i = nh * 2 / 3; i < nh; i++) { if (hist[i] < lo) lo = hist[i]; if (hist[i] > hi) hi = hist[i]; }
    int steady = hi - lo <= (hi / 10 > 1 ? hi / 10 : 1);
    int holds = alive_sets == nplace && worst < BOUND && steady && now_cells >= placed;

    if (draw) {
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W; x++) {
                Node *n = cell[y][x];
                if (n && n->alive) fputs(place[owner[y][x]].sym, stdout);
                else if (n) fputs("·", stdout);
                else fputs(y >= GROUND ? "_" : " ", stdout);
            }
            putchar('\n');
        }
        printf("\nsymbol: active cell of a placed set   · inert   _ below ground\n");
    }
    printf("placed sets %d, alive %d   cells placed %d, now %d (last third %d..%d)   highest pressure %.3g\n",
           nplace, alive_sets, placed, now_cells, lo, hi, worst);
    printf("world %s\n", holds ? "HOLDS" : "does not hold");
    return 0;
}
