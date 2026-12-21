/*
 * Null: a thriving plant is null.
 *
 * No shape, no height, no grid. The plant is one set of units, one for each
 * coarse condition: soil humidity, air humidity, temperature and light.
 * A thriving plant sits at null in all of them.
 *
 * Every condition follows the same rule (the fractal rule, applied to the world):
 *   near its null it relieves pressure; away from it, it adds pressure.
 *   comfort = 1 - |value - null| / width
 * Light relieves only while the lamps are on.
 *
 * The run does not ask "does it survive". It measures how far the conditions
 * push the set from null: the mean pressure of each unit over the measured days,
 * as a multiple of null. 1.0 means it stays at null.
 *
 * Usage: ./null key=value ...
 *   light, soil, temp, air                      the conditions
 *   light_null, soil_null, temp_null, air_null  guessed nulls
 *   light_w, soil_w, temp_w, air_w              widths: how far from null still relieves
 *   photoperiod (hours of light, 24 = always)   warm (days before measuring)   days (measured)
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "unit.h"

/* constants from chemistry: given, not fitted (same as life.c) */
static const Chem CHEM = { 0.08, 0.05, 5.0 };

enum { SOIL, AIR, TEMP, LIGHT, NC };
static const char *NAME[NC] = { "soil", "air", "temp", "light" };

static double val[NC]   = { 0.5, 0.65, 22, 0.83 };
static double nul[NC]   = { 0.5, 0.65, 22, 0.83 };
static double width[NC] = { 0.5, 0.35, 8, 0.6 };
static double photoperiod = 16, warm = 10, days = 10, day_len = 240, dt = 0.1;

static int set(const char *kv) {
    char key[32]; double v;
    if (sscanf(kv, "%31[^=]=%lf", key, &v) != 2) return 0;
    for (int i = 0; i < NC; i++) {
        char k[40];
        if (!strcmp(key, NAME[i])) { val[i] = v; return 1; }
        snprintf(k, sizeof k, "%s_null", NAME[i]); if (!strcmp(key, k)) { nul[i] = v; return 1; }
        snprintf(k, sizeof k, "%s_w", NAME[i]);    if (!strcmp(key, k)) { width[i] = v; return 1; }
    }
    if (!strcmp(key, "photoperiod")) { photoperiod = v; return 1; }
    if (!strcmp(key, "warm"))        { warm = v; return 1; }
    if (!strcmp(key, "days"))        { days = v; return 1; }
    return 0;
}

int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++)
        if (!set(argv[i])) { fprintf(stderr, "unknown argument: %s\n", argv[i]); return 1; }

    Unit u[NC];
    for (int i = 0; i < NC; i++) unit_init(&u[i], &CHEM, CHEM.base);   /* thriving = null */

    long warm_steps = (long)(warm * day_len), total = warm_steps + (long)(days * day_len);
    double sum[NC] = {0};
    long dead_at = -1;

    for (long t = 0; t < total; t++) {
        int lamps_on = fmod((double)t, day_len) < day_len * photoperiod / 24.0;
        for (int i = 0; i < NC; i++) {
            double c = 0;
            if (i != LIGHT || lamps_on) {
                double comfort = 1.0 - fabs(val[i] - nul[i]) / width[i];
                if (comfort < -1.0) comfort = -1.0;
                c = comfort > 0
                    ? -fmin(comfort * 0.12 * dt * 10, unit_take_limit(&u[i], &CHEM))
                    : -comfort * 0.05 * dt * 10;
            }
            unit_feel(&u[i], &CHEM, c, 0, dt);
            if (!u[i].alive && dead_at < 0) dead_at = t;
            if (t >= warm_steps) sum[i] += u[i].p;
        }
        if (dead_at >= 0) break;
    }

    /* one result line: each unit's mean pressure as a multiple of null, and the worst */
    double worst = 0;
    printf("result");
    for (int i = 0; i < NC; i++) {
        double m = dead_at >= 0 ? INFINITY : sum[i] / (total - warm_steps) / CHEM.base;
        if (m > worst) worst = m;
        printf(" %s=%.3g", NAME[i], m);
    }
    printf(" distance=%.3g dead_at=%ld\n", worst, dead_at);
    return 0;
}
