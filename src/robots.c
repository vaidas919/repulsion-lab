/*
 * Robots sharing one light: a world that works or doesn't.
 *
 * Several robots, each the same as in robot.c: one unit (exposure), an adapting
 * light sensor, bumps felt, full exposure relieves to null, stop when solved
 * (premise 14). Supply is unlimited, so nothing dies: a pressure either stays
 * bounded or runs off toward infinity.
 *
 * Channels (see fundamentals/INTERACTION.md):
 *   through the world  always on: robots block each other's way and cast shadows
 *   through touch      -t: robots close together are linked, and the engine hands
 *                      exposure pressure between them like between any touching units
 *
 * The whole world is one point of the set: it works only if every robot's
 * pressure stays bounded to the end of the run.
 *
 * Usage:
 *   ./robots [-N robots] [-L light] [-s seed] [-t] [-r]   one world (-r draws it)
 *   ./robots -m [-t]                                       map: robots x light
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "engine.h"

#define FW 100.0
#define FH 60.0
#define NBLADE 100
#define BLADE_R 1.2
#define ROBOT_R 1.5
#define TOUCH 4.0
#define LIGHT_X 92.0
#define LIGHT_Y 30.0
#define FULL 0.85
#define BOUND 50.0         /* past this, a pressure is counted as escaping */
#define MAXR 16

static const Chem CHEM = { 0.08, 0.05, INFINITY };   /* unlimited supply: no death */

static double bx[NBLADE], by[NBLADE];
static double rx[MAXR], ry[MAXR], head[MAXR], before[MAXR];
static int nrob;
static double rnd(void) { return (double)rand() / RAND_MAX; }

static int blocked(int self, double x, double y) {
    if (x < 0 || y < 0 || x > FW || y > FH) return 1;
    for (int i = 0; i < NBLADE; i++) if (hypot(x - bx[i], y - by[i]) < BLADE_R) return 1;
    for (int j = 0; j < nrob; j++) if (j != self && hypot(x - rx[j], y - ry[j]) < 2 * ROBOT_R) return 1;
    return 0;
}

static int in_way(double x, double y, double ox, double oy, double r) {
    double vx = LIGHT_X - x, vy = LIGHT_Y - y, wx = ox - x, wy = oy - y;
    double t = (vx * wx + vy * wy) / (vx * vx + vy * vy + 1e-9);
    return t > 0 && t < 1 && hypot(wx - t * vx, wy - t * vy) < r;
}

/* light at a robot: distance, blade shadows, and shadows of the other robots */
static double light_at(int self, double x, double y, double L) {
    double d = hypot(LIGHT_X - x, LIGHT_Y - y);
    double l = L / (1.0 + (d / 12.0) * (d / 12.0));
    for (int i = 0; i < NBLADE; i++) if (in_way(x, y, bx[i], by[i], BLADE_R)) l *= 0.5;
    for (int j = 0; j < nrob; j++) if (j != self && in_way(x, y, rx[j], ry[j], ROBOT_R)) l *= 0.4;
    return l;
}

/* run one world; returns 1 if every pressure stayed bounded */
static int world(int n, double L, int seed, int touch, int draw, double *worst) {
    srand((unsigned)seed);
    for (int i = 0; i < NBLADE; i++) {
        do { bx[i] = 12 + rnd() * 74; by[i] = rnd() * FH; } while (hypot(bx[i] - LIGHT_X, by[i] - LIGHT_Y) < 6);
    }
    nrob = 0;
    Node *root = node_new("world", NULL);
    Node *rb[MAXR];
    for (int k = 0; k < n; k++) {
        nrob = k;                                      /* place among the robots already placed */
        do { rx[k] = 2 + rnd() * 8; ry[k] = 5 + rnd() * (FH - 10); } while (blocked(k, rx[k], ry[k]));
        nrob = k + 1;
        head[k] = (rnd() - 0.5) * M_PI;
        char key[16]; snprintf(key, sizeof key, "robot_%d", k);
        rb[k] = node_new(key, root);
        node_unit(rb[k], &CHEM, "exposure", 0.5);
    }
    for (int k = 0; k < n; k++) before[k] = light_at(k, rx[k], ry[k], L);

    double dt = 0.1;
    int ok = 1;
    for (double t = 0; t < 400; t += dt) {
        if (touch) {                                   /* touching robots are linked this step */
            for (int k = 0; k < n; k++) node_clear_links(rb[k]);
            for (int a = 0; a < n; a++)
                for (int b = a + 1; b < n; b++)
                    if (hypot(rx[a] - rx[b], ry[a] - ry[b]) < TOUCH) node_link(rb[a], rb[b]);
        }
        for (int k = 0; k < n; k++) {
            Node *r = rb[k];
            Unit *u = &r->u[0];
            if (node_problem(r, &CHEM) >= 0) {         /* premise 14: move only while there is a problem */
                double nx = rx[k] + cos(head[k]) * 4 * dt, ny = ry[k] + sin(head[k]) * 4 * dt;
                if (!blocked(k, nx, ny)) { rx[k] = nx; ry[k] = ny; }
                else r->contact[0] += 0.06 * dt;      /* bumping a blade or a robot is felt */
            }
            double now = light_at(k, rx[k], ry[k], L);
            r->contact[0] += (before[k] - now) * 2.0;  /* adapting sensor */
            before[k] = now;
            if (now > FULL)
                r->contact[0] += -fmin((now - FULL) / (1 - FULL) * 1.5 * dt, unit_take_limit(u, &CHEM));
        }
        engine_step(root, &CHEM, dt);
        for (int k = 0; k < n; k++)
            if (node_problem(rb[k], &CHEM) >= 0 && unit_decide(&rb[k]->u[0], &CHEM, 1) == U_LEAVE)
                head[k] = rnd() * 2 * M_PI;
    }
    *worst = 0;
    for (int k = 0; k < n; k++) {
        if (rb[k]->u[0].p > *worst) *worst = rb[k]->u[0].p;
        if (rb[k]->u[0].p > BOUND) ok = 0;
    }
    if (draw) {
        char g[30][100];
        for (int r = 0; r < 30; r++) for (int c = 0; c < 100; c++) g[r][c] = ' ';
        for (int i = 0; i < NBLADE; i++) g[(int)by[i] / 2][(int)bx[i]] = '|';
        g[(int)LIGHT_Y / 2][(int)LIGHT_X] = 'O';
        for (int k = 0; k < n; k++) {
            int r = (int)ry[k] / 2, c = (int)rx[k];
            if (r >= 0 && r < 30 && c >= 0 && c < 100) g[r][c] = rb[k]->u[0].p > BOUND ? 'x' : (char)('0' + k % 10);
        }
        for (int r = 0; r < 30; r++) { fwrite(g[r], 1, 100, stdout); putchar('\n'); }
        printf("\nO light   | grass blade   digits: robots that stayed bounded   x: escaped\n");
        for (int k = 0; k < n; k++)
            printf("  robot %d: exposure pressure %.3g%s\n", k, rb[k]->u[0].p, rb[k]->u[0].p > BOUND ? "  (escaped)" : "");
        printf("\nworld %s (%d robots, light %.2f, touch %s)\n", ok ? "WORKS: every pressure bounded" : "FAILS: a pressure escaped",
               n, L, touch ? "on" : "off");
    }
    return ok;
}

int main(int argc, char **argv) {
    int c, n = 4, seed = 1, touch = 0, draw = 0, map = 0;
    double L = 1.0;
    while ((c = getopt(argc, argv, "N:L:s:trm")) != -1) {
        switch (c) {
        case 'N': n = atoi(optarg); if (n > MAXR) n = MAXR; break;
        case 'L': L = atof(optarg); break;
        case 's': seed = atoi(optarg); break;
        case 't': touch = 1; break;
        case 'r': draw = 1; break;
        case 'm': map = 1; break;
        default:
            fprintf(stderr, "usage: %s [-N robots] [-L light] [-s seed] [-t] [-r] | -m [-t]\n", argv[0]);
            return 1;
        }
    }
    double worst;
    if (!map) {
        int ok = world(n, L, seed, touch, draw, &worst);
        if (!draw) printf("world %s, worst pressure %.3g\n", ok ? "works" : "fails", worst);
        return 0;
    }
    static const double LS[] = { 0.9, 1.0, 1.2, 1.5, 2.0, 3.0 };
    const int SEEDS = 4;
    printf("Worlds that work (touch %s). # all %d fields work, + some, . none\n\n", touch ? "on" : "off", SEEDS);
    printf("  light  robots: ");
    for (int k = 1; k <= 10; k++) printf("%-3d", k);
    printf("\n");
    for (int li = 5; li >= 0; li--) {
        printf("  %-5.1f          ", LS[li]);
        for (int k = 1; k <= 10; k++) {
            int good = 0;
            for (int s = 1; s <= SEEDS; s++) good += world(k, LS[li], s, touch, 0, &worst);
            printf("%-3c", good == SEEDS ? '#' : good ? '+' : '.');
        }
        printf("\n");
        fflush(stdout);
    }
    return 0;
}
