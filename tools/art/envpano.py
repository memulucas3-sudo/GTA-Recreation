"""Neutral street panorama reflected in car paint and glass: rgb = buildings and road, a = 1 where solid, 0 where sky."""
import numpy as np, os; from PIL import Image, ImageFilter
W, H = 1024, 256; r = np.random.default_rng(5); im = np.zeros((H * 2, W, 4), 'f4'); hor = int(H * 2 * 0.62); im[hor:, :, :3] = 0.16; im[hor:, :, 3] = 1
for i in range(hor, H * 2): t = (i - hor) / (H * 2 - hor); im[i, :, :3] = 0.10 + 0.07 * t; 
for lay, (n, h0, h1, sh) in enumerate(((26, 60, 190, 0.75), (20, 30, 150, 1.0))):
    x = 0
    while x < W:
        w = int(r.uniform(W / n * 0.6, W / n * 1.5)); h = int(r.uniform(h0, h1)); c = np.array([(0.42, 0.36, 0.30), (0.34, 0.20, 0.15), (0.30, 0.34, 0.38), (0.50, 0.47, 0.42), (0.22, 0.26, 0.30)][r.integers(5)]) * sh * r.uniform(0.7, 1.15); a, b = x, min(x + w, W); im[hor - h:hor, a:b, :3] = c; im[hor - h:hor, a:b, 3] = 1; px, py = r.integers(6, 11), r.integers(7, 12)
        for yy in range(hor - h + 5, hor - 14, py): 
            for xx in range(a + 3, b - 4, px): im[yy:yy + py - 4, xx:xx + px - 3, :3] = (0.10, 0.13, 0.16) if r.random() < 0.7 else (0.34, 0.36, 0.38)
        im[hor - 12:hor, a:b, :3] *= 0.45; x += w + (int(r.uniform(4, 26)) if r.random() < 0.35 else 0)
for _ in range(26): x = r.integers(0, W); y = hor - r.integers(6, 26); R = r.integers(8, 22); Y, X = np.mgrid[0:H * 2, 0:W]; m = ((X - x + W / 2) % W - W / 2) ** 2 + ((Y - y) * 1.1) ** 2 < R * R; im[m] = (0.10, 0.15, 0.055, 1)
o = Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1'), 'RGBA').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7)); o.save(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'art', 'tex', 'street_env.png')))
