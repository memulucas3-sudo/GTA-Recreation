"""Foliage atlas: every leaf is modelled, arranged on twigs and baked to albedo+alpha and normal+thickness. 2048x2048, 4x4 cells of 512."""
import sys, os, math, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from meshlib import *; from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); B_ = ROOT + '/build/leaves'; os.makedirs(B_, exist_ok=True); pi, cos, sin = math.pi, math.cos, math.sin
SH = {  # right half outlines (x, v) from base to tip, mirrored
 'maple': [(0.03, 0.0), (0.2, 0.06), (0.42, 0.02), (0.34, 0.16), (0.56, 0.36), (0.4, 0.4), (0.44, 0.52), (0.2, 0.46), (0.24, 0.68), (0.13, 0.7), (0.0, 1.0)],
 'plane': [(0.03, 0.0), (0.26, 0.04), (0.5, 0.1), (0.42, 0.24), (0.58, 0.46), (0.36, 0.5), (0.3, 0.6), (0.26, 0.78), (0.12, 0.8), (0.0, 1.0)],
 'oak': [(0.02, 0.0), (0.07, 0.1), (0.18, 0.18), (0.1, 0.27), (0.27, 0.38), (0.15, 0.48), (0.31, 0.6), (0.17, 0.7), (0.22, 0.84), (0.1, 0.94), (0.0, 1.0)],
 'birch': [(0.02, 0.0), (0.24, 0.14), (0.33, 0.3), (0.28, 0.42), (0.24, 0.56), (0.16, 0.7), (0.08, 0.86), (0.0, 1.0)],
 'apple': [(0.02, 0.0), (0.18, 0.14), (0.27, 0.36), (0.26, 0.56), (0.16, 0.8), (0.0, 1.0)], 'box': [(0.03, 0.0), (0.26, 0.22), (0.32, 0.5), (0.22, 0.82), (0.0, 1.0)], 'petal': [(0.05, 0), (0.24, 0.4), (0.26, 0.7), (0.12, 0.96), (0, 1.0)]}
class Pl:
    def __init__(s, seed): s.M = Mesh(); s.r = np.random.default_rng(seed)
    def m(s, col, var=0.0, rough=0.5): c = srgb(col) if isinstance(col, str) else np.asarray(col); q = Mat('#000000', rough, 0, 0, 1.0); q.col = np.clip(c * (1 + var * s.r.normal(0, 1)) * (1 + var * 0.5 * s.r.normal(0, 1, 3)), 0.003, 1); return q
    def leaf(s, kind, p, ang, L_, col, tilt=0.0, roll=0.0, fold=0.22, curl=0.16, var=0.16, vein=True):
        """Leaf from base p (x, depth, z); ang = direction in the picture plane, 0 is up."""
        h = np.array(SH[kind]); n = len(h); m = s.m(col, var); fold *= s.r.uniform(0.5, 1.4); curl *= s.r.uniform(0.2, 1.6); mid = np.column_stack([np.zeros(n), h[:, 1]]); pts = np.vstack([mid, h * (1, 1), h * (-1, 1)]) * L_; dep = -fold * np.abs(pts[:, 0]) + curl * pts[:, 1] ** 2 / L_ ; P = np.column_stack([pts[:, 0], dep, pts[:, 1]]); R = rotm('y', math.degrees(ang)) @ rotm('x', math.degrees(tilt)) @ rotm('z', math.degrees(roll)); P = P @ R.T + np.asarray(p); F = []
        for i in range(n - 1): F += [(i, n + i, n + i + 1, i + 1) if h[i + 1, 0] > 1e-3 else (i, n + i, i + 1), (2 * n + i, i, i + 1, 2 * n + i + 1) if h[i + 1, 0] > 1e-3 else (2 * n + i, i, i + 1)]
        s.M.add(P, F, True, m, 1.0)
        if vein: v = s.m(np.minimum(m.col * 1.75 + 0.012, 1)); w = L_ * 0.011; q = np.array([(-w, -0.004, 0), (w, -0.004, 0), (0.0, curl * L_ * 0.8 - 0.004, L_ * 0.9)]) @ R.T + np.asarray(p); s.M.add(q, [(0, 1, 2)], False, v, 1.0); [s.M.add(np.array([(0, curl * L_ * t * t - 0.004, L_ * t), (0, curl * L_ * t * t - 0.004, L_ * (t + 0.035)), (sg_ * L_ * 0.24, curl * L_ * t * t - 0.004 - fold * 0.24 * L_, L_ * (t + 0.17))]) @ R.T + np.asarray(p), [(0, 1, 2), (2, 1, 0)], False, v, 1.0) for t in (0.22, 0.42) for sg_ in (-1, 1)]
    def twig(s, P, r0, r1, col='#5a4632'): s.M.tube(P, np.linspace(r0, r1, len(P)), 5, s.m(col, 0.05), True)
def broad(seed, kind, col, n_side, Ls, spread, droop=0.0, var=0.16, extra=None, tw='#5a4632', W=1.0):
    """Leafy branch tip filling a 1x1 m picture, stem entering at bottom centre."""
    s = Pl(seed); r = s.r; main = np.array([(0.5 * W + 0.05 * sin(t * 4 + seed), 0.02 * sin(t * 9), 0.0 + 0.8 * t) for t in np.linspace(0, 1, 9)]); s.twig(main, 0.012, 0.003, tw); tips = [(main[-1], 0.0)]
    for i in range(n_side):
        t = 0.1 + 0.84 * (i + 0.5) / n_side; b = np.array([np.interp(t, np.linspace(0, 1, 9), main[:, k]) for k in range(3)]); sd = 1 if i % 2 else -1; ln = spread * (1 - 0.62 * abs(t - 0.36) ** 1.15) * r.uniform(0.72, 1.12); a = sd * (1.25 - 0.55 * t + r.normal(0, 0.12)); e = [b + ln * q * np.array([sin(a + 0.18 * sd * q), r.normal(0, 0.03) - 0.10 * q * (1 if i % 3 else -1), cos(a + 0.18 * sd * q) - droop * q]) for q in np.linspace(0, 1, 6)]; s.twig(np.array(e), 0.006, 0.002, tw)
        for q in np.linspace(0.18, 1.0, max(4, int(ln / Ls * 3.4))): j = q * 5; k = min(int(j), 4); p = np.array(e[k]) * (1 - (j - k)) + np.array(e[k + 1]) * (j - k); w = r.choice([-1, 1]); s.leaf(kind, p + r.normal(0, 0.012, 3) + (0, -0.05 * r.random(), 0), a + w * r.uniform(0.2, 1.15) + (0 if droop <= 0 else np.sign(a) * droop * 1.2), Ls * r.uniform(0.72, 1.18), col, r.normal(0.0, 0.42), r.normal(0, 0.55), var=var)
    for t in np.linspace(0.12, 1.0, int(0.8 / Ls * 2.6)): b = np.array([np.interp(t, np.linspace(0, 1, 9), main[:, k]) for k in range(3)]); s.leaf(kind, b + (0, -0.06, 0), r.normal(0, 0.95), Ls * r.uniform(0.75, 1.1), col, r.normal(0, 0.4), r.normal(0, 0.5), var=var)
    if extra: extra(s)
    return s
def bough(seed, kind, col, Ls=0.062, n_side=10, spread=0.46, droop=0.05, var=0.20, extra=None, tw='#5a4632'):
    """A whole bough in a 1 x 1 picture (about 2 m of the crown): side branches, twigs on them, small leaves on those; light falls through between the twigs."""
    s = Pl(seed); r = s.r; main = np.array([(0.5 + 0.045 * sin(t * 4 + seed), 0.03 * sin(t * 9), 0.82 * t) for t in np.linspace(0, 1, 11)]); s.twig(main, 0.010, 0.0025, tw)
    def on(P, t): j = min(max(t, 0), 1) * (len(P) - 1); k = min(int(j), len(P) - 2); return np.asarray(P[k]) * (1 - (j - k)) + np.asarray(P[k + 1]) * (j - k)
    def spray(P, a, n, L_):      # leaves along a twig, left and right in turn, the last one at its tip
        for i in range(n): q = (i + 0.8) / n; w = 1 if i % 2 else -1; s.leaf(kind, on(P, q) + r.normal(0, 0.006, 3) + (0, -0.07 * r.random(), 0), a + w * r.uniform(0.25, 1.2) * (1 - 0.65 * q), L_ * r.uniform(0.68, 1.2), col, r.normal(0, 0.6), r.normal(0, 0.8), var=var, vein=False)
    for i in range(n_side + 1):
        sd = 1 if i % 2 else -1; t = 0.12 + 0.80 * (i + r.uniform(0.3, 0.7)) / n_side; a = sd * (1.25 - 0.55 * t + r.normal(0, 0.14)); ln = spread * (1 - 0.6 * abs(t - 0.36) ** 1.1) * r.uniform(0.74, 1.08)
        if i == n_side: t, a, ln = 0.97, 0.0, 0.13
        b = on(main, t); dp = r.normal(0, 0.18); e = np.array([b + ln * q * np.array([sin(a + 0.22 * sd * q), dp * q, cos(a + 0.22 * sd * q) - droop * q]) for q in np.linspace(0, 1, 6)]); s.twig(e, 0.0048, 0.0014, tw); m = max(2, int(ln / 0.068))
        for j in range(m):
            q = 0.12 + 0.86 * (j + 0.5) / m; w = 1 if j % 2 else -1; aa = a + w * r.uniform(0.45, 1.0) * (1 - 0.35 * q); l2 = 0.16 * (1 - 0.35 * q) * r.uniform(0.65, 1.15); o = on(e, q); d2 = r.normal(0, 0.4)
            f = np.array([o + l2 * u * np.array([sin(aa), d2 * u - 0.06, cos(aa) - 1.4 * droop * u]) for u in np.linspace(0, 1, 4)]); s.twig(f, 0.0020, 0.0009, tw); spray(f, aa, max(4, int(l2 / Ls * 2.9)), Ls)
        spray(e, a, max(3, int(ln / Ls * 1.1)), Ls)
    if extra: extra(s)
    return s
def apples(s):
    for x, z in ((0.3, 0.42), (0.66, 0.55), (0.48, 0.24), (0.74, 0.3), (0.4, 0.7)): s.M.sphere(0.036, 12, (x, -0.14, z), (1, 1, 0.92), s.m('#b8281c', 0.12)); s.twig(np.array([(x, -0.13, z + 0.03), (x + 0.01, -0.1, z + 0.08)]), 0.003, 0.002)
def pine(seed):
    s = Pl(seed); r = s.r; main = np.array([(0.5, 0, 0.72 * t) for t in np.linspace(0, 1, 6)]); s.twig(main, 0.017, 0.006, '#6a4a34'); ends = [(np.array([0.5, 0, 0.7]), 0.0)]
    for i, (t, a, l) in enumerate(((0.16, -1.1, 0.3), (0.24, 1.05, 0.33), (0.4, -0.9, 0.34), (0.5, 0.95, 0.32), (0.68, -0.7, 0.26), (0.76, 0.72, 0.26))): b = np.array([0.5, 0, 0.72 * t]); e = b + l * np.array([sin(a), r.normal(0, 0.1), cos(a)]); s.twig(np.array([b, (b + e) / 2 + (0, 0, -0.01), e]), 0.009, 0.005, '#6a4a34'); ends += [(e, a), ((b + e) / 2, a * 0.8)]
    for e, a in ends:
        for _ in range(150): th = a + r.normal(0, 0.95); L_ = r.uniform(0.11, 0.185); d = np.array([sin(th), r.uniform(-0.9, 0.35), cos(th)]); d /= np.linalg.norm(d); b = e - 0.07 * r.random() * np.array([sin(a), 0, cos(a)]); w = 0.0021; sd = np.array([cos(th), 0, -sin(th)]) * w; m = s.m(['#41582f', '#4c6637', '#35492a'][r.integers(3)], 0.14); s.M.add([b - sd, b + sd, b + d * L_ + sd * 0.3, b + d * L_ - sd * 0.3], [(0, 1, 2, 3)], False, m, 1.0)
    return s
def spruce(seed):
    s = Pl(seed); r = s.r; main = np.array([(0.5, 0.0, 0.96 * t) for t in np.linspace(0, 1, 8)]); s.twig(main, 0.014, 0.003, '#5c4330'); lines = [(main[0], main[-1], 0.0)]
    for i in range(18):
        t = 0.05 + 0.86 * i / 18; sd = 1 if i % 2 else -1; a = sd * (1.02 + r.normal(0, 0.07)); l = 0.46 * (1 - t) ** 0.8 + 0.06; b = np.array([0.5, 0, 0.96 * t]); e = b + l * np.array([sin(a), -0.05, cos(a)]); s.twig(np.array([b, e]), 0.005, 0.002, '#5c4330'); lines.append((b, e, a))
        for q in (0.4, 0.68): c = b + (e - b) * q; f = c + l * 0.34 * np.array([sin(a - sd * 0.7), -0.03, cos(a - sd * 0.7)]); s.twig(np.array([c, f]), 0.003, 0.002, '#5c4330'); lines.append((c, f, a - sd * 0.7))
    for b, e, a in lines:
        L_ = np.linalg.norm(e - b); n = int(L_ / 0.0042)
        for k in range(n): q = k / n; c = b + (e - b) * q; w = r.choice([-1, 1]); th = a + w * r.uniform(0.45, 1.2); d = np.array([sin(th), r.uniform(-0.7, 0.0), cos(th)]) * r.uniform(0.032, 0.05) * (1.1 - 0.4 * q); sd = np.array([cos(th), 0, -sin(th)]) * 0.0021; s.M.add([c - sd, c + sd, c + d + sd * 0.4, c + d - sd * 0.4], [(0, 1, 2, 3)], False, s.m(['#33503a', '#2c4632', '#3f5f42'][r.integers(3)], 0.13), 1.0)
    return s
def frond(seed):                                              # 1 x 2 m picture
    s = Pl(seed); r = s.r; P = np.array([(0.5 + 0.03 * sin(t * 3), 0.0, 1.97 * t) for t in np.linspace(0, 1, 14)]); s.twig(P, 0.022, 0.004, '#8a8f45')
    for i in range(54):
        t = 0.1 + 0.89 * i / 54
        for sd in (-1, 1):
            L_ = 0.5 * sin(min(1, 0.2 + 1.0 * t) * pi * 0.86) ** 0.7 * r.uniform(0.86, 1.06); L_ = max(L_, 0.12); b = np.array([0.5 + 0.03 * sin(t * 3), -0.01, 1.97 * t]); a = sd * (1.12 - 0.62 * t + r.normal(0, 0.05)); w = 0.0165; pts = []
            for q in np.linspace(0, 1, 6): aa = a + sd * 0.42 * q * q; c = b + L_ * q * np.array([sin((a + aa) / 2), 0, cos((a + aa) / 2)]) + (0, 0.05 * q * q, -0.06 * q * q); ww = w * (1 - q ** 2.2) * (0.5 + 1.4 * min(q * 3, 1) * 0.5); n = np.array([cos(aa), 0, -sin(aa)]); pts += [c - n * ww, c + (0, -0.006, 0), c + n * ww]
            m = s.m('#6f8c3a' if r.random() < 0.9 else '#a89a4a', 0.14); m2 = s.m(m.col * 0.8); s.M.add(pts, [(3 * k, 3 * k + 1, 3 * k + 4, 3 * k + 3) for k in range(5)], True, m, 1.0); s.M.add(pts, [(3 * k + 1, 3 * k + 2, 3 * k + 5, 3 * k + 4) for k in range(5)], True, m2, 1.0)
    return s
def dense(seed, kind='box', col='#47662e', Ls=0.075, n=1500, var=0.2):   # clipped hedge wall; wraps at the borders
    s = Pl(seed); r = s.r; bk = s.m('#1c2a14'); s.M.add([(-0.2, 0.25, -0.2), (1.2, 0.25, -0.2), (1.2, 0.25, 1.2), (-0.2, 0.25, 1.2)], [(0, 1, 2, 3)], False, bk, 1.0)
    for k in range(n):
        x, z = r.random(2); y = r.uniform(-0.1, 0.16) ; a, tl, rl, l = r.uniform(-pi, pi), r.normal(0.2, 0.5), r.normal(0, 0.6), Ls * r.uniform(0.7, 1.25); c = np.array(srgb(col)) * (0.55 + 0.75 * (0.16 - y) / 0.26); st = r.bit_generator.state
        for dx in ((0, 1) if x < 0.1 else (0, -1) if x > 0.9 else (0,)):
            for dz in ((0, 1) if z < 0.1 else (0, -1) if z > 0.9 else (0,)): r.bit_generator.state = st; s.leaf(kind, (x + dx, y, z + dz), a, l, c, tl, rl, var=var, vein=False)
    return s
def fern(seed):
    s = Pl(seed); r = s.r
    for j, (a0, L0) in enumerate(((-0.95, 0.72), (0.95, 0.74), (-0.5, 0.9), (0.52, 0.88), (0.02, 0.96), (-1.3, 0.5), (1.3, 0.52))):
        P = [np.array([0.5, -0.02 * j, 0.0])]; a = a0 * 0.45; n = 26
        for i in range(n): a += (a0 * 1.35 - a) * 0.055; P.append(P[-1] + L0 / n * np.array([sin(a), 0, cos(a)]))
        P = np.array(P); s.twig(P, 0.0055, 0.0015, '#5c6a2c')
        for i in range(3, n):
            t = i / n; d = P[i + 1] - P[i]; a = math.atan2(d[0], d[2]); l = 0.15 * sin(min(1, 0.25 + t * 0.95) * pi) ** 0.8 + 0.012
            for sd in (-1, 1): s.leaf('petal', P[i], a + sd * 1.15, l * r.uniform(0.85, 1.1), '#5f8432', r.normal(0, 0.25), sd * 0.3, 0.1, 0.1, 0.13, False)
    return s
def blades(seed, W, H_, n, col, w, bend=0.5, base=0.5, tips=None, spread=0.32):
    s = Pl(seed); r = s.r
    for k in range(n):
        a = r.normal(0, spread); L_ = H_ * r.uniform(0.55, 0.98); b = np.array([W * base + r.normal(0, W * 0.1), r.uniform(-0.08, 0.08), 0]); m = s.m(col[r.integers(len(col))], 0.15); pts = []; c = b.copy(); aa = a; N = 9
        for i in range(N + 1): t = i / N; ww = w * (1 - t ** 2.4) * (0.7 + 0.6 * min(t * 4, 1) * 0.5); q = np.array([cos(aa), 0, -sin(aa)]); pts += [c - q * ww, c + (0, -w * 0.5, 0), c + q * ww]; aa += np.sign(a) * bend * t * 0.32; c = c + L_ / N * np.array([sin(aa), 0, cos(aa)])
        s.M.add(pts, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(N) for j in (0, 1)], True, m, 1.0)
        if tips: tips(s, c - L_ / N * 0.6 * np.array([sin(aa), 0, cos(aa)]), aa, k)
    return s
def cattail(s, c, a, k):
    if k % 5 == 0: d = np.array([sin(a * 0.4), 0, cos(a * 0.4)]); c = c * (1, 1, 0.92); s.M.tube([c - d * 0.1, c - d * 0.09, c + d * 0.09, c + d * 0.1], [0.004, 0.017, 0.017, 0.004], 8, s.m('#5a3820', 0.1)); s.M.tube([c + d * 0.1, c + d * 0.17], 0.003, 4, s.m('#8a7a4a'))
def ear(s, c, a, k):
    d = np.array([sin(a), 0, cos(a)]); n = np.array([cos(a), 0, -sin(a)])
    for i in range(7):
        for sd in (-1, 1): q = c + d * 0.014 * i; s.leaf('petal', q + (0, -0.01, 0), a + sd * 0.45, 0.034, '#cfae60', 0, 0, 0.1, 0.1, 0.12, False); e = q + d * 0.085 + n * sd * 0.035; s.M.add([q - n * 0.0012, q + n * 0.0012, e], [(0, 1, 2)], False, s.m('#d9bd78', 0.1), 1.0)
def spike(cols, n=16, L0=0.022, step=0.012):
    def f(s, c, a, k):
        d = np.array([sin(a), 0, cos(a)])
        for i in range(n): [s.leaf('petal', c + d * step * (i - n * 0.6) + (0, -0.012, 0), a + sd * s.r.uniform(0.5, 1.4), L0 * (1.15 - 0.6 * i / n), cols[s.r.integers(len(cols))], 0, 0, 0.2, 0.1, 0.16, False) for sd in (-1, 0.4, 1)]
    return f
def blooms(s, c, a, k):
    r = s.r; col = ['#d8402e', '#e8c22e', '#f0ece0', '#c04a8a', '#7a5ac0', '#ea8a2a'][r.integers(6)]; R_ = r.uniform(0.032, 0.05); n = r.integers(6, 11); [s.leaf('petal', c + (0, -0.05, 0), i * 2 * pi / n, R_, col, -0.25, 0, 0.1, 0.3, 0.08, False) for i in range(n)]; s.M.sphere(R_ * 0.26, 8, c + (0, -0.06, 0), (1, 0.6, 1), s.m('#d9a52a' if col != '#e8c22e' else '#7a4a1c'))
def corn(seed):
    s = Pl(seed); r = s.r; s.twig(np.array([(0.25, 0, 0), (0.255, 0, 0.5), (0.25, 0, 0.92)]), 0.013, 0.006, '#7c9a45')
    for i in range(11):
        z = 0.08 + 0.066 * i; sd = 1 if i % 2 else -1; a = sd * 0.55; c = np.array([0.25, -0.01 * (i % 3), z]); pts = []; L_ = 0.42 * (1 - 0.045 * i); N = 10
        for k in range(N + 1): t = k / N; ww = 0.021 * (1 - t ** 1.9) * (0.6 + 0.5 * min(4 * t, 1)); q = np.array([cos(a), 0, -sin(a)]); pts += [c - q * ww, c + (0, -0.012, 0), c + q * ww]; a += sd * 0.2 * (0.35 + t); c = c + L_ / N * np.array([sin(a), 0, cos(a)])
        m = s.m('#64893a', 0.12); s.M.add(pts, [(3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3) for k in range(N) for j in (0, 1)], True, m, 1.0)
    for z, sd in ((0.4, 1), (0.5, -1)): d = np.array([sin(sd * 0.3), 0, cos(sd * 0.3)]); c = np.array([0.25 + sd * 0.02, -0.03, z]); s.M.tube([c, c + d * 0.05, c + d * 0.12, c + d * 0.16], [0.01, 0.022, 0.019, 0.005], 8, s.m('#8fae55')); [s.leaf('petal', c + d * 0.15, sd * 0.3 + r.normal(0, 0.5), 0.05, '#8a5a30', 0, 0, 0, 0, 0.1, False) for _ in range(5)]
    [s.M.add([np.array([0.25, -0.01, 0.9]) + (-0.002, 0, 0), np.array([0.25, -0.01, 0.9]) + (0.002, 0, 0), np.array([0.25 + 0.1 * sin(a), -0.01, 0.9 + 0.1 * cos(a)])], [(0, 1, 2)], False, s.m('#cdb068', 0.1), 1.0) for a in np.linspace(-0.9, 0.9, 11)]; return s
def bloomstalk(s, c, a, k): blooms(s, c, a, k) if k % 2 == 0 else None
CELLS = {  # name: (col, row, w, h in half cells, picture metres w, h, builder)
 'plane': (0, 0, 2, 2, 1, 1, lambda: bough(1, 'plane', '#64803a', 0.076)), 'maple': (2, 0, 2, 2, 1, 1, lambda: bough(2, 'maple', '#5a7532', 0.066)), 'birch': (4, 0, 2, 2, 1, 1, lambda: bough(3, 'birch', '#72903e', 0.046, 11, 0.44, 0.26)), 'oak': (6, 0, 2, 2, 1, 1, lambda: bough(4, 'oak', '#4b682d', 0.066)),
 'apple': (0, 2, 2, 2, 1, 1, lambda: bough(5, 'apple', '#597a37', 0.066, 10, 0.44, 0.05, extra=apples)), 'shrub': (2, 2, 2, 2, 1, 1, lambda: broad(6, 'box', '#4f7034', 18, 0.062, 0.44)), 'pine': (4, 2, 2, 2, 1, 1, lambda: pine(7)), 'spruce': (6, 2, 2, 2, 1, 1, lambda: spruce(8)),
 'palm': (0, 4, 2, 4, 1, 2, lambda: frond(9)), 'dense': (2, 4, 2, 2, 1, 1, lambda: dense(10)), 'fern': (4, 4, 2, 2, 1, 1, lambda: fern(11)), 'heather': (6, 4, 1, 2, 0.5, 1, lambda: blades(12, 0.5, 0.86, 34, ['#5a6a3a', '#6b7440'], 0.006, 0.18, tips=spike(['#a06aa8', '#b987b8', '#8a5a94'], 14), spread=0.15)), 'grass': (7, 4, 1, 2, 0.5, 1, lambda: blades(13, 0.5, 0.93, 46, ['#6f8f3a', '#5f8233', '#88994a'], 0.011, 0.36, spread=0.16)),
 'reeds': (2, 6, 1, 2, 0.5, 1, lambda: blades(14, 0.5, 0.97, 30, ['#76894a', '#8b9450', '#667a3c'], 0.0085, 0.3, tips=cattail, spread=0.13)), 'dune': (3, 6, 1, 2, 0.5, 1, lambda: blades(15, 0.5, 0.92, 60, ['#b3ab6e', '#9aa05c', '#c4b67c'], 0.0055, 0.42, spread=0.18)), 'flowers': (4, 6, 1, 2, 0.5, 1, lambda: blades(16, 0.5, 0.84, 34, ['#5a7a35', '#6b8a3e'], 0.008, 0.16, tips=bloomstalk, spread=0.16)), 'lavender': (5, 6, 1, 2, 0.5, 1, lambda: blades(17, 0.5, 0.9, 40, ['#7a8a62', '#6a7c54'], 0.004, 0.25, tips=spike(['#7a64b8', '#8f78c8', '#6852a4'], 18, 0.018), spread=0.13)), 'corn': (6, 6, 1, 2, 0.5, 1, lambda: corn(18)), 'wheat': (7, 6, 1, 2, 0.5, 1, lambda: blades(19, 0.5, 0.86, 44, ['#c4a45a', '#d2b56c', '#b39248'], 0.0042, 0.14, tips=ear, spread=0.12))}
def bake(nm):
    import baker, bpy
    c, r, w, h, pw, ph, f = CELLS[nm]; baker.reset(); s = f(); ob = to_blender(s.M, nm); ob.data.materials.append(baker.material()); baker.ortho(pw, ph, (w * 256, h * 256)); baker.ao_dist(0.22); o = {}
    for ch, sm in ((0, 24), (1, 24), (2, 40)): baker.channel(ch); o[ch] = baker.shoot(sm)
    np.savez_compressed(f'{B_}/{nm}.npz', a=o[0].astype('f2'), n=o[1].astype('f2'), m=o[2].astype('f2')); print(nm, len(s.M.f), flush=True)
def mips(im, cells, path, thr=0.5):
    """mip chain of the sheet: every level of every cell keeps the share of its area that the leaves cover, so crowns do not thin out with distance"""
    import struct; from cards import lin, srgb as sr
    a = im.astype('f4') / 255; L = [im]; cov = [(a[y:y + h, x:x + w, 3] > thr).mean() for y, x, h, w in cells]; c = np.dstack([lin(a[..., :3]), a[..., 3]]); f = 1
    while c.shape[0] > 1:
        w_ = np.maximum(c[..., 3:], 0.02); q = lambda t: t.reshape(t.shape[0] // 2, 2, t.shape[1] // 2, 2, -1).mean((1, 3)); w2 = q(w_); c = np.concatenate([q(c[..., :3] * w_) / w2, q(c[..., 3:])], -1); f *= 2; o = c.copy()
        for (y, x, h, w), cv in zip(cells, cov):
            if h // f < 2 or w // f < 2 or cv > 0.98: continue
            t = o[y // f:(y + h) // f, x // f:(x + w) // f, 3]; k = float(np.quantile(t, 1 - min(cv, 0.97))); t *= thr / max(k, 0.06)
        L.append((np.clip(np.dstack([sr(np.clip(o[..., :3], 0, 1)), np.clip(o[..., 3], 0, 1)]), 0, 1) * 255 + 0.5).astype('u1'))
    with open(path, 'wb') as g: g.write(struct.pack('<II', im.shape[1], im.shape[0])); [g.write(l.tobytes()) for l in L]
    print('mips', len(L))
def pack():
    A = np.zeros((2048, 2048, 4), 'f4'); N = np.zeros((2048, 2048, 4), 'f4'); uv = {}
    for nm, (c, r, w, h, pw, ph, _) in CELLS.items():
        z = np.load(f'{B_}/{nm}.npz'); a, n, m = (z[k].astype('f4') for k in 'anm'); al = np.clip(m[..., 2], 0, 1); solid = al > 0.02; k = np.maximum(al, 0.02)[..., None]; alb = a / k; ao = np.clip(m[..., 0] / k[..., 0], 0, 1); nr = n / k; alb = alb * (0.42 + 0.58 * ao[..., None])
        idx = ndi.distance_transform_edt(al < 0.6, return_distances=False, return_indices=True) if nm != 'dense' else None; T = np.clip(1.15 - 0.9 * (1 - ao), 0, 1)
        if idx is not None: alb = alb[tuple(idx)]; nr = nr[tuple(idx)]; ao = ao[tuple(idx)]; T = T[tuple(idx)]
        y, x = r * 256, c * 256; H, W = al.shape; A[y:y + H, x:x + W, :3] = to_srgb(np.clip(alb, 0, 1)); A[y:y + H, x:x + W, 3] = al if nm != 'dense' else 1; N[y:y + H, x:x + W, 0] = nr[..., 0]; N[y:y + H, x:x + W, 1] = nr[..., 2]; N[y:y + H, x:x + W, 2] = T; N[y:y + H, x:x + W, 3] = ao; uv[nm] = [c / 8, r / 8, (c + w) / 8, (r + h) / 8, pw, ph]
    import struct; from cards import lin, srgb as sr; im = (np.clip(A, 0, 1) * 255 + 0.5).astype('u1'); R_ = [(r * 256, c * 256, h * 256, w * 256) for (c, r, w, h, *_ ) in CELLS.values()]; mips(im, R_, B_ + '/leaf_a.mip')
    out = ROOT + '/game/art/tex/'; Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(B_ + '/leaf_a.png'); Image.fromarray((np.clip(N[..., :3], 0, 1) * 255 + 0.5).astype('u1'), 'RGB').save(out + 'leaf_b.png'); json.dump(uv, open(B_ + '/leaf.json', 'w'))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'pack': pack()
    else: [bake(n) for n in (sys.argv[1:] or CELLS)]
