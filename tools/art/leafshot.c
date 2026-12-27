// draws alpha-tested triangles straight down onto a picture: nearest wins; colour and normal of the hit are kept
#include <math.h>
void leafshot(int nt, const float *P, const float *T, const float *N, const unsigned char *tex, int tw, int th, int W, int H, int wrap, float thr, float *zb, float *col, float *nor, const float *lin) {
    for (int t = 0; t < nt; t++) {
        const float *p = P + t * 9, *u = T + t * 6, *n = N + t * 9; float ox0 = 0, ox1 = 0, oy0 = 0, oy1 = 0; if (wrap) { ox0 = oy0 = -1; ox1 = oy1 = 1; }
        for (float oy = oy0; oy <= oy1; oy++) for (float ox = ox0; ox <= ox1; ox++) {
            float ax = p[0] + ox * W, ay = p[1] + oy * H, bx = p[3] + ox * W, by = p[4] + oy * H, cx = p[6] + ox * W, cy = p[7] + oy * H, d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy); if (fabsf(d) < 1e-7f) continue;
            float mx = fminf(ax, fminf(bx, cx)), Mx = fmaxf(ax, fmaxf(bx, cx)), my = fminf(ay, fminf(by, cy)), My = fmaxf(ay, fmaxf(by, cy)); if (Mx < 0 || My < 0 || mx > W || my > H) continue;
            int x0 = (int)fmaxf(mx, 0), x1 = (int)fminf(Mx + 1, W - 1), y0 = (int)fmaxf(my, 0), y1 = (int)fminf(My + 1, H - 1); float e = 1 / d;
            for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
                float gx = x + 0.5f - cx, gy = y + 0.5f - cy, a = ((by - cy) * gx + (cx - bx) * gy) * e, b = ((cy - ay) * gx + (ax - cx) * gy) * e, c = 1 - a - b; if (a < -0.001f || b < -0.001f || c < -0.001f) continue;
                float z = a * p[2] + b * p[5] + c * p[8]; int o = y * W + x; if (z <= zb[o]) continue;
                float s = a * u[0] + b * u[2] + c * u[4], v = a * u[1] + b * u[3] + c * u[5]; s -= floorf(s); v -= floorf(v); int i = (int)(s * tw), j = (int)(v * th); if (i >= tw) i = tw - 1; if (j >= th) j = th - 1; const unsigned char *q = tex + (j * tw + i) * 4; if (q[3] < thr * 255) continue;
                zb[o] = z; for (int k = 0; k < 3; k++) { col[o * 3 + k] = lin[q[k]]; nor[o * 3 + k] = a * n[k] + b * n[3 + k] + c * n[6 + k]; }
            }
        }
    }
}
