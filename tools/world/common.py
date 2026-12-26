"""Shared constants and helpers for the Port Maren generator."""
import os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BUILD = os.path.join(ROOT, 'build', 'world'); os.makedirs(BUILD, exist_ok=True)
HALF = 1536.0            # the town's own square spans [-HALF, HALF] on x and z; every lattice counts from its corner
CELL = 192.0             # streaming cell size
X0, Z0, SPAN = -1536.0, -4608.0, 6144.0          # the whole county: north-west corner and side
NC = 32; CJ0 = -16       # cells per side; rows count from the town's corner, so the ones to the north are negative
HRES = 2049; HSTEP = 3.0 # heightfield (outside the town it only holds what a 6 m grid can show, see coarse() in layout.py)
CURB = 0.15
ALIAS = {'mainst': 'oldquay', 'village': 'suburb', 'strip': 'northside'}      # quarters of the small places out in the county that take whatever is not set for them from one in the town
class ByDist(dict):
    def __missing__(s, k): return dict.__getitem__(s, ALIAS[k])

def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

class Noise:
    """Fast gradient noise on arbitrary coordinates (non tiling)."""
    def __init__(s, seed=1):
        r = np.random.default_rng(seed); s.p = np.concatenate([r.permutation(256)] * 2)
        a = r.random(256) * 2 * np.pi; s.g = np.stack([np.cos(a), np.sin(a)], -1)
    def __call__(s, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float)
        xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); xf = x - xi; yf = y - yi
        u = xf ** 3 * (xf * (xf * 6 - 15) + 10); v = yf ** 3 * (yf * (yf * 6 - 15) + 10)
        def gr(ix, iy, dx, dy):
            g = s.g[s.p[(s.p[ix & 255] + iy) & 255]]; return g[..., 0] * dx + g[..., 1] * dy
        n00 = gr(xi, yi, xf, yf); n10 = gr(xi + 1, yi, xf - 1, yf); n01 = gr(xi, yi + 1, xf, yf - 1); n11 = gr(xi + 1, yi + 1, xf - 1, yf - 1)
        return ((n00 * (1 - u) + n10 * u) * (1 - v) + (n01 * (1 - u) + n11 * u) * v) * 1.5
    def fbm(s, x, y, o=5, lac=2.03, gain=0.5):
        t = 0; a = 1; n = 0
        for i in range(o):
            t = t + a * s(x + i * 17.3, y - i * 9.1); n += a; a *= gain; x = x * lac; y = y * lac
        return t / n
    def ridge(s, x, y, o=5):
        t = 0; a = 1; n = 0
        for i in range(o):
            t = t + a * (1 - np.abs(s(x + i * 11.7, y + i * 5.3))) ** 2; n += a; a *= 0.5; x = x * 2.03; y = y * 2.03
        return t / n

def _noised(N, x, y):
    """Gradient noise with its slope."""
    xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); xf = x - xi; yf = y - yi; u = xf ** 3 * (xf * (xf * 6 - 15) + 10); v = yf ** 3 * (yf * (yf * 6 - 15) + 10); du = 30 * xf ** 2 * (xf * (xf - 2) + 1); dv = 30 * yf ** 2 * (yf * (yf - 2) + 1)
    G = [N.g[N.p[(N.p[(xi + i) & 255] + yi + j) & 255]] for i, j in ((0, 0), (1, 0), (0, 1), (1, 1))]; a, b, c, d = [g[..., 0] * (xf - i) + g[..., 1] * (yf - j) for g, (i, j) in zip(G, ((0, 0), (1, 0), (0, 1), (1, 1)))]; k = a - b - c + d
    gx, gy = [G[0][..., q] + u * (G[1][..., q] - G[0][..., q]) + v * (G[2][..., q] - G[0][..., q]) + u * v * (G[0][..., q] - G[1][..., q] - G[2][..., q] + G[3][..., q]) for q in (0, 1)]
    return (a + u * (b - a) + v * (c - a) + u * v * k) * 1.5, (gx + du * (b - a + v * k)) * 1.5, (gy + dv * (c - a + u * k)) * 1.5
def worn(N, x, y, o=7, k=1.0, gain=0.5):
    """Weathered land: detail fades where the ground is already steep, so slopes run down smoothly into the valleys and the crests stay rough."""
    x = np.asarray(x, float); y = np.asarray(y, float); t = np.zeros(np.broadcast(x, y).shape); sx = np.zeros_like(t); sy = np.zeros_like(t); a = 1.0; c, s = 0.8, 0.6
    for _ in range(o):
        n, gx, gy = _noised(N, x, y); sx += gx; sy += gy; t += a * n / (1 + k * (sx * sx + sy * sy)); a *= gain; x, y = (c * x - s * y) * 2.0 + 13.7, (s * x + c * y) * 2.0 - 7.1
    return t

def catmull(pts, step=8.0):
    """Centripetal-ish Catmull-Rom through 2D points, resampled near `step` metres."""
    P = np.asarray(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; n = max(2, int(np.linalg.norm(p2 - p1) / 3))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2][None]); return resample(np.vstack(out), step)

def resample(P, step):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
    n = max(1, int(round(d[-1] / step))); s = np.linspace(0, d[-1], n + 1)
    return np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], -1)

# cloth of awnings and parasols (linear): faded street colours, and what a summer on the sand leaves of them
CANVAS = [(0.27, 0.045, 0.035), (0.035, 0.11, 0.085), (0.025, 0.055, 0.11), (0.58, 0.50, 0.36), (0.40, 0.23, 0.07), (0.11, 0.12, 0.12)]
SUNNED = [(0.42, 0.09, 0.06), (0.07, 0.20, 0.24), (0.50, 0.33, 0.10), (0.62, 0.57, 0.47), (0.10, 0.21, 0.11), (0.38, 0.16, 0.20)]
