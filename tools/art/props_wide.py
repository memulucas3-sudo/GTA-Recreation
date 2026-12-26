"""Models for the wide county: churchyard and orchard, desert and oil field, moor, fishing cove and airfield. Original designs."""
from propkit import *
from props_yard import rock
from math import radians
HS = Mat('#7f7a6e', 0.92, 0, 'stone'); HSL = Mat('#928c7f', 0.9, 0, 'stone'); HSD = Mat('#5f5b50', 0.94, 0, 'stone'); MOSS = Mat('#4d5530', 0.98, 0, 'fabric')
TWIG = Mat('#7d6746', 0.95, 0, 'grain'); BONE = Mat('#cfc6b0', 0.8, 0, 'concrete'); OCH = Mat('#b5522a', 0.75, 0, 'paintworn'); CRM = Mat('#c9c2ae', 0.5, 0, 'paintworn')
# ------------------------------------------------------------------ churchyard
def arc_(w, h, k=9): return [(-w, 0), (w, 0), (w, h - w)] + [(w * cos(a), h - w + w * sin(a)) for a in np.linspace(0, pi, k)[1:-1]] + [(-w, h - w)]
@reg
def gravea():
    """Headstone with a round top, sunk a little to one side"""
    M = Mesh(); M.prism(arc_(0.36, 1.02), 0.13, 'y', (0, -0.065, 0), HS, 0.012); M.prism([(x * 0.80, 0.09 + z * 0.84) for x, z in arc_(0.36, 1.02)], 0.014, 'y', (0, -0.076, 0), HSL); [M.box((-0.2 + 0.03 * k, -0.082, 0.62 - 0.11 * k), (0.2 - 0.03 * k, -0.07, 0.65 - 0.11 * k), 0, HSD) for k in range(3)]; M.xform(rotm('x', -4) @ rotm('y', 3)); M.box((-0.46, -0.14, -0.1), (0.46, 0.16, 0.10), 0.02, HSD)
    rng = np.random.default_rng(3); [M.box((x - w, -0.075, 0.02), (x + w, 0.075, 0.12 + h), 0, MOSS, rotm('x', -4)) for x, w, h in [(-0.27, 0.07, 0.1), (0.2, 0.1, 0.04)]] if False else None
    return Prop(M, 'fix', 300, 'stone', 90, col=[[0, 0.5, 0, 0.38, 0.52, 0.12]])
@reg
def graveb():
    """Cross with a ring, on two steps"""
    M = Mesh(); M.box((-0.46, -0.40, -0.1), (0.46, 0.40, 0.17), 0.02, HSD); M.box((-0.32, -0.27, 0.17), (0.32, 0.27, 0.36), 0.02, HS); loft(M, [lift(rr(0.27, 0.17, 0.02, 1), 0.36), lift(rr(0.19, 0.13, 0.02, 1), 1.72)], HS, smooth=False); M.box((-0.40, -0.065, 1.22), (0.40, 0.065, 1.42), 0.014, HS); a = np.linspace(0, 2 * pi, 17)[:-1]; M.tube([(0.27 * cos(t), 0, 1.32 + 0.27 * sin(t)) for t in a], 0.042, 5, HSL, closed=True, up=(0, 1, 0)); M.xform(rotm('y', -1.6)); return Prop(M, 'fix', 500, 'stone', 100, col=[[0, 0.9, 0, 0.28, 0.9, 0.16], [0, 0.17, 0, 0.44, 0.18, 0.38]])
@reg
def gravec():
    """Chest tomb with a heavy slab"""
    M = Mesh(); M.box((-0.62, -1.12, -0.1), (0.62, 1.12, 0.12), 0.02, HSD); [M.box((-0.46, y - 0.24, 0.12 + 0.31 * k), (0.46, y + 0.24, 0.43 + 0.31 * k), 0, HS, skip='zZ' + ('y' if y > -0.7 else '') + ('Y' if y < 0.7 else '')) for y in (-0.72, -0.24, 0.24, 0.72) for k in (0, 1)]; [M.box((s * 0.46 - 0.03, y - 0.05, 0.12), (s * 0.46 + 0.03, y + 0.05, 0.74), 0.006, HSL) for s in (-1, 1) for y in (-0.88, -0.3, 0.3, 0.88)]; [M.box((x - 0.05, s * 0.96 - 0.03, 0.12), (x + 0.05, s * 0.96 + 0.03, 0.74), 0.006, HSL) for s in (-1, 1) for x in (-0.38, 0.38)]; M.box((-0.58, -1.08, 0.74), (0.58, 1.08, 0.88), 0.03, HSL); return Prop(M, 'fix', 1200, 'stone', 110, col=[[0, 0.44, 0, 0.56, 0.45, 1.06]])
@reg
def beehive():
    M = Mesh(); C = [Mat('#c7c0a8', 0.75, 0, 'grain'), Mat('#8fa3a0', 0.75, 0, 'grain'), Mat('#c9b57e', 0.75, 0, 'grain')]; [M.box((sx * 0.2 - 0.03, sy * 0.2 - 0.03, 0), (sx * 0.2 + 0.03, sy * 0.2 + 0.03, 0.26), 0.004, grainv(GREYW)) for sx in (-1, 1) for sy in (-1, 1)]; M.box((-0.27, -0.36, 0.24), (0.27, 0.26, 0.28), 0.004, GREYW); z = 0.28
    for k, h in enumerate((0.26, 0.24, 0.16)): M.box((-0.24, -0.24, z), (0.24, 0.24, z + h - 0.012), 0.006, C[k]); M.box((-0.06, -0.262, z + h * 0.55), (0.06, -0.24, z + h * 0.55 + 0.03), 0.003, GREYW); z += h
    M.box((-0.26, -0.26, z), (0.26, 0.26, z + 0.07), 0.005, GALV); M.box((-0.09, -0.262, 0.29), (0.09, -0.238, 0.31), 0, BLACK); rock(M, 0.09, (1.2, 0.9, 0.6), 5, 8, (0.04, 0.02, z + 0.1)); return Prop(M, 'post', 34, 'wood', 70, col=[[0, 0.52, 0, 0.25, 0.52, 0.25]])
# ------------------------------------------------------------------ desert plants
def blade(M, base, az, L, e0, e1, w, mat, n=4, fold=0.35, prof=((0, 0.7), (0.3, 1.0), (0.7, 0.62), (1, 0.03)), two=True):
    """A stiff leaf with a crease, from base outwards; its steepness goes from e0 to e1 (degrees)"""
    p = np.asarray(base, float); d = np.array([cos(az), sin(az), 0]); s = np.array([-sin(az), cos(az), 0]); V = []
    for k in range(n + 1):
        t = k / n; e = radians(e0 + (e1 - e0) * t); u = d * cos(e) + np.array([0, 0, sin(e)]); q = np.cross(u, s) * -1; b = w / 2 * np.interp(t, *zip(*prof)); V += [p + s * b + q * b * fold, p, p - s * b + q * b * fold]; p = p + u * L / n
    F = [(3 * k + i, 3 * k + i + 1, 3 * k + i + 4, 3 * k + i + 3) for k in range(n) for i in (0, 1)]; F = [f[::-1] for f in F]; (sheet if two else (lambda M_, P, F_, m, sm: M_.add(P, F_, sm, m)))(M, V, F, mat, True)
def rib(r, n=11, d=0.13): return [(r_ * cos(t), r_ * sin(t)) for i in range(2 * n) for t in [pi * i / n] for r_ in [r * (1 + d * (1 if i % 2 == 0 else -1))]]
def column(M, path, r, mat, n=11):
    """A ribbed cactus stem with a round head"""
    P = [np.asarray(p, float) for p in path]; d = P[-1] - P[-2]; d = d / np.linalg.norm(d); R = [r] * len(P); e = P[-1]; P += [e + d * r * 0.5, e + d * r * 0.85, e + d * r * 0.98]; R += [r * 0.86, r * 0.5, r * 0.12]; S = np.array(rib(1.0, n)); b = M.n; M.tube(P, R, len(S), mat, True, False, (0, 1, 0), S); M.smooth[-len(S) * (len(P) - 1) - 2:-2] = [True] * (len(S) * (len(P) - 1))
@reg
def agave():
    M = Mesh(); g = np.random.default_rng(4); A = [Mat('#6c8478', 0.7, 0, 'rubber', var=0.12), Mat('#7d917c', 0.7, 0, 'rubber', var=0.12)]
    for k in range(30): t = k / 30; blade(M, (0, 0, 0.05 + 0.16 * t), k * 2.4 + g.normal(0, 0.1), 0.86 - 0.22 * t, 22 + 58 * t, 8 + 74 * t, 0.17 - 0.05 * t, A[k % 2], 4)
    return Prop(M, 'fix', 60, 'wood', 100, cyl=[0.36, 0.7])
@reg
def cactusa():
    """The tall one with raised arms"""
    M = Mesh(); c = Mat('#566a46', 0.86, 0, 'fabric'); column(M, [(0, 0, -0.1), (0, 0, 1.2), (0.03, 0, 2.6), (0.02, 0.02, 4.3)], 0.25, c, 11); column(M, [(0.10, 0, 1.75), (0.48, 0, 1.78), (0.68, 0, 1.98), (0.74, 0, 2.4), (0.74, 0, 3.35)], 0.165, c, 8); column(M, [(-0.08, 0.03, 2.3), (-0.42, 0.08, 2.34), (-0.60, 0.1, 2.54), (-0.65, 0.1, 2.9), (-0.65, 0.1, 3.55)], 0.15, c, 8); return Prop(M, 'fix', 900, 'wood', 240, cyl=[0.27, 4.4])
@reg
def cactusb():
    """Prickly pear"""
    M = Mesh(); c = Mat('#6a7d52', 0.82, 0, 'fabric', var=0.1); f = Mat('#8c2f45', 0.6, 0, 'rubber'); g = np.random.default_rng(8)
    def pad(p, az, el, s, lv):
        Q = Mesh(); Q.sphere(1.0, 10, (0, 0, 0.92), (0.72, 0.20, 1.0), c); R = rotm('z', az) @ rotm('x', el); M.merge(Q, R, p, s); top = np.asarray(p) + R @ np.array([0, 0, 1.8 * s])
        if lv < 3:
            for q in ((-34, 34) if lv < 2 else (g.choice([-38, 38]),)): pad(np.asarray(p) + R @ np.array([math.sin(radians(q)) * 0.62 * s, 0, (0.98 + 0.72 * cos(radians(q))) * s]), az + g.uniform(-70, 70), el * 0.4 + g.uniform(-26, 26), s * g.uniform(0.72, 0.9), lv + 1)
        else: [M.sphere(0.035, 5, top + R @ np.array([x, 0, -abs(x) * 0.4]), (1, 1, 1.4), f) for x in (-0.07, 0.03, 0.1)]
    for az, el in ((10, 8), (130, -30), (250, 26)): pad((0.12 * cos(radians(az)), 0.12 * sin(radians(az)), 0.0), az, el, 0.27, 1)
    return Prop(M, 'fix', 80, 'wood', 110, cyl=[0.42, 1.0])
@reg
def cactusc():
    """Barrel cacti between stones"""
    M = Mesh(); c = Mat('#6f7f4a', 0.85, 0, 'fabric')
    for x, y, r in ((0, 0, 0.24), (0.42, 0.12, 0.17), (0.12, -0.36, 0.13)):
        S = np.array(rib(1.0, 10, 0.10)); a = np.linspace(-0.9, 1.5, 7); loft(M, [np.column_stack([S * r * cos(t) + (x, y), np.full(len(S), r * 0.72 + r * 1.05 * sin(t))]) for t in a], c); M.sphere(r * 0.24, 6, (x, y, r * 1.72), (1, 1, 0.45), Mat('#c9a13c', 0.8, 0, 'fabric'))
    rock(M, 0.16, (1.2, 1, 0.7), 4, 9, (-0.36, 0.12, 0.04)); rock(M, 0.1, (1.2, 1, 0.7), 6, 8, (0.36, -0.3, 0.02)); return Prop(M, 'fix', 60, 'wood', 80, cyl=[0.26, 0.42])
@reg
def joshua():
    """A desert tree: shaggy boughs that end in bursts of dagger leaves"""
    M = Mesh(); g = np.random.default_rng(12); b = Mat('#6d5a43', 0.96, 0, 'grain', var=0.15); G = [Mat('#6d7a4a', 0.8, 0, 'fabric', var=0.2), Mat('#5c6b41', 0.8, 0, 'fabric', var=0.2)]; dead = Mat('#8a7450', 0.95, 0, 'fabric', var=0.2)
    def tuft(p, d):
        u = np.array([1., 0, 0]) if abs(d[0]) < 0.8 else np.array([0, 1., 0]); u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u)
        for k in range(34):
            t = k / 34; a = k * 2.4; e = radians(88 - 128 * t); o = (u * cos(a) + v * sin(a)) * cos(e) + d * sin(e); L = 0.46 + 0.14 * g.random(); s = np.cross(o, d); s /= max(np.linalg.norm(s), 1e-6); w = 0.038; q = p + o * 0.04 - d * 0.22 * t; sheet(M, [q - s * w, q + s * w, q + o * L], [(0, 1, 2)], G[k % 2] if t < 0.74 else dead, False)
    def bough(p, d, L, r, lv):
        q = p + d * L; m = (p + q) / 2 + np.array([g.normal(0, 0.05), g.normal(0, 0.05), 0.0]); M.tube([p, m, q], [r, r * 0.95, r * 0.88], 7, b, False)
        if lv == 0: return tuft(q, (d + (0, 0, 0.35)) / np.linalg.norm(d + (0, 0, 0.35)))
        a0 = g.uniform(0, 6.28)
        for k in range(2 if lv < 3 else 3): a = a0 + k * 6.28 / (2 if lv < 3 else 3) + g.normal(0, 0.25); e = d + np.array([cos(a), sin(a), 0]) * g.uniform(0.6, 0.95) + (0, 0, 0.25); bough(q, e / np.linalg.norm(e), L * g.uniform(0.62, 0.8), r * 0.82, lv - 1)
    bough(np.array([0., 0, -0.1]), np.array([0.05, 0.02, 1.0]), 1.3, 0.19, 3); return Prop(M, 'fix', 700, 'wood', 190, cyl=[0.2, 2.4])
@reg
def yucca():
    M = Mesh(); g = np.random.default_rng(5); G = [Mat('#7b8757', 0.8, 0, 'fabric', var=0.15), Mat('#697846', 0.8, 0, 'fabric', var=0.15)]
    for k in range(44): t = k / 44; blade(M, (0, 0, 0.04 + 0.10 * t), k * 2.4, 0.62 + 0.14 * g.random(), 14 + 70 * t, 4 + 76 * t, 0.034, G[k % 2], 2, 0.3, ((0, 1.0), (0.6, 0.7), (1, 0.05)))
    s = Mat('#8d8a55', 0.85, 0, 'fabric'); f = Mat('#cfc7a4', 0.85, 0, 'fabric'); rod(M, (0, 0, 0), (0.05, 0.02, 1.75), 0.016, s, 5); [M.sphere(0.036, 5, (0.05 * z / 1.75 + 0.085 * cos(k * 2.4) * (1.05 - (z - 1.0) / 1.0), 0.085 * sin(k * 2.4) * (1.05 - (z - 1.0) / 1.0), z), (1, 1, 1.5), f) for k, z in enumerate(np.linspace(1.0, 1.75, 22))]; return Prop(M, 'soft', 8, 'wood', 100)
@reg
def tumble():
    """Tumbleweed: light enough for the wind"""
    M = Mesh(); g = np.random.default_rng(2); r = 0.36
    for k in range(30):
        a = g.standard_normal(3); a /= np.linalg.norm(a); b = np.cross(a, g.standard_normal(3)); b /= np.linalg.norm(b); t0 = g.uniform(0, 6.28); L = g.uniform(1.4, 2.9); q = r * g.uniform(0.62, 1.0); P = np.array([(a * cos(t) + b * sin(t)) * q * (1 + 0.12 * sin(3 * t)) for t in np.linspace(t0, t0 + L, 5)]); n = np.cross(a, b); w = 0.007; V = np.vstack([P - n * w, P + n * w]); sheet(M, V, [(i, i + 1, 6 + i, 5 + i) for i in range(4)], TWIG, False); w2 = P / np.linalg.norm(P, axis=1, keepdims=True) * 0.006; sheet(M, np.vstack([P - w2, P + w2]), [(i, i + 1, 6 + i, 5 + i) for i in range(4)], TWIG, False)
    M.xform(t=(0, 0, r)); return Prop(M, 'loose', 1.2, 'wood', 85, ball=0.34, bounce=0.35)
@reg
def skull():
    """What is left of a cow"""
    M = Mesh(); S = [(0.0, 0.03, 0.05, 0.03), (0.10, 0.055, 0.075, 0.05), (0.24, 0.065, 0.09, 0.07), (0.36, 0.12, 0.12, 0.09), (0.46, 0.10, 0.12, 0.08), (0.50, 0.04, 0.10, 0.04)]; a = np.linspace(0, 2 * pi, 11)[:-1]; loft(M, [[(w * cos(t), y - 0.25, z + h * sin(t)) for t in a][::-1] for y, w, z, h in S], BONE); [M.sphere(0.034, 6, (s * 0.088, 0.1, 0.17), mat=BLACK) for s in (-1, 1)]; [M.tube([(s * 0.09, 0.2, 0.16), (s * 0.2, 0.21, 0.17), (s * 0.31, 0.2, 0.22), (s * 0.36, 0.17, 0.33)], [0.032, 0.028, 0.018, 0.004], 6, BONE) for s in (-1, 1)]
    [M.tube([(s * (0.10 + 0.02 * k), 0.75 + 0.14 * k, 0.0), (s * 0.24, 0.75 + 0.14 * k, 0.17 - 0.02 * k), (s * 0.06, 0.75 + 0.14 * k, 0.26 - 0.03 * k)], 0.012, 4, BONE) for s in (-1, 1) for k in range(4)]; return Prop(M, 'soft', 4, 'stone', 60)
@reg
def rockd():
    """Weathered red sandstone"""
    M = Mesh(); c = Mat('#8f5a3c', 0.95, 0, 'stone'); [rock(M, r, sc, s, n, at) for r, sc, s, n, at in ((1.25, (1.35, 1.0, 0.72), 21, 20, (0, 0, 0.42)), (0.75, (1.2, 1.0, 0.8), 24, 14, (1.45, -0.55, 0.22)), (0.42, (1, 1.2, 0.8), 27, 11, (-1.4, -0.75, 0.12)))]; M.mat = [c] * len(M.mat); return Prop(M, 'fix', 5000, 'stone', 280, col=[[0, 0.5, 0, 1.35, 0.7, 0.95], [1.45, 0.28, 0.55, 0.7, 0.45, 0.6]])
# ------------------------------------------------------------------ moor and forest
def _stone(seed, sc, h, lean):
    M = Mesh(); rock(M, 1.0, sc, seed, 20, (0, 0, h * 0.42), 0.26); M.mat = [HS] * len(M.mat); M.xform(rotm('y', lean)); return Prop(M, 'fix', 9000, 'stone', 420, col=[[0, h * 0.45, 0, sc[0] * 0.82, h * 0.5, sc[1] * 0.85]])
@reg
def stonea(): return _stone(31, (0.72, 0.42, 1.95), 3.4, 3)
@reg
def stoneb(): return _stone(35, (0.95, 0.46, 1.45), 2.5, -4)
@reg
def stonec(): return _stone(39, (0.60, 0.50, 1.70), 3.0, 6)
@reg
def logpile():
    M = Mesh(); g = np.random.default_rng(6); b = Mat('#5c4a38', 0.95, 0, 'grain', var=0.2); e = Mat('#b08d5c', 0.9, 0, 'grain', var=0.15); n = 6; k = 0
    for row in range(4):
        for i in range(n - row): r = 0.21 * g.uniform(0.9, 1.06); x = (i - (n - row - 1) / 2) * 0.44; z = 0.21 + row * 0.375; y0, y1 = -2.0 + g.normal(0, 0.06), 2.0 + g.normal(0, 0.06); M.tube([(x, y0, z), (x, y1, z)], r, 9, b, False); a = np.linspace(0, 2 * pi, 10)[:-1]; M.add([(x + r * cos(t), y0, z + r * sin(t)) for t in a], [tuple(range(9))], False, e); M.add([(x + r * cos(t), y1, z + r * sin(t)) for t in a], [tuple(range(9))[::-1]], False, e)
    [M.box((s * 1.42 - 0.05, y - 0.05, -0.2), (s * 1.42 + 0.05, y + 0.05, 1.15), 0.005, grainv(GREYW)) for s in (-1, 1) for y in (-1.3, 1.3)]; return Prop(M, 'fix', 3000, 'wood', 200, col=[[0, 0.45, 0, 1.36, 0.45, 2.0], [0, 1.1, 0, 0.7, 0.35, 2.0]])
@reg
def tent():
    M = Mesh(); c = TINT(0.9, 'fabric'); w, h, l = 1.1, 1.35, 1.35; f = lambda y, s: [(-w * s, y, 0), (-w * s * 0.62, y, h * s * 0.62), (0, y, h * s), (w * s * 0.62, y, h * s * 0.62), (w * s, y, 0)]; R = [f(-l, 1.0), f(0, 1.0), f(l, 0.96), f(l + 0.75, 0.12)]; sheet(M, [p for r in R for p in r], [(5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5)[::-1] for i in range(3) for j in range(4)], c, False); M.add(R[0], [(0, 1, 2, 3, 4)[::-1]] if False else [(0, 4, 3, 2, 1)][::-1], False, c); M.add([(0, -l - 0.012, h * 0.9), (-0.34, -l - 0.012, 0.03), (0.34, -l - 0.012, 0.03)], [(0, 1, 2)], False, Mat('#23262a', 0.95, 0, 'fabric')); [rod(M, (s * w * 1.0, y, 0.0), (s * w * 1.55, y * 1.05, 0.0), 0.006, WHITE, 3) for s in (-1, 1) for y in (-l, l)]; [rod(M, (s * w * 0.62, y, h * 0.62), (s * w * 1.55, y * 1.05, 0.0), 0.004, WHITE, 3) for s in (-1, 1) for y in (-l, l)]; return Prop(M, 'fix', 20, 'fabric', 110, col=[[0, 0.55, 0, 0.8, 0.6, 1.35]])
@reg
def campfire():
    M = Mesh(); [rock(M, 0.13, (1.1, 1, 0.8), k, 7, (0.46 * cos(k * 0.7), 0.46 * sin(k * 0.7), 0.04)) for k in range(9)]; b = Mat('#2b2320', 0.98, 0, 'grain'); [M.tube([(0.3 * cos(a), 0.3 * sin(a), 0.03), (0.03 * cos(a), 0.03 * sin(a), 0.32)], 0.04, 6, b) for a in np.arange(6) * 1.05]; M.cyl(0.36, 0.02, 12, mat=Mat('#3b3734', 1.0, 0, 'fabric')); return Prop(M, 'fix', 50, 'stone', 80)
@reg
def caravan():
    """A small touring caravan"""
    M = Mesh(); W, L_, z0, z1 = 1.02, 2.15, 0.42, 2.42; c = CRM; S = Mat('#7d4a36', 0.6, 0, 'paintworn'); g = Mat('#1c2226', 0.12, 0, 'smooth'); side = [(-L_, z0 + 0.35), (-L_ + 0.12, z0), (L_ - 0.35, z0), (L_, z0 + 0.45), (L_ - 0.1, z1 - 0.6), (L_ - 0.5, z1 - 0.1), (L_ - 0.95, z1), (-L_ + 0.8, z1), (-L_ + 0.28, z1 - 0.16), (-L_ + 0.02, z1 - 0.6)]
    P = np.array(side); k = len(P); V = [(x, y, z) for x in (-W, W) for y, z in P]; M.add(V, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]][::1], False, c); M.add(V, [(i, k + i, k + (i + 1) % k, (i + 1) % k)[::-1] for i in range(k)][::1], False, c)
    for s in (-1, 1):
        x = s * (W + 0.012); q = lambda y0, z0_, y1, z1_, m, d=0.0: M.quad(*[(x + s * d, *p) for p in (((y0, z0_), (y1, z0_), (y1, z1_), (y0, z1_)) if s > 0 else ((y1, z0_), (y0, z0_), (y0, z1_), (y1, z1_)))], m); q(-L_ + 0.05, 0.98, L_ - 0.05, 1.12, S); [(q(a, 1.32, b, 1.98, WHITE), q(a + 0.05, 1.37, b - 0.05, 1.93, g, 0.006)) for a, b in ((-1.75, -0.75), (0.75, 1.65))]
        if s > 0: q(-0.35, 0.5, 0.35, 2.2, WHITE, 0.004); q(-0.29, 0.56, 0.29, 2.14, c, 0.01); q(-0.2, 1.4, 0.2, 1.9, g, 0.016); M.box((W + 0.02, 0.2, 1.2), (W + 0.05, 0.26, 1.3), 0, STEEL)
        wheel(M, 0.31, 0.18, (s * (W - 0.12) - (0.18 if s > 0 else 0.0), -0.15, 0.31), 'x', None, 14)
    M.quad((-0.75, -L_ - 0.0, 1.35), (0.75, -L_ - 0.0, 1.35), (0.72, -L_ + 0.05, 1.86), (-0.72, -L_ + 0.05, 1.86), g); M.tube([(-0.5, -L_ + 0.15, 0.45), (0, -L_ - 0.95, 0.45)], 0.035, 5, IRON); M.tube([(0.5, -L_ + 0.15, 0.45), (0, -L_ - 0.95, 0.45)], 0.035, 5, IRON); M.cyl(0.03, 0.45, 6, (0, -L_ - 0.8, 0), mat=IRON); M.box((-0.25, 0.2, z1), (0.25, 0.7, z1 + 0.09), 0.02, WHITE); return Prop(M, 'fix', 900, 'metal', 240, col=[[0, 1.42, 0, 1.03, 1.0, 2.1]])
# ------------------------------------------------------------------ fishing cove
@reg
def lobster():
    """Creels in a stack with rope and floats"""
    M = Mesh(); g = np.random.default_rng(1); w = grainv(GREYW); net = Mat('#33545a', 0.95, 0, 'fabric')
    def pot(x, y, z, a):
        Q = Mesh(); Q.box((-0.36, -0.24, 0), (0.36, 0.24, 0.03), 0, GREYW); T = np.linspace(0, pi, 7); [Q.tube([(X, 0.23 * cos(t), 0.03 + 0.32 * sin(t)) for t in T], 0.013, 4, w, False) for X in (-0.34, 0, 0.34)]; [rod(Q, (-0.34, 0.235 * cos(t), 0.03 + 0.325 * sin(t)), (0.34, 0.235 * cos(t), 0.03 + 0.325 * sin(t)), 0.008, w, 4) for t in T[1:-1]]; sheet(Q, [(X, 0.222 * cos(t), 0.03 + 0.31 * sin(t)) for X in (-0.33, 0.33) for t in T], [(i, i + 1, i + 8, i + 7) for i in range(6)], net); M.merge(Q, rotm('z', a), (x, y, z))
    [pot(x, y, z, a) for x, y, z, a in ((-0.4, 0, 0, 4), (0.4, 0.02, 0, -5), (-0.38, 0.03, 0.35, -3), (0.42, 0, 0.35, 6), (0.02, 0.02, 0.70, 88))]; rope = Mat('#b08a3e', 0.95, 0, 'fabric'); [M.tube([(0.95 + (0.2 - 0.02 * k) * cos(a), -0.1 + (0.2 - 0.02 * k) * sin(a), 0.03 + 0.045 * k) for a in np.linspace(0, 2 * pi, 11)[:-1]], 0.024, 4, rope, closed=True) for k in range(4)]; [M.sphere(0.12, 8, (x, y, 0.12), mat=m) for x, y, m in ((0.98, 0.36, OCH), (-0.95, -0.2, OCH), (-1.0, 0.12, Mat('#d8c23a', 0.6, 0, 'plastic')))]; return Prop(M, 'post', 60, 'wood', 100, col=[[0, 0.5, 0, 0.8, 0.52, 0.3]])
@reg
def netheap():
    M = Mesh(); a, b = Mat('#2f5e54', 0.97, 0, 'fabric'), Mat('#3f5f86', 0.97, 0, 'fabric'); blob(M, 1.0, (0.95, 0.65, 0.42), (0, 0, 0.10), a, 16, 0.28, 2.6, 3); blob(M, 0.6, (0.9, 0.8, 0.5), (0.7, 0.32, 0.06), b, 12, 0.3, 3.0, 5); [M.sphere(0.075, 6, (0.92 * cos(t) * 0.8, 0.62 * sin(t) * 0.75, 0.33 + 0.1 * sin(5 * t)), mat=OCH) for t in np.linspace(0, 6, 13)]; return Prop(M, 'soft', 60, 'fabric', 90)
@reg
def trawler():
    """A small wooden fishing boat, lying in the water (waterline at 0)"""
    M = Mesh(); hull = Mat('#2f5a6b', 0.7, 0, 'planks'); top = Mat('#c9c3b2', 0.65, 0, 'planks'); red = Mat('#7c2f22', 0.8, 0, 'planks'); dk = Mat('#8d7c5e', 0.9, 0, 'planks'); wh = Mat('#cfcaba', 0.5, 0, 'paintworn'); gl = Mat('#1c2a30', 0.12, 0, 'smooth'); Y = np.linspace(-5.2, 4.4, 12)
    def sec(y): t = (y + 5.2) / 9.6; b = 1.72 * (1 - max(0, (0.32 - t) / 0.32) ** 2.2) * (1 - 0.18 * max(0, (t - 0.7) / 0.3) ** 2); sh = 0.95 + 0.85 * max(0, (0.5 - t) / 0.5) ** 1.8 + 0.18 * max(0, (t - 0.6) / 0.4); return max(b, 0.05), sh
    R = [[(-0.12, y, -0.75), (-b * 0.72, y, -0.35), (-b * 0.92, y, 0.12), (-b, y, sh - 0.22), (-b * 1.02, y, sh)] for y in Y for b, sh in [sec(y)]]
    for s in (1, -1):
        for j, m in ((0, red), (1, red), (2, hull), (3, top)): F = [(5 * i + j, 5 * i + 5 + j, 5 * i + 6 + j, 5 * i + 1 + j) for i in range(len(Y) - 1)]; M.add([(p[0] * s, p[1], p[2]) for r in R for p in r], F if s > 0 else [f[::-1] for f in F], True, m)
        Q = [(s * (sec(y)[0] - 0.09), y, sec(y)[1]) for y in Y]; O = [(s * sec(y)[0] * 1.03, y, sec(y)[1] + 0.02) for y in Y]; F = [(i, i + 1, 12 + i + 1, 12 + i) for i in range(11)]; M.add(Q + O, [f[::-1] for f in F] if s > 0 else F, True, OAK); D = [(s * (sec(y)[0] - 0.09), y, 0.62) for y in Y]; F = [(i, i + 1, 12 + i + 1, 12 + i) for i in range(11)]; M.add(D + Q, F if s < 0 else [f[::-1] for f in F], True, top)
    b, sh = sec(4.4); M.add([(-0.12, 4.4, -0.75), (0.12, 4.4, -0.75), (b * 0.72, 4.4, -0.35), (b * 0.92, 4.4, 0.12), (b, 4.4, sh), (-b, 4.4, sh), (-b * 0.92, 4.4, 0.12), (-b * 0.72, 4.4, -0.35)], [tuple(range(8))[::-1]], False, hull); M.add([(s * (sec(y)[0] - 0.08), y, 0.62) for y in Y for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(11)], False, dk)
    rbox(M, 1.75, 2.1, 0.62, 2.72, 0.10, 0.03, wh, (0, -1.7)); rbox(M, 2.0, 2.4, 2.72, 2.84, 0.12, 0.03, Mat('#7c2f22', 0.6, 0, 'paintworn'), (0, -1.7)); [M.box((x - 0.22, -2.78, 1.72), (x + 0.22, -2.74, 2.42), 0, gl) for x in (-0.52, 0, 0.52)]; [M.box((s * 0.885 - 0.01, y - 0.36, 1.72), (s * 0.885 + 0.01, y + 0.36, 2.40), 0, gl) for s in (-1, 1) for y in (-2.2, -1.25)]; M.box((-0.32, -0.66, 0.66), (0.32, -0.62, 2.45), 0, OAK)
    M.lathe([(0.07, 0.6), (0.05, 5.6), (0.0, 5.65)], 8, 'z', (0, 0.35, 0), grainv(PINE)); rod(M, (0, 0.4, 1.6), (0, 3.7, 3.9), 0.045, grainv(PINE), 6); [rod(M, (0, 0.35, 5.4), p, 0.008, IRON, 3) for p in ((0, -5.0, 1.9), (0, 3.7, 3.9), (1.5, 0.5, 1.1), (-1.5, 0.5, 1.1))]; M.cyl(0.22, 1.1, 12, (-0.55, 1.6, 0.98), 'x', mat=IRON); [M.box((x - 0.05, 1.35, 0.62), (x + 0.05, 1.85, 1.15), 0, OCH) for x in (-0.6, 0.6)]; blob(M, 0.62, (1.0, 0.8, 0.5), (0.2, 3.1, 0.7), Mat('#2f5e54', 0.97, 0, 'fabric'), 12, 0.25, 2.6, 3); [M.sphere(0.13, 7, (0.75 * cos(t), 3.1 + 0.55 * sin(t), 0.98), mat=OCH) for t in (0.3, 1.5, 3.4)]; M.box((-0.95, 2.1, 0.62), (-0.35, 2.7, 0.98), 0.01, Mat('#4a7aa0', 0.6, 0, 'plastic'))
    for y in (-2.4, 0.4, 2.8): b, sh = sec(y); [M.lathe([(0.14, -0.09), (0.30, -0.11), (0.33, 0.0), (0.30, 0.11), (0.14, 0.09)], 12, 'x', (s * (b + 0.12), y, sh - 0.42), RUB, caps=False) for s in (-1, 1)]
    return Prop(M, 'fix', 9000, 'wood', 380, col=[[0, 0.1, 0.4, 1.62, 0.52, 4.6], [0, 1.72, 1.7, 0.92, 1.12, 1.1]] + [[s * 1.58, 0.85, -0.4, 0.14, 0.32, 3.6] for s in (-1, 1)])
# ------------------------------------------------------------------ airfield, oil, turbines (the moving parts are models of their own, turned by the game)
@reg
def windsock():
    M = Mesh(); M.lathe([(0.10, 0), (0.05, 5.8), (0, 5.84)], 8, mat=WHITE, smooth=True); a = np.linspace(0, 2 * pi, 11)[:-1]; o, w = Mat('#cf5a24', 0.9, 0, 'fabric'), Mat('#d6d0c2', 0.9, 0, 'fabric'); f = lambda t: [(0.12 + 2.3 * t, (0.30 - 0.16 * t) * cos(q), 5.6 - 0.35 * t * t + (0.30 - 0.16 * t) * sin(q)) for q in a]; [sheet(M, f(k / 5) + f((k + 1) / 5), [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)], o if k % 2 == 0 else w) for k in range(5)]; M.box((-0.5, -0.5, -0.1), (0.5, 0.5, 0.12), 0.02, CONC); return Prop(M, 'fix', 200, 'metal', 260, cyl=[0.1, 5.6])
@reg
def plane():
    """A small high-winged aeroplane, tied down"""
    M = Mesh(); w = Mat('#c9cac4', 0.42, 0, 'paintworn'); r = Mat('#8a2f28', 0.42, 0, 'paintworn'); g = Mat('#1b262c', 0.12, 0, 'smooth'); S = [(-3.05, 0.17, 1.22, 0.20), (-2.85, 0.42, 1.20, 0.40), (-1.75, 0.50, 1.24, 0.46), (-1.05, 0.54, 1.38, 0.62), (0.35, 0.52, 1.40, 0.64), (1.6, 0.30, 1.36, 0.40), (3.4, 0.11, 1.42, 0.20), (4.1, 0.05, 1.46, 0.14)]; a = (np.arange(14) + 0.5) * 2 * pi / 14
    sup = lambda t, p=0.72: np.sign(t) * abs(t) ** p; loft(M, [[(X * sup(cos(t)), y, z + h * sup(sin(t))) for t in a][::-1] for y, X, z, h in S], w); [M.quad(*[(s * (0.555 if y < 0.4 else 0.50), y, z) for y, z in (((-0.95, 1.42), (0.35, 1.42), (0.25, 1.90), (-0.72, 1.90)) if s > 0 else ((0.35, 1.42), (-0.95, 1.42), (-0.72, 1.90), (0.25, 1.90)))], g) for s in (-1, 1)]; M.quad((-0.46, -1.22, 1.62), (0.46, -1.22, 1.62), (0.42, -0.72, 2.02), (-0.42, -0.72, 2.02), g)
    pr = [(-0.78, 0.0), (-0.72, 0.09), (-0.35, 0.14), (0.3, 0.09), (0.86, 0.0), (0.3, -0.03), (-0.5, -0.04)]; loft(M, [[(x, y * k + 0.0 - 0.35, 2.10 + z + abs(x) * 0.025) for y, z in pr] for x, k in ((-5.3, 0.82), (-5.2, 0.9), (-2.6, 1.0), (0, 1.0), (2.6, 1.0), (5.2, 0.9), (5.3, 0.82))], w); [M.box((s * 5.32 - 0.12, -0.95, 2.18), (s * 5.32 + 0.04, 0.35, 2.32), 0.02, r) for s in (-1, 1)]; loft(M, [[(x, y * 0.5 + 3.75, 1.52 + z * 0.4) for y, z in pr] for x in (-1.65, 0, 1.65)], w); M.prism([(3.0, 1.6), (4.25, 1.6), (4.45, 2.85), (3.95, 2.85)], 0.07, 'x', (-0.035, 0, 0), r); [rod(M, (s * 0.5, -0.45, 1.02), (s * 2.5, -0.45, 2.13), 0.035, w, 6) for s in (-1, 1)]
    [rod(M, (s * 0.4, 0.05, 0.95), (s * 1.12, 0.05, 0.27), 0.035, w, 6) or wheel(M, 0.22, 0.14, (s * 1.16 - 0.07, 0.05, 0.22), 'x', None, 12) for s in (-1, 1)]; rod(M, (0, -2.45, 0.9), (0, -2.55, 0.25), 0.035, STEEL, 6); wheel(M, 0.18, 0.12, (-0.06, -2.55, 0.18), 'x', None, 12); M.lathe([(0.0, 0.0), (0.13, 0.05), (0.15, 0.22)], 12, 'y', (0, -3.3, 1.22), r, caps=False); [M.box((-0.075, -3.21, 1.22), (0.075, -3.18, 2.12), 0.004, BLACK, rotm('y', q + 25), None) if False else M.quad(*[(0, -3.2, 1.22) + rotm('y', q + 25) @ np.array(v) for v in ((-0.07, 0, 0.05), (0.07, -0.02, 0.05), (0.05, -0.01, 0.92), (-0.05, 0, 0.92))], BLACK) for q in (0, 180)]; [M.box((s * 0.54 - 0.004, -2.6, 1.18), (s * 0.54 + 0.004, 1.2, 1.30), 0, r) for s in ()]
    return Prop(M, 'fix', 800, 'metal', 340, col=[[0, 1.25, 0.6, 0.55, 0.75, 2.4], [0, 1.4, -2.4, 0.25, 0.3, 1.8]])
@reg
def pumpbase():
    """Pump jack without its beam: skid, samson post, gearbox, motor and the well head"""
    M = Mesh(); y = Mat('#8a3f28', 0.75, 0, 'paintworn'); s_ = IRON; [M.box((x - 0.1, -3.4, 0), (x + 0.1, 3.0, 0.22), 0.01, s_) for x in (-0.75, 0.75)]; [M.box((-0.85, yy - 0.08, 0.02), (0.85, yy + 0.08, 0.2), 0, s_) for yy in (-3.2, -1.6, 0, 1.4, 2.8)]
    [rod(M, (sx * 0.72, sy, 0.2), (sx * 0.2, 0, 3.55), 0.075, y, 6) for sx in (-1, 1) for sy in (-1.15, 1.0)]; [rod(M, (sx * 0.62, -0.92 + 0.0, 0.8), (sx * 0.62, 0.8, 0.8), 0.035, y, 5) for sx in (-1, 1)]; M.box((-0.32, -0.2, 3.48), (0.32, 0.2, 3.64), 0.02, y); M.box((-0.42, 1.55, 0.22), (0.42, 2.35, 1.75), 0.05, Mat('#4b5a58', 0.7, 0, 'paintworn')); M.box((-0.3, 2.5, 0.22), (0.3, 2.95, 0.8), 0.05, Mat('#3a4b57', 0.7, 0, 'paintworn')); M.cyl(0.42, 0.1, 16, (0.45, 2.7, 0.9), 'x', mat=s_)
    M.cyl(0.16, 0.75, 10, (0, -3.02, 0), mat=GALV); M.cyl(0.28, 0.08, 12, (0, -3.02, 0.5), mat=OCH); rod(M, (0, -3.02, 0.55), (0.9, -3.02, 0.55), 0.05, GALV, 6); M.cyl(0.05, 0.4, 8, (0, -3.02, 0.75), mat=STEEL); M.box((-1.3, -3.9, -0.1), (1.3, 3.5, 0.03), 0, CONC); [rod(M, (sx * 1.35, -4.0, 0), (sx * 1.35, -4.0, 1.1), 0.03, HZ_, 5) for sx in ()]; return Prop(M, 'fix', 5000, 'metal', 320, col=[[0, 0.9, -1.95, 0.5, 0.9, 0.7], [0, 0.6, 3.02, 0.3, 0.6, 0.3], [0, 0.12, 0.2, 0.85, 0.12, 3.2], [0, 1.9, 0, 0.35, 1.8, 0.45]])
@reg
def pumpbeam():
    """Walking beam with its head; pivot at the origin, the well side towards -y"""
    M = Mesh(); y = Mat('#8a3f28', 0.75, 0, 'paintworn'); M.box((-0.13, -2.75, -0.16), (0.13, 2.35, 0.2), 0.015, y); a = np.linspace(-32, 32, 9); P = [(-3.02 * cos(radians(t)), 3.02 * sin(radians(t))) for t in a]; Q = [(-2.62, 0.55), (-2.45, 0.1), (-2.5, -0.35)]; M.prism((P + Q)[::-1], 0.30, 'x', (-0.15, 0, 0), y); M.box((-0.55, 2.15, -0.16), (0.55, 2.35, 0.0), 0.02, y); M.box((-0.24, -0.16, -0.24), (0.24, 0.16, -0.14), 0.02, IRON); return Prop(M, 'fix', 100, 'metal', 320)
@reg
def pumpcrank():
    """Cranks with their weights, turning about the x axis"""
    M = Mesh(); y = Mat('#8a3f28', 0.75, 0, 'paintworn'); M.cyl(0.08, 1.24, 8, (-0.62, 0, 0), 'x', mat=STEEL)
    for s in (-1, 1): x0, x1 = sorted((s * 0.5, s * 0.62)); M.prism([(-0.16, -0.9), (0.16, -0.9), (0.12, 0.28), (-0.12, 0.28)], x1 - x0, 'x', (x0, 0, 0), y); M.prism([(-0.42, -1.25), (0.42, -1.25), (0.52, -0.75), (0.2, -0.45), (-0.2, -0.45), (-0.52, -0.75)], 0.2, 'x', (s * 0.62 - (0.2 if s < 0 else 0.0), 0, 0), IRON); M.cyl(0.05, 0.24, 8, (s * 0.5 - (0.24 if s < 0 else 0), 0, -0.55), 'x', mat=STEEL)
    return Prop(M, 'fix', 100, 'metal', 320)
@reg
def rotor():
    """Three blades of a wind turbine; turns about the y axis, looks towards -y"""
    M = Mesh(); w = Mat('#c6c8c4', 0.5, 0, 'smooth'); M.lathe([(0.0, -1.7), (0.7, -1.45), (1.25, -0.7), (1.35, 0.5)], 14, 'y', (0, 0, 0), w, caps=False)
    for k in range(3):
        B = Mesh(); L = [(1.0, 0.75, 0.75, 0), (3.2, 1.3, 0.55, 22), (6.5, 2.2, 0.36, 14), (16, 1.5, 0.22, 5), (25, 0.85, 0.12, 1), (29.6, 0.35, 0.05, 0), (30.2, 0.06, 0.02, 0)]; pr = np.array([(-0.32, 0), (-0.2, 0.5), (0.2, 0.42), (0.68, 0.0), (0.2, -0.35), (-0.2, -0.5)]); R_ = []
        for z, c, t, a in L: q = np.stack([pr[:, 0] * c, pr[:, 1] * t], -1); an = radians(a); R_.append(np.column_stack([q[:, 0] * cos(an) - q[:, 1] * sin(an), q[:, 0] * sin(an) + q[:, 1] * cos(an), np.full(6, z)])[::-1])
        loft(B, R_, w); M.merge(B, rotm('y', 120 * k), (0, 0, 0))
    return Prop(M, 'fix', 100, 'metal', 3000)
@reg
def fan():
    """The wheel of a small wind pump; turns about the y axis"""
    M = Mesh(); M.cyl(0.12, 0.3, 8, (0, -0.15, 0), 'y', mat=IRON); [(M.quad(*[rotm('y', 20 * k) @ np.array(v) for v in ((-0.07, -0.02, 0.4), (0.07, 0.04, 0.4), (0.2, 0.09, 1.5), (-0.2, -0.05, 1.5))], GALV), M.quad(*[rotm('y', 20 * k) @ np.array(v) for v in ((-0.2, -0.05, 1.5), (0.2, 0.09, 1.5), (0.07, 0.04, 0.4), (-0.07, -0.02, 0.4))], GALV)) for k in range(18)]; a = np.linspace(0, 2 * pi, 19)[:-1]; [M.tube([(r * cos(t), 0.02, r * sin(t)) for t in a], 0.012, 4, IRON, closed=True, up=(0, 1, 0)) for r in (0.75, 1.42)]; return Prop(M, 'fix', 60, 'metal', 400)
HZ_ = OCH
if __name__ == '__main__': run([n for n in REG if REG[n].__module__ == '__main__'] if len(sys.argv) < 2 else sys.argv[1:])
