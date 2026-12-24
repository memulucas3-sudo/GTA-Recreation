"""Effect textures. fx.png: 4x4 cells of 256 px, R = density, G = light from above, B = erosion noise. fxd.png: 4x4 cells of 128 px RGBA decals."""
import numpy as np, os
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter as gf, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/../../game/art/tex/'; N = 256; r = np.random.default_rng(11)
y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1; R = np.hypot(x, y)
def noise(f, seed, oct=5, n=N, wrap=True):
    g = np.random.default_rng(seed); o = np.zeros((n, n)); a = 1.0; t = 0
    for k in range(oct):
        m = max(int(f * 2 ** k), 2); G = g.standard_normal((m + 1, m + 1)); c = np.linspace(0, m, n); o += a * map_coordinates(G, np.meshgrid(c, c, indexing='ij'), order=3, mode='nearest'); t += a * a; a *= 0.55
    return o / np.sqrt(t)
def nz(a): return (a - a.min()) / (a.max() - a.min())
def light(d, s=7): h = gf(d, 5); gy, gx = np.gradient(h); return np.clip(0.50 + gf(gy * s * 1.9, 2) + (h - 0.5) * 0.22 - (y * 0.16), 0.06, 1)
def puff(seed, k=0.5, f=3, lumps=22, rad=0.70):
    g = np.random.default_rng(seed); d = np.zeros((N, N))
    for i in range(lumps): a = g.uniform(0, 2 * np.pi); q = rad * 0.86 * np.sqrt(g.uniform()); s = g.uniform(0.34, 0.62) * rad; e = np.hypot(x - q * np.cos(a), y - q * np.sin(a)); d = np.maximum(d, np.clip(1 - (e / s) ** 2, 0, 1) ** 0.7 * g.uniform(0.8, 1))
    n = noise(f, seed + 50); d = gf(d, 5); d = np.clip(d * (1 + k * n * 0.55), 0, 1.2); e = np.clip((0.97 - R) / 0.25, 0, 1); return np.clip(d * e, 0, 1)
C = {}
# Real little clouds: a 3D density field seen from the front, lit from above through its own smoke.
from scipy.ndimage import zoom
M = 112; gz, gy_, gx_ = np.mgrid[0:M, 0:M, 0:M] / (M - 1) * 2 - 1
def fbm3(seed, f=3, oct=5, billow=False):
    g = np.random.default_rng(seed); o = np.zeros((M, M, M)); a = 1.0; t = 0
    for k in range(oct):
        m = min(f * 2 ** k + 1, M); G = g.standard_normal((m, m, m)); z = zoom(G, M / m, order=3 if m < 40 else 1, mode='nearest', grid_mode=False)[:M, :M, :M]; o += a * ((1 - np.abs(z) * 1.25) if billow else z); t += a; a *= 0.52
    return o / t
def cloud(seed, amp=0.5, f=3, billow=False, lumps=9, rad=0.60, k=11.0, ks=7.0, flat=1.0):
    g = np.random.default_rng(seed); d = np.full((M, M, M), -1.0)
    for i in range(lumps):
        v = g.normal(size=3); v /= np.linalg.norm(v); q = rad * 0.62 * g.uniform() ** 0.4; s = rad * g.uniform(0.42, 0.70); c = v * q; e = np.sqrt((gx_ - c[0]) ** 2 + ((gy_ - c[1]) / flat) ** 2 + (gz - c[2]) ** 2); d = np.maximum(d, 1 - e / s) if i == 0 else np.log(np.exp(6 * d) + np.exp(6 * (1 - e / s))) / 6
    n = fbm3(seed + 100, f, 5, billow); r_ = np.sqrt(gx_ ** 2 + gy_ ** 2 + gz ** 2); d = np.clip(d + amp * n - 0.02, 0, 0.62) * np.clip((0.96 - r_) / 0.22, 0, 1); d = d * k / M * 4
    sh = np.cumsum(d, 1) * ks / k * 2.2 + np.cumsum(d, 0) * 0.35; li = 0.62 * np.exp(-sh) + 0.38 * np.exp(-sh * 0.22); T = np.exp(-np.cumsum(d, 0) + d); w = T * (1 - np.exp(-d)); al = 1 - np.exp(-d.sum(0)); L = (w * li).sum(0) / np.maximum(w.sum(0), 1e-4)
    up = lambda q: np.asarray(Image.fromarray(q.astype('f4')).resize((N, N), Image.BICUBIC)); al, L = up(al), up(L); m = al > 0.03; L = np.where(m, L, 0.6); return np.clip(al, 0, 1), np.clip(0.08 + 0.95 * L, 0, 1), d
for i, (sd, am, f, bi) in enumerate(((3, 0.55, 3, False), (9, 0.62, 4, False), (15, 0.75, 3, True))): d, l, _ = cloud(sd, am, f, bi, 9 + i * 2); C[i] = (d, l, nz(noise(4, sd + 9)))
d, l, _ = cloud(25, 0.42, 3, False, 7, 0.66, 3.6, 3.0); C[3] = (d, l, nz(noise(5, 22)))
for i, sd in ((4, 31), (5, 37)): d, l, v = cloud(sd, 1.0, 3, True, 8, 0.62, 5.0); h_ = (v * np.exp(-np.cumsum(v, 0) * 0.9)).max(0); C[i] = (d, nz(np.asarray(Image.fromarray((h_ + 0.35 * v[M // 3:M // 2].max(0)).astype('f4')).resize((N, N), Image.BICUBIC))), nz(noise(6, sd + 5)))
w = 0.42 * np.clip(1 - (0.5 - y * 0.5) ** 1.5, 0, 1) * (0.6 + 0.4 * np.clip((y + 1) * 0.9, 0, 1)); q = x + 0.16 * noise(3, 44) * np.clip(0.9 - y, 0, 2) * 0.6; d = np.clip(1 - (q / np.maximum(w, 0.01)) ** 2, 0, 1) * np.clip((1 - y) * 3, 0, 1) * np.clip((y + 1) * 2.2, 0, 1); C[6] = (gf(d, 3), np.clip((y + 1) * 0.6, 0, 1), nz(noise(5, 45)))
d, l, v = cloud(52, 0.85, 3, True, 13, 0.64, 16.0); C[7] = (d, nz(np.asarray(Image.fromarray((v * np.exp(-np.cumsum(v, 0) * 0.5)).sum(0).astype('f4')).resize((N, N), Image.BICUBIC))) * 0.7 + 0.3 * l, nz(noise(6, 53)))
d = np.exp(-(y / 0.10) ** 2) * np.clip(1 - np.abs(x), 0, 1) ** 0.7; C[8] = (d, np.exp(-(y / 0.045) ** 2) * np.clip(1 - np.abs(x), 0, 1), np.ones((N, N)))
d = np.clip(1 - R, 0, 1) ** 2.2; C[9] = (d, d, np.ones((N, N)))
# muzzle blast: a hot heart and a few ragged tongues of burning gas, no two alike
a = np.arctan2(y, x) + 0.35 * noise(3, 91) * R; g_ = np.random.default_rng(17); st = np.full((N, N), 0.24)
for an, ln, wd in ((0.3, 0.92, 0.22), (1.5, 0.62, 0.30), (2.55, 0.80, 0.20), (3.7, 0.55, 0.34), (4.45, 0.86, 0.18), (5.4, 0.60, 0.28)): da = np.abs((a - an + np.pi) % (2 * np.pi) - np.pi); st = np.maximum(st, 0.24 + (ln - 0.24) * np.exp(-(da / wd) ** 2))
st = st * (1 + 0.20 * noise(9, 92)); d = np.clip(1 - R / np.maximum(st, 0.05), 0, 1); d = gf(np.clip(d ** 0.62 * (0.92 + 0.22 * noise(12, 93)), 0, 1), 1.4) * np.clip((0.96 - R) * 6, 0, 1); C[10] = (np.clip(d, 0, 1), np.clip(gf(np.clip(1 - R / (st * 0.72), 0, 1), 3) * 1.5, 0, 1), nz(noise(6, 94)))
d = np.exp(-((R - 0.80) / 0.05) ** 2) * 0.9 + np.exp(-((R - 0.68) / 0.12) ** 2) * 0.35; C[11] = (d, d, nz(noise(6, 61)))
sh = np.zeros((N, N)); lt = np.zeros((N, N))
from PIL import ImageDraw
im = Image.new('L', (N * 2, N * 2)); dr = ImageDraw.Draw(im); dr.polygon([(60, 130), (300, 60), (450, 240), (330, 440), (150, 380)], fill=150); dr.line([(60, 130), (300, 60), (450, 240), (330, 440), (150, 380), (60, 130)], fill=255, width=16); dr.line([(300, 60), (330, 440)], fill=235, width=7); s_ = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.0; C[12] = (s_ * 0.9, np.clip(s_ * 1.2, 0, 1), np.ones((N, N)))
def spray(seed, n, smax, stretch=1.0):
    g = np.random.default_rng(seed); d = np.zeros((N, N))
    for i in range(n): a = g.uniform(0, 2 * np.pi); q = 0.86 * g.uniform() ** 0.8; s = smax * (1.15 - q) * g.uniform(0.35, 1); u = (x - q * np.cos(a)); v = (y - q * np.sin(a)); p = u * np.cos(a) + v * np.sin(a); o = -u * np.sin(a) + v * np.cos(a); e = np.hypot(p / (1 + stretch * q), o) / s; d = np.maximum(d, np.clip((1 - e) * 4, 0, 1))
    return d
d = spray(71, 70, 0.15, 1.6); C[13] = (gf(d, 1), light(d, 3), nz(noise(5, 72)))
d = np.maximum(spray(81, 110, 0.10, 0.4), np.clip(1 - R * 1.25, 0, 1) * 0.7); C[14] = (gf(d, 1.6), np.clip(0.6 + light(d, 4) * 0.5, 0, 1), nz(noise(5, 82)))
d = np.zeros((N, N))
for i in range(26): px, py, s = r.uniform(-0.85, 0.85), r.uniform(-0.85, 0.85), r.uniform(0.015, 0.05); d = np.maximum(d, np.clip(1.6 - np.hypot(x - px, y - py) / s, 0, 1))
C[15] = (d, d, np.ones((N, N)))
o = np.zeros((N * 4, N * 4, 3))
for k, c in C.items(): o[(k // 4) * N:(k // 4 + 1) * N, (k % 4) * N:(k % 4 + 1) * N] = np.stack(c, -1)
Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype('u1')).save(OUT + 'fx.png')
# ------------------------------------------------------------------ decals
n = 256; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; R = np.hypot(x, y); A = np.arctan2(y, x); D = {}
def rad(seed, k=7, amp=0.12): g = np.random.default_rng(seed); return 1 + amp * sum(g.normal() * np.cos(A * m + g.uniform(0, 6.3)) / np.sqrt(m) for m in range(2, k + 9))
def rgba(c, a): c = np.broadcast_to(np.asarray(c, float), (n, n, 3)) if np.ndim(c) == 1 else c; return np.dstack([c, np.clip(a, 0, 1)])
E = R / rad(1, 8, 0.09); chip = np.clip((0.62 - E) * 6, 0, 1); hole = np.clip((0.16 - E) * 14, 0, 1); shade = 0.62 + 0.25 * np.clip(-(x + y) * 1.4, -1, 1) * (1 - hole); D[0] = rgba(np.dstack([shade * (1 - hole) * k for k in (0.98, 0.95, 0.9)]), np.maximum(chip * 0.8, hole))          # masonry
rim = np.exp(-((R - 0.34) / 0.09) ** 2); hole = np.clip((0.27 - R) * 14, 0, 1); D[1] = rgba(np.dstack([(0.75 * rim) * k for k in (1, 1, 1.02)]), np.maximum(np.maximum(rim * 0.9, hole), np.clip((0.7 - R) * 1.2, 0, 0.35) * (nz(noise(9, 3, 4, n)) > 0.45)))              # metal
g = np.random.default_rng(5); ck = np.zeros((n, n))
for i in range(17): a0 = 2 * np.pi * i / 17 + g.uniform(-0.12, 0.12); L = g.uniform(0.5, 0.97); wob = 0.05 * np.sin(R * g.uniform(8, 20) + g.uniform(0, 6)); da = (A - a0 - wob + np.pi) % (2 * np.pi) - np.pi; ck = np.maximum(ck, np.clip(1 - np.abs(da) * R / 0.010, 0, 1) * (R < L))
for q in (0.2, 0.38, 0.6): ck = np.maximum(ck, np.clip(1 - np.abs(R - q * (1 + 0.10 * np.cos(np.round(A * 17 / 6.283) * 2.4))) / 0.009, 0, 1) * (np.cos(A * 5 + q * 20) > -0.4))
hole = np.clip((0.09 - R) * 30, 0, 1); D[2] = rgba(np.dstack([np.where(hole > 0.5, 0.02, 0.92)] * 3), np.maximum(gf(ck, 0.6) * 0.85, hole))                     # glass
s = np.clip(1 - R / rad(8, 9, 0.10), 0, 1) ** 0.8 * (0.7 + 0.3 * nz(noise(6, 9, 5, n))); ray = np.clip(np.cos(A * 11 + 2 * noise(3, 10, 3, n)), 0, 1) * np.clip(1 - R, 0, 1); D[3] = rgba([0.035, 0.030, 0.026], np.clip(s * 1.25 + ray * 0.25, 0, 0.94))
def pool(sd, m=16):
    g = np.random.default_rng(sd); f = np.zeros((n, n))
    for i in range(m): a = g.uniform(0, 6.283); q = 0.52 * np.sqrt(g.uniform()); w = g.uniform(0.10, 0.27); f += np.exp(-(((x - q * np.cos(a)) ** 2 + (y - q * np.sin(a)) ** 2) / w ** 2))
    return gf(f, 2)
for i, sd in ((4, 14), (5, 23)): f = pool(sd); e = np.clip((f - 0.42) * 5, 0, 1); D[i] = rgba(np.dstack([(0.13 + 0.07 * np.clip(1.6 - f, 0, 1)), 0.010 * np.ones((n, n)), 0.008 * np.ones((n, n))]), e * 0.95)
def spat(seed, m, smax):
    g = np.random.default_rng(seed); d = np.zeros((n, n))
    for i in range(m): a = g.uniform(0, 2 * np.pi); q = 0.88 * g.uniform() ** 0.7; s = smax * (1.1 - q) * g.uniform(0.3, 1); u = x - q * np.cos(a); v = y - q * np.sin(a); p = u * np.cos(a) + v * np.sin(a); o = -u * np.sin(a) + v * np.cos(a); d = np.maximum(d, np.clip((1 - np.hypot(p / (1 + 2 * q), o) / s) * 6, 0, 1))
    return d
D[6] = rgba([0.21, 0.012, 0.010], spat(33, 60, 0.16) * 0.95)
u = x * 0.5 + 0.5; tr = np.clip((0.86 - np.abs(x)) * 12, 0, 1) * (0.55 + 0.45 * (np.cos(x * 26) > -0.55)); D[7] = rgba([0.03, 0.03, 0.03], tr * (0.72 + 0.28 * nz(noise(20, 44, 3, n))) * np.clip((1.02 - np.abs(y)) * 60, 0, 1))              # tyre track, tiles along v
D[8] = rgba([0.02, 0.018, 0.015], np.clip((pool(51, 20) - 0.42) * 4, 0, 1) * 0.88)                 # oil
D[9] = rgba([0.95, 0.95, 0.95], np.clip(1 - np.abs(R - 0.86) / 0.06, 0, 1) * 0.9 + np.clip(1 - R, 0, 1) * 0.10)     # marker ring
D[10] = rgba([0.0, 0.0, 0.0], np.clip(1 - R, 0, 1) ** 1.2 * 0.75)                                              # soft shadow
D[11] = rgba(np.dstack([0.30 + 0.1 * nz(noise(9, 71, 4, n))] * 3), np.clip(1 - R / rad(72, 8, 0.12), 0, 1) ** 0.6 * 0.9)      # rubble dust
def ft(cx, cy, s, a): c, q = np.cos(a), np.sin(a); u = (x - cx) * c + (y - cy) * q; v = -(x - cx) * q + (y - cy) * c; return (np.hypot(u / 0.16, (v + 0.10) / 0.30) < 1) | (np.hypot(u / 0.13, (v - 0.30) / 0.14) < 1)
D[12] = rgba([0.05, 0.04, 0.035], gf(ft(0, 0, 1, 0).astype(float), 1.5) * 0.7)
def drops(sd):
    """A few round drops that fell straight down: one bigger with a crown of specks, some smaller"""
    g = np.random.default_rng(sd); d = np.zeros((n, n))
    for cx, cy, r in [(-.10, .06, .30), (.48, -.36, .15), (-.52, -.44, .11), (.30, .58, .12), (-.62, .40, .07), (.70, .22, .06)]:
        a = np.arctan2(y - cy, x - cx); e = r * (1 + .05 * np.cos(a * 9 + cx * 9) + .04 * np.cos(a * 14 + 2)); d = np.maximum(d, np.clip((1 - np.hypot(x - cx, y - cy) / e) * 9, 0, 1))
        for i in range(5): b = g.uniform(0, 6.28); q = r * g.uniform(1.15, 1.6); d = np.maximum(d, np.clip((1 - np.hypot(x - cx - q * np.cos(b), y - cy - q * np.sin(b)) / (r * g.uniform(.05, .13))) * 5, 0, 1))
    return d
f = drops(61); D[13] = rgba(np.dstack([0.15 + 0.06 * gf(1 - f, 3), 0.010 * np.ones((n, n)), 0.008 * np.ones((n, n))]), f * 0.95)
g_ = np.random.default_rng(62); sm_ = np.zeros((n, n))                       # drawn out along v by something heavy
for i in range(34): cx = g_.normal() * .30; w = g_.uniform(.02, .10); a0, a1 = sorted(g_.uniform(-1.05, 1.05, 2)); a1 = max(a1, a0 + .5); sm_ = np.maximum(sm_, np.exp(-((x - cx - .03 * np.sin(y * 4 + i)) / w) ** 2) * np.clip((y - a0) * 6, 0, 1) * np.clip((a1 - y) * 6, 0, 1) * g_.uniform(.35, 1))
sm_ *= 0.55 + 0.45 * nz(noise(26, 63, 3, n)); D[14] = rgba([0.17, 0.010, 0.008], np.clip(sm_ * 1.15, 0, 1) * 0.88 * np.clip((1 - np.abs(x)) * 5, 0, 1))
pr = gf(ft(0, 0, 1, 0).astype(float), 1.2) * np.clip(0.35 + 1.2 * nz(noise(16, 64, 4, n)), 0, 1) * (0.55 + 0.45 * (np.cos(y * 34) > -0.4)); D[15] = rgba([0.17, 0.010, 0.008], pr * 0.9)
o = np.zeros((n * 4, n * 4, 4))
for k, c in D.items(): o[(k // 4) * n:(k // 4 + 1) * n, (k % 4) * n:(k % 4 + 1) * n] = c
im = Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA'); im.save(OUT + 'fxd.png'); P = Image.new('RGB', (1536, 1024), (120, 120, 118)); P.paste(Image.open(OUT + 'fx.png').resize((768, 768)), (0, 0)); P.paste(im.resize((768, 768)), (768, 0), im.resize((768, 768))); P.save('/tmp/claude-0/s/204506615364/scratchpad/fxt.png')
