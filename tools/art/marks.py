"""1024 decal atlas for streets: paint, arrows, manholes, drains, cracks, stains, soft shadow ramps."""
import os, sys, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import ground as G
S = 1024; A = np.zeros((S, S, 4)); uv = {}; r = np.random.default_rng(4)
def put(n, x, y, w, h, rgb, a): A[y:y + h, x:x + w, :3] = rgb; A[y:y + h, x:x + w, 3] = a; e = 1.5; uv[n] = [(x + e) / S, (y + e) / S, (x + w - e) / S, (y + h - e) / S]
def nz(h, w, b, s, k=1): f = G.spec(b, s, res=512); return f[:h, :w] if h <= 512 and w <= 512 else np.tile(f, (h // 512 + 1, w // 512 + 1))[:h, :w]
w = np.clip(1.15 - 0.5 * np.clip(nz(64, 1024, 0.8, 1) + 0.6 * nz(64, 1024, 1.6, 2), 0, 3), 0, 1); w[:3] *= 0.4; w[-3:] *= 0.4; put('paint', 0, 0, 1024, 64, np.dstack([0.86 + 0.05 * nz(64, 1024, 1, 3)] * 3).clip(0, 1), w)
def arrow(n, x, segs, heads):
    im = Image.new('L', (128 * 4, 256 * 4), 0); d = ImageDraw.Draw(im)
    for p in segs: d.line([(a * 4, b * 4) for a, b in p], fill=255, width=60, joint='curve')
    for p in heads: d.polygon([(a * 4, b * 4) for a, b in p], fill=255)
    m = np.asarray(im.resize((128, 256), Image.LANCZOS)) / 255.0; put(n, x, 64, 128, 256, 0.86, m * np.clip(1.1 - 0.45 * np.clip(nz(256, 128, 0.9, x + 5), 0, 3), 0, 1))
arrow('ar_s', 0, [[(64, 250), (64, 80)]], [[(64, 6), (100, 96), (28, 96)]]); arrow('ar_l', 128, [[(84, 250), (84, 130), (56, 100)]], [[(8, 98), (72, 52), (76, 134)]]); arrow('ar_r', 256, [[(44, 250), (44, 130), (72, 100)]], [[(120, 98), (56, 52), (52, 134)]]); arrow('ar_sr', 384, [[(44, 250), (44, 80)], [(44, 190), (80, 156)]], [[(44, 6), (76, 90), (12, 90)], [(124, 146), (72, 112), (72, 186)]])
g = np.arange(128) - 63.5; X, Y = np.meshgrid(g, g); q = np.hypot(X, Y); m = np.clip((60 - q) / 2, 0, 1); pat = 0.2 + 0.07 * ((np.floor(X / 9) + np.floor(Y / 9)) % 2) + 0.03 * nz(128, 128, 0.6, 9); pat = np.where((q > 50) & (q < 54), 0.08, pat); pat = np.where(np.hypot(np.abs(X) - 26, Y) < 4, 0.05, pat); put('manhole', 512, 64, 128, 128, np.dstack([pat * 1.02, pat, pat * 0.96]), m)
gr = np.where((np.abs(X) < 56) & (np.abs(Y) < 34), np.where((np.floor((X + 64) / 8) % 2 == 0) & (np.abs(Y) < 28), 0.03, 0.24), 0); put('drain', 640, 64, 128, 128, np.dstack([gr] * 3), ((np.abs(X) < 58) & (np.abs(Y) < 36)).astype(float))
for k in range(2):
    c = G.blur(G.lines(G.cracks(3, 60 + k, 0.8, 0.5, 0.015), 3, 256), 0.8); f = np.arange(256) - 127.5; XX, YY = np.meshgrid(f, f); e = np.clip((124 - np.maximum(np.abs(XX), np.abs(YY))) / 30, 0, 1); put(f'crack{k}', k * 256, 320, 256, 256, 0.045, np.clip(c * 1.5, 0, 1) * e * 0.9)
f = np.arange(256) - 127.5; XX, YY = np.meshgrid(f, f); qq = np.hypot(XX, YY) / 124
for k in range(2): n = nz(256, 256, 1.9, 70 + k); s_ = np.clip((1 - qq) * 1.6 + 0.35 * n - 0.35, 0, 1); put(f'stain{k}', 512 + k * 256, 320, 256, 256, np.dstack([0.05 + 0 * n, 0.047 + 0 * n, 0.042 + 0 * n]), s_ * 0.55)
bx = np.maximum(np.abs(XX) / 118, np.abs(YY) / 118) + 0.012 * nz(256, 256, 1.3, 80); m = np.clip((1 - bx) * 30, 0, 1); ed = np.clip((1 - bx) * 14, 0, 1); put('patch', 0, 576, 256, 256, np.dstack([0.13 * ed + 0.035 * (1 - ed) + 0.012 * nz(256, 256, 0.3, 81)] * 3).clip(0, 1), m * 0.92)
t = np.linspace(1, 0, 128)[:, None] * np.ones((1, 256)); put('ao', 256, 576, 256, 128, 0.0, t ** 1.9 * 0.62)
put('blob', 512, 576, 256, 256, 0.0, np.clip(1 - np.hypot(XX, YY) / 126, 0, 1) ** 1.3 * 0.75)
sc = np.clip((1 - qq) * 1.5 + 0.45 * nz(256, 256, 1.5, 90) * (1 - qq) - 0.1, 0, 1); put('scorch', 768, 576, 256, 256, np.dstack([0.02 + 0.02 * qq] * 3), sc * 0.95)
tr = np.exp(-((np.arange(64) - 31.5) / 20) ** 6)[:, None] * np.clip(0.75 + 0.2 * nz(64, 512, 0.7, 95), 0, 1) * (0.7 + 0.3 * (np.sin(np.arange(64) / 64 * 2 * math.pi * 5)[:, None] > -0.4)); put('skid', 256, 704, 256, 64, 0.02, tr[:, :256] * 0.7)
hl = np.zeros((128, 128)); th = np.arctan2(Y, X); hl = np.clip(1 - q / (7 + 2.2 * np.cos(th * 5 + 1)), 0, 1) * 3; rim = np.clip(1 - np.abs(q - 13 - 3 * np.cos(th * 7)) / 11, 0, 1) * (0.5 + 0.5 * np.cos(th * 9 + 2)); put('hole', 256, 768, 128, 128, np.dstack([0.02 + 0.42 * rim] * 3), np.clip(hl + rim * 0.55, 0, 1))
hd = np.exp(-((X / 34) ** 2 + (Y / 60) ** 2) * 1.3); put('beam', 384, 768, 128, 128, 1.0, hd)
A[..., :3][A[..., 3] == 0] = 0.3; o = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'marks'); os.makedirs(o, exist_ok=True); Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA').save(o + '/marks.png'); json.dump(uv, open(o + '/marks.json', 'w')); print(sorted(uv))
