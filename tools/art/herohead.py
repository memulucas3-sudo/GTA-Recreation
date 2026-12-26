"""Hero heads and hands: the full base mesh, photographed skin (CC0 MakeHuman), pores, single hairs, own eyeballs. Two squares of 1024: head | hands, neck, eyes, teeth."""
from herolib import *
from canvas import Canvas, grain
from people import HEADS
import glob, ctypes
SK = '/opt/src/mhassets/sys/skins/'; ZH = 1024
_cc = {}
def lib():
    """C helpers (rast.c), compiled on first use"""
    if 'l' not in _cc:
        import subprocess
        s = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rast.c'); o = ROOT + '/build/c/hairs.so'; os.makedirs(os.path.dirname(o), exist_ok=True)
        if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(s): subprocess.run(['clang-18', '-O3', '-ffast-math', '-march=x86-64-v3', '-shared', '-fPIC', '-o', o, s, '-lm'], check=True)
        l = ctypes.CDLL(o); f = np.ctypeslib.ndpointer('f4', flags='C'); l.strokes.argtypes = [ctypes.c_int, ctypes.c_int, f, f, f, f, ctypes.c_int, ctypes.c_int, f, f]; l.strokes.restype = None; _cc['l'] = l
    return _cc['l']
def skin_photo(n): return lin(photo(sorted(glob.glob(SK + '*/' + n + '.png'))[0]))
def head_mesh(name='jude', **over):
    k = dict(HEADS[name]); det = dict(k['det']); det.update(over); det = {a: b for a, b in det.items() if b}; V = face(name, k['sex'], k['age'], k['race'], det); V, k['lipc'] = close_mouth(V); return V, k
def smooth_body():
    """one step of Catmull-Clark on the whole base mesh, as a table of weights -> S (new x old), quads, their texture places, parent face"""
    def make():
        Q = np.array([f for f, _ in BG['body']]); T = np.array([t for _, t in BG['body']]); nv, nf = len(BV), len(Q); a, b = Q, np.roll(Q, -1, 1); lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo.astype(np.int64) * nv + hi; ek, ei = np.unique(key, return_inverse=True); ei = np.asarray(ei).reshape(-1, 4); ne = len(ek); e0, e1 = ek // nv, ek % nv; cnt = np.bincount(ei.ravel(), minlength=ne); fr = np.arange(nf); I = lambda r, c, v, sh: sp.csr_matrix((v, (r, c)), sh)
        Fp = I(np.repeat(fr, 4), Q.ravel(), np.full(nf * 4, 0.25), (nf, nv)); inn = cnt == 2; em = I(np.r_[np.arange(ne)] * 1, e0, np.full(ne, 0.5), (ne, nv)) + I(np.arange(ne), e1, np.full(ne, 0.5), (ne, nv)); ef = I(ei.ravel(), np.repeat(fr, 4), np.full(nf * 4, 0.5), (ne, nf)) @ Fp; Di = sp.diags(inn.astype(float)); E_ = Di @ (em * 0.5 + ef * 0.5) + sp.diags((~inn).astype(float)) @ em
        val = np.bincount(np.r_[e0, e1], minlength=nv).astype(float); nfv = np.bincount(Q.ravel(), minlength=nv).astype(float); bd = np.zeros(nv, bool); bd[np.r_[e0[~inn], e1[~inn]]] = True; vf = I(Q.ravel(), np.repeat(fr, 4), 1 / nfv[Q.ravel()], (nv, nf)) @ Fp; ve = I(np.r_[e0, e1], np.r_[np.arange(ne)] .repeat(1).tolist() + np.arange(ne).tolist(), 1 / np.maximum(val[np.r_[e0, e1]], 1), (nv, ne)) @ em; n = np.maximum(val, 1); inside = sp.diags(1 / n) @ vf + sp.diags(2 / n) @ ve + sp.diags((n - 3) / n); be = np.flatnonzero(~inn); vb = I(np.r_[e0[be], e1[be]], np.r_[e1[be], e0[be]], np.full(2 * len(be), 0.125), (nv, nv)) + sp.identity(nv) * 0.75; crowd = np.bincount(np.r_[e0[be], e1[be]], minlength=nv); ok = bd & (crowd == 2); Vn = sp.diags((~bd).astype(float)) @ inside + sp.diags(ok.astype(float)) @ vb + sp.diags((bd & ~ok).astype(float)); S = sp.vstack([Vn, E_, Fp]).tocsr()
        q = np.stack([np.stack([Q[:, i], nv + ei[:, i], nv + ne + fr, nv + ei[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 4); uv = BT[T]; mid = (uv + np.roll(uv, -1, 1)) / 2; cen = uv.mean(1); t = np.stack([np.stack([uv[:, i], mid[:, i], cen, mid[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 4, 2); return S, q, t.astype('f8'), np.repeat(fr, 4)
    return cache('smoothbody', make)
class Body:
    """a figure on the finer mesh: places, normals, bone weights, texture places of the photographs"""
    def __init__(s, V, W): s.V = V; s.S, s.q, s.t, s.par = smooth_body(); s.P = s.S @ V; s.W = s.S @ W; s.W = s.W / s.W.sum(1, keepdims=True); d = np.linalg.norm(s.P[s.q[:, 0]] - s.P[s.q[:, 2]], axis=1) <= np.linalg.norm(s.P[s.q[:, 1]] - s.P[s.q[:, 3]], axis=1); s.cut = d; s.N = H.vnormals(s.P, s.tri(np.arange(len(s.q)))[0])
    def tri(s, k):
        q, d = s.q[k], s.cut[k]; c = np.where(d[:, None, None], np.array([[0, 1, 2], [0, 2, 3]]).reshape(1, 6)[:, None], np.array([[0, 1, 3], [1, 2, 3]]).reshape(1, 6)[:, None])[:, 0]; return np.take_along_axis(q, c, 1).reshape(-1, 3), c
    def piece(s, faces, uvf, tag):
        """faces: numbers of base faces"""
        k = np.flatnonzero(np.isin(s.par, faces)); F, c = s.tri(k); t = np.take_along_axis(s.t[k], c[..., None], 1).reshape(-1, 2); tu, T = np.unique(np.round(t, 7), axis=0, return_inverse=True); vu, F = np.unique(F, return_inverse=True); m = Mesh(s.P[vu], np.asarray(F).reshape(-1, 3), np.asarray(T).reshape(-1, 3), uvf(tu), s.W[vu]); m.tag[:] = tag; m.v = vu; m.bt = tu; m.nor = s.N[vu]; return m
def parts(V):
    """head with neck, eye sockets, inside of the mouth, collar bones: numbers of base faces"""
    nk = H.joint(V, 'joint-neck'); head, eyes, mouth, chest = [], [], [], []
    for i, (f, t) in enumerate(BG['body']):
        u, v = BT[t[0]]; p = V[f]
        if u > 0.60 and v > 0.14 and p[:, 1].mean() > nk[1] - 0.12: head.append(i)
        elif u < 0.155 and 0.54 < v < 0.634: eyes.append(i)
        elif u > 0.756 and v < 0.14 and p[:, 1].min() > 1.3: mouth.append(i)
        elif p[:, 1].min() > nk[1] - 0.165 and np.abs(p[:, 0]).max() < 0.155 and v > 0.7: chest.append(i)
    return head, eyes, mouth, chest
def close_mouth(V, rest=0.0004, upper=0.55):
    """lips that rest on each other: the front rolls of both lips move together until only a fine line is left. -> places, line between them (x, y)"""
    o = V.copy(); FB = H.tris(BG['body'])[0]; h, e, m, c = parts(V); f = BG['body']; ids = np.array(sorted({i for q in h + m for i in f[q][0]})); hv = np.array(sorted({i for q in h for i in f[q][0]})); mv = {i for q in m for i in f[q][0]}; ring = np.array([i for i in hv if i in mv]); xm = V[ring, 0].max(); g = np.linspace(-xm, xm, 41); rc = V[ring].mean(0)
    for it in range(2):
        N = H.vnormals(o, FB); X = o[hv]; near = (np.abs(X[:, 1] - rc[1]) < 0.0115) & (X[:, 2] > rc[2] - 0.016); U_, L_ = X[near & (N[hv][:, 1] < 0.02)], X[near & (N[hv][:, 1] > 0.02)]; yu, yl = [], []
        for x in g:
            a, b = U_[np.abs(U_[:, 0] - x) < 0.0028], L_[np.abs(L_[:, 0] - x) < 0.0028]; mid = rc[1]; a, b = a[a[:, 1] > mid - 0.004], b[b[:, 1] < mid + 0.004]
            if len(a) and len(b): a, b = a[a[:, 2] > a[:, 2].max() - 0.0035], b[b[:, 2] > b[:, 2].max() - 0.0035]; yu.append(a[:, 1].min()); yl.append(b[:, 1].max())
            else: yu.append(np.nan); yl.append(np.nan)
        yu, yl = np.array(yu), np.array(yl); ok = np.isfinite(yu); yu, yl = np.interp(g, g[ok], yu[ok]), np.interp(g, g[ok], yl[ok]); yu, yl = (yu + yu[::-1]) / 2, (yl + yl[::-1]) / 2; gap = np.clip(gaussian_filter(yu - yl - rest, 1.5, mode='nearest'), 0, 0.006) * sm(xm + 0.001, xm - 0.005, np.abs(g)); y = gaussian_filter(yu * (1 - upper) + yl * upper, 1.5, mode='nearest'); first = float(gap.max()) if it == 0 else first; Y = o[ids]; d = Y[:, 1] - np.interp(Y[:, 0], g, y); w = np.interp(Y[:, 0], g, gap) * sm(0.013, 0.0035, np.abs(d)) * sm(rc[2] - 0.030, rc[2] - 0.016, Y[:, 2]); o[ids, 1] += np.where(d > 0, -upper, 1 - upper) * w
    print('gap between the lips (mm)', round(first * 1000, 2), '->', round(float(gap.max()) * 1000, 2)); return o, np.column_stack([g, y])
def link(L):
    """joins pieces; .v .bt .nor go along"""
    M = join_mesh(L); M.v = np.concatenate([m.v for m in L]); M.bt = np.vstack([m.bt for m in L]); M.nor = np.vstack([m.nor for m in L]); M.N = lambda: M.nor; return M
class Hair2D:
    """hairs drawn along the skin: a direction in space becomes a direction on the sheet"""
    def __init__(s, p, n, cov):
        s.p, s.n, s.cov = p, n, cov; h, w = cov.shape; g = lambda a: np.gradient(p, axis=a); s.gx, s.gy = g(1), g(0); s.sx = np.clip(np.linalg.norm(s.gx, axis=-1), 6e-5, 1.4e-3); s.sy = np.clip(np.linalg.norm(s.gy, axis=-1), 6e-5, 1.4e-3); s.out = np.zeros((h, w), 'f4'); s.col = np.full((h, w), 0.5, 'f4')
    def roots(s, w, n, r):
        q = (w * s.cov * s.sx * s.sy).ravel(); c = np.cumsum(q); i = np.searchsorted(c, r.random(n) * c[-1]); y, x = np.unravel_index(np.clip(i, 0, len(q) - 1), w.shape); return np.column_stack([x + r.random(n), y + r.random(n)])
    def at(s, X, *im): x = np.clip(X[:, 0].astype(int), 0, s.cov.shape[1] - 1); y = np.clip(X[:, 1].astype(int), 0, s.cov.shape[0] - 1); return [a[y, x] for a in im]
    def draw(s, X, L, steer, segs, wide, opa, val, tip=0.35):
        """X roots in pixels, L lengths in m, steer(place, normal, t) -> direction in space, wide = thickness in m"""
        n = len(X); Q = [X.astype(float)]; wd = []
        for j in range(segs + 1):
            pp, nn, gx, gy, sx, sy = s.at(Q[-1], s.p, s.n, s.gx, s.gy, s.sx, s.sy); wd.append(np.broadcast_to(wide, (n,)) / (sx + sy) * (1 - (1 - tip) * j / segs))
            if j == segs: break
            d = steer(pp, nn, (j + 0.5) / segs); d = nz(d - nn * (d * nn).sum(1, keepdims=True)); a, b, c = (gx * gx).sum(1), (gx * gy).sum(1), (gy * gy).sum(1); u, v = (gx * d).sum(1), (gy * d).sum(1); D = np.maximum(a * c - b * b, 1e-16); dx, dy = (c * u - b * v) / D, (a * v - b * u) / D; st = np.column_stack([dx, dy]) * (L / segs)[:, None]; l = np.linalg.norm(st, axis=1); st *= np.minimum(1, 14 / np.maximum(l, 1e-6))[:, None]; Q.append(Q[-1] + st)
        lib().strokes(n, segs + 1, np.ascontiguousarray(np.stack(Q, 1), 'f4'), np.ascontiguousarray(np.stack(wd, 1), 'f4'), np.ascontiguousarray(np.broadcast_to(opa, (n,)), 'f4'), np.ascontiguousarray(np.broadcast_to(val, (n,)), 'f4'), s.cov.shape[1], s.cov.shape[0], s.out, s.col); return s
def edge_line(V, a, b):
    """places where two groups of base faces meet (densified)"""
    f = BG['body']; e = lambda g: {(min(f[q][0][i], f[q][0][(i + 1) % 4]), max(f[q][0][i], f[q][0][(i + 1) % 4])) for q in g for i in range(4)}; q = sorted(e(a) & e(b)); return np.vstack([V[i] * (1 - t) + V[j] * t for i, j in q for t in (0, 0.2, 0.4, 0.6, 0.8)])
def ball(V, s):
    """middle and half axes of the eyeball (slightly longer than wide, as the lids expect)"""
    g = H.idx(f'helper-{s}-eye'); a, b = V[g].min(0), V[g].max(0); return (a + b) / 2, (b - a) / 2 * np.array([1.0, 1.0, 0.985])
def around(p, n, V, k):
    """often used measures: eye height, mouth, fields of the face"""
    el = H.joint(V, 'joint-l-eye'); ey, ez = el[1], el[2]; my = lipline(V)[1]; x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x); q = np.stack([ax, y, z], -1)
    D = lambda c, s=(1, 1, 1): np.linalg.norm((q - np.array(c)) / np.array(s), axis=-1); return ey, ez, my, x, y, z, ax, D
def worley(shape, cell, seed, w=None):
    """distance in pixels to scattered points (one per cell on average) and a random number per point"""
    r = np.random.default_rng(seed); h, ww = shape; gy, gx = np.mgrid[0:h // cell + 1, 0:ww // cell + 1]; P = np.column_stack([(gx.ravel() + r.random(gx.size)) * cell, (gy.ravel() + r.random(gx.size)) * cell]); t = cKDTree(P); Y, X = np.mgrid[0:h, 0:ww]; d, i = t.query(np.column_stack([X.ravel() + 0.5, Y.ravel() + 0.5])); return d.reshape(shape).astype('f4'), r.random(len(P))[i].reshape(shape).astype('f4')
def tone(c, mask, goal, keep=1.0):
    """moves the photograph's average skin to the wanted tone (linear)"""
    m = np.median(c[mask], 0); return c * (goal / m) ** keep
def paint_head(V, k, M, solids, Z_=ZH):
    """-> canvas with colour, normals, light and gloss of face, neck and scalp"""
    sex, age, name = k['sex'], k['age'], k['name']; r = np.random.default_rng(zlib.crc32(name.encode())); C = Canvas(M, Z_, {1: 0.00025, 2: 0.0002, 3: 0.0003}); p, n = C.p.astype('f4'), C.n; cov = C.cov; hd, sk, mo = C.on(1), C.on(2), C.on(3); ey, ez, my, x, y, z, ax, D = around(p, n, V, k); uvb, _ = texel(M, Z_, M.bt[M.T]); u_, v_ = uvb[..., 0], 1 - uvb[..., 1]
    ph = 0
    for f, w in k['photo']: im = skin_photo(f); ph = ph + w * bil(im, u_ * im.shape[1], v_ * im.shape[0])
    H2 = Hair2D(p, n, cov); px = (H2.sx + H2.sy) / 2; front = sm(-0.2, 0.35, n[..., 2]); hl = hairline(V, p, n, k)
    # light that was photographed along goes out, blotches and spots stay
    L = lum(ph); face_ = hd & (hl < -0.004) & (z > 0.02) & (y > ey - 0.10); L0 = np.median(L[face_]); lo = gaussian_filter(np.where(hd, L, 0), 34) / (gaussian_filter(hd.astype('f4'), 34) + 1e-3); ph = ph * ((lo / L0) ** -0.62)[..., None]
    # eyes painted into the photograph -> skin of the surroundings
    eb = [ball(V, s) for s in 'lr']; lid = np.minimum(*[np.hypot((x - c[0]) / 0.0185, (y - c[1] + 0.0006) / 0.0088) + 6 * (z < c[2] - 0.004) for c, _ in eb]); bad = hd & (lid < 1.0); good = (hd & ~bad).astype('f4'); q = gaussian_filter(good, 11) + 1e-4; fill = np.dstack([gaussian_filter(ph[..., i] * good, 11) / q for i in range(3)]); w = sm(1.25, 0.90, lid)[..., None] * hd[..., None]; ph = ph * (1 - w) + fill * w
    goal = lin(np.array([int(k['skin'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); col = tone(ph, face_, goal); col = col * (1 - 0.18) + 0.18 * col.mean(-1, keepdims=True) * (goal / goal.mean()); th = lambda f, s, o=3: noise(p, f, s, o) - 0.5
    # blood and pigment under the skin
    lips = np.clip(mask('mpfb_lips')(uvb), 0, 1); lips = gaussian_filter(lips.astype('f4'), 1.0) * sm(0.034, 0.029, ax) * (y > my - 0.022) * (y < my + 0.020); red = 0.50 * gs(D((0.041, ey - 0.041, ez + 0.010), (1.15, 0.9, 1)), 0.022) + 0.55 * gs(D((0, ey - 0.043, ez + 0.040)), 0.016) + 0.35 * gs(D((0.013, ey - 0.050, ez + 0.02)), 0.009) + 0.22 * gs(D((0, my - 0.028, ez + 0.02)), 0.016) + 0.45 * gs(D((0.081, ey - 0.012, ez - 0.10), (0.6, 1.4, 1)), 0.022) + 0.22 * gs(D((0.018, ey + 0.004, ez)), 0.010); red = np.clip(red + 0.55 * th(55, 21) * front + 0.35 * th(150, 22), -0.3, 1.1) * k.get('red', 1.0); col = col * np.exp(red[..., None] * np.array([0.05, -0.17, -0.15])); pig = th(26, 23) * 0.10 + th(420, 24, 2) * 0.10 + th(1100, 25, 1) * 0.07; col = col * np.exp(pig[..., None] * np.array([0.8, 1.0, 1.15])); soc = gs(D((0.031, ey - 0.012, ez + 0.0), (1.55, 0.75, 1)), 0.0125); col = col * (1 - soc[..., None] * np.array([0.13, 0.15, 0.09]) * k.get('tired', 1.0)); lidc = gs(D((0.030, ey + 0.008, ez + 0.006), (1.6, 0.7, 1)), 0.010); col = col * (1 - lidc[..., None] * np.array([0.05, 0.12, 0.10]))
    for i in range(k.get('moles', 9)): j = r.choice(np.flatnonzero(face_)); c = p.reshape(-1, 3)[j]; s_ = r.uniform(0.0004, 0.0010); d = np.linalg.norm(p - c, axis=-1); col = col * (1 - (r.uniform(0.25, 0.6) * np.exp(-(d / s_) ** 2))[..., None] * np.array([0.8, 1.0, 1.05]))
    d1, r1 = worley((Z_, Z_), 11, 31); fr = k.get('freckles', 0.12) * gs(D((0.026, ey - 0.030, ez + 0.02), (1.5, 0.8, 1)), 0.026) + 0.05; col = col * (1 - ((r1 < 0.35) * np.exp(-(d1 / (1.1 + 1.2 * r1)) ** 2) * fr)[..., None] * np.array([0.7, 1.0, 1.1]))
    # lips
    lc = np.array(k.get('lips', (0.88, 0.62, 0.58))) * goal; q = (lips * 0.58)[..., None]; col = col * (1 - q) + (lc * (lum(col) / lum(goal))[..., None] ** 0.8) * q; lx = th(1, 40, 1) * 0; stri = noise(np.stack([x * 3.2, y * 0.5, z * 0.4], -1), 300, 41, 2) - 0.5; col = col * (1 + 0.30 * (lips * stri)[..., None]); yc = np.interp(x, k['lipc'][:, 0], k['lipc'][:, 1]); seam_ = np.exp(-((y - yc) / 0.0010) ** 2) * sm(0.029, 0.024, ax) * (z > ez - 0.02); col = col * (1 - 0.45 * seam_[..., None]); corner = gs(np.hypot(ax - k['lipc'][-1, 0] - 0.0005, y - k['lipc'][-1, 1]), 0.0036) * (z > ez - 0.02); col = col * (1 - 0.25 * corner[..., None])
    # rims of the lids: moist, pink; roots of the lashes dark
    ln = k['lidline']; tr = cKDTree(ln); dm = np.full((Z_, Z_), 0.05, 'f4'); near = hd | sk; near &= (np.minimum(*[np.linalg.norm(p - c, axis=-1) for c, _ in eb]) < 0.035); dm[near] = tr.query(p[near])[0]; ex = np.minimum(*[np.where(np.sign(x) == np.sign(c[0]), np.abs(x - c[0]), 1) for c, _ in eb]); up_ = sm(-0.0010, 0.0010, y - ey + 0.0014); lash = np.exp(-(dm / 0.00085) ** 2) * hd * (0.62 * up_ + 0.26 * (1 - up_)); col = col * (1 - lash[..., None] * np.array([0.95, 1.0, 1.0])); wet = np.where(sk, np.exp(-(dm / 0.0016) ** 2), 0); rim = lin(np.array([0.80, 0.55, 0.49])) * (0.75 + 0.5 * lum(goal)); col = np.where(sk[..., None], rim * (0.72 + 0.28 * wet)[..., None], col); col = np.where(mo[..., None], np.array([0.16, 0.035, 0.030]) * (0.4 + 0.6 * sm(0.02, 0.05, z))[..., None], col)
    # ---- hairs
    ht = np.zeros((Z_, Z_), 'f4'); ink = lin(np.array([int(k['hair'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); ok = hd & (lips < 0.25)
    t = np.clip((ax - 0.0105) / 0.0435, -0.3, 1.4); bw = k.get('brow', 1.0); arch = ey + k.get('browh', 0.0) + (0.0172 + 0.0030 * sm(0.0, 0.62, t) - 0.0100 * np.clip(t - 0.66, 0, 1) if sex > 0.5 else 0.0175 + 0.0068 * sm(0.0, 0.62, t) - 0.0125 * np.clip(t - 0.66, 0, 1)); tk = (0.0043 if sex > 0.5 else 0.0031) * bw * (0.95 + 0.25 * sm(0.0, 0.3, t) - 0.72 * np.clip(t - 0.1, 0, 1.1)); band = np.exp(-np.abs((y - arch) / (tk * 0.80)) ** 2.6) * sm(-0.10, 0.16, t) * sm(1.16, 0.84, t) * (z > ez - 0.03) * ok; B = Hair2D(p, n, cov); nb = int((820 if sex > 0.5 else 520) * min(bw, 1.5)); X = B.roots(band * (1 - 0.30 * np.clip(t, 0, 1)), nb, r); pp, tt, off = B.at(X, p, t, y - arch); sx = np.sign(pp[:, 0]); jt = r.normal(0, 0.16, (nb, 3)); st = lambda P_, N_, s_: np.stack([sx * (0.30 + 1.0 * sm(0.02, 0.40, tt) + 0.25 * s_), 1.0 - 1.30 * sm(0.02, 0.62, tt) - np.clip(off / 0.0035, -1, 1) * 0.42 - 0.35 * s_, 0 * tt], 1) + jt; B.draw(X, r.uniform(0.0050, 0.0092, nb) * (1 - 0.30 * np.clip(tt, 0, 1)), st, 5, 0.00016, r.uniform(0.60, 0.98, nb), r.uniform(0.6, 1.5, nb)); bm = np.clip(B.out + 0.42 * gaussian_filter(band.astype('f4'), 1.5), 0, 0.96); col = col * (1 - bm[..., None]) + (ink * 1.15 * B.col[..., None]) * bm[..., None]; ht += 0.00016 * gaussian_filter(B.out, 0.6)
    jaw = np.zeros((Z_, Z_), 'f4')
    if sex > 0.5 and k.get('stubble', 0) > 0:
        s_ = k['stubble']; chk = sm(0.0, 0.026, (ey - 0.050) - y + 0.60 * np.clip(ax - 0.044, 0, 1) - 0.20 * np.clip(0.044 - ax, 0, 1) * sm(my, my + 0.02, y)); low = sm(my - 0.078, my - 0.054, y + 0.30 * np.clip(ez - 0.03 - z, 0, 1)); side = sm(ez - 0.092, ez - 0.066, z); mous = sm(0.036, 0.027, ax) * sm(my + 0.021, my + 0.0145, y) * sm(my + 0.001, my + 0.004, y); chin = gs(D((0, my - 0.027, ez + 0.02), (1.1, 1, 1)), 0.020); bare = 0.70 * gs(D((0.037, my + 0.010, ez)), 0.014) + 0.45 * gs(D((0.020, my - 0.014, ez)), 0.006); jaw = np.clip((chk * (1 - bare) + mous * 0.95 + 0.30 * chin) * low * side, 0, 1) * ok * (1 - lips) * (0.78 + 0.7 * (th(60, 51) + 0.12)).clip(0.3, 1.2); jaw = np.clip(jaw, 0, 1); col = col * (1 - (jaw * s_ * 0.27)[..., None] * np.array([1.0, 0.80, 0.62])); S = Hair2D(p, n, cov); ns = int(21000 * s_); X = S.roots(jaw ** 1.25, ns, r); pp, m_ = S.at(X, p, mous); jt = r.normal(0, 0.30, (ns, 3)); st = lambda P_, N_, t_: np.stack([P_[:, 0] * (6 + 14 * m_), -1.0 + 0.6 * sm(my - 0.045, my - 0.085, P_[:, 1]), 0.15 + 0 * m_], 1) + jt + N_ * 0.0; S.draw(X, r.uniform(0.0010, 0.0027, ns) * (0.8 + 0.4 * s_), st, 2, 0.000135, r.uniform(0.45, 1.0, ns), r.uniform(0.55, 1.8, ns)); q = np.clip(S.out, 0, 0.92)[..., None]; col = col * (1 - q) + (ink * 1.25 * S.col[..., None] + goal * 0.02) * q; ht += 0.00010 * gaussian_filter(S.out, 0.5) + 0.00004 * jaw
    # scalp: shade of the roots and single hairs across the border
    if k.get('scalp', 0.9) > 0.05:
        wb = 0.0040 * th(110, 61, 2) * 2; sc = sm(0.000, 0.016, hl + wb) * hd; S = Hair2D(p, n, cov); ns = 15000; X = S.roots(np.exp(-((hl + wb - 0.0060) / 0.0085) ** 2) * hd + 0.10 * sc, ns, r); pp, h_ = S.at(X, p, hl); f_ = sm(ez - 0.050, ez - 0.004, pp[:, 2]); lo_ = sm(ey + 0.014, ey - 0.012, pp[:, 1]); jt = r.normal(0, 0.22, (ns, 3)); st = lambda P_, N_, t_: np.stack([P_[:, 0] * 5, f_ * (1 - lo_) - 1.25 * lo_ - 0.30 * (1 - f_), -0.60 - 0.3 * (1 - f_)], 1) + jt; S.draw(X, r.uniform(0.0028, 0.0100, ns), st, 4, 0.00010, r.uniform(0.35, 0.90, ns) * np.clip(0.55 + h_ / 0.008, 0.25, 1), r.uniform(0.6, 1.5, ns)); q = np.clip(0.80 * sc + S.out * (1 - 0.5 * sc), 0, 0.95)[..., None] * k.get('scalp', 0.9); col = col * (1 - q) + (ink * (0.70 + 0.45 * S.col)[..., None] + goal * 0.035) * q; C.scalp = q[..., 0]; ht += 0.00007 * gaussian_filter(S.out, 0.5)
    else: C.scalp = np.zeros((Z_, Z_), 'f4')
    for sc_ in k.get('scar', ()): a0, a1 = np.array(sc_[0]) + [0, ey, ez], np.array(sc_[1]) + [0, ey, ez]; d = a1 - a0; tt = np.clip(((p[..., :2] - a0[:2]) @ d[:2]) / (d[:2] @ d[:2]), 0, 1); dd = np.linalg.norm(p[..., :2] - (a0[:2] + tt[..., None] * d[:2]), axis=-1) + 9 * (z < ez - 0.02); q = np.exp(-(dd / 0.0011) ** 2); col = col * (1 - 0.65 * q[..., None]) + 0.65 * q[..., None] * goal * np.array([1.30, 1.18, 1.16]); ht -= 0.00012 * np.exp(-(dd / 0.0008) ** 2) - 0.00006 * np.exp(-((dd - 0.0016) / 0.0007) ** 2)
    # ---- relief: pores, fine net, lines of expression
    dp, rp = worley((Z_, Z_), 5, 71); big = np.clip(0.85 * gs(D((0, ey - 0.040, ez + 0.03), (1.0, 1.3, 1)), 0.022) + 0.75 * gs(D((0.028, ey - 0.042, ez + 0.01), (1.1, 1, 1)), 0.020) + 0.30 * sm(ey + 0.030, ey + 0.045, y) * front + 0.35 * gs(D((0, my - 0.028, ez + 0.02)), 0.018) + 0.18, 0, 1) * (1 - lips); pore = np.exp(-(dp / (0.85 + 0.55 * rp)) ** 2) * big * (rp > 0.25); ht -= 0.000075 * pore; col = col * (1 - 0.16 * pore[..., None] * np.array([0.8, 1.0, 1.0])); net = grain((Z_, Z_), 72, (0.8, 1.0), (1.7, 0.9)); ht += 0.0000105 * net * (1 - lips) * hd; bl = grain((Z_, Z_), 73, (5.0, 1.0)); ht += 0.000022 * bl * hd; ht += 0.000090 * lips * stri
    # the photograph's own fine relief
    Lh = lum(ph); hp = gaussian_filter(Lh, 1.0) - gaussian_filter(Lh, 7.0); ht += np.clip(hp / L0, -0.12, 0.12) * 0.0006 * hd * (1 - C.scalp) * (1 - w[..., 0])
    ag = k.get('lines', max(0.0, age - 0.25)); yb = y + 0.0016 * np.sin(x * 95) + 0.0012 * np.sin(x * 210 + 1)
    for dy, a_ in ((0.034, 0.7), (0.0415, 1.0), (0.0495, 0.6)): q = np.exp(-((yb - ey - dy) / 0.0010) ** 2) * sm(0.046, 0.020, ax) * front; ht -= 0.00013 * ag * a_ * q; col = col * (1 - 0.10 * ag * a_ * q[..., None])
    for c, ang in (((0.049, ey + 0.004), 18), ((0.0495, ey - 0.0005), -4), ((0.049, ey - 0.0055), -26)):       # corners of the eyes
        a_ = np.radians(ang); u = (ax - c[0]) * np.cos(a_) + (y - c[1]) * np.sin(a_); w_ = -(ax - c[0]) * np.sin(a_) + (y - c[1]) * np.cos(a_) + 18 * u * u * np.sign(ang); q = np.exp(-(w_ / 0.00065) ** 2) * sm(-0.001, 0.003, u) * sm(0.016, 0.006, u) * (z > ez - 0.045); ht -= 0.00011 * ag * q; col = col * (1 - 0.10 * ag * q[..., None])
    for x0, y0, x1, y1, bend, dp_, wd in ((0.0175, ey - 0.0505, 0.0305, my + 0.0015, 0.0035, 0.00042, 0.0026), (0.0130, ey - 0.0085, 0.0270, ey - 0.0165, -0.0020, 0.00016, 0.0016), (0.0040, ey + 0.0100, 0.0052, ey + 0.0230, 0.0008, 0.00022, 0.0012), (0.0290, my - 0.004, 0.0275, my - 0.0150, 0.0018, 0.00018, 0.0018)):      # nose to mouth, below the eye, between the brows, below the corner of the mouth
        a0, d = np.array([x0, y0]), np.array([x1 - x0, y1 - y0]); l = np.hypot(*d); u = ((ax - x0) * d[0] + (y - y0) * d[1]) / l ** 2; w_ = ((ax - x0) * d[1] - (y - y0) * d[0]) / l - bend * np.sin(np.pi * np.clip(u, 0, 1)); q = np.exp(-(w_ / wd) ** 2) * sm(-0.05, 0.25, u) * sm(1.15, 0.75, u) * (z > ez - 0.02); ht -= dp_ * k.get('folds', 0.8) * q; col = col * (1 - 0.055 * k.get('folds', 0.8) * q[..., None] * np.array([0.7, 1, 1]))
    nk = H.joint(V, 'joint-neck')[1]
    for dy, a_ in ((0.028, 1.0), (0.003, 0.8)): q = np.exp(-((y - nk - dy - 0.25 * (z - 0.05) + 0.002 * np.sin(x * 60)) / 0.0013) ** 2) * sm(0.07, 0.03, ax) * sm(-0.2, 0.3, n[..., 2]) * sm(my - 0.066, my - 0.080, y + 0.5 * (z - 0.06)); ht -= 0.00022 * a_ * q; col = col * (1 - 0.07 * a_ * q[..., None])
    C.h = (ht * hd).astype('f4'); C.px2 = (np.clip(gaussian_filter(H2.sx, 1.5), 1.0e-4, 1e-3), np.clip(gaussian_filter(H2.sy, 1.5), 1.0e-4, 1e-3)); ao = C.occlude(solids, rays=64, step=2, reach=(0.012, 0.060), mix=(0.40, 0.60)); C.ao = np.where(sk, 0.45 + 0.55 * C.ao, C.ao)
    # gloss: greasy nose and forehead, moist lips and lids, dull stubble
    ro = 0.555 - 0.115 * gs(D((0, ey - 0.030, ez + 0.03), (0.75, 1.9, 1)), 0.026) - 0.060 * gs(D((0, ey + 0.040, ez + 0.02), (2.2, 1, 1)), 0.026) - 0.05 * gs(D((0, my - 0.028, ez + 0.02)), 0.014) + 0.05 * pore + 0.025 * np.clip(net, -2, 2) * 0.6 + 0.06 * th(70, 74); ro = ro * (1 - lips) + (0.43 + 0.12 * stri) * lips; ro = ro + (0.68 - ro) * np.clip(0.75 * jaw * k.get('stubble', 0) + bm, 0, 1); ro = ro + (0.74 - ro) * C.scalp; ro = np.where(sk, 0.30, ro); ro = np.where(mo, 0.35, ro); C.ro = np.clip(ro, 0.1, 0.95).astype('f4')
    # how far light runs through: ears, nostrils, lids, lips
    thin = 0.35 + 0.55 * gs(D((0.083, ey - 0.010, ez - 0.10), (0.5, 1.5, 1.1)), 0.028) + 0.35 * gs(D((0.013, ey - 0.050, ez + 0.02)), 0.009) + 0.20 * lips + 0.15 * lidc; C.thin = np.clip(thin * (1 - 0.8 * C.scalp) * (1 - 0.75 * bm), 0, 1); C.col = np.clip(col, 0.002, 1).astype('f4'); C.goal = goal; C.jaw = jaw; return C
def relief(C, k=1.0):
    gy, gx = np.gradient(C.h); sx, sy = C.px2; a, b = -gx / sx * k, -gy / sy * k; l = np.sqrt(1 + a * a + b * b); return a / l, b / l
def sheet_of(C, k=1.0):
    nx, ny = relief(C, k); return np.dstack([srgb(C.col), C.thin]).astype('f4'), np.dstack([0.5 + 0.5 * nx, 0.5 + 0.5 * ny, np.clip(C.ao, 0, 1), C.ro]).astype('f4')
def head_piece(B, k):
    """geometry of head, lids and mouth on the left square"""
    V = B.V; h, e, m, c = parts(V); eb = [ball(V, s) for s in 'lr']; ln = edge_line(B.P, h, e); k['lidline'] = ln; f = BG['body']; keep = [q for q in e if np.linalg.norm(ln - V[f[q][0]].mean(0), axis=1).min() < 0.0060]
    hu = lambda t: head_uv(t) * ZH; eu = lambda t: np.column_stack([np.where(t[:, 0] > 0.0815, 0.163 - t[:, 0], t[:, 0]) - 0.012, 0.633 - t[:, 1]]) / 0.0865 * 100 + [894, 912]; mu = lambda t: np.column_stack([(t[:, 0] - 0.752) / 0.173 * 56 + 470, t[:, 1] / 0.137 * 30 + 6]); return link([B.piece(h, hu, 1), B.piece(keep, eu, 2), B.piece(m, mu, 3)]), eb
EY = 256; EC = (EY - 6) / 2; ER = 1.20                                # eye texture: pixels, radius on it, angle at its rim
def eye_photo(kind='blue', dull=0.35, warm=0.0):
    """photographed iris and white, pupil in the middle, distance from the middle = angle from the line of sight"""
    im = lin(photo(sorted(glob.glob(f'/opt/src/mhassets/eyes/*/makehuman_eye_diffuse_{kind}.png'))[0])); S = im.shape[0]; Y, X = np.mgrid[0:EY, 0:EY]; X, Y = X + 0.5 - EY / 2, Y + 0.5 - EY / 2; a = np.hypot(X, Y) / EC * ER; t = np.arctan2(Y, X); R = np.interp(a, [0, IRIS, 1.45], [0, 0.1085, 0.285]) * S; e = bil(im, 0.7065 * S + np.cos(t) * R, 0.2945 * S + np.sin(t) * R); g = lum(e)[..., None]; ir = sm(IRIS + 0.03, IRIS - 0.03, a)[..., None]; e = e * (1 - dull * ir) + g * dull * ir; ring = np.exp(-((a - IRIS * 0.97) / 0.045) ** 2)[..., None]; e = e * (1 - 0.35 * ring); wh = 1 - ir; e = e * (1 + 0.25 * wh) * (1 - 0.18 * wh * sm(0.7, 1.2, a)[..., None]); e = e * (1 + ir * 0.55 * sm(0.18, 0.34, a)[..., None]); return np.clip(e, 0, 0.85)
IRIS = 0.425
def eye_mesh(c, r, side, n=24, W0=None, at=(0, 0)):
    """front of the eyeball with a shallow cornea; at = corner of the eye texture on the sheet"""
    A_ = [0, 0.16, 0.30, 0.40, 0.50, 0.66, 0.86, 1.10, 1.35, 1.60]; r = np.asarray(r) * np.ones(3); P, N, U, F = [c + np.array([0, 0, r[2] * 1.012])], [np.array([0, 0, 1.0])], [np.array([EY / 2, EY / 2])], []
    for i, a in enumerate(A_[1:]):
        for j in range(n): t = 2 * np.pi * j / n; d = np.array([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)]); b = 1 + 0.012 * max(0.0, 1 - (a / 0.50) ** 2); P.append(c + d * r * b); N.append(nz(d / r)); q = min(a, ER) / ER * EC; U.append(np.array([EY / 2 + q * np.cos(t), EY / 2 - q * np.sin(t)]))
    for j in range(n): F.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(len(A_) - 2):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; F += [(a, a + n, b + n), (a, b + n, b)]
    m = Mesh(np.array(P), F, F, np.array(U) + np.array(at), np.tile(np.eye(33)[5] if W0 is None else W0, (len(P), 1))); m.tag[:] = 5; m.nor = np.array(N); m.N = lambda: m.nor; return m
