"""Aldermoor's landmarks: the city wall with its gates and towers, the market place, the minster and its close. Original designs."""
from specials2 import *
import layout as LY
BLANK = TX['render_blank']; LANC = TX['stone_lancet']; ASH = (WI['ashlar'], srgb('#8d8678')); STN = (WI['blocks'], srgb('#8b8270')); PALE = (WI['ashlar'], srgb('#979082'))
KS = Mat('#7d7668', 0.88, 0, 'stone'); KSL = Mat('#8f897b', 0.86, 0, 'stone'); KSD = Mat('#605a4e', 0.9, 0, 'stone'); LEAD = Mat('#5c6468', 0.62, 0, 'galv'); OAKD = Mat('#3a2a1c', 0.8, 0, 'planks'); IRN = Mat('#1d1f20', 0.5, 0, 'paintworn'); DARK = Mat('#0b0c0d', 0.7); SLT = Mat('#474c50', 0.82, 0, 'shingle')
LAMPG = Mat('#ffd9a0', 0.4, 0, 'smooth', 1)
def V3(p, y): return np.array([p[0], y, p[1]])
def fpoly(o, P, N, uv, tile, tint, seed, ya, I=None):
    """A flat piece of wall on the facade surface"""
    P = np.asarray(P, float); a = np.clip((P[:, 1] - ya) / 20, 0, 1); o.facade.add(P, N, uv, (tile + 64 * tint[0], seed), np.column_stack([np.tile(tint[1], (len(P), 1)), a]), I if I is not None else [(0, k, k + 1) for k in range(1, len(P) - 1)])
def panel(S, rings, f, n, tint=ASH, tile=BLANK, seed=0.3, ya=None, s=3.2, org=(0.0, 0.0), solid=True):
    """Wall with openings: outlines in two dimensions (metres), f maps them into the frame of the site, n = normal there"""
    rs = [np.asarray(r, float) for r in rings]; V = np.vstack(rs); I = ec.triangulate_float64(V, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3); P = np.array([S.w(*f(a, b)) for a, b in V]); N = S.w(*n) - S.w(0, 0, 0); fpoly(S.o, P, N, np.stack([(V[:, 0] - org[0]) / s, (org[1] - V[:, 1]) / s], -1), tile, tint, seed, S.y if ya is None else ya, I); solid and S.o.solid(P, N, [tuple(t) for t in I])
def bays(S, a, b, z0, z1, n, tint=ASH, tile=LANC, seed=33.4, rows=1, ya=None, solid=True):
    """A straight stretch of wall from a to b (x, y in the frame of the site), n windows wide; it faces the right-hand side of a -> b seen from above in the game"""
    A, B_ = S.w(*a, 0), S.w(*b, 0); wall(S.o.facade, A[[0, 2]], B_[[0, 2]], S.y + z0, S.y + z1, tile, n, 0, rows, tint, seed, S.y if ya is None else ya); d = B_ - A; solid and S.o.solid([A + (0, z0, 0), B_ + (0, z0, 0), B_ + (0, z1, 0), A + (0, z1, 0)], (d[2], 0, -d[0]))
def tudor(a, r, n=14):
    """Upper edge of a flat pointed arch: half width a, rise r, from left to right"""
    x = np.linspace(-1, 1, n + 1); return np.stack([x * a, r * (0.86 * np.sqrt(np.clip(1 - x * x, 0, 1)) + 0.14 * (1 - np.abs(x)))], -1)
def pointed(a, h, n=8):
    """Upper edge of a steep pointed arch: half width a, rise h"""
    c = (h * h - a * a) / (2 * a); R_ = a + c; t = math.asin(min(h / R_, 1.0)); L_ = [(c - R_ * math.cos(t * i / n), R_ * math.sin(t * i / n)) for i in range(n + 1)]; return np.array(L_ + [(-x, z) for x, z in L_[-2::-1]])
def arch_through(S, x0, a, y0, y1, spring, curve, mat=KSL, ring_=0.45, base=-0.5, jamb=True):
    """Inside of an arched passage: jambs, vault, and a ring of dressed stones on both faces"""
    M = S.M; C = curve + (x0, spring); q = 1 / KIT_M[mat.layer]
    for (xa, za), (xb, zb) in zip(C, C[1:]): M.quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), mat)          # looks down
    if jamb: M.quad((x0 - a, y0, base), (x0 - a, y0, spring), (x0 - a, y1, spring), (x0 - a, y1, base), mat); M.quad((x0 + a, y0, spring), (x0 + a, y0, base), (x0 + a, y1, base), (x0 + a, y1, spring), mat); [S.o.solid([S.w(x0 + s * a, y0, base), S.w(x0 + s * a, y1, base), S.w(x0 + s * a, y1, spring), S.w(x0 + s * a, y0, spring)], S.w(-s, 0, 0) - S.w(0, 0, 0)) for s in (-1, 1)]
    if ring_:
        d = np.gradient(C, axis=0); n = np.stack([-d[:, 1], d[:, 0]], -1); n /= np.linalg.norm(n, axis=1, keepdims=True); O = C + n * ring_
        for y, s in ((y0 - 0.06, -1), (y1 + 0.06, 1)):
            for i in range(len(C) - 1):
                V = [(C[i][0], y, C[i][1]), (C[i + 1][0], y, C[i + 1][1]), (O[i + 1][0], y, O[i + 1][1]), (O[i][0], y, O[i][1])]; M.quad(*(V if s < 0 else V[::-1]), mat); y_ = y - s * 0.06; W = [(O[i][0], y, O[i][1]), (O[i + 1][0], y, O[i + 1][1]), (O[i + 1][0], y_, O[i + 1][1]), (O[i][0], y_, O[i][1])]; M.quad(*(W if s < 0 else W[::-1]), mat)
FLOOD = {}
def flooded(m):
    """The same stone, but with lamps shining up at it after dark"""
    if m.flag or m.layer != L['stone']: return m
    if id(m) not in FLOOD: import copy; q = copy.copy(m); q.flag = 6; FLOOD[id(m)] = q; FLOOD[id(q)] = q
    return FLOOD[id(m)]
def to(S, surf='trim', flood=False):
    if flood: S.M.mat = [flooded(m) for m in S.M.mat]
    put(getattr(S.o, surf), kit_arrays(S.M), (S.pos[0], S.y, S.pos[1]), S.yaw); S.M = Mesh()
def wall_lamp(o, c, y, yaw, sc=1.0):
    """A small iron lantern on a bracket; -y of its frame looks away from the wall"""
    M = Mesh(); M.box((-0.05, -0.02, -0.25), (0.05, 0.02, 0.25), 0, IRN); rod_(M, (0, -0.02, 0.12), (0, -0.42, 0.20), 0.016, IRN); rod_(M, (0, -0.02, -0.12), (0, -0.30, 0.17), 0.012, IRN); M.lathe([(0.02, 0.16), (0.13, 0.02), (0.13, 0.0)], 6, 'z', (0, -0.42, 0.0), IRN); M.lathe([(0.075, -0.30), (0.115, 0.0)], 6, 'z', (0, -0.42, 0.0), LAMPG, caps=False, smooth=False); M.lathe([(0.0, -0.36), (0.085, -0.33), (0.08, -0.30)], 6, 'z', (0, -0.42, 0.0), IRN); put(o.trim, kit_arrays(M), (c[0], y, c[1]), yaw, sc)
def rod_(M, a, b, r, m, n=5): M.tube([a, b], r, n, m, False)
def merlons(M, a, b, y, z, t, mat=KSL, w=1.25, g=0.72, h=0.95, axis='x'):
    """Battlements between a and b along one axis at depth y..y+t, standing on z"""
    n = max(1, int(round((b - a + g) / (w + g)))); st = (b - a + g) / n
    for i in range(n):
        u, v = a + i * st, a + i * st + st - g; lo, hi = ((u, y, z), (v, y + t, z + h)) if axis == 'x' else ((y, u, z), (y + t, v, z + h)); M.box(lo, hi, 0, mat, skip='z'); lo, hi = np.array(lo) - (0.04, 0.04, 0), np.array(hi) + (0.04, 0.04, 0.10); lo[2] = z + h; M.box(lo, hi, 0, mat, skip='z')
# ------------------------------------------------------------ the city wall
TH = 1.6; UP = 6.2                                            # half thickness; how high the walk lies over the street
def city_wall(cell, H, W, centre, streets, gates, nodes, lights, prop, hy):
    P = LY.resample(np.array(sg.polygon.orient(W, 1).exterior.coords), 0.5)[:-1]; n = len(P); L_ = n * 0.5; e = np.roll(P, -3, 0) - np.roll(P, 3, 0); e /= np.hypot(*e.T)[:, None]; N = np.stack([e[:, 1], -e[:, 0]], -1); g = H(P[:, 0], P[:, 1]) + CURB; k = 60; pad = np.r_[g[-k * 3:], g, g[:k * 3]]
    from scipy import ndimage as ndi
    lev = ndi.gaussian_filter1d(pad, 36)[k * 3:-k * 3] + UP; ln = sg.LineString(np.vstack([P, P[:1]])); X = []; gp = {k_: np.array(nodes[v]) for k_, v in gates.items()}
    for ed in streets:
        q = sg.LineString(ed['pts']).intersection(ln)
        if q.is_empty: continue
        q = np.array(getattr(q, 'geoms', [q])[0].coords[0]); i = int(np.argmin(np.hypot(*(P - q).T))); pt = np.asarray(ed['pts']); j = int(np.clip(np.argmin(np.hypot(*(pt - q).T)), 1, len(pt) - 2)); v = pt[j + 1] - pt[j - 1]; v = v / np.hypot(*v); v = v if v @ N[i] > 0 else -v; ph = math.acos(min(1.0, v @ N[i])); gate = next((k_ for k_, w in gp.items() if min(np.hypot(*(np.array(nodes[ed['a']]) - w)), np.hypot(*(np.array(nodes[ed['b']]) - w))) < 2), None)
        a = 14.6 if gate else (ed['hw'] + 2.1) / math.cos(ph) + TH * math.tan(ph) + 0.12; X.append(dict(i=i, p=q, v=v, gate=gate, a=a, e=ed))
    X.sort(key=lambda t: t['i']); at = lambda i: i % n; stairs = []; lw = []
    for x in X:
        y = float(H(*x['p']))
        if x['gate']: x['walk'] = float(lev[x['i']]) - y - CURB; gatehouse(cell(*x['p']), x['p'], y + CURB, yawof(x['v']), x['walk'], lights)
        else: arch_bridge(cell, x, P, N, lev, H, n, lights)
    for x, z in zip(X, X[1:] + X[:1]):
        i0, i1 = x['i'] + int(round(x['a'] * 2)), z['i'] - int(round(z['a'] * 2)); i1 += n if i1 < i0 else 0; m = i1 - i0; ks = max(1, int(round(m / 6))); st = [i0 + int(round(m * q / ks)) for q in range(ks + 1)]; bast = []; nb = int((m * 0.5) // 58)
        for b in range(nb): bast.append(i0 + int(m * (b + 1) / (nb + 1)))
        sset = [i0 + 8] if x['gate'] else []; sset += [i1 - 8 - 21] if z['gate'] else []                # flights of steps next to the gates; 21 half metres long
        for f0 in sset: steps_up(cell, P, N, e, lev, H, f0, 1 if f0 == i0 + 8 else -1, n)
        for a, c in zip(st, st[1:]):
            ia, ic = at(a), at(c); p, q, na, nc = P[ia], P[ic], N[ia], N[ic]; o = cell(*((p + q) / 2)); ya, yc = lev[ia], lev[ic]; l = np.hypot(*(q - p)); s0 = a * 0.5; base = 0.0; mid = (a + c) / 2; nb_ = any(abs(mid - b) < 7.4 for b in bast); st_ = next((f0 for f0 in sset if f0 - 1 <= mid <= f0 + 22), None); top_ = [(f0 + 21 if f0 == i0 + 8 else f0) for f0 in sset]
            o.vol(sg.polygon.orient(sg.Polygon([p - na * TH, q - nc * TH, q + nc * TH, p + na * TH])).exterior.coords[:-1], min(float(H(*p)), float(H(*q))) - 1.0, min(ya, yc))
            for off, sg_ in ((TH, 1), (-TH, -1)):            # both faces
                a3, c3 = p + na * off, q + nc * off; ga, gc = float(H(*(a3 + na * 0.3 * sg_))) - 0.5, float(H(*(c3 + nc * 0.3 * sg_))) - 0.5; ta, tc = ya + (1.02 if sg_ > 0 else 0.0), yc + (1.02 if sg_ > 0 else 0.0); fpoly(o, [V3(a3, ga), V3(c3, gc), V3(c3, tc), V3(a3, ta)], (*(na * sg_),)[:1] + (0, (na * sg_)[1]), [(s0 / 3.2, (ta - ga) / 3.2), ((s0 + l) / 3.2, (tc - gc) / 3.2), ((s0 + l) / 3.2, 0), (s0 / 3.2, 0)], BLANK, STN if (a // 90) % 2 else ASH, 0.31, ga + 0.5); o.solid([V3(a3, ga), V3(c3, gc), V3(c3, tc), V3(a3, ta)], ((na * sg_)[0], 0, (na * sg_)[1]))
            F = lambda off, y_: [V3(p + na * off[0], ya + y_), V3(q + nc * off[0], yc + y_), V3(q + nc * off[1], yc + y_), V3(p + na * off[1], ya + y_)]; fl = lambda S_, off, y_, m_, up=1: S_.quad(*F(off, y_), (0, up, 0), [(s0 / 2.4, off[0] / 2.4), ((s0 + l) / 2.4, off[0] / 2.4), ((s0 + l) / 2.4, off[1] / 2.4), (s0 / 2.4, off[1] / 2.4)], (m_.layer, m_.rough), (*m_.col, 0.9))
            in_ = TH - 0.45; fl(o.trim, (-TH, in_ if not nb_ else TH), 0.0, KSD); o.solid(F((-TH, TH), 0.0), (0, 1, 0)); ym = (ya + yc) / 2; mp = (p + q) / 2; nm = (na + nc) / 2; nm = nm / np.hypot(*nm); yw = yawof(nm); lx = l / 2 + 0.03
            M = Mesh()
            if not nb_:
                fl(o.trim, (in_, TH), 1.02, KSL); M.quad((-lx, 0, 0), (lx, 0, 0), (lx, 0, 1.02), (-lx, 0, 1.02), KS); put(o.trim, kit_arrays(M), (*(mp + nm * in_),)[:1] + (ym, (mp + nm * in_)[1]), yw + math.pi); M = Mesh(); merlons(M, -lx + 0.36, lx - 0.36, -0.45, 0.0, 0.45); put(o.trim, kit_arrays(M), ((mp + nm * in_)[0], ym + 1.02, (mp + nm * in_)[1]), yw); o.cbox(((mp + nm * (TH - 0.22))[0], ym + 0.98, (mp + nm * (TH - 0.22))[1]), (lx, 0.98, 0.22), yw); M = Mesh()
            M.box((-lx, -0.10, -0.12), (lx, 0.0, 0.10), 0, KSL, skip='xXY'); put(o.trim, kit_arrays(M), ((mp + nm * TH)[0], ym - 0.05, (mp + nm * TH)[1]), yw)            # string course
            gap_ = any(abs(mid - t) < 3.2 for t in top_) or (x['gate'] and mid - i0 < 6) or (z['gate'] and i1 - mid < 6)
            if not gap_: M = Mesh(); M.box((-lx, 0.0, 0.0), (lx, 0.30, 0.82), 0, KS, skip='zxX'); M.box((-lx, -0.04, 0.82), (lx, 0.34, 0.90), 0, KSL, skip='zxX'); c_ = mp - nm * (TH - 0.30); put(o.trim, kit_arrays(M), (c_[0], ym, c_[1]), yw); c_ = mp - nm * (TH - 0.15); o.cbox((c_[0], ym + 0.45, c_[1]), (lx, 0.45, 0.15), yw)
            if not nb_ and int(a) % 4 == 0: M = Mesh(); zz = -2.6; M.box((-0.30, -0.05, zz - 0.75), (0.30, 0.0, zz + 0.75), 0, KSL, skip='Y'); M.box((-0.07, -0.065, zz - 0.55), (0.07, -0.05, zz + 0.55), 0, DARK, skip='Y'); put(o.trim, kit_arrays(M), ((mp + nm * TH)[0], ym, (mp + nm * TH)[1]), yw)
        for b in bast: bastion(cell(*P[at(b)]), P[at(b)] + N[at(b)] * (TH - 0.3), N[at(b)], float(lev[at(b)]), H)
        for a in range(i0 + 22, i1 - 10, 52): q = P[at(a)] - N[at(a)] * TH; wall_lamp(cell(*q), q, float(lev[at(a)]) - 2.4, yawof(-N[at(a)])); lights.append((*(q - N[at(a)] * 1.4), 10.0, (1.0, 0.76, 0.46), 0.6))
    print('city wall', round(L_), 'm, openings', [(x['gate'] or x['e']['name'], round(x['a'], 1)) for x in X], flush=True); return X
def bastion(o, c, n, y, H, R_=3.9):
    """A half-round tower on the outside; its platform is part of the walk"""
    a = np.radians(np.linspace(-90, 90, 9)); u = np.array([-n[1], n[0]]); Q = [c + n * R_ * math.cos(t) + u * R_ * math.sin(t) for t in a]; q_ = 1 / 2.4; lo = min(float(H(*p)) for p in Q) - 0.5; M = Mesh(); flat(o.trim, sg.Polygon(Q + [c - n * 0.3]).buffer(0), y + 0.005, KSD, 0.9); o.collide([V3(p, y) for p in Q + [c]], [(k + 1, k, len(Q)) for k in range(len(Q) - 1)] + [(k, k + 1, len(Q)) for k in range(len(Q) - 1)])
    for k, (p, q) in enumerate(zip(Q, Q[1:])):
        l = np.hypot(*(q - p)); m = (p + q) / 2; nn = m - c; nn = nn / np.hypot(*nn); fpoly(o, [V3(p, lo), V3(q, lo), V3(q, y + 1.02), V3(p, y + 1.02)], (nn[0], 0, nn[1]), [(k * l / 3.2, (y + 1.02 - lo) / 3.2), ((k + 1) * l / 3.2, (y + 1.02 - lo) / 3.2), ((k + 1) * l / 3.2, 0), (k * l / 3.2, 0)], BLANK, ASH, 0.33, lo + 0.5); o.solid([V3(p, lo), V3(q, lo), V3(q, y + 1.02), V3(p, y + 1.02)], (nn[0], 0, nn[1])); B = Mesh(); h = l / 2; B.box((-h, 0.0, 0), (h, 0.42, 1.02), 0, KSL, skip='zy'); B.box((-h - 0.05, -0.10, -0.17), (h + 0.05, 0.0, 0.05), 0, KSL, skip='xXY'); B.box((-h + 0.34, 0, 1.02), (h - 0.34, 0.42, 1.98), 0, KSL, skip='z'); B.box((-h + 0.30, -0.04, 1.98), (h - 0.30, 0.46, 2.08), 0, KSL, skip='z'); k % 2 == 1 and B.box((-0.07, -0.02, -2.9), (0.07, 0.0, -1.7), 0, DARK, skip='Y'); put(o.trim, kit_arrays(B), V3(m, y), yawof(nn)); mm = m - nn * 0.21; o.cbox((mm[0], y + 0.98, mm[1]), (h, 0.98, 0.21), yawof(nn))
def steps_up(cell, P, N, e, lev, H, f0, sgn, n):
    """A flight of stone steps on the inside of the wall; f0 = first index, 21 half metres long; sgn = 1 climbs with the index"""
    i = f0 % n; j = (f0 + 21) % n; lo_i, hi_i = (i, j) if sgn > 0 else (j, i); p, q = P[lo_i] - N[lo_i] * TH, P[hi_i] - N[hi_i] * TH; nn = -(N[i] + N[j]) / 2; nn = nn / np.hypot(*nn); d = q - p; l = np.hypot(*d); d = d / l; g = float(H(*(p + nn * 0.7))) + CURB; top = float(lev[hi_i]); k = int(round((top - g) / 0.175)); o = cell(*((p + q) / 2)); M = Mesh(); S = Site(o, p, g, yawof(nn)); sx = 1 if (S.w(1, 0, 0) - S.w(0, 0, 0))[[0, 2]] @ d > 0 else -1; go = (l - 0.2) / k
    for t in range(k): xa, xb = sorted((sx * go * t, sx * (go * (t + 1) + (0.0 if t < k - 1 else 0.2)))); M.box((xa, -1.45, -0.6), (xb, 0, (t + 1) * (top - g) / k), 0, KS, skip='zY')
    rl = [(sx * go * (t + 0.5), -1.38, (t + 1) * (top - g) / k) for t in range(0, k, 5)] + [(sx * (l - 0.1), -1.38, top - g)]; [M.box((x - 0.018, y - 0.018, z), (x + 0.018, y + 0.018, z + 0.95), 0, IRN, skip='z') for x, y, z in rl]; [rod_(M, (a[0], a[1], a[2] + 0.95), (b[0], b[1], b[2] + 0.95), 0.022, IRN) for a, b in zip(rl, rl[1:])]; S.M = M; to(S)
    A, B_, C, D_ = S.w(0, 0, 0.0), S.w(sx * l, 0, top - g), S.w(sx * l, -1.45, top - g), S.w(0, -1.45, 0.0); o.solid([A, B_, C, D_], (0, 1, 0)); f = S.w(0, -1, 0) - S.w(0, 0, 0); o.solid([D_, C, C - (0, top - g + 0.5, 0), D_ - (0, 0.5, 0)], f); s = S.w(sx, 0, 0) - S.w(0, 0, 0); o.solid([B_, C, C - (0, top - g + 0.5, 0), B_ - (0, top - g + 0.5, 0)], s)
def arch_bridge(cell, x, P, N, lev, H, n, lights):
    """Where a lane passes the wall: one flat arch from jamb to jamb, the walk runs on over it"""
    i = x['i']; a = x['a']; o = cell(*x['p']); y = float(H(*x['p'])); yw = float(lev[i]); S = Site(o, P[i], y, yawof(N[i])); h = yw - y; spring = 2.75; C = tudor(a, h - 0.75 - spring); M = S.M; q = len(C)
    for yy, s in ((-TH, -1), (TH, 1)): t_ = h + (1.02 if s < 0 else 0.0); panel(S, [[(-a, t_), *[(u, v + spring) for u, v in C], (a, t_)][::-1]], lambda u, v: (u, yy, v), (0, s, 0), STN, seed=0.31, solid=True)
    arch_through(S, 0, a, -TH, TH, spring, C, KSL, 0.42); M.box((-a, -TH, h - 0.02), (a, TH, h), 0, KSD, skip='zxX'); S.o.solid([S.w(-a, -TH, h), S.w(a, -TH, h), S.w(a, TH, h), S.w(-a, TH, h)], (0, 1, 0)); M.box((-a, -TH, h), (a, -TH + 0.45, h + 1.02), 0, KSL, skip='zyxX'); merlons(M, -a + 0.3, a - 0.3, -TH, h + 1.02, 0.45); o.cbox(S.w(0, -TH + 0.22, h + 0.98), (a, 0.98, 0.22), S.yaw); M.box((-a, TH - 0.30, h), (a, TH, h + 0.82), 0, KS, skip='zxX'); M.box((-a, TH - 0.34, h + 0.82), (a, TH + 0.04, h + 0.90), 0, KSL, skip='zxX'); o.cbox(S.w(0, TH - 0.15, h + 0.45), (a, 0.45, 0.15), S.yaw); M.box((-0.45, -TH - 0.12, h - 0.62), (0.45, -TH, h + 0.55), 0.02, KSL); to(S)
    for s in (-1, 1): c = S.w(s * (a - 0.02), 0, 0); wall_lamp(o, c[[0, 2]], y + 2.6, S.yaw - s * math.pi / 2); lights.append((*S.w(s * (a - 1.4), 0, 0)[[0, 2]], 9.0, (1.0, 0.76, 0.46), 0.7))
def drum(S, x, y, R_, h, tint=ASH, n=14, crown=True, slits=(3.2, 7.4, 11.0), base=-0.8, seed=0.36):
    """A round tower: walls on the facade surface so that it can be seen from far off"""
    t = np.linspace(0, 2 * math.pi, n + 1); Q = np.array([(x + R_ * math.sin(v), y - R_ * math.cos(v)) for v in t]); l = 2 * R_ * math.sin(math.pi / n); M = S.M; Z = [(base, 1.3, 0.32), (1.3, h, 0.0)]
    for k in range(n):
        p, q = Q[k], Q[k + 1]; m = (p + q) / 2 - (x, y); m = m / np.hypot(*m); N3 = S.w(m[0], m[1], 0) - S.w(0, 0, 0)
        for z0, z1, g in Z: a, b = (x, y) + (p - (x, y)) * (1 + g / R_), (x, y) + (q - (x, y)) * (1 + g / R_); fpoly(S.o, [S.w(*a, z0), S.w(*b, z0), S.w(*b, z1), S.w(*a, z1)], N3, [(k * l / 3.2, (h - z0) / 3.2), ((k + 1) * l / 3.2, (h - z0) / 3.2), ((k + 1) * l / 3.2, (h - z1) / 3.2), (k * l / 3.2, (h - z1) / 3.2)], BLANK, tint, seed, S.y)
        S.o.solid([S.w(*p, base), S.w(*q, base), S.w(*q, h), S.w(*p, h)], N3)
    for z, r, w in ((1.3, 0.34, 0.22), (h * 0.55, 0.14, 0.2)): M.lathe([(R_, z), (R_ + r, z), (R_ + r * 0.4, z + w), (R_, z + w)], n, 'z', (x, y, 0), KSL, caps=False, smooth=False)
    for z in slits:
        for k in (n // 4, 0, 3 * n // 4) if n > 8 else (0,): v = 2 * math.pi * (k + 0.5) / n; R = rotm('z', math.degrees(v)); M.box((-0.26, -R_ - 0.03, z - 0.8), (0.26, -R_ + 0.1, z + 0.8), 0, KSL, R, (x, y, 0), skip='Y'); M.box((-0.08, -R_ - 0.05, z - 0.58), (0.08, -R_ + 0.05, z + 0.58), 0, DARK, R, (x, y, 0), skip='Y')
    if crown:                                                # corbels, parapet, battlements, flat roof
        ro = R_ + 0.42; M.lathe([(R_, h - 0.75), (ro, h - 0.12), (ro, h + 1.0), (ro - 0.42, h + 1.0), (ro - 0.42, h)], n * 2, 'z', (x, y, 0), KSL, caps=False, smooth=False); M.lathe([(0.0, h + 0.02), (ro - 0.4, h + 0.02)][::-1], n * 2, 'z', (x, y, 0), LEAD, caps=False, smooth=False)
        for k in range(n * 2): R = rotm('z', 360 * (k + 0.5) / (n * 2)); M.box((-0.13, -ro, h - 0.72), (0.13, -R_ + 0.05, h - 0.3), 0, KS, R, (x, y, 0), skip='ZY')
        for k in range(n): R = rotm('z', 360 * k / n); w = math.pi * ro / n * 0.62; M.box((-w, -ro - 0.01, h + 1.0), (w, -ro + 0.42, h + 1.9), 0, KSL, R, (x, y, 0), skip='z'); M.box((-w - 0.04, -ro - 0.05, h + 1.9), (w + 0.04, -ro + 0.46, h + 2.0), 0, KSL, R, (x, y, 0), skip='z')
def flag(M, p, h, col, w=1.7): rod_(M, p, (p[0], p[1], p[2] + h), 0.045, Mat('#c9c5b8', 0.5), 6); M.sphere(0.09, 6, (p[0], p[1], p[2] + h), mat=BRASS_); n = 6; [M.quad((p[0] + w * i / n, p[1] + 0.10 * math.sin(i * 1.3), p[2] + h - 1.1), (p[0] + w * (i + 1) / n, p[1] + 0.10 * math.sin((i + 1) * 1.3), p[2] + h - 1.1), (p[0] + w * (i + 1) / n, p[1] + 0.10 * math.sin((i + 1) * 1.3), p[2] + h - 0.08), (p[0] + w * i / n, p[1] + 0.10 * math.sin(i * 1.3), p[2] + h - 0.08), col if i % 3 else Mat('#c7b36a', 0.8, 0, 'fabric')) for i in range(n)]; [M.quad((p[0] + w * (i + 1) / n, p[1] + 0.10 * math.sin((i + 1) * 1.3) + 0.004, p[2] + h - 1.1), (p[0] + w * i / n, p[1] + 0.10 * math.sin(i * 1.3) + 0.004, p[2] + h - 1.1), (p[0] + w * i / n, p[1] + 0.10 * math.sin(i * 1.3) + 0.004, p[2] + h - 0.08), (p[0] + w * (i + 1) / n, p[1] + 0.10 * math.sin((i + 1) * 1.3) + 0.004, p[2] + h - 0.08), col if i % 3 else Mat('#c7b36a', 0.8, 0, 'fabric')) for i in range(n)]
BRASS_ = Mat('#a07c34', 0.35, 1.0)
def gatehouse(o, pos, y, yaw, zw, lights):
    """One of the four great gates: a tall arch for the street, a small one for the pavement on either side, two round towers, a chamber above and the walk of the city wall behind it"""
    S = Site(o, pos, y, yaw); M = S.M; a = 6.12; spring = 2.7; C = tudor(a, zw - 0.7 - spring); y0, y1 = -2.6, 4.7; px, pw = 7.95, 0.85; PC = pointed(pw, 1.0) + (0, 1.75); top = zw + 5.1; ex = 8.95
    def hole(cx, c, lift): return [(cx + u, v + lift) for u, v in c]
    side = lambda s: [(s * px - pw, -0.5)] + hole(s * px, PC, 0) + [(s * px + pw, -0.5)]
    for yy, s in ((y0, -1), (y1, 1)):                        # street and town face up to the walk, with three openings
        out = [(-ex, -0.5), (-ex, zw), (ex, zw), (ex, -0.5)] + side(1)[::-1] + [(a, -0.5), (a, spring)] + hole(0, C, spring)[::-1][1:-1] + [(-a, spring), (-a, -0.5)] + side(-1)[::-1]; panel(S, [out], lambda u, v: (u, yy, v), (0, s, 0), ASH, seed=36.34, ya=y, solid=False)
    arch_through(S, 0, a, y0, y1, spring, C, KSL, 0.55); [arch_through(S, s * px, pw, y0, y1, 1.75, pointed(pw, 1.0), KSL, 0.24) for s in (-1, 1)]
    for s in (-1, 1):                                        # what stops people: the piers between the openings and the block beside them
        x0, x1 = sorted((s * a, s * (px - pw))); o.cbox(S.w((x0 + x1) / 2, (y0 + y1) / 2, zw / 2 - 0.2), ((x1 - x0) / 2, zw / 2 + 0.2, (y1 - y0) / 2), yaw); x0, x1 = sorted((s * (px + pw), s * ex)); o.cbox(S.w((x0 + x1) / 2, (y0 + y1) / 2, zw / 2 - 0.2), ((x1 - x0) / 2, zw / 2 + 0.2, (y1 - y0) / 2), yaw)
        x0, x1 = sorted((s * ex, s * 17.2)); A_, B_ = ((x1, 4.7), (x0, 4.7)); o.cbox(S.w((x0 + x1) / 2, (1.5 + 4.7) / 2, zw / 2 - 0.2), ((x1 - x0) / 2, zw / 2 + 0.2, 1.6), yaw); panel(S, [[(x0, -0.6), (x1, -0.6), (x1, zw), (x0, zw)]], lambda u, v: (u, 4.7, v), (0, 1, 0), ASH, seed=36.34, solid=False); xe = s * 17.2; panel(S, [[(1.5, -0.6), (4.7, -0.6), (4.7, zw), (1.5, zw)]], lambda u, v: (xe, u, v), (s, 0, 0), ASH, seed=36.34, solid=False)
    M.box((-17.2, 1.5, zw - 0.02), (17.2, 4.7, zw), 0, KSD, skip='zxXyY'); o.solid([S.w(-17.2, 1.5, zw), S.w(17.2, 1.5, zw), S.w(17.2, 4.7, zw), S.w(-17.2, 4.7, zw)], (0, 1, 0)); M.box((-17.2, 4.4, zw), (17.2, 4.7, zw + 0.82), 0, KS, skip='z'); M.box((-17.24, 4.36, zw + 0.82), (17.24, 4.74, zw + 0.90), 0, KSL, skip='z'); o.cbox(S.w(0, 4.55, zw + 0.45), (17.2, 0.45, 0.15), yaw)
    [M.box((s * 17.05 - 0.15, 1.6, zw), (s * 17.05 + 0.15, 4.4, zw + 0.82), 0, KS, skip='z') for s in (-1, 1)]
    cx, cy0, cy1 = 8.9, y0, 1.5; n = 5; bays(S, (cx, cy0), (-cx, cy0), zw, top, n, ASH, LANC, 36.36, ya=y); bays(S, (-cx, cy1), (cx, cy1), zw, top, n, ASH, LANC, 36.36, ya=y); [panel(S, [[(cy0, zw), (cy1, zw), (cy1, top), (cy0, top)]], lambda u, v: (s * cx, u, v), (s, 0, 0), ASH, seed=36.34, solid=False) for s in (-1, 1)]; o.cbox(S.w(0, (cy0 + cy1) / 2, (zw + top) / 2), (cx, (top - zw) / 2, (cy1 - cy0) / 2), yaw)
    M.box((-cx, cy0, top), (cx, cy1, top + 0.02), 0, LEAD, skip='zxXyY'); M.box((-cx, cy0 - 0.22, top - 0.45), (cx, cy0, top + 0.0), 0, KSL, skip='xXY')
    for yy, t in ((cy0 - 0.22, 0.45), (cy1 - 0.3, 0.45)): M.box((-cx, yy, top), (cx, yy + t, top + 0.85), 0, KSL, skip='z'); merlons(M, -cx + 0.2, cx - 0.2, yy, top + 0.85, t)
    [M.box((x - 0.14, cy0 - 0.22, top - 0.85), (x + 0.14, cy0, top - 0.45), 0, KS, skip='ZY') for x in np.arange(-cx + 0.5, cx, 0.8)]
    M.box((-1.05, y0 - 0.16, zw - 0.35), (1.05, y0 - 0.0, zw + 0.0), 0, KSL, skip='Y')
    sh = [(-0.62, zw + 1.75), (0.62, zw + 1.75), (0.62, zw + 0.95), (0.0, zw + 0.12), (-0.62, zw + 0.95)]      # the arms of the city: a key and a bell tower on red
    M.add([(x, y0 - 0.24, z) for x, z in sh], [(4, 3, 2, 1, 0)], False, Mat('#7a2a22', 0.6, 0, 'paintworn')); M.add([(x * 1.18, y0 - 0.16, zw + 1.0 + (z - zw - 1.0) * 1.16) for x, z in sh], [(4, 3, 2, 1, 0)], False, KSL); M.box((-0.09, y0 - 0.28, zw + 0.55), (0.09, y0 - 0.24, zw + 1.55), 0, BRASS_); M.box((-0.09, y0 - 0.28, zw + 0.55), (0.3, y0 - 0.24, zw + 0.7), 0, BRASS_); M.lathe([(0.11, 0), (0.21, 0), (0.21, 0.04), (0.11, 0.04)], 10, 'y', (0, y0 - 0.28, zw + 1.6), BRASS_)
    for s in (-1, 1): drum(S, s * 12.5, -1.1, 3.85, top + 2.6, ASH, seed=36.37)
    pc = zw - 0.72                                           # the portcullis hangs in its slot, only its teeth can be seen
    for x in np.arange(-5.6, 5.7, 0.56): zt = spring + float(np.interp(x, C[:, 0], C[:, 1])); M.box((x - 0.05, -1.65, zt - 0.62), (x + 0.05, -1.55, zt + 0.02), 0, OAKD, skip='Z'); M.add([(x - 0.05, -1.65, zt - 0.62), (x + 0.05, -1.65, zt - 0.62), (x + 0.05, -1.55, zt - 0.62), (x - 0.05, -1.55, zt - 0.62), (x, -1.6, zt - 0.82)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], False, IRN)
    for s in (-1, 1):                                        # oak doors folded back into the passage
        x0, x1 = sorted((s * (a - 0.02), s * (a - 0.16))); M.box((x0, 0.2, 0.05), (x1, 4.3, spring + 0.35), 0, OAKD); [M.box((min(x0, x1) - (0.02 if s > 0 else 0), 0.2, z), (max(x0, x1) + (0.02 if s < 0 else 0), 4.3, z + 0.13), 0, IRN) for z in (0.55, 1.6, 2.6)]
        for yy in (-1.9, 3.2): c = S.w(s * (a - (0.18 if yy > 0 else 0.02)), yy, 0); wall_lamp(o, c[[0, 2]], y + 3.1, yaw - s * math.pi / 2, 1.25); lights.append((*S.w(s * 4.6, yy, 0)[[0, 2]], 10.0, (1.0, 0.76, 0.46), 0.8))
        c = S.w(s * 9.6, y0 - 0.0, 0); flag(M, (s * 12.5, -1.1, top + 2.6), 5.2, Mat('#7a2a22', 0.85, 0, 'fabric')); lights.append((*S.w(s * 7.95, y0 - 2.2, 0)[[0, 2]], 11.0, (1.0, 0.76, 0.46), 0.7))
    to(S, 'roof', True)
# ------------------------------------------------------------ the market place
class _S:                                                    # a line like city_county.Side, which this module cannot see
    pass
def market_plan(b, sides, street_by):
    """The square opens towards the minster and widens downhill; two rows of houses back to back along the streets"""
    S_, K = sides; import city_side as CS; inn = b['inner']; near = {}; [near.setdefault(street_by(s, b['sw'])['name'], []).append(s) for s in S_]; cut = []
    for nm, s in near.items():
        for t in s: L_ = sg.LineString(t.P); cut.append(L_.buffer(17.4 if nm in ('Cornmarket', 'Minster Street') else 33.5 if nm == 'Shambles Ring' else 0.0) if nm != 'Minster Close' else sg.Polygon())
    op = max(getattr(inn.difference(shapely.union_all(cut)), 'geoms', [inn.difference(shapely.union_all(cut))]), key=lambda g: g.area).simplify(0.4); top = shapely.union_all([sg.LineString(t.P) for t in near['Minster Close']]); Q = np.array(sg.polygon.orient(op, 1).exterior.coords)[:-1]; n = len(Q); lines = []
    # corners of the square; the pieces between them are lined with houses that look inwards
    d = np.diff(np.vstack([Q, Q[:1]]), axis=0); a = np.arctan2(d[:, 1], d[:, 0]); turn = np.array([abs((a[i] - a[i - 1] + math.pi) % (2 * math.pi) - math.pi) for i in range(n)]); C = [i for i in range(n) if turn[i] > 0.5]
    for i, j in zip(C, C[1:] + [C[0] + n]):
        P = np.array([Q[k % n] for k in range(i, j + 1)]); l = sg.LineString(P); m = l.interpolate(0.5, normalized=True)
        if top.distance(m) < 3 or l.length < 12: continue
        s = CS.Side(LY.resample(P[::-1], 0.5)); lines.append((s, 11.0 if near.get('Shambles Ring') and min(sg.LineString(t.P).distance(m) for t in near['Shambles Ring']) < 36 else 8.7))
    c = np.array(op.centroid.coords[0]); tc = np.array(shapely.ops.nearest_points(top, op.centroid)[0].coords[0]); print('market square', round(op.area), 'm2, sides', [(round(s.L), d_) for s, d_ in lines], flush=True); return dict(open=op, lines=lines, deep={'Cornmarket': 8.7, 'Minster Street': 8.7}, c=c, up=(tc - c) / np.hypot(*(tc - c)))
def market(cell, H, hy, b, K, prop, poi, lights, ground, oc, r, curb):
    op, c, up = K['open'], K['c'], K['up']; rt = np.array([-up[1], up[0]]); at = lambda u, v: c + rt * u + up * v; ground(op, 'setts', curb, math.atan2(rt[1], rt[0])); yaw = yawof(up)
    p = at(0, -9.0); market_hall(cell(*p), p, float(np.mean([hy(*(p + rt * a + up * q)) for a in (-7, 7) for q in (-5, 5)])), yaw, lights); oc.mark(*p, 8.5); q = at(0, 13.0); market_cross(cell(*q), q, hy(*q)); oc.mark(*q, 4.0); poi('sight', 'Market Place', (at(0, 6)[0], hy(*at(0, 6)), at(0, 6)[1]), yaw); inn = op.buffer(-3.6); shapely.prepare(inn)
    for v in (-22, -17, 1.5, 6.5, 20):
        for u in np.arange(-30, 31, 4.6):
            p = at(u, v); s = 1 if int(v) % 2 else -1
            if inn.contains(sg.Point(p)) and abs(u) > 3 and r.random() < 0.86 and oc.can(*p, 1.6): prop('stall', *p, yaw + (0 if s > 0 else math.pi), 1.0, hy(*p), CANVAS_[r.integers(4)], int(r.integers(4))); oc.mark(*p, 1.9)
    for u, v in [(x, y) for y in (-20, -4, 11, 26) for x in (-24, -10, 10, 24)]:
        p = at(u, v)
        if op.buffer(-1.5).contains(sg.Point(p)) and oc.put('lamp_old', p, up, 0.6): lights.append((*p, 16, (1.0, 0.78, 0.48), 0.95))
    for k in range(40):
        p = np.array([r.uniform(op.bounds[0], op.bounds[2]), r.uniform(op.bounds[1], op.bounds[3])]); kd = ['bench', 'planter', 'bin', 'crate_fruit', 'barrelw', 'crate', 'potplant', 'bollards', 'cafe'][k % 9]
        if op.buffer(-3.2).contains(sg.Point(p)): oc.put(kd, p, (rt, up)[k % 2], 0.9, 1.0, CANVAS_[r.integers(4)] if kd == 'cafe' else (1, 1, 1), 0 if kd == 'cafe' else int(r.integers(4)))
    for t in np.linspace(-9, 9, 9): e = np.array(shapely.ops.nearest_points(op.exterior, sg.Point(at(t, 60)))[0].coords[0]); p = at(t, float((e - c) @ up) - 1.2); op.buffer(0.2).contains(sg.Point(p)) and oc.put('bollard_old', p, up, 0.3)
CANVAS_ = [CANVAS[i] for i in (0, 1, 3, 4)]
def market_hall(o, pos, y, yaw, lights):
    """The old corn hall: an open floor on oak posts, a timber-framed room above, a steep roof with a clock turret"""
    from buildings import pitched, STY; S = Site(o, pos, y, yaw); M = S.M; hx, hy_ = 7.0, 4.6; z1 = 3.7; z2 = 7.0; DK = Mat('#33271d', 0.8, 0, 'grain'); M.box((-hx - 0.5, -hy_ - 0.5, -0.8), (hx + 0.5, hy_ + 0.5, 0.12), 0, KSL); o.cbox(S.w(0, 0, -0.34), (hx + 0.5, 0.46, hy_ + 0.5), yaw)
    for x in np.linspace(-hx + 0.25, hx - 0.25, 5):
        for q in (-hy_ + 0.25, hy_ - 0.25): M.box((x - 0.28, q - 0.28, 0.12), (x + 0.28, q + 0.28, 0.5), 0.03, KS); M.box((x - 0.17, q - 0.17, 0.5), (x + 0.17, q + 0.17, z1), 0.02, DK); o.cbox(S.w(x, q, 1.9), (0.26, 1.9, 0.26), yaw); [beam(M, (x, q, z1 - 1.0), (x + s * 0.95, q, z1 - 0.1), 0.15, DK) for s in (-1, 1) if abs(x + s) < hx]; beam(M, (x, q, z1 - 1.0), (x, q - np.sign(q) * 1.0, z1 - 0.1), 0.15, DK)
    M.box((-hx - 0.35, -hy_ - 0.35, z1 - 0.12), (hx + 0.35, hy_ + 0.35, z1 + 0.16), 0, DK); [M.box((x - 0.09, -hy_, z1 - 0.32), (x + 0.09, hy_, z1 - 0.12), 0, DK) for x in np.arange(-hx + 0.8, hx, 1.2)]; o.cbox(S.w(0, 0, (z1 + z2) / 2), (hx + 0.35, (z2 - z1) / 2 + 0.05, hy_ + 0.35), yaw); T = (WI['fine'], srgb('#d8ccb0')); a, b_ = hx + 0.35, hy_ + 0.35; C = [(-a, -b_), (a, -b_), (a, b_), (-a, b_)]
    for i, n in enumerate((4, 3, 4, 3)): bays(S, C[(i + 1) % 4], C[i], z1 + 0.16, z2, n, T, TX['timber_frame'] if i % 2 == 0 else TX['timber_brace'], 0.42, 1, y, False)
    Q = np.array([S.w(x, q)[[0, 2]] for x, q in C]); Q = ccw(sg.Polygon(Q)); L_ = np.hypot(*(np.roll(Q, -1, 0) - Q).T); K_ = [1.35 if l > 11 else 0.0 for l in L_]; h, top = pitched(o, Q, y + z2, K_, Mat('#6b4030', 0.85, 0, 'shingle'), DK, 0.55, (lambda *q: None)) if False else (None, y + z2 + 6.4)
    rs = (b_) * 1.3; tl = Mat('#5a3d2f', 0.86, 0, 'shingle'); ov = 0.6
    for s in (-1, 1): V = [(-a - ov, s * (b_ + ov), z2 - ov * 1.3), (a + ov, s * (b_ + ov), z2 - ov * 1.3), (a + ov, 0, z2 + rs), (-a - ov, 0, z2 + rs)]; M.quad(*(V if s < 0 else V[::-1]), tl); M.quad(*(V[::-1] if s < 0 else V), DK); xe = s * a; tri = [(xe, -b_, z2), (xe, b_, z2), (xe, 0, z2 + rs)]; panel(S, [[(q[1], q[2]) for q in tri]], lambda u, v: (xe, u, v), (s, 0, 0), T, BLANK, 0.42, y, 3.2, (0, 0), False); beam(M, (xe + s * ov, -b_ - ov, z2 - ov * 1.3), (xe + s * ov, 0, z2 + rs), 0.12, DK, 0.3); beam(M, (xe + s * ov, b_ + ov, z2 - ov * 1.3), (xe + s * ov, 0, z2 + rs), 0.12, DK, 0.3); [beam(M, (xe + s * 0.03, q, z2 + 0.02), (xe + s * 0.03, q, z2 + rs * (1 - abs(q) / b_) - 0.1), 0.16, DK, 0.08) for q in (-2.4, 0, 2.4)]; beam(M, (xe + s * 0.03, -2.6, z2 + rs * 0.45), (xe + s * 0.03, 2.6, z2 + rs * 0.45), 0.08, DK, 0.18)
    z = z2 + rs - 0.9; M.box((-1.1, -1.1, z - 0.6), (1.1, 1.1, z + 2.1), 0, Mat('#cfc3a6', 0.8, 0, 'fine' if False else 'smooth')); [M.box((s * 1.1 - 0.1, q * 1.1 - 0.1, z - 0.6), (s * 1.1 + 0.1, q * 1.1 + 0.1, z + 2.1), 0, DK) for s in (-1, 1) for q in (-1, 1)]; [M.box((-1.18, -1.18, zz), (1.18, 1.18, zz + 0.14), 0, DK) for zz in (z - 0.1, z + 2.0)]
    for k in range(4):                                       # four clock faces
        R = rotm('z', 90 * k); M.lathe([(0.0, 0.0), (0.78, 0.0), (0.86, -0.06), (0.92, -0.04), (0.92, 0.02)][::-1], 20, 'z', (0, -1.14, z + 1.05), LAMPG if False else Mat('#e8dcb8', 0.4, 0, 'smooth', 1), R=rotm('x', 90), caps=False, smooth=False) if False else None; c = np.array((0, -1.16, z + 1.05)); V = [R @ (c + (0.8 * math.sin(t), 0, 0.8 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]; M.add(V, [tuple(range(20))[::-1]], False, Mat('#cbb98a', 0.4, 0, 'smooth', 1)); [M.box((-0.03, -1.2, z + 1.05 + 0.6), (0.03, -1.17, z + 1.05 + 0.76), 0, DARK, rotm('y', 30 * q) if False else None) for q in ()]
        for q in range(12): t = math.pi * q / 6; d = np.array((math.sin(t), 0, math.cos(t))); beam(M, R @ (c + d * 0.62 + (0, -0.02, 0)), R @ (c + d * 0.75 + (0, -0.02, 0)), 0.05, DARK)
        for t, l in ((1.05, 0.42), (5.2, 0.62)): d = np.array((math.sin(t), 0, math.cos(t))); beam(M, R @ (c + (0, -0.03, 0)), R @ (c + d * l + (0, -0.03, 0)), 0.055, DARK)
    M.add([(-1.5, -1.5, z + 2.14), (1.5, -1.5, z + 2.14), (1.5, 1.5, z + 2.14), (-1.5, 1.5, z + 2.14), (0, 0, z + 5.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], False, LEAD); M.sphere(0.13, 6, (0, 0, z + 5.65), mat=BRASS_); rod_(M, (0, 0, z + 5.6), (0, 0, z + 6.9), 0.03, IRN); M.box((-0.42, -0.012, z + 6.4), (0.32, 0.012, z + 6.62), 0, BRASS_); to(S, 'roof')
    for x in (-4, 4): p = S.w(x, 0, 0)[[0, 2]]; lights.append((*p, 9.0, (1.0, 0.76, 0.46), 0.85)); wall_lamp(o, S.w(x, -hy_ - 0.32, 0)[[0, 2]], y + 3.0, yaw, 1.2); wall_lamp(o, S.w(x, hy_ + 0.32, 0)[[0, 2]], y + 3.0, yaw + math.pi, 1.2)
def market_cross(o, p, y):
    """Steps, a shaft and a small stone tabernacle on top"""
    S = Site(o, p, y, 0.3); M = S.M
    for k, (r, z) in enumerate(((3.0, 0.22), (2.4, 0.44), (1.8, 0.66), (1.2, 0.88))): M.lathe([(r, -0.5 if k == 0 else z - 0.23), (r, z), (r - 0.65, z)], 8, 'z', (0, 0, 0), KSL if k % 2 else KS, caps=False, smooth=False); o.cbox(S.w(0, 0, z - 0.6), (r * 0.92, 0.6, r * 0.92), S.yaw); o.cbox(S.w(0, 0, z - 0.6), (r * 0.92, 0.6, r * 0.38), S.yaw + math.pi / 4)
    M.lathe([(0.55, 0.88), (0.55, 1.7), (0.42, 1.85), (0.30, 2.1), (0.22, 5.6), (0.34, 5.8), (0.55, 6.0), (0.55, 6.12)], 8, 'z', (0, 0, 0), KSL, smooth=False); [M.box((x - 0.07, q - 0.07, 6.1), (x + 0.07, q + 0.07, 7.1), 0, KSL) for x in (-0.34, 0.34) for q in (-0.34, 0.34)]; M.sphere(0.2, 6, (0, 0, 6.55), (1, 1, 1.9), KS); M.add([(-0.55, -0.55, 7.1), (0.55, -0.55, 7.1), (0.55, 0.55, 7.1), (-0.55, 0.55, 7.1), (0, 0, 8.4)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], False, KSL); M.box((-0.05, -0.05, 8.3), (0.05, 0.05, 9.1), 0, BRASS_); M.box((-0.26, -0.045, 8.7), (0.26, 0.045, 8.8), 0, BRASS_); o.cbox(S.w(0, 0, 3), (0.5, 3, 0.5), S.yaw); to(S)
# ------------------------------------------------------------ the minster stands in a lawn with old trees, a low wall and gravel paths
def minster_close(cell, H, hy, b, C, prop, poi, lights, ground, LAWN, YARDW, oc, r, curb, gwall):
    import minster as MN; g = max(getattr(b['inner'], 'geoms', [b['inner']]), key=lambda t: t.area); y = float(H(*C)) + curb - 0.35; S = MN.build(cell(*C), C, y); MN.solids(S); to(S, 'roof'); L = lambda x, q: S.w(x, q)[[0, 2]]; at = lambda P: sg.Polygon([L(*p) for p in P])
    body = shapely.union_all([at([(-15.8, -54), (15.8, -54), (15.8, -45.4), (-15.8, -45.4)]), at([(-14.2, -46), (14.2, -46), (14.2, 43.2), (-14.2, 43.2)]), at([(-29, -7.2), (29, -7.2), (29, 7.2), (-29, 7.2)]), at([(x, q) for x, q in MN.APSE] + [(7.2, 40), (-7.2, 40)][::1]), sg.Point(L(-24.5, 23)).buffer(8.3), at([(-18.4, 20.9), (-14, 20.9), (-14, 25.1), (-18.4, 25.1)])]); b['cut'].append(body); b['fp'].append(body); b['minster'] = S; b['site'] = body
    court = at([(-23, -54), (23, -54), (19, -74), (-19, -74)]).intersection(g).union(at([(-2.6, -73), (2.6, -73), (2.6, -110), (-2.6, -110)]).intersection(g)); ring_ = body.buffer(6.2, join_style='mitre').buffer(1.5).difference(body.buffer(3.4, join_style='mitre')); ways = [sg.LineString([L(0, -60), L(0, -110)]), sg.LineString([L(30, 0), L(48, -2), L(90, -4)]), sg.LineString([L(-30, 0), L(-52, 2), L(-90, 4)]), sg.LineString([L(0, 56), L(4, 74), L(2, 110)]), sg.LineString([L(20, -62), L(52, -66)]), sg.LineString([L(-20, -62), L(-52, -66)]), sg.LineString([L(20, 50), L(48, 62), L(70, 80)])]
    W = shapely.union_all([w.buffer(1.7, cap_style='flat') for w in ways] + [ring_]).intersection(g).difference(court).difference(body); ground(court.difference(body), 'plaza', curb + 0.0, 0); ground(W, 'sand', curb, 0); lawn = g.difference(W).difference(court).difference(body.buffer(-0.5)); ground(lawn, 'grass', curb, 0); LAWN.append((lawn, 0.9)); shapely.prepare(W); solid_ = body.buffer(2.6); oc.paint(solid_, 1); oc.paint(shapely.union_all([W, court]), 1); oc.done()
    rim = g.exterior; n = int(rim.length / 4.0); P = [np.array(rim.interpolate(i / n, normalized=True).coords[0]) for i in range(n)]; inn = g.buffer(-0.35); open_ = shapely.union_all([w.buffer(2.6) for w in ways] + [court.buffer(1.0)])
    for p, q in zip(P, P[1:] + P[:1]):
        m = (p + q) / 2
        if open_.contains(sg.Point(m)): continue
        k = [np.array(shapely.ops.nearest_points(inn, sg.Point(v))[0].coords[0]) for v in (p, q)]; gwall(k[0], k[1], 0.72, 0.34, KS, KSL); oc.mark(*m, 1.2)
    for w in ways:
        for i, s in enumerate(np.arange(5, w.length - 1, 7.5)):
            a = np.array(w.interpolate(s).coords[0]); d = np.array(w.interpolate(s + 0.3).coords[0]) - a; d /= np.hypot(*d); nn = np.array([-d[1], d[0]]) * (1 if i % 2 else -1); p = a + nn * 2.5
            if g.buffer(-1.2).contains(sg.Point(p)) and not body.buffer(3).contains(sg.Point(p)): prop('lamp_old' if i % 2 == 0 else 'bench', *p, yawof(-nn), 1.0, hy(*p)); i % 2 == 0 and lights.append((*(p - nn * 1.6), 15, (1.0, 0.78, 0.48), 0.9)); oc.mark(*p, 0.9)
    big = g.buffer(-5).difference(body.buffer(8)).difference(W.buffer(1.5)).difference(court.buffer(1.5)); T = []
    for _ in range(900):
        p = np.array([r.uniform(g.bounds[0], g.bounds[2]), r.uniform(g.bounds[1], g.bounds[3])])
        if big.contains(sg.Point(p)) and all(np.hypot(*(p - t)) > 11 for t in T): T.append(p); prop(['tree_oak', 'tree_oak', 'tree_plane', 'tree_maple', 'tree_cypress'][r.integers(5)], *p, r.uniform(0, 6.28), r.uniform(0.95, 1.35), hy(*p)); oc.mark(*p, 1.2)
        if len(T) > 34: break
    gr = at([(-60, 16), (-18, 34), (-18, 62), (-60, 62)]).union(at([(34, 12), (70, 12), (70, 50), (34, 40)])).intersection(g.buffer(-3)); shapely.prepare(gr)      # the graveyard: rows that look east
    for x in np.arange(g.bounds[0], g.bounds[2], 2.3):
        for z in np.arange(g.bounds[1], g.bounds[3], 1.7):
            p = np.array([x + r.normal(0, 0.12), z + r.normal(0, 0.14)])
            if gr.contains(sg.Point(p)) and r.random() < 0.62 and oc.can(*p, 0.6): prop('grave' + 'aabac'[int(r.integers(5))], *p, math.pi / 2 + r.normal(0, 0.07), r.uniform(0.85, 1.15), hy(*p), (1, 1, 1), int(r.integers(4))); oc.mark(*p, 0.45)
    for _ in range(60):
        p = np.array([r.uniform(g.bounds[0], g.bounds[2]), r.uniform(g.bounds[1], g.bounds[3])]); kd = ['shrub', 'lavender', 'flowers', 'fern', 'flowerbed'][r.integers(5)]
        if g.buffer(-2).contains(sg.Point(p)): oc.put(kd, p, np.array((0, 1.0)), 0.7, r.uniform(0.8, 1.2))
    for x, q in ((-9, -57), (9, -57), (-19, -58), (19, -58), (31, 9), (31, -9), (-31, 9), (-31, -9)): p = L(x, q); lights.append((*p, 13, (1.0, 0.80, 0.52), 0.85))
    for x in (-8, 8): p = L(x, -61); prop('lamp_old', *p, 0, 1.0, hy(*p)); lights.append((*p, 16, (1.0, 0.78, 0.48), 0.95))
    e = L(0, -63); poi('sight', 'Aldermoor Minster', (e[0], hy(*e), e[1]), yawof(L(0, -64) - L(0, -60)), door=[round(float(v), 2) for v in S.w(0, -55.5, 0.4)], yard=[round(float(v), 2) for v in S.w(11.5, -49.7, 43.7)]); [YARDW.append([np.array(c) for c in np.array(LY.resample(np.array(w.intersection(g.buffer(3)).coords), 9.0))]) for w in ways if w.intersection(g.buffer(3)).geom_type == 'LineString']; return dict(ways=ways, court=court)
