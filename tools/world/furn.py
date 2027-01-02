"""Furniture and shop fittings for the walk-in rooms. x right, y into the room, z up; every piece stands on z = 0 round the origin and looks along -y.
Faces tagged 'd' are details that disappear from a distance."""
import sys, os, math, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'))
import propkit as K
from propkit import Mesh, Mat, rbox, rod, rods, bend, wheel, rotm, bolts, blob, rr, loft, lift, sheet
sin, cos, pi = math.sin, math.cos, math.pi
GD = json.load(open(K.ROOT + '/build/goods/goods.json'))
m = lambda c, r=0.6, l='smooth', me=0, v=0.0: Mat(c, r, me, l, 0, v)
WALNUT, OAKW, PINEW, EBONY = m('#4b3323', 0.5, 'grain', 0, 0.06), m('#8c6a44', 0.55, 'grain', 0, 0.06), m('#b0905f', 0.62, 'grain', 0, 0.06), m('#211c19', 0.45, 'grain', 0, 0.04)
WHITEL, CREAM, GREYL, DARK = m('#d3cfc5', 0.42), m('#cdbf9f', 0.55), m('#8e9190', 0.5), m('#1d1f21', 0.5)
CHROME, STEEL, BRASS, IRON = K.CHROME, m('#a4a8a8', 0.34, 'galv', 1), K.BRASS, m('#26282a', 0.55, 'paintworn')
RED, GREEN, BLUE, YELL, ORNG, TEAL = m('#8f2a22', 0.42, 'leather'), m('#24483c', 0.5), m('#27405e', 0.5), m('#c79a35', 0.5), m('#b8622b', 0.5), m('#2b6a68', 0.5)
MARBLE, SLATE, CERAM, PAPERM = m('#c9c4b9', 0.22, 'stone'), m('#4a4b4b', 0.3, 'stone'), m('#dedbd2', 0.2), m('#d9d2bf', 0.85)
GLASSD = m('#141b1d', 0.06); RUBB = K.RUB; CARD = m('#a07c50', 0.85, 'smooth', 0, 0.12)
FAB = lambda c, v=0.0: Mat(c, 0.95, 0, 'fabric', 0, v)
LEA = lambda c: Mat(c, 0.42, 0, 'leather')
GLOW = lambda c: Mat(c, 0.5, 0, 'smooth', 1)
BULB, TUBE = GLOW('#ffe2b0'), GLOW('#fff6e6')
def D(M): M._t = 'd'; return M                                 # from here on details
# ------------------------------------------------------------------ the same pieces with a fraction of the triangles, for rooms seen from across the street
_M = Mesh; _full = dict(Mesh=Mesh, rbox=rbox, loft=loft)
class LowMesh(Mesh):
    def box(s, a, b, bevel=0.0, mat=None, R=None, at=None, seg=1, skip=''): return _M.box(s, a, b, 0.0, mat, R, at, seg, skip)
    def lathe(s, prof, n=24, axis='z', at=(0, 0, 0), mat=None, caps=True, smooth=True, R=None, arc=360, mats=None):
        n = max(5, int(round(n * 0.42))) if n > 5 else n; P = np.asarray(prof, float)
        if len(P) > 4 and mats is None:                             # leave out the points of the outline that hardly matter
            keep = [0]; tol = 0.05 * max(np.ptp(P[:, 0]), np.ptp(P[:, 1]))
            for i in range(1, len(P) - 1):
                a, b = P[keep[-1]], P[i + 1]; d = b - a; L_ = max(np.hypot(*d), 1e-9); (abs(d[0] * (P[i] - a)[1] - d[1] * (P[i] - a)[0]) / L_ > tol) and keep.append(i)
            P = P[keep + [len(P) - 1]]
        return _M.lathe(s, P, n, axis, at, mat, caps, smooth, R, arc, mats)
    def sphere(s, r, n=16, at=(0, 0, 0), sc=(1, 1, 1), mat=None, half=False):
        n = 4 if r < 0.05 else max(6, n // 2); a = np.linspace(0 if half else -90, 90, 2 if half and r < 0.05 else n // 2 + 1); p = np.stack([r * np.cos(np.radians(a)), r * np.sin(np.radians(a))], -1); p[-1, 0] = 0
        if not half: p[0, 0] = 0
        _M.lathe(s, p, n, 'z', (0, 0, 0), mat, caps=False); s.v[-1] = s.v[-1] * np.asarray(sc) + np.asarray(at); return s
    def tube(s, path, r, n=8, mat=None, caps=True, closed=False, up=(0, 0, 1), sect=None):
        P = np.asarray(path, float); k = len(P); i = np.arange(k)
        if k > 5: i = np.unique(np.round(np.linspace(0, k - 1, max(4, (k + 1) // 2))).astype(int)) if not closed else np.arange(0, k, 2)
        return _M.tube(s, P[i], np.broadcast_to(np.asarray(r, float), (k,))[i], 3, mat, False, closed, up, None)
    def prism(s, poly, h, axis='z', at=(0, 0, 0), mat=None, bevel=0.0, R=None, smooth=False):
        P = np.asarray(poly, float)
        if len(P) > 7: a, b = P.min(0), P.max(0); q = (b - a) * (0.06, 0.0); P = np.array([(a[0] + q[0], a[1]), (b[0] - q[0], a[1]), (b[0] - q[0], b[1]), (a[0] + q[0], b[1])])
        return _M.prism(s, P, h, axis, at, mat, 0.0, R, smooth)
def _lrbox(M, w, d, z0, z1, r=0.03, b=0.012, mat=None, at=(0, 0), taper=1.0, n=3, smooth=True): return M.box((at[0] - w / 2 + b * 0.3, at[1] - d / 2 + b * 0.3, z0), (at[0] + w / 2 - b * 0.3, at[1] + d / 2 - b * 0.3, z1), 0, mat)
def _lloft(M, rings, mat=None, cap=(True, True), smooth=True): k = len(rings[0]); i = np.unique(np.round(np.linspace(0, k, min(k, 6), endpoint=False)).astype(int)); R_ = [np.asarray(q, float)[i] for q in rings]; R_ = R_ if len(R_) < 4 else [R_[j] for j in sorted({0, *range(1, len(R_) - 1, 2), len(R_) - 1})]; return _full['loft'](M, R_, mat, cap, smooth)
def low(on, *mods):
    """Switch the kit (and the modules that borrowed its names) between the full and the light shapes"""
    q = dict(Mesh=LowMesh, rbox=_lrbox, loft=_lloft) if on else _full
    for g in (globals(), *mods): g.update({k: v for k, v in q.items() if k in g})
def B_(M): M._t = ''; return M
def pic(name, u0=0.0, u1=1.0, v0=0.0, v1=1.0, glow=False, rough=0.55):
    """Material that shows a part of the goods sheet over one quad (corners: lower left, lower right, upper right, upper left)"""
    a = GD[name]; q = Mat('#ffffff', rough, 0, 'smooth', 1 if glow else 0); U = lambda u, v: (a[0] + (a[2] - a[0]) * u, a[1] + (a[3] - a[1]) * v); q.uvs = [U(u0, v1), U(u1, v1), U(u1, v0), U(u0, v0)]; return q
def panel(M, name, x, z, w, h, y=0.0, **k): return M.quad((x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h), pic(name, **k))
def paper(name, w=0.18, h=0.245, t=0.009):
    """A magazine lying on its back; its foot towards -y"""
    M = Mesh(); D(M).box((-w / 2, -h / 2, 0), (w / 2, h / 2, t), 0, PAPERM, skip='z'); M.quad((-w / 2, -h / 2, t + 0.0004), (w / 2, -h / 2, t + 0.0004), (w / 2, h / 2, t + 0.0004), (-w / 2, h / 2, t + 0.0004), pic(name, rough=0.3)); return B_(M)
def goods(M, name, x0, x1, y, z, r, h=0.30):
    """A row of wares standing on a shelf: up to 1.2 m of the 1.6 m wide picture"""
    n = max(1, math.ceil((x1 - x0) / 1.2 - 1e-6)); w = (x1 - x0) / n
    for i in range(n): s = r.uniform(0, 1 - w / 1.6 - 1e-3); q = pic(name, s, s + w / 1.6, 1 - h / 0.30, 1.0); q.col = np.array([r.uniform(0.88, 1.0)] * 3); M.quad((x0 + i * w, y, z), (x0 + (i + 1) * w, y, z), (x0 + (i + 1) * w, y, z + h), (x0 + i * w, y, z + h), q)
def shelf(w, rows, r, h=2.1, d=0.40, mat=WHITEL, back=None, z0=0.12, plinth=DARK, tags=True, lip=WHITEL, side=True):
    """Wall shelf; rows = wares from the bottom up"""
    M = Mesh(); y1 = 0.0; y0 = -d; n = len(rows); dz = (h - z0) / n; back = back or mat
    M.box((-w / 2, y0 + 0.05, 0), (w / 2, y1, z0 - 0.02), 0, plinth, skip='zZY'); M.quad((-w / 2, y1 - 0.01, z0), (w / 2, y1 - 0.01, z0), (w / 2, y1 - 0.01, h), (-w / 2, y1 - 0.01, h), back)
    if side: [M.box((s * w / 2 - (0.03 if s > 0 else 0), y0, 0), (s * w / 2 + (0.03 if s < 0 else 0), y1, h + 0.03), 0, mat, skip='zY') for s in (-1, 1)]
    for i, name in enumerate(rows):
        z = z0 + i * dz; M.box((-w / 2, y0, z - 0.025), (w / 2, y1, z), 0, mat, skip='xXY')
        if tags: D(M).quad((-w / 2, y0 - 0.004, z - 0.034), (w / 2, y0 - 0.004, z - 0.034), (w / 2, y0 - 0.004, z + 0.006), (-w / 2, y0 - 0.004, z + 0.006), lip); [M.quad((x, y0 - 0.006, z - 0.028), (x + 0.045, y0 - 0.006, z - 0.028), (x + 0.045, y0 - 0.006, z + 0.002), (x, y0 - 0.006, z + 0.002), YELL if r.random() < 0.3 else PAPERM) for x in np.arange(-w / 2 + r.uniform(0.03, 0.12), w / 2 - 0.06, 0.19)]; B_(M)
        if name: goods(M, name, -w / 2 + 0.035, w / 2 - 0.035, y0 + 0.055, z, r, min(0.30, dz - 0.035))
    M.box((-w / 2, y0, h), (w / 2, y1, h + 0.03), 0, mat, skip='xXY'); return M
def gondola(w, rows, r, h=1.42, d=0.42, mat=WHITEL, ends=None):
    """Free standing shelf with two faces and dressed ends"""
    M = Mesh(); M.merge(shelf(w, rows, r, h, d, mat)); M.merge(shelf(w, rows[::-1], r, h, d, mat), rotm('z', 180)); ends = ends or rows[:3]
    for s in (-1, 1): e = shelf(d * 1.9, ends, r, h - 0.12, 0.30, mat); M.merge(e, rotm('z', 90 * s), (s * w / 2, 0, 0))
    return M
def counter(w, h=0.96, d=0.62, front=WALNUT, top=MARBLE, style='panel', kick=DARK, trim=None):
    M = Mesh(); y0 = -d / 2; M.box((-w / 2 + 0.03, y0 + 0.07, 0), (w / 2 - 0.03, d / 2, 0.10), 0, kick, skip='zZ'); M.box((-w / 2, y0 + 0.02, 0.10), (w / 2, d / 2, h - 0.04), 0, front, skip='Z'); M.box((-w / 2 - 0.03, y0 - 0.03, h - 0.04), (w / 2 + 0.03, d / 2 + 0.02, h), 0.008, top)
    if style == 'panel':
        n = max(1, round(w / 0.62)); q = w / n
        for i in range(n): x = -w / 2 + q * i; [D(M).box((x + a, y0 + 0.004, b), (x + c, y0 + 0.02, e), 0, trim or front, skip='Y') for a, b, c, e in ((0.05, 0.16, q - 0.05, 0.21), (0.05, h - 0.15, q - 0.05, h - 0.10), (0.05, 0.21, 0.10, h - 0.15), (q - 0.10, 0.21, q - 0.05, h - 0.15))]
        B_(M)
    elif style == 'slat': n = int(w / 0.075); [M.box((-w / 2 + (i + 0.5) * w / n - 0.024, y0 - 0.004, 0.12), (-w / 2 + (i + 0.5) * w / n + 0.024, y0 + 0.02, h - 0.05), 0, trim or front, skip='YzZ') for i in range(n)]
    elif style == 'tile':
        for j in range(6): D(M).box((-w / 2, y0 + 0.012, 0.12 + j * 0.13), (w / 2, y0 + 0.02, 0.12 + j * 0.13 + 0.122), 0, trim or CERAM, skip='xXY')
        B_(M)
    return M
def till(h=0.96):
    """Cash drawer, touch screen on its foot, receipt printer with a slip hanging out, card reader with keys. +y is the keeper's side"""
    M = Mesh(); C1, C2, C3 = m('#2a2d30', 0.42), m('#3b4044', 0.36), m('#c9c7be', 0.7); M.box((-0.20, -0.19, h), (0.20, 0.20, h + 0.10), 0.012, C1); D(M).box((-0.185, 0.2005, h + 0.016), (0.185, 0.2055, h + 0.086), 0, C2, skip='y'); M.cyl(0.009, 0.004, 8, (0.0, 0.2055, h + 0.052), 'y', mat=CHROME); M.box((-0.06, -0.1935, h + 0.03), (0.06, -0.19, h + 0.07), 0, C2, skip='Y')
    B_(M); M.cyl(0.075, 0.012, 16, (0, 0.05, h + 0.10), mat=C2); rod(M, (0, 0.05, h + 0.11), (0, 0.05, h + 0.25), 0.017, C2, 8)
    a = Mesh(); a.box((-0.18, -0.013, -0.135), (0.18, 0.012, 0.135), 0.006, C1); a.quad((0.165, 0.0135, -0.115), (-0.165, 0.0135, -0.115), (-0.165, 0.0135, 0.120), (0.165, 0.0135, 0.120), pic('screen_till', 0, 1, 0, 0.75, True)); a.quad((-0.05, -0.0135, -0.02), (0.05, -0.0135, -0.02), (0.05, -0.0135, 0.02), (-0.05, -0.0135, 0.02), C2); M.merge(a, rotm('x', 18), (0, 0.06, h + 0.31))
    M.box((0.235, 0.00, h), (0.355, 0.18, h + 0.105), 0.010, C1); D(M).box((0.247, 0.085, h + 0.1055), (0.343, 0.100, h + 0.1075), 0, m('#0d0e0f', 0.6), skip='z'); B_(M); P_ = [(0.092, 0.106), (0.088, 0.150), (0.070, 0.182), (0.040, 0.196)]                    # the slip bends over by itself
    for (y0, z0), (y1, z1) in zip(P_, P_[1:]): M.quad((0.255, y0, h + z0), (0.335, y0, h + z0), (0.335, y1, h + z1), (0.255, y1, h + z1), C3); M.quad((0.335, y0 + 0.0008, h + z0), (0.255, y0 + 0.0008, h + z0), (0.255, y1 + 0.0008, h + z1), (0.335, y1 + 0.0008, h + z1), C3)
    t = Mesh(); t.box((-0.042, -0.085, 0), (0.042, 0.085, 0.030), 0.006, C1); t.box((-0.033, 0.018, 0.0300), (0.033, 0.070, 0.0315), 0, GLOW('#9fc7d8'), skip='z'); [D(t).box((-0.031 + 0.0215 * i, -0.070 + 0.020 * k, 0.030), (-0.031 + 0.0215 * i + 0.017, -0.070 + 0.020 * k + 0.014, 0.0325), 0, m('#8d9093', 0.6) if k else (RED, YELL, m('#3f8a4a', 0.5))[i], skip='z') for i in range(3) for k in range(4)]; B_(t); M.merge(t, rotm('z', -12), (0.295, -0.115, h)); return B_(M)
def mini(M, name, x0, x1, y, z, r, h):
    """A row of small packets: the whole picture of the wares, scaled down"""
    k = h / 0.30; w = min((x1 - x0) / (1.6 * k), 1.0); s = r.uniform(0, 1 - w); q = pic(name, s, s + w); q.col = np.array([r.uniform(0.88, 1.0)] * 3); M.quad((x0, y, z), (x1, y, z), (x1, y, z + h), (x0, y, z + h), q)
def treats(r, w=0.42, h=0.96):
    """Stepped display with bars and packets beside the till; front towards -y"""
    M = Mesh()
    for i, (n, k) in enumerate((('crisps', 0.080), ('cereal', 0.072), ('crisps', 0.085))): z = 0.018 + 0.062 * i; y = -0.10 + 0.058 * i; M.box((-w / 2, y, h + (0 if i == 0 else z - 0.062)), (w / 2, 0.075, h + z), 0, WHITEL, skip='z'); M.box((-w / 2, y - 0.002, h + z), (w / 2, y + 0.003, h + z + 0.016), 0, WHITEL, skip='z'); mini(M, n, -w / 2 + 0.008, w / 2 - 0.008, y + 0.014, h + z, r, k); mini(M, n, -w / 2 + 0.008, w / 2 - 0.008, y + 0.036, h + z, r, k)
    M.box((-w / 2, 0.070, h), (w / 2, 0.075, h + 0.30), 0, m('#8f2a22', 0.5)); return M
def glasscase(w, h=1.0, d=0.55, rows=('bread', 'bread'), r=None, base=WALNUT, lit=True, top=None):
    """Lit counter case; the panes go into M.glass"""
    M = Mesh(); y0 = -d / 2; zb = 0.42 if h < 1.2 else 0.35; M.box((-w / 2, y0, 0), (w / 2, d / 2, zb), 0, base, skip='z'); M.box((-w / 2, y0, h - 0.03), (w / 2, d / 2, h), 0, top or CHROME); [M.box((x - 0.012, y - 0.012, zb), (x + 0.012, y + 0.012, h - 0.03), 0, CHROME, skip='zZ') for x in (-w / 2 + 0.012, w / 2 - 0.012) for y in (y0 + 0.012, d / 2 - 0.012)]
    n = len(rows); dz = (h - 0.03 - zb) / n; M.quad((-w / 2, d / 2 - 0.03, zb), (w / 2, d / 2 - 0.03, zb), (w / 2, d / 2 - 0.03, h - 0.03), (-w / 2, d / 2 - 0.03, h - 0.03), WHITEL)
    for i, nme in enumerate(rows):
        z = zb + i * dz; i and M.box((-w / 2 + 0.02, y0 + 0.05, z - 0.012), (w / 2 - 0.02, d / 2 - 0.03, z), 0, m('#b9c4c4', 0.1)); nme and goods(M, nme, -w / 2 + 0.04, w / 2 - 0.04, y0 + 0.13, z + 0.002, r, min(0.28, dz - 0.03)); nme and goods(M, nme, -w / 2 + 0.05, w / 2 - 0.05, y0 + 0.33, z + 0.002, r, min(0.28, dz - 0.03))
    if lit: M.box((-w / 2 + 0.03, y0 + 0.02, h - 0.045), (w / 2 - 0.03, y0 + 0.05, h - 0.03), 0, TUBE)
    g = Mesh(); g.quad((-w / 2, y0, zb), (w / 2, y0, zb), (w / 2, y0, h - 0.03), (-w / 2, y0, h - 0.03), GLASSD); [g.quad(*(p if s > 0 else p[::-1]), GLASSD) for s in (-1, 1) for p in ([(s * w / 2, y0, zb), (s * w / 2, d / 2, zb), (s * w / 2, d / 2, h - 0.03), (s * w / 2, y0, h - 0.03)],)]; M.glass = g; return M
def cooler(n, rows, r, h=2.08, w=0.72, d=0.68, body=DARK):
    """Upright fridge with n glass doors"""
    M = Mesh(); W = n * w; y0, y1 = -d, 0.0; M.box((-W / 2, y0 + 0.04, 0), (W / 2, y1, 0.16), 0, body, skip='zY'); M.box((-W / 2, y0, h - 0.24), (W / 2, y1, h), 0, body, skip='Y'); [M.box((s * W / 2 - (0.03 if s > 0 else 0), y0, 0.0), (s * W / 2 + (0.03 if s < 0 else 0), y1, h), 0, body, skip='zY') for s in (-1, 1)]; M.quad((-W / 2, -0.03, 0.16), (W / 2, -0.03, 0.16), (W / 2, -0.03, h - 0.24), (-W / 2, -0.03, h - 0.24), m('#dfe6e8', 0.4)); M.quad((-W / 2 + 0.05, y0 - 0.003, h - 0.20), (W / 2 - 0.05, y0 - 0.003, h - 0.20), (W / 2 - 0.05, y0 - 0.003, h - 0.05), (-W / 2 + 0.05, y0 - 0.003, h - 0.05), GLOW('#cfe6f2'))
    k = len(rows); dz = (h - 0.24 - 0.18) / k; g = Mesh()
    for i, nme in enumerate(rows): z = 0.18 + i * dz; M.box((-W / 2 + 0.03, y0 + 0.10, z - 0.012), (W / 2 - 0.03, -0.03, z), 0, m('#c9d2d4', 0.3), skip='xXY'); goods(M, nme, -W / 2 + 0.04, W / 2 - 0.04, y0 + 0.13, z, r, min(0.30, dz - 0.03))
    for i in range(n):
        x0, x1 = -W / 2 + i * w + 0.008, -W / 2 + (i + 1) * w - 0.008; [M.box(a, b, 0, IRON) for a, b in (((x0, y0 - 0.025, 0.16), (x0 + 0.045, y0 + 0.02, h - 0.24)), ((x1 - 0.045, y0 - 0.025, 0.16), (x1, y0 + 0.02, h - 0.24)), ((x0, y0 - 0.025, 0.16), (x1, y0 + 0.02, 0.21)), ((x0, y0 - 0.025, h - 0.29), (x1, y0 + 0.02, h - 0.24)))]; D(M).box((x1 - 0.075, y0 - 0.06, 0.85), (x1 - 0.05, y0 - 0.035, 1.35), 0, CHROME); B_(M); M.box((x0 + 0.05, y0 + 0.03, 0.22), (x0 + 0.07, y0 + 0.05, h - 0.30), 0, TUBE, skip='zZ'); g.quad((x0 + 0.045, y0, 0.21), (x1 - 0.045, y0, 0.21), (x1 - 0.045, y0, h - 0.29), (x0 + 0.045, y0, h - 0.29), GLASSD)
    M.glass = g; return M
# ------------------------------------------------------------------ tables and seats
def rtable(r=0.36, h=0.74, top=OAKW, leg=IRON):
    M = Mesh(); M.lathe([(0, 0), (r, 0), (r + 0.004, 0.012), (r, 0.03), (0, 0.03)], 20, 'z', (0, 0, h - 0.03), top, caps=False, smooth=False); M.lathe([(0.23, 0.0), (0.23, 0.012), (0.05, 0.035), (0.032, 0.06), (0.032, h - 0.05), (0.09, h - 0.03)], 14, 'z', (0, 0, 0), leg, caps=False); return M
def stable(w=0.9, d=0.7, h=0.75, top=OAKW, leg=IRON, edge=None):
    M = Mesh(); M.box((-w / 2, -d / 2, h - 0.035), (w / 2, d / 2, h), 0.006, top)
    if edge: M.box((-w / 2 - 0.004, -d / 2 - 0.004, h - 0.03), (w / 2 + 0.004, d / 2 + 0.004, h - 0.006), 0, edge, skip='zZ')
    [M.box((x * (w / 2 - 0.05) - 0.02, y * (d / 2 - 0.05) - 0.02, 0), (x * (w / 2 - 0.05) + 0.02, y * (d / 2 - 0.05) + 0.02, h - 0.035), 0, leg, skip='zZ') for x in (-1, 1) for y in (-1, 1)]; return M
def chair(seat=OAKW, leg=None, back='bent'):
    """Looks along -y: the person sits facing -y"""
    M = Mesh(); leg = leg or seat; rbox(M, 0.40, 0.40, 0.43, 0.46, 0.08, 0.008, seat, (0, 0), n=3)
    for x in (-1, 1): rod(M, (x * 0.15, -0.15, 0.44), (x * 0.185, -0.19, 0), 0.014, leg, 6); rod(M, (x * 0.15, 0.15, 0.44), (x * 0.18, 0.21, 0), 0.014, leg, 6)
    if back == 'bent':
        P = [(-0.17, 0.16, 0.45), (-0.175, 0.20, 0.70), (-0.13, 0.235, 0.86), (0, 0.25, 0.90), (0.13, 0.235, 0.86), (0.175, 0.20, 0.70), (0.17, 0.16, 0.45)]; rods(M, P, 0.014, leg, 6); D(M); rods(M, [(-0.09, 0.17, 0.46), (-0.095, 0.21, 0.70), (0, 0.235, 0.80), (0.095, 0.21, 0.70), (0.09, 0.17, 0.46)], 0.009, leg, 5); B_(M)
    else: [rod(M, (x * 0.17, 0.17, 0.45), (x * 0.17, 0.235, 0.86), 0.013, leg, 6) for x in (-1, 1)]; [M.box((-0.185, 0.19 + 0.02 * k, 0.60 + 0.13 * k), (0.185, 0.208 + 0.02 * k, 0.68 + 0.13 * k), 0, seat) for k in range(2)]
    return M
def stool(h=0.74, seat=LEA('#5a2a20'), leg=CHROME):
    M = Mesh(); M.lathe([(0.0, h - 0.05), (0.165, h - 0.05), (0.18, h - 0.03), (0.175, h), (0.10, h + 0.012), (0, h + 0.014)], 16, 'z', (0, 0, 0), seat, caps=False); M.lathe([(0.21, 0), (0.21, 0.012), (0.04, 0.03), (0.026, 0.05), (0.026, h - 0.05)], 14, 'z', (0, 0, 0), leg, caps=False); D(M); M.tube([(0.16 * cos(a), 0.16 * sin(a), 0.26) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.010, 5, leg, False, True); return B_(M)
def booth(w=1.15, mat=RED, base=DARK, h=1.08, cap=None):
    """Upholstered bench, back to +y"""
    M = Mesh(); M.box((-w / 2, -0.24, 0), (w / 2, 0.24, 0.30), 0, base, skip='z'); rbox(M, w, 0.50, 0.30, 0.46, 0.05, 0.04, mat, (0, -0.02), n=2); n = max(2, round(w / 0.23))
    for i in range(n): x = -w / 2 + (i + 0.5) * w / n; loft(M, [lift(rr(w / n - 0.004, 0.10, 0.045, 2, (x, 0.19 + 0.05 * t)), 0.44 + t * (h - 0.50)) for t in (0, 0.5, 1.0)], mat, (False, True))
    M.box((-w / 2, 0.24, 0.0), (w / 2, 0.30, h - 0.02), 0, base, skip='z'); D(M).box((-w / 2, 0.17, h - 0.07), (w / 2, 0.31, h), 0.012, cap or (WALNUT if base is not DARK else CHROME)); return B_(M)
def sofa(w=1.7, mat=FAB('#4a5258'), leg=WALNUT, d=0.86):
    M = Mesh(); n = max(1, round(w / 0.75)); q = (w - 0.30) / n; rbox(M, w - 0.06, d - 0.06, 0.12, 0.30, 0.04, 0.02, mat, n=2); [rbox(M, q - 0.008, d - 0.22, 0.30, 0.45, 0.05, 0.035, mat, (-(w - 0.30) / 2 + (i + 0.5) * q, -0.09), n=2) for i in range(n)]
    for i in range(n): c = Mesh(); rbox(c, q - 0.01, 0.17, 0, 0.42, 0.06, 0.05, mat, n=2); M.merge(c, rotm('x', -12), (-(w - 0.30) / 2 + (i + 0.5) * q, d / 2 - 0.20, 0.42))
    [rbox(M, 0.15, d - 0.04, 0.12, 0.60, 0.05, 0.045, mat, (s * (w / 2 - 0.075), 0), n=2) for s in (-1, 1)]; rbox(M, w - 0.10, 0.14, 0.12, 0.80, 0.05, 0.04, mat, (0, d / 2 - 0.07), n=2); [M.box((x * (w / 2 - 0.10) - 0.02, y * (d / 2 - 0.08) - 0.02, 0), (x * (w / 2 - 0.10) + 0.02, y * (d / 2 - 0.08) + 0.02, 0.12), 0, leg, skip='zZ') for x in (-1, 1) for y in (-1, 1)]; return M
def waitseats(n=3, mat=LEA('#26343c')):
    M = Mesh(); w = 0.56
    for i in range(n): x = (i - (n - 1) / 2) * w; rbox(M, w - 0.06, 0.46, 0.40, 0.47, 0.05, 0.03, mat, (x, -0.02), n=2); c = Mesh(); rbox(c, w - 0.06, 0.06, 0, 0.40, 0.02, 0.02, mat, n=2); M.merge(c, rotm('x', -10), (x, 0.22, 0.50))
    M.box((-n * w / 2, -0.03, 0.34), (n * w / 2, 0.03, 0.40), 0, STEEL); [M.box((s * (n * w / 2 - 0.25) - 0.03, -0.24, 0), (s * (n * w / 2 - 0.25) + 0.03, 0.24, 0.03), 0, STEEL) or M.box((s * (n * w / 2 - 0.25) - 0.025, -0.025, 0.03), (s * (n * w / 2 - 0.25) + 0.025, 0.025, 0.34), 0, STEEL) for s in (-1, 1)]; [M.box((x - 0.02, -0.2, 0.60), (x + 0.02, 0.18, 0.63), 0.006, DARK) or M.box((x - 0.015, 0.0, 0.38), (x + 0.015, 0.03, 0.60), 0, STEEL) for x in (-n * w / 2, n * w / 2)]; return M
def desk(w=1.5, d=0.72, top=OAKW, body=GREYL):
    M = Mesh(); M.box((-w / 2, -d / 2, 0.71), (w / 2, d / 2, 0.745), 0.006, top); M.box((-w / 2 + 0.03, -d / 2 + 0.04, 0.22), (w / 2 - 0.03, -d / 2 + 0.06, 0.71), 0, body); [M.box((s * (w / 2 - 0.03) - 0.02, -d / 2 + 0.03, 0), (s * (w / 2 - 0.03) + 0.02, d / 2 - 0.03, 0.71), 0, body, skip='zZ') for s in (-1, 1)]; M.box((w / 2 - 0.46, -0.20, 0.08), (w / 2 - 0.05, d / 2 - 0.04, 0.70), 0, body); [D(M).box((w / 2 - 0.44, d / 2 - 0.04, 0.10 + 0.2 * k), (w / 2 - 0.07, d / 2 - 0.028, 0.28 + 0.2 * k), 0, WHITEL) for k in range(3)]; return B_(M)
def monitor(name='screen_desk', z=0.745):
    M = Mesh(); M.box((-0.10, -0.07, z), (0.10, 0.07, z + 0.012), 0, DARK); M.box((-0.02, -0.045, z), (0.02, -0.02, z + 0.24), 0, DARK); M.box((-0.27, -0.03, z + 0.12), (0.27, -0.005, z + 0.45), 0, DARK); M.quad((0.255, -0.0035, z + 0.135), (-0.255, -0.0035, z + 0.135), (-0.255, -0.0035, z + 0.435), (0.255, -0.0035, z + 0.435), pic(name, 0, 1, 0, 0.6, True)); D(M).box((-0.22, 0.12, z), (0.22, 0.27, z + 0.018), 0, DARK); M.box((0.27, 0.15, z), (0.33, 0.25, z + 0.025), 0.008, DARK); return B_(M)
def officechair(mat=FAB('#23282c')):
    M = Mesh(); rbox(M, 0.48, 0.46, 0.44, 0.52, 0.10, 0.03, mat, n=3); c = Mesh(); rbox(c, 0.44, 0.07, 0, 0.52, 0.03, 0.03, mat, n=2); M.merge(c, rotm('x', -8), (0, 0.22, 0.58)); rod(M, (0, 0.22, 0.46), (0, 0.27, 0.70), 0.02, DARK, 6); rod(M, (0, 0, 0.10), (0, 0, 0.45), 0.025, DARK, 8); D(M); [rod(M, (0, 0, 0.10), (0.27 * cos(a), 0.27 * sin(a), 0.065), 0.018, DARK, 5) or M.sphere(0.03, 8, (0.27 * cos(a), 0.27 * sin(a), 0.03), mat=RUBB) for a in np.arange(5) * 2 * pi / 5]; return B_(M)
# ------------------------------------------------------------------ cafe and bar
def espresso(h=0.96):
    M = Mesh(); s = m('#b9bdbd', 0.22, 'smooth', 1); rbox(M, 0.72, 0.50, h + 0.04, h + 0.40, 0.03, 0.02, s, n=2); M.box((-0.36, -0.30, h), (0.36, 0.22, h + 0.045), 0.008, DARK); M.box((-0.34, 0.245, h + 0.10), (0.34, 0.262, h + 0.36), 0, m('#8a2a22', 0.3)); D(M)
    for x in (-0.18, 0.18): M.cyl(0.045, 0.07, 12, (x, 0.30, h + 0.22), mat=CHROME); M.box((x - 0.012, 0.30, h + 0.235), (x + 0.012, 0.47, h + 0.26), 0, DARK)
    [M.cyl(0.036, 0.055, 9, (-0.29 + 0.085 * i, -0.13 + 0.09 * j, h + 0.40), mat=CERAM, r2=0.042) for i in range(8) for j in range(3) if (i * 3 + j * 5) % 7]; rods(M, [(-0.37, 0.2, h + 0.30), (-0.42, 0.26, h + 0.26), (-0.42, 0.28, h + 0.08)], 0.009, CHROME, 5); B_(M); g = Mesh(); rbox(g, 0.19, 0.24, 0, 0.36, 0.03, 0.02, DARK, n=2); g.lathe([(0.05, 0.36), (0.09, 0.55), (0.095, 0.56), (0, 0.565)], 12, 'z', (0, 0, 0), m('#5a3a22', 0.25), caps=False); M.merge(g, None, (0.54, 0, h)); return M
def cup(M, x, y, z, mat=CERAM): D(M).lathe([(0.0, 0.002), (0.062, 0.010), (0.066, 0.014), (0, 0.006)], 12, 'z', (x, y, z), mat, caps=False); M.lathe([(0.022, 0.008), (0.040, 0.055), (0.036, 0.055), (0.0, 0.045)], 10, 'z', (x, y, z), mat, caps=False); return B_(M)
def glassw(M, x, y, z, col='#c98a2a', h=0.15): D(M).lathe([(0.030, 0), (0.038, h * 0.82), (0, h * 0.82)], 10, 'z', (x, y, z), m(col, 0.1), caps=False); M.lathe([(0.038, h * 0.82), (0.040, h * 0.86), (0.030, h), (0, h * 1.02)], 10, 'z', (x, y, z), m('#e9e2cc', 0.6), caps=False); return B_(M)
def taps(n=4, h=1.06):
    M = Mesh(); M.box((-0.13 * n / 2 - 0.03, -0.05, h + 0.24), (0.13 * n / 2 + 0.03, 0.05, h + 0.34), 0.02, BRASS); [rod(M, (s * 0.13 * n / 2 * 0.7, 0, h), (s * 0.13 * n / 2 * 0.7, 0, h + 0.26), 0.028, BRASS, 8) for s in (-1, 1)]; D(M)
    for i in range(n): x = (i - (n - 1) / 2) * 0.13; rods(M, [(x, 0.05, h + 0.29), (x, 0.11, h + 0.29), (x, 0.12, h + 0.22)], 0.010, BRASS, 5); M.lathe([(0.010, 0), (0.022, 0.03), (0.018, 0.15), (0.008, 0.16)], 8, 'z', (x, 0.03, h + 0.34), [EBONY, RED, GREEN, BLUE, YELL][i % 5])
    M.box((-0.13 * n / 2, 0.02, h), (0.13 * n / 2, 0.24, h + 0.012), 0, STEEL); return B_(M)
def backbar(w, r, h=2.35, wood=WALNUT, rows=3):
    """Bottles in front of a mirror over low cupboards"""
    M = Mesh(); M.box((-w / 2, -0.50, 0), (w / 2, 0, 0.90), 0, wood, skip='zY'); M.box((-w / 2 - 0.02, -0.53, 0.90), (w / 2 + 0.02, 0, 0.94), 0, EBONY); n = max(1, round(w / 0.55)); q = w / n; D(M); [M.box((-w / 2 + i * q + 0.04, -0.512, 0.08), (-w / 2 + (i + 1) * q - 0.04, -0.50, 0.82), 0, wood, skip='Y') for i in range(n)]; [M.sphere(0.014, 8, (-w / 2 + (i + 1) * q - 0.08, -0.52, 0.66), mat=BRASS) for i in range(n)]; B_(M)
    M.quad((-w / 2, -0.02, 0.94), (w / 2, -0.02, 0.94), (w / 2, -0.02, h), (-w / 2, -0.02, h), m('#6f7a7a', 0.08, 'smooth', 1)); dz = (h - 0.12 - 1.02) / rows
    for i in range(rows): z = 1.02 + i * dz; M.box((-w / 2, -0.20, z - 0.03), (w / 2, -0.02, z), 0, wood, skip='xXY'); goods(M, 'spirits', -w / 2 + 0.05, w / 2 - 0.05, -0.12, z, r, min(0.30, dz - 0.04)); M.box((-w / 2 + 0.05, -0.195, z - 0.038), (w / 2 - 0.05, -0.18, z - 0.03), 0, BULB)
    [M.box((x - 0.05, -0.24, 0.94), (x + 0.05, -0.0, h), 0, wood, skip='zY') for x in (-w / 2, 0, w / 2)]; M.box((-w / 2 - 0.08, -0.30, h), (w / 2 + 0.08, 0, h + 0.12), 0.02, wood); return M
def barcounter(w, wood=WALNUT, top=EBONY, h=1.06, d=0.62):
    M = counter(w, h, d, wood, top, 'panel'); D(M); rods(M, [(-w / 2 + 0.05, -d / 2 - 0.13, 0.18), (w / 2 - 0.05, -d / 2 - 0.13, 0.18)], 0.02, BRASS, 8); [rod(M, (x, -d / 2 - 0.13, 0.18), (x, -d / 2 + 0.03, 0.12), 0.012, BRASS, 5) for x in np.linspace(-w / 2 + 0.2, w / 2 - 0.2, max(2, round(w)))]; return B_(M)
def jukebox():
    M = Mesh(); a = [(x, z) for x, z in [(-0.40, 0), (0.40, 0), (0.42, 0.95)] + [(0.42 * cos(t), 0.95 + 0.42 * sin(t)) for t in np.linspace(0.2, pi - 0.2, 9)] + [(-0.42, 0.95)]]; M.prism(a, 0.55, 'y', (0, -0.275, 0), WALNUT); b = [(x * 0.84, 0.10 + z * 0.90) for x, z in a]; M.add([(x, -0.281, z) for x, z in b], [tuple(range(len(b)))], False, GLOW('#d8752a')); c = [(x * 0.66, 0.32 + z * 0.72) for x, z in a]; M.add([(x, -0.286, z) for x, z in c], [tuple(range(len(c)))], False, m('#2a1a16', 0.2)); M.box((-0.24, -0.33, 0.78), (0.24, -0.27, 0.86), 0.01, CHROME); D(M); [M.box((-0.21 + 0.055 * i, -0.336, 0.80), (-0.175 + 0.055 * i, -0.33, 0.835), 0, GLOW(['#ff5a4a', '#ffd04a', '#5ad0ff'][i % 3])) for i in range(8)]; panel(M, 'records', 0, 0.95, 0.46, 0.26, -0.289, u0=0.05, u1=0.6); return B_(M)
def pooltable():
    M = Mesh(); g = FAB('#1f5a3a'); M.box((-0.98, -0.56, 0.62), (0.98, 0.56, 0.78), 0.01, WALNUT); M.box((-0.90, -0.48, 0.70), (0.90, 0.48, 0.785), 0, g); [M.box(a, b, 0.008, WALNUT) for a, b in (((-1.0, -0.58, 0.77), (1.0, -0.47, 0.82)), ((-1.0, 0.47, 0.77), (1.0, 0.58, 0.82)), ((-1.0, -0.5, 0.77), (-0.89, 0.5, 0.82)), ((0.89, -0.5, 0.77), (1.0, 0.5, 0.82)))]; [M.box((x * 0.80 - 0.06, y * 0.40 - 0.06, 0), (x * 0.80 + 0.06, y * 0.40 + 0.06, 0.64), 0, WALNUT, skip='zZ') for x in (-1, 1) for y in (-1, 1)]; D(M); cols = ['#c79a35', '#27405e', '#8f2a22', '#3a2450', '#b8622b', '#24483c', '#151515', '#e2ddd0']; rr_ = np.random.default_rng(4); [M.sphere(0.028, 8, (rr_.uniform(-0.8, 0.8), rr_.uniform(-0.4, 0.4), 0.813), mat=m(c, 0.12)) for c in cols]; [M.cyl(0.05, 0.004, 10, (x, y, 0.819), mat=DARK) for x in (-0.93, 0, 0.93) for y in (-0.51, 0.51)]; rod(M, (-0.6, -0.30, 0.815), (0.75, 0.12, 0.84), 0.010, OAKW, 6); return B_(M)
# ------------------------------------------------------------------ clothes
def garment(M, x, r, col, hang=1.62, L=None):
    """One piece on a hanger, seen edge-on along a rail that runs in x"""
    L = L or r.uniform(0.62, 0.92); w = r.uniform(0.21, 0.25); t = r.uniform(0.016, 0.026); a = r.uniform(-0.12, 0.12); P = [(-w, -0.09), (-0.05, -0.01), (0.05, -0.01), (w, -0.09), (w + 0.035, -0.30), (w * 0.86, -0.33), (w * 0.90, -L), (-w * 0.90, -L), (-w * 0.86, -0.33), (-w - 0.035, -0.30)]; b = Mesh(); b.prism([(p[0], p[1]) for p in P], 2 * t, 'y', (0, -t, 0), FAB(col, 0.1)); M.merge(b, rotm('z', 90 + math.degrees(a)), (x, 0, hang - 0.05))
def rail(w, r, cols, h=1.62, ends=True, L=None, step=0.062):
    M = Mesh(); rod(M, (-w / 2, 0, h), (w / 2, 0, h), 0.014, CHROME, 6)
    if ends: [rod(M, (s * w / 2, 0, h), (s * w / 2, 0, 0.03), 0.014, CHROME, 6) or M.box((s * w / 2 - 0.02, -0.26, 0), (s * w / 2 + 0.02, 0.26, 0.03), 0, CHROME) for s in (-1, 1)]
    x = -w / 2 + 0.08; k = 0
    while x < w / 2 - 0.06:
        c = cols[r.integers(len(cols))]
        for _ in range(int(r.integers(1, 4))):
            if x < w / 2 - 0.06: D(M) if k % 2 else B_(M); garment(M, x, r, c, h, L); x += step * r.uniform(0.9, 1.25); k += 1
        x += r.uniform(0, 0.05)
    return B_(M)
def stacks(w, d, z, r, cols, nx, ny):
    """Folded clothes lying on a table or shelf"""
    M = Mesh()
    for i in range(nx):
        for j in range(ny):
            x = -w / 2 + (i + 0.5) * w / nx; y = -d / 2 + (j + 0.5) * d / ny; c = cols[r.integers(len(cols))]; zz = z
            for k in range(int(r.integers(2, 6))): h = r.uniform(0.022, 0.034); q = r.uniform(-0.012, 0.012); M.box((x - 0.14 + q, y - 0.115, zz), (x + 0.14 + q, y + 0.115, zz + h), 0.008 if k == 0 else 0, FAB(c if r.random() < 0.6 else cols[r.integers(len(cols))], 0.08), skip='z'); zz += h
    return M
def dressform(col='#6a3a30', stand=WALNUT, skirt=None):
    """Tailor's dummy in a jacket"""
    M = Mesh(); f = FAB(col, 0.05); R = [(0.97, 0.165, 0.115), (1.06, 0.150, 0.105), (1.16, 0.140, 0.098), (1.28, 0.165, 0.112), (1.38, 0.190, 0.118), (1.46, 0.185, 0.095), (1.51, 0.110, 0.070), (1.55, 0.055, 0.052), (1.60, 0.050, 0.050)]; ring = lambda a, b, z: np.array([(a * cos(t), b * sin(t), z) for t in np.linspace(0, 2 * pi, 17)[:-1]]); loft(M, [ring(a, b, z) for z, a, b in R[:7]], f, (True, False)); loft(M, [ring(a, b, z) for z, a, b in R[6:]], m('#b9a98c', 0.9, 'fabric'), (False, True)); M.lathe([(0.05, 0), (0.055, 0.012), (0, 0.03)], 10, 'z', (0, 0, 1.60), stand)
    for s in (-1, 1): loft(M, [ring(q, q, 0) @ rotm('y', s * -10).T + np.array(p) for q, p in ((0.050, (s * 0.200, 0, 1.44)), (0.052, (s * 0.225, -0.005, 1.28)), (0.045, (s * 0.240, -0.02, 1.10)), (0.040, (s * 0.243, -0.05, 0.94)))], f, (True, True))
    D(M); M.box((-0.012, -0.118, 1.02), (0.012, -0.108, 1.36), 0, m('#1c1a18', 0.6)); [M.sphere(0.009, 6, (0.0, -0.121, z), mat=BRASS) for z in (1.08, 1.16, 1.24)]; B_(M)
    if skirt: loft(M, [ring(a, b, z) for z, a, b in ((0.42, 0.26, 0.20), (0.70, 0.215, 0.16), (0.98, 0.160, 0.112))], FAB(skirt, 0.05), (False, True))
    rod(M, (0, 0, 0.05), (0, 0, 0.98), 0.018, stand, 8); M.lathe([(0.17, 0), (0.17, 0.02), (0.05, 0.05), (0.02, 0.07)], 14, 'z', (0, 0, 0), stand, caps=False); return M
def mirror(w=0.6, h=1.8, fr=WALNUT, z=0.12): M = Mesh(); M.box((-w / 2, -0.03, z), (w / 2, 0, z + h), 0, fr, skip='Y'); M.quad((-w / 2 + 0.04, -0.033, z + 0.04), (w / 2 - 0.04, -0.033, z + 0.04), (w / 2 - 0.04, -0.033, z + h - 0.04), (-w / 2 + 0.04, -0.033, z + h - 0.04), m('#8e9a9c', 0.05, 'smooth', 1)); return M
def curtain(w, h=2.05, col='#5a2a30', z=0.08):
    M = Mesh(); n = max(8, int(w / 0.055)); x = np.linspace(-w / 2, w / 2, n + 1); y = 0.032 * np.sin(np.arange(n + 1) * 1.7); a = np.column_stack([x, y, np.full(n + 1, z)]); b = np.column_stack([x, y * 0.75, np.full(n + 1, z + h)]); sheet(M, np.vstack([a, b]), [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], FAB(col)); rod(M, (-w / 2 - 0.05, 0, z + h + 0.02), (w / 2 + 0.05, 0, z + h + 0.02), 0.014, BRASS, 6); return M
# ------------------------------------------------------------------ machines
def washer(stack=False, col=WHITEL, r=None):
    M = Mesh(); w, d, h = 0.68, 0.70, 0.98
    for k in range(2 if stack else 1):
        z = k * h; M.box((-w / 2, -d / 2, z + 0.02), (w / 2, d / 2, z + h - 0.006), 0.012, col); q = -d / 2; c = (0, q, z + 0.46); M.lathe([(0.235, 0.0), (0.235, -0.03), (0.20, -0.045), (0.175, -0.035), (0.165, -0.012), (0.0, 0.012)], 22, 'y', c, None, caps=False, mats=[CHROME, CHROME, CHROME, CHROME, GLASSD]) ; D(M); M.box((-w / 2 + 0.04, q - 0.008, z + 0.80), (w / 2 - 0.04, q, z + 0.94), 0, GREYL, skip='Y'); M.box((-0.05, q - 0.011, z + 0.83), (0.09, q - 0.008, z + 0.91), 0, GLOW('#8fd0a8'), skip='Y'); M.cyl(0.028, 0.03, 12, (0.20, q - 0.036, z + 0.87), 'y', mat=DARK); M.box((-0.28, q - 0.012, z + 0.83), (-0.12, q - 0.006, z + 0.91), 0, STEEL, skip='Y'); B_(M)
    return M
def arcade(name='screen_a', art='#7a2430', side='#1c2436'):
    """Cabinet 0.66 wide, 0.8 deep"""
    M = Mesh(); P = [(-0.40, 0.0), (0.40, 0.0), (0.40, 1.86), (-0.22, 1.86), (-0.26, 1.66), (-0.10, 1.60), (0.02, 1.12), (-0.34, 1.02), (-0.36, 0.90), (-0.30, 0.86), (-0.30, 0.06), (-0.40, 0.06)]
    for s in (-1, 1): M.prism([(y, z) for y, z in P], 0.02, 'x', (s * 0.33 - (0.02 if s > 0 else 0), 0, 0), m(side, 0.4)); D(M).add([(s * 0.3315, y, z) for y, z in ((0.34, 0.25), (0.34, 1.5), (0.08, 1.5), (-0.2, 0.95), (-0.24, 0.25))][:: -s], [(0, 1, 2, 3, 4)], False, m(art, 0.4)); B_(M)
    f = lambda a, b, mt, x=0.31: M.quad((-x, a[0], a[1]), (x, a[0], a[1]), (x, b[0], b[1]), (-x, b[0], b[1]), mt); f((-0.30, 0.06), (-0.30, 0.86), m(art, 0.45)); f((-0.30, 0.86), (-0.36, 0.90), DARK); f((-0.36, 0.90), (-0.34, 1.02), DARK); f((-0.34, 1.02), (0.02, 1.12), m('#2a2d33', 0.4)); f((0.02, 1.12), (-0.10, 1.60), DARK); f((-0.10, 1.60), (-0.26, 1.66), DARK); f((-0.26, 1.66), (-0.22, 1.86), GLOW('#e8a03a')); M.box((-0.31, 0.38, 0.0), (0.31, 0.40, 1.86), 0, DARK); M.box((-0.31, -0.22, 1.845), (0.31, 0.40, 1.86), 0, DARK)
    n = np.array([0.0, -0.97, -0.24]); a, b = np.array([0.0, 0.004, 1.165]), np.array([0.0, -0.088, 1.555]); q = 0.245; M.add([a + n * 0.012 + (-q, 0, 0), a + n * 0.012 + (q, 0, 0), b + n * 0.012 + (q, 0, 0), b + n * 0.012 + (-q, 0, 0)], [(0, 1, 2, 3)], False, pic(name, glow=True)); D(M); rod(M, (-0.15, -0.20, 1.05), (-0.15, -0.21, 1.14), 0.007, CHROME, 5); M.sphere(0.022, 8, (-0.15, -0.21, 1.15), mat=RED); [M.cyl(0.017, 0.016, 8, (0.04 + 0.065 * i, -0.18 + 0.02 * (i % 2), 1.056 + 0.004 * (i % 2)), mat=GLOW(['#ff5a4a', '#ffd04a', '#5ad0ff', '#7aff8a'][i])) for i in range(4)]; M.box((-0.12, -0.306, 0.45), (0.12, -0.30, 0.72), 0, DARK); [M.box((x - 0.02, -0.312, 0.56), (x + 0.02, -0.305, 0.66), 0, GLOW('#ff7a3a')) for x in (-0.06, 0.06)]; return B_(M)
def treadmill():
    M = Mesh(); M.box((-0.36, -0.85, 0.06), (0.36, 0.85, 0.17), 0.02, DARK); M.box((-0.25, -0.82, 0.17), (0.25, 0.72, 0.178), 0, RUBB); [rods(M, [(s * 0.33, 0.62, 0.15), (s * 0.33, 0.78, 1.15), (s * 0.30, 0.40, 1.02)], 0.026, GREYL, 7) for s in (-1, 1)]; c = Mesh(); c.box((-0.36, -0.10, -0.02), (0.36, 0.10, 0.05), 0.015, DARK); c.quad((-0.17, -0.07, 0.054), (0.17, -0.07, 0.054), (0.17, 0.07, 0.054), (-0.17, 0.07, 0.054), pic('screen_desk', 0, 1, 0.1, 0.55, True)); M.merge(c, rotm('x', 42), (0, 0.76, 1.20)); return M
def bench(r):
    M = Mesh(); rbox(M, 0.28, 1.15, 0.40, 0.47, 0.04, 0.03, LEA('#20262a'), n=2); [M.box((-0.03, y - 0.03, 0.03), (0.03, y + 0.03, 0.40), 0, YELL) or M.box((-0.22, y - 0.03, 0), (0.22, y + 0.03, 0.04), 0, YELL) for y in (-0.45, 0.42)]; [M.box((s * 0.56 - 0.03, 0.42, 0), (s * 0.56 + 0.03, 0.48, 1.12), 0, YELL) for s in (-1, 1)]; M.box((-0.56, 0.42, 0.05), (0.56, 0.48, 0.10), 0, YELL); [M.box((s * 0.56 - 0.035, 0.36, 1.0), (s * 0.56 + 0.035, 0.44, 1.03), 0, STEEL) for s in (-1, 1)]; rod(M, (-0.98, 0.40, 1.06), (0.98, 0.40, 1.06), 0.014, CHROME, 8, True); [M.cyl(R, 0.035, 18, (s * x - (0.035 if s > 0 else 0), 0.40, 1.06), 'x', mat=IRON) for s in (-1, 1) for R, x in ((0.225, 0.78), (0.20, 0.83), (0.13, 0.87))]; return M
def dumbbells(w=1.4):
    M = Mesh(); [M.box((s * w / 2 - 0.03, -0.22, 0), (s * w / 2 + 0.03, 0.22, 0.04), 0, IRON) or M.box((s * w / 2 - 0.02, 0.05, 0.04), (s * w / 2 + 0.02, 0.10, 0.92), 0, IRON) for s in (-1, 1)]
    for k, (z, y) in enumerate(((0.32, -0.10), (0.60, -0.02), (0.88, 0.06))):
        M.box((-w / 2, y - 0.10, z - 0.02), (w / 2, y + 0.10, z), 0, IRON); n = 6 + k; [D(M).cyl(0.075 - 0.008 * k, 0.07, 8, (-w / 2 + (i + 0.5) * w / n - 0.035 + dx, y - 0.0, z + 0.075 - 0.008 * k), 'x', mat=RUBB, smooth=False) for i in range(n) for dx in (-0.055, 0.055)]; B_(M)
    return M
def punchbag(H=3.2): M = Mesh(); M.lathe([(0, 0.62), (0.15, 0.62), (0.175, 0.66), (0.175, 1.72), (0.15, 1.78), (0, 1.78)], 16, 'z', (0, 0, 0), LEA('#3a1f1a'), caps=False); [M.lathe([(0.177, 0), (0.180, 0.01), (0.180, 0.05), (0.177, 0.06)], 16, 'z', (0, 0, z), DARK, caps=False) for z in (0.86, 1.50)]; [rod(M, (0.15 * cos(a), 0.15 * sin(a), 1.77), (0, 0, 2.15), 0.007, STEEL, 4) for a in np.arange(4) * pi / 2]; rod(M, (0, 0, 2.15), (0, 0, H), 0.010, STEEL, 5); return M
# ------------------------------------------------------------------ plants, flowers, fruit
def plant(kind=0, r=None, h=1.2, pot=None):
    M = Mesh(); few = M.__class__ is not _M; r = np.random.default_rng(int(r.integers(1 << 30)) if r is not None else 3); pot = pot or m(['#8a5a40', '#c9c4b8', '#3a4448', '#4a4a48'][r.integers(4)], 0.7); R = 0.17; M.lathe([(R * 0.72, 0), (R, 0.30), (R * 1.04, 0.32), (R * 0.92, 0.32), (R * 0.88, 0.27), (0, 0.27)], 14, 'z', (0, 0, 0), pot, caps=False); g = ['#3b5a2a', '#4a6b32', '#2f4c2a']
    def leaf(p, d, L, w, mt):
        d = np.asarray(d, float); d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1.0)); s /= max(np.linalg.norm(s), 1e-6); u = np.cross(s, d); p = np.asarray(p, float); 
        if not few:                                              # stalk, a blade folded along its rib, widest past the middle, the tip hanging
            V = []; T = ((0.0, 0.05), (0.20, 0.58), (0.50, 1.0), (0.78, 0.72), (1.0, 0.0)); F = []
            for t, k in T: c = p + d * L * (t * 1.05 - 0.10 * t * t) - np.array([0, 0, 0.30 * L * t ** 2.2]); V += [c + s * w * k + u * w * 0.30 * k, c, c - s * w * k + u * w * 0.30 * k]
            for i in range(4): j = 3 * i; F += [(j, j + 3, j + 4, j + 1), (j + 1, j + 4, j + 5, j + 2)] if i < 3 else [(j, j + 4, j + 1), (j + 1, j + 4, j + 2)]
            return sheet(M, V, F, mt, True)
        V = [p, p + d * L * 0.35 + s * w + u * w * 0.25, p + d * L * 0.40 - u * w * 0.05, p + d * L * 0.35 - s * w + u * w * 0.25, p + d * L * 0.9 - np.array([0, 0, 0.22 * L])]; sheet(M, V, [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], mt, False)
    if kind == 0:                                                 # snake plant
        for i in range(5 if few else 13): a = r.uniform(0, 2 * pi); q = r.uniform(0, 0.09); t = r.uniform(0.02, 0.16); L = h * r.uniform(0.45, 0.8); w = r.uniform(0.026, 0.04); p = np.array([q * cos(a), q * sin(a), 0.26]); e = p + np.array([t * cos(a), t * sin(a), 1.0]) * L; s = np.array([-sin(a), cos(a), 0]) * w; sheet(M, [p - s * 0.7, p + s * 0.7, (p + e) / 2 + s, (p + e) / 2 - s, e], [(0, 1, 2, 3), (3, 2, 4)], m(g[i % 3], 0.5, 'smooth', 0, 0.2), False)
    elif kind == 1:                                               # rubber tree
        for k in range(2 if few else 3):
            a = r.uniform(0, 2 * pi); top = np.array([0.10 * cos(a), 0.10 * sin(a), h * r.uniform(0.8, 1.05)]); b = np.array([0.03 * cos(a), 0.03 * sin(a), 0.26]); rod(M, b, top, 0.011, m('#5a4632', 0.8), 5)
            for i in range(0, 9, 3 if few else 1): t = 0.25 + 0.75 * i / 8; q = b + (top - b) * t; an = i * 2.4 + k; leaf(q, (cos(an), sin(an), 0.55), r.uniform(0.18, 0.26), r.uniform(0.045, 0.06), m(['#24402a', '#2f5230', '#3a5e34'][i % 3], 0.3, 'smooth', 0, 0.15))
    else:                                                         # fern / palm
        for i in range(0, 16, 3 if few else 1):
            a = i * 2.399; e = r.uniform(0.3, 1.0); P = bend((0, 0, 0.27), (0.20 * cos(a), 0.20 * sin(a), 0.27 + h * 0.55 * e), (0.46 * cos(a), 0.46 * sin(a), 0.27 + h * 0.30 * e), 5); s = np.array([-sin(a), cos(a), 0]); w = np.array([0.012, 0.055, 0.07, 0.06, 0.035, 0.004]); sheet(M, np.vstack([P - s * w[:, None], P + s * w[:, None]]), [(j, j + 6, j + 7, j + 1) for j in range(5)], m(g[i % 3], 0.6, 'smooth', 0, 0.2), False)
    return M
def bucket(r, cols, h=0.42):
    """A bucket of cut flowers; every head is a small faceted cup, from afar the bunch is one coloured cushion"""
    M = Mesh(); r = np.random.default_rng(int(r.integers(1 << 30))); M.lathe([(0.10, 0), (0.14, 0.32), (0.145, 0.33), (0.13, 0.33), (0.12, 0.27), (0, 0.27)], 10, 'z', (0, 0, 0), STEEL, caps=False); c = cols[r.integers(len(cols))]; mt = m(c, 0.8, 'fabric', 0, 0.25); gr = m('#3f5f2c', 0.7, 'smooth', 0, 0.15)
    if M.__class__ is not _M:                                   # from across the street: green stalks and a handful of heads
        M.lathe([(0.10, 0.30), (0.17, 0.33 + h * 0.45), (0.11, 0.22 + h), (0, 0.24 + h)], 12, 'z', (0, 0, 0), gr, caps=False)
        for i in range(9): a = i * 2.399; q = 0.052 * math.sqrt(i + 0.3); e = np.array([q * cos(a), q * sin(a), 0.27 + h * r.uniform(0.72, 1.0)]); M.add([e + np.array([0.056 * cos(a + 2 * pi * j / 3), 0.056 * sin(a + 2 * pi * j / 3), 0]) for j in range(3)] + [e + (0, 0, 0.05)], [(j, (j + 1) % 3, 3) for j in range(3)], False, mt)
        return M
    dk = m('#%02x%02x%02x' % tuple(int(int(c[k:k + 2], 16) * 0.62) for k in (1, 3, 5)), 0.85, 'fabric', 0, 0.15)
    for i in range(13):                                         # open blooms: outer petals bent back, a cup inside them and a dark heart
        a = i * 2.399; q = 0.036 * math.sqrt(i); p = np.array([q * 0.8 * cos(a), q * 0.8 * sin(a), 0.27]); lean = np.array([cos(a), sin(a), 0]) * min(0.55, q * 4.0); e = np.array([q * 1.6 * cos(a), q * 1.6 * sin(a), 0.27 + h * r.uniform(0.74, 1.0) - q * 0.35]); R = r.uniform(0.034, 0.047); k = 6; t = a
        ax = np.array([0, 0, 1.0]) + lean; ax /= np.linalg.norm(ax); u = np.cross(ax, (0.3, 1, 0)); u /= np.linalg.norm(u); v = np.cross(ax, u)
        ring = lambda q_, z_, o, wob: [e + ax * (z_ + wob * 0.35 * (j % 2)) + (u * cos(t + 2 * pi * (j + o) / k) + v * sin(t + 2 * pi * (j + o) / k)) * q_ * (1 + wob * 9 * (j % 2 - 0.5)) for j in range(k)]
        A_, B__, C__ = ring(R, 0.016, 0, 0.012), ring(R * 0.80, 0.043, 0.5, 0.006), ring(R * 0.42, 0.034, 0, 0.0)
        M.add([e - ax * 0.014] + A_ + B__, [(0, 1 + (j + 1) % k, 1 + j) for j in range(k)] + [f for j in range(k) for f in ((1 + j, 1 + (j + 1) % k, 1 + k + j), (1 + (j + 1) % k, 1 + k + (j + 1) % k, 1 + k + j))], True, mt)
        M.add(B__ + C__ + [e + ax * 0.016], [f for j in range(k) for f in ((j, (j + 1) % k, k + (j + 1) % k), (j, k + (j + 1) % k, k + j), (k + j, k + (j + 1) % k, 2 * k))], True, dk)
        s_ = np.array([-sin(a), cos(a), 0]) * 0.004; sheet(M, [p - s_, p + s_, e + s_, e - s_], [(0, 1, 2, 3)], gr)
        if i % 2: o_ = np.array([cos(a + 0.7), sin(a + 0.7), 0]); f_ = p + (e - p) * 0.62; g_ = np.array([-sin(a + 0.7), cos(a + 0.7), 0]) * 0.020; sheet(M, [f_, f_ + o_ * 0.045 + g_ + (0, 0, 0.030), f_ + o_ * 0.105 + (0, 0, 0.034), f_ + o_ * 0.045 - g_ + (0, 0, 0.030)], [(0, 1, 2, 3)], gr)
    return M
def crate(r, col, w=0.52, d=0.36, h=0.16, R=0.038, tilt=0.0):
    """Wooden box of fruit"""
    M = Mesh(); [M.box(a, b, 0, PINEW) for a, b in (((-w / 2, -d / 2, 0), (w / 2, -d / 2 + 0.012, h)), ((-w / 2, d / 2 - 0.012, 0), (w / 2, d / 2, h)), ((-w / 2, -d / 2, 0), (-w / 2 + 0.012, d / 2, h)), ((w / 2 - 0.012, -d / 2, 0), (w / 2, d / 2, h)))]; M.box((-w / 2 + 0.012, -d / 2 + 0.012, 0), (w / 2 - 0.012, d / 2 - 0.012, h - 0.05), 0, m('#5a4a30', 0.9)); nx, ny = int((w - 0.03) / (2 * R)), int((d - 0.03) / (2 * R)); f = Mat(col, 0.42, 0, 'smooth', 0, 0.22)
    for i in range(nx):
        for j in range(ny): M.sphere(R * r.uniform(0.92, 1.08), 7, (-w / 2 + 0.02 + (i + 0.5) * (w - 0.04) / nx, -d / 2 + 0.02 + (j + 0.5) * (d - 0.04) / ny, h - 0.03 + r.uniform(-0.008, 0.012)), mat=f, half=True)
    return M if not tilt else M.xform(rotm('x', tilt))
# ------------------------------------------------------------------ living
def bed(w=1.4, L=2.0, cover='#4a5b66', wood=WALNUT):
    M = Mesh(); M.box((-w / 2 - 0.04, -L / 2, 0.08), (w / 2 + 0.04, L / 2, 0.26), 0.01, wood); rbox(M, w, L - 0.04, 0.26, 0.46, 0.06, 0.04, FAB('#cfc9bb'), n=2); rbox(M, w + 0.06, L * 0.66, 0.30, 0.52, 0.06, 0.05, FAB(cover), (0, -L * 0.16), n=3); M.box((-w / 2 - 0.05, L / 2 - 0.03, 0.08), (w / 2 + 0.05, L / 2 + 0.04, 1.02), 0.012, wood); [rbox(M, 0.60, 0.36, 0.45, 0.58, 0.10, 0.055, FAB('#ddd8cc'), (x, L / 2 - 0.28), n=3) for x in ((-w / 4, w / 4) if w > 1.2 else (0,))]; return M
def tvset(name='screen_match', w=1.1, z=0.55, stand=True):
    M = Mesh(); h = w * 0.57; stand and M.box((-w * 0.62, -0.20, 0.06), (w * 0.62, 0.20, z - 0.03), 0.008, WALNUT); stand and [D(M).box((-w * 0.60 + i * w * 0.40, -0.21, 0.10), (-w * 0.60 + (i + 1) * w * 0.40 - 0.01, -0.20, z - 0.07), 0, EBONY) for i in range(3)]; B_(M).box((-w / 2, -0.03, z + 0.03), (w / 2, 0.02, z + 0.03 + h), 0, DARK); M.quad((-w / 2 + 0.015, -0.032, z + 0.045), (w / 2 - 0.015, -0.032, z + 0.045), (w / 2 - 0.015, -0.032, z + 0.015 + h), (-w / 2 + 0.015, -0.032, z + 0.015 + h), pic(name, 0, 1, 0.05, 0.75, True)); stand and M.box((-0.18, -0.08, z - 0.03), (0.18, 0.10, z + 0.03), 0, DARK); return M
def kitchen(w=2.4, r=None, front=m('#6c7a72', 0.5), top=OAKW):
    M = Mesh(); d = 0.60; n = max(2, round(w / 0.6)); q = w / n; M.box((-w / 2, -d + 0.06, 0), (w / 2, 0, 0.10), 0, DARK, skip='zY'); M.box((-w / 2, -d, 0.10), (w / 2, 0, 0.88), 0, front, skip='Y'); M.box((-w / 2 - 0.01, -d - 0.02, 0.88), (w / 2 + 0.01, 0, 0.92), 0.006, top); M.box((-w / 2, -0.35, 1.45), (w / 2 - q, 0, 2.15), 0, front, skip='Y'); D(M)
    for i in range(n): x = -w / 2 + i * q; M.box((x + 0.008, -d - 0.012, 0.115), (x + q - 0.008, -d, 0.87), 0, front, skip='Y'); M.box((x + q / 2 - 0.07, -d - 0.03, 0.80), (x + q / 2 + 0.07, -d - 0.018, 0.815), 0, BRASS); i < n - 1 and (M.box((x + 0.008, -0.362, 1.455), (x + q - 0.008, -0.35, 2.145), 0, front, skip='Y'), M.box((x + q / 2 - 0.07, -0.378, 1.50), (x + q / 2 + 0.07, -0.366, 1.515), 0, BRASS))
    B_(M); M.quad((-w / 2, -0.008, 0.92), (w / 2, -0.008, 0.92), (w / 2, -0.008, 1.45), (-w / 2, -0.008, 1.45), Mat('#d5d0c4', 0.25, 0, 'brick')); x = w / 2 - q / 2; M.box((x - q / 2 + 0.01, -d - 0.02, 0.12), (x + q / 2 - 0.01, -d, 0.87), 0, STEEL); D(M).box((x - q / 2 + 0.05, -d - 0.024, 0.30), (x + q / 2 - 0.05, -d - 0.02, 0.66), 0, GLASSD); [M.cyl(0.085, 0.006, 16, (x + a, -0.30 + b, 0.92), mat=DARK) for a in (-0.13, 0.13) for b in (-0.12, 0.12)]; sx = -w / 2 + q * 1.5; M.box((sx - 0.24, -0.48, 0.921), (sx + 0.24, -0.12, 0.924), 0, STEEL); rods(M, [(sx, -0.08, 0.92), (sx, -0.08, 1.18), (sx, -0.16, 1.24), (sx, -0.24, 1.20)], 0.012, CHROME, 6); M.lathe([(0.075, 0), (0.085, 0.12), (0.07, 0.17), (0.02, 0.19)], 12, 'z', (x - 0.13, -0.18, 0.926), RED); B_(M); return M
def wardrobe(w=1.3, h=2.1, wood=OAKW): M = Mesh(); M.box((-w / 2, -0.56, 0.05), (w / 2, 0, h), 0.008, wood); n = round(w / 0.5); D(M); [M.box((-w / 2 + i * w / n + 0.01, -0.575, 0.10), (-w / 2 + (i + 1) * w / n - 0.01, -0.56, h - 0.05), 0, wood, skip='Y') for i in range(n)]; [M.box((-w / 2 + (i + (0.90 if i % 2 == 0 else 0.10)) * w / n - 0.008, -0.60, 0.95), (-w / 2 + (i + (0.90 if i % 2 == 0 else 0.10)) * w / n + 0.008, -0.575, 1.15), 0, BRASS) for i in range(n)]; return B_(M)
def books(w, h, r, wood=WALNUT, d=0.30, rows=None, fill=('books', 'books_b')): n = rows or max(2, round((h - 0.1) / 0.36)); return shelf(w, [fill[r.integers(len(fill))] for _ in range(n)], r, h, d, wood, EBONY if wood is not OAKW else WALNUT, 0.08, wood, False)
def bins(w, r, wood=OAKW, name='records', h=0.92):
    """Waist-high boxes full of records, tilted towards the browser"""
    M = Mesh(); n = max(1, round(w / 0.42)); q = w / n; M.box((-w / 2, -0.34, 0.0), (w / 2, 0.34, 0.60), 0, wood, skip='z'); [M.box(a, b, 0, wood) for a, b in (((-w / 2, -0.36, 0.60), (w / 2, -0.34, h - 0.14)), ((-w / 2, 0.34, 0.60), (w / 2, 0.36, h + 0.08)))]; [M.box((-w / 2 + i * q - 0.008, -0.34, 0.60), (-w / 2 + i * q + 0.008, 0.34, h - 0.02), 0, wood) for i in range(n + 1)]
    for i in range(n):
        x = -w / 2 + (i + 0.5) * q
        for k in range(5):
            y = -0.28 + k * 0.125; s = r.uniform(0, 0.8); t = Mesh(); t.quad((-q / 2 + 0.02, 0, 0), (q / 2 - 0.02, 0, 0), (q / 2 - 0.02, 0, 0.29), (-q / 2 + 0.02, 0, 0.29), pic(name, s, s + 0.185)); t.box((-q / 2 + 0.02, 0.002, 0), (q / 2 - 0.02, 0.085, 0.288), 0, PAPERM, skip='yz'); D(M) if k in (1, 3) else B_(M); M._t and t.tag.__setitem__(slice(None), ['d'] * len(t.tag)); M.merge(t, rotm('x', -12), (x, y, 0.62))
    return B_(M)
def cooler_water(): M = Mesh(); rbox(M, 0.32, 0.32, 0, 1.0, 0.03, 0.015, WHITEL, n=2); M.lathe([(0.10, 0), (0.135, 0.04), (0.135, 0.32), (0.10, 0.36), (0, 0.37)], 14, 'z', (0, 0, 1.0), m('#6fa3b8', 0.08), caps=False); D(M).box((-0.08, -0.175, 0.62), (0.08, -0.16, 0.82), 0, DARK); [M.box((x - 0.015, -0.20, 0.72), (x + 0.015, -0.17, 0.76), 0, [BLUE, RED][x > 0]) for x in (-0.04, 0.04)]; return B_(M)
def atm(): M = Mesh(); rbox(M, 0.62, 0.55, 0, 1.55, 0.03, 0.02, BLUE, n=2); M.quad((-0.24, -0.278, 1.30), (0.24, -0.278, 1.30), (0.24, -0.278, 1.50), (-0.24, -0.278, 1.50), pic('sign_atm', glow=True)); M.quad((-0.17, -0.278, 1.02), (0.17, -0.278, 1.02), (0.17, -0.278, 1.26), (-0.17, -0.278, 1.26), pic('screen_till', 0, 1, 0, 0.6, True)); M.box((-0.25, -0.40, 0.90), (0.25, -0.27, 0.95), 0.01, STEEL); D(M); [M.box((-0.09 + 0.05 * i, -0.38 + 0.03 * j, 0.95), (-0.055 + 0.05 * i, -0.36 + 0.03 * j, 0.956), 0, WHITEL) for i in range(4) for j in range(3)]; return B_(M)
def rope(p, q): M = Mesh(); [M.lathe([(0.15, 0), (0.15, 0.015), (0.03, 0.04), (0.022, 0.06), (0.022, 0.92), (0.035, 0.95), (0, 0.99)], 12, 'z', (*c, 0), BRASS, caps=False) for c in (p, q)]; a, b = np.array([*p, 0.86]), np.array([*q, 0.86]); rods(M, bend(a, (a + b) / 2 - (0, 0, 0.30), b, 8), 0.018, FAB('#6a1f24'), 6); return M
def picture(name, w=0.5, h=0.62, fr=DARK): M = Mesh(); M.box((-w / 2 - 0.02, -0.025, -0.02), (w / 2 + 0.02, 0, h + 0.02), 0, fr, skip='Y'); return panel(M, name, 0, 0, w, h, -0.027)
def door_(col=m('#5d6a66', 0.5), sign='sign_staff', w=0.92, h=2.1):
    M = Mesh(); f = WHITEL; [M.box(a, b, 0, f, skip='Y') for a, b in (((-w / 2 - 0.08, -0.03, 0), (-w / 2, 0, h + 0.08)), ((w / 2, -0.03, 0), (w / 2 + 0.08, 0, h + 0.08)), ((-w / 2, -0.03, h), (w / 2, 0, h + 0.08)))]; M.quad((-w / 2, -0.004, 0), (w / 2, -0.004, 0), (w / 2, -0.004, h), (-w / 2, -0.004, h), col); D(M); M.sphere(0.028, 8, (w / 2 - 0.08, -0.05, 1.02), mat=BRASS); M.box((-w / 2 + 0.06, -0.008, 0.05), (w / 2 - 0.06, -0.004, 0.28), 0, STEEL, skip='Y'); B_(M); sign and panel(M, sign, 0, 1.50, 0.30, 0.15, -0.008); return M
def exitsign(): M = Mesh(); M.box((-0.17, -0.04, 0), (0.17, 0, 0.17), 0, WHITEL); return panel(M, 'sign_exit', 0, 0.01, 0.30, 0.15, -0.042, glow=True)
def paints(w, r): return shelf(w, ['paint', 'paint', 'paint', 'paint', 'soaps'], r, 2.1, 0.42, GREYL)
def pegboard(w, r, h=1.5):
    """Tools on a perforated wall"""
    import garage_in as G
    M = Mesh(); M.box((-w / 2, -0.03, 0), (w / 2, 0, h), 0, OAKW, skip='Y'); yb = -0.032; D(M); n = int(w / 0.16)
    for i in range(n):
        x = -w / 2 + 0.10 + i * (w - 0.14) / n; k = i % 7; z = h - 0.10
        G.spanner(M, x, yb, z, 0.30 - 0.012 * (i % 5), 0.026) if k in (0, 1, 2) else G.hammer(M, x, yb, z, 0.32) if k == 3 else G.pliers(M, x, yb, z, [RED, BLUE, YELL][i % 3]) if k == 4 else G.driver(M, x, yb, z, 0.16, [RED, YELL, BLUE][i % 3])
        k2 = (i * 3) % 5; z = h - 0.68; G.driver(M, x, yb, z, 0.14, [BLUE, RED, YELL][i % 3]) if k2 < 2 else G.pliers(M, x, yb, z, [YELL, RED, BLUE][i % 3]) if k2 == 2 else M.lathe([(0.045, 0), (0.075, 0), (0.075, 0.03), (0.045, 0.03)], 12, 'y', (x, yb - 0.03, z - 0.08), [RUBB, YELL, ORNG][i % 3], caps=False) if k2 == 3 else G.hammer(M, x, yb, z, 0.28)
    return B_(M)
def tyres(n=4, r=0.32):
    M = Mesh()
    for i in range(n): w = 0.20; M.lathe([(r * 0.62, 0.01), (r * 0.88, 0), (r, w * 0.2), (r, w * 0.8), (r * 0.88, w), (r * 0.62, w - 0.01)], 18, 'z', (0.01 * (i % 2), 0.012 * ((i * 2) % 3), i * w), RUBB, caps=False)
    return M
# ------------------------------------------------------------------ light fittings: (mesh, lamp) with the lamp at the fitting
def pendant(z, H, col=EBONY, R=0.17, k=1.5, warm=(1.0, 0.74, 0.46), style='cone'):
    M = Mesh(); rod(M, (0, 0, z + 0.2), (0, 0, H), 0.005, DARK, 4)
    if style == 'cone': M.lathe([(0.03, 0.22), (0.045, 0.16), (R, 0.02), (R, 0)], 18, 'z', (0, 0, z), col, caps=False); M.lathe([(R * 0.97, 0.002), (0.045, 0.15), (0, 0.15)], 18, 'z', (0, 0, z), WHITEL, caps=False); M.sphere(0.036, 8, (0, 0, z + 0.045), mat=BULB)
    else: M.lathe([(0.02, R * 2 + 0.03), (0.03, R * 2)] + [(R * math.sin(t), R + R * math.cos(t)) for t in np.linspace(0.35, math.pi * 0.96, 9)] + [(0, 0)], 20, 'z', (0, 0, z), GLOW('#f6d8a4'), caps=False)
    return M, dict(p=(0, 0, z + (0.03 if style == 'cone' else -0.02)), k=k, kind='cone' if style == 'cone' else 'bulb', col=warm, r=0.05 if style == 'cone' else R * 0.8)
def ledpanel(H, w=1.16, d=0.56, k=2.6, col=(1.0, 0.95, 0.86)): M = Mesh(); M.box((-w / 2 - 0.02, -d / 2 - 0.02, H - 0.022), (w / 2 + 0.02, d / 2 + 0.02, H - 0.001), 0, WHITEL, skip='Z'); M.quad((-w / 2, d / 2, H - 0.024), (w / 2, d / 2, H - 0.024), (w / 2, -d / 2, H - 0.024), (-w / 2, -d / 2, H - 0.024), TUBE); return M, dict(p=(-w * 0.35, 0, H - 0.05), to=(w * 0.35, 0, H - 0.05), k=k, kind='tube', col=col, r=0.22)
def spot(H, col=DARK, k=1.15, warm=(1.0, 0.80, 0.55)): M = Mesh(); M.cyl(0.05, 0.13, 10, (0, 0, H - 0.20), mat=col); M.cyl(0.040, 0.004, 10, (0, 0, H - 0.206), mat=BULB); rod(M, (0, 0, H - 0.08), (0, 0, H), 0.012, col, 5); return M, dict(p=(0, 0, H - 0.23), k=k, kind='cone', col=warm, r=0.04)
def neon(name, w=0.7, h=0.35): M = Mesh(); M.box((-w / 2, 0.0, 0), (w / 2, 0.02, h), 0, DARK); return panel(M, name, 0, 0, w, h, -0.003, glow=True)
def ownglass(M): return getattr(M, 'glass', None)
