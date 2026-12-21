/*
 * Engines of releases: cylinders as units that hold need and release it at
 * their firing angle, all giving their work to one crank.
 *
 * One cycle is 720 degrees, two turns of the crank, as in a 4-stroke engine.
 * Each cylinder is a unit from the fundamentals. For HOLD degrees before its
 * firing angle its relief is blocked and need builds (outcome 33); at the
 * firing angle the block is lifted and the stored need comes back at once.
 * The crank receives the work every cylinder gives back towards null; that is
 * the signal written out, once per degree, for many cycles.
 *
 * Usage: ./engine_v cycles angle1 angle2 ... > crank.txt
 *        With ENGINE_ALL=1 in the environment, each line also holds every cylinder's pressure.
 *   e.g. inline six:            0 120 240 360 480 600
 *        crossplane four (R1):  0 270 450 540
 *        flat-plane four:       0 180 360 540
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "unit.h"

static const Chem CHEM = { 0.08, 0.05, 1e9 };
#define DEG 0.1          /* units of time per degree */
#define HOLD 300         /* degrees of holding before each firing */
#define SIDES 3
#define VOID_RELIEF 0.07

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s cycles angle...\n", argv[0]); return 1; }
    int cycles = atoi(argv[1]), n = argc - 2;
    double fire[16]; Unit cyl[16];
    for (int i = 0; i < n && i < 16; i++) { fire[i] = atof(argv[2 + i]); unit_init(&cyl[i], &CHEM, CHEM.base); }
    int sub = 10; double dt = DEG / sub;
    for (long deg = 0; deg < 720L * cycles; deg++) {
        double work = 0;
        for (int s = 0; s < sub; s++)
            for (int i = 0; i < n; i++) {
                double a = fmod(deg - fire[i] + 720.0 * 4, 720.0);   /* degrees since this cylinder fired */
                int held = a >= 720 - HOLD;                           /* the HOLD degrees before it fires again */
                double before = cyl[i].p;
                double contact = held ? 0 : -fmin(SIDES * VOID_RELIEF * cyl[i].p * dt, unit_take_limit(&cyl[i], &CHEM));
                unit_feel(&cyl[i], &CHEM, contact, 0, dt);
                if (cyl[i].p < before) work += before - cyl[i].p;
            }
        if (deg >= 720 * 2) {                                 /* after two cycles to settle */
            printf("%.6g", work);
            if (getenv("ENGINE_ALL")) for (int i = 0; i < n; i++) printf(" %.6g", cyl[i].p);
            printf("\n");
        }
    }
    return 0;
}
