"""Shoes and headgear. Each sheet is one texture layer shared by four designs."""
from wardrobe import *
from hair import Scalp, cat, cap, vpar, field
def quadrant(k): return (k % 2) * 256, (k // 2) * 256
def finish_sheet(p, name, ao=None, weave=0.02, relief=1.0):
    C, T, hh, R = p.arrays(); r = np.random.default_rng(7); f = gaussian_filter(r.random((Z, Z)), 0.6); f = (f - f.mean()) / f.std(); C = C * (1 + weave * f)[..., None]; hh = gaussian_filter(hh, 0.5); gx, gy = np.gradient(hh, axis=1) * 0.42 * relief, np.gradient(hh, axis=0) * 0.42 * relief; A = np.dstack([np.clip(C, 0, 1), T]); B = np.dstack([np.clip(0.5 - 0.5 * gx, 0, 1), np.clip(0.5 - 0.5 * gy, 0, 1), np.ones((Z, Z)) if ao is None else ao, np.clip(R, 0.05, 1)])
    for q, n in ((A, 'a'), (B, 'b')): Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(OUT + f'{name}_{n}.png')
STY = dict(sneaker=0, boot=1, oxford=2, flat=3)
def shoe_sheet():
    p = Paint(base=0.5, tint=1.0, rough=0.6); p.map['px'] = lambda x, y: (x, y)
    for n, k in STY.items():
        X, Y_ = quadrant(k); L = lambda u, v: (X + 3 + u * 250, Y_ + 3 + v * 144); p.map['u'] = L; full = [(0, 0), (1, 0), (1, 1.0), (0, 1.0)]; sole = [(X, Y_ + 152), (X + 256, Y_ + 152), (X + 256, Y_ + 182), (X, Y_ + 182)]; bot = [(X, Y_ + 184), (X + 256, Y_ + 184), (X + 256, Y_ + 216), (X, Y_ + 216)]; sock = [(X, Y_ + 218), (X + 256, Y_ + 218), (X + 256, Y_ + 256), (X, Y_ + 256)]; box = [(X, Y_), (X + 256, Y_), (X + 256, Y_ + 256), (X, Y_ + 256)]
        if n == 'sneaker':
            p.poly('px', box, col=0.52, tint=1, rough=0.75); p.poly('u', [(0.80, 0.0), (1.02, 0), (1.02, 1.02), (0.74, 1.02), (0.70, 0.75), (0.76, 0.4)], col=0.80, tint=0, h=0.9); p.poly('u', [(0, 0.35), (0.16, 0.3), (0.13, 1.02), (0, 1.02)], col=0.36, tint=1, h=0.9); st = [(0.22, 0.92), (0.40, 0.52), (0.50, 0.55), (0.34, 0.95)]; p.poly('u', st, col=0.88, tint=0, h=1.0); p.poly('u', [(0.40, 0.92), (0.54, 0.60), (0.62, 0.64), (0.50, 0.95)], col=0.88, tint=0, h=1.0); [p.stitch('u', q, 0.75, tint=0) for q in ([(0.02, 0.9), (0.98, 0.9)], [(0.78, 0.05), (0.73, 0.75), (0.76, 1.0)], [(0.17, 0.3), (0.14, 1.0)])]; p.poly('u', [(0.42, -0.02), (0.78, -0.02), (0.78, 0.13), (0.42, 0.16)], col=0.30, tint=1, h=-0.6); p.line('u', [(0.40, 0.18), (0.80, 0.15)], 5, col=0.42, tint=1, h=1.2); [(p.line('u', [(q, -0.02), (q - 0.02, 0.17)], 3.4, col=0.90, tint=0, h=1.8), p.dot('u', (q - 0.02, 0.18), 1.5, col=0.2, tint=0)) for q in np.linspace(0.46, 0.76, 6)]; p.poly('px', sole, col=0.86, tint=0, rough=0.55); [p.line('px', [(X, Y_ + v), (X + 256, Y_ + v)], 0.8, col=0.6, tint=0, h=-1.0) for v in (158, 172)]; p.poly('px', bot, col=0.30, tint=0); p.poly('px', sock, col=0.84, tint=0, rough=0.9); [p.line('px', [(X, Y_ + v), (X + 256, Y_ + v)], 0.8, h=-0.7) for v in range(220, 256, 3)]
        if n == 'boot':
            p.poly('px', box, col=0.50, tint=1, rough=0.55); p.poly('u', [(0.78, 0), (1.02, 0), (1.02, 1.02), (0.70, 1.02), (0.70, 0.6)], col=0.46, tint=1, h=1.2); p.dark('u', [(0.78, 0), (0.70, 0.6), (0.70, 1.0)], 2, 0.4); [p.stitch('u', q, '#b08a4c', tint=0) for q in ([(0.765, 0.0), (0.685, 0.6), (0.685, 1.0)], [(0.02, 0.93), (0.98, 0.93)], [(0.22, 0.0), (0.20, 0.95)], [(0.235, 0.0), (0.215, 0.95)])]; p.poly('u', [(0.40, -0.02), (0.75, -0.02), (0.75, 0.12), (0.40, 0.14)], col=0.32, tint=1, h=-0.5); [(p.line('u', [(q, -0.02), (q - 0.02, 0.16)], 3.2, col='#c0a46a', tint=0, h=1.7), p.dot('u', (q - 0.02, 0.17), 1.7, col=0.55, tint=0, h=1.2, rough=0.3)) for q in np.linspace(0.44, 0.73, 6)]; p.shade('u', [(0.8, 0.1), (1, 0.1), (1, 0.8), (0.8, 0.8)], 0.14, 8, True); p.poly('px', sole, col='#2a2420', tint=0, rough=0.8); [p.line('px', [(X + q, Y_ + 168), (X + q, Y_ + 182)], 2.4, col=0.07, tint=0, h=-1.5) for q in range(0, 256, 9)]; p.stitch('px', [(X, Y_ + 156), (X + 256, Y_ + 156)], '#b08a4c', tint=0); p.poly('px', bot, col=0.14, tint=0); p.poly('px', sock, col=0.35, tint=0, rough=0.9)
        if n == 'oxford':
            p.poly('px', box, col=0.50, tint=1, rough=0.24); p.seam('u', [(0.76, 0.0), (0.74, 0.5), (0.70, 1.0)], 1.0, 1.2); p.stitch('u', [(0.75, 0.0), (0.73, 0.5), (0.69, 1.0)], 0.35); p.seam('u', [(0.46, 0.20), (0.40, 0.55), (0.42, 1.0)], 1.0, 1.0); p.seam('u', [(0.46, 0.18), (0.70, 0.16), (0.73, 0.0)], 1.0, 1.0); [p.line('u', [(q, -0.02), (q, 0.13)], 2.4, col=0.24, tint=1, h=1.4) for q in np.linspace(0.50, 0.69, 5)]; p.poly('px', sole, col=0.09, tint=0, rough=0.5); p.line('px', [(X, Y_ + 155), (X + 256, Y_ + 155)], 1.4, col='#5a4028', tint=0); p.poly('px', bot, col=0.16, tint=0); p.poly('px', sock, col=0.12, tint=0, rough=0.9)
        if n == 'flat':
            p.poly('px', box, col=0.52, tint=1, rough=0.40); p.dark('u', [(0.0, 0.02), (1, 0.02)], 2, 0.2); p.poly('px', sole, col=0.14, tint=0, rough=0.6); p.poly('px', bot, col=0.2, tint=0); p.poly('px', sock, col=0.5, tint=0)
    finish_sheet(p, 'shoes'); 
def flat_upper(parts, P, F, W, U, N, uu, av, h, Lg, Y_):
    """ballet flat: the shoe ends at a clean curved line with a bound edge, the instep in it is bare skin that goes on a little below"""
    op = np.minimum(np.minimum((uu - 0.13) * Lg, (0.79 - uu) * Lg), (0.44 + 0.20 * np.abs(uu - 0.45) - av) * 0.11); op = np.maximum(op, h - 0.058); q = np.column_stack([op, op, op]); op = smooth(q, F, 6, 0.6)[:, 0]; k = W.shape[1]; X = np.hstack([W, U, N, op[:, None]])
    def side(f, goals):
        p, t, x = clip(P, F, X, f); use, inv = np.unique(t, return_inverse=True); p, x, t = p[use], x[use], np.asarray(inv).reshape(-1, 3); return p, x[:, :k], x[:, k:k + 2], nz(x[:, k + 2:k + 5]), x[:, -1], H.reduce(p, t, goals[0], 1 + 2.5 * border(t, len(p)), None, None, goals[1:])
    p, w, u, n, o, red = side(-op, (250, 96, 30)); ps, ws, us, ns, os_, rs = side(op + 0.006, (150, 56, 18))
    for i in range(3):
        parts[i].append(rows(p, n, u, EXT, CLOTH, w, red[i])); parts[i].append(rows(ps - ns * 0.0030, ns, np.tile((40 / Z, 60 / Z), (len(ps), 1)), SKIN, KSKIN, ws, rs[i])); parts[i][-1]['skin'] = True
        if i > 1: continue
        for l in loops(red[i]):
            l = np.asarray(l)
            if len(l) < 6 or np.abs(o[l]).mean() > 0.004: continue
            nx, pv = np.roll(p[l], -1, 0), np.roll(p[l], 1, 0); a = nz(np.cross(n[l], nz(nx - pv))); c = p[l].mean(0); a = a * np.sign(((c - p[l]) * a).sum()); R = [p[l] - a * 0.0004, p[l] + n[l] * 0.0013 + a * 0.0006, p[l] + n[l] * 0.0006 + a * 0.0022, p[l] - n[l] * 0.0030 + a * 0.0022]; m = len(l); V = np.vstack(R); f = []
            for z in range(3):
                for j in range(m): b = (j + 1) % m; f += [(z * m + j, z * m + b, (z + 1) * m + b), (z * m + j, (z + 1) * m + b, (z + 1) * m + j)]
            f = np.array(f); g = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); f = f if (g[:m] * np.vstack([n[l]] * 2)[:m]).sum() > 0 else f[:, [0, 2, 1]]; parts[i].append(rows(V, H.vnormals(V, f), np.vstack([u[l]] * 4), EXT, CLOTH, np.vstack([w[l]] * 4), f))
def shoe(style, sex):
    B = body_(sex); V = B.V; f = V[TF].mean(1); k = STY[style]; X, Y_ = quadrant(k); top = dict(sneaker=0.100, boot=0.185, oxford=0.095, flat=0.080)[style]; F = TF[(f[:, 0] > 0.03) & (f[:, 1] < 0.24)]; u, inv = np.unique(F, return_inverse=True); P, W, F = V[u], B.W[u], inv.reshape(-1, 3); q = P[P[:, 1] < 0.05]; c = q.mean(0); _, _, vv = np.linalg.svd((q - c)[:, [0, 2]]); d = vv[0] * np.sign(vv[0][1]); d3 = np.array([d[0], 0, d[1]]); l3 = np.array([d[1], 0, -d[0]]); s0 = ((P - c) @ d3)[P[:, 1] < 0.06].min(); fr = lambda P: ((P - c) @ d3 - s0, (P - c) @ l3, P[:, 1]); s, w, h = fr(P); Lg = s[P[:, 1] < 0.05].max(); slope = dict(sneaker=0.10, boot=0.0, oxford=0.12, flat=0.0)[style]
    P, F, W = clip(P, F, W, top + slope * (0.35 * Lg - fr(P)[0]).clip(-0.08, 0.1) - P[:, 1]); P = smooth(P, F, 5, 0.5); N = nz(smooth(H.vnormals(P, F), F, 2)); s, w, h = fr(P); th = dict(sneaker=0.0065, boot=0.008, oxford=0.0045, flat=0.0035)[style]; toe = sm(0.55 * Lg, 0.95 * Lg, s); P = P + N * (th + (0.004 if style in ('sneaker', 'boot') else 0.0) * toe)[:, None]; P = P + d3 * ((0.010 if style == 'oxford' else 0.004) * toe ** 2)[:, None]; P[:, 1] = np.where(P[:, 1] < 0.006, 0.006, P[:, 1]); dr = dict(sneaker=0.010, boot=0.006, oxford=0.018, flat=0.022)[style]; P[:, 1] = np.where(P[:, 1] < 0.05, 0.05 - (0.05 - P[:, 1]) * (1 + dr / 0.044), P[:, 1]); P[:, 1] += 0.006 * sm(0.75 * Lg, Lg, s); N = H.vnormals(P, F); s, w, h = fr(P); Lg = s.max(); smin = s.min(); lo, hi = np.array([[w[np.abs(s - t) < 0.02].min(), w[np.abs(s - t) < 0.02].max()] for t in np.linspace(smin + 0.005, Lg - 0.005, 24)]).T; mid = gaussian_filter((lo + hi) / 2, 2); cw = np.interp(s, np.linspace(smin, Lg, 24), mid); peak = np.array([h[np.abs(s - t) < 0.025].max() for t in np.linspace(smin, Lg, 24)]); hc = np.interp(s, np.linspace(smin, Lg, 24), gaussian_filter(peak, 1.5)) * 0.40; an = np.abs(np.arctan2(w - cw, h - hc)); av = np.clip(an / 2.25, 0, 1); uu = (s - smin) / (Lg - smin); U = np.column_stack([(X + 3 + uu * 250) / Z, (Y_ + 3 + av * 144) / Z]); goal = (300, 110, 34)
    parts = [[], [], []]
    if style == 'flat': flat_upper(parts, P, F, W, U, N, uu, av, h, Lg, Y_)
    red = H.reduce(P, F, goal[0], 1 + 0.6 * border(F, len(P)), None, None, goal[1:]) if style != 'flat' else []; WB = W
    for i, R in enumerate(red):
        parts[i].append(rows(P, N, U, EXT, CLOTH, WB, R))
    # sole: outline of the shoe seen from above, extruded
    from shapely.geometry import MultiPoint, Polygon; low = h < 0.055; hull = MultiPoint(np.column_stack([s[low], w[low]])).convex_hull.buffer(0.0035 if style != 'sneaker' else 0.005); n = 26; O = np.array([hull.exterior.interpolate(t, normalized=True).coords[0] for t in np.arange(n) / n]); O = O if Polygon(O).exterior.is_ccw else O[::-1]; waist = 1 - (0.10 if style != 'sneaker' else 0.06) * gs((O[:, 0] - 0.42 * Lg) / 0.05, 1); O[:, 1] = np.interp(O[:, 0], np.linspace(smin, Lg, 24), mid) + (O[:, 1] - np.interp(O[:, 0], np.linspace(smin, Lg, 24), mid)) * waist; base = -0.025; tops = dict(sneaker=0.010, boot=0.009, oxford=-0.006, flat=-0.013)[style]; toeup = lambda s_: 0.010 * sm(0.72 * Lg, Lg, s_); to3 = lambda O_, y: c + np.outer(O_[:, 0] + s0, d3) + np.outer(O_[:, 1], l3) + np.column_stack([0 * O_[:, 0], y - c[1] + 0 * O_[:, 0], 0 * O_[:, 0]]); cen = O.mean(0); ins = lambda e: O + nz(cen - O) * e
    arch = (0.013 if style in ('oxford', 'boot') else 0.0) * (sm(0.26 * Lg, 0.30 * Lg, O[:, 0]) * (1 - sm(0.55 * Lg, 0.68 * Lg, O[:, 0]))); prof = [(0.004, base + arch + toeup(O[:, 0]) * 1.2), (0.0, base + 0.004 + arch + toeup(O[:, 0]) * 1.2), (0.0, tops + toeup(O[:, 0]) - 0.002), (0.004, tops + toeup(O[:, 0]))]; Rn = np.array([to3(ins(e), y) for e, y in prof]); m = len(prof); Pq = Rn.reshape(-1, 3); per = np.arange(n + 1) / n
    for i, st in enumerate((1, 2, 4)):
        idx = np.arange(0, n, st); kk = len(idx); Ps, Us, Fs = [], [], []
        for a in range(m):
            for j in range(kk + 1): Ps.append(Rn[a][idx[j % kk]]); Us.append(((X + 2 + 252 * (idx[j % kk] / n + (j == kk))) / Z, (Y_ + 181 - 28 * a / (m - 1)) / Z))
        for a in range(m - 1):
            for j in range(kk): A_, B_ = a * (kk + 1) + j, (a + 1) * (kk + 1) + j; Fs += [(A_, B_ + 1, A_ + 1), (A_, B_, B_ + 1)]
        o = len(Ps); Ps += list(Rn[0][idx]); Us += [((X + 4 + 248 * (O[q, 0] - smin) / (Lg - smin)) / Z, (Y_ + 200 + 26 * (O[q, 1] - cen[1]) / 0.1) / Z) for q in idx]; Fs += [(o, o + j + 1, o + j) for j in range(1, kk - 1)]; Ps = np.array(Ps); Fs = np.array(Fs); Fs = Fs; Xx = Ps[Fs[:2]]; nn = np.cross(Xx[0][1] - Xx[0][0], Xx[0][2] - Xx[0][0]); Fs = Fs if nn @ (Xx[0].mean(0) - to3(cen[None], 0)[0]) > 0 else Fs[:, [0, 2, 1]]; fan = (Fs >= o).all(1); up_ = fan & (np.cross(Ps[Fs[:, 1]] - Ps[Fs[:, 0]], Ps[Fs[:, 2]] - Ps[Fs[:, 0]])[:, 1] > 0); Fs = np.where(up_[:, None], Fs[:, [0, 2, 1]], Fs); nb = H.vnormals(Ps, Fs); _, ii = cKDTree(P).query(Ps); parts[i].append(rows(Ps, nb, np.array(Us), EXT, CLOTH, W[ii], Fs))
    if style in ('sneaker', 'oxford'):                                 # sock between shoe and trouser leg
        G = TF[(f[:, 0] > 0.03) & (f[:, 1] < 0.26) & (f[:, 1] > 0.05)]; u, inv = np.unique(G, return_inverse=True); p2, w2, g2 = V[u], B.W[u], inv.reshape(-1, 3); p2, g2, w2 = clip(p2, g2, w2, p2[:, 1] - (top - 0.02)); p2, g2, w2 = clip(p2, g2, w2, 0.165 - p2[:, 1]); n2 = H.vnormals(p2, g2); p2 = p2 + n2 * 0.0025; a = np.arctan2(p2[:, 0] - p2[:, 0].mean(), p2[:, 2] - p2[:, 2].mean()) / (2 * pi_) + 0.5; uu2 = np.column_stack([(X + 4 + 246 * np.abs(a * 2 - 1)) / Z, (Y_ + 252 - (p2[:, 1] - 0.07) / 0.1 * 30) / Z]); r2 = H.reduce(p2, g2, 60, None, None, None, (24, 0)); [parts[i].append(rows(p2, n2, uu2, EXT, CLOTH, w2, r2[i])) for i in (0, 1) if len(r2[i])]
    out = []
    for i in range(3):
        L = []
        for r in parts[i]:
            r.pop('skin', None); L.append(r); m_ = {k_: v_.copy() for k_, v_ in r.items()}; m_['P'][:, 0] *= -1; m_['N'][:, 0] *= -1; m_['I'] = m_['I'][:, [0, 2, 1]]; sw = np.array([BI[b[0][:-2] + ('_r' if b[0].endswith('_l') else '_l')] if b[0][-2:] in ('_l', '_r') else j for j, b in enumerate(H.BONES)]); m_['B'] = sw[m_['B']]; L.append(m_)
        out.append(dict(body=join(L)))
    n = style + ('_m' if M(sex) else '_f'); write_part(n, out, None, None, dict(kind='shoes', sex=sex, tex='shoes')); print(n, [len(l['body']['I']) for l in out])
# ------------------------------------------------------------------ hats
def dome(S, rim, off, n=28, m=8, top=0.0, grow=0.0, flat=None):
    """Shell over the skull. rim(phi) -> height of the lower edge relative to the head centre; off(phi, t) thickness, t 0 rim .. 1 crown"""
    A = np.linspace(0, 2 * pi_, n + 1); R = []
    for i in range(m + 1):
        t = i / m; row = []
        for a in A:
            e0 = np.arcsin(np.clip(rim(a) / 0.115, -0.9, 0.9)); e = e0 + (pi_ / 2 - e0) * t; d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); co, nn, _, _ = S.bvh.ray_cast(Vector(S.c + d * 0.5), Vector(-d), 0.5); r = np.linalg.norm(np.array(co) - S.c) if co is not None else 0.11; row.append((a, e, r))
        R.append(row)
    r = np.array([[x[2] for x in w] for w in R]); r[:, -1] = r[:, 0]; r[-1] = r[-1].mean(); ext = np.hstack([r[:, :-1]] * 3); r = np.maximum(gaussian_filter(ext, (0.8, 1.6), mode='nearest')[:, n:2 * n + 1], r - 0.002); G = np.array([[S.c + np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]) * (r[i, j] + off(a, i / m)) for j, (a, e, _) in enumerate(row)] for i, row in enumerate(R)]); G[:, -1] = G[:, 0]
    if flat: G[..., 1] = flat(G)
    return G
def sheetgrid(G, rect, flip=False, kind=CLOTH, slot=EXT):
    m, n = G.shape[:2]; P = G.reshape(-1, 3); x0, y0, x1, y1 = rect; U = np.array([((x0 + (x1 - x0) * j / (n - 1)) / Z, (y1 + (y0 - y1) * i / (m - 1)) / Z) for i in range(m) for j in range(n)]); F = []
    for i in range(m - 1):
        for j in range(n - 1): a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j; F += [(a, b, c), (a, c, d)]
    F = np.array(F); F = F[:, [0, 2, 1]] if flip else F; N = H.vnormals(P, F); q = N.reshape(m, n, 3); 
    if np.allclose(G[:, 0], G[:, -1], atol=1e-6): e = nz(q[:, 0] + q[:, -1]); q[:, 0] = e; q[:, -1] = e
    w = np.zeros((len(P), len(H.BONES))); w[:, BI['head']] = 1; return rows(P, q.reshape(-1, 3), U, slot, kind, w, F)
HATS = dict(cap=0, beanie=1, hardhat=2, copcap=3)
def hat_sheet():
    p = Paint(base=0.5, tint=1.0, rough=0.85); p.map['px'] = lambda x, y: (x, y)
    for n, k in HATS.items():
        X, Y_ = quadrant(k); R = lambda x0, y0, x1, y1: [(X + x0, Y_ + y0), (X + x1, Y_ + y0), (X + x1, Y_ + y1), (X + x0, Y_ + y1)]
        if n == 'cap':
            [p.seam('px', [(X + 2 + 252 * i / 6, Y_), (X + 2 + 252 * i / 6, Y_ + 150)], 1.0, 1.0) for i in range(7)]; [p.stitch('px', [(X + 2 + 252 * i / 6 + o, Y_), (X + 2 + 252 * i / 6 + o, Y_ + 150)], 0.40) for i in range(7) for o in (-2, 2)]; p.stitch('px', [(X, Y_ + 144), (X + 256, Y_ + 144)], 0.4); p.poly('px', R(0, 160, 256, 214), col=0.44, tint=1); [p.stitch('px', [(X + 2, Y_ + v), (X + 254, Y_ + v)], 0.36) for v in range(164, 212, 7)]; p.poly('px', R(0, 216, 256, 256), col=0.36, tint=1)
            for cx in (2, 254): p.poly('px', [(X + cx - 20, Y_ + 96), (X + cx + 20, Y_ + 96), (X + cx + 20, Y_ + 128), (X + cx - 20, Y_ + 128)], col=0.85, tint=0, h=1.0); [p.line('px', [(X + cx - 14, Y_ + v), (X + cx + 14, Y_ + v + 4)], 2.2, col='#1f4d63', tint=0) for v in (102, 110, 118)]
        if n == 'beanie': p.poly('px', R(0, 0, 256, 256), col=0.5, tint=1, rough=0.95); [p.line('px', [(X + v, Y_), (X + v, Y_ + 256)], 1.5, col=0.40, tint=1, h=-1.3) for v in range(0, 256, 5)]; p.dark('px', [(X, Y_ + 162), (X + 256, Y_ + 162)], 3, 0.5)
        if n == 'hardhat': p.poly('px', R(0, 0, 256, 256), col=0.52, tint=1, rough=0.32); p.poly('px', R(0, 216, 256, 256), col=0.40, tint=1); [p.line('px', [(X + 252 * i / 4 + 2, Y_), (X + 252 * i / 4 + 2, Y_ + 150)], 5, h=1.6) for i in range(5)]; p.text('px', (X + 65, Y_ + 110), 'PMP', 17, '#28323c'); p.text('px', (X + 191, Y_ + 110), 'PMP', 17, '#28323c')
        if n == 'copcap': p.poly('px', R(0, 0, 256, 256), col='#141b2a', tint=0, rough=0.8); p.poly('px', R(0, 112, 256, 150), col='#0c0f16', tint=0); [p.line('px', [(X + v, Y_ + 113 + ((v // 8) % 2) * 9), (X + v + 8, Y_ + 113 + ((v // 8) % 2) * 9)], 9, col=0.78, tint=0) for v in range(0, 256, 8)]; [p.dot('px', (X + cx, Y_ + 92), 12, col='#c9a640', tint=0, h=2.0, rough=0.25) for cx in (2, 254)]; p.poly('px', R(0, 160, 256, 214), col=0.05, tint=0, rough=0.12); p.poly('px', R(0, 216, 256, 256), col=0.08, tint=0)
    finish_sheet(p, 'hats')
def hat(style, sex):
    S = Scalp(sex); k = HATS[style]; X, Y_ = quadrant(k); L = []; fr = lambda a: 0.5 + 0.5 * np.cos(a); q = lambda x0, y0, x1, y1: (X + x0, Y_ + y0, X + x1, Y_ + y1); LV = ((28, 8), (14, 5), (8, 3))
    for n, m in LV:
        A = np.linspace(0, 2 * pi_, n + 1); parts = []
        if style in ('cap', 'hardhat', 'copcap'):
            rim = (lambda a: -0.012 + 0.040 * fr(a)) if style != 'hardhat' else (lambda a: 0.004 + 0.028 * fr(a)); off = {'cap': lambda a, t: 0.014 + 0.007 * np.sin(t * pi_) * (0.6 + 0.4 * fr(a)), 'hardhat': lambda a, t: 0.021 + 0.013 * np.sin(np.clip(t * 1.1, 0, 1) * pi_ / 2), 'copcap': lambda a, t: 0.012}[style]; G = dome(S, rim, off, n, m)
            if style == 'copcap':
                b0 = G[0]; ax = S.c * [1, 0, 1]; h_ = np.array([0, 1.0, 0]); O_ = nz((b0 - S.c) * [1, 0, 1]); tilt = lambda e: h_ * e; r1 = b0 + O_ * 0.001 + h_ * 0.036; r2 = b0 + O_ * 0.034 + h_[None] * 0.060 + h_ * (0.022 * fr(A))[:, None]; r3 = b0 + O_ * 0.028 + h_ * (0.071 + 0.026 * fr(A))[:, None]; c_ = r3[:-1].mean(0) + h_ * 0.006; r4 = r3 * 0.35 + c_ * 0.65; r5 = np.tile(c_, (n + 1, 1)); parts += [sheetgrid(np.array([b0, r1]), q(2, 112, 254, 150)), sheetgrid(np.array([r1, r2, r3]), q(2, 60, 254, 112)), sheetgrid(np.array([r3, r4, r5]), q(2, 4, 254, 58))]
            else: parts.append(sheetgrid(G, q(2, 4, 254, 150)))
            g0 = G[0]; ins = np.array([g0, S.c + (g0 - S.c) * 0.93]); parts.append(sheetgrid(ins, q(2, 218, 254, 254), True))
            vis = 9 if n == 28 else (5 if n == 14 else 3); wd = {'cap': 0.95, 'hardhat': 1.0, 'copcap': 0.95}[style]; ln = {'cap': 0.072, 'hardhat': 0.040, 'copcap': 0.050}[style]; V0, V1, V2 = [], [], []
            for a in np.linspace(-wd, wd, vis): i = (a % (2 * pi_)) / (2 * pi_) * n; b = g0[int(i)] * (1 - i % 1) + g0[min(int(i) + 1, n)] * (i % 1); s_ = np.cos(a / wd * pi_ / 2) ** 0.55; f_ = np.array([np.sin(a) * 0.35, 0, 1.0]); dr = -0.012 - 0.016 * (a / wd) ** 2 - (0.012 if style == 'copcap' else 0); V0.append(b); V1.append(b + f_ * ln * 0.55 * s_ + [0, dr * 0.5, 0]); V2.append(b + f_ * ln * s_ + [0, dr, 0])
            vg = np.array([V0, V1, V2]); parts += [sheetgrid(vg[::-1], q(2, 162, 254, 212), True), sheetgrid(vg[::-1] - [0, 0.0025, 0], q(2, 218, 254, 254))]
            if style == 'hardhat': o_ = nz((g0 - S.c) * [1, 0, 1]); parts += [sheetgrid(np.array([g0 + o_ * 0.012 - [0, 0.004, 0], g0]), q(2, 150, 254, 158)), sheetgrid(np.array([g0 + o_ * 0.012 - [0, 0.0045, 0], g0 - [0, 0.002, 0]]), q(2, 218, 254, 254), True)]
        else:
            G = dome(S, lambda a: -0.030 + 0.052 * fr(a), lambda a, t: 0.014 + 0.004 * np.sin(t * pi_) + 0.012 * sm(0.75, 1.0, t), n, m); parts.append(sheetgrid(G, q(2, 4, 254, 158))); g0 = G[0]; o_ = nz(g0 - S.c); u1 = G[1] * 0.6 + G[2 if m > 3 else 1] * 0.4; parts.append(sheetgrid(np.array([S.c + (g0 - S.c) * 0.95, g0 + o_ * 0.005, (g0 + u1) / 2 + o_ * 0.009, u1 + o_ * 0.007, u1 - o_ * 0.001]), q(2, 164, 254, 254)))
        L.append(dict(body=join(parts)))
    nm = f"{style}_{'m' if M(sex) else 'f'}"; write_part(nm, L, None, None, dict(kind='hat', sex=sex, tex='hats')); print(nm, [len(l['body']['I']) for l in L])
def under_hat(sex):
    """Short hair that shows below a hat."""
    from hair import STYLE, grow, WISP, tang
    S = Scalp(sex, hair_h=0.058); out = []
    for q in (0, 1): r = np.random.default_rng(4); P, N, h = S.roots((150, 60)[q], 21, 0.001, lambda X_: X_[:, 1] < 0.012); X = P - S.c; J = r.normal(0, 0.10, (len(P), 3)); L_ = np.full(len(P), 0.024) * r.uniform(0.8, 1.2, len(P)); st = lambda p, d, nn, t, i: tang(np.array([0, -0.85, -0.6]), nn) + nn * 0.08 + J[i]; g = grow(S, P, N, L_, st, np.full(len(P), 0.0065), (3, 2)[q], np.full(len(P), 0.015) * (1, 1.7)[q], WISP, r, puff=0.4, twist=0.15, ao0=0.7); g = cat([cap(S, lambda P_: 0.005 + 0 * P_[:, 0], vpar(), (200, 90)[q]), g]); w = np.zeros((len(g[0]), len(H.BONES))); w[:, BI['head']] = 1; out.append(dict(hair=rows(g[0], g[1], g[2], HAIR, KHAIR, w, g[4], g[3])))
    g = cap(S, lambda P_: 0.006 + 0 * P_[:, 0], vpar(), 50); w = np.zeros((len(g[0]), len(H.BONES))); w[:, BI['head']] = 1; out.append(dict(hair=rows(g[0], g[1], g[2], HAIR, KHAIR, w, g[4], g[3]))); n = 'hair_under_' + ('m' if M(sex) else 'f'); write_part(n, out, None, None, dict(kind='hair', sex=sex, tex='hairtex')); print(n, [len(l['hair']['I']) for l in out])
if __name__ == '__main__':
    hat_sheet(); [hat(k, x) for k in HATS for x in (1, 0)]          # the shoes come from shoes.py
