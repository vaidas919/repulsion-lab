/*
 * The continent, on the same engine as the ladybird.
 *
 * Level 0: two coarse world parameters, as for every first level.
 *   - temperature: a north-south gradient
 *   - wind: one average direction for the whole continent
 *
 * Moisture is not given. It comes out of the run: air picks up water over the
 * sea and drops part of it on every land cell it crosses, so coasts facing the
 * wind get wet and land further in gets drier.
 *
 * Every land cell is an engine node with two units, water and temperature,
 * linked to the cells it touches. The engine treats them exactly as it treats
 * the ladybird's legs: same feeling, same handover, same escape, same pull.
 * Each condition relieves near its null and adds pressure away from it.
 * Cells start thriving, at null. What the map shows is what stayed there.
 *
 * Usage: ./continent [-w wind_from_degrees] [-S south_C] [-N north_C] [-n steps] [-m]
 *   -w 270 = westerly (from the west), 90 = easterly
 *   -m     also print the moisture map
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "engine.h"

#define W 60
#define H 30
#define RAIN 0.06        /* share of the air's moisture dropped on each land cell crossed */

/* constants from chemistry: given, not fitted (same as the plant worlds) */
static const Chem CHEM = { 0.08, 0.05, 5.0 };

/* conditions: guessed null and width for life on land (coarse) */
static const double WATER_NULL = 0.8, WATER_W = 0.6;
static const double TEMP_NULL = 16,   TEMP_W = 14;

static int    land[H][W];
static double soil[H][W], temp[H][W];
static Node  *cell[H][W];

static double relief_or_pressure(const Unit *u, double value, double null, double width, double dt) {
    double comfort = 1.0 - fabs(value - null) / width;
    if (comfort < -1) comfort = -1;
    return comfort > 0 ? -fmin(comfort * 0.12 * dt * 10, unit_take_limit(u, &CHEM))
                       : -comfort * 0.05 * dt * 10;
}

/* an invented continent: an irregular blob with sea all around */
static void make_land(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            double dx = (x - W / 2.0) / (W * 0.40), dy = (y - H / 2.0) / (H * 0.40);
            double edge = 1 + 0.18 * sin(x * 0.35) + 0.12 * cos(y * 0.5) + 0.08 * sin((x + y) * 0.7);
            land[y][x] = dx * dx + dy * dy < edge * edge * 0.9;
        }
}

/* moisture emerges from the wind: sea fills the air, land takes a share of it */
static void make_moisture(double wind_from) {
    double to = (wind_from + 180) * M_PI / 180;          /* direction the air moves */
    int dx = (int)lround(sin(to)), dy = (int)lround(-cos(to));   /* north is up */
    static double air[H][W];
    for (int it = 0; it < W + H; it++) {
        static double next[H][W];
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                int ux = x - dx, uy = y - dy;            /* where this air came from */
                double up = (ux < 0 || uy < 0 || ux >= W || uy >= H) ? 1.0 : air[uy][ux];
                if (!land[y][x]) { next[y][x] = 1.0; continue; }
                soil[y][x] = up;      /* rain here is RAIN * up; soil wetness on a 0..1 scale */
                next[y][x] = up * (1 - RAIN);
            }
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) air[y][x] = next[y][x];
    }
}

int main(int argc, char **argv) {
    double wind_from = 270, south = 26, north = -6;
    long steps = 3000;
    int c, show_moist = 0;
    while ((c = getopt(argc, argv, "w:S:N:n:m")) != -1) {
        switch (c) {
        case 'w': wind_from = atof(optarg); break;
        case 'S': south = atof(optarg); break;
        case 'N': north = atof(optarg); break;
        case 'n': steps = atol(optarg); break;
        case 'm': show_moist = 1; break;
        default:
            fprintf(stderr, "usage: %s [-w wind_from_degrees] [-S south_C] [-N north_C] [-n steps] [-m]\n", argv[0]);
            return 1;
        }
    }
    make_land();
    make_moisture(wind_from);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) temp[y][x] = north + (south - north) * y / (H - 1.0);

    /* the continent is a tree: one root, a node per land cell, touching cells linked */
    Node *root = node_new("continent", NULL);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            if (land[y][x]) {
                char k[24]; snprintf(k, sizeof k, "cell_%d_%d", x, y);
                cell[y][x] = node_new(k, root);
                node_unit(cell[y][x], &CHEM, "water", CHEM.base);   /* thriving = null */
                node_unit(cell[y][x], &CHEM, "temp", CHEM.base);
            }
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            if (cell[y][x]) {
                if (x + 1 < W && cell[y][x + 1]) node_link(cell[y][x], cell[y][x + 1]);
                if (y + 1 < H && cell[y + 1][x]) node_link(cell[y][x], cell[y + 1][x]);
            }

    double dt = 0.1;
    long grown = 0;
    for (long t = 0; t < steps; t++) {
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                Node *n = cell[y][x];
                if (!n || !n->alive) continue;
                n->contact[0] += relief_or_pressure(&n->u[0], soil[y][x], WATER_NULL, WATER_W, dt);
                n->contact[1] += relief_or_pressure(&n->u[1], temp[y][x], TEMP_NULL, TEMP_W, dt);
            }
        engine_step(root, &CHEM, dt);
        /* growth is movement, so it answers a problem (premise 14): a cell under
           tension spreads into a dead neighbour where that problem is relieved more */
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                Node *n = cell[y][x];
                int k = n ? node_problem(n, &CHEM) : -1;
                if (k < 0 || rand() % 100) continue;
                #define COMFORT(yy, xx) (k == 0 ? 1.0 - fabs(soil[(yy)][(xx)] - WATER_NULL) / WATER_W \
                                                : 1.0 - fabs(temp[(yy)][(xx)] - TEMP_NULL) / TEMP_W)
                static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};
                double best = COMFORT(y, x);
                int bx = -1, by = -1;
                for (int d = 0; d < 4; d++) {
                    int nx = x + DX[d], ny = y + DY[d];
                    if (nx < 0 || ny < 0 || nx >= W || ny >= H || !cell[ny][nx] || cell[ny][nx]->alive) continue;
                    if (COMFORT(ny, nx) > best) { best = COMFORT(ny, nx); bx = nx; by = ny; }
                }
                #undef COMFORT
                if (bx < 0) continue;
                Node *m = cell[by][bx];
                m->alive = 1;
                for (int i = 0; i < m->nu; i++) unit_init(&m->u[i], &CHEM, n->u[i].p);
                for (int i = 0; i < n->nu; i++) unit_spend(&n->u[i], 0.15);
                grown++;
            }
    }

    /* observation: we read the outcome, the model never does */
    int alive[3][3] = {{0}}, total[3][3] = {{0}};
    printf("wind from %.0f deg, south %.0f C, north %.0f C, %ld steps\n\n", wind_from, south, north, steps);
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W; x++) {
            Node *n = cell[y][x];
            char ch = '~';
            if (n) {
                int a = n->alive;
                total[y * 3 / H][x * 3 / W]++;
                alive[y * 3 / H][x * 3 / W] += a;
                ch = !a ? '.' : node_max_p(n) < CHEM.base * 2 ? '#' : '+';
            }
            putchar(ch);
        }
        if (show_moist) {
            printf("   ");
            for (int x = 0; x < W; x++)
                putchar(!land[y][x] ? '~' : " .:-=+*#%@"[(int)fmin(9, soil[y][x] * 9.99)]);
        }
        putchar('\n');
    }
    printf("\n# thriving   + alive under pressure   . dead   ~ sea\n");
    printf("\nalive share by region (rows: north, middle, south; columns: west, centre, east)\n");
    for (int r = 0; r < 3; r++) {
        printf("  %-7s", r == 0 ? "north" : r == 1 ? "middle" : "south");
        for (int q = 0; q < 3; q++)
            printf("  %3.0f%%", total[r][q] ? 100.0 * alive[r][q] / total[r][q] : 0);
        printf("\n");
    }
    printf("\ngrowth toward relief (premise 14): %ld\n", grown);
    return 0;
}
