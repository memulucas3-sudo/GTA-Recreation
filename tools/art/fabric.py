"""The finest grain of cloth, leather and skin: eight tiles of 256 x 256 below each other -> art/hero/fabric.png (r, g = relief along u and v, b = brightness, a = gloss; 0.5 = nothing).
0 denim 40 mm, 1 jersey 40 mm, 2 leather 50 mm, 3 knitted rib 40 mm, 4 twill 40 mm, 5 plain weave 40 mm, 6 skin 24 mm, 7 wool 40 mm. Every tile repeats without a seam."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
Z, S = 256, 4; N = Z * S; O = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'art', 'hero')) + '/'
g = lambda a, s: gaussian_filter(a, s, mode='wrap'); r = np.random.default_rng(3); Y, X = (q / N for q in np.mgrid[0:N, 0:N].astype('f4') + 0.5); down = lambda a: a.reshape(Z, S, Z, S).mean((1, 3)); nrm = lambda a: (a - a.mean()) / (a.std() + 1e-9); no = lambda *s: sum(k * nrm(g(r.standard_normal((N, N)), q)) for q, k in s)
def weave(nw, nf, up, slub=0.25, seed=1):
    """warp nw threads, weft nf threads; up(i, j) = warp thread i lies on top at weft j -> height, warp visible"""
    q = np.random.default_rng(seed); u, v = X * nw, Y * nf; i, j = np.floor(u).astype(int) % nw, np.floor(v).astype(int) % nf; a, b = u % 1 - 0.5, v % 1 - 0.5; tw = nrm(g(q.standard_normal((N, nw)), (40, 0)))[(Y * N).astype(int) % N, i] * slub; tf = nrm(g(q.standard_normal((nf, N)), (0, 40)))[j, (X * N).astype(int) % N] * slub
    top = up(i, j); hw = np.sqrt(np.clip(1 - (a / (0.52 + 0.05 * tw)) ** 2, 0, 1)); hf = np.sqrt(np.clip(1 - (b / (0.52 + 0.05 * tf)) ** 2, 0, 1)); fl = lambda k: up((i) % nw, (j + k) % nf); dip = np.where(b > 0, fl(1), fl(-1)); bend = 1 - 0.35 * (np.abs(b) * 2) ** 2 * (top & ~dip); h = np.where(top, (0.55 + 0.45 * hw) * bend, 0.18 + 0.42 * hf); return h + 0.06 * tw * top, top, tw, tf
def knit(nw, nc, seed=1):
    """rows of V-shaped loops"""
    u, v = X * nw, Y * nc; a = u % 1; s = np.where(a < 0.5, a * 2, 2 - a * 2); w = (v + 0.75 * s) % 1 - 0.5; side = np.abs((a * 2) % 1 - 0.5) * 2; return np.sqrt(np.clip(1 - (w / 0.50) ** 2, 0, 1)) * np.sqrt(np.clip(1 - side ** 2 * 0.80, 0, 1))
def cells(n, seed, k=3):
    q = np.random.default_rng(seed); P = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + q.random((n * n, 2)) * 0.92) / n; id_ = np.arange(len(P)); Q = np.vstack([P + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); d, i = cKDTree(Q).query(np.column_stack([X.ravel(), Y.ravel()]), k=k, workers=4); return (d * n).reshape(N, N, k), (i % len(P)).reshape(N, N, k), q.random(len(P))
def pack(h, mm, high, bright, gloss, soft=0.6):
    """h 0..1, high = metres between low and high"""
    h = g(h.astype('f4'), soft * S * 0.5); px = mm / 1000 / N; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * high / px; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * high / px; l = np.sqrt(1 + gx ** 2 + gy ** 2); return np.stack([down(0.5 - 0.5 * gx / l), down(0.5 - 0.5 * gy / l), np.clip(down(bright), 0, 1), np.clip(down(gloss), 0, 1)], -1)
L = []
h, top, tw, tf = weave(64, 64, lambda i, j: (i + j) % 4 != 0, 0.35, 1); fz = no((1.2, 0.6), (6, 0.6)); L.append(pack(h + 0.05 * fz, 40, 0.00016, 0.5 + 0.17 * (h - h.mean()) / h.std() * 0.55 + np.where(top, -0.035, 0.115) + 0.030 * tw + 0.02 * fz, 0.5 + 0.05 * fz))
h = knit(48, 64) + 0.10 * no((2, 1)); L.append(pack(h, 40, 0.00015, 0.5 + 0.10 * nrm(h) * 0.6 + 0.012 * no((3, 1)), np.full((N, N), 0.5, 'f4')))
d, i, q = cells(34, 5); e = np.clip((d[..., 1] - d[..., 0]) / 0.42, 0, 1); d2, _, q2 = cells(88, 6); h = e ** 0.6 * (0.80 + 0.25 * q[i[..., 0]]) + 0.10 * np.clip((d2[..., 1] - d2[..., 0]) / 0.5, 0, 1) + 0.05 * no((14, 1)); L.append(pack(h, 50, 0.00016, 0.5 + 0.07 * nrm(e) - 0.05 * (e < 0.35) + 0.02 * no((9, 1)), 0.5 - 0.10 * nrm(e) * 0.4 + 0.03 * no((5, 1))))
k = 20; rib = 0.5 + 0.5 * np.cos(2 * np.pi * X * k); h = 0.75 * rib ** 0.8 + 0.25 * knit(k * 2, 64); L.append(pack(h, 40, 0.00055, 0.5 + 0.12 * nrm(rib) * 0.7 + 0.03 * nrm(h), np.full((N, N), 0.5, 'f4')))
h, top, tw, tf = weave(80, 64, lambda i, j: (i + 2 * j) % 4 < 2, 0.2, 2); L.append(pack(h, 40, 0.00011, 0.5 + 0.08 * nrm(h), np.full((N, N), 0.5, 'f4')))
h, top, tw, tf = weave(72, 72, lambda i, j: (i + j) % 2 == 0, 0.25, 3); L.append(pack(h, 40, 0.00010, 0.5 + 0.07 * nrm(h), np.full((N, N), 0.5, 'f4')))
d, i, q = cells(30, 8); e = np.clip((d[..., 1] - d[..., 0]) / 0.55, 0, 1); d2, i2, q2 = cells(17, 9); pore = np.exp(-(d2[..., 0] / (0.10 + 0.07 * q2[i2[..., 0]])) ** 2); h = 0.62 * e ** 0.7 * (0.75 + 0.35 * q[i[..., 0]]) - 0.55 * pore + 0.10 * no((3, 1)) + 0.12 * no((22, 1)); L.append(pack(h, 24, 0.000050, 0.5 + 0.05 * nrm(e) * 0.5 - 0.16 * pore + 0.012 * no((8, 1)), 0.5 - 0.05 * nrm(e) + 0.16 * pore + 0.04 * no((10, 1))))
h = np.zeros((N, N), 'f4')
for _ in range(6): a = r.uniform(0, np.pi); h = np.maximum(h, 0.5 + 0.16 * nrm(g(r.standard_normal((N, N)) , (1.2, 1.2))) + 0.14 * np.sin(2 * np.pi * (X * r.integers(-30, 30) + Y * r.integers(-30, 30)) + 2 * no((20, 1))))
L.append(pack(h, 40, 0.00020, 0.5 + 0.10 * nrm(h), np.full((N, N), 0.55, 'f4')))
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); A = np.concatenate(L, 0); A[..., 3] = np.clip(A[..., 3], 0, 1)
    for k in range(8): t = A[k * Z:(k + 1) * Z]; t[..., :2] += 0.5 - t[..., :2].mean((0, 1)); t[..., 2] += 0.5 - t[..., 2].mean(); t[..., 3] += 0.5 - t[..., 3].mean()
    Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(O + 'fabric.png'); print([[round(float(x), 3) for x in A[k * Z:(k + 1) * Z].std((0, 1))] for k in range(8)])
    v = np.concatenate([np.dstack([t[..., 0], t[..., 1], t[..., 2]]) for t in L], 1); Image.fromarray((np.clip(v, 0, 1) * 255).astype('u1')).save('/tmp/claude-0/s/204506615364/scratchpad/fabric.jpg', quality=92)
