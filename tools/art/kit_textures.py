"""16 detail layers multiplied by vertex colour (mean linear 0.5). Used by props, trims, weapons, interiors."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import ground as G
from ground import spec, blur, worley, lines, cracks, normal, S
G.R = 512; R = 512
KIT_M = [1, 1, 1, 1, 1.2, 0.6, 2, 0.5, 0.5, 0.2, 0.4, 1.84, 4, 1.0, 2.0, 2.4]
sp = lambda b, s, x=1.0, y=1.0: spec(b, s, x, y, R)
def fine(seed, s=0.7): a = blur(np.random.default_rng(seed).random((R, R)), s); return (a - a.mean()) / a.std()
def scratches(n, seed, l=0.12, w=1):
    r = np.random.default_rng(seed); p = []
    for _ in range(n): x, y, a = r.random(), r.random(), r.normal(0.4, 0.8); q = l * r.uniform(0.3, 1.5); p.append([(x, y), (x + math.cos(a) * q / 2, y + math.sin(a) * q / 2 + r.normal(0, 0.004)), (x + math.cos(a) * q, y + math.sin(a) * q)])
    return lines(p, w, R)
def out(v, tint=None, h=None, amp=0.002, m=1.0, ro=None, ao=None, n=None):
    a = v[..., None] * np.ones(3) if v.ndim == 2 else v
    if tint is not None: a = a * tint
    a = a / a.mean() * 0.5; h = np.clip(h if h is not None else 0.5 + 0 * a[..., 0], 0, 1); n = normal(h, m, amp) if n is None else n
    return a, n, np.clip(0.5 + (ro if ro is not None else 0 * h), 0.02, 0.98), np.clip(ao if ao is not None else 1 + 0 * h, 0, 1)
def smooth(): f = sp(1.4, 1); return out(1 + 0.03 * f, h=0.5 + 0.02 * f, amp=0.0004, ro=0.04 * f)
def paintworn():
    f = sp(1.5, 2); g = fine(3); sc = blur(scratches(70, 4), 0.6); chip = S(2.0, 2.5, sp(1.05, 5)); v = 1 + 0.06 * f + 0.02 * g; col = v[..., None] * np.ones(3); col = col * (1 + 0.35 * sc)[..., None]; rust = np.array([0.5, 0.33, 0.22]); col = col * (1 - chip[..., None]) + rust * chip[..., None]; run = S(0.8, 2.4, sp(1.3, 6, 0.07, 1)); col = col * (1 - 0.28 * run[..., None] * np.array([0.6, 0.85, 1.0])); return out(col, h=0.6 - 0.25 * chip - 0.12 * sc + 0.03 * f, amp=0.002, ro=0.10 * f * 0.5 + 0.3 * chip + 0.12 * run)
def rust():
    a, b = sp(1.6, 7), sp(1.0, 8); t = S(-1, 1.4, a + 0.4 * b)[..., None]; col = np.array([0.62, 0.36, 0.2]) * (1 - t) + np.array([0.34, 0.18, 0.11]) * t; return out(col * (1 + 0.13 * fine(9))[..., None], h=0.5 + 0.12 * a + 0.1 * b, amp=0.004, ro=0.2 + 0.05 * b)
def galv(): d, i, _ = worley(420, 10, R); c = np.random.default_rng(11).normal(0, 0.055, 420)[i[..., 0]]; f = sp(1.4, 12, 1, 0.2); return out(1 + c + 0.05 * f, h=0.5 + 0.02 * f, amp=0.0006, ro=c * 1.2 + 0.05 * f)
def planks():
    n = 8; s = R // n; g = np.arange(R); k = g // s; d = np.minimum(g % s, s - 1 - g % s)[:, None] * np.ones((1, R)); r = np.random.default_rng(13); base = r.normal(1, 0.13, n)[k][:, None]; shift = r.integers(0, R, n); gr = sp(1.15, 14, 1.0, 0.045); gr = np.stack([np.roll(gr[y], shift[k[y]]) for y in range(R)]); e = S(0.5, 4, d); v = base * (1 + 0.13 * gr + 0.04 * fine(15)) * (0.25 + 0.75 * e); return out(v[..., None] * np.array([1.05, 1, 0.92]), h=0.7 * e + 0.09 * gr, amp=0.006, m=1.2, ro=0.05 * gr, ao=0.45 + 0.55 * S(0, 8, d))
def grain(): a = sp(1.2, 16, 1.0, 0.04); b = np.sin(2 * math.pi * (np.arange(R)[:, None] / R * 9 + 0.5 * sp(2.1, 17, 1, 0.25))); return out((1 + 0.12 * a + 0.06 * b)[..., None] * np.array([1.05, 1, 0.93]), h=0.5 + 0.12 * a, amp=0.0012, m=0.6, ro=0.06 * a)
def concrete():
    f = sp(1.7, 18); g = fine(19); pit = S(2.3, 2.9, fine(20, 1.4)); st = S(0.6, 2.4, sp(1.6, 21, 0.25, 1)); cr = blur(lines(cracks(3, 22, 0.3), 1, R), 0.6); return out((1 + 0.07 * f + 0.04 * g) * (1 - 0.32 * st) * (1 - 0.45 * pit) * (1 - 0.5 * cr), h=0.6 + 0.05 * f + 0.02 * g - 0.3 * pit - 0.3 * cr, amp=0.006, m=2, ro=0.05 * f)
def plastic(): d, i, _ = worley(9000, 23, R); return out(1 + 0.02 * sp(1.5, 24), h=S(0, 0.008, d[..., 1] - d[..., 0]), amp=0.00012, m=0.5, ro=0.03 * sp(1.2, 25))
def rubber(): return out(1 + 0.1 * sp(1.5, 26) + 0.08 * fine(27), h=0.5 + 0.1 * fine(28), amp=0.0006, m=0.5, ro=0.05 * sp(1.4, 29))
def fabric():
    n = 32; x = np.arange(R) / R * n * 2 * math.pi; X, Y = np.meshgrid(x, x); ck = ((np.arange(R) * n // R)[:, None] + (np.arange(R) * n // R)[None]) % 2; w = np.where(ck, np.abs(np.sin(X / 2)), np.abs(np.sin(Y / 2))); return out(0.7 + 0.45 * w + 0.05 * sp(1.4, 30), h=w, amp=0.0008, m=0.2, ro=0.15 + 0 * w, ao=0.6 + 0.4 * w)
def leather(): d, i, _ = worley(1500, 31, R); e = S(0, 0.014, d[..., 1] - d[..., 0]); f = sp(1.6, 32); return out((0.75 + 0.3 * e) * (1 + 0.07 * f), h=e, amp=0.0006, m=0.4, ro=-0.05 * e + 0.05 * f, ao=0.7 + 0.3 * e)
def brick():
    nx, ny = 8, 24; r = np.random.default_rng(33); y = np.arange(R) * ny // R; Y = np.arange(R) / R * ny % 1; X = (np.arange(R)[None] / R * nx + 0.5 * (y[:, None] % 2)); ix = X.astype(int) % nx; fx = X % 1; dx = np.minimum(fx, 1 - fx) * 0.23; dy = (np.minimum(Y, 1 - Y) * 0.0767)[:, None]; e = S(0.004, 0.009, np.minimum(dx, dy)); t = r.normal(1, 0.16, (ny, nx))[y[:, None], ix]; g = fine(34); m = np.array([1.45, 1.42, 1.35]); col = (t * (1 + 0.07 * g))[..., None] * np.ones(3) * e[..., None] + m * (1 - e[..., None]) * (1 + 0.05 * g)[..., None]; return out(col, h=0.75 * e + 0.05 * g, amp=0.009, m=1.84, ro=0.05 * g, ao=0.6 + 0.4 * e)
def tar(): g = fine(35, 0.5); f = sp(1.7, 36); s = np.arange(R) % 128; d = np.minimum(s, 127 - s)[:, None] * np.ones((1, R)); e = S(0, 2.5, d); st = S(0.7, 2.2, sp(1.9, 37)); return out((1 + 0.14 * g + 0.08 * f) * (0.5 + 0.5 * e) * (1 - 0.35 * st), h=0.5 + 0.06 * g + 0.3 * S(0, 6, s)[:, None], amp=0.006, m=4, ro=-0.2 * st + 0.03 * f)
def corrugated(): x = np.arange(R) / R * 8; h = 0.5 + 0.5 * np.cos(2 * math.pi * x)[None] * np.ones((R, 1)); f = sp(1.3, 38, 0.08, 1); return out((0.9 + 0.12 * h) * (1 + 0.07 * f), h=h, amp=0.028, ro=0.06 * f, ao=0.6 + 0.4 * h)
def shingle():
    ny, nx = 12, 10; r = np.random.default_rng(39); y = np.arange(R) * ny // R; Y = np.arange(R) / R * ny % 1; X = np.arange(R)[None] / R * nx + 0.5 * (y[:, None] % 2) + r.normal(0, 0.08, ny)[y][:, None]; ix = np.floor(X).astype(int) % nx; fx = X % 1; dx = np.minimum(fx, 1 - fx); t = r.normal(1, 0.14, (ny, nx))[y[:, None], ix]; low = Y[:, None] * np.ones((1, R)); gap = S(0.0, 0.035, dx) ; sh = 1 - 0.6 * S(0.88, 1.0, low); g = fine(40, 0.6); return out((t * (1 + 0.14 * g) * (0.45 + 0.55 * gap) * (0.55 + 0.45 * S(0, 0.12, low))), h=0.25 + 0.6 * low * gap + 0.04 * g, amp=0.016, m=2, ro=0.03 * g, ao=(0.55 + 0.45 * S(0, 0.15, low)) * (0.7 + 0.3 * gap))
def stone(): a, b = sp(1.8, 41), sp(1.0, 42, 1, 2); g = fine(43); return out((1 + 0.08 * a + 0.06 * b + 0.05 * g)[..., None] * np.array([1.02, 1, 0.96]), h=0.5 + 0.08 * b + 0.05 * g, amp=0.006, m=2.4, ro=0.05 * b)
FN = [smooth, paintworn, rust, galv, planks, grain, concrete, plastic, rubber, fabric, leather, brick, tar, corrugated, shingle, stone]
if __name__ == '__main__':
    from meshlib import to_srgb
    o = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'kit'); os.makedirs(o, exist_ok=True); q = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8'); sheet = Image.new('RGB', (8 * 230, 460))
    for i, f in enumerate(FN):
        a, n, ro, ao = f(); Image.fromarray(q(to_srgb(a)), 'RGB').save(f'{o}/A{i:02d}.png'); Image.fromarray(q(np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, ro, ao])), 'RGBA').save(f'{o}/B{i:02d}.png'); sheet.paste(Image.open(f'{o}/A{i:02d}.png').resize((230, 230)), ((i % 8) * 230, (i // 8) * 230))
    sheet.save('/tmp/claude-0/s/204506615364/scratchpad/k.png')
