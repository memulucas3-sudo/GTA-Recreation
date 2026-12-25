"""MV Calder Rose, a 150 m coaster: shaped hull with her name on it, holds, deck cranes, an accommodation block whose stairs
can be climbed all the way up, lifeboats, funnel, mast, and a lamplit wheelhouse that opens onto both bridge wings."""
from specials2 import *
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import functools, mapbox_earcut, indoors
WHT = Mat('#b5b0a3', 0.5, 0, 'paintworn'); WHT2 = Mat('#a5a094', 0.55, 0, 'paintworn'); ORG = Mat('#a3502a', 0.38, 0, 'plastic'); NAME = Mat('#b9b4a5', 0.5, 0, 'smooth'); LINO = Mat('#4c5a50', 0.55, 0, 'smooth'); PANEL = Mat('#b9b39f', 0.6, 0, 'smooth'); CONS = Mat('#2c3133', 0.45, 0, 'plastic'); SCRG = Mat('#3c7466', 0.2, 0, 'smooth', 1); SCRA = Mat('#a37a3c', 0.2, 0, 'smooth', 1); WOOD = Mat('#6a4427', 0.45, 0, 'grain'); LAMPW = Mat('#ffd9a0', 0.4, 0, 'smooth', 1); ROPE = Mat('#8f8468', 0.9, 0, 'fabric'); GRN = Mat('#22c070', 0.3, 0, 'smooth', 1); RUSTY = Mat('#6b4630', 0.8, 0, 'rust'); SEATB = Mat('#23282c', 0.6, 0, 'leather'); PAPR = Mat('#d9d3bd', 0.85, 0, 'smooth')
class _Pen(BasePen):
    def __init__(s, gs): super().__init__(gs); s.R = []
    def _moveTo(s, p): s.R.append([p])
    def _lineTo(s, p): s.R[-1].append(p)
    def _curveToOne(s, a, b, c): p = s.R[-1][-1]; s.R[-1] += [tuple((1 - t) ** 3 * p[k] + 3 * t * (1 - t) ** 2 * a[k] + 3 * t * t * (1 - t) * b[k] + t ** 3 * c[k] for k in (0, 1)) for t in (0.34, 0.67, 1)]
    def _qCurveToOne(s, a, c): p = s.R[-1][-1]; s.R[-1] += [tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * a[k] + t * t * c[k] for k in (0, 1)) for t in (0.5, 1)]
@functools.lru_cache(None)
def _font(n): f = TTFont('/home/user/saltline/tools/fonts/' + n); return f, f.getGlyphSet(), f.getBestCmap()
def letters(M, text, h, fn, mat=NAME, font='BarlowCondensed-Bold.ttf', gap=0.06, mid=True):
    """Flat lettering, cap height h; fn(u, v) places text coordinates (metres, u to the right) in the mesh."""
    f, gs, cm = _font(font); cap = f['OS/2'].sCapHeight or 700; k = h / cap; x = 0.0; G = []
    for c in text:
        n = cm[ord(c)]; p = _Pen(gs); gs[n].draw(p); R = [sg.Polygon(r).buffer(0) for r in p.R if len(r) > 3]; q = functools.reduce(lambda a, b: a.symmetric_difference(b), R) if R else None
        if q is not None and not q.is_empty: G.append((x, q))
        x += gs[n].width * k + gap * h
    w = x - gap * h; o = -w / 2 if mid else 0.0
    for x0, q in G:
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type != 'Polygon' or g.is_empty: continue
            g = sg.polygon.orient(g, 1); rings = [np.array(r.coords)[:-1] for r in [g.exterior, *g.interiors]]; V = np.vstack(rings); T = mapbox_earcut.triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3); P = [fn(o + x0 + a * k, b * k) for a, b in V]
            a, b, c = (np.array(P[i], float) for i in T[0]); va, vb, vc = V[T[0][0]], V[T[0][1]], V[T[0][2]]; ccw = (vb - va)[0] * (vc - va)[1] - (vb - va)[1] * (vc - va)[0] > 0; M.add(P, [tuple(t) if ccw else tuple(t[::-1]) for t in T], False, mat)
    return w
def both(o, V):
    """A thin plate nobody gets through from either side"""
    n = np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0])); n = n if np.any(n) else np.cross(np.subtract(V[2], V[0]), np.subtract(V[3], V[0])); o.solid(V, n); o.solid(V, -n)
def ship(o_at, x, z0, z1, y0=0.0):
    L_ = z1 - z0; zc = (z0 + z1) / 2; o = o_at(x + 20, zc); S = Site(o, (x, zc), y0, 0.0); M = S.M; half = L_ / 2; bw = 11.5; dk = 7.6; A = -half + 6; F = A + 13.0; r = np.random.default_rng(41)
    # ---------------------------------------------------------------- hull: rounded stern, straight middle, flared bow
    def hw_(yy, z):
        d = yy + half; t = d / L_; u = np.clip((t - 0.74) / 0.26, 0, 1); low = np.clip((z + 3.5) / 9.0, 0, 1); k = np.clip(1 - d / 4.0, 0, 1); st = np.clip(1 - t / 0.11, 0, 1)
        f = (1 - u ** 2.3) * (1 - st ** 1.6 * (0.16 + 0.60 * (1 - low))) * math.sqrt(1 - 0.55 * k * k); fl = 0.70 + 0.30 * np.clip((z + 2) / 9.0, 0, 1); return bw * max(f, 0.012) * (1 - (1 - fl) * min(1.0, u * 1.6)) * (1 - 0.05 * np.clip(-z / 3.5, 0, 1))
    def off(yy, z): d = yy + half; t = d / L_; return 6.0 * np.clip((z + 3) / 13, 0, 1) * np.clip((t - 0.80) / 0.20, 0, 1) - 1.8 * np.clip((z + 1) / 8, 0, 1) * np.clip(1 - d / 4.0, 0, 1)
    ys = np.concatenate([-half + np.array([0, 0.5, 1.1, 1.9, 2.8, 4.0, 6.0, 9.0, 13.0, 18.0, 24.1, 25.6]), np.linspace(-half + 26, half - 42, 7), half - np.array([36, 31, 26.5, 22.5, 19, 17, 14.5, 12, 9.5, 7.2, 5.2, 3.4, 1.9, 0.8, 0.0])]); n = len(ys); gate = 10             # the strip with the opening for the gangway, on the quay side
    lv = [(-3.5, BOOT), (0.75, BOOT), (0.98, NAME), (2.6, HULL), (5.0, HULL), (dk, HULL), (dk + 1.1, HULL)]; k = len(lv) * 2; V = [(s * hw_(yy, z), yy + off(yy, z), z) for yy in ys for z, _ in lv for s in (-1, 1)]
    for i in range(n - 1):
        for j in range(len(lv) - 1):
            for s in ((0,) if i == gate and j == len(lv) - 2 else (0, 1)): a, b = i * k + j * 2 + s, (i + 1) * k + j * 2 + s; f = (a, b, b + 2, a + 2); M.add([V[q] for q in f], [(0, 1, 2, 3)] if s else [(3, 2, 1, 0)], j < len(lv) - 2, lv[j + 1][1]); j == len(lv) - 2 and M.add([V[q] for q in f], [(3, 2, 1, 0)] if s else [(0, 1, 2, 3)], False, WHT)
        for s in ((0,) if i == gate else (0, 1)): p, q = np.array(V[i * k + (len(lv) - 1) * 2 + s]), np.array(V[(i + 1) * k + (len(lv) - 1) * 2 + s]); beam(M, p, q, 0.22, WHT, 0.09)      # capping rail
    for j in range(len(lv) - 1): b = j * 2; M.add([V[b], V[b + 1], V[b + 3], V[b + 2]], [(0, 1, 2, 3)], False, lv[j + 1][1]); j == len(lv) - 2 and M.add([V[b], V[b + 1], V[b + 3], V[b + 2]], [(3, 2, 1, 0)], False, WHT)
    e_ = (len(lv) - 2) * 2
    for i in range(n - 1): a = i * k + e_; b = a + k; M.add([V[a], V[a + 1], V[b + 1], V[b]], [(0, 1, 2, 3)], False, DECK); o.solid([S.w(*V[q]) for q in (a, a + 1, b + 1, b)], (0, 1, 0)); [both(o, [S.w(*V[q]) for q in ((i * k + s, (i + 1) * k + s, b + s, a + s) if s and i == gate else (i * k + s, (i + 1) * k + s, b + 2 + s, a + 2 + s))]) for s in (0, 1)]
    both(o, [S.w(*V[q]) for q in (0, 1, e_ + 3, e_ + 2)])
    hull = lambda s, e=0.03: (lambda u, v, y1, zz: (s * (hw_(y1 + s * u, zz + v) + e), y1 + s * u + off(y1 + s * u, zz + v), zz + v))
    for s in (-1, 1):
        g = hull(s, 0.05); letters(M, 'CALDER ROSE', 1.15, lambda u, v: g(u, v, half - 27.0, 5.35)); s > 0 and letters(M, 'PELL MARITIME', 2.3, lambda u, v: g(u, v, 6.0, 3.6), Mat('#aab2b0', 0.55, 0, 'paintworn'), gap=0.16)
        for yy in (-half + 9.0, 0.0, half - 24.0):
            for q in range(9): z_ = 1.2 + q * 0.4; w_ = 0.16 if q % 2 else 0.28; X = lambda e, h_: (s * (hw_(yy, z_ + h_) + 0.03), yy + off(yy, 1.2) - e, z_ + h_); M.add([X(w_, 0), X(0, 0), X(0, 0.08), X(w_, 0.08)], [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], False, NAME)
        P = [(s * (hw_(yy, 6.7) + 0.06), yy + off(yy, 6.7), 6.7) for yy in ys[4:] if yy < half - 33]; M.tube(P, 0.13, 5, BLK_)                                                                  # rubbing strake
        for yy in np.arange(A + 1.5, F, 2.2): c = (s * (hw_(yy, 5.6) + 0.02), yy, 5.6); M.lathe([(0.23, -0.02), (0.22, 0.035), (0.16, 0.012), (0, 0.012)], 9, 'x', c, ST, caps=False) if s > 0 else M.lathe([(0, -0.012), (0.16, -0.012), (0.22, -0.035), (0.23, 0.02)], 9, 'x', c, ST, caps=False)
        ay = half - 13.0; ax = s * (hw_(ay, 5.4) + 0.12); q = Mesh(); q.lathe([(0.55, 0), (0.62, 0.1), (0.36, 0.22)], 14, 'x', (0, 0, 0.9), RUSTY, caps=False); q.box((-0.05, -0.11, -1.0), (0.13, 0.11, 0.9), 0.02, ST); q.box((-0.10, -0.95, -1.15), (0.16, 0.95, -0.90), 0.05, ST); [q.box((-0.04, e * 0.98 - 0.16, -1.15), (0.12, e * 0.98 + 0.16, -0.25), 0.05, ST) for e in (-1, 1)]; M.merge(q, None if s > 0 else rotm('z', 180), (ax, ay + off(ay, 5.4), 5.4))
    yb = ys[0]; letters(M, 'CALDER ROSE', 0.95, lambda u, v: (u, yb + off(yb, 5.6 + v) - 0.04, 5.6 + v)); letters(M, 'PORT MAREN', 0.62, lambda u, v: (u, yb + off(yb, 4.45 + v) - 0.04, 4.45 + v))
    # ---------------------------------------------------------------- forecastle
    y1 = half - 17.0; fz = dk + 2.3; bi = [i for i, v in enumerate(ys) if v >= y1 - 0.01]; W_ = lambda yy, z: (hw_(yy, z), yy + off(yy, z)); wb = hw_(y1, dk)
    for i, j in zip(bi, bi[1:]):
        for s in (-1, 1):
            for za, zb_, m in ((dk + 1.1, fz, HULL), (fz, fz + 1.0, HULL)): p = [(s * W_(ys[a], z)[0], W_(ys[a], z)[1], z) for a, z in ((i, za), (j, za), (j, zb_), (i, zb_))]; M.add(p, [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], True, m); zb_ > fz + 0.5 and (M.add(p, [(3, 2, 1, 0)] if s > 0 else [(0, 1, 2, 3)], False, WHT), both(o, [S.w(*q) for q in p]), beam(M, p[3], p[2], 0.2, WHT, 0.08))
        d = [(s * W_(ys[a], fz)[0], W_(ys[a], fz)[1], fz) for a, s in ((i, -1), (i, 1), (j, 1), (j, -1))]; M.add(d, [(0, 1, 2, 3)], False, DECK); o.solid([S.w(*q) for q in d], (0, 1, 0))
    S.box((-wb, y1 - 0.1, dk), (wb, y1, fz), WHT); [door_(M, (s_ * 3.2, y1 - 0.1, dk), 'y', -1) for s_ in (-1, 1)]; rails(S, [(-wb + 3.7, y1 + 0.06, fz), (wb - 3.7, y1 + 0.06, fz)], 1.05, WHT)
    [stairs(S, (s_ * (wb - 2.9), y1 - 3.5, dk), (s_ * (wb - 2.9), y1 - 0.05, fz), 1.2) for s_ in (-1, 1)]
    for s in (-1, 1): M.lathe([(0.55, -0.9), (0.55, -0.8), (0.3, -0.76), (0.3, 0.1), (0.55, 0.14), (0.55, 0.24)], 14, 'x', (s * 1.6, half - 12.0, fz + 0.75), ST); M.box((s * 1.6 - 0.95, half - 12.7, fz), (s * 1.6 + 0.35, half - 11.3, fz + 0.32), 0.03, OR); rods_(M, [(s * 1.6, half - 11.5, fz + 0.95), (s * 2.0, half - 9.6, fz + 0.12)], 0.08, RUSTY); [bollard2(M, (s * (hw_(yy, fz) - 1.3), yy + off(yy, fz), fz)) for yy in (half - 14.5, half - 8.0)]
    M.lathe([(0.24, 0), (0.12, 9.0)], 10, mat=WHT, at=(0, half - 9.6, fz)); M.box((-1.1, half - 9.72, fz + 6.6), (1.1, half - 9.48, fz + 6.72), 0.02, WHT); M.sphere(0.16, 8, (0, half - 9.6, fz + 9.1), mat=LAMPW); [M.box((s * 0.9 - 0.16, half - 9.8, fz + 6.72), (s * 0.9 + 0.16, half - 9.5, fz + 7.0), 0.03, GLW) for s in (-1, 1)]
    # ---------------------------------------------------------------- holds, deck gear
    for q in range(4):
        ya = A + 18 + q * 21.0
        if ya + 18 >= half - 12: continue
        S.box((-7.4, ya, dk), (7.4, ya + 18, dk + 1.0), NAVY, 0.03); M.box((-7.52, ya - 0.12, dk + 0.62), (7.52, ya + 18.12, dk + 0.74), 0, ST)
        for t in range(1, 4): M.box((-7.42, ya + t * 4.5 - 0.05, dk + 0.99), (7.42, ya + t * 4.5 + 0.05, dk + 1.012), 0, ST)
        for t in np.arange(1.1, 18, 2.6): [M.box((s * 7.4 - 0.10, ya + t - 0.05, dk), (s * 7.4 + 0.10, ya + t + 0.05, dk + 0.95), 0, NAVY) for s in (-1, 1)]
        [M.lathe([(0.22, 0), (0.22, 0.9), (0.46, 0.95), (0.46, 1.15), (0.2, 1.32), (0, 1.34)], 12, mat=WHT2, at=(s * 9.7, ya - 1.4, dk)) for s in (-1, 1)]
    for s in (-1, 1): [M.tube([(s * e, F + 1.0, dk + 0.34 + h_), (s * e, half - 22, dk + 0.34 + h_)], 0.07, 6, m) for e, h_, m in ((7.95, 0, GV), (8.2, 0.0, RD))]; [M.box((s * 7.8 - (0 if s > 0 else 0.55), yy - 0.05, dk), (s * 7.8 + (0.55 if s > 0 else 0), yy + 0.05, dk + 0.30), 0, ST) for yy in np.arange(F + 3, half - 23, 6.0)]
    yb_ = np.arange(-half + 21, half - 26, 17); [bollard2(M, (s * 10.4, yy, dk)) for s in (-1, 1) for yy in yb_]
    for cy in (A + 26.0, A + 64.0): deckcrane(S, -8.75, cy, dk)
    for (dy, qy), sag in zip(((-half + 16, -half + 4), (-half + 21, -half + 34), (yb_[3], yb_[3] - 9), (yb_[4], yb_[4] + 9), (half - 14.5, half - 24), (half - 8, half + 6)), (0.5, 0.4, 0.3, 0.3, 0.4, 0.7)):      # mooring lines to the quay
        z_ = fz + 0.35 if dy > y1 else dk + 0.4; a = np.array([hw_(dy, z_) - 0.9, dy + off(dy, z_), z_]); b = np.array([15.2, qy, 3.75]); m_ = np.array([hw_(dy, z_) + 0.05, (a[1] * 0.85 + b[1] * 0.15), z_ + 0.72 if dy > y1 else dk + 1.12]); M.tube([a, m_] + [m_ + (b - m_) * t - np.array([0, 0, sag * 4 * t * (1 - t)]) for t in (0.25, 0.5, 0.75, 1)], 0.045, 5, ROPE); M.lathe([(0.30, 0), (0.24, 0.10), (0.20, 0.42), (0.34, 0.50), (0.32, 0.62), (0, 0.66)], 12, mat=ST, at=(b[0], b[1], 3.35))
    [M.lathe([(0.30, -0.16), (0.54, -0.15), (0.54, 0.15), (0.30, 0.16)], 11, 'x', (12.45, yy, 2.2), RB, caps=False) for yy in np.arange(-half + 12, half - 34, 9.0)]
    # ---------------------------------------------------------------- accommodation: four decks, galleries and stairs on both sides
    BK = [A + 1.0, A + 2.2, A + 3.0, A + 3.0]; gw = 10.9; H_ = 2.7; tz = dk + 4 * H_; ya, yb2 = A + 8.0, A + 11.9        # stair opening in every gallery
    for i in range(4):
        z = dk + i * H_; S.box((-9.0, BK[i], z), (9.0, F, z + H_ - 0.14), WHT, 0.0); zt = z + H_
        S.box((-9.0, BK[i] - (0.35 if i == 3 else 0.0) - 0.05, zt - 0.14), (9.0, F + 0.32, zt), WHT2, 0.0)
        for s in (-1, 1):                                    # gallery plates around the stair opening
            for a, b in (((9.0, A + 2.4), (gw, ya)), ((9.0, yb2), (gw, F + 0.32)), ((9.0, ya), (9.88, yb2))): S.box((s * a[0], a[1], zt - 0.14), (s * b[0], b[1], zt), WHT2)
            rails(S, [(s * 9.05, A + 2.45, zt), (s * (gw - 0.05), A + 2.45, zt), (s * (gw - 0.05), F + 0.25, zt), (s * 9.05, F + 0.25, zt)] if i < 3 else [(s * 9.05, A + 2.45, zt), (s * (gw - 0.05), A + 2.45, zt), (s * (gw - 0.05), F + 0.25, zt)], 1.05, WHT); rails(S, [(s * 9.86, ya + 0.25, zt), (s * 9.86, yb2, zt), (s * (gw - 0.08), yb2, zt)], 1.05, WHT)
            stairs(S, (s * 10.4, yb2 - 0.05, z), (s * 10.4, ya, zt), 0.86, WHT); [M.box((s * (gw - 0.05) - 0.05, yy - 0.05, z), (s * (gw - 0.05) + 0.05, yy + 0.05, zt - 0.14), 0, WHT) for yy in (A + 2.5, F + 0.2)]
        for xx in np.linspace(-7.6, 7.6, 8): window_(M, (xx, F, z + 1.55), 'y', 1)
        for s in (-1, 1): [window_(M, (s * 9.0, yy, z + 1.55), 'x', s) for yy in (A + 4.4, A + 9.6, A + 11.4)]; door_(M, (s * 9.0, A + 6.9, z), 'x', s)
        [window_(M, (xx, BK[i], z + 1.55), 'y', -1) for xx in (-6.6, -3.4, 3.4, 6.6)]; door_(M, (0.0, BK[i], z), 'y', -1)
    rails(S, [(-9.0, F + 0.25, tz), (9.0, F + 0.25, tz)], 1.05, WHT); rails(S, [(9.05, A + 2.45, tz), (2.6, A + 2.72, tz)], 1.05, WHT); rails(S, [(-9.05, A + 2.45, tz), (-2.6, A + 2.72, tz)], 1.05, WHT)
    for i in range(3):                                       # terraces aft
        zt = dk + (i + 1) * H_; BK[i + 1] > BK[i] + 0.5 and rails(S, [(-8.95, BK[i] + 0.02, zt), (8.95, BK[i] + 0.02, zt)], 1.05, WHT)
    for s in (-1, 1): lifeboat(M, s * 12.05, A + 5.2, dk + 2 * H_ + 1.35, s, gw)
    [M.lathe([(0.36, 0.05), (0.36, -0.05), (0.24, -0.05), (0.24, 0.05)], 14, 'x', (s * (gw + 0.02), yy, dk + H_ * i + 0.55), ORG, caps=False) for s in (-1, 1) for i, yy in ((1, A + 12.6), (3, A + 4.0))]
    # funnel, mast, aerials
    fy = A + 1.9; q = [(2.05 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), 1.55 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    for za, zb_, m in ((dk + 2 * H_, tz + 2.5, NAVY), (tz + 2.5, tz + 3.7, OR), (tz + 3.7, tz + 5.0, NAVY)): M.add([(a, fy + b, z) for z in (za, zb_) for a, b in q], [(i, (i + 1) % 20, 20 + (i + 1) % 20, 20 + i) for i in range(20)], True, m)
    M.add([(a, fy + b, tz + 4.7) for a, b in q], [tuple(range(20))], False, ST); [M.lathe([(0.27, 0), (0.27, 1.5), (0.21, 1.5), (0.21, 1.1)], 10, mat=BLK_, at=(a, fy + b, tz + 4.4), caps=False) for a, b in ((-0.8, 0.3), (0, -0.4), (0.8, 0.3))]; [letters(M, 'P', 1.5, lambda u, v: (s * 2.09, fy + s * u, tz + 0.75 + v), NAME, 'Alfa.ttf') for s in (-1, 1)]; o.cbox(S.w(0, fy, dk + 9.5), (2.0, 6.5, 1.5), 0.0)
    # ---------------------------------------------------------------- wheelhouse
    X_, Y0, Y1, h1, h2, HT = 6.4, A + 4.0, A + 10.4, 1.0, 2.12, 2.62; t = 0.16; wl = lambda a, b: S.box((*a[:2], tz + a[2]), (*b[:2], tz + b[2]), WHT)
    wl((-X_, Y1 - t, 0), (X_, Y1, h1)); wl((-X_, Y1 - t, h2), (X_, Y1, HT)); [M.box((xx - 0.05, Y1 - t, tz + h1), (xx + 0.05, Y1, tz + h2), 0.01, WHT) for xx in np.linspace(-X_ + 0.05, X_ - 0.05, 10)]
    for s in (-1, 1):
        a, b = sorted((s * X_, s * (X_ - t))); wl((a, Y0 + 2.0, 0), (b, Y1 - t, h1)); wl((a, Y0, h2), (b, Y1 - t, HT)); wl((a, Y0, 0), (b, Y0 + 1.0, h2)); [M.box((a, yy - 0.05, tz + h1), (b, yy + 0.05, tz + h2), 0.01, WHT) for yy in (Y0 + 2.05, Y0 + 3.4, Y0 + 4.8)]; B = Mesh(); B.box((0, 0, 0.03), (0.92, 0.05, 2.04), 0.01, NAVY); B.box((0.18, -0.01, 1.1), (0.74, 0.06, 1.85), 0.01, Mat('#40555a', 0.08)); M.merge(B, rotm('z', 90 + s * 78), (s * (X_ + 0.03), Y0 + (2.0 if s < 0 else 2.0), tz))
    wl((-X_, Y0, 0), (X_, Y0 + t, HT)); S.box((-X_ - 0.55, Y0 - 0.4, tz + HT), (X_ + 0.55, Y1 + 0.75, tz + HT + 0.16), WHT2, 0.02); rails(S, [(-X_, Y0, tz + HT + 0.16), (-X_, Y1 + 0.4, tz + HT + 0.16), (X_, Y1 + 0.4, tz + HT + 0.16), (X_, Y0, tz + HT + 0.16)], 0.9, WHT, col=False)
    rz = tz + HT + 0.16; M.lathe([(0.34, 0), (0.16, 6.2)], 8, mat=WHT, at=(0, Y0 + 2.2, rz)); [M.box((-w_, Y0 + 2.12, rz + z_), (w_, Y0 + 2.28, rz + z_ + 0.12), 0.02, WHT) for z_, w_ in ((3.0, 1.9), (4.6, 1.3))]; [beam(M, (s * 1.2, Y0 + 0.9, rz), (0, Y0 + 2.1, rz + 3.0), 0.12, WHT) for s in (-1, 1)]
    for s, z_, w_ in ((-1, 3.12, 1.35), (1, 3.12, 0.9)): M.box((s * 1.45 - 0.2, Y0 + 2.0, rz + z_), (s * 1.45 + 0.2, Y0 + 2.4, rz + z_ + 0.34), 0.03, WHT2); M.box((s * 1.45 - w_, Y0 + 2.12, rz + z_ + 0.36), (s * 1.45 + w_, Y0 + 2.30, rz + z_ + 0.50), 0.04, WHT, R=rotm('z', 24 * s))
    M.sphere(0.62, 14, (-4.2, Y0 + 2.0, rz + 1.0), mat=WHT); M.lathe([(0.22, 0), (0.22, 0.6)], 10, mat=WHT2, at=(-4.2, Y0 + 2.0, rz)); M.sphere(0.36, 12, (3.8, Y0 + 1.6, rz + 0.75), mat=WHT); M.lathe([(0.14, 0), (0.14, 0.5)], 8, mat=WHT2, at=(3.8, Y0 + 1.6, rz)); [M.tube([(a, b, rz), (a, b, rz + c)], 0.02, 4, WHT) for a, b, c in ((5.4, Y0 + 0.8, 4.2), (-5.6, Y0 + 0.8, 3.6), (2.2, Y0 + 0.7, 5.0))]; M.sphere(0.2, 8, (0, Y0 + 2.2, rz + 6.4), mat=RED); M.lathe([(0.10, 0), (0.10, 1.0), (0.2, 1.05), (0.2, 1.3), (0, 1.34)], 10, mat=WHT, at=(0, Y1 - 0.4, rz))
    [M.box((s * (gw - 0.1) - 0.12, F - 0.4, tz + 0.72), (s * (gw - 0.1) + 0.12, F + 0.1, tz + 1.05), 0.03, RED if s < 0 else GRN) for s in (-1, 1)]; [M.box((xx - 0.2, F + 0.3, z_), (xx + 0.2, F + 0.46, z_ + 0.24), 0.02, GLW) for xx in (-5.0, 5.0) for z_ in (tz - 0.5,)]
    L = wheelhouse(M, (X_ - t, Y0 + t, Y1 - t, tz, HT), solid=lambda a, b: o.cbox(S.w(*((np.array(a) + b) / 2)), tuple((np.abs(np.array(b) - a) / 2)[[0, 2, 1]]), 0.0))
    # ---------------------------------------------------------------- gangway from the quay
    gx, gy = bw + 0.2, -half + 24.0; q = 3.4; a, b = np.array([gx + 1.65, gy - 15, q]), np.array([gx + 0.80, gy + 0.02, dk + 0.1]); beam(M, a, b, 1.5, GV, 0.12); d = b - a; s = np.array([d[1], -d[0], 0]) / np.hypot(d[0], d[1]) * 0.72; o.solid([S.w(*(a - s)), S.w(*(a + s)), S.w(*(b + s)), S.w(*(b - s))], (0, 1, 0)); [M.tube([a + e * s + (0, 0, c_), b + e * s + (0, 0, c_)], 0.03, 4, WHT, False) for e in (-1, 1) for c_ in (0.55, 1.0)]; [M.tube([a + d * t_ + e * s, a + d * t_ + e * s + (0, 0, 1.0)], 0.022, 4, WHT, False) for e in (-1, 1) for t_ in np.linspace(0, 1, 9)]; [M.box((-0.7, -0.03, 0.05), (0.7, 0.03, 0.09), 0, ST, R=rotm('z', math.degrees(math.atan2(d[1], d[0])) - 90), at=tuple(a + d * t_ + (0, 0, 0.0))) for t_ in np.linspace(0.03, 0.97, 26)]
    for e in (-1, 1): both(o, [S.w(*(a + e * s)), S.w(*(b + e * s)), S.w(*(b + e * s + (0, 0, 1.05))), S.w(*(a + e * s + (0, 0, 1.05)))])
    # ... which ends on a grating beside the opening in the bulwark
    y0_, y1_ = gy, gy + 1.7; S.box((bw - 0.12, y0_, dk - 0.02), (gx + 1.56, y1_, dk + 0.10), GV, 0.01); [M.box((bw - 0.10, y0_ + 0.06 + t * 0.155, dk + 0.10), (gx + 1.54, y0_ + 0.075 + t * 0.155, dk + 0.112), 0, ST) for t in range(11)]
    P_ = [(gx + 1.52, y0_ + 0.04), (gx + 1.52, y1_ - 0.04), (bw + 0.06, y1_ - 0.04)]; [M.tube([(x_, y_, dk + 0.08), (x_, y_, dk + 1.12)], 0.028, 6, WHT) for x_, y_ in P_ + [(gx + 0.62, y1_ - 0.04), (gx + 1.52, gy + 0.85)]]; [M.tube([(x_, y_, dk + z_) for x_, y_ in P_], 0.026, 6, WHT) for z_ in (0.58, 1.10)]
    o.cbox(S.w(gx + 1.54, (y0_ + y1_) / 2, dk + 0.62), (0.04, 0.55, 0.85), 0.0); o.cbox(S.w((bw + gx + 1.5) / 2, y1_ - 0.03, dk + 0.62), (0.88, 0.55, 0.04), 0.0)
    for y_ in (y0_ + 0.12, y1_ - 0.12): beam(M, np.array([gx + 1.40, y_, dk - 0.04]), np.array([bw + 0.02, y_, dk - 1.45]), 0.10, WHT, 0.10)
    for y_ in (float(ys[gate]) + 0.02, float(ys[gate + 1]) - 0.02): M.box((bw - 0.09, y_ - 0.07, dk), (bw + 0.07, y_ + 0.07, dk + 1.16), 0.015, WHT)              # posts of the gate
    M.tube([(bw - 0.35, float(ys[gate]) - 0.10, dk + 0.55), (bw - 1.45, float(ys[gate]) - 0.13, dk + 0.55)], 0.022, 5, WHT); M.tube([(bw - 0.35, float(ys[gate]) - 0.10, dk + 1.02), (bw - 1.45, float(ys[gate]) - 0.13, dk + 1.02)], 0.022, 5, WHT); [M.tube([(bw - x_, float(ys[gate]) - 0.10 - x_ * 0.02, dk + 0.10), (bw - x_, float(ys[gate]) - 0.10 - x_ * 0.02, dk + 1.02)], 0.022, 5, WHT) for x_ in (0.35, 0.9, 1.45)]         # its two leaves, folded back
    indoors.furnish(S, ((-X_ + t - 0.02, Y0 + t - 0.02, tz - 0.02), (X_ - t + 0.02, Y1 - t + 0.02, tz + HT + 0.02)), L, 0.9, sky_in=0.9)
    o.lights += [(x + 4, zc + k_, 20, (1.0, 0.9, 0.75), 0.5) for k_ in (-40, 0, 40)]
    return dict(deck=dk, bow=S.w(0, half - 20, dk), gang=S.w(*a), aft=S.w(5, A + 16, dk), holds=[(S.w(0, A + 27 + q * 21, dk + 1.0)) for q in range(4) if A + 36 + q * 21 < half - 12], bridge=S.w(0, A + 7, tz), float=S.w(5.7, Y0 + 0.75, tz + 0.03))
BLK_ = Mat('#17191a', 0.7, 0, 'rubber')
def rods_(M, P, r, m): M.tube(P, r, 6, m)
def bollard2(M, p): [M.lathe([(0.17, 0), (0.14, 0.5), (0.2, 0.56), (0, 0.63)], 8, mat=ST, at=(p[0], p[1] + e, p[2])) for e in (-0.38, 0.38)]; M.box((p[0] - 0.24, p[1] - 0.68, p[2]), (p[0] + 0.24, p[1] + 0.68, p[2] + 0.05), 0.01, ST)
def window_(M, c, ax, s, w=0.64, h=0.76):
    x, y, z = c; k = ('Y' if s < 0 else 'y') if ax == 'y' else ('X' if s < 0 else 'x'); f = lambda a, b, d0, d1, m, sk: M.box((x - a, y + s * d0, z - b), (x + a, y + s * d1, z + b), 0, m, skip=sk) if ax == 'y' else M.box((x + s * d0, y - a, z - b), (x + s * d1, y + a, z + b), 0, m, skip=sk)
    f(w / 2 + 0.07, h / 2 + 0.07, 0, 0.04, WHT2, k); f(w / 2, h / 2, 0.03, 0.045, GLASS, k + 'zZ' + ('xX' if ax == 'y' else 'yY'))
def door_(M, c, ax, s):
    x, y, z = c; f = lambda a0, a1, b0, b1, d0, d1, m, bv=0.0: M.box((x + a0, y + s * d0, z + b0), (x + a1, y + s * d1, z + b1), 0, m, skip='Y' if s < 0 else 'y') if ax == 'y' else M.box((x + s * d0, y + a0, z + b0), (x + s * d1, y + a1, z + b1), 0, m, skip='X' if s < 0 else 'x')
    f(-0.46, 0.46, 0.1, 2.08, 0, 0.05, WHT2, 0.02); f(-0.38, 0.38, 0.18, 2.0, 0.03, 0.075, BL, 0.02); f(-0.13, 0.13, 1.3, 1.62, 0.06, 0.085, GLASS, 0.02); f(0.26, 0.31, 0.95, 1.12, 0.07, 0.13, ST)
def stairs(S, a, b, w, m=None):
    """Ship's stairs from a to b (running along y) with stringers, treads, handrails and a ramp to walk on."""
    M = S.M; m = m or WHT; a, b = np.array(a, float), np.array(b, float); d = b - a; n = max(6, int(round(d[2] / 0.245)))
    for i in range(1, n + 1): c = a + d * (i - 0.5) / n; M.box((c[0] - w / 2, c[1] - 0.13, a[2] + d[2] * i / n - 0.03), (c[0] + w / 2, c[1] + 0.13, a[2] + d[2] * i / n), 0, GV)
    for e in (-1, 1): o_ = np.array([e * w / 2, 0, 0]); beam(M, a + o_ + (0, 0, 0.02), b + o_ + (0, 0, -0.10), 0.05, m, 0.24); M.tube([a + o_ + (0, 0, 0.95), b + o_ + (0, 0, 0.95)], 0.024, 5, m, False); [M.tube([a + d * t + o_, a + d * t + o_ + (0, 0, 0.95)], 0.018, 4, m, False) for t in (0.04, 0.5, 0.96)]
    s = np.array([w / 2, 0, 0]); u = np.array([0, d[1] / abs(d[1]) * 0.12, 0]); S.o.solid([S.w(*q) for q in (a - s - u, a + s - u, b + s, b - s)], (0, 1, 0))
def lifeboat(M, x, y, z, s, gw):
    q = Mesh(); P = [(0.0, -3.0), (0.5, -2.85), (0.86, -2.3), (1.05, -1.4), (1.1, 0), (1.05, 1.4), (0.86, 2.3), (0.5, 2.85), (0.0, 3.0)]; q.lathe(P, 14, 'y', (0, 0, 0), ORG, caps=False); q.box((-0.72, -1.7, 0.72), (0.72, 1.7, 1.22), 0.22, ORG, seg=2); [q.box((e * 0.735 - 0.01, yy - 0.2, 0.86), (e * 0.735 + 0.01, yy + 0.2, 1.06), 0, GLASS) for e in (-1, 1) for yy in (-1.1, -0.35, 0.4, 1.15)]; q.tube([(1.12, yy, -0.05) for yy in (-1.6, 0, 1.6)], 0.04, 5, BLK_); q.tube([(-1.12, yy, -0.05) for yy in (-1.6, 0, 1.6)], 0.04, 5, BLK_); q.box((-0.03, -2.6, -1.18), (0.03, 2.6, -0.8), 0.01, ORG); M.merge(q, None, (x, y, z))
    for e in (-2.05, 2.05):
        g = s * (gw - 0.12); M.tube([(g, y + e, z - 1.35), (g + s * 0.05, y + e, z + 1.2), (g + s * 0.35, y + e, z + 1.95), (x, y + e, z + 2.2)], 0.10, 6, WHT); M.tube([(x, y + e, z + 2.15), (x, y + e, z + 0.6)], 0.025, 4, ST); M.box((g - 0.18, y + e - 0.2, z - 1.35), (g + 0.18, y + e + 0.2, z - 1.05), 0.02, WHT)
def deckcrane(S, x, y, z):
    """Pedestal crane with a lattice jib laid towards the bow."""
    M = S.M; M.lathe([(1.25, 0), (1.0, 0.35), (0.92, 7.6), (1.15, 7.9), (1.15, 8.2)], 16, mat=YL, at=(x, y, z)); S.o.cbox(S.w(x, y, z + 4), (0.95, 4.0, 0.95), 0.0); M.lathe([(1.9, 0), (1.9, 0.1)], 14, mat=GV, at=(x, y, z + 6.9)); [M.tube([(x + 1.85 * math.cos(a), y + 1.85 * math.sin(a), z + 7.0), (x + 1.85 * math.cos(a), y + 1.85 * math.sin(a), z + 7.95)], 0.02, 4, YL, False) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]; M.tube([(x + 1.85 * math.cos(a), y + 1.85 * math.sin(a), z + 7.95) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.025, 4, YL, closed=True)
    M.box((x - 1.3, y - 1.8, z + 8.2), (x + 1.3, y + 1.2, z + 10.6), 0.12, YL); M.box((x + 1.0, y + 0.6, z + 8.5), (x + 2.1, y + 2.0, z + 10.2), 0.08, WHT); M.box((x + 1.08, y + 1.96, z + 9.1), (x + 2.02, y + 2.03, z + 10.05), 0.02, GLASS); M.box((x + 2.07, y + 0.8, z + 9.1), (x + 2.12, y + 1.9, z + 10.05), 0.02, GLASS); [M.box((x - 1.32, y - 1.4 + 0.3 * i, z + 8.7), (x - 1.28, y - 1.2 + 0.3 * i, z + 9.9), 0, ST) for i in range(6)]
    a, b = np.array([x, y + 1.0, z + 8.9]), np.array([x + 5.0, y + 19.0, z + 13.2]); d = b - a; l = np.linalg.norm(d); d /= l; sd = np.cross(d, (0, 0, 1)); sd /= np.linalg.norm(sd); u = np.cross(sd, d); hw = lambda t: 0.62 * (1 - 0.55 * t) if t > 0.12 else 0.62 * (0.35 + t / 0.12 * 0.6); C = lambda t, i, j: a + d * l * t + sd * i * hw(t) + u * j * hw(t) * 0.8; T = np.linspace(0, 1, 11)
    [M.tube([C(t, i, j) for t in T], 0.07, 5, YL) for i in (-1, 1) for j in (-1, 1)]
    for k, (t0, t1) in enumerate(zip(T, T[1:])): e = 1 if k % 2 else -1; [M.tube([C(t0, e * i, j), C(t1, -e * i, j)], 0.035, 4, YL, False) for i, j in ((1, 1), (1, -1))]; [M.tube([C(t0, i, e), C(t1, i, -e)], 0.035, 4, YL, False) for i in (-1, 1)]
    top = np.array([x, y - 0.6, z + 13.4]); [beam(M, (x + e * 1.0, y - 1.2, z + 10.5), top, 0.2, YL) for e in (-1, 1)]; [M.tube([top, a + d * l * q], 0.035, 4, ST, False) for q in (0.55, 0.97)]; hk = b + np.array([0, 0, -4.6]); M.tube([b, hk], 0.03, 4, ST, False); M.box(hk - (0.16, 0.16, 0.5), hk + (0.16, 0.16, 0), 0.04, YL); M.box((x - 0.2, y + 1.2, z + 8.0), (x + 0.2, y + 1.36, z + 8.2), 0.02, GLW)
def wheelhouse(M, b, solid):
    """Console, wheel, chairs, chart table; gives back the lamps for the light bake."""
    x1, y0, y1, z, H = b; q = lambda a, c, m, bv=0.0, **k: M.box((a[0], a[1], z + a[2]), (c[0], c[1], z + c[2]), bv, m, **k)
    P_ = lambda a, c, n: M.add([(*p[:2], z + p[2]) for p in a], [(0, 1, 2, 3)], False, c)
    P_([(-x1, y0, 0.012), (x1, y0, 0.012), (x1, y1, 0.012), (-x1, y1, 0.012)], LINO, 0); P_([(-x1, y0, H - 0.01), (-x1, y1, H - 0.01), (x1, y1, H - 0.01), (x1, y0, H - 0.01)], PANEL, 0); P_([(x1, y0 + 0.006, 0), (-x1, y0 + 0.006, 0), (-x1, y0 + 0.006, H), (x1, y0 + 0.006, H)], PANEL, 0); q((-x1, y0, 0.0), (x1, y0 + 0.02, 0.12), CONS)
    [q((-x1 + 0.1 + i * 1.25, y0, H - 0.09), (-x1 + 0.16 + i * 1.25, y1, H - 0.01), PANEL) for i in range(10)]
    f = y1; pr = [(f - 0.12, 0), (f - 0.12, 1.02), (f - 0.50, 1.04), (f - 0.98, 0.86), (f - 0.98, 0.72), (f - 0.90, 0.0)]; M.prism([(a, z + c) for a, c in pr], 9.6, 'x', (-4.8, 0, 0), CONS, 0.012); solid((-4.8, f - 0.98, z), (4.8, f - 0.12, z + 1.0)); s_ = lambda xx, w, m, k0=0.12, k1=0.88: M.add([(xx - w / 2, f - 0.98 + 0.48 * k0, z + 0.868 + 0.18 * k0), (xx + w / 2, f - 0.98 + 0.48 * k0, z + 0.868 + 0.18 * k0), (xx + w / 2, f - 0.98 + 0.48 * k1, z + 0.868 + 0.18 * k1), (xx - w / 2, f - 0.98 + 0.48 * k1, z + 0.868 + 0.18 * k1)], [(0, 1, 2, 3)], False, m)
    [s_(xx, w, m) for xx, w, m in ((-2.35, 0.62, SCRG), (-3.15, 0.55, SCRA), (2.35, 0.62, SCRG), (1.55, 0.46, SCRA))]; [s_(-0.9 + 0.2 * i, 0.12, [RD, YL, GV, GRN][i % 4], 0.62, 0.80) for i in range(10)]; [q((xx - 0.05, f - 0.62, 1.0), (xx + 0.05, f - 0.55, 1.22), BLK_, 0.015) for xx in (0.95, 1.1)]; [q((xx - 0.18, f - 0.40, 1.04), (xx + 0.18, f - 0.18, 1.36), CONS, 0.03) for xx in (-4.2, 4.0)]
    for xx, m in ((-4.2, SCRG), (4.0, SCRA)): P_([(xx - 0.15, f - 0.405, 1.08), (xx + 0.15, f - 0.405, 1.08), (xx + 0.15, f - 0.405, 1.32), (xx - 0.15, f - 0.405, 1.32)], m, 0)
    q((-0.22, f - 1.32, 0), (0.22, f - 1.0, 0.98), CONS, 0.03); M.lathe([(0.30, -0.018), (0.325, 0), (0.30, 0.018), (0.275, 0)], 22, 'y', (0, f - 1.38, z + 0.98), WOOD, caps=False); [M.tube([(0, f - 1.38, z + 0.98), (0.29 * math.cos(a), f - 1.38, z + 0.98 + 0.29 * math.sin(a))], 0.012, 5, GV) for a in np.arange(6) * math.pi / 3]
    for xx in (-2.3, 2.3): y_ = f - 1.95; M.lathe([(0.3, 0), (0.28, 0.05), (0.06, 0.08), (0.06, 0.55)], 12, mat=GV, at=(xx, y_, z)); q((xx - 0.27, y_ - 0.25, 0.55), (xx + 0.27, y_ + 0.27, 0.68), SEATB, 0.05, seg=2); q((xx - 0.25, y_ - 0.34, 0.66), (xx + 0.25, y_ - 0.22, 1.36), SEATB, 0.05, seg=2); [q((xx + e * 0.31 - 0.035, y_ - 0.2, 0.86), (xx + e * 0.31 + 0.035, y_ + 0.16, 0.91), CONS, 0.012) for e in (-1, 1)]; solid((xx - 0.3, y_ - 0.34, z), (xx + 0.3, y_ + 0.27, z + 1.3))
    # chart table, shelves and small things along the back wall
    q((1.6, y0 + 0.02, 0.86), (4.7, y0 + 0.95, 0.92), WOOD, 0.012); [q((a, y0 + 0.04, 0.0), (a + 0.95, y0 + 0.88, 0.86), WOOD, 0.01) for a in (1.65, 3.7)]; [q((a + 0.05, y0 + 0.88, 0.08 + 0.19 * i), (a + 0.90, y0 + 0.895, 0.245 + 0.19 * i), Mat('#5a3820', 0.45, 0, 'grain'), 0.004) for a in (1.65, 3.7) for i in range(4)]; solid((1.6, y0, z), (4.7, y0 + 0.95, z + 0.92)); q((2.0, y0 + 0.14, 0.921), (3.3, y0 + 0.86, 0.926), PAPR); [q((2.1 + 0.27 * i, y0 + 0.25 + 0.1 * (i % 3), 0.927), (2.24 + 0.27 * i, y0 + 0.36 + 0.1 * (i % 3), 0.929), Mat(['#a9c4c4', '#c9b98a', '#8fb0a8', '#c4a27a'][i % 4], 0.8)) for i in range(4)]; M.tube([(2.5, y0 + 0.5, z + 0.94), (3.05, y0 + 0.62, z + 0.94)], 0.008, 4, GV); q((3.6, y0 + 0.25, 0.92), (3.95, y0 + 0.55, 0.965), Mat('#5f1f1a', 0.6, 0, 'leather'), 0.006); M.lathe([(0.04, 0), (0.045, 0.1), (0.038, 0.1), (0.036, 0.012)], 12, mat=WHT, at=(3.45, y0 + 0.72, z + 0.92), caps=False)
    q((1.7, y0 + 0.02, 1.55), (4.6, y0 + 0.26, 1.58), WOOD, 0.004); x = 1.75; g = np.random.default_rng(5)
    while x < 4.4: w = g.uniform(0.03, 0.075); h = g.uniform(0.2, 0.3); q((x, y0 + 0.04, 1.58), (x + w - 0.004, y0 + 0.22, 1.58 + h), Mat(['#7a2f22', '#244b5a', '#8f7a3c', '#33473a', '#4a3a55', '#a09a88'][g.integers(6)], 0.7, 0, 'fabric')); x += w if g.random() < 0.93 else 0.22
    q((-1.1, y0 + 0.02, 1.25), (0.1, y0 + 0.045, 2.05), Mat('#9c7a50', 0.9, 0, 'fabric')); [q((-1.02 + 0.28 * (i % 4), y0 + 0.045, 1.32 + 0.36 * (i // 4)), (-0.82 + 0.28 * (i % 4), y0 + 0.05, 1.59 + 0.36 * (i // 4)), [PAPR, Mat('#c4a27a', 0.8), Mat('#a9c4c4', 0.8)][i % 3]) for i in range(8) if i != 5]
    M.lathe([(0.19, 0), (0.19, 0.045), (0.165, 0.05), (0.165, 0.03), (0, 0.03)], 20, 'y', (0.85, y0 + 0.02, z + 1.95), CONS, caps=False); M.lathe([(0.162, 0.034), (0, 0.034)], 20, 'y', (0.85, y0 + 0.02, z + 1.95), PAPR, caps=False); q((0.842, y0 + 0.056, 1.95), (0.858, y0 + 0.06, 2.07), CONS); q((0.85, y0 + 0.056, 1.942), (0.94, y0 + 0.06, 1.958), CONS)
    [M.lathe([(0.075, 0), (0.075, 0.42), (0.05, 0.48), (0.025, 0.5), (0.025, 0.55)], 12, mat=RD, at=(-1.6, y0 + 0.14, z + 0.35))]; q((-3.6, y0 + 0.02, 0.0), (-2.0, y0 + 0.5, 1.05), GV, 0.01); [q((-3.55 + 0.52 * i, y0 + 0.5, 0.06), (-3.07 + 0.52 * i, y0 + 0.515, 1.0), WHT2, 0.004) for i in range(3)]; q((-3.3, y0 + 0.12, 1.05), (-2.95, y0 + 0.40, 1.36), CONS, 0.02); M.lathe([(0.06, 0), (0.075, 0.15), (0.07, 0.15), (0.055, 0.02)], 12, mat=Mat('#33383a', 0.1), at=(-2.55, y0 + 0.28, z + 1.05), caps=False); solid((-3.6, y0, z), (-2.0, y0 + 0.5, z + 1.05))
    q((-5.6, y0 + 0.1, 0.0), (-4.2, y0 + 0.62, 0.44), SEATB, 0.05, seg=2); q((-5.6, y0 + 0.03, 0.44), (-4.2, y0 + 0.2, 0.86), SEATB, 0.05, seg=2); solid((-5.6, y0, z), (-4.2, y0 + 0.62, z + 0.44)); [M.lathe([(0.02, 0), (0.05, -0.02), (0.05, -0.05)], 10, mat=GV, at=(xx, f - 0.3, z + H - 0.02), caps=False) for xx in (-3, 3)]
    L = []
    for xx, yy, kk in ((-2.6, (y0 + y1) / 2, 3.0), (2.6, (y0 + y1) / 2, 3.0)): M.lathe([(0.16, 0), (0.19, -0.03), (0.17, -0.07)], 16, mat=GV, at=(xx, yy, z + H - 0.1), caps=False); M.lathe([(0, -0.075), (0.165, -0.065)], 16, mat=LAMPW, at=(xx, yy, z + H - 0.1), caps=False); L.append(dict(p=(xx, yy, z + H - 0.2), kind='cone', k=kk * 2.1, col=(1.0, 0.76, 0.46), r=0.12))
    M.tube([(4.35, y0 + 0.3, z + 0.92), (4.35, y0 + 0.3, z + 1.25), (4.1, y0 + 0.42, z + 1.38)], 0.012, 5, GV); M.lathe([(0.09, -0.06), (0.035, 0.05)], 12, mat=Mat('#2f6a58', 0.4), at=(4.08, y0 + 0.43, z + 1.36), caps=False); M.sphere(0.03, 8, (4.08, y0 + 0.43, z + 1.34), mat=LAMPW); L.append(dict(p=(4.08, y0 + 0.43, z + 1.30), kind='cone', k=2.0, col=(1.0, 0.72, 0.42), r=0.05)); L.append(dict(p=(-2.35, f - 0.9, z + 1.25), kind='bulb', k=0.22, col=(0.3, 1.0, 0.85), r=0.2)); L.append(dict(p=(2.35, f - 0.9, z + 1.25), kind='bulb', k=0.22, col=(0.3, 1.0, 0.85), r=0.2))
    return L
