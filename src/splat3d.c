// space-time splat renderer: 3 point clouds side by side, turning about the vertical axis
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1920
#define H 1080
typedef struct { float x, y, z, r, g, b; } P;
static P *load(const char *f, long *n) { FILE *fp = fopen(f, "rb"); fseek(fp, 0, SEEK_END); *n = ftell(fp) / sizeof(P); rewind(fp);
  P *p = malloc(*n * sizeof(P)); fread(p, sizeof(P), *n, fp); fclose(fp); return p; }
int main(int argc, char **argv) {
  int frames = atoi(argv[1]); float ymin = -90, ymax = 90; int build = frames * 4 / 5; long n[3]; P *pt[3];
  for (int k = 0; k < 3; k++) pt[k] = load(argv[2 + k], &n[k]);
  static unsigned char img[H][W][3]; static float zb[H][W];
  float scale = 5.2f;               // pixels per cell
  for (int f = 0; f < frames; f++) {
    float th = 2 * M_PI * f / frames * 0.75f + 0.6f, tilt = 0.62f;
    float top = ymin + (ymax - ymin) * (f < build ? (float)f / build : 1.0f);
    float c = cosf(th), s = sinf(th), ct = cosf(tilt), st = sinf(tilt);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { img[y][x][0] = 14; img[y][x][1] = 12; img[y][x][2] = 18; zb[y][x] = 1e9f; }
    for (int k = 0; k < 3; k++) {
      float cx = W * (k + 0.5f) / 3, cy = H * 0.50f;
      for (long i = 0; i < n[k]; i++) {
        P *p = &pt[k][i];
        if (p->y > top) continue;
        float glow = (top - p->y < 1.5f && f < build) ? 1.8f : 1.0f;
        float x1 = c * p->x - s * p->z, z1 = s * p->x + c * p->z;
        float y1 = ct * p->y - st * z1, z2 = st * p->y + ct * z1;
        int px = (int)(cx + x1 * scale), py = (int)(cy - y1 * scale * 0.34f);
        float shade = (0.55f + 0.45f * (1 - (z2 + 90) / 180)) * glow;
        if (shade < 0.25f) shade = 0.25f;
        for (int dy = 0; dy < 5; dy++) for (int dx = 0; dx < 5; dx++) {
          int X = px + dx - 2, Y = py + dy - 2;
          if (X < 0 || X >= W || Y < 0 || Y >= H || z2 >= zb[Y][X]) continue;
          zb[Y][X] = z2;
          float R = 255 * p->r * shade, G = 255 * p->g * shade, B = 255 * p->b * shade; img[Y][X][0] = R > 255 ? 255 : R; img[Y][X][1] = G > 255 ? 255 : G; img[Y][X][2] = B > 255 ? 255 : B;
        }
      }
    }
    fwrite(img, 1, sizeof img, stdout);
  }
  return 0;
}
