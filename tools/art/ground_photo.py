"""Second pass over the ground tiles: the drawn layout (joints, cracks, furrows) from ground.py keeps its place, the matter itself comes from photographs."""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo as P
from photo import LUM, blur, to_lin, to_srgb
from PIL import Image
R = 1024; B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'build')); I = B + '/ground0'; O = B + '/ground'
def old(i):
    a = np.asarray(Image.open(f'{I}/A{i:02d}.png')).astype('f4') / 255; b = np.asarray(Image.open(f'{I}/B{i:02d}.png')).astype('f4') / 255; n = b[..., :2] * 2 - 1; n = np.dstack([n, np.sqrt(np.maximum(1 - (n ** 2).sum(-1), 0.04))]); return dict(alb=to_lin(a[..., :3]), h=a[..., 3], nor=n, ro=b[..., 2], ao=b[..., 3])
def lay(n0, n1, k=1.0): q = np.dstack([n0[..., 0] + k * n1[..., 0] / np.maximum(n1[..., 2], 0.3) * n0[..., 2], n0[..., 1] + k * n1[..., 1] / np.maximum(n1[..., 2], 0.3) * n0[..., 2], n0[..., 2]]); return q / np.linalg.norm(q, axis=-1, keepdims=True)
def rat(o, keep=0.4, chroma=0.8, amp=1.0, s=0.14): return P.ratio(P.even(o['alb'], keep, s), chroma, amp, 1.0)
def lin(h): return to_lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]))
def tone(alb, col, k=1.0): m = alb.mean((0, 1)); return alb * ((1 - k) + k * lin(col) / m)
def out(i, alb, nor, ro, ao, h): P.save(O, i, alb, h, nor, ro, ao); print('ground', i, np.round(to_srgb(alb.mean((0, 1))) * 255).astype(int), flush=True)
def asphalt(i, col, k2):
    o = old(i); c = P.load('clean_asphalt', R, 2); a = P.load('asphalt_02', R, 2); g = P.load('worn_asphalt', R, 2); f = rat(c, 0.3, 0.6, 1.7) * (1 + (rat(g, 0.2, 0.6, 1.0) - 1) * 0.30); crk = np.clip(rat(a, 0.3, 0.5, 1.0) @ LUM, 0.25, 1.4)[..., None]
    q = o['alb'] / o['alb'].mean((0, 1)); alb = tone(q * f * (1 + (crk - 1) * k2), col); out(i, alb, lay(lay(o['nor'], c['nor'], 1.0), a['nor'], 0.7 * k2), 0.5 * o['ro'] + 0.5 * c['ro'] - 0.02, o['ao'] * (0.6 + 0.4 * a['ao']), np.clip(0.6 * o['h'] + 0.4 * a['h'], 0, 1))
def over(i, ph, col, reps=1, keep=0.4, chroma=0.5, amp=1.0, nk=0.9, mixin=1.0, rot=0, ok=1.0):
    """Own layout x photographed matter."""
    o = old(i); p = P.load(ph, R, reps, rot); q = (o['alb'] / o['alb'].mean((0, 1))) ** ok; alb = tone(q * (1 + (rat(p, keep, chroma, amp) - 1) * mixin), col); out(i, alb, lay(o['nor'], p['nor'], nk), 0.4 * o['ro'] + 0.6 * p['ro'], o['ao'] * (0.5 + 0.5 * p['ao']), np.clip(0.7 * o['h'] + 0.3 * p['h'], 0, 1))
def pure(i, ph, col, reps=1, keep=0.45, chroma=0.8, amp=1.0, nk=1.1, rot=0, k=1.0):
    p = P.load(ph, R, reps, rot); alb = tone(rat(p, keep, chroma, amp) * p['alb'].mean((0, 1)), col, k); out(i, alb, P.tilt(p['nor'], nk), p['ro'], p['ao'], p['h'])
JOB = {0: lambda: asphalt(0, '#4a4947', 0.25), 1: lambda: asphalt(1, '#504e4a', 0.8), 2: lambda: over(2, 'dirty_concrete', '#8a857b', 2, 0.45, 0.4, 0.75, 1.0), 3: lambda: over(3, 'concrete_floor_worn_001', '#837e74', 2, 0.6, 0.6, 1.3, 1.1),
       4: lambda: pure(4, 'herringbone_brick_03', '#75574c', 1, 0.6, 0.85, 1.1), 5: lambda: pure(5, 'cobblestone_05', '#6d6960', 1, 0.5, 0.75, 1.0, 1.0), 6: lambda: grass(), 7: lambda: over(7, 'withered_grass', '#7d7352', 1, 0.5, 0.7, 0.8, 0.8, ok=0.55),
       8: lambda: over(8, 'dirt', '#6d5b47', 2, 0.5, 0.9, 1.3, 1.2, ok=0.7), 9: lambda: over(9, 'sand_01', '#b8a67f', 2, 0.45, 0.5, 0.75, 0.8), 10: lambda: rock(), 11: lambda: over(11, 'asphalt_02', '#5b5751', 2, 0.35, 0.4, 0.8, 0.8),
       12: lambda: pure(12, 'old_planks_02', '#7e7264', 2, 0.55, 0.7, 1.05, 1.0, 1), 13: lambda: over(13, 'dirt', '#6a5842', 2, 0.5, 0.8, 1.3, 1.0), 14: lambda: over(14, 'sandstone_blocks_04', '#958c7d', 1, 0.6, 0.5, 1.3, 1.0), 15: lambda: over(15, 'granite_tile_04', '#7d7a75', 1, 0.35, 0.4, 0.8, 0.7)}
def grass():
    o = old(6); p = P.load('leafy_grass', R, 1); r = rat(p, 0.5, 0.55, 0.85); q = (o['alb'] / o['alb'].mean((0, 1))) ** 0.8; g = blur(np.random.default_rng(4).standard_normal((R, R)), R * 0.07); t = np.clip(0.5 + 0.5 * g / g.std(), 0, 1)[..., None]; alb = q * r * (lin('#5d6b38') * (1 - t) + lin('#70693f') * t); alb = tone(alb, '#626a3b'); out(6, alb, lay(o['nor'], p['nor'], 0.7), 0.5 * o['ro'] + 0.5 * p['ro'], o['ao'], o['h'])
def rock():
    a = P.load('rock_face_03', R, 1); b = P.load('cliff_side', R, 2); g = blur(np.random.default_rng(9).standard_normal((R, R)), R * 0.05); t = np.clip(0.5 + 0.9 * g / g.std() + 0.5 * (a['h'] - b['h']), 0, 1)[..., None]; r = rat(a, 0.6, 0.45, 1.25) * t + rat(b, 0.5, 0.30, 0.85) * (1 - t); n = a['nor'] * t + b['nor'] * (1 - t); n /= np.linalg.norm(n, axis=-1, keepdims=True); t = t[..., 0]; out(10, r * lin('#7a7165'), P.tilt(n, 1.3), a['ro'] * t + b['ro'] * (1 - t), a['ao'] * t + b['ao'] * (1 - t), a['h'] * t + b['h'] * (1 - t))
if __name__ == '__main__': [JOB[i]() for i in ([int(a) for a in sys.argv[1:]] or range(16))]
