"""Aldermoor Minster: a gothic cathedral with two west towers, a spire over the crossing and a nave to walk into. An original building."""
from oldtown import *
ASHM = (WI['ashlar'], srgb('#98917f')); ASHD = (WI['ashlar'], srgb('#857e6d')); MS = Mat('#8a8372', 0.86, 0, 'stone', flag=6); MSL = Mat('#989180', 0.84, 0, 'stone', flag=6); MSD = Mat('#716b5c', 0.9, 0, 'stone', flag=6); LD = Mat('#5a6468', 0.55, 0, 'galv')
GLS = [Mat(h, 0.25, 0, 'smooth', 1, 0, 5) for h in ('#2b3f8f', '#8f2323', '#b98a2a', '#2f7a4a', '#5a2f7d', '#2c6f8c', '#a8552a')]; GLD = Mat('#2a2926', 0.6)
for g_ in GLS: g_.col = np.asarray(g_.col) * 0.42      # dark by day, lit from inside after dusk
HX, AX = 7.2, 14.2; ZA, ZC, ZR = 9.6, 20.5, 29.4; YW, YT, YX, YC, YE = -54.0, -45.4, 7.2, 43.2, 51.0      # half widths; heights of aisle, clerestory and ridge; west front, back of the towers, crossing, end of the choir, end of the apse
BAYN = [YT + (-YX - YT) * i / 7 for i in range(8)]; BAYC = [YX + (YC - YX) * i / 6 for i in range(7)]
APSE = [(HX * math.cos(math.radians(a)), YC + HX * math.sin(math.radians(a)) * 1.08) for a in np.linspace(180, 0, 6)]
def pinn(M, x, y, z, w=0.62, h=3.4, mat=MSL):
    """A slender pinnacle: square shaft, little gables, a tall pyramid with a knob"""
    M.box((x - w / 2, y - w / 2, z), (x + w / 2, y + w / 2, z + h * 0.36), 0, mat, skip='z'); b = w * 0.66; z1 = z + h * 0.36; V = [(x - b, y - b, z1), (x + b, y - b, z1), (x + b, y + b, z1), (x - b, y + b, z1), (x, y, z + h)]; M.add(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], False, mat); M.sphere(w * 0.2, 4, (x, y, z + h + 0.02), mat=mat)
def taper(M, x0, x1, y0, y1, z0, z1, k, mat):
    """Block whose top is drawn in on the side given by k = (dx0, dx1, dy0, dy1)"""
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + k[0], y0 + k[2], z1), (x1 - k[1], y0 + k[2], z1), (x1 - k[1], y1 - k[3], z1), (x0 + k[0], y1 - k[3], z1)]; M.add(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], False, mat)
def buttress(M, y, s, fly=True):
    """Stepped pier against the aisle wall at depth y, on side s, with a half arch that carries the high vault"""
    X = lambda a, b: (min(s * a, s * b), max(s * a, s * b)); w = 0.55
    for a, b, z0, z1, d in ((AX - 0.1, AX + 2.0, -1.2, 5.4, 0.55), (AX - 0.1, AX + 1.45, 5.4, 9.4, 0.5)):
        x0, x1 = X(a, b); M.box((x0, y - w, z0), (x1, y + w, z1 - d), 0, mat=MS, skip='zZ'); taper(M, x0, x1, y - w, y + w, z1 - d, z1, (d if s < 0 else 0, d if s > 0 else 0, 0, 0), MSL)
    x0, x1 = X(AX - 0.35, AX + 0.8); M.box((x0, y - 0.45, 9.2), (x1, y + 0.45, 11.6), 0, MS, skip='z'); pinn(M, s * (AX + 0.22), y, 11.6, 0.8, 3.9)
    if not fly: return
    t = np.linspace(0, 1, 7); xo = AX - 0.2 + (HX + 0.05 - AX + 0.2) * t; up = 11.2 + (18.2 - 11.2) * t; lo = 10.1 + (17.0 - 10.1) * np.sin(t * math.pi / 2) ** 0.9; lo = np.minimum(lo, up - 0.5)
    for i in range(6):
        a, b = [(s * xo[i], up[i]), (s * xo[i], lo[i])], [(s * xo[i + 1], up[i + 1]), (s * xo[i + 1], lo[i + 1])]
        for q, sg_ in ((-0.26, 1), (0.26, -1)): V = [(a[1][0], y + q, a[1][1]), (b[1][0], y + q, b[1][1]), (b[0][0], y + q, b[0][1]), (a[0][0], y + q, a[0][1])]; V = V if (sg_ * -s) > 0 else V[::-1]; M.quad(*V, MS)
        V = [(a[0][0], y - 0.32, a[0][1]), (b[0][0], y - 0.32, b[0][1]), (b[0][0], y + 0.32, b[0][1]), (a[0][0], y + 0.32, a[0][1])]; M.quad(*(V if s < 0 else V[::-1]), MSL); V = [(a[1][0], y - 0.26, a[1][1]), (b[1][0], y - 0.26, b[1][1]), (b[1][0], y + 0.26, b[1][1]), (a[1][0], y + 0.26, a[1][1])]; M.quad(*(V[::-1] if s < 0 else V), MS)
def parapet(M, a, b, z, h=0.85, t=0.28, mat=MSL):
    """Parapet with small battlements between two corners (axis aligned)"""
    a, b = np.array(a, float), np.array(b, float); lo, hi = np.minimum(a, b) - t / 2, np.maximum(a, b) + t / 2; M.box((lo[0], lo[1], z), (hi[0], hi[1], z + h), 0, mat, skip='z'); L_ = np.abs(b - a).max(); k = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; n = max(1, int(L_ / 1.5))
    for i in range(n): u0 = lo[k] + (L_ + t) * (i + 0.2) / n; u1 = lo[k] + (L_ + t) * (i + 0.72) / n; p, q = [lo[0], lo[1], z + h], [hi[0], hi[1], z + h + 0.42]; p[k], q[k] = u0, u1; M.box(p, q, 0, mat, skip='z')
def string(M, a, b, z, out, h=0.28, mat=MSL):
    """A moulding along a wall: a, b in plan, out = how far it stands out on the left-hand side of a -> b"""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * out; A_, B_ = a + n, b + n; M.quad((*a, z), (*b, z), (*B_, z + h * 0.45), (*A_, z + h * 0.45), mat); M.quad((*A_, z + h * 0.45), (*B_, z + h * 0.45), (*B_, z + h * 0.75), (*A_, z + h * 0.75), mat); M.quad((*A_, z + h * 0.75), (*B_, z + h * 0.75), (*b, z + h), (*a, z + h), mat)
def rose(M, c, r, up, right, out, rings=(0.30, 0.66, 1.0), n=12, depth=0.35, glow=True):
    """A round window: spokes, petals and coloured glass"""
    c, up, right, out = [np.asarray(v, float) for v in (c, up, right, out)]; at = lambda q, a, d=0.0: c + (right * math.sin(a) + up * math.cos(a)) * q + out * d; rg = np.random.default_rng(int(r * 100)); m = n * 2
    for k in range(m):
        a, b = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m; q0 = 0.0
        for j, q in enumerate(rings):
            g = GLS[int(rg.integers(len(GLS)))] if glow else GLD; V = [at(r * q0 * 1.0, a), at(r * q, a), at(r * q, b), at(r * q0, b)]; V = V if q0 else V[1:3] + [c]; M.add(V, [tuple(range(len(V)))[::-1]], False, g); q0 = q
        for ra, rb, d0, d1 in ((r * 0.97, r * 1.16, 0.12, 0.42),): M.quad(at(ra, a, d0), at(rb, a, d1), at(rb, b, d1), at(ra, b, d0), MSL) if False else M.quad(at(ra, b, d0), at(rb, b, d1), at(rb, a, d1), at(ra, a, d0), MSL); M.quad(at(rb, b, d1), at(rb, b, -0.1), at(rb, a, -0.1), at(rb, a, d1), MSL)
        for q in rings[:-1]: M.quad(at(r * q - 0.09, b, 0.14), at(r * q + 0.09, b, 0.14), at(r * q + 0.09, a, 0.14), at(r * q - 0.09, a, 0.14), MSL)
    for k in range(n): a = 2 * math.pi * k / n; w = 0.10; t = right * math.cos(a) - up * math.sin(a); p, q = at(0.25, a, 0.16), at(r, a, 0.16); M.quad(p + t * w, q + t * w, q - t * w, p - t * w, MSL)
    [M.quad(at(0.0, a, 0.2), at(r * 0.13, a, 0.2), at(r * 0.13, a - 0.785, 0.2), at(0.0, a, 0.2) + right * 1e-4, MSL) for a in np.arange(8) * math.pi / 4]
def portal(S, x, y, a, sp, h, n=4, step=0.34, gable=True, door=None, face=-1, along='x'):
    """Receding orders round a pointed door on the wall at depth y (face -1: looks to -y); along = axis the wall runs on"""
    M = S.M; f = (lambda u, d, z: (x + u, y + face * d, z)) if along == 'x' else (lambda u, d, z: (y + face * d, x + u, z)); flip = (face < 0) == (along == 'x')
    q = lambda *V: M.quad(*(V if flip else V[::-1]), MSL)
    for k in range(n):
        ai, ao, di, do = a + step * k, a + step * (k + 1), 0.10 + 0.26 * k, 0.10 + 0.26 * (k + 1); Ci, Co = pointed(ai, h + step * k * 0.9) + (0, sp), pointed(ao, h + step * (k + 1) * 0.9) + (0, sp)
        Ci = np.vstack([[(-ai, -0.3)], Ci, [(ai, -0.3)]]); Co = np.vstack([[(-ao, -0.3)], Co, [(ao, -0.3)]])
        for i in range(len(Ci) - 1): q(f(Ci[i][0], di, Ci[i][1]), f(Ci[i + 1][0], di, Ci[i + 1][1]), f(Co[i + 1][0], di, Co[i + 1][1]), f(Co[i][0], di, Co[i][1])); q(f(Co[i][0], di, Co[i][1]), f(Co[i + 1][0], di, Co[i + 1][1]), f(Co[i + 1][0], do, Co[i + 1][1]), f(Co[i][0], do, Co[i][1]))
        for s in (-1, 1): p = f(s * (ai + step * 0.55), di + 0.10, 0); M.lathe([(0.15, -0.2), (0.15, 0.25), (0.10, 0.36), (0.10, sp - 0.28), (0.17, sp - 0.05), (0.19, sp + 0.08)], 7, 'z', (p[0], p[1], 0), MSL, caps=False)
    ao = a + step * n; do = 0.10 + 0.26 * n; top = sp + h + step * n * 0.9
    if gable:
        G = [(-ao - 0.35, sp + 0.3), (-ao - 0.35, sp + 0.9), (0, top + 2.3), (ao + 0.35, sp + 0.9), (ao + 0.35, sp + 0.3)]; C = pointed(ao, h + step * n * 0.9)[::-1] + (0, sp); V = np.array(G + [(ao, sp)] + [tuple(t) for t in C[1:-1]] + [(-ao, sp)]); I = ec.triangulate_float64(V, np.array([len(V)], np.uint32)).reshape(-1, 3)
        for t in I: p = [f(V[i][0], do, V[i][1]) for i in t]; e = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); w = np.subtract(f(0, 1, 0), f(0, 0, 0)); p = p if e @ w > 0 else p[::-1]; M.add(p, [(0, 1, 2)], False, MS)
        for s in (-1, 1): p, q_ = np.array(f(s * (ao + 0.45), do / 2, sp + 0.85)), np.array(f(0, do / 2, top + 2.45)); beam(M, p, q_, do + 0.25, MSL, 0.22); [M.sphere(0.16, 4, p + (q_ - p) * t + (0, 0, 0.18), mat=MSL) for t in (0.2, 0.4, 0.6, 0.8)]; c = f(s * (ao + 0.45), do / 2, 0); M.box((c[0] - 0.28, c[1] - 0.28, -0.3), (c[0] + 0.28, c[1] + 0.28, sp + 0.9), 0, MS, skip='zZ'); pinn(M, c[0], c[1], sp + 0.9, 0.56, 2.8)
        p = f(0, do / 2, top + 2.4); pinn(M, p[0], p[1], p[2], 0.34, 1.5)
    if door:                                                 # closed oak doors with iron straps
        C = np.vstack([[(-a, 0)], pointed(a, h) + (0, sp), [(a, 0)]]); V = [f(u, 0.05, z) for u, z in C]; e = np.cross(np.subtract(V[len(V) // 2], V[0]), np.subtract(V[-1], V[0])); w = np.subtract(f(0, 1, 0), f(0, 0, 0)); M.add(V if e @ w > 0 else V[::-1], [tuple(range(len(V)))], False, OAKD); lo, hi = f(-0.02, 0.06, 0), f(0.02, 0.09, sp + h * 0.8); M.box(lo, hi, 0, IRN)
        for z in (0.6, 1.6, 2.6): lo, hi = f(-a + 0.05, 0.05, z), f(a - 0.05, 0.10, z + 0.1); M.box(lo, hi, 0, IRN)
def gable(M, x0, x1, y0, y1, z, rise, axis, mat=LD, over=0.0):
    """Two roof slopes over a rectangle; axis = direction of the ridge"""
    if axis == 'y': m = (x0 + x1) / 2; M.quad((x0 - over, y1, z - over), (x0 - over, y0, z - over), (m, y0, z + rise), (m, y1, z + rise), mat); M.quad((x1 + over, y0, z - over), (x1 + over, y1, z - over), (m, y1, z + rise), (m, y0, z + rise), mat); M.box((m - 0.12, y0, z + rise - 0.06), (m + 0.12, y1, z + rise + 0.14), 0, mat, skip='z')
    else: m = (y0 + y1) / 2; M.quad((x0, y0 - over, z - over), (x1, y0 - over, z - over), (x1, m, z + rise), (x0, m, z + rise), mat); M.quad((x1, y1 + over, z - over), (x0, y1 + over, z - over), (x0, m, z + rise), (x1, m, z + rise), mat); M.box((x0, m - 0.12, z + rise - 0.06), (x1, m + 0.12, z + rise + 0.14), 0, mat, skip='z')
def tower(S, cx, cy, h2, stages, n, z0, corner=1.3, crown=True):
    """Square tower: stages = [(z0, z1, tile, bays)]"""
    M = S.M; P = [(cx - h2, cy - h2), (cx - h2, cy + h2), (cx + h2, cy + h2), (cx + h2, cy - h2)]      # goes round so that every side faces outwards
    for za, zb, tile, k in stages:
        for a, b in zip(P, P[1:] + P[:1]): wall_ = bays(S, b, a, za, zb, k, ASHM, tile, 36.4 if tile == LANC else 36.34, 1, S.y, False)
        for a, b in zip(P, P[1:] + P[:1]): string(M, b, a, zb - 0.3, 0.24)
    zt = stages[-1][1]
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = cx + sx * h2, cy + sy * h2; w = corner
        for q, (za, zb) in enumerate(((z0, z0 + (zt - z0) * 0.42), (z0 + (zt - z0) * 0.42, z0 + (zt - z0) * 0.78), (z0 + (zt - z0) * 0.78, zt + 0.4))):
            g = w * (1.0 - 0.24 * q); a, b = sorted((x - sx * w * 0.55, x + sx * g * 0.62)), sorted((y - sy * w * 0.55, y + sy * g * 0.62)); M.box((a[0], b[0], za), (a[1], b[1], zb - 0.5), 0, MS, skip='zZ'); taper(M, a[0], a[1], b[0], b[1], zb - 0.5, zb, (0.2 if sx < 0 else 0, 0.2 if sx > 0 else 0, 0.2 if sy < 0 else 0, 0.2 if sy > 0 else 0), MSL)
        crown and pinn(M, x - sx * 0.2, y - sy * 0.2, zt + 0.3, corner * 0.85, 6.6)
    if crown:
        for a, b in zip(P, P[1:] + P[:1]): parapet(M, np.array(a) * 0.985 + np.array((cx, cy)) * 0.015, np.array(b) * 0.985 + np.array((cx, cy)) * 0.015, zt, 1.15, 0.4); m = (np.array(a) + b) / 2; pinn(M, m[0], m[1], zt + 1.1, 0.6, 3.6)
        M.box((cx - h2, cy - h2, zt - 0.05), (cx + h2, cy + h2, zt + 0.05), 0, LD, skip='zxXyY')
def spire(M, r, z0, z1, n=8):
    """Eight-sided stone spire with ribs, small gabled windows and a gilded cross"""
    ang = [math.pi / n + 2 * math.pi * k / n for k in range(n)]; B = [np.array((r * math.sin(a), -r * math.cos(a), z0)) for a in ang]; T = np.array((0, 0, z1)); K = 6
    for k in range(n):
        a, b = B[k], B[(k + 1) % n]
        for i in range(K): p, q = i / K, (i + 1) / K; V = [a + (T - a) * p, b + (T - b) * p, b + (T - b) * q, a + (T - a) * q]; M.add(V if i < K - 1 else V[:3], [(0, 1, 2, 3) if i < K - 1 else (0, 1, 2)], False, MS if i % 2 else MSD)
        beam(M, a * (1.015, 1.015, 1), a + (T - a) * 0.985, 0.30, MSL)
    for z, w, off in ((z0 + 3.2, 1.0, 0), (z0 + (z1 - z0) * 0.34, 0.75, 1), (z0 + (z1 - z0) * 0.58, 0.5, 0)):
        rr = r * math.cos(math.pi / n) * (1 - (z - z0) / (z1 - z0))
        for k in range(off, n, 2): R = rotm('z', 360 * k / n); M.box((-w * 0.6, -rr - w * 0.32, z - w), (w * 0.6, -rr + w * 1.2, z + w * 1.1), 0, MSL, R, (0, 0, 0), skip='zZ'); M.box((-w * 0.34, -rr - w * 0.34, z - w * 0.7), (w * 0.34, -rr - w * 0.3, z + w * 0.9), 0, DARK, R, (0, 0, 0), skip='YzZxX'); V = np.array([(-w * 0.72, -rr - w * 0.4, z + w * 1.05), (w * 0.72, -rr - w * 0.4, z + w * 1.05), (0, -rr - w * 0.4, z + w * 2.5), (-w * 0.72, -rr + w * 1.6, z + w * 1.05), (w * 0.72, -rr + w * 1.6, z + w * 1.05), (0, -rr + w * 1.2, z + w * 2.5)]) @ np.asarray(R).T; M.add(V, [(0, 1, 2), (1, 4, 5, 2), (3, 0, 2, 5)], False, MSL)
    M.sphere(0.42, 8, (0, 0, z1 + 0.05), mat=BRASS_); M.box((-0.09, -0.09, z1), (0.09, 0.09, z1 + 3.0), 0, BRASS_); M.box((-0.8, -0.08, z1 + 1.75), (0.8, 0.08, z1 + 1.95), 0, BRASS_)
def build(o, pos, y):
    """The whole outside. Returns the site; local -y looks west, y runs east along the nave, x to the south."""
    S = Site(o, pos, y, -math.pi / 2); M = S.M; L_ = LANC; B0 = -1.4
    # aisles and high walls. A wall faces the left-hand side of a -> b in this frame.
    for s in (-1, 1):
        ab = lambda x, y0, y1: ((s * x, y1), (s * x, y0)) if s > 0 else ((s * x, y0), (s * x, y1))
        for y0, y1, n in ((YT, -YX, 7), (YX, YC, 6)):
            a, b = ab(AX, y0, y1); bays(S, a, b, B0, 1.3, n * 2, ASHD, BLANK, 36.3, 1, S.y, False); bays(S, a, b, 1.3, ZA, n, ASHM, L_, 36.37, 1, S.y, False); a, b = ab(HX, y0, y1); bays(S, a, b, 12.0, ZC, n, ASHM, L_, 36.61, 1, S.y, False)
            for x, z in ((AX, 1.1), (AX, ZA - 0.3), (HX, ZC - 0.3), (HX, 12.4)): a, b = ab(x, y0, y1); string(M, a, b, z, 0.22 if z > 2 else 0.3)
            a, b = ab(AX, y0, y1); parapet(M, a, b, ZA, 0.7); a, b = ab(HX, y0, y1); parapet(M, a, b, ZC, 0.7); V = [(s * AX, y0, ZA + 0.1), (s * AX, y1, ZA + 0.1), (s * HX, y1, 12.3), (s * HX, y0, 12.3)]; M.quad(*(V if s > 0 else V[::-1]), LD)
        for k, y_ in enumerate(BAYN[1:-1] + BAYC[1:]): buttress(M, y_, s); x0, x1 = sorted((s * (HX - 0.05), s * (HX + 0.34))); M.box((x0, y_ - 0.36, 11.9), (x1, y_ + 0.36, ZC), 0, MS, skip='zZ'); pinn(M, s * (HX + 0.1), y_, ZC + 0.6, 0.5, 2.5)
        a, b = ((s * AX, YC), (s * HX, YC)) if s < 0 else ((s * HX, YC), (s * AX, YC)); a, b = b, a; bays(S, a, b, B0, ZA + 0.7, 1, ASHM, BLANK, 36.3, 1, S.y, False); V = [(s * AX, YC, ZA + 0.7), (s * HX, YC, ZA + 0.7), (s * HX, YC, 12.5)]; M.add(V[::-1] if s < 0 else V, [(0, 1, 2)], False, MS)
    # apse
    for (xa, ya), (xb, yb) in zip(APSE, APSE[1:]): a, b = (xa, ya), (xb, yb); bays(S, a, b, B0, 1.3, 1, ASHD, BLANK, 36.3, 1, S.y, False); bays(S, a, b, 1.3, 11.2, 1, ASHM, L_, 36.8, 1, S.y, False); bays(S, a, b, 11.2, ZC, 1, ASHM, L_, 36.2, 1, S.y, False); string(M, a, b, ZC - 0.3, 0.22); string(M, a, b, 1.1, 0.3); string(M, a, b, 11.0, 0.2); M.add([(xa, ya, ZC), (xb, yb, ZC), (0, YC, ZR - 0.6)], [(0, 1, 2)] if True else [(2, 1, 0)], False, LD)
    for xa, ya in APSE[1:-1]:
        d = np.array((xa, ya - YC)) / HX; R = rotm('z', math.degrees(math.atan2(d[0], -d[1]))); q = np.array((xa, ya, 0)); [M.box((-0.5, -w, z0), (0.5, 0.2, z1), 0, MS, R, q, skip='z') for w, z0, z1 in ((1.7, B0, 6.0), (1.2, 6.0, 12.0), (0.75, 12.0, ZC - 1))]; c = q + np.array((*d * 0.5, 0)); pinn(M, c[0], c[1], ZC - 1, 0.7, 4.4)
    # high roofs
    gable(M, -HX, HX, YT - 0.2, -YX, ZC + 0.05, ZR - ZC, 'y'); gable(M, -HX, HX, YX, YC, ZC + 0.05, ZR - ZC, 'y'); [gable(M, *sorted((s * YX, s * 28.6)), -YX, YX, ZC + 0.05, ZR - ZC, 'x') for s in (-1, 1)]
    # transepts
    for s in (-1, 1):
        for q in (-1, 1): a, b = (s * AX, q * YX), (s * 29.0, q * YX); a, b = (b, a) if (s > 0) == (q < 0) else (a, b); bays(S, a, b, B0, 1.3, 4, ASHD, BLANK, 36.3, 1, S.y, False); bays(S, a, b, 1.3, 11.0, 3, ASHM, L_, 36.5, 1, S.y, False); bays(S, a, b, 11.0, ZC, 3, ASHM, L_, 36.3, 1, S.y, False); string(M, a, b, ZC - 0.3, 0.22); string(M, a, b, 10.8, 0.22); parapet(M, a, b, ZC, 0.7); a, b = (s * HX, q * YX), (s * AX, q * YX); a, b = (b, a) if (s > 0) == (q < 0) else (a, b); bays(S, a, b, ZA, ZC, 1, ASHM, BLANK, 36.3, 1, S.y, False)
        xe = s * 29.0; a, b = ((xe, YX), (xe, -YX)) if s > 0 else ((xe, -YX), (xe, YX)); da = 1.5
        W_ = [(-YX, B0), (-da, B0), (-da, 2.9), *[(u, v + 2.9) for u, v in pointed(da, 2.1)[1:-1]], (da, 2.9), (da, B0), (YX, B0), (YX, 8.0), (-YX, 8.0)]; panel(S, [W_], lambda u, v: (xe, u, v), (s, 0, 0), ASHM, seed=36.33, solid=False); bays(S, a, b, 8.0, 14.6, 3, ASHM, L_, 36.9, 1, S.y, False); bays(S, a, b, 14.6, ZC, 1, ASHM, BLANK, 0.31, 1, S.y, False); string(M, a, b, 7.8, 0.26); string(M, a, b, 14.5, 0.22)
        panel(S, [[(-YX - 0.4, ZC), (YX + 0.4, ZC), (0, ZR + 1.1)]], lambda u, v: (xe, u, v), (s, 0, 0), ASHM, seed=36.33, solid=False); panel(S, [[(-YX - 0.4, ZC), (YX + 0.4, ZC), (0, ZR + 1.1)]], lambda u, v: (xe - s * 0.7, u, v), (-s, 0, 0), ASHM, seed=36.33, solid=False); [beam(M, (xe - s * 0.35, q * (YX + 0.5), ZC + 0.02), (xe - s * 0.35, 0, ZR + 1.25), 0.95, MSL, 0.3) for q in (-1, 1)]; pinn(M, xe - s * 0.35, 0, ZR + 1.1, 0.5, 2.6)
        rose(M, (xe + s * 0.03, 0, 18.9), 3.0, (0, 0, 1), (0, s, 0), (s, 0, 0), n=10); portal(S, 0, xe, da, 2.9, 2.1, 3, 0.32, True, True, s, 'y'); r_ = [(0.02, 0.9), (1.2, 0.9)]; [M.sphere(0.0001, 4, (0, 0, -30)) for _ in ()]
        for q in (-1, 1):
            for a_, zt in ((1.9, 7.6), (1.35, 14.2), (0.85, ZC + 0.4)): z0 = {7.6: B0, 14.2: 7.6}.get(zt, 14.2); x0, x1 = sorted((xe - s * 0.6, xe + s * a_ * 0.6)); y0, y1 = sorted((q * (YX - 0.6), q * (YX + a_ * 0.6))); M.box((x0, y0, z0), (x1, y1, zt), 0, MS, skip='z')
            pinn(M, xe, q * YX, ZC + 0.4, 1.0, 6.0)
    # west front: towers, gable, rose window, three doors
    for s in (-1, 1): tower(S, s * 11.5, (YW + YT) / 2, 4.3, [(B0, 10.6, BLANK, 2), (10.6, 20.8, L_, 2), (20.8, 30.4, L_, 2), (30.4, 43.6, L_, 2)], 2, B0, 1.5); portal(S, s * 11.5, YW, 1.15, 2.6, 1.9, 3, 0.3, True, True)
    ds = 1.9; W_ = [(-HX, B0), (-ds, B0), (-ds, 3.5), *[(u, v + 3.5) for u, v in pointed(ds, 2.7)[1:-1]], (ds, 3.5), (ds, B0), (HX, B0), (HX, 11.4), (-HX, 11.4)]; yf = YW + 0.7; panel(S, [W_], lambda u, v: (u, yf, v), (0, -1, 0), ASHM, seed=36.33, solid=False); bays(S, (HX, yf), (-HX, yf), 11.4, ZC, 1, ASHM, BLANK, 36.3, 1, S.y, False); panel(S, [[(-HX, ZC), (HX, ZC), (0, ZR + 0.6)]], lambda u, v: (u, yf, v), (0, -1, 0), ASHM, seed=36.33, solid=False); [beam(M, (q * HX, yf + 0.2, ZC + 0.1), (0, yf + 0.2, ZR + 0.8), 0.8, MSL, 0.3) for q in (-1, 1)]; pinn(M, 0, yf + 0.2, ZR + 0.7, 0.5, 3.0)
    portal(S, 0, yf, ds, 3.5, 2.7, 5, 0.36, True, False); rose(M, (0, yf - 0.05, 16.2), 3.9, (0, 0, 1), (1, 0, 0), (0, -1, 0), n=12); string(M, (HX, yf), (-HX, yf), 11.3, 0.3); string(M, (HX, yf), (-HX, yf), ZC - 0.1, 0.24)
    for k in range(7): x = -HX + 1.0 + k * (HX * 2 - 2) / 6; M.box((x - 0.34, yf - 0.12, 21.0), (x + 0.34, yf, 21.1), 0, MSL); 21.2 + 1.9 < ZC + (ZR - ZC) * (1 - abs(x) / HX) - 0.8 and (M.lathe([(0.16, 0), (0.20, 0.6), (0.13, 1.2), (0.09, 1.36), (0.12, 1.5), (0.0, 1.68)], 6, 'z', (x, yf - 0.2, 21.1), MSD), M.box((x - 0.3, yf - 0.4, 20.95), (x + 0.3, yf, 21.12), 0, MSL))
    # crossing tower and spire
    tower(S, 0, 0, YX, [(ZC, 29.6, BLANK, 2), (29.6, 45.2, L_, 2)], 2, ZC, 1.9); spire(M, 6.7, 45.3, 86.0)
    # octagonal chapter house on the north side
    cx, cy, r = -24.5, 23.0, 8.2; q = [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in (np.arange(9) + 0.5) * math.pi / 4]
    for k in range(8):
        a, b = q[k + 1], q[k]; a, b = b, a; bays(S, b, a, B0, 1.2, 2, ASHD, BLANK, 36.3, 1, S.y, True); bays(S, b, a, 1.2, 10.4, 1, ASHM, L_, 36.45, 1, S.y, True); string(M, b, a, 10.1, 0.24); M.add([(*a, 10.4), (*b, 10.4), (cx, cy, 24.0)], [(0, 1, 2)], False, LD); d = np.array(q[k]) - (cx, cy); d /= np.hypot(*d); R = rotm('z', math.degrees(math.atan2(d[0], -d[1]))); [M.box((-0.45, -w, z0), (0.45, 0.2, z1), 0, MS, R, (*q[k], 0), skip='z') for w, z0, z1 in ((1.5, B0, 5.2), (0.95, 5.2, 9.8))]; c = np.array(q[k]) + d * 0.3; pinn(M, c[0], c[1], 9.8, 0.7, 4.0)
    M.sphere(0.3, 6, (cx, cy, 24.1), mat=BRASS_); M.box((-18.4, 20.9, B0), (-AX, 25.1, 4.2), 0, MS); gable(M, -18.4, -AX, 20.9, 25.1, 4.2, 2.6, 'x')
    return S
def solids(S):
    """What stops people: walls a metre thick with one open door in the west"""
    def b(x0, x1, y0, y1, z0, z1):
        S.o.cbox(S.w((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0) / 2, abs(z1 - z0) / 2, abs(y1 - y0) / 2), S.yaw)
        if max(abs(x1 - x0), abs(y1 - y0)) > 5 and z1 - z0 > 5: S.o.vol(sg.polygon.orient(sg.Polygon([S.w(*q, 0)[[0, 2]] for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])).exterior.coords[:-1], S.y + min(z0, z1), S.y + max(z0, z1), (), z0 > 0.5)
    T = 1.0; Z = -1.4
    for s in (-1, 1):
        for y0, y1 in ((YT, -YX), (YX, YC)): b(s * (AX - T), s * AX, y0, y1, Z, ZA + 1.1); b(s * (HX - 0.5), s * HX, y0, y1, 9.8, ZC + 1.0)
        for y_ in BAYN[1:-1] + BAYC[1:]: b(s * (AX - 0.1), s * (AX + 2.0), y_ - 0.55, y_ + 0.55, Z, 9.4)
        b(s * (HX - 0.3), s * AX, YC - 0.4, YC, Z, ZA + 1); [b(s * AX, s * 29.0, *sorted((q * YX, q * (YX - T))), Z, ZC + 1) for q in (-1, 1)]; b(s * 28.0, s * 29.0, -YX, YX, Z, ZR); b(s * HX, s * 15.8, YW, YT + 0.02, Z, 43.6)
        [b(s * 28.4, s * 30.1, *sorted((q * (YX - 0.6), q * (YX + 1.1))), Z, 14) for q in (-1, 1)]; b(s * 1.9, s * HX, YW + 0.7, YW + 1.9, Z, 22.0); b(s * 2.2, s * (1.9 + 0.36 * 5 + 0.5), YW - 0.75, YW + 0.7, Z, 4.4)
        V = [(s * AX, YT, ZA + 0.1), (s * AX, -YX, ZA + 0.1), (s * HX, -YX, 12.3), (s * HX, YT, 12.3)]; S.o.solid([S.w(*p) for p in V], (0, 1, 0)); V = [(p[0], -p[1] if i in (1, 2) else YC, p[2]) for i, p in enumerate(V)]; S.o.solid([S.w(*p) for p in V], (0, 1, 0))
        for y0, y1 in ((YT, -YX), (YX, YC)): S.o.solid([S.w(s * HX, y0, ZC), S.w(s * HX, y1, ZC), S.w(0, y1, ZR), S.w(0, y0, ZR)], (0, 1, 0))
        [S.o.solid([S.w(s * YX, q * YX, ZC), S.w(s * 29, q * YX, ZC), S.w(s * 29, 0, ZR), S.w(s * YX, 0, ZR)], (0, 1, 0)) for q in (-1, 1)]
    b(-1.9, 1.9, YW + 0.7, YW + 1.9, 6.2, 22.0); b(-YX, YX, -YX, YX, 26.5, 45.3); b(-18.4, -AX, 20.9, 25.1, Z, 5.5)
    for (xa, ya), (xb, yb) in zip(APSE, APSE[1:]):
        m = np.array((xa + xb, ya + yb)) / 2; d = np.array((xb - xa, yb - ya)); l = np.hypot(*d); d /= l; n = np.array((-d[1], d[0])); c = m - n * 0.4; S.o.cbox(S.w(*c, 10), (l / 2 + 0.1, 11.4, 0.4), S.yaw + math.atan2(d[1], d[0]))
    # tops of the west towers: flat, with a parapet, for the view
    for s in (-1, 1):
        x = s * 11.5; ym = (YW + YT) / 2; S.o.solid([S.w(x - 4.3, YW, 43.65), S.w(x + 4.3, YW, 43.65), S.w(x + 4.3, YT, 43.65), S.w(x - 4.3, YT, 43.65)], (0, 1, 0)); [b(*sorted((x + q * 4.3, x + q * 3.95)), YW, YT, 43.6, 45.2) for q in (-1, 1)]; [b(x - 4.3, x + 4.3, *sorted((ym + q * 4.3, ym + q * 3.95)), 43.6, 45.2) for q in (-1, 1)]
