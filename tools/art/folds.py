"""Folds where clothes really have them. The cloth simulation gives the broad drape; what it buckles into (even ripples like a curtain) is filtered
out and replaced by drawn folds: creases that fan out from the crotch, squashed cloth behind the knee and inside the elbow, drag lines from the
armpit, cloth that piles up over the shoe and above the waistband."""
import numpy as np
from scipy.ndimage import gaussian_filter
Z = 512; pi_ = np.pi
RECT = dict(bottom=dict(front=(2, 2, 200, 510), back=(204, 2, 402, 510)), top=dict(front=(2, 2, 204, 336), back=(208, 2, 410, 336), sleeve=(2, 340, 330, 510)))
RECT['dress'] = RECT['top']
def lowpass(im, cov, rects, sig=7.0):
    """per chart, without bleeding over its edge"""
    o = im.copy()
    for (x0, y0, x1, y1) in rects:
        s = np.s_[max(y0 - 2, 0):y1 + 2, max(x0 - 2, 0):x1 + 2]; w = cov[s].astype(float); g = gaussian_filter(w, sig) + 1e-4
        for k in range(im.shape[2]): o[s + (k,)] = gaussian_filter(im[s + (k,)] * w, sig) / g
    return o
class Sheet:
    """height of the drawn folds in metres, on the texture of a garment"""
    def __init__(s, g, seed=0):
        s.g, s.B = g, g.B; s.H = np.zeros((Z, Z)); s.r = np.random.default_rng(seed + sum(map(ord, g.name)))
        s.kind = 'bottom' if g.kind == 'bottom' else 'top'; s.sx = np.full((Z, Z), 0.002); s.sy = np.full((Z, Z), 0.002); s.C = {}
        P = g.paint; ys = np.linspace(g.y1, g.y0, 512) if hasattr(g, 'y1') else None
        for n, (x0, y0, x1, y1) in RECT[s.kind].items():
            j, i = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); fx = (j - x0) / (x1 - x0) * 2.24 - 1.12; k = (i - y0) / (y1 - y0)
            if n == 'sleeve':
                t = (j - x0) / (x1 - x0) * 0.60; b = (i - y0) / (y1 - y0) * 2.24 - 1.12; r = np.interp(t, [0, s.B.l1, 0.55], [0.068, 0.055, 0.042]); U = b * pi_ * r; V = t; s.sx[i, j] = 0.60 / (x1 - x0); s.sy[i, j] = 2.24 * pi_ * r / (y1 - y0)
            else:
                m = P.map[n]; a0, a1 = m(0.0, 0.0)[1], m(0.0, 1.0)[1]; V = (i - a0) / (a1 - a0); r = np.interp(V, *s.radius()); U = fx * pi_ / 2 * r; s.sx[i, j] = 2.24 * pi_ / 2 * r / (x1 - x0); s.sy[i, j] = 1.0 / abs(a1 - a0)
            s.C[n] = (i, j, U, V)
    def radius(s):
        B = s.B
        if s.kind == 'bottom': return [0.0, 0.10, B.kn[1] - 0.12, B.kn[1], B.crotch - 0.05, B.crotch + 0.05, 1.05], [0.062, 0.060, 0.066, 0.064, 0.092, 0.150, 0.150]
        return [0.6, 0.9, 1.0, 1.10, 1.3, 1.5], [0.17, 0.16, 0.155, 0.145, 0.16, 0.14]
    def stroke(s, c, pts, w, A, skew=0.5, wob=1.0):
        """one fold along pts (metres round the limb, metres up or along it): soft crest, tighter valley on one side, running out at both ends"""
        if c not in s.C: return
        i, j, U, V = s.C[c]; q = np.array(pts, float)
        if len(q) == 2: m = q.mean(0); d = q[1] - q[0]; q = np.array([q[0], m + np.array([-d[1], d[0]]) * 0.10 * s.r.normal() * wob, q[1]])
        t = np.linspace(0, 1, 13); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; L /= L[-1]
        from scipy.interpolate import PchipInterpolator as PI
        q = np.column_stack([PI(L, q[:, 0])(t), PI(L, q[:, 1])(t)]); q[1:-1] += s.r.normal(0, 0.0014 * wob, (11, 2)); lo, hi = q.min(0) - 4 * w, q.max(0) + 4 * w; sel = (U > lo[0]) & (U < hi[0]) & (V > lo[1]) & (V < hi[1])
        if not sel.any(): return
        X = np.stack([U[sel], V[sel]], 1); best = np.full(len(X), 1e9); D = np.zeros(len(X)); T = np.zeros(len(X))
        for k in range(12):
            a, e = q[k], q[k + 1] - q[k]; l = e @ e; u = np.clip((X - a) @ e / l, 0, 1); d = X - a - u[:, None] * e; dd = (d * d).sum(1); sd = np.sign(e[0] * d[:, 1] - e[1] * d[:, 0]); n = dd < best; best[n] = dd[n]; D[n] = (np.sqrt(dd) * sd)[n]; T[n] = (k + u[n]) / 12
        env = np.sin(pi_ * np.clip(T, 0.0, 1.0)) ** 0.6 * np.where((T <= 0.001) | (T >= 0.999), np.exp(-best / (0.5 * w) ** 2), 1.0); W = np.where(D > 0, w, w * (1.0 + skew)); f = np.exp(-(D / W) ** 2) - 0.45 * np.exp(-((D - 1.75 * w) / (0.75 * w)) ** 2); s.H[i[sel], j[sel]] += A * f * env
    # -------------------------------------------------------------- where the folds are
    def legs(s, k=1.0, stack=1.0, soft=1.0):
        B, r = s.B, s.r; yc, yk = B.crotch, B.kn[1]; h = getattr(s.g, 'hem', 0.11); j = lambda a: r.normal(0, a)
        for i in range(5): s.stroke('front', [(-0.120, yc + 0.002 + 0.013 * i), (-0.045 + 0.012 * i, yc + 0.022 + 0.026 * i), (0.055 + 0.014 * i + j(0.01), yc + 0.036 + 0.036 * i + j(0.006))], (0.0065 + 0.0012 * i) * soft, k * (0.0040 - 0.0004 * i))
        s.stroke('front', [(-0.085, yc - 0.035), (0.0, yc - 0.09), (0.070, yc - 0.185)], 0.015, k * 0.0042); s.stroke('front', [(-0.09, yc - 0.09), (0.0, yc - 0.19), (0.05, yc - 0.27)], 0.017, k * 0.0034)
        for dy, a, w in ((0.060, 0.0020, 0.010), (0.022, 0.0016, 0.009), (-0.040, 0.0026, 0.009), (-0.070, 0.0022, 0.010)): s.stroke('front', [(-0.062, yk + dy + j(0.006)), (0.0, yk + dy - 0.008), (0.062, yk + dy + 0.008 + j(0.006))], w, k * a)
        s.stroke('front', [(0.045, yk - 0.10), (-0.045, yk - 0.29)], 0.013, k * 0.0034); s.stroke('front', [(-0.05, yk - 0.13), (0.03, yk - 0.24)], 0.012, k * 0.0024)
        for i, (dy, a) in enumerate(((-0.012, 0.0050), (-0.040, 0.0046), (0.026, 0.0040))): s.stroke('back', [(-0.115, yc + dy - 0.002), (-0.02, yc + dy + 0.004), (0.085, yc + dy + 0.040 + j(0.006))], 0.010, k * a)
        s.stroke('back', [(0.08, yc - 0.07), (-0.05, yc - 0.17)], 0.015, k * 0.0036); s.stroke('back', [(-0.07, yc - 0.13), (0.05, yc - 0.26)], 0.016, k * 0.0030)
        for i in range(6): dy = 0.075 - 0.027 * i; s.stroke('back', [(-0.066, yk + dy + j(0.006)), (0.0, yk + dy - 0.010 + j(0.004)), (0.066, yk + dy + 0.006 + j(0.007))], 0.0062 * soft, k * (0.0046 if 1 <= i <= 4 else 0.0028))
        s.stroke('back', [(-0.05, yk - 0.13), (0.045, yk - 0.27)], 0.014, k * 0.0034); s.stroke('back', [(0.05, yk - 0.17), (-0.04, yk - 0.32)], 0.012, k * 0.0026)
        if h < 0.2:
            for c, m in (('front', 1.0), ('back', 1.25)):
                for i in range(5): y = h + 0.018 + 0.027 * i; z = 1 if i % 2 else -1; s.stroke(c, [(-0.07, y + 0.010 * z + j(0.004)), (-0.01, y - 0.007 * z), (0.07, y + 0.011 * z + j(0.004))], 0.0075 * soft, k * stack * m * (0.0052 - 0.0007 * i))
    def sleeve(s, k=1.0, loose=1.0, short=False):
        B, r = s.B, s.r; e = B.l1; j = lambda a: r.normal(0, a); ui = 0.5 * pi_ * 0.055
        for i in range(3): s.stroke('sleeve', [(0.205 - 0.01 * i, 0.055 + 0.022 * i), (0.11, 0.085 + 0.030 * i), (0.02, 0.09 + 0.045 * i + j(0.006))], 0.010, k * 0.0040); s.stroke('sleeve', [(-0.205 + 0.01 * i, 0.055 + 0.022 * i), (-0.12, 0.080 + 0.028 * i), (-0.035, 0.085 + 0.040 * i + j(0.006))], 0.010, k * 0.0036)
        if short: return
        for i in range(6): d = -0.050 + 0.021 * i; s.stroke('sleeve', [(ui - 0.072 + j(0.006), e + d * 1.35), (ui, e + d * 0.8), (ui + 0.066 + j(0.006), e + d * 1.3)], 0.0062, k * (0.0050 if 1 <= i <= 4 else 0.0034))
        for d in (-0.030, 0.020): s.stroke('sleeve', [(-0.055, e + d), (-0.01, e + d * 1.4), (0.03, e + d)], 0.010, k * 0.0022)
        for i in range(6):
            t = e + 0.085 + 0.029 * i; z = 1 if i % 2 else -1
            if t < 0.52: s.stroke('sleeve', [(-0.115 + j(0.01), t + 0.012 * z), (-0.02, t - 0.009 * z), (0.095 + j(0.01), t + 0.014 * z)], 0.0080, k * loose * (0.0026 + 0.0004 * i))
    def torso(s, k=1.0, loose=1.0):
        B, r = s.B, s.r; h = getattr(s.g, 'hem', 0.95); j = lambda a: r.normal(0, a); ya = B.sh[1] - 0.115; yw = max(h + 0.03, 0.98)
        for z in (-1, 1):
            for i in range(4): s.stroke('front', [(z * 0.200, ya - 0.004 - 0.017 * i), (z * 0.135, ya - 0.018 - 0.030 * i), (z * (0.075 + 0.012 * i) + j(0.008), ya - 0.022 - 0.052 * i + j(0.006))], 0.010, k * (0.0044 - 0.0005 * i)); s.stroke('back', [(z * 0.200, ya - 0.004 - 0.017 * i), (z * 0.135, ya - 0.006 - 0.028 * i), (z * (0.070 + 0.010 * i) + j(0.008), ya + 0.004 - 0.044 * i + j(0.006))], 0.011, k * (0.0042 - 0.0005 * i))
            s.stroke('front', [(z * 0.175, yw + 0.17), (z * 0.10, yw + 0.115), (z * 0.035, yw + 0.09)], 0.014, k * 0.0036); s.stroke('front', [(z * 0.180, yw + 0.09), (z * 0.09, yw + 0.045), (z * 0.02, yw + 0.045)], 0.012, k * 0.0034)
            s.stroke('back', [(z * 0.175, yw + 0.19), (z * 0.09, yw + 0.12), (z * 0.02, yw + 0.105)], 0.014, k * 0.0040); s.stroke('back', [(z * 0.170, yw + 0.115), (z * 0.08, yw + 0.060), (0.0, yw + 0.055)], 0.012, k * 0.0040)
        for c in ('front', 'back'):
            for i in range(3): y = yw + 0.012 + 0.026 * i; z = 1 if i % 2 else -1; s.stroke(c, [(-0.17 + j(0.02), y + 0.006 * z), (-0.05, y - 0.006 * z), (0.05, y + 0.006 * z), (0.17 + j(0.02), y - 0.005 * z)], 0.0085, k * loose * (0.0038 - 0.0006 * i))
        s.stroke('back', [(0.0, ya + 0.10), (0.004, ya - 0.08), (0.0, yw + 0.13)], 0.020, -k * 0.0030, 0.0)
    def maps(s):
        """-> tilt of the surface to the right and down in the texture, and -1 valley … 1 crest"""
        h = gaussian_filter(s.H, 0.7); nx = np.gradient(h, axis=1) / s.sx; ny = np.gradient(h, axis=0) / s.sy; cr = np.clip((h - gaussian_filter(h, 7)) / 0.0022, -1, 1); return np.clip(nx, -0.75, 0.75), np.clip(ny, -0.75, 0.75), cr
def rects(kind): return list(RECT['bottom' if kind == 'bottom' else 'top'].values())
