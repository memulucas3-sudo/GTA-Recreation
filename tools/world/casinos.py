"""The big houses along Ember Boulevard in Cinder Wells: gambling halls, hotels, motels, their signs and lights. Original designs and names.
Frame of every site: x to the right, y into the block, z up; the boulevard lies towards -y. What must be seen from afar goes to the 'roof' surface."""
from oldtown import *
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts'); TTF, GLY = {}, {}
def neon(h, flag=0): return Mat(h, 0.4, 0, 'smooth', 1, 0, flag)
RED_N, PINK_N, BLUE_N, CYAN_N, GREEN_N, AMBER_N, WHITE_N, VIO_N, ORA_N = [neon(h) for h in ('#ff2416', '#ff2f8e', '#2468ff', '#1fd6f2', '#28f060', '#ffa21f', '#ffdfae', '#8a3cff', '#ff5a12')]
RUN_A, RUN_P, RUN_C, RUN_G, RUN_R = [neon(h, 7) for h in ('#ffb440', '#ff3f98', '#2fe0ff', '#38ff70', '#ff3a22')]; FLAME = [neon(h, 8) for h in ('#ff4a0a', '#ff8a14', '#ffc040')]
BRZ = Mat('#4a3322', 0.55, 0, 'paintworn'); GLD_ = Mat('#a97f36', 0.42, 0, 'galv'); CRW = Mat('#b9ad95', 0.85, 0, 'concrete'); CRW2 = Mat('#a3957c', 0.88, 0, 'concrete'); BLKP = Mat('#1b1a1c', 0.5, 0, 'smooth'); WHT = Mat('#c9c5ba', 0.6, 0, 'paintworn'); TEAL = Mat('#2d6a68', 0.6, 0, 'paintworn'); ROSE = Mat('#a8615c', 0.8, 0, 'concrete'); TARR = Mat('#57524b', 0.95, 0, 'tar'); STL = Mat('#5a5552', 0.6, 0, 'paintworn'); WTR = Mat('#1f7f8c', 0.05, 0, 'smooth', flag=9)
T_ = lambda h, k='fine': (WI[k], srgb(h))
# ------------------------------------------------------------ letters cut from the outlines of a typeface
def glyph(font, ch):
    """(shape, advance) of one letter; the height of a capital is 1"""
    if (font, ch) in GLY: return GLY[font, ch]
    f = TTF.setdefault(font, None) or TTFont(os.path.join(FD, font + '.ttf')); TTF[font] = f; gs = f.getGlyphSet(); cap = getattr(f['OS/2'], 'sCapHeight', 0) or 0.7 * f['head'].unitsPerEm; nm = f.getBestCmap().get(ord(ch)); C = []; cur = []
    if nm is None: return sg.Polygon(), 0.4
    pen = DecomposingRecordingPen(gs); gs[nm].draw(pen); mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            P = [p for p in a if p is not None]; p0 = cur[-1] if cur else mid(P[-1], P[0]); cur = cur or [p0]
            for i in range(len(P) - 1): c = P[i]; e = P[i + 1] if i == len(P) - 2 else mid(P[i], P[i + 1]); cur += [tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * c[k] + t * t * e[k] for k in (0, 1)) for t in (0.33, 0.67, 1.0)]; p0 = e
        elif op == 'curveTo': p0 = cur[-1]; c, d, e = a; cur += [tuple((1 - t) ** 3 * p0[k] + 3 * t * (1 - t) ** 2 * c[k] + 3 * t * t * (1 - t) * d[k] + t ** 3 * e[k] for k in (0, 1)) for t in (0.25, 0.5, 0.75, 1.0)]
        elif op in ('closePath', 'endPath') and len(cur) > 2: C.append(cur); cur = []
    g = sg.Polygon()
    for c in sorted(C, key=lambda c: -abs(sg.Polygon(c).area)): g = g.symmetric_difference(sg.Polygon(c).buffer(0))
    g = af.scale(g.buffer(0).simplify(cap * 0.007), 1 / cap, 1 / cap, origin=(0, 0)); GLY[font, ch] = (g, f['hmtx'][nm][0] / cap); return GLY[font, ch]
def face(M, q, at, mat, flip=False):
    """Fill a flat shape; at(u, v) -> place"""
    for g in getattr(q, 'geoms', [q]):
        if g.is_empty or g.area < 1e-5: continue
        rs = [np.array(g.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in g.interiors]; V = np.vstack(rs); I = ec.triangulate_float64(V, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3); F = []
        for t in I: a, b, c = V[t]; ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); F.append(tuple(int(i) for i in t) if (ar > 0) != flip else tuple(int(i) for i in t[::-1]))
        M.add([at(*p) for p in V], F, False, mat)
def letters(M, text, font, h, c, mat, side=None, depth=0.3, right=(1, 0, 0), up=(0, 0, 1), track=0.05, back=None, fit=None):
    """Large letters whose baseline runs through c (middle of the line). Returns the width."""
    c, right, up = [np.asarray(v, float) for v in (c, right, up)]; out = np.cross(right, up); x = 0.0; L = []
    for ch in text: g, a = glyph(font, ch); L.append((x, g)); x += a + track
    w = (x - track) * h
    if fit and w > fit: h *= fit / w; w = fit
    for x, g in L:
        f = lambda u, v, d=0.0: c + right * ((x + u) * h - w / 2) + up * v * h + out * d; face(M, g, lambda u, v: f(u, v, depth), mat); back and face(M, g, lambda u, v: f(u, v, 0.0), back, True)
        if side:
            for q in getattr(g, 'geoms', [g]):
                for r in [q.exterior, *q.interiors] if not q.is_empty else []: P = np.array(r.coords)[:-1]; P = P if (sg.LinearRing(P).is_ccw) == (r is q.exterior) else P[::-1]; [M.quad(f(*p, 0), f(*n, 0), f(*n, depth), f(*p, depth), side) for p, n in zip(P, np.roll(P, -1, 0))]
    return w
def tall(M, text, font, h, c, mat, side=None, depth=0.3, step=1.22, **k):
    """Letters one above the other, the first at the top; c = foot of the lowest"""
    [letters(M, ch, font, h, (c[0], c[1], c[2] + (len(text) - 1 - i) * h * step), mat, side, depth, **k) for i, ch in enumerate(text)]
def strip(M, pts, w, n, mat, closed=False):
    """A flat ribbon of lamps along a line; n = the way it looks"""
    P = [np.asarray(p, float) for p in pts]; n = np.asarray(n, float); P = P + P[:1] if closed else P
    for a, b in zip(P, P[1:]): d = b - a; d = d / max(np.linalg.norm(d), 1e-9); s = np.cross(n, d) * w / 2; M.quad(a - s, b - s, b + s, a + s, mat)
def panel_(M, x0, x1, z0, z1, y, mat, rim=None, t=0.5, two=True):
    """A sign board standing across the street front, with an edge of running lights"""
    M.box((x0, y, z0), (x1, y + t, z1), 0, mat); rim and strip(M, [(x0 + 0.15, y - 0.03, z0 + 0.15), (x1 - 0.15, y - 0.03, z0 + 0.15), (x1 - 0.15, y - 0.03, z1 - 0.15), (x0 + 0.15, y - 0.03, z1 - 0.15)], 0.22, (0, -1, 0), rim, True); rim and two and strip(M, [(x0 + 0.15, y + t + 0.03, z0 + 0.15), (x1 - 0.15, y + t + 0.03, z0 + 0.15), (x1 - 0.15, y + t + 0.03, z1 - 0.15), (x0 + 0.15, y + t + 0.03, z1 - 0.15)], 0.22, (0, 1, 0), rim, True)
# ------------------------------------------------------------ parts of buildings
def gp(S, P): return ccw(sg.Polygon([S.w(*p)[[0, 2]] for p in P]))
def mass(S, P, z0, z1, tile, tint, seed=0.3, cap=TARR, par=0.9, mat=CRW2, solid=True, low=None, gear=None, r=None):
    """A part of a building: walls of one kind of front round the outline P (counter-clockwise on paper), flat roof, parapet"""
    P = [np.array(p, float) for p in P]; t = TX[tile]; w, h = TI[t]['w'], TI[t]['h']; rows = max(1, int(round((z1 - z0) / h))); G = gp(S, P); z0 < 0.5 and note(S, G, z1); S.o.vol(G, S.y + z0 - (1.6 if z0 < 0.5 else 0.0), S.y + z1, (), z0 >= 0.5)
    for a, b in zip(P, P[1:] + P[:1]):
        L_ = np.hypot(*(b - a)); n = max(1, int(round(L_ / w)))
        if low and z0 < 0.5: tl, hl = TX[low], TI[TX[low]]['h']; bays(S, b, a, z0, z0 + hl, max(1, int(round(L_ / TI[tl]['w']))), tint, tl, seed, 1, S.y, False); bays(S, b, a, z0 + hl, z1, n, tint, t, seed, max(1, int(round((z1 - z0 - hl) / h))), S.y, False)
        else: bays(S, b, a, z0, z1, n, tint, t, seed, rows, S.y, False)
        if z0 < 0.5: bays(S, b, a, z0 - 1.6, z0, 1, tint, BLANK, 0.3, 1, S.y, False)
        if solid: A, B_ = S.w(*a, z0 - 1.6), S.w(*b, z0 - 1.6); d = B_ - A; S.o.solid([A, B_, B_ + (0, z1 - z0 + 1.6, 0), A + (0, z1 - z0 + 1.6, 0)], (-d[2], 0, d[0]))
    q = sg.Polygon(G); flat(S.o.roof, q, S.y + z1, cap); par and ring(S.o.roof, G, S.y + z1, [(0.0, -0.35), (0.22, -0.25), (0.22, par), (-0.12, par), (-0.12, -0.02)], mat); gear and r is not None and rooftop(S.o, q, S.y + z1, r, gear, z1 > 25); return G
def note(S, G, z1): S.fp = getattr(S, 'fp', []) + [(sg.Polygon(G), S.y + z1)]
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def disc(x, y, r, n=24, sx=1.0, sy=1.0, a0=0.0): return [(x + r * sx * math.cos(a0 + 2 * math.pi * k / n), y + r * sy * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]
def bow(x, y, L_, t, sag, n=9):
    """A long slab that swings towards the street in the middle"""
    X = np.linspace(-L_ / 2, L_ / 2, n); f = lambda u: -sag * (1 - (2 * u / L_) ** 2); return [(x + u, y + f(u)) for u in X] + [(x + u, y + t + f(u) * 0.75) for u in X[::-1]]
def canopy(S, x0, x1, y0, y1, z, rim=RUN_A, mat=BRZ, posts=(2, 2), lights=None, col=(1.0, 0.80, 0.50), bulbs=1.5, tin=GLD_):
    """The roof before the doors where the cars draw up: a ceiling full of bulbs"""
    M = S.M; M.box((x0, y0, z), (x1, y1, z + 1.3), 0, mat); [strip(M, [(x0 + 0.1, y0 - 0.03, z + q), (x1 - 0.1, y0 - 0.03, z + q)], 0.2, (0, -1, 0), rim) for q in (0.22, 1.08)]; [strip(M, [(X, y0 + 0.1, z + q), (X, y1 - 0.1, z + q)], 0.2, (s, 0, 0), rim) for s, X in ((-1, x0 - 0.03), (1, x1 + 0.03)) for q in (0.22, 1.08)]
    for x in np.arange(x0 + 0.8, x1 - 0.5, bulbs):
        for y in np.arange(y0 + 0.8, y1 - 0.5, bulbs): M.quad((x - 0.13, y - 0.13, z - 0.02), (x - 0.13, y + 0.13, z - 0.02), (x + 0.13, y + 0.13, z - 0.02), (x + 0.13, y - 0.13, z - 0.02), WHITE_N)
    for i in range(posts[0]):
        for j in range(posts[1]): x = x0 + 1.6 + (x1 - x0 - 3.2) * (i / max(posts[0] - 1, 1)); y = y0 + 1.6 + (y1 - y0 - 3.2) * (j / max(posts[1] - 1, 1)); M.box((x - 0.55, y - 0.55, -0.6), (x + 0.55, y + 0.55, z), 0.05, tin); M.box((x - 0.75, y - 0.75, -0.6), (x + 0.75, y + 0.75, 0.5), 0.04, CRW); S.o.cbox(S.w(x, y, z / 2), (0.6, z / 2 + 0.4, 0.6), S.yaw)
    S.o.solid([S.w(*p, z) for p in rect(x0, x1, y0, y1)], (0, -1, 0)); S.o.solid([S.w(*p, z + 1.3) for p in rect(x0, x1, y0, y1)], (0, 1, 0)); lights is not None and [lights.append((*S.w(x, y)[[0, 2]], 15.0, col, 1.0)) for x in np.linspace(x0 + 3, x1 - 3, max(2, int((x1 - x0) / 11))) for y in ((y0 + y1) / 2,)]
def hall(S, x0, x1, y0, y1, h, tint, band=BRZ, rim=RUN_A, tile='render_blank', lights=None, col=(1.0, 0.82, 0.55), r=None):
    """The gambling hall: doors and glass along the street, a broad band for the name above"""
    M = S.M; hd = 5.4; n = max(1, int(round((x1 - x0) / 5.0))); bays(S, (x1, y0), (x0, y0), 0, hd, n, tint, TX['casino_front'], 0.4, 1, S.y, True); bays(S, (x1, y0), (x0, y0), -1.6, 0, 1, tint, BLANK, 0.3, 1, S.y, False); bays(S, (x1, y0), (x0, y0), hd, h, n, tint, TX[tile], 36.3 if tile == 'render_blank' else 0.3, max(1, int(round((h - hd) / 3.4))), S.y, True)
    for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): bays(S, b, a, -1.6, h, max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) / 3.2)), tint, BLANK, 0.3, max(1, int(h / 3.2)), S.y, True)
    G = gp(S, rect(x0, x1, y0, y1)); note(S, G, h); S.o.vol(G, S.y - 1.6, S.y + h); flat(S.o.roof, sg.Polygon(G), S.y + h, TARR); ring(S.o.roof, G, S.y + h, [(0.0, -0.5), (0.35, -0.35), (0.35, 0.9), (-0.12, 0.9), (-0.12, -0.02)], band); S.o.solid([S.w(*p, h) for p in rect(x0, x1, y0, y1)], (0, 1, 0)); r is not None and rooftop(S.o, sg.Polygon(G), S.y + h, r, 'office', False)
    rim and [strip(M, [(x0 + 0.2, y0 - 0.42, z), (x1 - 0.2, y0 - 0.42, z)], 0.24, (0, -1, 0), rim) for z in (h - 0.2, h + 0.7)]; lights is not None and [lights.append((*S.w(x, y0 - 4.0)[[0, 2]], 17.0, col, 0.95)) for x in np.arange(x0 + 5, x1 - 3, 11.0)]
def lattice_tower(S, x, y, h, w0, w1, mat, run, n=11, far=True):
    """A drilling derrick: four legs drawn in towards the top, cross-braced, every edge set with lamps"""
    M = S.M; Z = h * np.linspace(0, 1, n + 1) ** 0.93; W = lambda z: w0 + (w1 - w0) * (z / h) ** 0.86; C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); at = lambda i, z, k=1.0: (x + C[i % 4][0] * W(z) / 2 * k, y + C[i % 4][1] * W(z) / 2 * k, z)
    for z0, z1 in zip(Z, Z[1:]):
        t = 0.52 - 0.28 * z0 / h
        for i in range(4): beam(M, at(i, z0), at(i, z1), t, mat); beam(M, at(i, z1), at(i + 1, z1), t * 0.55, mat); beam(M, at(i, z0), at(i + 1, z1), t * 0.38, mat); beam(M, at(i + 1, z0), at(i, z1), t * 0.38, mat)
    for i in range(4):
        for ax in (0, 1): nn = np.zeros(3); nn[ax] = C[i][ax]; off = nn * 0.33; strip(M, [np.array(at(i, z)) + off for z in Z], 0.26, nn, run)
    for k, z in enumerate(Z[1:]):
        for i in range(4): nn = np.array(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i], float); k % 2 == 1 and strip(M, [np.array(at(i, z)) + nn * 0.3, np.array(at(i + 1, z)) + nn * 0.3], 0.2, nn, run)
    [S.o.cbox(S.w(x + a * w0 / 2, y + b * w0 / 2, 1.5), (0.35, 2.2, 0.35), S.yaw) for a, b in C]; M.box((x - w1 * 0.8, y - w1 * 0.8, h), (x + w1 * 0.8, y + w1 * 0.8, h + 0.9), 0, mat); return h + 0.9
def flame(S, x, y, z, h, r, n=7):
    """Tongues of fire in glass: three rings, one inside the other"""
    for k, (m, q, s) in enumerate(zip(FLAME, (1.0, 0.72, 0.42), (0.86, 1.0, 0.78))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * k) / n; b = a + 2 * math.pi / n * 0.62; R = r * q; H_ = h * s * (0.80 + 0.2 * math.sin(i * 2.7 + k)); P = lambda t, u, lean: (x + R * u * math.cos(t + lean), y + R * u * math.sin(t + lean), z); p0, p1 = np.array(P(a, 1.0, 0)), np.array(P(b, 1.0, 0)); q0, q1 = np.array(P(a, 1.22, 0.10)) + (0, 0, H_ * 0.38), np.array(P(b, 1.22, 0.10)) + (0, 0, H_ * 0.38); s0, s1 = np.array(P(a, 0.95, 0.30)) + (0, 0, H_ * 0.72), np.array(P(b, 0.95, 0.2)) + (0, 0, H_ * 0.72); T = np.array(P((a + b) / 2, 0.55, 0.42)) + (0, 0, H_)
            for V in ((p0, p1, q1, q0), (q0, q1, s1, s0)): S.M.quad(*V, m); S.M.quad(*V[::-1], m)
            S.M.add([s0, s1, T], [(0, 1, 2), (2, 1, 0)], False, m)
def crescent(M, x, y, z, r, mat, side, t=0.8, cut=0.36):
    q = sg.Point(0, 0).buffer(r, quad_segs=10).difference(sg.Point(r * cut, r * 0.12).buffer(r * 0.86, quad_segs=10)); face(M, q, lambda u, v: (x + u, y - t / 2, z + v), mat); face(M, q, lambda u, v: (x + u, y + t / 2, z + v), mat, True)
    for p, n in zip(np.array(q.exterior.coords), np.array(q.exterior.coords)[1:]): M.quad((x + p[0], y + t / 2, z + p[1]), (x + n[0], y + t / 2, z + n[1]), (x + n[0], y - t / 2, z + n[1]), (x + p[0], y - t / 2, z + p[1]), side) if False else M.quad((x + p[0], y - t / 2, z + p[1]), (x + p[0], y + t / 2, z + p[1]), (x + n[0], y + t / 2, z + n[1]), (x + n[0], y - t / 2, z + n[1]), side) if sg.LinearRing(q.exterior.coords).is_ccw else M.quad((x + n[0], y - t / 2, z + n[1]), (x + n[0], y + t / 2, z + n[1]), (x + p[0], y + t / 2, z + p[1]), (x + p[0], y - t / 2, z + p[1]), side)
def star(M, x, y, z, r, n=14, seed=1):
    """Spikes in all directions with a lamp on every tip"""
    g = np.random.default_rng(seed); M.sphere(r * 0.24, 10, (x, y, z), mat=neon('#ffb03a'))
    for k in range(n * 2):
        c = 1 - 2 * (k + 0.5) / (n * 2); s = math.sqrt(1 - c * c); a = k * 2.39996; d = np.array([s * math.cos(a), s * math.sin(a), c]); L_ = r * (1.0 if k % 2 == 0 else 0.66); p = np.array([x, y, z]); u = np.cross(d, (0.31, 0.52, 0.79)); u /= np.linalg.norm(u); v = np.cross(d, u); m = (CYAN_N, PINK_N, WHITE_N)[k % 3]; B = [p + (u * math.cos(t) + v * math.sin(t)) * r * 0.055 + d * r * 0.2 for t in (0, 2.09, 4.19)]; M.add([*B, p + d * L_], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], False, m); M.sphere(r * 0.045, 5, tuple(p + d * L_), mat=neon('#ffe2b0', 8))
def basin(S, x0, x1, y0, y1, rim=CRW, jets=0, lights=None):
    """A water basin with jets"""
    M = S.M; t = 0.55; [M.box(a, b, 0.05, rim) for a, b in (((x0, y0, -0.8), (x1, y0 + t, 0.55)), ((x0, y1 - t, -0.8), (x1, y1, 0.55)), ((x0, y0 + t, -0.8), (x0 + t, y1 - t, 0.55)), ((x1 - t, y0 + t, -0.8), (x1, y1 - t, 0.55)))]; M.quad((x0 + t, y0 + t, 0.32), (x1 - t, y0 + t, 0.32), (x1 - t, y1 - t, 0.32), (x0 + t, y1 - t, 0.32), WTR); S.o.cbox(S.w((x0 + x1) / 2, (y0 + y1) / 2, -0.1), ((x1 - x0) / 2, 0.66, (y1 - y0) / 2), S.yaw); J = []
    for k in range(jets):
        x = x0 + (x1 - x0) * (k + 0.5) / jets; y = (y0 + y1) / 2; M.lathe([(0.16, 0.2), (0.12, 0.46), (0.05, 0.5)], 6, 'z', (x, y, 0), GLD_, caps=False); J.append(S.w(x, y, 0.5)); lights is not None and k % 2 == 0 and lights.append((*S.w(x, y)[[0, 2]], 11.0, (0.45, 0.85, 1.0), 0.8))
    return J
def snake(M, P, r, mats, head=True):
    """A great neon rattlesnake along the line P"""
    P = np.array(P, float); n = len(P); R = [r * (0.35 + 0.65 * min(1, i / (n * 0.25))) if i < n * 0.25 else r for i in range(n)]
    for k in range(n - 1): M.tube([P[k], P[k + 1]], [R[k], R[k + 1]], 8, mats[k % len(mats)], False)
    if head: d = P[-1] - P[-2]; d /= np.linalg.norm(d); h = P[-1]; M.tube([h, h + d * r * 1.2, h + d * r * 3.0, h + d * r * 4.2], [r, r * 1.75, r * 1.5, r * 0.5], 8, mats[0], True); [M.sphere(r * 0.34, 6, tuple(h + d * r * 2.2 + np.array([s * r * 0.95, -r * 0.7, r * 0.8])), mat=neon('#ffe9a0')) for s in (-1, 1)]; [M.tube([h + d * r * 4.1, h + d * r * 5.6 + np.array([0, 0, -r * 0.2]), h + d * r * 6.4 + np.array([0, 0, s * r * 0.5])], r * 0.10, 4, RED_N, False) for s in (-1, 1)]
def carpark_deck(S, x0, x1, y0, y1, n, h=3.0):
    """Open parking decks: slabs, breast walls and columns, with lamps under every ceiling"""
    M = S.M; dk = Mat('#23221f', 0.95, 0, 'concrete'); note(S, gp(S, rect(x0, x1, y0, y1)), n * h)
    for k in range(1, n + 1):
        z = k * h; M.box((x0, y0, z - 0.32), (x1, y1, z), 0, CRW2); [M.box(a, b, 0, CRW) for a, b in (((x0, y0 - 0.02, z), (x1, y0 + 0.18, z + 1.05)), ((x0, y1 - 0.18, z), (x1, y1 + 0.02, z + 1.05)), ((x0 - 0.02, y0, z), (x0 + 0.18, y1, z + 1.05)), ((x1 - 0.18, y0, z), (x1 + 0.02, y1, z + 1.05)))]
        for x in np.arange(x0 + 4, x1 - 2, 8.0): [M.box((x - 0.7, y - 0.08, z - 0.40), (x + 0.7, y + 0.08, z - 0.34), 0, WHITE_N) for y in (y0 + 2.5, y1 - 2.5)]
    M.box((x0 + 5, y0 + 5, -0.5), (x1 - 5, y1 - 5, n * h - 0.32), 0, dk)
    for x in np.linspace(x0 + 0.5, x1 - 0.5, max(2, int((x1 - x0) / 8) + 1)): [M.box((x - 0.3, y - 0.3, -0.8), (x + 0.3, y + 0.3, n * h), 0, CRW2) or S.o.cbox(S.w(x, y, 1.4), (0.3, 1.8, 0.3), S.yaw) for y in (y0 + 0.6, y1 - 0.6)]
    M.box((x0 + 1, y0 + 6, 0), (x0 + 6.5, y0 + 12, n * h + 3.2), 0, CRW2); S.o.cbox(S.w((x0 + x1) / 2, (y0 + y1) / 2, 1.5), ((x1 - x0) / 2 - 5, 2.5, (y1 - y0) / 2 - 5), S.yaw)
def palms(prop, S, H, X, y, sc=1.05): [prop('palm' if k % 3 else 'palm_b', *S.w(x, y)[[0, 2]], k * 1.7, sc * (0.9 + 0.2 * ((k * 37) % 10) / 10)) for k, x in enumerate(X)]
# ------------------------------------------------------------ the houses
def golden_derrick(S, C):
    """A tower of golden glass behind a drilling derrick that burns with light"""
    M = S.M; W = C['W'] / 2; t = T_('#8f7345'); hall(S, -36, 36, 26, 72, 11.0, T_('#6f5638'), BRZ, RUN_A, lights=C['lights'], r=C['r']); canopy(S, -15, 15, 9.5, 26, 5.6, lights=C['lights'])
    P = bow(0, 84, 66, 17, 7); mass(S, P, 0, 92.5, 'casino_gold', t, 0.31, par=2.4, mat=GLD_, gear='tower', r=C['r']); mass(S, rect(-7, 7, 100, 108), 0, 99, 'render_blank', t, 36.3, par=1.2, mat=GLD_)
    [strip(M, [(x, y - 0.35, z) for z in np.linspace(12, 94, 12)], 0.55, (0, -1, 0), RUN_A) for x, y in ((-33.0, 84.0), (33.0, 84.0))]; M.box((-31, 75.4, 94.5), (31, 76.2, 95.0), 0, STL); [beam(M, (x, 75.8, 92), (x, 75.8, 102), 0.3, STL) for x in np.arange(-28, 29, 8)]; letters(M, 'GOLDEN DERRICK', 'Righteous', 6.2, (0, 75.4, 95.4), AMBER_N, BRZ, 0.7, fit=62, back=BLKP)
    top = lattice_tower(S, -31, 13, 58, 11.5, 2.6, STL, RUN_A, 11); flame(S, -31, 13, top, 9.0, 2.2); panel_(M, 21, 38, 8.0, 15.5, 5.0, BLKP, RUN_A, 0.8); letters(M, 'GOLDEN', 'Righteous', 2.5, (29.5, 4.95, 12.0), AMBER_N, None, 0.08, fit=15); letters(M, 'DERRICK', 'Righteous', 2.5, (29.5, 4.95, 8.9), WHITE_N, None, 0.08, fit=15); letters(M, 'GOLDEN', 'Righteous', 2.5, (29.5, 5.85, 12.0), AMBER_N, None, 0.08, (-1, 0, 0), fit=15); letters(M, 'DERRICK', 'Righteous', 2.5, (29.5, 5.85, 8.9), WHITE_N, None, 0.08, (-1, 0, 0), fit=15)
    [M.box((x - 0.5, 5.0, -1), (x + 0.5, 5.8, 8.0), 0, GLD_) or S.o.cbox(S.w(x, 5.4, 3), (0.5, 4, 0.4), S.yaw) for x in (24, 35)]; letters(M, 'GOLDEN DERRICK CASINO', 'Righteous', 2.2, (0, 25.6, 7.4), AMBER_N, BRZ, 0.25, fit=52); to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 26)], door=(0, 24.0), parking=[rect(-W + 2, W - 2, 111, C['D'] - 2)], palms=[(x, 3.2) for x in (-18, -10, -2, 6, 14)])
def crucible(S, C):
    """A round tower that carries a bowl of fire"""
    M = S.M; W = C['W'] / 2; t = T_('#5b3a2c'); x, y = 0, 62; hall(S, -34, 34, 28, 50, 9.0, T_('#58372b'), Mat('#5a1f16', 0.5, 0, 'paintworn'), RUN_R, lights=C['lights'], col=(1.0, 0.6, 0.35), r=C['r']); mass(S, disc(x, y + 8, 31, 28), 0, 12.5, 'curtain_bronze', t, 0.33, par=1.0, low='casino_front')
    mass(S, disc(x, y + 8, 15.5, 24), 12.5, 84.0, 'curtain_bronze', t, 0.35, par=0.0); at = lambda r, a, z: (x + r * math.cos(a), y + 8 + r * math.sin(a), z)
    for z, r in ((13.2, 15.9), (36, 15.9), (60, 15.9), (83.0, 16.2)): A = np.linspace(0, 2 * math.pi, 25); [M.quad(at(r, a, z), at(r, b, z), at(r, b, z + 0.6), at(r, a, z + 0.6), RUN_R) for a, b in zip(A, A[1:])]
    M.lathe([(15.5, 83.6), (18.5, 87.0), (20.5, 91.0), (20.9, 92.4), (19.8, 92.4), (17.0, 88.5), (0, 87.0)], 28, 'z', (x, y + 8, 0), Mat('#6a3522', 0.45, 0, 'galv'), caps=False); A = np.linspace(0, 2 * math.pi, 29); [M.quad(at(21.0, a, 91.2), at(21.0, b, 91.2), at(21.0, b, 92.0), at(21.0, a, 92.0), RUN_A) for a, b in zip(A, A[1:])]; flame(S, x, y + 8, 88.5, 17.0, 11.0, 9)
    canopy(S, -13, 13, 10, 28, 5.4, RUN_R, Mat('#3a1712', 0.5, 0, 'paintworn'), lights=C['lights'], col=(1.0, 0.62, 0.36), tin=Mat('#7c3b24', 0.45, 0, 'galv')); letters(M, 'THE CRUCIBLE', 'Righteous', 2.4, (0, 27.6, 6.2), ORA_N, BLKP, 0.25, fit=44)
    M.box((-36, 5, -1), (-30.5, 6.6, 27), 0, Mat('#2a1512', 0.5, 0, 'paintworn')); S.o.cbox(S.w(-33.2, 5.8, 6), (2.8, 7, 0.8), S.yaw); [strip(M, [(X, yy, 0.5), (X, yy, 26.6)], 0.3, (0, s, 0), RUN_R) for X in (-35.7, -30.8) for yy, s in ((4.96, -1), (6.64, 1))]; tall(M, 'CRUCIBLE', 'Righteous', 2.3, (-33.25, 4.95, 2.6), ORA_N, None, 0.08); tall(M, 'CRUCIBLE', 'Righteous', 2.3, (-33.25, 6.65, 2.6), ORA_N, None, 0.08, right=(-1, 0, 0)); flame(S, -33.2, 5.8, 27, 5.5, 1.9, 6); to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 28)], door=(0, 26.4), parking=[rect(-W + 2, W - 2, 104, C['D'] - 2)], palms=[(x, 3.2) for x in (-22, -14, 14, 22, 30, 38)])
def cinder_palace(S, C):
    """Three pastel towers round a court with fountains"""
    M = S.M; W = C['W'] / 2; a, b = T_('#b58a78', 'painted'), T_('#9fae9f', 'painted'); hall(S, -38, 38, 40, 70, 9.5, T_('#b39a86'), ROSE, RUN_P, lights=C['lights'], col=(1.0, 0.72, 0.62), r=C['r'])
    for x0, x1, y0, y1, h, t in ((-38, -23, 40, 92, 40.3, a), (23, 38, 40, 92, 40.3, a), (-21, 21, 74, 90, 52.7, b)): mass(S, rect(x0, x1, y0, y1), 9.5 if y0 < 60 else 0, h, 'pastel_balcony', t, 0.42, par=1.0, mat=CRW, gear='hotel', r=C['r']); [strip(M, [(x0 + 0.1, y0 - 0.3, z), (x1 - 0.1, y0 - 0.3, z)], 0.35, (0, -1, 0), PINK_N) for z in (h - 0.6,)]
    for s in (-1, 1):                                        # stepped crowns
        for k, (g, z) in enumerate(((1.5, 3.4), (3.4, 6.4), (5.2, 9.0))): mass(S, rect(*sorted((s * 23 + s * g, s * 38 - s * g)), 40 + g, 40 + 14 - g), 40.3 + (0, 3.4, 6.4)[k], 40.3 + z, 'render_blank', a, 37.3, par=0.25, mat=CRW, solid=False)
        M.lathe([(0.35, 0), (0.12, 9.0), (0, 9.4)], 8, 'z', (s * 30.5, 47, 49.3), GLD_); M.sphere(0.7, 8, (s * 30.5, 47, 58.9), mat=PINK_N)
    n = 7; w = 4.4
    for k in range(n): x = (k - (n - 1) / 2) * w; AR = [(u, v) for u, v in archring_pts(1.65, 3.2, 10)]; [M.quad((x + p[0], 34, p[1]), (x + q[0], 34, q[1]), (x + q[0] * 1.18, 34, q[1] + 0.35), (x + p[0] * 1.18, 34, p[1] + 0.35), CRW) for p, q in zip(AR, AR[1:])]; M.box((x + w / 2 - 0.5, 33.6, -1), (x + w / 2 + 0.5, 34.6, 5.4), 0.04, CRW); S.o.cbox(S.w(x + w / 2, 34.1, 2.5), (0.5, 3.4, 0.5), S.yaw)
    M.box((-n * w / 2 - 0.6, 33.4, 5.4), (n * w / 2 + 0.6, 40, 6.3), 0, CRW); strip(M, [(-n * w / 2, 33.35, 5.85), (n * w / 2, 33.35, 5.85)], 0.3, (0, -1, 0), RUN_P); letters(M, 'CINDER PALACE', 'AbrilFatface', 3.3, (0, 73.4, 54.4), PINK_N, ROSE, 0.6, fit=40, back=BLKP); letters(M, 'Cinder Palace', 'Lobster', 2.6, (0, 33.3, 6.8), PINK_N, ROSE, 0.3, fit=28); J = basin(S, -22, 22, 8, 21, CRW, 9, C['lights'])
    M.box((-39.5, 4.5, -1), (-29, 5.5, 15), 0, ROSE); S.o.cbox(S.w(-34.2, 5, 6), (5.3, 7, 0.5), S.yaw); [strip(M, [(-39.2, y, 0.6), (-39.2, y, 14.7), (-29.3, y, 14.7), (-29.3, y, 0.6)], 0.28, (0, s, 0), RUN_P) for y, s in ((4.46, -1), (5.54, 1))]; [letters(M, w_, 'Lobster', h_, (-34.2, y, z), m, None, 0.06, r_, fit=8.6) for y, r_ in ((4.46, (1, 0, 0)), (5.54, (-1, 0, 0))) for w_, h_, z, m in (('Cinder', 2.6, 10.6, PINK_N), ('Palace', 2.6, 7.2, PINK_N), ('POOL', 1.2, 4.2, CYAN_N), ('SHOWS', 1.2, 2.0, WHITE_N))]; to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 40)], door=(0, 32.0), parking=[rect(-W + 2, W - 2, 95, C['D'] - 2)], palms=[(x, y) for y in (6.0, 23.0) for x in (-26, -19, -11.5, -4, 4, 11.5, 19, 26)], jets=J)
def archring_pts(a, sp, n=10): return [(-a, -1.0), (-a, sp)] + [(-a * math.cos(math.pi * k / n), sp + a * math.sin(math.pi * k / n)) for k in range(1, n)] + [(a, sp), (a, -1.0)]
def brass_coyote(S, C):
    """An old gambling saloon grown into a block, with a howling coyote on the roof"""
    M = S.M; W = C['W'] / 2; wd = Mat('#5c3a24', 0.85, 0, 'planks'); hall(S, -30, 16, 20, 58, 13.0, T_('#7a4a33', 'red'), Mat('#6a4526', 0.7, 0, 'planks'), RUN_A, 'brick_arch', C['lights'], r=C['r']); [M.box((x - 0.18, 16.6, -0.8), (x + 0.18, 16.96, 4.2), 0.01, wd) or S.o.cbox(S.w(x, 16.8, 2), (0.18, 2.6, 0.18), S.yaw) for x in np.arange(-29, 16, 5.6)]; M.box((-30.4, 16.4, 4.2), (16.4, 20, 4.5), 0, wd); strip(M, [(-30.2, 16.36, 4.35), (16.2, 16.36, 4.35)], 0.22, (0, -1, 0), RUN_A); S.o.solid([S.w(*p, 4.5) for p in rect(-30.4, 16.4, 16.4, 20)], (0, 1, 0))
    [M.box((x - 0.05, 16.7, 4.5), (x + 0.05, 16.8, 5.5), 0, wd) for x in np.arange(-30, 16.3, 0.9)]; M.box((-30.3, 16.66, 5.5), (16.3, 16.84, 5.6), 0, wd)
    dog = [(-5.2, 0), (-4.6, 3.6), (-5.6, 5.0), (-7.2, 5.6), (-6.4, 6.6), (-4.4, 6.4), (-3.0, 8.0), (-2.2, 10.6), (-3.2, 12.6), (-5.0, 15.4), (-4.3, 16.0), (-2.4, 14.4), (-1.9, 14.7), (-2.6, 16.2), (-1.8, 16.0), (-0.4, 14.2), (0.6, 13.2), (1.5, 13.9), (1.2, 12.0), (1.6, 9.6), (2.8, 6.4), (3.2, 3.2), (3.0, 0), (1.6, 0), (1.4, 3.0), (0.2, 5.0), (-1.0, 4.2), (-1.4, 0), (-2.8, 0), (-2.8, 3.4), (-3.6, 3.0), (-3.9, 0)]; q = sg.Polygon(dog).buffer(0); at = lambda u, v, y=19.0: (-7 + u * 0.85, y, 14.6 + v * 0.85); crescent(M, -10.5, 20.6, 27.5, 6.2, neon('#ffd98a'), BRZ, 0.4, 0.42); face(M, q, lambda u, v: at(u, v), ORA_N); face(M, q, lambda u, v: at(u, v, 19.3), BRZ, True); face(M, q.buffer(0.35).difference(q.buffer(0.02)), lambda u, v: at(u, v, 18.96), RUN_A)
    [beam(M, (x, 19.6, 12), (x, 19.6, 26), 0.3, STL) for x in (-10, -6.4)]; letters(M, 'THE BRASS COYOTE', 'Alfa', 2.6, (-7, 18.8, 9.4), AMBER_N, BRZ, 0.35, fit=42); canopy(S, 18, 37, 12, 24, 5.0, RUN_A, Mat('#6a4526', 0.7, 0, 'planks'), lights=C['lights'], tin=wd); carpark_deck(S, -38, 38, 72, C['D'] - 6, 5); letters(M, 'PARKING', 'BebasNeue', 3.0, (22, 71.8, 10.0), CYAN_N, BLKP, 0.2); tall(M, 'SALOON', 'Alfa', 1.5, (15.0, 15.8, 5.2), RED_N, BRZ, 0.3); mass(S, rect(18, 37, 26, 56), 0, 17, 'stucco_shutter', T_('#a98a63', 'fine'), 0.4, low='brick_entry', gear='hotel', r=C['r']); to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 20)], door=(-7, 18.4), parking=[rect(-W + 2, W - 2, 59, 71)], palms=[(x, 3.4) for x in (-34, -24, -14, -4, 6, 16)])
def sidewinder(S, C):
    """Dark glass, sharp corners, and a snake of light that climbs the front"""
    M = S.M; W = C['W'] / 2; g = T_('#26343a'); hall(S, -34, 34, 26, 60, 10.0, T_('#3a4246'), Mat('#14201f', 0.4, 0, 'smooth'), RUN_G, lights=C['lights'], col=(0.62, 1.0, 0.70), r=C['r']); mass(S, [(-34, 66), (-6, 60), (24, 68), (34, 82), (4, 78), (-28, 84)], 0, 64.6, 'curtain_blue', g, 0.36, par=1.6, mat=Mat('#1c2a2a', 0.4, 0, 'smooth'), gear='tower', r=C['r']); mass(S, [(-20, 63.2), (-6, 60.2), (10, 64.4), (4, 77), (-16, 80)], 64.6, 72, 'render_blank', g, 38.3, par=1.2)
    t = np.linspace(0, 1, 64); P = np.stack([-30 + 62 * t + 0.0 * t, 58.5 + 0 * t - 1.5 - 2 * np.abs(t - 0.45), 14 + 50 * t + 5.0 * np.sin(t * 17)], -1); P[:, 1] = np.minimum(P[:, 1], 25.0) if False else P[:, 1]; P[:, 1] = 58.0 - 0.0 * t; snake(M, P, 1.05, (GREEN_N, neon('#0f7a34'), GREEN_N, neon('#d8e04a'))); [beam(M, (P[k][0], 58.0, P[k][2]), (P[k][0], 63.0, P[k][2]), 0.25, STL) for k in range(4, 60, 9)]; letters(M, 'SIDEWINDER', 'Righteous', 3.1, (0, 25.5, 10.9), GREEN_N, BLKP, 0.35, fit=46, back=BLKP); canopy(S, -14, 14, 9, 26, 5.4, RUN_G, Mat('#14201f', 0.4, 0, 'smooth'), lights=C['lights'], col=(0.62, 1.0, 0.70), tin=Mat('#2a3a38', 0.4, 0, 'galv'))
    M.box((30, 5.0, -1), (31.4, 6.4, 24), 0, STL); M.box((37.2, 5.0, -1), (38.6, 6.4, 24), 0, STL); [S.o.cbox(S.w(x, 5.7, 4), (0.7, 5, 0.7), S.yaw) for x in (30.7, 37.9)]; panel_(M, 26.5, 42, 14, 24, 5.0, BLKP, RUN_G, 1.4); [letters(M, w_, 'Righteous', h_, (34.25, y, z), m, None, 0.07, r_, fit=13.5) for y, r_ in ((4.95, (1, 0, 0)), (6.45, (-1, 0, 0))) for w_, h_, z, m in (('SIDE', 3.0, 19.8, GREEN_N), ('WINDER', 3.0, 15.4, GREEN_N))]; to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 26)], door=(0, 24.2), parking=[rect(-W + 2, W - 2, 87, C['D'] - 2)], palms=[(x, 3.2) for x in (-36, -28, -20, 20)])
def cistern(S, C):
    """The old water tank of the town, turned into a sign, with a hotel behind"""
    M = S.M; W = C['W'] / 2; tk = Mat('#7e8f8c', 0.6, 0, 'paintworn'); hall(S, -36, 36, 34, 66, 9.0, T_('#6a8583'), TEAL, RUN_C, lights=C['lights'], col=(0.66, 0.92, 1.0), r=C['r']); mass(S, bow(0, 76, 72, 15, 5), 0, 51.2, 'hotel_slider', T_('#a7a295', 'painted'), 0.42, par=1.2, mat=CRW, gear='hotel', r=C['r']); [strip(M, [(x, 75.5, z) for z in np.linspace(10, 52, 8)], 0.4, (0, -1, 0), RUN_C) for x in (-35.6, 35.6)]
    x, y, zt = -27, 14, 26
    for a in range(6): t = math.pi * a / 3 + 0.3; p, q = (x + 7.2 * math.cos(t), y + 7.2 * math.sin(t)), (x + 5.0 * math.cos(t), y + 5.0 * math.sin(t)); beam(M, (*p, -1), (*q, zt), 0.6, tk); u = t + math.pi / 3; [beam(M, (x + (7.2 - 2.2 * k / 3) * math.cos(t), y + (7.2 - 2.2 * k / 3) * math.sin(t), zt * k / 3), (x + (7.2 - 2.2 * (k + 1) / 3) * math.cos(u), y + (7.2 - 2.2 * (k + 1) / 3) * math.sin(u), zt * (k + 1) / 3), 0.16, tk) for k in range(3)]; S.o.cbox(S.w(*p, 2), (0.35, 3, 0.35), S.yaw)
    M.lathe([(0.0, zt - 3.0), (3.4, zt - 2.0), (6.4, zt + 0.6), (7.0, zt + 2.6), (7.0, zt + 9.0), (7.3, zt + 9.2), (0.6, zt + 13.0), (0, zt + 13.4)], 24, 'z', (x, y, 0), tk, caps=False); A = np.linspace(0, 2 * math.pi, 25); [M.quad((x + 7.12 * math.cos(a), y + 7.12 * math.sin(a), z), (x + 7.12 * math.cos(b), y + 7.12 * math.sin(b), z), (x + 7.12 * math.cos(b), y + 7.12 * math.sin(b), z + 0.35), (x + 7.12 * math.cos(a), y + 7.12 * math.sin(a), z + 0.35), RUN_C) for z in (zt + 2.7, zt + 8.4) for a, b in zip(A, A[1:])]
    for r0 in (-1.571, 1.571, 0.0, 3.1416):                  # the name runs round the tank
        for i, ch in enumerate('CISTERN'): a = r0 + (i - 3) * 0.235; d = np.array([math.cos(a), math.sin(a), 0]); letters(M, ch, 'Righteous', 2.1, np.array([x, y, zt + 4.6]) + d * 7.02, CYAN_N, None, 0.1, right=(-d[1], d[0], 0))
    letters(M, 'THE CISTERN', 'Righteous', 2.5, (0, 33.5, 9.9), CYAN_N, BLKP, 0.3, fit=40, back=BLKP); canopy(S, -13, 13, 22, 34, 5.2, RUN_C, TEAL, lights=C['lights'], col=(0.66, 0.92, 1.0), tin=WHT); J = basin(S, -8, 38, 6, 17, CRW, 10, C['lights']); to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 34)], door=(0, 32.4), parking=[rect(-W + 2, W - 2, 94, C['D'] - 2)], palms=[(x, 19.6) for x in (-10, 18, 25, 32, 39)] + [(x, 3.4) for x in (-4, 5, 14, 23, 32)], jets=J)
def salt_moon(S, C):
    """White fins and a moon"""
    M = S.M; W = C['W'] / 2; w = T_('#a9aab0', 'painted'); hall(S, -34, 34, 28, 58, 9.0, T_('#7a7690'), Mat('#2b2744', 0.4, 0, 'smooth'), neon('#9a5cff', 7), lights=C['lights'], col=(0.80, 0.70, 1.0), r=C['r'])
    for k, (a, b, h) in enumerate(((-30, -12, 41), (-12, 10, 63), (10, 30, 48))): mass(S, rect(a, b, 66 - k % 2 * 4, 84), 0, h, 'fins_white', w, 0.36, par=1.2, mat=WHT, gear='tower', r=C['r']); [strip(M, [(x, 65.7 - k % 2 * 4, 4), (x, 65.7 - k % 2 * 4, h)], 0.3, (0, -1, 0), VIO_N) for x in (a + 0.2, b - 0.2)]
    crescent(M, -1, 74, 74.5, 8.6, neon('#dfe6ff'), WHT, 1.4); [beam(M, (x, 74, 62), (x, 74, 68), 0.5, STL) for x in (-4, 0)]; letters(M, 'SALT MOON', 'Righteous', 2.7, (0, 27.5, 9.9), WHITE_N, BLKP, 0.3, fit=40, back=BLKP); canopy(S, -14, 14, 11, 28, 5.2, neon('#b27cff', 7), Mat('#2b2744', 0.4, 0, 'smooth'), lights=C['lights'], col=(0.80, 0.70, 1.0), tin=WHT); M.lathe([(0.9, -1), (0.6, 20)], 10, 'z', (29, 6, 0), WHT); S.o.cbox(S.w(29, 6, 4), (0.8, 5, 0.8), S.yaw); crescent(M, 29, 6, 24.5, 4.4, neon('#dfe6ff'), WHT, 0.7); panel_(M, 23, 35, 12.2, 18.4, 5.4, Mat('#2b2744', 0.4, 0, 'smooth'), neon('#b27cff', 7), 1.2); [letters(M, w_, 'Righteous', 2.2, (29, y, z), WHITE_N, None, 0.07, r_, fit=10.5) for y, r_ in ((5.35, (1, 0, 0)), (6.65, (-1, 0, 0))) for w_, z in (('SALT', 15.6), ('MOON', 12.8))]; to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 28)], door=(0, 26.4), parking=[rect(-W + 2, W - 2, 87, C['D'] - 2)], palms=[(x, 3.4) for x in (-36, -28, -20, 18, 38)])
def comet_motel(S, C, W=None):
    """Two storeys round a pool, and a star on a mast"""
    M = S.M; W = C['W'] / 2; t = T_('#a9b3a4', 'painted'); u = T_('#b98d62', 'painted')
    for P in (rect(-38, -28, 12, 78), rect(28, 38, 12, 78), rect(-28, 28, 68, 78)): mass(S, P, 0, 5.8, 'motel_walk', t, 0.45, par=0.5, mat=ORA_ if False else TEAL)
    for x0, x1, y0, y1 in ((-28, -26.4, 12, 66.4), (26.4, 28, 12, 66.4), (-28, 28, 66.4, 68)): S.box((x0, y0, 2.75), (x1, y1, 2.92), CRW); M.box((x0, y0, 5.7), (x1, y1, 5.85), 0, TEAL)
    [M.box((s * 26.5 - 0.05, y - 0.05, -0.6), (s * 26.5 + 0.05, y + 0.05, 5.8), 0, WHT) for s in (-1, 1) for y in np.arange(12.4, 67, 4.2)]; [M.box((x - 0.05, 66.45, -0.6), (x + 0.05, 66.55, 5.8), 0, WHT) for x in np.arange(-25, 26, 4.2)]
    for a, b in (((-26.5, 12), (-26.5, 66.5)), ((26.5, 12), (26.5, 66.5)), ((-26.5, 66.5), (26.5, 66.5))): rails(S, [(*a, 2.92), (*b, 2.92)], 1.0, WHT, 1.4, False)
    J = basin(S, -9, 9, 30, 52, WHT, 0); M.quad((-8.4, 30.6, 0.34), (8.4, 30.6, 0.34), (8.4, 51.4, 0.34), (-8.4, 51.4, 0.34), Mat('#2aa6b8', 0.05, 0, 'smooth', 1, 0, 5) if False else Mat('#1f7f8c', 0.05, 0, 'smooth', flag=9)); mass(S, rect(-14, 6, 8, 20), 0, 4.6, 'mod_spandrel', u, 0.4, par=0.6, low=None, mat=TEAL); M.add([(-17, 4.5, 4.6), (9, 4.5, 5.6), (9, 21, 5.6), (-17, 21, 4.6), (-17, 4.5, 4.9), (9, 4.5, 5.9), (9, 21, 5.9), (-17, 21, 4.9)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False, TEAL); strip(M, [(-16.9, 4.46, 4.75), (8.9, 4.46, 5.75)], 0.2, (0, -1, 0), RUN_C); letters(M, 'OFFICE', 'Righteous', 0.7, (-4, 7.9, 3.3), CYAN_N, None, 0.1); C['lights'] += [(*S.w(x, y)[[0, 2]], 12.0, (0.75, 0.92, 1.0), 0.8) for x, y in ((-4, 6), (0, 41), (-24, 26), (24, 26), (-24, 52), (24, 52), (0, 63))]
    M.tube([(20, 6, -1), (22.5, 6, 25)], [0.6, 0.3], 8, TEAL, True); M.tube([(26, 6, -1), (22.8, 6, 25)], [0.5, 0.25], 8, ORA__, True); S.o.cbox(S.w(23, 6, 3), (2.6, 4, 0.6), S.yaw); star(M, 22.6, 6, 27.5, 5.6, 13); q = sg.Polygon([(-7.5, 0), (6.5, 0), (9.2, 2.2), (6.5, 4.4), (-7.5, 4.4), (-6.0, 2.2)]); [face(M, q, lambda u, v: (23 + u * s, y, 15.5 + v), Mat('#8a2c2a', 0.5, 0, 'paintworn'), s < 0) for y, s in ((5.2, 1), (6.8, -1))]; [letters(M, 'COMET', 'Righteous', 2.6, (23.3, y, 16.4), WHITE_N, None, 0.07, r_, fit=11.5) for y, r_ in ((5.18, (1, 0, 0)), (6.82, (-1, 0, 0)))]
    panel_(M, 17.5, 28.5, 10.4, 14.8, 5.4, TEAL, RUN_C, 1.2); [letters(M, w_, 'BebasNeue', 1.35, (23, y, z), m, None, 0.07, r_) for y, r_ in ((5.35, (1, 0, 0)), (6.65, (-1, 0, 0))) for w_, z, m in (('MOTEL  POOL', 12.9, CYAN_N), ('VACANCY', 10.9, RED_N))]; to(S, 'roof'); return dict(paved=[rect(-W, W, 0, 68)], door=(-4, 7.0), parking=[rect(-24, -11, 22, 64), rect(11, 24, 22, 64)], palms=[(-12, 28), (12, 28), (-12, 54), (12, 54), (-20, 3), (-10, 3), (34, 4)], back=80)
ORA__ = Mat('#b2552a', 0.6, 0, 'paintworn')
def chapel(S, x, y, C):
    """The chapel where one can get married at three in the morning"""
    M = S.M; w = Mat('#c4beb0', 0.8, 0, 'planks'); t = T_('#beb7a8', 'boards'); mass(S, rect(x - 5, x + 5, y, y + 14), 0, 4.2, 'render_blank', t, 37.2, par=0.0)
    for s in (-1, 1): M.quad(*[(x + s * a, b, z) for a, b, z in (((5.5, y - 0.6, 3.9), (0, y - 0.6, 8.6), (0, y + 14.6, 8.6), (5.5, y + 14.6, 3.9)) if s < 0 else ((0, y - 0.6, 8.6), (5.5, y - 0.6, 3.9), (5.5, y + 14.6, 3.9), (0, y + 14.6, 8.6)))][::-1] if False else [(x + s * a, b, z) for a, b, z in (((5.5, y + 14.6, 3.9), (5.5, y - 0.6, 3.9), (0, y - 0.6, 8.6), (0, y + 14.6, 8.6)) if s < 0 else ((5.5, y - 0.6, 3.9), (5.5, y + 14.6, 3.9), (0, y + 14.6, 8.6), (0, y - 0.6, 8.6)))], Mat('#8a6a72', 0.8, 0, 'shingle'))
    M.add([(x - 5, y, 4.2), (x + 5, y, 4.2), (x, y, 8.5)], [(0, 1, 2)], False, w); M.add([(x - 5, y + 14, 4.2), (x + 5, y + 14, 4.2), (x, y + 14, 8.5)], [(2, 1, 0)], False, w); M.box((x - 1.2, y - 1.4, 7.0), (x + 1.2, y + 1.0, 11.0), 0, w); M.add([(x - 1.5, y - 1.7, 11), (x + 1.5, y - 1.7, 11), (x + 1.5, y + 1.3, 11), (x - 1.5, y + 1.3, 11), (x, y - 0.2, 17.5)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], False, Mat('#8a6a72', 0.8, 0, 'shingle')); M.box((x - 1.2, y - 0.08, 0), (x + 1.2, y, 2.6), 0, Mat('#a4465a', 0.6, 0, 'paintworn'))
    A = np.linspace(0, 2 * math.pi, 40); hr = [(0.17 * 16 * math.sin(a) ** 3, 0.17 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in A]; q = sg.Polygon(hr).buffer(0); face(M, q.difference(q.buffer(-0.34)), lambda u, v: (x + u * 0.62, y - 1.46, 9.0 + v * 0.62 - 2.6), RED_N); letters(M, 'WEDDINGS', 'Lobster', 1.1, (x, y - 0.06, 3.0), PINK_N, None, 0.12); C['lights'].append((*S.w(x, y - 4)[[0, 2]], 13.0, (1.0, 0.66, 0.74), 0.9))
def boneyard(S, x0, x1, y0, y1, C):
    """Where the old signs of the town lie: letters and boards leaning on each other, some still flicker"""
    M = S.M; r = np.random.default_rng(5); W_ = [('CLUB', 'Righteous', RED_N), ('BAR', 'BebasNeue', None), ('EAT', 'Alfa', AMBER_N), ('LUCKY', 'Lobster', None), ('77', 'Alfa', PINK_N), ('STARDUST'[:4], 'Righteous', None), ('SLOTS', 'BebasNeue', CYAN_N), ('POOL', 'Pacifico', None), ('OPEN', 'BebasNeue', GREEN_N), ('JACK', 'Alfa', None), ('INN', 'Righteous', AMBER_N), ('K', 'Alfa', None), ('Q', 'AbrilFatface', RED_N), ('A', 'Alfa', None)]
    for i, (w, f, m) in enumerate(W_): x = x0 + 4 + (i % 5) * (x1 - x0 - 8) / 4 + r.normal(0, 0.8); y = y0 + 4 + (i // 5) * (y1 - y0 - 8) / 2.4; a = r.uniform(-0.35, 0.35); h = r.uniform(1.8, 3.4) * (1.5 if len(w) == 1 else 1); R = np.array([math.cos(a), math.sin(a), r.normal(0, 0.05)]); U = np.array([0.0, 0.30, 1.0]); U = U / np.linalg.norm(U); U = U - R * (U @ R); U /= np.linalg.norm(U); R /= np.linalg.norm(R); q = Mat(['#8a4a34', '#4f6d74', '#a08a52', '#6d3f4c', '#7a7a70'][i % 5], 0.8, 0, 'rust' if i % 3 == 0 else 'paintworn'); L_ = letters(M, w, f, h, (x, y, 0.05), m or q, q, 0.45, R, U, back=q); beam(M, (x, y + 0.5, h * 0.7), (x, y + 1.9, 0), 0.12, STL); S.o.cbox(S.w(x, y + 0.2, h * 0.4), (L_ / 2, h * 0.5, 0.4), S.yaw + a)
def welcome(S, C):
    """The sign at the southern end of the boulevard: an arrow over a burning well"""
    M = S.M; [M.tube([(x, 0, -1), (x * 0.55, 0, 11.6)], 0.22, 8, GLD_, False) for x in (-3.4, 3.4)]; [beam(M, (-3.4 + 0.42 * k, 0, 2.6 * k + 0.4), (3.4 - 0.42 * (k + 1), 0, 2.6 * (k + 1) + 0.4), 0.12, GLD_) for k in range(4)]; q = sg.Polygon([(-6.4, 0), (5.2, 0), (7.6, 2.6), (5.2, 5.2), (-6.4, 5.2), (-5.4, 2.6)])
    for y, s in ((-0.5, 1), (0.5, -1)): face(M, q, lambda u, v: (u * s, y, 7.2 + v), Mat('#7c241c', 0.5, 0, 'paintworn'), s < 0); face(M, q.difference(q.buffer(-0.28)), lambda u, v: (u * s, y - 0.04 * s, 7.2 + v), RUN_A, s < 0); letters(M, 'WELCOME TO', 'BebasNeue', 0.95, (0, y - 0.03 * s, 10.75), WHITE_N, None, 0.05, (s, 0, 0)); letters(M, 'CINDER WELLS', 'Righteous', 1.75, (0, y - 0.03 * s, 8.35), AMBER_N, None, 0.05, (s, 0, 0), fit=10.6)
    P = np.array(q.exterior.coords)[:-1]; [M.quad((p[0], 0.5, 7.2 + p[1]), (p[0], -0.5, 7.2 + p[1]), (n[0], -0.5, 7.2 + n[1]), (n[0], 0.5, 7.2 + n[1]), BRZ) for p, n in zip(P, np.roll(P, -1, 0))]; flame(S, 0, 0, 12.4, 4.6, 1.3, 6); S.o.cbox(S.w(0, 0, 2), (3.6, 3, 0.3), S.yaw); C['lights'].append((*S.pos, 13.0, (1.0, 0.75, 0.45), 0.9)); to(S, 'roof')
# ------------------------------------------------------------ smaller landmarks of the town
def arena(S, C):
    """The Bowl: a drum for fights and shows"""
    M = S.M; W = C['W'] / 2; R = min(W - 6, 36.0); y = R + 21; t = T_('#6c5a4c'); mass(S, disc(0, y, R, 32), 0, 15.2, 'fins_white', T_('#8d8378', 'painted'), 0.4, par=1.4, mat=Mat('#7c241c', 0.5, 0, 'paintworn'), low='casino_front')
    M.lathe([(R - 1.5, 15.6), (R * 0.72, 19.6), (R * 0.36, 22.2), (0, 23.0)], 32, 'z', (0, y, 0), Mat('#83796a', 0.6, 0, 'corrugated'), caps=False); A = np.linspace(0, 2 * math.pi, 33); at = lambda r, a, z: (r * math.cos(a), y + r * math.sin(a), z)
    for z, m in ((5.7, RUN_R), (15.9, RUN_A)): [M.quad(at(R + 0.42, a, z), at(R + 0.42, b, z), at(R + 0.42, b, z + 0.45), at(R + 0.42, a, z + 0.45), m) for a, b in zip(A, A[1:])]
    canopy(S, -14, 14, 6, 21 + R * 0.09, 5.3, RUN_R, Mat('#3a1712', 0.5, 0, 'paintworn'), lights=C['lights'], col=(1.0, 0.72, 0.5), tin=WHT); panel_(M, -13, 13, 8.0, 14.6, 9.0, BLKP, RUN_A, 0.9); letters(M, 'THE BOWL', 'Righteous', 2.9, (0, 8.94, 11.2), AMBER_N, None, 0.1, fit=23); letters(M, 'FIGHT NIGHT  SAT 9 PM', 'BebasNeue', 1.35, (0, 8.94, 8.75), WHITE_N, None, 0.08, fit=23)
    for k in range(4): a = math.pi * (0.25 + 0.5 * k); p = np.array(at(R * 0.86, a, 17.5)); M.tube([p, p + (0, 0, 9)], 0.16, 6, STL, True); M.box(p + (-1.5, -0.3, 8.6), p + (1.5, 0.3, 10.2), 0, STL); [M.box(p + (x - 0.4, -0.36, 8.8), p + (x + 0.4, -0.30, 9.4), 0, WHITE_N) for x in (-0.9, 0.0, 0.9)]
    to(S, 'roof'); return dict(paved=[rect(-W, W, 0, y - R * 0.55)], door=(0, 20.0 + R * 0.08), parking=[rect(-W + 2, W - 2, y + R + 3, C['D'] - 2)], palms=[(x, 3.3) for x in (-34, -26, -18, 18, 26, 34)])
def gateway(S, half, C, name='CINDER WELLS'):
    """The arch of light over the boulevard: two lattice masts and a bridge of letters"""
    M = S.M; hm, w = 15.5, 1.5; m = GLD_
    for s in (-1, 1):
        x = s * half; Q = [(x + a * w / 2, b * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [M.box((q[0] - 0.09, q[1] - 0.09, -0.8), (q[0] + 0.09, q[1] + 0.09, hm), 0, m) for q in Q]; M.box((x - 1.0, -1.0, -0.8), (x + 1.0, 1.0, 0.5), 0.05, CRW)
        for z in np.arange(0.6, hm - 0.4, 1.5):
            for i in range(4): a, b = Q[i], Q[(i + 1) % 4]; beam(M, (*a, z), (*b, z + 1.5), 0.07, m); beam(M, (*a, z), (*b, z), 0.07, m)
        [strip(M, [(x + a * (w / 2 + 0.12), b * (w / 2 + 0.12), 0.8), (x + a * (w / 2 + 0.12), b * (w / 2 + 0.12), hm)], 0.2, (0, b, 0), RUN_A) for a in (-1, 1) for b in (-1, 1)]; flame(S, x, 0, hm, 3.4, 0.9, 6); S.o.cbox(S.w(x, 0, 3), (0.95, 4, 0.95), S.yaw); C['lights'].append((*S.w(x, 0)[[0, 2]], 12.0, (1.0, 0.76, 0.42), 0.9))
    X = np.linspace(-half, half, 17); lo, hi = [9.0 + 2.6 * (1 - (x / half) ** 2) for x in X], [11.0 + 4.6 * (1 - (x / half) ** 2) for x in X]
    for y in (-0.55, 0.55):
        for i in range(16):
            for z in (lo, hi): beam(M, (X[i], y, z[i]), (X[i + 1], y, z[i + 1]), 0.16, m)
            beam(M, (X[i], y, lo[i]), (X[i + 1], y, hi[i + 1]) if i % 2 else (X[i], y, hi[i]), 0.08, m)
        for z in (lo, hi): strip(M, [(X[i], y * 1.24, z[i]) for i in range(17)], 0.22, (0, np.sign(y), 0), RUN_A)
    for i in range(17): beam(M, (X[i], -0.55, hi[i]), (X[i], 0.55, hi[i]), 0.08, m); beam(M, (X[i], -0.55, lo[i]), (X[i], 0.55, lo[i]), 0.08, m)
    for s in (1, -1): letters(M, name, 'Righteous', 2.7, (0, -0.75 * s, 12.05), AMBER_N, BRZ, 0.25, (s, 0, 0), fit=half * 1.5, back=BLKP)
    to(S, 'roof')
def watertower(S, name, r=5.0, h=23.0, body='#a9a08c', ink='#7a2f22'):
    """The tank everybody sees from afar, with the name of the place all round"""
    M = S.M; m = Mat(body, 0.7, 0, 'paintworn'); k_ = Mat(ink, 0.7, 0, 'paintworn'); rb = r * 1.12; rt = r * 0.80; P = lambda i, z: ((rb + (rt - rb) * z / h) * math.cos(math.pi * i / 3 + 0.26), (rb + (rt - rb) * z / h) * math.sin(math.pi * i / 3 + 0.26), z)
    for i in range(6):
        beam(M, P(i, -1.0), P(i, h), 0.34, m); S.o.cbox(S.w(*P(i, 1.5)), (0.25, 2.5, 0.25), S.yaw)
        for a, b in zip(np.linspace(0, h, 5), np.linspace(0, h, 5)[1:]): beam(M, P(i, b), P(i + 1, b), 0.14, m); beam(M, P(i, a), P(i + 1, b), 0.07, m); beam(M, P(i + 1, a), P(i, b), 0.07, m)
    M.lathe([(0.45, -0.5), (0.45, h - 1.5), (r * 0.55, h - 0.6), (r * 0.93, h + 0.8), (r, h + 2.0), (r, h + 7.4), (r * 1.05, h + 7.5), (r * 0.5, h + 9.6), (0.3, h + 10.6), (0, h + 10.8)], 24, 'z', (0, 0, 0), m, caps=False); A = np.linspace(0, 2 * math.pi, 25); W_ = lambda q, a, z: (q * math.cos(a), q * math.sin(a), z)
    [M.quad(W_(r * 0.98, b, h + 0.6), W_(r * 0.98, a, h + 0.6), W_(r + 0.9, a, h + 0.6), W_(r + 0.9, b, h + 0.6), m) or M.quad(W_(r * 0.98, a, h + 0.66), W_(r * 0.98, b, h + 0.66), W_(r + 0.9, b, h + 0.66), W_(r + 0.9, a, h + 0.66), m) for a, b in zip(A, A[1:])]; [M.tube([W_(r + 0.85, a, h + 0.66), W_(r + 0.85, a, h + 1.7)], 0.03, 3, m, False) for a in A[:-1]]; M.tube([W_(r + 0.85, a, h + 1.7) for a in A], 0.035, 3, m, False)
    n = len(name); da = 0.205 * 5.0 / r
    for r0 in (-1.5708, 1.5708):
        for i, ch in enumerate(name):
            if ch != ' ': a = r0 + (i - (n - 1) / 2) * da; d = np.array([math.cos(a), math.sin(a), 0]); letters(M, ch, 'Alfa', 1.55, np.array([0, 0, h + 3.9]) + d * (r + 0.03), k_, None, 0.03, right=(-d[1], d[0], 0))
    M.sphere(0.22, 6, (0, 0, h + 11.0), mat=neon('#ff2010', 0)); to(S, 'roof')
def motel(S, C, W, D, name, font, col, run, tint, sign=1, storeys=2):
    """An ordinary motel: a corner of rooms on two floors, a yard for the cars, a sign that promises more"""
    M = S.M; t = T_(tint, 'painted'); w = W / 2; h = 2.9 * storeys; s = sign; X = lambda a, b: rect(*sorted((s * a, s * b)), 0, 0)[0][0:1]
    x0, x1 = sorted((-s * w, -s * (w - 8.5))); mass(S, rect(x0, x1, 6, D), 0, h, 'motel_walk', t, 0.44, par=0.45, mat=TEAL); y0 = D - 8.5; a0, a1 = sorted((-s * (w - 8.5), s * w)); mass(S, rect(a0, a1, y0, D), 0, h, 'motel_walk', t, 0.47, par=0.45, mat=TEAL)
    g0, g1 = sorted((-s * (w - 8.5), -s * (w - 10.0))); rail_ = Mat('#c6c1b2', 0.6, 0, 'paintworn')
    for k in range(1, storeys): S.box((g0, 6, 2.9 * k - 0.16), (g1, y0 - 1.5, 2.9 * k), CRW); S.box((a0, y0 - 1.5, 2.9 * k - 0.16), (a1, y0, 2.9 * k), CRW); xr = -s * (w - 9.95); rails(S, [(xr, 6.0, 2.9 * k), (xr, y0 - 1.45, 2.9 * k)], 1.0, rail_, 1.5, False); rails(S, [(xr, y0 - 1.45, 2.9 * k), (s * w, y0 - 1.45, 2.9 * k)], 1.0, rail_, 1.5, False)
    M.box((g0, 6, h - 0.12), (g1, y0 - 1.6, h + 0.05), 0, TEAL); M.box((a0, y0 - 1.6, h - 0.12), (a1, y0, h + 0.05), 0, TEAL); [M.box((-s * (w - 9.95) - 0.05, y - 0.05, -0.4), (-s * (w - 9.95) + 0.05, y + 0.05, h), 0, rail_) for y in np.arange(6.3, y0 - 1.5, 4.2)]; [M.box((x - 0.05, y0 - 1.5, -0.4), (x + 0.05, y0 - 1.4, h), 0, rail_) for x in np.arange(a0 + 3.0, a1, 4.2)]; strip(M, [(a0, y0 - 1.64, h - 0.03), (a1, y0 - 1.64, h - 0.03)], 0.14, (0, -1, 0), run)
    xs = s * (w - 3.2); [M.box((xs + a - 0.14, 2.0, -0.8), (xs + a + 0.14, 2.3, 9.0), 0, STL) for a in (-1.7, 1.7)]; S.o.cbox(S.w(xs, 2.15, 2), (1.9, 3, 0.2), S.yaw); panel_(M, xs - 3.6, xs + 3.6, 4.6, 9.4, 1.85, TEAL, run, 0.6)
    for y, r_ in ((1.8, (1, 0, 0)), (2.5, (-1, 0, 0))): letters(M, name, font, 1.55, (xs, y, 7.2), col, None, 0.06, r_, fit=6.3); letters(M, 'MOTEL', 'BebasNeue', 0.95, (xs, y, 5.95), WHITE_N, None, 0.06, r_); letters(M, 'VACANCY', 'BebasNeue', 0.55, (xs, y, 5.0), RED_N, None, 0.06, r_)
    C['lights'] += [(*S.w(x, y)[[0, 2]], 11.0, (1.0, 0.84, 0.6), 0.7) for x, y in ((-s * (w - 12), 12), (-s * (w - 12), D * 0.55), (0, y0 - 4), (s * w * 0.6, y0 - 4))]; to(S, 'roof'); return dict(yard=rect(*sorted((-s * (w - 10.4), s * w)), 5.0, y0 - 2.2))
def courthouse(S, C):
    """The county court: mud walls, a gallery of arches and a tower with a clock"""
    M = S.M; t = T_('#b89f7e'); cr = Mat('#a89373', 0.9, 0, 'concrete'); mass(S, rect(-11, 11, 7, 23), 0, 9.6, 'adobe_vigas', t, 0.5, par=1.0, mat=cr, solid=True); [mass(S, rect(a, b, 9, 22), 0, 6.4, 'adobe_vigas', t, 0.52, par=0.8, mat=cr) for a, b in ((-27, -11), (11, 27))]
    for a, b in ((-27, -5.2), (5.2, 27)):                    # the gallery
        n = max(1, int(round((b - a) / 3.6))); w_ = (b - a) / n; M.box((a, 4.6, 4.15), (b, 9, 4.7), 0, cr); S.o.solid([S.w(*p, 4.7) for p in rect(a, b, 4.6, 9)], (0, 1, 0))
        for i in range(n):
            x = a + w_ * (i + 0.5); AR = archring_pts(w_ / 2 - 0.36, 2.3, 8); top_ = 4.2; [M.quad((x + p[0], 4.6, p[1]), (x + q[0], 4.6, q[1]), (x + q[0], 4.6, top_), (x + p[0], 4.6, top_), cr) for p, q in zip(AR[1:-1], AR[2:-1])]; [M.quad((x + p[0], 5.0, p[1]), (x + q[0], 5.0, q[1]), (x + q[0], 4.6, q[1]), (x + p[0], 4.6, p[1]), cr) for p, q in zip(AR[1:-1], AR[2:-1])]
        for i in range(n + 1): x = a + w_ * i; M.box((x - 0.36, 4.6, -0.8), (x + 0.36, 5.0, 4.2), 0, cr); S.o.cbox(S.w(x, 4.8, 1.7), (0.36, 2.5, 0.2), S.yaw)
    mass(S, rect(-5.2, 5.2, 4.6, 12), 0, 12.0, 'render_blank', t, 0.5, par=0.0); mass(S, rect(-3.4, 3.4, 5.4, 12.2), 12.0, 18.4, 'render_blank', t, 0.5, par=0.5, mat=cr, solid=False)
    [M.box((x - 0.55, y - 0.55, 18.4), (x + 0.55, y + 0.55, 22.4), 0, cr) for x in (-2.6, 2.6) for y in (6.2, 11.4)]; M.box((-3.5, 5.3, 22.4), (3.5, 12.3, 23.1), 0, cr); M.lathe([(3.2, 23.1), (3.0, 24.6), (2.1, 26.0), (0.9, 26.8), (0.0, 27.1)], 16, 'z', (0, 8.8, 0), Mat('#8a4a34', 0.7, 0, 'tar'), caps=False); M.tube([(0, 8.8, 27.0), (0, 8.8, 31.0)], 0.05, 5, STL, False); M.lathe([(0.0, 19.2), (0.9, 19.3), (0.75, 20.6), (0.3, 21.1), (0.0, 21.2)], 10, 'z', (0, 8.8, 0), GLD_, caps=False)
    for y, r_, o_ in ((5.36, 1, -1), (12.24, -1, 1)):        # clock faces
        q = sg.Point(0, 0).buffer(1.7, quad_segs=8); face(M, q, lambda u, v: (u * r_, y, 15.6 + v), Mat('#d8cfb8', 0.5, 0, 'smooth', 1, 0, 5), r_ < 0); [face(M, af.rotate(sg.box(-0.06, 1.25, 0.06, 1.55), -30 * k, origin=(0, 0)), lambda u, v: (u * r_, y + o_ * 0.02, 15.6 + v), BLKP, r_ < 0) for k in range(12)]; [face(M, af.rotate(sg.box(-0.07, -0.2, 0.07, l_), a_, origin=(0, 0)), lambda u, v: (u * r_, y + o_ * 0.03, 15.6 + v), BLKP, r_ < 0) for l_, a_ in ((0.85, -300), (1.3, -60))]
    M.box((-1.5, 4.5, 0), (1.5, 4.62, 3.3), 0, Mat('#4a3322', 0.8, 0, 'planks')); letters(M, 'CINDER COUNTY COURT', 'PlayfairSC', 0.85, (0, 4.55, 9.9), Mat('#4a2f20', 0.7, 0, 'paintworn'), None, 0.06, fit=9.6); [S.box((-3.2 - 0.35 * k, 4.6 - 0.35 * (k + 1), -0.8), (3.2 + 0.35 * k, 4.6 - 0.35 * k, 0.32 - 0.16 * k), cr) for k in range(2)]; C['lights'] += [(*S.w(x, 3.0)[[0, 2]], 12.0, (1.0, 0.80, 0.52), 0.85) for x in (-20, -9, 9, 20)]; to(S, 'roof'); return dict(door=(0, 3.0))
def board(S, text, sub, bg='#7c241c', fg='#e9d9b0', W=11.0, H_=4.2, z=5.2, font='Alfa', back=None, lit=True, surf='trim'):
    """A billboard beside the road"""
    M = S.M; b = Mat(bg, 0.7, 0, 'paintworn'); f = Mat(fg, 0.6, 0, 'smooth', 1, 0, 5) if lit else Mat(fg, 0.6, 0, 'paintworn'); f.col = np.asarray(f.col) * (0.30 if lit else 1.0); [M.box((x - 0.16, 0.12, -1.0), (x + 0.16, 0.44, z + H_ - 0.3), 0, RUST) or S.o.cbox(S.w(x, 0.28, 2), (0.18, 3, 0.18), S.yaw) for x in (-W * 0.32, W * 0.32)]; M.box((-W / 2, -0.12, z), (W / 2, 0.12, z + H_), 0, b); M.box((-W / 2 - 0.15, -0.17, z - 0.15), (W / 2 + 0.15, 0.17, z), 0, WHT); M.box((-W / 2 - 0.15, -0.17, z + H_), (W / 2 + 0.15, 0.17, z + H_ + 0.15), 0, WHT); M.box((-W / 2, -0.95, z - 0.32), (W / 2, -0.15, z - 0.25), 0, STL)
    T = [(1, -0.13, text, sub)] + ([(-1, 0.13, *back)] if back else [])
    for s, y, a, c in T: letters(M, a, font, H_ * (0.42 if c else 0.5), (0, y, z + H_ * (0.44 if c else 0.27)), f, None, 0.01, (s, 0, 0), fit=W * 0.9); c and letters(M, c, 'BebasNeue', H_ * 0.2, (0, y, z + H_ * 0.13), f, None, 0.01, (s, 0, 0), fit=W * 0.86)
    [M.box((x - 0.2, -0.95, z - 0.25), (x + 0.2, -0.7, z - 0.08), 0, neon('#ffe6b8', 5)) for x in np.linspace(-W * 0.38, W * 0.38, 4)] if lit else None; to(S, surf)
RUST = Mat('#6a4a38', 0.85, 0, 'rust')
