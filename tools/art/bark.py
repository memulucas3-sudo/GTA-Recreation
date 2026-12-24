"""Tileable bark: 0 rough furrows, 1 plane-tree patches, 2 birch, 3 palm rings, 4 red pine plates, 5 dead wood. RGB albedo + height, normal in a second sheet."""
import numpy as np, os; from PIL import Image; from scipy import ndimage as ndi
N = 512; O = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'art', 'tex'))
def nz(seed, beta, sx=1, sy=1, lo=1):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(N) * N; X, Y = np.meshgrid(f, f); k = np.hypot(X * sx, Y * sy); k[0, 0] = 1; a = k ** -beta; a[k < lo] = 0; a[0, 0] = 0; z = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a).real; return (z - z.mean()) / z.std()
def cells(seed, n, asp=1.0):
    r = np.random.default_rng(seed); p = r.random((n, 2)); Y, X = np.mgrid[0:N, 0:N] / N; d1 = np.full((N, N), 9.0); d2 = d1.copy(); idx = np.zeros((N, N), int)
    for i, (a, b) in enumerate(p): dx = np.abs(X - a); dx = np.minimum(dx, 1 - dx); dy = np.abs(Y - b); dy = np.minimum(dy, 1 - dy) * asp; d = np.hypot(dx, dy); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, i, idx); d1 = np.where(m, d, d1)
    return d1, d2, idx
mix = lambda a, b, t: np.asarray(a)[None, None] * (1 - t[..., None]) + np.asarray(b)[None, None] * t[..., None]
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def warp(z, u, v): Y, X = np.mgrid[0:N, 0:N].astype(float); return ndi.map_coordinates(z, [Y + v, X + u], order=1, mode='wrap')
out = []
f = np.abs(warp(nz(1, 1.3, 1, 7), 14 * nz(2, 1.8), 6 * nz(3, 1.8))); h = S(0.02, 0.9, f); h = h * 0.85 + 0.08 * nz(4, 0.8); out.append((mix((0.10, 0.075, 0.055), (0.36, 0.29, 0.225), np.clip(h, 0, 1)) * (1 + 0.10 * nz(5, 1.2))[..., None], h))
d1, d2, i = cells(6, 46, 0.7); c = np.random.default_rng(7).random(46)[i]; e = S(0.0, 0.02, d2 - d1 + 0.004 * nz(8, 1.0)); pal = np.array([(0.60, 0.56, 0.44), (0.47, 0.44, 0.33), (0.36, 0.33, 0.245), (0.52, 0.50, 0.42)])[(c * 4).astype(int)]; h = 0.4 + 0.45 * c * e; out.append((pal * (0.82 + 0.18 * e)[..., None] * (1 + 0.06 * nz(9, 1.0))[..., None], h))
b = nz(10, 1.4, 7, 1); l = S(1.35, 1.75, warp(nz(11, 0.9, 1, 9), 0, 0) * 0.0 + nz(12, 1.0, 1.2, 9)); k = S(1.5, 2.1, nz(13, 1.7)); m = np.clip(l + k, 0, 1); h = 0.6 - 0.35 * m + 0.05 * b; out.append((mix((0.74, 0.71, 0.65), (0.075, 0.065, 0.06), m) * (1 + 0.05 * b)[..., None], h))
Y, X = np.mgrid[0:N, 0:N] / N; r_ = (Y * 9 + 0.05 * nz(14, 1.8) + 0.10 * np.sin(X * 2 * np.pi)) % 1; h = S(0, 0.18, r_) * (1 - 0.55 * r_) + 0.07 * nz(15, 0.9, 4, 1); out.append((mix((0.20, 0.155, 0.11), (0.47, 0.40, 0.31), np.clip(h, 0, 1)) * (1 + 0.08 * nz(16, 1.1))[..., None], h))
d1, d2, i = cells(17, 60, 0.42); e = S(0.0, 0.035, d2 - d1 + 0.006 * nz(18, 1.0)); c = np.random.default_rng(19).random(60)[i]; h = e * (0.7 + 0.3 * c) + 0.06 * nz(20, 0.9); out.append((mix((0.12, 0.07, 0.045), (0.46, 0.27, 0.17), np.clip(h, 0, 1)) * (0.85 + 0.3 * c)[..., None], h))
h = 0.5 + 0.18 * nz(21, 1.2, 1, 10); out.append((mix((0.22, 0.19, 0.155), (0.52, 0.47, 0.40), np.clip(h, 0, 1)), h))
A = Image.new('RGBA', (N * 4, N * 2)); B = Image.new('RGB', (N * 4, N * 2), (128, 128, 200)); sr = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
for q in range(8):
    a, h = out[min(q, 5)]; a = np.clip(a, 0, 1); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 5; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 5; n = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); im = np.dstack([sr(a), np.clip(h, 0, 1)]); nm = np.dstack([0.5 - 0.5 * gx * n, 0.5 + 0.5 * gy * n, np.clip(0.95 - 0.2 * h, 0, 1)]); A.paste(Image.fromarray((im * 255).astype('u1'), 'RGBA'), ((q % 4) * N, (q // 4) * N)); B.paste(Image.fromarray((np.clip(nm, 0, 1) * 255).astype('u1'), 'RGB'), ((q % 4) * N, (q // 4) * N))
A.save(O + '/bark_a.png'); B.save(O + '/bark_b.png')
import sys; sys.argv = ['x', 'none']; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sheets.py')).read().split("def sheet(")[0]); [open(f'{O}/bark_{c}.png.import', 'w').write(IMP % (f'bark_{c}.png', 4, 2)) for c in 'ab']
