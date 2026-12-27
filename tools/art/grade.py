"""Colour grade as a 32 x 32 x 32 table: what the finished picture (0..1, display values) is turned into.
A cool, slightly bleached harbour town: greens pulled towards olive, reds calmer, shadows a little blue-green, highlights warm."""
import numpy as np, os, sys
OUT = '/home/user/saltline/game/art/tex/'; N = 32
def hsv(c):
    mx = c.max(-1); mn = c.min(-1); d = mx - mn; h = np.zeros_like(mx); m = d > 1e-6; r, g, b = c[..., 0], c[..., 1], c[..., 2]; q = np.where(m, d, 1)
    h = np.where(mx == r, ((g - b) / q) % 6, np.where(mx == g, (b - r) / q + 2, (r - g) / q + 4)) / 6; return np.where(m, h, 0), np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx
def rgb(h, s, v):
    i = np.floor(h * 6).astype(int) % 6; f = h * 6 - np.floor(h * 6); p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    return np.stack([np.choose(i, [v, q, p, p, t, v]), np.choose(i, [t, v, v, q, p, p]), np.choose(i, [p, p, t, v, v, q])], -1)
def bump(h, c, w): d = np.abs((h - c + 0.5) % 1 - 0.5); return np.clip(1 - d / w, 0, 1) ** 1.0
def grade(c, night=0.0):
    w = np.clip(c / 0.34, 0, 1); c = np.clip(c + 0.05 * (c - 0.5) * w * w * (3 - 2 * w), 0, 1)          # the contrast the engine used to add, without cutting off what is dark
    h, s, v = hsv(c)
    g = bump(h, 0.30, 0.17); h = h - 0.040 * g; s = s * (1 - 0.34 * g); v = v * (1 - 0.06 * g)                    # greens: towards olive, less neon
    r = bump(h, 0.01, 0.07); s = s * (1 - 0.16 * r)                                                               # reds and oranges: painted, not plastic
    b = bump(h, 0.58, 0.12); s = s * (1 - 0.10 * b)
    s = np.clip(s, 0, 1); c = rgb(h % 1, s, v); L = (c * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    # shoulder and toe on brightness, colour carried along
    x = np.maximum(L, 1e-4); y = x + np.where(x < 0.40, 0.095, 0.185) * (x - 0.40) * 4 * x * (1 - x); y = np.where(y > 0.86, 0.86 + (y - 0.86) * 0.86, y) * 0.985; c = c * y / x + 0.010 * (1 - x); y = y + 0.010          # black is lifted by adding, never by a factor: that turned dark blue cloth electric
    sh = np.clip(1 - y / 0.42, 0, 1) ** 1.3; hi = np.clip((y - 0.45) / 0.55, 0, 1) ** 1.2
    c = c + sh * np.minimum(1, y / 0.10) * np.array([-0.010, 0.004, 0.014]) + hi * np.array([0.012, 0.005, -0.016])
    L = (c * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True); return np.clip(L + (c - L) * 0.92, 0, 1)
if __name__ == '__main__':
    a = np.linspace(0, 1, N); B, G, R = np.meshgrid(a, a, a, indexing='ij'); t = grade(np.stack([R, G, B], -1)); np.concatenate([(t * 255 + 0.5).astype(np.uint8), np.full(t.shape[:3] + (1,), 255, np.uint8)], -1).tofile(OUT + 'grade.bin'); print('grade', t.min(), t.max())
    if len(sys.argv) > 1:
        from PIL import Image
        for f in sys.argv[1:]:
            im = np.asarray(Image.open(f).convert('RGB')) / 255.0; o = (grade(im) * 255 + 0.5).astype(np.uint8); w = im.shape[1]; Image.fromarray(np.concatenate([(im * 255).astype(np.uint8), o], 0)).save(f.replace('.png', '_graded.png')); print(f)
