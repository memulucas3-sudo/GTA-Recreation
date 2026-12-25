# The cloud picture for the sky dome: game/art/tex/clouds.png, 1024 x 1024, tiles in both directions.
# grey = cloud mass (big soft fields broken up into heaps), alpha = fine wisps for the edges. Stored uncompressed: block compression shows as squares in the sky.
import numpy as np, sys
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
N = 1024
def field(beta, lo, hi, seed):                      # tiling noise with a falling spectrum between two frequencies
    r = np.random.default_rng(seed); f = np.hypot(*np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)); a = np.where(f > 0, np.maximum(f, 1e-6) ** (-beta / 2), 0) * (1 - np.exp(-(f / lo) ** 2)) * np.exp(-(f / hi) ** 2)
    x = np.fft.ifft2(a * np.exp(2j * np.pi * r.random((N, N)))).real; return (x - x.mean()) / x.std()
def heaps(n, seed):                                 # round heaps: distance to the nearest of n x n jittered points, tiling
    r = np.random.default_rng(seed); g = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2); p = (g + r.uniform(0.05, 0.95, g.shape)) / n; P = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); P = P[((P > -0.3) & (P < 1.3)).all(1)]
    x, y = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N); d = cKDTree(P).query(np.stack([x, y], -1).reshape(-1, 2), workers=2)[0].reshape(N, N) * n; return 1 - np.clip(d / 1.05, 0, 1) ** 1.6
def build():
    w = [field(2.6, 1.0, 40, 5) * 0.010, field(2.6, 1.0, 40, 6) * 0.010]; yy, xx = np.mgrid[0:N, 0:N].astype(float)
    warp = lambda a, k=1.0: ndi.map_coordinates(a, [yy + w[0] * N * k, xx + w[1] * N * k], order=1, mode='grid-wrap')      # nothing in the sky is laid out on a grid
    base = field(3.1, 1.6, 26, 1); H = warp(heaps(9, 2)) * 0.36 + warp(heaps(19, 3), 0.8) * 0.28 + warp(heaps(41, 4), 0.6) * 0.20 + warp(heaps(87, 7), 0.4) * 0.16; H = (H - H.mean()) / H.std()
    m = base * 0.80 + H * 0.60 * np.clip(0.75 + 0.25 * base, 0.3, 1.4) + field(2.4, 20, 300, 8) * 0.10; m = (m - m.mean()) / m.std(); r_ = np.argsort(np.argsort(m.ravel())).reshape(N, N) / (N * N)     # even spread: a threshold t covers exactly 1 - t of the sky
    m = r_ * 0.55 + (np.clip(m, -2.4, 2.4) / 4.8 + 0.5) * 0.45
    e = warp(heaps(60, 11), 0.7) * 0.40 + warp(heaps(130, 12), 0.4) * 0.30; e = (e - e.mean()) / e.std() + field(2.0, 30, 420, 13) * 0.7; e = np.clip(e / e.std() / 5 + 0.5, 0, 1)
    return m, e
if __name__ == '__main__':
    m, e = build(); Image.fromarray(np.stack([(m * 255 + 0.5).astype('u1'), (e * 255 + 0.5).astype('u1')], -1), 'LA').save('/home/user/saltline/game/art/tex/clouds.png'); print('clouds', m.min().round(2), m.max().round(2), m.mean().round(2), e.mean().round(2))
