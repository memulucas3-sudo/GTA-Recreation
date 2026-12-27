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
TK = '/opt/src/ph/tex2k'
def fine(n, res=R, metres=5.0, rot=0, seed=1):
    """A photograph at its real size on a tile of `metres`, without a seam: the photo is laid out several times, each time from another place and turned, and the pieces run into each other along a wavy border."""
    q = P._info[n]['dimensions'][0] / 1000.0; s = int(round(res * q / metres)); D0 = P.D; o = {}
    im = {m: Image.open(f'{TK}/{n}_{m}.jpg') for m in ('diff', 'nor', 'rough', 'ao', 'disp')}
    for m, mode in (('diff', 'RGB'), ('nor', 'RGB'), ('rough', 'L'), ('ao', 'L'), ('disp', 'L')): a = np.asarray(im[m].convert(mode)).astype('f4') / 255; a = to_lin(a) if m == 'diff' else a; o[m] = P._rs(a, s)
    r = np.random.default_rng(seed); g = np.arange(res); X, Y = np.meshgrid(g, g); w = [blur(r.standard_normal((res, res)), res * 0.045) for _ in range(5)]; w = np.stack([v / v.std() for v in w]); w = np.exp(w * 11.0 - (w * 11.0).max(0)); w /= w.sum(0); out_ = {}
    pl = [(int(r.integers(s)), int(r.integers(s)), int(r.integers(4))) for _ in w]
    per = res / max(1, round(res / s)) / s          # the photo repeats a whole number of times across the tile, so that it closes on itself
    for m, a in o.items():
        t = 0
        for k, (dx, dy, q_) in enumerate(pl):
            b = np.rot90(a, q_).copy()
            if m == 'nor':
                for _ in range(q_ % 4): x, y = b[..., 0].copy(), b[..., 1].copy(); b[..., 0], b[..., 1] = 1 - y, x
            u = ((X / per + dx) % s).astype(int) % s; v = ((Y / per + dy) % s).astype(int) % s; c = b[v, u]; t = t + c * (w[k] if c.ndim == 2 else w[k][..., None])
        out_[m] = t
    n_ = out_['nor'] * 2 - 1; n_[..., 2] = np.maximum(n_[..., 2], 0.2); return dict(alb=out_['diff'], nor=n_ / np.linalg.norm(n_, axis=-1, keepdims=True), ro=out_['rough'], ao=out_['ao'], h=(lambda h: np.clip((h - np.percentile(h, 1)) / max(np.percentile(h, 99) - np.percentile(h, 1), 1e-4), 0, 1))(out_['disp']))
def noise(seed, s): g = blur(np.random.default_rng(seed).standard_normal((R, R)), R * s); return g / g.std()
def grit(c, keep, chroma, amp): return np.clip(rat(c, keep, chroma, amp, 0.10) / 0.4, 0.30, 2.6)          # around 1
def asphalt(i, col, k2):
    """0 = a sound road surface, 1 = an old one: greyer, stones laid bare. No cracks here, they would come back every five metres: cracks and patches are marks of their own (marks.py)."""
    a = fine('asphalt_pit_lane', seed=3 + i); b = fine('asphalt_07' if not i else 'asphalt_04', seed=13 + i); t = np.clip(0.5 + 0.55 * noise(5 + i, 0.035) + (0.05 if i else -0.15), 0, 1)[..., None]; top = lambda q, n: (lambda g: np.clip((g - blur(g, 10)) / (g - blur(g, 10)).std(), -2.6, 3.0))((q[n] @ LUM) if n == 'alb' else q[n])
    # the stones themselves: light ones, dark binder between them; the photograph's own colour differences and its relief decide which is which
    s_ = top(a, 'alb') * (1 - t[..., 0]) + top(b, 'alb') * t[..., 0]; g_ = top(a, 'h') * (1 - t[..., 0]) + top(b, 'h') * t[..., 0]; r = np.random.default_rng(70 + i); peb = blur(r.standard_normal((R, R)), 0.75); peb /= peb.std(); f = 1 + (0.140 if i else 0.105) * s_ + (0.030 if i else 0.020) * g_ + (0.105 if i else 0.080) * np.clip(peb, -1.6, 3.0)
    f = f * (1 + 0.028 * noise(25 + i, 0.09) + 0.030 * noise(35 + i, 0.022)); f = np.clip(f, 0.45, 1.95); hue = 1 + np.array([0.030, 0.004, -0.045]) * (0.32 * np.clip(peb, -2, 2) + 0.30 * noise(45 + i, 0.02))[..., None]; alb = tone(f[..., None] * hue, col)
    t = t[..., 0]; nor = a['nor'] * (1 - t[..., None]) + b['nor'] * t[..., None]; nor /= np.linalg.norm(nor, axis=-1, keepdims=True); gy, gx = np.gradient(blur(peb, 0.5)); nor = lay(nor, np.dstack([-gx, gy, np.ones_like(gx)]) / np.sqrt(1 + gx * gx + gy * gy)[..., None], 0.20 if i else 0.14)
    ro = np.clip(0.86 - 0.035 * np.clip(peb, -1, 2) + 0.03 * noise(55 + i, 0.05), 0.55, 0.97); ao = np.clip(0.86 + 0.07 * np.clip(peb, -1.5, 1.5) + 0.03 * g_, 0.5, 1); h = np.clip(0.42 + 0.06 * g_ + 0.05 * peb + 0.14 * noise(65 + i, 0.07), 0, 1); m = alb @ LUM; print('  spread', round(float(m.std() / m.mean()), 3), 'mean', round(float(m.mean()), 4)); out(i, alb, P.tilt(nor, 1.5 if i else 1.2), ro, ao, h)
def slabs(i, ph, col, n, size, joint=0.008, var=0.07, seed=5, gum=0, res='tex', chroma=0.35, amp=1.0, nk=1.0, cols=None):
    """Paving of n x n slabs on a tile of `size` metres: every slab is cut from another place of the photograph, turned, a shade lighter or darker, its edges rounded, the joints full of dirt."""
    p = {m: Image.open(f'/opt/src/ph/{res}/{ph}_{m}.jpg') for m in ('diff', 'nor', 'rough')}; q = P._info[ph]['dimensions'][0] / 1000.0; s_ = int(round(R * q / size)); A = to_lin(P._rs(np.asarray(p['diff'].convert('RGB')).astype('f4') / 255, s_)); A = P.even(A, 0.42, 0.12); A = np.clip(P.ratio(A, chroma, amp, 1.0), 0.45, 1.7)
    Nn = P._rs(np.asarray(p['nor'].convert('RGB')).astype('f4') / 255, s_) * 2 - 1; Ro = P._rs(np.asarray(p['rough'].convert('L')).astype('f4') / 255, s_); r = np.random.default_rng(seed); w = R // n; alb = np.zeros((R, R, 3)); nor = np.zeros((R, R, 3)); ro = np.zeros((R, R)); lev = np.zeros((R, R))
    for y in range(n):
        for x in range(n):
            k = int(r.integers(4)); dx, dy = r.integers(0, max(1, s_ - w), 2) if s_ > w else (0, 0); ix, iy = (np.arange(w) + dx) % s_, (np.arange(w) + dy) % s_; a, m, o = [np.rot90(v[np.ix_(iy, ix)], k) for v in (A, Nn, Ro)]; m = m.copy()
            for _ in range(k): u, v = m[..., 0].copy(), m[..., 1].copy(); m[..., 0], m[..., 1] = -v, u
            sl = np.s_[y * w:(y + 1) * w, x * w:(x + 1) * w]; f = 1 + var * r.normal(); f = f * (0.80 if r.random() < 0.07 else 1.0); alb[sl] = a * f * (1 + np.array([0.016, 0.0, -0.020]) * r.normal()); tx, ty = r.normal(0, 0.012, 2); m[..., 0] += tx; m[..., 1] += ty; nor[sl] = m; ro[sl] = o; lev[sl] = r.random()
    g = (np.arange(R) + 0.5) / R * size; e = size / n; wob = 0.0022 * noise(seed + 1, 0.006); d1 = lambda t: np.abs((t + e / 2) % e - e / 2); X, Y = np.meshgrid(g, g); D = np.minimum(d1(X + wob), d1(Y + wob)); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); jo = 1 - sm(joint * 0.40, joint * 1.05, D); near = np.exp(-(D / 0.045) ** 2)
    alb = alb * (1 - 0.10 * near * (0.6 + 0.4 * np.clip(noise(seed + 2, 0.02), -1, 1)))[..., None]; alb = alb * (1 + 0.035 * noise(seed + 3, 0.05) + 0.02 * noise(seed + 4, 0.16))[..., None]
    for _ in range(gum):          # trodden-in chewing gum
        cx, cy, rr = *r.uniform(0, size, 2), r.uniform(0.010, 0.022); dx, dy = (np.abs(X - cx) + size / 2) % size - size / 2, (np.abs(Y - cy) + size / 2) % size - size / 2; b = sm(rr * 1.15, rr * 0.8, np.hypot(dx, dy * r.uniform(0.75, 1.3)) + 0.003 * noise(seed + 6, 0.004)); alb = alb * (1 - b * r.uniform(0.18, 0.42))[..., None]
    dirt = np.array([0.52, 0.48, 0.40]) * (1 + 0.25 * noise(seed + 7, 0.004))[..., None]; alb = alb * (1 - jo[..., None]) + dirt * jo[..., None]; h = np.clip(0.70 + 0.12 * (lev - 0.5) - 0.55 * jo - 0.10 * near + 0.05 * noise(seed + 8, 0.03), 0, 1); hh = blur(-sm(0, 1, jo) * 1.0, 0.8); gy, gx = np.gradient(hh); nor = P.tilt(nor / np.linalg.norm(nor, axis=-1, keepdims=True), nk); nor = lay(nor, np.dstack([-gx, gy, np.ones_like(gx)]) / np.sqrt(1 + gx * gx + gy * gy)[..., None], 0.9)
    out(i, tone(alb, col), nor, np.clip(0.35 * ro + 0.52 + 0.08 * jo, 0.45, 0.97), 1 - 0.45 * jo - 0.10 * near, h)
def over(i, ph, col, reps=1, keep=0.4, chroma=0.5, amp=1.0, nk=0.9, mixin=1.0, rot=0, ok=1.0):
    """Own layout x photographed matter."""
    o = old(i); p = P.load(ph, R, reps, rot); q = (o['alb'] / o['alb'].mean((0, 1))) ** ok; alb = tone(q * (1 + (rat(p, keep, chroma, amp) - 1) * mixin), col); out(i, alb, lay(o['nor'], p['nor'], nk), 0.4 * o['ro'] + 0.6 * p['ro'], o['ao'] * (0.5 + 0.5 * p['ao']), np.clip(0.7 * o['h'] + 0.3 * p['h'], 0, 1))
def pure(i, ph, col, reps=1, keep=0.45, chroma=0.8, amp=1.0, nk=1.1, rot=0, k=1.0):
    p = P.load(ph, R, reps, rot); alb = tone(rat(p, keep, chroma, amp) * p['alb'].mean((0, 1)), col, k); out(i, alb, P.tilt(p['nor'], nk), p['ro'], p['ao'], p['h'])
JOB = {0: lambda: asphalt(0, '#5b5957', 0.25), 1: lambda: asphalt(1, '#69655e', 0.8), 2: lambda: slabs(2, 'concrete_floor_worn_001', '#87837a', 4, 6.0, 0.008, 0.055, 5, 46, amp=1.15), 3: lambda: slabs(3, 'hangar_concrete_floor', '#807b72', 2, 6.0, 0.011, 0.030, 9, 0, amp=0.9),
       4: lambda: pure(4, 'herringbone_brick_03', '#75574c', 1, 0.6, 0.85, 1.1), 5: lambda: pure(5, 'cobblestone_05', '#6d6960', 1, 0.5, 0.75, 1.0, 1.0), 6: lambda: nature(6, 'leafy_grass', '#626a3b', 1, 0.80, 1.05, 1.1), 7: lambda: nature(7, 'forrest_ground_01', '#7d7352', 1, 0.55, 0.95, 1.1),
       8: lambda: nature(8, 'dry_ground_rocks', '#7b6c58', 1, 0.60, 0.95, 1.1), 9: lambda: nature(9, 'sand_01', '#b8a67f', 2, 0.5, 0.75, 0.9, lo=0.80, hi=1.2), 10: lambda: rock(), 11: lambda: over(11, 'asphalt_02', '#5b5751', 2, 0.35, 0.4, 0.8, 0.8),
       12: lambda: pure(12, 'old_planks_02', '#7e7264', 2, 0.55, 0.7, 1.05, 1.0, 1), 13: lambda: furrows(13, 'dry_mud_field_001', '#6a5842'), 14: lambda: over(14, 'sandstone_blocks_04', '#958c7d', 1, 0.6, 0.5, 1.3, 1.0), 15: lambda: over(15, 'granite_tile_04', '#7d7a75', 1, 0.35, 0.4, 0.8, 0.7)}
def calm(a, keep, s): return P.even(P.even(a, keep, s), 0.6, 0.02)
def nature(i, ph, col, reps=1, chroma=0.7, amp=1.0, nk=1.0, rot=0, lo=0.42, hi=1.9, s=0.05, keep=0.08):
    """Grass, earth, sand: a photograph without any slow drift of brightness or hue, so that its repeat cannot be seen from afar; what varies over metres comes from the map of the land"""
    p = P.load(ph, R, reps, rot); r = P.ratio(calm(p['alb'], keep, s), chroma, amp, 1.0); g = np.clip(r @ P.LUM, lo, hi)[..., None]; r = r * g / np.maximum((r @ P.LUM)[..., None], 1e-3); out(i, tone(r * lin(col), col), P.tilt(p['nor'], nk), p['ro'], p['ao'], p['h'])
def furrows(i, ph, col, n=8):
    """ploughed earth: photographed soil laid in ridges"""
    p = P.load(ph, R, 2); r = P.ratio(calm(p['alb'], 0.08, 0.05), 0.7, 1.15, 1.0); v = np.arange(R) / R; w1, w2 = (blur(np.random.default_rng(k).standard_normal((R, R)), R * q) for k, q in ((3, 0.03), (4, 0.010))); w1 /= w1.std(); w2 /= w2.std(); t = 2 * np.pi * n * v[:, None] + 0.35 * w1 + 0.22 * w2; h = 0.5 + 0.5 * np.cos(t); h = h ** 0.8; sh = 0.62 + 0.55 * h; c = tone(r * lin(col), col) * sh[..., None]; c = tone(c, col); k = -0.55 * np.sin(t); nr = P.tilt(p['nor'], 1.2); nr = np.dstack([nr[..., 0], nr[..., 1] + k * nr[..., 2], nr[..., 2]]); nr /= np.linalg.norm(nr, axis=-1, keepdims=True); out(i, c, nr, p['ro'], p['ao'] * (0.6 + 0.4 * h), np.clip(0.75 * h + 0.25 * p['h'], 0, 1))
def rock():
    a = P.load('rock_face_03', R, 1); b = P.load('cliff_side', R, 2); g = blur(np.random.default_rng(9).standard_normal((R, R)), R * 0.05); t = np.clip(0.5 + 0.9 * g / g.std() + 0.5 * (a['h'] - b['h']), 0, 1)[..., None]; r = rat(a, 0.6, 0.45, 1.25) * t + rat(b, 0.5, 0.30, 0.85) * (1 - t); n = a['nor'] * t + b['nor'] * (1 - t); n /= np.linalg.norm(n, axis=-1, keepdims=True); t = t[..., 0]; out(10, r * lin('#7a7165'), P.tilt(n, 1.3), a['ro'] * t + b['ro'] * (1 - t), a['ao'] * t + b['ao'] * (1 - t), a['h'] * t + b['h'] * (1 - t))
def means():
    """The mean colour of every ground tile (linear), as the terrain shader needs it: photographs there only say how much lighter or darker than their own mean a spot is"""
    from PIL import Image; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); out = ['// written by tools/art/ground_photo.py: 1 / mean colour of the ground photographs']
    for i in (6, 7, 8, 9, 10, 13): m = P.to_lin(np.asarray(Image.open(f'{D}/build/ground/A{i:02d}.png').convert('RGB'), 'f4') / 255).mean((0, 1)); out.append(f'const vec3 INV{i} = vec3({1 / m[0]:.3f}, {1 / m[1]:.3f}, {1 / m[2]:.3f});')
    open(f'{D}/game/shaders/ground_mean.gdshaderinc', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[1:]))
if __name__ == '__main__': [JOB[i]() for i in ([int(a) for a in sys.argv[1:]] or range(16))]; means()
