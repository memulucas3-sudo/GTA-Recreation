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
for i, (s, k) in enumerate(((3, 0.5), (8, 0.65), (14, 0.9))): d = puff(s, k, 3 + i); C[i] = (d, light(d), nz(noise(5, s + 9)))
d = np.clip(1 - R, 0, 1) ** 1.4 * (0.75 + 0.25 * nz(noise(4, 21))); C[3] = (d, light(d, 3), nz(noise(6, 22)))
for i, s in ((4, 31), (5, 37)): d = puff(s, 0.8, 4, 20, 0.66); m = nz(noise(4, s + 3)); C[i] = (d, np.clip(m * 0.9 + 0.1, 0, 1), nz(noise(6, s + 5)))
w = 0.42 * np.clip(1 - (0.5 - y * 0.5) ** 1.5, 0, 1) * (0.6 + 0.4 * np.clip((y + 1) * 0.9, 0, 1)); q = x + 0.16 * noise(3, 44) * np.clip(0.9 - y, 0, 2) * 0.6; d = np.clip(1 - (q / np.maximum(w, 0.01)) ** 2, 0, 1) * np.clip((1 - y) * 3, 0, 1) * np.clip((y + 1) * 2.2, 0, 1); C[6] = (gf(d, 3), np.clip((y + 1) * 0.6, 0, 1), nz(noise(5, 45)))
d = puff(52, 0.5, 5, 26, 0.72); C[7] = (np.clip(d * 1.2, 0, 1), np.clip(1 - R, 0, 1), nz(noise(7, 53)))
d = np.exp(-(y / 0.10) ** 2) * np.clip(1 - np.abs(x), 0, 1) ** 0.7; C[8] = (d, np.exp(-(y / 0.045) ** 2) * np.clip(1 - np.abs(x), 0, 1), np.ones((N, N)))
d = np.clip(1 - R, 0, 1) ** 2.2; C[9] = (d, d, np.ones((N, N)))
a = np.arctan2(y, x); st = 0.35 + 0.65 * np.abs(np.cos(a * 2.5 + 0.4)) ** 6 * (0.7 + 0.3 * np.cos(a * 3 + 1)); d = np.clip(1 - R / np.maximum(st, 0.05), 0, 1) ** 0.8; C[10] = (np.clip(gf(d, 2) * 1.3, 0, 1), np.clip(1 - R * 1.8, 0, 1), np.ones((N, N)))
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
for k in (13, 14, 15): D[k] = rgba([0, 0, 0], np.zeros((n, n)))
o = np.zeros((n * 4, n * 4, 4))
for k, c in D.items(): o[(k // 4) * n:(k // 4 + 1) * n, (k % 4) * n:(k % 4 + 1) * n] = c
im = Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA'); im.save(OUT + 'fxd.png'); P = Image.new('RGB', (1536, 1024), (120, 120, 118)); P.paste(Image.open(OUT + 'fx.png').resize((768, 768)), (0, 0)); P.paste(im.resize((768, 768)), (768, 0), im.resize((768, 768))); P.save('/tmp/claude-0/s/204506615364/scratchpad/fxt.png')
