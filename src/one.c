/*
 * One: a creature and its environment as one set.
 *
 * Everything here is an engine node under the same rules (fundamentals 15):
 *
 *   world
 *    ├─ sun        holds its light at null: the source
 *    ├─ field      a grid of ground cells, each with a "light" unit; touching
 *    │             cells hand light pressure to each other; grass blades are
 *    │             gaps that pass nothing, so shadows form by themselves
 *    └─ creature   holds the problem (the "owner" is just this top part)
 *         ├─ eye   touches the cell under the creature; same "light" unit
 *         └─ legs  carry the creature
 *
 * Nobody computes light. The sun's null spreads through the field by handover
 * and fades with distance. The eye exchanges pressure with the ground it stands
 * on, the creature with its eye, and the creature steers by what flows in:
 * rising -> turn, falling -> keep going, at null -> stop (premise 14).
 * The creature also darkens the ground it stands on: every movement moves the string.
 *
 * The world works if every pressure stays bounded.
 *
 * Usage: ./one [-s seed] [-a] [-t time] [-e every]
 *   -a  animate in the terminal (ANSI)      -e  steps between frames
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "engine.h"

#define GW 64
#define GH 24
#define SUN_X 58
#define SUN_Y 12
#define DARK 2.0          /* light pressure where no light reaches */
#define FADE 0.0008       /* how fast unlit ground drifts back to dark */
#define BOUND 50.0

/* materials: given, not fitted. Ground and sun do not suffer on their own. */
static const Chem CREATURE = { 0.08, 0.05, INFINITY };
static const Chem GROUND   = { 0.0,  0.05, INFINITY };

static Node *cell[GH][GW];
static int blade[GH][GW];
static double rnd(void) { return (double)rand() / RAND_MAX; }

static void draw(double t, double cx, double cy, Node *creature, Node *eye, const char *doing) {
    static const char *shade = "@%#*+=-:. ";       /* bright to dark */
    for (int y = 0; y < GH; y++) {
        for (int x = 0; x < GW; x++) {
            char ch;
            if ((int)cx == x && (int)cy == y) ch = 'C';
            else if (x == SUN_X && y == SUN_Y) ch = 'O';
            else if (blade[y][x]) ch = '|';
            else {
                double p = cell[y][x]->u[0].p;
                int i = (int)((p - GROUND.base) / (DARK - GROUND.base) * 9.99);
                ch = shade[i < 0 ? 0 : i > 9 ? 9 : i];
            }
            putchar(ch);
        }
        putchar('\n');
    }
    printf("t %6.1f  creature %.3f  eye %.3f  %s\n", t, creature->u[0].p, eye->u[0].p, doing);
}

int main(int argc, char **argv) {
    int c, seed = 1, animate = 0, every = 20;
    double tmax = 300;
    while ((c = getopt(argc, argv, "s:at:e:")) != -1) {
        if (c == 's') seed = atoi(optarg);
        else if (c == 'a') animate = 1;
        else if (c == 't') tmax = atof(optarg);
        else if (c == 'e') every = atoi(optarg);
        else { fprintf(stderr, "usage: %s [-s seed] [-a] [-t time] [-e every]\n", argv[0]); return 1; }
    }
    srand((unsigned)seed);

    /* the one set */
    Node *world = node_new("world", NULL);
    Node *sun = node_new("sun", world);
    sun->chem = &GROUND;
    node_unit(sun, &GROUND, "light", GROUND.base);
    Node *field = node_new("field", world);
    for (int y = 0; y < GH; y++)
        for (int x = 0; x < GW; x++) {
            blade[y][x] = x > 8 && hypot(x - SUN_X, y - SUN_Y) > 4 && rnd() < 0.10;
            char k[24]; snprintf(k, sizeof k, "cell_%d_%d", x, y);
            cell[y][x] = node_new(k, field);
            cell[y][x]->chem = &GROUND;
            node_unit(cell[y][x], &GROUND, "light", DARK);
        }
    for (int y = 0; y < GH; y++)                    /* ground touches ground; blades pass nothing */
        for (int x = 0; x < GW; x++) {
            if (blade[y][x]) continue;
            if (x + 1 < GW && !blade[y][x + 1]) node_link(cell[y][x], cell[y][x + 1]);
            if (y + 1 < GH && !blade[y + 1][x]) node_link(cell[y][x], cell[y + 1][x]);
        }
    node_link(sun, cell[SUN_Y][SUN_X]);             /* the sun touches the ground at its foot */

    /* let the light settle into the field before anything walks in it */
    for (int s = 0; s < 25000; s++) {
        double wdt = 0.8;                                  /* larger steps while nothing walks */
        sun->contact[0] = -(sun->u[0].p - GROUND.base);   /* the source holds at null */
        for (int y = 0; y < GH; y++) for (int x = 0; x < GW; x++)
            if (!blade[y][x]) cell[y][x]->contact[0] = FADE * (DARK - cell[y][x]->u[0].p) * wdt;
        engine_step(world, &GROUND, wdt);
    }

    Node *creature = node_new("creature", world);
    creature->chem = &CREATURE;
    node_unit(creature, &CREATURE, "light", 1.0);
    Node *eye = node_new("eye", creature);
    eye->chem = &CREATURE;
    node_unit(eye, &CREATURE, "light", 1.0);
    Node *legs = node_new("legs", creature);
    (void)legs;

    double cx = 16.5, cy = GH / 2.0 + (rnd() - 0.5) * 8, heading = (rnd() - 0.5) * M_PI, dt = 0.1;
    long step = 0;
    const char *doing = "walking";
    if (animate) printf("\033[2J");

    for (double t = 0; t < tmax; t += dt, step++) {
        /* the eye touches the ground it stands on */
        Node *under = cell[(int)cy][(int)cx];
        node_clear_links(eye);
        for (int y = 0; y < GH; y++) for (int x = 0; x < GW; x++) {
            Node *n = cell[y][x];                   /* drop any old eye link from the ground */
            for (int m = 0; m < n->nnear; m++)
                if (n->near[m] == eye) { n->near[m] = n->near[--n->nnear]; m--; }
        }
        node_link(eye, under);

        sun->contact[0] = -(sun->u[0].p - GROUND.base);
        for (int y = 0; y < GH; y++) for (int x = 0; x < GW; x++)
            if (!blade[y][x]) cell[y][x]->contact[0] = FADE * (DARK - cell[y][x]->u[0].p) * dt;

        int moving = node_problem(creature, &CREATURE) >= 0;   /* premise 14 */
        if (moving) {
            double nx = cx + cos(heading) * 0.6 * dt, ny = cy + sin(heading) * 0.6 * dt;
            if (nx >= 0 && ny >= 0 && nx < GW && ny < GH && !blade[(int)ny][(int)nx]) { cx = nx; cy = ny; }
            else creature->contact[0] += 0.06 * dt;            /* bumping is felt */
        }
        engine_step(world, &GROUND, dt);

        if (!moving) doing = "at null: still";
        else if (unit_decide(&creature->u[0], &CREATURE, 1) == U_LEAVE) {
            heading = rnd() * 2 * M_PI;
            doing = "pressure rising: turn";
        } else doing = "pressure falling: keep going";

        if (animate && step % every == 0) {
            printf("\033[H");
            draw(t, cx, cy, creature, eye, doing);
            fflush(stdout);
            usleep(30000);
        }
    }

    double worst = creature->u[0].p;
    for (int y = 0; y < GH; y++) for (int x = 0; x < GW; x++)
        if (cell[y][x]->u[0].p > worst) worst = cell[y][x]->u[0].p;
    if (animate) printf("\033[H");
    draw(tmax, cx, cy, creature, eye, doing);
    printf("\nO sun   C creature   | grass blade   ground: @ bright ... dark blank\n");
    printf("world %s: highest pressure %.3g, creature %.1f cells from the sun\n",
           worst < BOUND ? "WORKS (every pressure bounded)" : "FAILS (a pressure escaped)",
           worst, hypot(cx - SUN_X, cy - SUN_Y));
    return 0;
}
