/*
 * A robot on the shared engine: a light sensor and one need.
 *
 * Its null is full exposure at a light source. Between it and the light is a
 * field of grass blades: they block its way and cast shadows. Supply is
 * unlimited, as agents are supplied: no battery, no energy cost, no running flat.
 *
 * The robot is an engine node with one unit, exposure. It knows nothing about
 * where the light is. What it feels:
 *   - its sensor adapts, like real light receptors: brighter than a moment ago
 *     is relief, darker is pressure
 *   - full exposure relieves it all the way to null
 *   - bumping into a blade is felt as pressure
 * Each step the unit's deliberation decides:
 *   - pressure rising (getting darker, or blocked): leave -> new random heading
 *   - pressure falling (getting brighter): take -> keep going
 *   - problem solved (premise 14, at null): stop
 *
 * The control robot has the same body and the same unit, but no deliberation:
 * it keeps turning at random and never stops.
 *
 * Usage: ./robot [-s seed] [-r] [-c] [-n runs]
 *   -r  draw the field and the path      -c  run the control robot
 *   -n  run that many seeds and report both robots side by side
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "engine.h"

#define FW 100.0
#define FH 60.0
#define NBLADE 140
#define BLADE_R 1.2
#define LIGHT_X 92.0
#define LIGHT_Y 30.0

/* constants from chemistry for this world: given, not fitted.
   Escape is infinite: supply is unlimited, nothing runs out. */
static const Chem CHEM = { 0.08, 0.05, INFINITY };
#define FULL 0.85      /* exposure from which the light relieves fully (null's band) */

static double bx[NBLADE], by[NBLADE];
static double rnd(void) { return (double)rand() / RAND_MAX; }

static int blocked(double x, double y) {
    if (x < 0 || y < 0 || x > FW || y > FH) return 1;
    for (int i = 0; i < NBLADE; i++)
        if (hypot(x - bx[i], y - by[i]) < BLADE_R) return 1;
    return 0;
}

/* the light sensor's reading: falls with distance, halved by each blade in the way */
static double light_at(double x, double y) {
    double d = hypot(LIGHT_X - x, LIGHT_Y - y);
    double l = 1.0 / (1.0 + (d / 12.0) * (d / 12.0));
    for (int i = 0; i < NBLADE; i++) {
        /* distance from blade to the segment robot -> light */
        double vx = LIGHT_X - x, vy = LIGHT_Y - y, wx = bx[i] - x, wy = by[i] - y;
        double t = (vx * wx + vy * wy) / (vx * vx + vy * vy + 1e-9);
        if (t <= 0 || t >= 1) continue;
        if (hypot(wx - t * vx, wy - t * vy) < BLADE_R) l *= 0.5;
    }
    return l;
}

static void make_field(void) {
    for (int i = 0; i < NBLADE; i++) {
        do { bx[i] = 12 + rnd() * 74; by[i] = rnd() * FH; }
        while (hypot(bx[i] - LIGHT_X, by[i] - LIGHT_Y) < 6);
    }
}

typedef struct { int alive, reached; double time, x, y; } Result;

static Result run(int seed, int control, int draw) {
    srand((unsigned)seed);
    make_field();
    Node *robot = node_new("robot", NULL);
    int C = node_unit(robot, &CHEM, "exposure", 0.5);
    double x = 4, y = FH / 2, heading = (rnd() - 0.5) * M_PI, dt = 0.05, t = 0;
    static char trail[60][100];
    for (int r = 0; r < 60; r++) for (int c = 0; c < 100; c++) trail[r][c] = ' ';
    int moving = 1;
    double before = light_at(x, y);

    for (; t < 400 && robot->alive; t += dt) {
        Unit *u = &robot->u[C];
        /* the world: what the sensor makes felt */
        if (moving) {
            double nx = x + cos(heading) * 4 * dt, ny = y + sin(heading) * 4 * dt;
            if (!blocked(nx, ny)) { x = nx; y = ny; }
            else robot->contact[C] += 0.06 * dt;     /* bumping a blade is felt */
        }
        double now = light_at(x, y);
        robot->contact[C] += (before - now) * 2.0;    /* adapting sensor: change, not level */
        before = now;
        if (now > FULL)                               /* full exposure: relief to null */
            robot->contact[C] += -fmin((now - FULL) / (1 - FULL) * 1.5 * dt, unit_take_limit(u, &CHEM));
        engine_step(robot, &CHEM, dt);

        if (control) {                              /* no deliberation: random turns, never stops */
            if (rnd() < 0.5 * dt) heading = rnd() * 2 * M_PI;
        } else {
            moving = node_problem(robot, &CHEM) >= 0;     /* premise 14: stop when solved */
            if (moving && unit_decide(u, &CHEM, 1) == U_LEAVE) heading = rnd() * 2 * M_PI;
        }
        int tr = (int)(y), tc = (int)(x);
        if (tr >= 0 && tr < 60 && tc >= 0 && tc < 100) trail[tr][tc] = control ? 'c' : '*';
    }

    Result res = { robot->alive, hypot(x - LIGHT_X, y - LIGHT_Y) < 6, t, x, y };
    if (draw) {
        for (int i = 0; i < NBLADE; i++) {
            int r = (int)by[i], c = (int)bx[i];
            if (r >= 0 && r < 60 && c >= 0 && c < 100) trail[r][c] = '|';
        }
        trail[(int)LIGHT_Y][(int)LIGHT_X] = 'O';
        trail[(int)FH / 2][4] = 'S';
        for (int r = 0; r < 60; r += 2) {           /* every other row keeps it readable */
            for (int c = 0; c < 100; c++) putchar(trail[r][c] != ' ' ? trail[r][c] : trail[r + 1][c]);
            putchar('\n');
        }
        printf("\nS start   O light   | grass blade   %c path\n", control ? 'c' : '*');
        printf("%s robot: %s, exposure pressure %.3f, at (%.0f, %.0f) after %.0f time units\n",
               control ? "control" : "pull-null",
               res.reached ? "at the light" : "not at the light",
               robot->u[C].p, x, y, t);
    }
    return res;
}

int main(int argc, char **argv) {
    int c, seed = 1, draw = 0, control = 0, many = 0;
    while ((c = getopt(argc, argv, "s:rcn:")) != -1) {
        if (c == 's') seed = atoi(optarg);
        else if (c == 'r') draw = 1;
        else if (c == 'c') control = 1;
        else if (c == 'n') many = atoi(optarg);
        else { fprintf(stderr, "usage: %s [-s seed] [-r] [-c] [-n runs]\n", argv[0]); return 1; }
    }
    if (!many) { run(seed, control, 1); (void)draw; return 0; }

    int a[2] = {0}, r[2] = {0};
    for (int s = 1; s <= many; s++)
        for (int k = 0; k < 2; k++) {
            Result res = run(s, k, 0);
            a[k] += res.alive; r[k] += res.alive && res.reached;
        }
    printf("%d fields, same seed for both robots each time\n\n", many);
    (void)a;
    printf("              at the light, at the end\n");
    printf("  pull-null   %3d/%d\n", r[0], many);
    printf("  control     %3d/%d\n", r[1], many);
    return 0;
}
