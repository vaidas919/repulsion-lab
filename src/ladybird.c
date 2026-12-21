/*
 * The ladybird, rebuilt on the shared engine.
 *
 * She is a tree of engine nodes: she (hunger) with legs (tiredness) and
 * wings (tiredness). The engine handles feeling, handover and insisting the
 * same way it does for a continent. This file is only her world:
 *   - a blade of grass with segments at different inclines
 *   - what each action does to which unit (the contacts)
 *   - the route she knows: climb, fly, eat (pull, taken as given)
 *
 * Insisting is the engine's rule, not hers: the legs refuse when their
 * tiredness exceeds her hunger plus her tolerance, and give in again once
 * it falls below her hunger. The hungrier she is, the longer she pushes.
 *
 * Usage: ./ladybird [-d sim_seconds] [-s seed] [-q]
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "engine.h"

#define NSEG 6
#define SEG_LEN 58.0
#define PI 3.14159265358979323846

/* constants from chemistry for this world: given, not fitted */
static const Chem CHEM = { 0.06, 0.1, 50.0 };   /* same growth as the first ladybird */

enum { CLIMB, REST, FLY, EAT, FREE };
static const char *ACT[] = { "climb", "rest", "fly", "eat", "free" };

static double angle[NSEG], pos, flight, wait_t, t;
static int blade_no, quiet;

static void new_blade(void) {
    for (int i = 0; i < NSEG; i++) angle[i] = ((double)rand() / RAND_MAX * 2 - 1) * 45 * PI / 180;
    pos = 0; blade_no++;
}

static void event(const char *msg) { if (!quiet) printf("[%6.1fs] %s\n", t, msg); }

/* exponential load: the contact that makes pressure grow by rate while loaded */
static double load(const Unit *u, double rate, double dt) { return u->p * (exp(rate * dt) - 1); }

/* relief: the contact that takes away a share of pressure, never past null */
static double relief(const Unit *u, double share, double dt) {
    return -fmin(u->p * share * dt, unit_take_limit(u, &CHEM));
}

int main(int argc, char **argv) {
    double duration = 120;
    int c, seed = 1;
    while ((c = getopt(argc, argv, "d:s:q")) != -1) {
        if (c == 'd') duration = atof(optarg);
        else if (c == 's') seed = atoi(optarg);
        else if (c == 'q') quiet = 1;
        else { fprintf(stderr, "usage: %s [-d sim_seconds] [-s seed] [-q]\n", argv[0]); return 1; }
    }
    srand((unsigned)seed);

    Node *she = node_new("she", NULL);
    Node *legs = node_new("legs", she);
    Node *wings = node_new("wings", she);
    int H = node_unit(she, &CHEM, "hunger", 0.8);
    int LT = node_unit(legs, &CHEM, "tiredness", CHEM.base);
    int WT = node_unit(wings, &CHEM, "tiredness", CHEM.base);
    she->tolerance = 2.5;

    new_blade();
    int act = CLIMB, was = -1;
    double dt = 0.02;
    event("while (1) started on the shared engine");

    for (; t < duration && she->alive; t += dt) {
        Unit *hu = &she->u[H], *lu = &legs->u[LT], *wu = &wings->u[WT];

        if (act == CLIMB || act == REST)
            act = node_refuses(she) ? REST : CLIMB;   /* the engine's insisting rule */
        if (act != was && act == REST) {
            char m[96];
            snprintf(m, sizeof m, "legs %.2f > hunger %.2f + tolerance: legs refuse, rest", lu->p, hu->p);
            event(m);
        }
        if (act != was && act == CLIMB && was == REST) event("legs below hunger: she insists, climb again");
        was = act;

        switch (act) {
        case CLIMB: {
            int i = (int)(pos / SEG_LEN); if (i >= NSEG) i = NSEG - 1;
            double slope = cos(angle[i]);                 /* 1 = vertical */
            legs->contact[LT] += load(lu, 0.55 * (0.3 + slope), dt);
            wings->contact[WT] += relief(wu, 0.6, dt);
            pos += 26 * (1.35 - 0.85 * slope) * dt;
            if (pos >= NSEG * SEG_LEN) {
                legs->contact[LT] += -unit_take_limit(lu, &CHEM);   /* outcome: sudden relief */
                act = FLY; flight = 0;
                event("outcome: reached tip -> legs relief (sudden), route moves to fly");
            }
            break;
        }
        case REST:
            legs->contact[LT] += relief(lu, 0.5, dt);
            wings->contact[WT] += relief(wu, 0.6, dt);
            break;
        case FLY:
            wings->contact[WT] += load(wu, 0.35, dt);
            legs->contact[LT] += relief(lu, 0.5, dt);    /* handover: the wings carry the load */
            if ((flight += dt / 3.6) >= 1) { act = EAT; wait_t = 0; event("landed on flower -> eating (food relief)"); }
            break;
        case EAT:
            she->contact[H] += relief(hu, 2.5, dt);
            legs->contact[LT] += relief(lu, 0.5, dt);
            wings->contact[WT] += relief(wu, 0.6, dt);
            if ((wait_t += dt) > 1.5 && hu->p <= CHEM.base * 1.5) {
                act = FREE; wait_t = 0;
                event("nothing needs relief -> pull is free");
            }
            break;
        case FREE:
            legs->contact[LT] += relief(lu, 0.5, dt);
            wings->contact[WT] += relief(wu, 0.6, dt);
            if ((wait_t += dt) > 4) {
                new_blade(); act = CLIMB;
                char m[64]; snprintf(m, sizeof m, "new blade #%d, route starts again: climb", blade_no);
                event(m);
            }
            break;
        }
        engine_step(she, &CHEM, dt);
    }

    printf("\n%s after %.0fs, %d blade(s), last action %s\n\n",
           she->alive ? "alive" : "dead", t, blade_no, ACT[act]);
    node_print(she, 0);
    return 0;
}
