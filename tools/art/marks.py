"""2048 decal atlas for streets: paint, arrows, ironwork, cracks, tar, patches, stains, soft shadow ramps. Names and places are kept in units of 1024."""
import os, sys, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
from scipy.spatial import cKDTree
K = 2; S = 1024 * K; A = np.zeros((S, S, 4)); uv = {}; TEX = '/opt/src/ph/tex2k/'; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', '')
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def put(n, x, y, w, h, rgb, a, e=1.5):
    A[y * K:(y + h) * K, x * K:(x + w) * K, :3] = rgb; A[y * K:(y + h) * K, x * K:(x + w) * K, 3] = a; uv[n] = [(x + e) / 1024, (y + e) / 1024, (x + w - e) / 1024, (y + h - e) / 1024]
def nz(h, w, q, seed, oct=4, wrap=True):
    """smooth noise, mean 0 and spread 1; q = size of the largest blots in pixels"""
    r = np.random.default_rng(seed); o = 0
    for i in range(oct): n = gaussian_filter(r.standard_normal((h, w)), q * 0.36 / 2 ** i, mode='wrap' if wrap else 'reflect'); o = o + n / (n.std() + 1e-9) * 0.62 ** i
    return (o - o.mean()) / o.std()
def ph(n, m, size, at=(0, 0), mode='L'): return np.asarray(Image.open(f'{TEX}{n}_{m}.jpg').convert(mode).crop((at[0], at[1], at[0] + size[1], at[1] + size[0]))).astype(float) / 255
grey = lambda g, warm=1.0: np.dstack([g * (1 + 0.02 * warm), g, g * (1 - 0.05 * warm)])
grain = lambda h, w, at=(0, 0): (lambda d: (d - gaussian_filter(d, 24)) / 0.09)(ph('asphalt_pit_lane', 'disp', (h, w), at) if False else ph('asphalt_pit_lane', 'diff', (h, w), at))          # stones of the road, about -1 … 1
# ---- road paint: sprayed on stones, gone first where tyres rub the tops of the stones
def worn(m, w, seed, at, base=0.36):
    h, l = m.shape; big = nz(h, l, 170, seed, 4); fine = grain(h, l, at); gone = big * 0.30 + fine * 0.22 + 0.10 * nz(h, l, 9, seed + 1, 2); a = m * sm(1.0, 0.45, base + gone * w); d = 0.80 + 0.030 * nz(h, l, 60, seed + 2) - 0.045 * np.clip(fine, -1.5, 1) - 0.10 * sm(0.3, 1.6, nz(h, l, 120, seed + 3)); return grey(np.clip(d, 0, 1), 0.8), a
h, l = 64 * K, 1024 * K; e = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None] + 1.6 * nz(h, l, 14, 5, 3); put('paint', 0, 0, 1024, 64, *worn(sm(1.0, 5.0, e) * np.ones((h, l)), 1.0, 11, (0, 300)))
def arrow(n, x, draw, seed):
    q = 4; im = Image.new('L', (128 * K * q, 256 * K * q), 0); d = ImageDraw.Draw(im); draw(d, q * K); m = np.asarray(im.resize((128 * K, 256 * K), Image.LANCZOS)) / 255.0; put(n, x, 64, 128, 256, *worn(m, 1.0, seed, (x * K, 700)))
W_ = 15          # width of the shaft
def shaft(d, k, x, y0, y1): d.rectangle([(x - W_ / 2) * k, y0 * k, (x + W_ / 2) * k, y1 * k], fill=255)
def head(d, k, tip, dirn, L=66, B=62):
    t = np.array(tip, float); v = np.array(dirn, float); s = np.array([-v[1], v[0]]); d.polygon([tuple(p * k) for p in (t, t - v * L + s * B / 2, t - v * L * 0.93 + s * W_ / 2, t - v * L * 0.93 - s * W_ / 2, t - v * L - s * B / 2)], fill=255)
def bend(d, k, x, y, R, side):          # a quarter circle from the shaft into the side arm
    c = (x + side * R, y); b = [(c[0] - R - W_ / 2) * k, (c[1] - R - W_ / 2) * k, (c[0] + R + W_ / 2) * k, (c[1] + R + W_ / 2) * k]; d.arc(b, *((180, 270) if side > 0 else (270, 360)), fill=255, width=int(W_ * k)); return c[0], c[1] - R
def straight(d, k): shaft(d, k, 64, 60, 250); head(d, k, (64, 6), (0, -1))
def turn(side, x):
    def f(d, k): shaft(d, k, x, 118, 250); ex, ey = bend(d, k, x, 118, 26, side); d.rectangle([min(ex, ex + side * 6) * k, (ey - W_ / 2) * k, max(ex, ex + side * 6) * k, (ey + W_ / 2) * k], fill=255); head(d, k, (64 + side * 58, ey), (side, 0), 58, 66)
    return f
def both(d, k): shaft(d, k, 40, 60, 250); head(d, k, (40, 6), (0, -1), 60, 56); ex, ey = bend(d, k, 40, 178, 24, 1); d.rectangle([ex * k, (ey - W_ / 2) * k, (ex + 14) * k, (ey + W_ / 2) * k], fill=255); head(d, k, (122, ey), (1, 0), 50, 56)
arrow('ar_s', 0, straight, 21); arrow('ar_l', 128, turn(-1, 86), 22); arrow('ar_r', 256, turn(1, 42), 23); arrow('ar_sr', 384, both, 24)
# ---- cast iron: heights first, then worn edges, dirt and shade from the heights
def iron(hh, mask, seed):
    q = gaussian_filter(hh, 0.7); cav = gaussian_filter(hh, 5) - q; edge = np.clip(q - gaussian_filter(hh, 2.2), 0, 1); s = hh.shape; n1, n2 = nz(*s, 40, seed), nz(*s, 6, seed + 1, 2); rust = np.array([0.36, 0.265, 0.205]); steel = np.array([0.335, 0.335, 0.34]); t = sm(-0.6, 1.0, n1 + 0.4 * n2 - 3.0 * (q - 0.5))[..., None]; c = steel * (1 - t) + rust * t
    c = c * (1 + 0.035 * n2[..., None]) * (1 - np.clip(cav * 1.5, 0, 0.62))[..., None] + (edge * 0.42)[..., None]; dirt = (sm(0.45, 0.10, q) * 0.75)[..., None]; c = c * (1 - dirt) + np.array([0.185, 0.165, 0.14]) * dirt; return np.clip(c, 0.02, 1), mask
n = 128 * K; g = np.arange(n) - (n - 1) / 2; X, Y = np.meshgrid(g, g); q = np.hypot(X, Y); th = np.arctan2(Y, X)
def ringtext(hh, text, R, size, font='BarlowCondensed-Bold.ttf'):
    f = ImageFont.truetype(F + font, size * 4); w = sum(f.getlength(c) for c in text) / 4; T = Image.new('L', (n * 4, n * 4)); a = -math.pi / 2 - w / R / 2 * 1.10
    for c in text:
        cw = f.getlength(c) / 4 * 1.10; a += cw / R / 2; t = Image.new('L', (size * 8, size * 8)); ImageDraw.Draw(t).text((size * 4, size * 4), c, font=f, fill=255, anchor='mm'); t = t.rotate(-math.degrees(a + math.pi / 2), Image.BICUBIC); T.paste(255, (int((n / 2 + R * math.cos(a)) * 4 - size * 4), int((n / 2 + R * math.sin(a)) * 4 - size * 4)), t); a += cw / R / 2
    return np.maximum(hh, np.asarray(T.resize((n, n), Image.LANCZOS)) / 255.0 * 0.95)
hh = np.full((n, n), 0.42); lug = np.maximum(np.abs(((X + 6) % 12) - 6), np.abs(((Y + 6) % 12) - 6)); hh = np.where(q < 70, np.maximum(hh, 0.42 + 0.55 * sm(4.4, 3.4, lug)), hh); hh = np.where(np.abs(q - 73.5) < 2.6, 0.92, hh); hh = np.where((q > 103) & (q < 121), 0.97, hh); hh = np.where((q > 98.5) & (q < 102), 0.0, hh); hh = ringtext(hh, 'PORT  MAREN  WATER', 86, 19); hh = np.where((q > 77) & (q < 95) & (Y > 8), np.where(np.abs(((th * 26 / math.pi) % 2) - 1) < 0.55, 0.92, 0.42) * (np.abs(q - 86) < 5) + 0.42 * (np.abs(q - 86) >= 5), hh); hh = np.where(np.hypot(np.abs(X) - 52, Y) < 6.5, 0.0, hh)
put('manhole', 512, 64, 128, 128, *iron(hh, sm(122, 119.5, q), 31))
fr = np.maximum(np.abs(X) - 115, np.abs(Y) - 71); slot = np.maximum(np.abs(((X + 5.5) % 22) - 11) - 5.2, np.abs(np.abs(Y) - 29) - 25); hh = np.where(np.maximum(np.abs(X) - 105, np.abs(Y) - 61) < 0, 0.80, 0.97); hh = np.where((np.maximum(np.abs(X) - 107, np.abs(Y) - 63) > -2.2) & (np.maximum(np.abs(X) - 107, np.abs(Y) - 63) < 0.6), 0.05, hh); inn = (np.abs(X) < 101); hole = (slot < 0) & inn; hh = np.where(hole, 0.0, hh); c, m = iron(hh, sm(1.0, -1.0, fr), 35); c = np.where(hole[..., None], np.array([0.055, 0.05, 0.045]) * (0.7 + 0.7 * sm(0, 1.5, nz(n, n, 12, 36)))[..., None], c); put('drain', 640, 64, 128, 128, c, m)
# ---- cracks: broken lines that wander, fork and fray; dark inside, chipped and dusty along the edge
def wander(p, q, rough, r, depth=8):
    P = np.array([p, q], float)
    for i in range(depth): m = (P[:-1] + P[1:]) / 2; d = P[1:] - P[:-1]; m = m + np.column_stack([-d[:, 1], d[:, 0]]) * r.normal(0, rough, len(m))[:, None]; o = np.empty((len(P) + len(m), 2)); o[::2], o[1::2] = P, m; P = o
    return P
def inkline(D, P, w):          # width along the way in pixels
    k = 4
    for a, b, u in zip(P[:-1], P[1:], w): D.line([tuple(a * k), tuple(b * k)], fill=255, width=max(1, int(round(u * k))))
def crack(seed, kind):
    n = 256 * K; r = np.random.default_rng(seed); im = Image.new('L', (n * 4, n * 4)); D = ImageDraw.Draw(im); L = []
    if kind == 0:
        L.append((wander((n * 0.46, 6), (n * 0.56, n - 6), 0.16, r), 2.6))
        for _ in range(7): P = L[0][0]; i = r.integers(30, len(P) - 30); a = r.uniform(0.5, 1.2) * r.choice((-1, 1)) + (math.pi / 2 if r.random() < 0.7 else -math.pi / 2); l_ = r.uniform(0.10, 0.36) * n; L.append((wander(P[i], P[i] + l_ * np.array([math.cos(a), math.sin(a)]), 0.20, r, 6), r.uniform(1.0, 1.9)))
        for _ in range(9): P, w = L[r.integers(1, len(L))]; i = r.integers(4, len(P) - 4); a = r.uniform(0, 6.28); l_ = r.uniform(0.03, 0.11) * n; L.append((wander(P[i], P[i] + l_ * np.array([math.cos(a), math.sin(a)]), 0.22, r, 5), w * 0.6))
    else:          # crazed like the skin of a crocodile where lorries stop
        from scipy.spatial import Voronoi
        C = r.uniform(0.02, 0.98, (420, 2)) * n
        for _ in range(3): t = cKDTree(C); d, j = t.query(C, k=2); v = C - C[j[:, 1]]; C = C + v / (d[:, 1:] + 1e-6) * np.clip(15 - d[:, 1:], 0, 6) * 0.5
        V = Voronoi(C); mid = np.array([0.5, 0.5]) * n; blot = nz(n, n, 190, seed + 3, 3)
        for a, b in V.ridge_vertices:
            if a < 0 or b < 0: continue
            p, q_ = V.vertices[a], V.vertices[b]; c = (p + q_) / 2
            if not (0 < c[0] < n and 0 < c[1] < n) or np.hypot(*(p - q_)) > 60: continue
            s = 1.15 - np.hypot(*((c - mid) / (n * 0.47))) + 0.30 * blot[int(c[1]), int(c[0])]
            if s > r.uniform(0.15, 0.45): L.append((wander(p, q_, 0.09, r, 3), 0.9 + 1.0 * np.clip(s - 0.3, 0, 1)))
    for P, w in L: t = np.linspace(0, 1, len(P)); W = w * (0.75 + 0.5 * np.interp(t, np.linspace(0, 1, 12), r.random(12))) * (sm(0, 0.03, t) * (1 - 0.85 * t ** 2) if kind == 0 and P is not L[0][0] else 1.0) * np.ones(len(P)); inkline(D, P, W)
    m = np.asarray(im.resize((n, n), Image.BOX)) / 255.0; f = np.arange(n) - n / 2 + 0.5; XX, YY = np.meshgrid(f, f); ed = sm(0, 40, n / 2 - (np.maximum(np.abs(XX), np.abs(YY)) if kind else np.abs(XX))) * (sm(0, 14, n / 2 - np.abs(YY)) if kind == 0 else 1); core = np.clip(m * 1.15, 0, 1); lip = np.clip(gaussian_filter(m, 2.4) * 2.0 - core, 0, 1) * (0.5 + 0.5 * np.clip(nz(n, n, 8, seed + 4, 2), -1, 1)); a = np.clip(core * 0.92 + lip * 0.34, 0, 1); t = (core * 0.92 / np.maximum(a, 1e-4))[..., None]; return np.array([0.135, 0.125, 0.115]) * t + np.array([0.47, 0.455, 0.42]) * (1 - t), a * ed
put('crack0', 0, 320, 256, 256, *crack(60, 0)); put('crack1', 256, 320, 256, 256, *crack(61, 1))
# ---- oil: drips under the places where cars wait, and a dried-up puddle
n = 256 * K; f = np.arange(n) - n / 2 + 0.5; XX, YY = np.meshgrid(f, f); qq = np.hypot(XX, YY) / (n * 0.485)
def drips(seed, m=260):
    r = np.random.default_rng(seed); a = np.zeros((n, n)); c = np.column_stack([r.normal(0, 0.17, m), r.normal(0, 0.10, m) + 0.05 * np.sin(np.arange(m))]) * n + n / 2; R = np.exp(r.normal(1.25, 0.62, m)).clip(1.4, 30)
    for (x, y), q_ in zip(c, R):
        x0, x1, y0, y1 = [int(np.clip(v, 0, n)) for v in (x - q_ * 2 - 3, x + q_ * 2 + 3, y - q_ * 2 - 3, y + q_ * 2 + 3)]; d = np.hypot(XX[y0:y1, x0:x1] + n / 2 - x, (YY[y0:y1, x0:x1] + n / 2 - y) * r.uniform(0.85, 1.2)); b = sm(q_ * 1.25, q_ * 0.55, d) * r.uniform(0.35, 0.85); a[y0:y1, x0:x1] = 1 - (1 - a[y0:y1, x0:x1]) * (1 - b)
    halo = sm(0.95, 0.10, qq * (1 + 0.16 * nz(n, n, 150, seed + 1))) * 0.34; return 1 - (1 - a) * (1 - halo)
gr = grain(n, n, (100, 900)); put('stain0', 512, 320, 256, 256, grey(np.clip(0.205 - 0.03 * gr, 0.05, 1), 1.6), np.clip(drips(70) * (0.86 - 0.16 * gr), 0, 0.82) * sm(1.0, 0.9, qq))
e = 1 - qq + 0.16 * nz(n, n, 170, 72) + 0.05 * nz(n, n, 26, 73); rim = np.exp(-((e - 0.10) / 0.035) ** 2); put('stain1', 768, 320, 256, 256, grey(np.clip(0.30 - 0.05 * gr, 0.05, 1), 2.2), np.clip((sm(0.03, 0.14, e) * 0.26 + rim * 0.22 + sm(0.25, 0.7, e) * 0.10) * (1 - 0.35 * gr), 0, 0.6) * sm(1.0, 0.92, qq))
# ---- a patch: newer, darker asphalt let into the road, its edge sealed with tar that ran out a little
b = np.maximum(np.abs(XX), np.abs(YY)) + 2.2 * nz(n, n, 46, 80, 3); lim = n * 0.462; tar = np.exp(-((b - lim + 5) / 6.5) ** 4); run = sm(lim + 9, lim + 2, b + 5.0 * np.clip(nz(n, n, 20, 82, 2), 0, 2)); ins = sm(lim + 3, lim - 1, b); fresh = 0.262 + 0.052 * grain(n, n, (900, 200)) + 0.018 * nz(n, n, 160, 83); t = np.maximum(tar, sm(0.0, 1.0, run - ins)); put('patch', 0, 576, 256, 256, np.clip(grey(fresh, 0.6) * (1 - t[..., None]) + np.array([0.150, 0.147, 0.142]) * (1 + 0.05 * nz(n, n, 9, 84, 2))[..., None] * t[..., None], 0.02, 1), np.clip(np.maximum(ins * 0.93, run * 0.96), 0, 1))
# ---- cracks closed with tar: smooth black bands that wander along the road
def tarband(seed, w, h, m):
    r = np.random.default_rng(seed); im = Image.new('L', (w * 4, h * 4)); D = ImageDraw.Draw(im); P = wander((w * 0.5, 7), (w * 0.52, h - 7), 0.10, r, 7); L = [(P, 1.0)]
    for _ in range(m): i = r.integers(20, len(P) - 20); s = r.choice((-1, 1)); L.append((wander(P[i], (w * (0.5 + 0.42 * s) , P[i][1] + r.uniform(-0.2, 0.3) * h), 0.12, r, 5), 0.72))
    for Q, k in L:
        u = np.linspace(0, 1, len(Q)); W = 8.6 * k * (0.22 + 0.78 * np.clip(np.minimum(u * (9 if k == 1.0 else 60), (1 - u) * 7), 0, 1) ** 0.7) * (1 + 0.30 * np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, 9), r.normal(0, 1, 9)))
        for (x, y), q_ in zip(np.column_stack([np.interp(np.linspace(0, 1, len(Q) * 6), np.linspace(0, 1, len(Q)), Q[:, z]) for z in (0, 1)]), np.repeat(W, 6)): D.ellipse([(x - q_ / 2) * 4, (y - q_ / 2) * 4, (x + q_ / 2) * 4, (y + q_ / 2) * 4], fill=255)
    a = np.asarray(im.resize((w, h), Image.BOX)) / 255.0; a = sm(0.35, 0.65, gaussian_filter(a, 1.1) + 0.06 * nz(h, w, 10, seed + 1, 2, False)); d = edt(a > 0.5); return grey(np.clip(0.215 + 0.045 * sm(1.0, 4.0, d) + 0.012 * nz(h, w, 14, seed + 2, 2, False), 0, 1), 0.2), a * 0.95
put('tar0', 512, 832, 128, 192, *tarband(90, 128 * K, 192 * K, 1)); put('tar1', 640, 832, 128, 192, *tarband(94, 128 * K, 192 * K, 3))
# ---- soft shapes
t = np.linspace(1, 0, 128 * K)[:, None] * np.ones((1, 256 * K)); put('ao', 256, 576, 256, 128, 0.0, t ** 1.9 * 0.62)
put('blob', 512, 576, 256, 256, 0.0, np.clip(1 - np.hypot(XX, YY) / (126 * K), 0, 1) ** 1.3 * 0.75)
sc = np.clip((1 - qq) * 1.5 + 0.42 * nz(n, n, 120, 90, 5) * (1 - qq) - 0.1, 0, 1); put('scorch', 768, 576, 256, 256, np.dstack([0.05 + 0.10 * np.clip(qq, 0, 1)] * 3), sc * 0.95)
h, l = 64 * K, 256 * K; y = np.arange(h) / h; tr = np.exp(-((y - 0.5) / 0.31) ** 6)[:, None] * np.clip(0.72 - 0.26 * grain(h, l, (1500, 1500)) + 0.10 * nz(h, l, 60, 95), 0, 1) * (0.62 + 0.38 * sm(-0.5, 0.0, np.sin(y * 2 * math.pi * 5)))[:, None]; put('skid', 256, 704, 256, 64, 0.10, tr * 0.72)
n = 128 * K; g = np.arange(n) - (n - 1) / 2; X, Y = np.meshgrid(g, g); q = np.hypot(X, Y) / K; th = np.arctan2(Y, X); hl = np.clip(1 - q / (7 + 2.2 * np.cos(th * 5 + 1)), 0, 1) * 3; rim = np.clip(1 - np.abs(q - 13 - 3 * np.cos(th * 7)) / 11, 0, 1) * (0.5 + 0.5 * np.cos(th * 9 + 2)); put('hole', 256, 768, 128, 128, np.dstack([0.02 + 0.42 * rim] * 3), np.clip(hl + rim * 0.55, 0, 1))
put('beam', 384, 768, 128, 128, 1.0, np.exp(-((X / K / 34) ** 2 + (Y / K / 60) ** 2) * 1.3))
# the colour goes on under the clear places, or the smaller pictures would get pale rims
for x0, y0, x1, y1 in [[int(round(v * S)) for v in q] for q in uv.values()]:
    T = A[max(y0 - 3, 0):y1 + 3, max(x0 - 3, 0):x1 + 3]; ok = T[..., 3] > 0.02
    if ok.any() and not ok.all(): iy, ix = edt(~ok, return_indices=True)[1]; T[..., :3] = T[iy, ix, :3]
A[..., :3][A[..., 3] == 0] = np.where(A[..., :3][A[..., 3] == 0] == 0, 0.3, A[..., :3][A[..., 3] == 0]); o = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'marks'); os.makedirs(o, exist_ok=True); Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA').save(o + '/marks.png'); json.dump(uv, open(o + '/marks.json', 'w')); print(sorted(uv))
