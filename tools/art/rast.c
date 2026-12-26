/* fills triangles of a texture sheet with interpolated values; same rules as human.raster */
#include <math.h>
void rast(const float *P, const int *F, int nf, const float *A, int k, int w, int h, float *im, unsigned char *cov) {
    for (int f = 0; f < nf; f++) {
        const int *t = F + 3 * f; const float *a = P + 2 * t[0], *b = P + 2 * t[1], *c = P + 2 * t[2];
        float x0f = fminf(a[0], fminf(b[0], c[0])), x1f = fmaxf(a[0], fmaxf(b[0], c[0])), y0f = fminf(a[1], fminf(b[1], c[1])), y1f = fmaxf(a[1], fmaxf(b[1], c[1]));
        int x0 = (int)floorf(x0f), x1 = (int)ceilf(x1f), y0 = (int)floorf(y0f), y1 = (int)ceilf(y1f); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > w - 1) x1 = w - 1; if (y1 > h - 1) y1 = h - 1;
        double d = (double)(b[0] - a[0]) * (c[1] - a[1]) - (double)(b[1] - a[1]) * (c[0] - a[0]); if (fabs(d) < 1e-9) continue;
        const float *A0 = A + (long)k * t[0], *A1 = A + (long)k * t[1], *A2 = A + (long)k * t[2];
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            double u = ((x - a[0]) * (double)(c[1] - a[1]) - (y - a[1]) * (double)(c[0] - a[0])) / d, v = ((b[0] - a[0]) * (double)(y - a[1]) - (b[1] - a[1]) * (double)(x - a[0])) / d;
            if (u < -0.02 || v < -0.02 || u + v > 1.02) continue;
            long i = (long)y * w + x; float *o = im + i * k; float fu = (float)u, fv = (float)v, fw = 1.f - fu - fv; for (int q = 0; q < k; q++) o[q] = A0[q] * fw + A1[q] * fu + A2[q] * fv; cov[i] = 1;
        }
    }
}
/* fine hairs: n polylines of m points; w = half width in pixels at each point, a = opacity, v = brightness of the hair; drawn one over the other */
void strokes(int n, int m, const float *xy, const float *w, const float *a, const float *v, int W, int H, float *out, float *col) {
    for (int i = 0; i < n; i++) for (int j = 0; j + 1 < m; j++) {
        const float *p = xy + (i * m + j) * 2, *q = p + 2; float x0 = p[0], y0 = p[1], x1 = q[0], y1 = q[1], w0 = w[i * m + j], w1 = w[i * m + j + 1], dx = x1 - x0, dy = y1 - y0, L = dx * dx + dy * dy, r = (w0 > w1 ? w0 : w1) + 1.0f;
        if (L > 3600.0f || !(L >= 0)) break;
        int ax = (int)((x0 < x1 ? x0 : x1) - r), bx = (int)((x0 > x1 ? x0 : x1) + r) + 1, ay = (int)((y0 < y1 ? y0 : y1) - r), by = (int)((y0 > y1 ? y0 : y1) + r) + 1;
        if (ax < 0) ax = 0; if (ay < 0) ay = 0; if (bx > W - 1) bx = W - 1; if (by > H - 1) by = H - 1;
        for (int y = ay; y <= by; y++) for (int x = ax; x <= bx; x++) {
            float px = x + 0.5f - x0, py = y + 0.5f - y0, t = L > 1e-9f ? (px * dx + py * dy) / L : 0; if (j > 0 && t < 0) continue; if (t < 0) t = 0; if (t > 1) t = 1;
            float ex = px - dx * t, ey = py - dy * t, d = __builtin_sqrtf(ex * ex + ey * ey), h = w0 + (w1 - w0) * t, c = h + 0.5f - d, k = 2 * h < 1 ? 2 * h : 1; if (c <= 0) continue; if (c > k) c = k; c *= a[i];
            float *o = out + y * W + x; *o += (1 - *o) * c; if (col) { float *g = col + y * W + x; *g += (v[i] - *g) * c; }
        }
    }
}
