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
    k = dict(HEADS[name]); det = dict(k['det']); det.update(over); det = {a: b for a, b in det.items() if b}; V = face(name, k['sex'], k['age'], k['race'], det, k.get('muscle', 0.5), k.get('weight', 0.5)); V, k['lipc'] = close_mouth(V); return V, k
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
def close_mouth(V, rest=-0.0011, upper=0.55):
    """lips that rest on each other: the front rolls of both lips move together until only a fine line is left. -> places, line between them (x, y)"""
    o = V.copy(); FB = H.tris(BG['body'])[0]; h, e, m, c = parts(V); f = BG['body']; ids = np.array(sorted({i for q in h + m for i in f[q][0]})); hv = np.array(sorted({i for q in h for i in f[q][0]})); mv = {i for q in m for i in f[q][0]}; ring = np.array([i for i in hv if i in mv]); xm = V[ring, 0].max(); g = np.linspace(-xm, xm, 41); rc = V[ring].mean(0)
    for it in range(4):
        N = H.vnormals(o, FB); X = o[hv]; near = (np.abs(X[:, 1] - rc[1]) < 0.0115) & (X[:, 2] > rc[2] - 0.016); U_, L_ = X[near & (N[hv][:, 1] < 0.02)], X[near & (N[hv][:, 1] > 0.02)]; yu, yl = [], []
        for x in g:
            a, b = U_[np.abs(U_[:, 0] - x) < 0.0028], L_[np.abs(L_[:, 0] - x) < 0.0028]; mid = rc[1]; a, b = a[a[:, 1] > mid - 0.004], b[b[:, 1] < mid + 0.004]
            if len(a) and len(b): a, b = a[a[:, 2] > a[:, 2].max() - 0.0035], b[b[:, 2] > b[:, 2].max() - 0.0035]; yu.append(a[:, 1].min()); yl.append(b[:, 1].max())
            else: yu.append(np.nan); yl.append(np.nan)
        yu, yl = np.array(yu), np.array(yl); ok = np.isfinite(yu); yu, yl = np.interp(g, g[ok], yu[ok]), np.interp(g, g[ok], yl[ok]); yu, yl = (yu + yu[::-1]) / 2, (yl + yl[::-1]) / 2; gap = np.clip(gaussian_filter(yu - yl - rest, 1.5 if it == 0 else 0.8, mode='nearest'), 0, 0.006) * sm(xm + 0.001, xm - 0.005, np.abs(g)); y = gaussian_filter(yu * (1 - upper) + yl * upper, 1.5, mode='nearest'); first = float(gap.max()) if it == 0 else first; Y = o[ids]; d = Y[:, 1] - np.interp(Y[:, 0], g, y); w = np.interp(Y[:, 0], g, gap) * sm(0.013, 0.0035, np.abs(d)) * sm(rc[2] - 0.030, rc[2] - 0.016, Y[:, 2]); o[ids, 1] += np.where(d > 0, -upper, 1 - upper) * w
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
def bundles(S, V, X, R, turns, hw, per, wide, val, opa, r, ph, si, dark=0.55, wild=0.0):
    """curls: from every root a bundle of hairs runs round together (arcs with one middle) over its own dark edge"""
    n = len(X); pp, nn, gx, gy = S.at(X, S.p, S.n, S.gx, S.gy); f = nz(flow(V, pp, nn)); b = np.cross(nn, f); d0 = f * np.cos(ph)[:, None] + b * np.sin(ph)[:, None]; c0 = np.cross(nn, d0) * si[:, None]; o = np.concatenate([np.zeros((n, 1)), r.uniform(-1, 1, (n, per))], 1); e = -c0[:, None] * (o * hw)[..., None]; a_, b_, c_ = (gx * gx).sum(1), (gx * gy).sum(1), (gy * gy).sum(1); D = np.maximum(a_ * c_ - b_ * b_, 1e-16)[:, None]; u, v = (e * gx[:, None]).sum(-1), (e * gy[:, None]).sum(-1); q = np.stack([(c_[:, None] * u - b_[:, None] * v) / D, (a_[:, None] * v - b_[:, None] * u) / D], -1); l = np.linalg.norm(q, axis=-1, keepdims=True); q = q * np.minimum(1, 12 / np.maximum(l, 1e-6))
    k = per + 1; X_ = (X[:, None] + q).reshape(-1, 2); rad = np.maximum(R[:, None] + o * hw, R[:, None] * 0.25).ravel(); tu = np.repeat(turns, k); ph_, si_ = np.repeat(ph, k), np.repeat(si, k); jt = r.normal(0, 1, (n * k, 3)) * wild; w_ = np.where(np.arange(n * k) % k == 0, hw * 2.7, wide * r.uniform(0.7, 1.25, n * k)); va = np.where(np.arange(n * k) % k == 0, 0.10, (val[:, None] * (1.18 - 0.80 * np.abs(o) ** 1.7)).ravel() * r.normal(1, 0.13, n * k)); op = np.where(np.arange(n * k) % k == 0, dark, opa)
    def st(P_, N_, t_): f_ = nz(flow(V, P_, N_)); s_ = np.cross(N_, f_); a = ph_ + si_ * 6.2832 * tu * t_; return f_ * np.cos(a)[:, None] + s_ * np.sin(a)[:, None] + jt
    return S.draw(X_, 6.2832 * tu * rad * np.where(np.arange(n * k) % k == 0, 1.0, r.uniform(0.80, 1.08, n * k)), st, 9, w_, op, np.clip(va, 0.05, 2.2), tip=0.55)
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
# ------------------------------------------------------------------ the haircut as fields over the head (heights over the eyes, depth from the eyes)
CUT = None          # the haircut of grooms.py that is worn (None: the short crop written down here)
def cut_zones(V, p):
    """-> top (long hair), back of the head, place relative to the middle between the eyes"""
    if CUT is not None: return CUT.zones(p)
    el = H.joint(V, 'joint-l-eye'); q = np.asarray(p, float) - [0, el[1], el[2]]; ax = np.abs(q[..., 0]); top = np.maximum(sm(0.050, 0.090, q[..., 1]), sm(-0.045, -0.010, q[..., 2]) * sm(0.068, 0.052, ax) * sm(0.030, 0.050, q[..., 1])); return top, sm(-0.100, -0.150, q[..., 2]), q
def flow(V, p, n):
    """which way the hair lies (unit vector along the skin)"""
    if CUT is not None: return CUT.flow(p, n)
    top, bk, q = cut_zones(V, p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; v = lambda a, b, c: np.stack(np.broadcast_arrays(a, b, c), -1).astype(float); burn = sm(-0.070, -0.058, z) * sm(0.030, 0.005, y); c_ = 0.7 * np.exp(-((x + 0.010) ** 2 + (z + 0.128) ** 2) / 0.030 ** 2) * top
    d = v(0.24 + 1.6 * x, 1.10 * sm(-0.040, 0.004, z), -1.0) * top[..., None] + (v(0 * x, -0.80, -0.62) * (1 - burn)[..., None] + v(0 * x, -1.0, -0.12) * burn[..., None]) * ((1 - top) * (1 - bk))[..., None] + v(-3.2 * x, -1.0, 0 * x) * ((1 - top) * bk)[..., None]; d = np.stack([d[..., 0] * np.cos(c_) + d[..., 2] * np.sin(c_), d[..., 1], -d[..., 0] * np.sin(c_) + d[..., 2] * np.cos(c_)], -1); d = d - n * (d * n).sum(-1, keepdims=True); return d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)
def volume(V, k, p, n, h):
    """how far the mass of the hair stands off the skin at a place h behind the hairline"""
    if CUT is not None: return CUT.volume(p, n, h)
    top, bk, q = cut_zones(V, p); c = k.get('vol', dict(side=0.0040, back=0.0050, top=0.0105, front=0.0035)); a = np.clip(h / 0.017, 0, 1); steep = 1 - (1 - a) ** 1.9; flat = sm(0.0, 0.016, h); long_ = c['top'] + c['front'] * sm(-0.055, 0.005, q[..., 2]); short_ = c['side'] * (1 - bk) + c['back'] * bk; f = flow(V, p, n); sd = np.cross(f, n); P_ = np.asarray(p, float); u = P_ * 0.35 + sd * (P_ * sd).sum(-1, keepdims=True) * 0.65; lump = noise(u.astype('f4'), 95, 71, 2) - 0.5
    return (long_ * top * steep + short_ * (1 - top) * flat) * (1 + 0.42 * lump * top)
def crown(V, k, M):
    """lifts the scalp of a head mesh to the outside of the hair: the painted strands lie on a body of hair, single locks only break its outline. -> new places, new normals, height, distance behind the hairline"""
    P, N = M.P, M.N(); h = hairline(V, P, N, k); de = cKDTree(ears(V)).query(P)[0]; skin_ = np.zeros(len(P), bool); skin_[M.F[M.tag == 1].ravel()] = True; u = np.where(skin_, volume(V, k, P, N, h), 0.0) * sm(0.0015, 0.0085, de)
    Q = P + N * u[:, None]; fn = np.cross(Q[M.F[:, 1]] - Q[M.F[:, 0]], Q[M.F[:, 2]] - Q[M.F[:, 0]]); nn = np.zeros_like(P)
    for i in range(3): np.add.at(nn, M.F[:, i], fn)
    nn = nz(nn); nn *= np.sign((nn * N).sum(1, keepdims=True) + 1e-9); w = (sm(-0.004, 0.003, h) * (u > 0))[:, None]; return Q, nz(N * (1 - w) + nn * w), u, h
def paint_head(V, k, M, solids, Z_=ZH):
    """-> canvas with colour, normals, light and gloss of face, neck and scalp"""
    sex, age, name = k['sex'], k['age'], k['name']; r = np.random.default_rng(zlib.crc32(name.encode())); C = Canvas(M, Z_, {1: 0.00025, 2: 0.0002, 3: 0.0003}); p, n = C.p.astype('f4'), C.n; cov = C.cov; hd, sk, mo = C.on(1), C.on(2), C.on(3); ey, ez, my, x, y, z, ax, D = around(p, n, V, k); uvb, _ = texel(M, Z_, M.bt[M.T]); u_, v_ = uvb[..., 0], 1 - uvb[..., 1]
    ph = 0
    for f, w in k['photo']: im = skin_photo(f); ph = ph + w * bil(im, u_ * im.shape[1], v_ * im.shape[0])
    H2 = Hair2D(p, n, cov); px = (H2.sx + H2.sy) / 2; front = sm(-0.2, 0.35, n[..., 2]); hl = hairline(V, p, n, k)
    # light that was photographed along goes out, blotches and spots stay
    L = lum(ph); face_ = hd & (hl < -0.004) & (z > 0.02) & (y > ey - 0.10); L0 = np.median(L[face_]); lo = gaussian_filter(np.where(hd, L, 0), 34) / (gaussian_filter(hd.astype('f4'), 34) + 1e-3); ph = ph * ((lo / L0) ** -0.62)[..., None]
    # large red or yellow fields of the photograph even out as well (a jaw half red, half olive looks bruised); small blotches stay
    L = lum(ph) + 1e-4; cq = ph / L[..., None]; wq = gaussian_filter(hd.astype('f4'), 20) + 1e-3; low_ = np.dstack([gaussian_filter(np.where(hd, cq[..., i], 0), 20) / wq for i in range(3)]); c0_ = np.median(cq[face_], 0); cq = cq * (c0_ / np.maximum(low_, 1e-3)) ** 0.72; ph = cq * (L / np.maximum(lum(cq), 1e-3))[..., None]
    # eyes painted into the photograph -> skin of the surroundings
    eb = [ball(V, s) for s in 'lr']; lid = np.minimum(*[np.hypot((x - c[0]) / 0.0185, (y - c[1] + 0.0006) / 0.0088) + 6 * (z < c[2] - 0.004) for c, _ in eb]); bad = hd & (lid < 1.0); good = (hd & ~bad).astype('f4'); q = gaussian_filter(good, 11) + 1e-4; fill = np.dstack([gaussian_filter(ph[..., i] * good, 11) / q for i in range(3)]); w = sm(1.25, 0.90, lid)[..., None] * hd[..., None]; ph = ph * (1 - w) + fill * w
    # the photographed person's own hair and stubble at temples and forehead -> clean skin of this face
    # and the pale rim of the photograph under the jaw, where the neck begins
    f_ = M.F[M.tag == 1]; e_ = np.sort(np.vstack([f_[:, [0, 1]], f_[:, [1, 2]], f_[:, [2, 0]]]), 1); e_, cnt = np.unique(e_, axis=0, return_counts=True); rim_ = M.P[np.unique(e_[cnt == 1])]; rim_ = rim_[rim_[:, 1] < ey - 0.045]; ds = np.full((Z_, Z_), 1.0, 'f4'); ds[hd] = cKDTree(rim_).query(p[hd], workers=4)[0] if len(rim_) else 1.0
    good = (hd & (hl < -0.026) & (lid > 1.25) & (ds > 0.024)).astype('f4'); q = gaussian_filter(good, 40) + 1e-5; fill = np.dstack([gaussian_filter(ph[..., i] * good, 40) / q for i in range(3)]); L = lum(ph); fine_ = np.clip(L / (gaussian_filter(L, 2.5) + 1e-4), 0.82, 1.18)[..., None]; w = (np.maximum(sm(-0.026, -0.008, hl) * sm(ez - 0.090, ez - 0.075, z), sm(0.024, 0.010, ds)) * hd * sm(1e-4, 2e-3, q))[..., None]; ph = ph * (1 - w) + fill * fine_ * w
    goal = lin(np.array([int(k['skin'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); col = tone(ph, face_, goal); col = col * (1 - 0.18) + 0.18 * col.mean(-1, keepdims=True) * (goal / goal.mean()); th = lambda f, s, o=3: noise(p, f, s, o) - 0.5
    # blood and pigment under the skin
    lips = np.clip(mask('mpfb_lips')(uvb), 0, 1); lips = gaussian_filter(lips.astype('f4'), 1.0) * sm(0.034, 0.029, ax) * (y > my - 0.022) * (y < my + 0.020); red = 0.34 * gs(D((0.043, ey - 0.033, ez + 0.008), (1.0, 1.0, 1)), 0.019) + 0.55 * gs(D((0, ey - 0.043, ez + 0.040)), 0.016) + 0.35 * gs(D((0.013, ey - 0.050, ez + 0.02)), 0.009) + 0.22 * gs(D((0, my - 0.028, ez + 0.02)), 0.016) + 0.45 * gs(D((0.081, ey - 0.012, ez - 0.10), (0.6, 1.4, 1)), 0.022) + 0.22 * gs(D((0.018, ey + 0.004, ez)), 0.010); mk = k.get('makeup', 0.0); red = np.clip(red + (0.55 * th(55, 21) * front + 0.35 * th(150, 22)) * (1 - 0.6 * mk), -0.3, 1.1) * k.get('red', 1.0) * (1 - 0.35 * mk); col = col * np.exp(red[..., None] * np.array([0.05, -0.17, -0.15])); pig = (th(26, 23) * 0.10 + th(420, 24, 2) * 0.10) * (1 - 0.5 * mk) + th(1100, 25, 1) * 0.07; col = col * np.exp(pig[..., None] * np.array([0.8, 1.0, 1.15])); soc = gs(D((0.031, ey - 0.012, ez + 0.0), (1.55, 0.75, 1)), 0.0125); col = col * (1 - soc[..., None] * np.array([0.13, 0.15, 0.09]) * k.get('tired', 1.0)); lidc = gs(D((0.030, ey + 0.008, ez + 0.006), (1.6, 0.7, 1)), 0.010); col = col * (1 - lidc[..., None] * np.array([0.05, 0.12, 0.10]))
    if mk:          # shadow on the lids, colour on the cheekbones
        sh_ = gs(D((0.0315, ey + 0.0088, ez + 0.006), (1.85, 0.72, 1)), 0.0098) * hd; col = col * (1 - (0.75 * mk * sh_)[..., None] * (1 - np.array(k.get('shadow', (0.66, 0.50, 0.47))))); bl_ = gs(D((0.049, ey - 0.034, ez - 0.010), (1.35, 0.75, 1.4)), 0.0165) * hd; col = col * np.exp((bl_ * mk)[..., None] * np.array([0.05, -0.24, -0.17]))
    for i in range(k.get('moles', 9)): j = r.choice(np.flatnonzero(face_)); c = p.reshape(-1, 3)[j]; s_ = r.uniform(0.0004, 0.0010); d = np.linalg.norm(p - c, axis=-1); col = col * (1 - (r.uniform(0.25, 0.6) * np.exp(-(d / s_) ** 2))[..., None] * np.array([0.8, 1.0, 1.05]))
    d1, r1 = worley((Z_, Z_), 11, 31); fr = k.get('freckles', 0.12) * gs(D((0.026, ey - 0.030, ez + 0.02), (1.5, 0.8, 1)), 0.026) + 0.05; col = col * (1 - ((r1 < 0.35) * np.exp(-(d1 / (1.1 + 1.2 * r1)) ** 2) * fr)[..., None] * np.array([0.7, 1.0, 1.1]))
    # lips
    lc = np.array(k.get('lips', (0.88, 0.62, 0.58))) * goal; q = (lips * 0.58)[..., None]; col = col * (1 - q) + (lc * (lum(col) / lum(goal))[..., None] ** 0.8) * q; lx = th(1, 40, 1) * 0; stri = noise(np.stack([x * 3.2, y * 0.5, z * 0.4], -1), 300, 41, 2) - 0.5; col = col * (1 + 0.30 * (lips * stri)[..., None]); yc = np.interp(x, k['lipc'][:, 0], k['lipc'][:, 1]); seam_ = np.exp(-((y - yc) / 0.0010) ** 2) * sm(0.029, 0.024, ax) * (z > ez - 0.02); col = col * (1 - 0.45 * seam_[..., None]); corner = gs(np.hypot(ax - k['lipc'][-1, 0] - 0.0005, y - k['lipc'][-1, 1]), 0.0036) * (z > ez - 0.02); col = col * (1 - 0.25 * corner[..., None])
    # rims of the lids: moist, pink; roots of the lashes dark
    ln = k['lidline']; tr = cKDTree(ln); dm = np.full((Z_, Z_), 0.05, 'f4'); near = hd | sk; near &= (np.minimum(*[np.linalg.norm(p - c, axis=-1) for c, _ in eb]) < 0.035); dm[near] = tr.query(p[near])[0]; ex = np.minimum(*[np.where(np.sign(x) == np.sign(c[0]), np.abs(x - c[0]), 1) for c, _ in eb]); up_ = sm(-0.0010, 0.0010, y - ey + 0.0014); lash = np.clip(np.exp(-(dm / (0.00095 + 0.00050 * mk * up_)) ** 2) * hd * (0.95 * up_ + (0.38 + 0.25 * mk) * (1 - up_)), 0, 0.92); col = col * (1 - lash[..., None] * np.array([0.95, 1.0, 1.0])); wet = np.where(sk, np.exp(-(dm / 0.0016) ** 2), 0); rim = lin(np.array([0.80, 0.55, 0.49])) * (0.75 + 0.5 * lum(goal)); col = np.where(sk[..., None], rim * (0.72 + 0.28 * wet)[..., None], col); col = np.where(mo[..., None], np.array([0.16, 0.035, 0.030]) * (0.4 + 0.6 * sm(0.02, 0.05, z))[..., None], col); edge_ = hd & (np.abs(y - yc) < 0.0016) & (ax < 0.029) & (z > ez - 0.02); dl_ = np.full((Z_, Z_), 1.0, 'f4'); dl_[mo] = cKDTree(p[edge_][::3]).query(p[mo], workers=4)[0]; q = np.exp(-(dl_ / 0.0060) ** 2)[..., None] * mo[..., None]; col = col * (1 - q) + lc * 0.50 * q          # the inner side of the lips is as pink as the outer one
    # ---- hairs
    ht = np.zeros((Z_, Z_), 'f4'); ink = lin(np.array([int(k['hair'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); ok = hd & (lips < 0.25); lk_ = float(sm(0.05, 0.22, lum(ink))); bink = ink * (1 - lk_ * np.array([0.64, 0.68, 0.74]))          # brows of fair and grey people are darker than their hair
    t = np.clip((ax - 0.0105) / 0.0435, -0.3, 1.4); bw = k.get('brow', 1.0); arch = ey + k.get('browh', 0.0) + (0.0172 + 0.0030 * sm(0.0, 0.62, t) - 0.0100 * np.clip(t - 0.66, 0, 1) if sex > 0.5 else 0.0175 + 0.0068 * sm(0.0, 0.62, t) - 0.0125 * np.clip(t - 0.66, 0, 1)); tk = (0.0043 if sex > 0.5 else 0.0031) * bw * (0.95 + 0.25 * sm(0.0, 0.3, t) - 0.72 * np.clip(t - 0.1, 0, 1.1)); band = np.exp(-np.abs((y - arch) / (tk * 0.80)) ** 2.6) * sm(-0.10, 0.16, t) * sm(1.16, 0.84, t) * (z > ez - 0.03) * ok; B = Hair2D(p, n, cov); nb = int((820 if sex > 0.5 else 520) * min(bw, 1.5)); X = B.roots(band * (1 - 0.30 * np.clip(t, 0, 1)), nb, r); pp, tt, off = B.at(X, p, t, y - arch); sx = np.sign(pp[:, 0]); jt = r.normal(0, 0.16, (nb, 3)); st = lambda P_, N_, s_: np.stack([sx * (0.30 + 1.0 * sm(0.02, 0.40, tt) + 0.25 * s_), 1.0 - 1.30 * sm(0.02, 0.62, tt) - np.clip(off / 0.0035, -1, 1) * 0.42 - 0.35 * s_, 0 * tt], 1) + jt; B.draw(X, r.uniform(0.0050, 0.0092, nb) * (1 - 0.30 * np.clip(tt, 0, 1)), st, 5, 0.00016, r.uniform(0.60, 0.98, nb), r.uniform(0.6, 1.5, nb)); bm = np.clip(B.out * (1 - 0.18 * lk_) + 0.42 * (1 - 0.45 * lk_) * gaussian_filter(band.astype('f4'), 1.5), 0, 0.96); col = col * (1 - bm[..., None]) + (bink * 1.15 * B.col[..., None]) * bm[..., None]; ht += 0.00016 * gaussian_filter(B.out, 0.6)
    jaw = np.zeros((Z_, Z_), 'f4')
    if sex > 0.5 and k.get('stubble', 0) > 0:
        s_ = k['stubble']; chk = sm(0.0, 0.026, (ey - 0.050) - y + 0.60 * np.clip(ax - 0.044, 0, 1) - 0.20 * np.clip(0.044 - ax, 0, 1) * sm(my, my + 0.02, y)); low = sm(my - 0.078, my - 0.054, y + 0.30 * np.clip(ez - 0.03 - z, 0, 1)); side = sm(ez - 0.092, ez - 0.066, z); mous = sm(0.036, 0.027, ax) * sm(my + 0.021, my + 0.0145, y) * sm(my + 0.001, my + 0.004, y); chin = gs(D((0, my - 0.027, ez + 0.02), (1.1, 1, 1)), 0.020); bare = 0.70 * gs(D((0.037, my + 0.010, ez)), 0.014) + 0.45 * gs(D((0.020, my - 0.014, ez)), 0.006); chk = np.maximum(chk, 0.80 * sm(ez - 0.070, ez - 0.062, z) * sm(ez - 0.034, ez - 0.043, z) * sm(ey - 0.012, ey - 0.024, y)); jaw = np.clip((chk * (1 - bare) + mous * 0.95 + 0.30 * chin) * low * side, 0, 1) * ok * (1 - lips) * (0.78 + 0.7 * (th(60, 51) + 0.12)).clip(0.3, 1.2); jaw = np.clip(jaw, 0, 1); col = col * (1 - (jaw * s_ * 0.27)[..., None] * np.array([1.0, 0.80, 0.62])); S = Hair2D(p, n, cov); ns = int(21000 * s_); X = S.roots(jaw ** 1.25, ns, r); pp, m_ = S.at(X, p, mous); jt = r.normal(0, 0.30, (ns, 3)); st = lambda P_, N_, t_: np.stack([P_[:, 0] * (6 + 14 * m_), -1.0 + 0.6 * sm(my - 0.045, my - 0.085, P_[:, 1]), 0.15 + 0 * m_], 1) + jt + N_ * 0.0; S.draw(X, r.uniform(0.0010, 0.0027, ns) * (0.8 + 0.4 * s_), st, 2, 0.000135, r.uniform(0.45, 1.0, ns), r.uniform(0.55, 1.8, ns)); q = np.clip(S.out, 0, 0.92)[..., None]; col = col * (1 - q) + (ink * 1.25 * S.col[..., None] + goal * 0.02) * q; ht += 0.00010 * gaussian_filter(S.out, 0.5) + 0.00004 * jaw
    # scalp: shade of the roots and single hairs across the border
    if k.get('scalp', 0.9) > 0.05 and k.get('under', 0.0) > 0:          # a body of hair, drawn hair by hair, thinning out towards the skin
        wb = 0.0026 * th(110, 61, 2) * 2 + 0.0014 * th(420, 62, 2); hh = hl + wb; near_ = hd & (ax > 0.05) & (np.abs(y - ey) < 0.07); de = np.full((Z_, Z_), 1.0, 'f4'); de[near_] = cKDTree(ears(V)).query(p[near_], workers=4)[0]; hh = np.minimum(hh, (de - 0.0026) * 1.2); top, bk, _ = cut_zones(V, p); burn_ = sm(ez - 0.074, ez - 0.064, z) * sm(ey + 0.012, ey - 0.016, y); G_ = CUT.P if CUT is not None else dict(n=1.0, len=(0.0030, 0.0075), more=1.1, wild=(0.13, 0.16, 0.20), lock=(0.30, 0.45), wide=0.0065, wideb=0.0050, burn=0.0060, ring=0.0, turns=(0.8, 1.4), fine=1.0); cv_ = CUT.cover(p) if CUT is not None else 1.0; wide_ = G_['wide'] + G_['wideb'] * bk * (1 - top) + G_['burn'] * burn_; den = sm(-0.15, 1.0, hh / wide_) * hd * cv_; bs_ = G_.get('base', (0.78, 0.14)); ba = ((bs_[0] + bs_[1] * top) * sm(0.40, 1.45, hh / wide_) * hd * np.clip(1.3 * cv_ - 0.3, 0.0, 1))[..., None]; dk_ = 1 - float(sm(0.012, 0.045, lum(ink))); col = col * (1 - ba) + (np.maximum(ink, [0.0110, 0.0098, 0.0090]) * (0.40 + 0.12 * dk_) + goal * (0.026 - 0.021 * dk_)) * ba; C.scalp = ba[..., 0].copy(); hr = np.zeros((Z_, Z_), 'f4'); warp = lambda P_, f, sd: np.stack([noise(P_.astype('f4'), f, sd + i, 2) for i in range(3)], 1) * 2 - 1
        if G_['ring']:
            S = Hair2D(p, n, cov); wt = den ** 1.2 * (0.55 + 0.45 * sm(0.055, 0.020, hh))
            for ng, va in G_['tiers']: X = S.roots(wt, ng, r); pp, h_, tp = S.at(X, p, hh, top); o_ = np.argsort(r.random(ng)); ph_ = 9.0 * noise(pp.astype('f4'), 60, 97, 1) + r.uniform(-1.2, 1.2, ng); si_ = np.where(noise(pp.astype('f4'), 90, 98, 1) + r.normal(0, 0.12, ng) > 0.5, 1.0, -1.0); bundles(S, V, X, G_['ring'] * r.uniform(0.72, 1.30, ng) * (0.55 + 0.45 * np.clip(h_ / 0.010, 0, 1)), r.uniform(*G_['turns'], ng), G_['hw'], G_['per'], G_['fine'], r.uniform(*va, ng) * (1 + 0.5 * (noise(pp.astype('f4'), 45, 95, 2) - 0.5)), 0.92, r, ph_, si_, dark=G_.get('dark', 0.55) , wild=0.10)
            q = np.clip(S.out, 0, 0.98)[..., None]; col = col * (1 - q) + (ink * S.col[..., None] + goal * 0.006) * q; hr = S.out * (0.10 + 0.85 * np.clip(S.col, 0, 1.5)); C.scalp = np.maximum(C.scalp, 0.8 * gaussian_filter(q[..., 0], 0.8))
        for ns, wd_, op, va, sd in () if G_['ring'] else ((17000, 0.00036, (0.55, 0.95), (0.26, 0.55), G_['wild'][0]), (19000, 0.00026, (0.55, 0.95), (0.55, 1.20), G_['wild'][1]), (9000, 0.00018, (0.45, 0.85), (1.15, 2.15), G_['wild'][2])):
            ns = int(ns * G_['n'] / (1 + 2.0 * max(G_['len'][1] / 0.0075 - 1, 0) * 0.35)); wd_ = wd_ * G_['fine']; S = Hair2D(p, n, cov); X = S.roots(den ** 1.2 * (0.45 + 0.55 * sm(0.055, 0.020, hh)), ns, r); pp, h_, tp = S.at(X, p, hh, top); jt = r.normal(0, sd, (ns, 3)); lock = warp(pp, 85, 90) * (G_['lock'][0] + G_['lock'][1] * tp[:, None]); st = lambda P_, N_, t_: flow(V, P_, N_) + jt + lock * (0.4 + 0.6 * t_); shade = 1 + 0.55 * (noise(pp.astype('f4'), 130, 95, 2) - 0.5) * tp
            S.draw(X, r.uniform(*G_['len'], ns) * (0.55 + 0.45 * np.clip(h_ / 0.010, 0, 1)) * (1 + G_['more'] * tp), st, 5 if G_['len'][1] < 0.01 else 11, wd_, r.uniform(*op, ns) * np.clip(0.45 + h_ / 0.010, 0.25, 1), r.uniform(*va, ns) * shade); q = np.clip(S.out, 0, 0.97)[..., None]; col = col * (1 - q) + (ink * S.col[..., None] + goal * 0.010) * q; hr = hr * (1 - 0.5 * q[..., 0]) + S.out * (0.4 + 0.6 * np.clip(S.col, 0, 1.4)); C.scalp = np.maximum(C.scalp, 0.8 * gaussian_filter(q[..., 0], 0.8))
        cu_ = 1.0 if G_['ring'] else 0.0; C.lit = np.clip(0.60 - 0.22 * cu_ + (0.40 + 0.25 * cu_) * gaussian_filter(np.clip(hr, 0, 1.5), 0.9) / 0.9, 0.45 - 0.13 * cu_, 1.0); ht += (0.00012 + 0.00010 * top) * (1 + 1.6 * cu_) * gaussian_filter(hr, 0.6)
    elif k.get('scalp', 0.9) > 0.05:
        wb = 0.0040 * th(110, 61, 2) * 2; sc = sm(-0.0010, k.get('edge', 0.0070), hl + wb - 0.0015) * hd; S = Hair2D(p, n, cov); ns = 15000; X = S.roots(np.exp(-((hl + wb - 0.0060) / 0.0085) ** 2) * hd + 0.10 * sc, ns, r); pp, h_ = S.at(X, p, hl); f_ = sm(ez - 0.050, ez - 0.004, pp[:, 2]); lo_ = sm(ey + 0.014, ey - 0.012, pp[:, 1]); jt = r.normal(0, 0.22, (ns, 3)); st = lambda P_, N_, t_: np.stack([P_[:, 0] * 5, f_ * (1 - lo_) - 1.25 * lo_ - 0.30 * (1 - f_), -0.60 - 0.3 * (1 - f_)], 1) + jt; S.draw(X, r.uniform(0.0028, 0.0100, ns), st, 4, 0.00010, r.uniform(0.35, 0.90, ns) * np.clip(0.55 + h_ / 0.008, 0.25, 1), r.uniform(0.6, 1.5, ns)); ud = k.get('under', 0.0); q = np.clip((0.80 + 0.19 * ud) * sc + S.out * (1 - 0.5 * sc), 0, 0.95 + 0.04 * ud)[..., None] * (k.get('scalp', 0.9) * (1 - ud) + ud); col = col * (1 - q) + (ink * (0.70 - 0.22 * ud + 0.45 * S.col)[..., None] + goal * 0.035 * (1 - 0.6 * ud)) * q; C.scalp = q[..., 0]; ht += 0.00007 * gaussian_filter(S.out, 0.5)
    else: C.scalp = np.zeros((Z_, Z_), 'f4')
    for sc_ in k.get('scar', ()): a0, a1 = np.array(sc_[0]) + [0, ey, ez], np.array(sc_[1]) + [0, ey, ez]; d = a1 - a0; tt = np.clip(((p[..., :2] - a0[:2]) @ d[:2]) / (d[:2] @ d[:2]), 0, 1); dd = np.linalg.norm(p[..., :2] - (a0[:2] + tt[..., None] * d[:2]), axis=-1) + 9 * (z < ez - 0.02); q = np.exp(-(dd / 0.0011) ** 2); col = col * (1 - 0.65 * q[..., None]) + 0.65 * q[..., None] * goal * np.array([1.30, 1.18, 1.16]); ht -= 0.00012 * np.exp(-(dd / 0.0008) ** 2) - 0.00006 * np.exp(-((dd - 0.0016) / 0.0007) ** 2)
    # ---- relief: pores, fine net, lines of expression
    dp, rp = worley((Z_, Z_), 5, 71); big = np.clip(0.85 * gs(D((0, ey - 0.040, ez + 0.03), (1.0, 1.3, 1)), 0.022) + 0.75 * gs(D((0.028, ey - 0.042, ez + 0.01), (1.1, 1, 1)), 0.020) + 0.30 * sm(ey + 0.030, ey + 0.045, y) * front + 0.35 * gs(D((0, my - 0.028, ez + 0.02)), 0.018) + 0.18, 0, 1) * (1 - lips) * (1.0 if sex > 0.5 else 0.55) * (1 - 0.35 * mk); pore = np.exp(-(dp / (0.85 + 0.55 * rp)) ** 2) * big * (rp > 0.25); ht -= 0.000075 * pore; col = col * (1 - 0.16 * pore[..., None] * np.array([0.8, 1.0, 1.0])); net = grain((Z_, Z_), 72, (0.8, 1.0), (1.7, 0.9)); ht += 0.0000105 * net * (1 - lips) * hd; bl = grain((Z_, Z_), 73, (5.0, 1.0)); ht += 0.000022 * bl * hd; ht += 0.000090 * lips * stri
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
    C.h = (ht * hd).astype('f4'); C.px2 = (np.clip(gaussian_filter(H2.sx, 1.5), 1.0e-4, 1e-3), np.clip(gaussian_filter(H2.sy, 1.5), 1.0e-4, 1e-3)); C.occlude(solids[:3], rays=64, step=2, reach=(0.012, 0.060), mix=(0.40, 0.60)); bare_ = np.asarray(C.ao).copy()
    if getattr(C, 'lit', None) is not None: w_ = sm(0.0, 0.006, hl) * np.clip(gaussian_filter(C.scalp, 1.0) * 1.15, 0, 1) ** 2; q_ = sm(-0.030, -0.004, hl) * (ax < 0.066); bare_ = bare_ * (1 - q_) + np.maximum(bare_, 0.90) * q_; C.ao = bare_ * (1 - w_) + C.lit * w_          # under the hair itself the skin is not seen
    e_ = cKDTree(ears(V)); nr = hd & (ax > 0.058) & (np.abs(y - ey) < 0.06); in_ear = np.zeros((Z_, Z_), 'f4'); in_ear[nr] = sm(0.014, 0.006, e_.query(p[nr])[0]); C.ao = np.where(sk, 0.45 + 0.55 * C.ao, C.ao); C.ao = C.ao * (1 - 0.45 * in_ear) + 0.45 * in_ear
    b_ = np.clip(gaussian_filter((C.scalp > 0.15).astype('f4'), 7.0) * 5.0, 0, 1); C.ao = np.maximum(C.ao, 0.64 * b_ * hd)          # no black outline where the hair begins, nor under thin hair: on grey and fair hair it looks drawn
    # gloss: greasy nose and forehead, moist lips and lids, dull stubble
    ro = 0.555 - 0.115 * gs(D((0, ey - 0.030, ez + 0.03), (0.75, 1.9, 1)), 0.026) - 0.060 * gs(D((0, ey + 0.040, ez + 0.02), (2.2, 1, 1)), 0.026) - 0.05 * gs(D((0, my - 0.028, ez + 0.02)), 0.014) + 0.05 * pore + 0.025 * np.clip(net, -2, 2) * 0.6 + 0.06 * th(70, 74); ro = ro * (1 - lips) + (0.43 + 0.12 * stri) * lips; ro = ro + (0.68 - ro) * np.clip(0.75 * jaw * k.get('stubble', 0) + bm, 0, 1); ro = ro + (0.74 - ro) * C.scalp; ro = np.where(sk, 0.30, ro); ro = np.where(mo, 0.35, ro); C.ro = np.clip(ro, 0.1, 0.95).astype('f4')
    # how far light runs through: ears, nostrils, lids, lips
    thin = 0.35 + 0.55 * gs(D((0.083, ey - 0.010, ez - 0.10), (0.5, 1.5, 1.1)), 0.028) + 0.35 * gs(D((0.013, ey - 0.050, ez + 0.02)), 0.009) + 0.20 * lips + 0.15 * lidc; C.thin = np.clip(thin * (1 - np.clip(C.scalp * 1.08, 0, 1)) * (1 - 0.40 * bm), 0, 1); C.col = np.clip(col, 0.002, 1).astype('f4'); C.goal = goal; C.jaw = jaw; return C
def relief(C, k=1.0):
    gy, gx = np.gradient(C.h); sx, sy = C.px2; a, b = -gx / sx * k, -gy / sy * k; l = np.sqrt(1 + a * a + b * b); return a / l, b / l
def sheet_of(C, k=1.0):
    nx, ny = relief(C, k); return np.dstack([srgb(C.col), C.thin]).astype('f4'), np.dstack([0.5 + 0.5 * nx, 0.5 + 0.5 * ny, np.clip(C.ao, 0, 1), C.ro]).astype('f4')
def head_piece(B, k):
    """geometry of head, lids and mouth on the left square"""
    V = B.V; h, e, m, c = parts(V); eb = [ball(V, s) for s in 'lr']; ln = edge_line(B.P, h, e); k['lidline'] = ln; f = BG['body']; keep = [q for q in e if np.linalg.norm(ln - V[f[q][0]].mean(0), axis=1).min() < 0.0060]
    hu = lambda t: head_uv(t) * ZH; eu = lambda t: np.column_stack([np.where(t[:, 0] > 0.0815, 0.163 - t[:, 0], t[:, 0]) - 0.012, 0.633 - t[:, 1]]) / 0.0865 * 98 + [921, 917]; mu = lambda t: np.column_stack([(t[:, 0] - 0.752) / 0.173 * 56 + 470, t[:, 1] / 0.137 * 30 + 6]); return link([B.piece(h, hu, 1), B.piece(keep, eu, 2), B.piece(m, mu, 3)]), eb
EY = 256; EC = (EY - 6) / 2; ER = 1.20                                # eye texture: pixels, radius on it, angle at its rim
class Lids:
    """the eyelids as shells that turn about the middle of the eyeball: found by looking at the face from the front, moved by angles"""
    X_ = np.arange(-0.0135, 0.0171, 0.0006)
    def __init__(s, M, eb): s.eb = eb; s.look(M)
    def look(s, M):
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        sc = rs.EmbreeScene(); E = [eye_mesh(c, r, 1, 48) for c, r in s.eb]; T = np.vstack([M.P[M.F]] + [e.P[e.F] for e in E]).astype('f4'); TriangleMesh(sc, T); nf = len(M.F); s.up, s.lo, s.zu, s.zl, s.xs = [], [], [], [], []
        for c, r in s.eb:
            sg = np.sign(c[0]); ys = np.arange(-0.0110, 0.0110, 0.0001); xx, yy = np.meshgrid(s.X_, ys, indexing='ij'); O = np.column_stack([c[0] + sg * xx.ravel(), c[1] + yy.ravel(), np.full(xx.size, c[2] + 0.05)]).astype('f4'); D = np.tile(np.array([[0, 0, -1.0]], 'f4'), (len(O), 1)); h = sc.run(O, D, output=1); tri = h['primID'].reshape(xx.shape); z = O[0, 2] - h['tfar'].reshape(xx.shape); see = tri >= nf; X, a, b, za, zb = [], [], [], [], []
            for i, x in enumerate(s.X_):
                k = np.flatnonzero(see[i])
                if len(k) < 4: continue
                g = np.split(k, np.flatnonzero(np.diff(k) > 3) + 1); g = max(g, key=len); lo, hi = max(g[0] - 1, 0), min(g[-1] + 1, len(ys) - 1); X.append(x); a.append(ys[hi]); b.append(ys[lo]); za.append(z[i, min(hi + 2, len(ys) - 1)] - c[2]); zb.append(z[i, max(lo - 2, 0)] - c[2])
            f = lambda q: gaussian_filter(np.array(q), 1.6, mode='nearest'); X = np.array(X); a, b, za, zb = f(a), f(b), f(za), f(zb); m = (a[0] + b[0]) / 2, (a[-1] + b[-1]) / 2; X = np.r_[X[0] - 0.0016, X, X[-1] + 0.0016]; s.xs.append(X); s.up.append(np.r_[m[0], a, m[1]]); s.lo.append(np.r_[m[0], b, m[1]]); s.zu.append(np.r_[za[0] - 0.0004, za, za[-1] - 0.0008]); s.zl.append(np.r_[zb[0] - 0.0004, zb, zb[-1] - 0.0008])
        return s
    def side(s, P): return (np.asarray(P)[:, 0] < 0).astype(int) if s.eb[0][0][0] > 0 else (np.asarray(P)[:, 0] > 0).astype(int)
    def turn(s, P, close=0.0, lift=0.0, drop=0.0, root=None):
        """angle about the axis through the eye by which every point moves: close 0..1 = the lids meet, lift / drop = metres the upper / lower edge moves up"""
        P = np.asarray(P, float); R = P if root is None else np.asarray(root, float); o = np.zeros(len(P)); e = s.side(R)
        for i, (c, r) in enumerate(s.eb):
            q = R - c; x = q[:, 0] * np.sign(c[0]); u, l = np.interp(x, s.xs[i], s.up[i]), np.interp(x, s.xs[i], s.lo[i]); zu, zl = np.interp(x, s.xs[i], s.zu[i]), np.interp(x, s.xs[i], s.zl[i]); fu, fl = np.arctan2(u, zu), np.arctan2(l, zl); f = np.arctan2(q[:, 1], np.maximum(q[:, 2], 1e-4)); w = sm(s.xs[i][0] - 0.004, s.xs[i][0] + 0.001, x) * sm(s.xs[i][-1] + 0.005, s.xs[i][-1] - 0.001, x) * (np.linalg.norm(q, axis=1) < 0.034) * (q[:, 2] > 0.001); mid = (fu + fl) / 2
            wu = np.where(f > mid, np.where(f <= fu + 0.05, 1.0, sm(fu + 0.66, fu + 0.05, f)), 0.0); wl = np.where(f <= mid, np.where(f >= fl - 0.04, 1.0, sm(fl - 0.50, fl - 0.04, f)), 0.0); gap = np.maximum(fu - fl, 0); shp = sm(0, 0.35, gap / max(gap.max(), 1e-3)); d = wu * (-gap * 0.90 * close + shp * lift / 0.0165) + wl * (gap * 0.10 * close + shp * drop / 0.0165); o += np.where(e == i, d * w, 0)
        return o
    def move(s, P, a, N=None, skin=0.0009, root=None):
        """turns points by the angles a; nothing sinks into the eyeball"""
        P = np.asarray(P, float); Q = P.copy(); e = s.side(P if root is None else root); M_ = None if N is None else np.asarray(N, float).copy()
        for i, (c, r) in enumerate(s.eb):
            k = (e == i) & (np.abs(a) > 1e-6); q = P[k] - c; ca, sa = np.cos(a[k]), np.sin(a[k]); y, z = q[:, 1] * ca + q[:, 2] * sa, q[:, 2] * ca - q[:, 1] * sa; out = np.sqrt((q[:, 0] / r[0]) ** 2 + (q[:, 1] / r[1]) ** 2 + (q[:, 2] / r[2]) ** 2); now = np.sqrt((q[:, 0] / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); need = np.where(out > 1.0, np.minimum(out, 1 + skin / 0.015), 0); g = np.maximum(1, need / np.maximum(now, 1e-6)); Q[k] = c + np.column_stack([q[:, 0], y * g, z * g])
            if M_ is not None: n = M_[k]; M_[k] = np.column_stack([n[:, 0], n[:, 1] * ca + n[:, 2] * sa, n[:, 2] * ca - n[:, 1] * sa])
        return Q if N is None else (Q, M_)
    def line(s, n=70):
        """points on both lid edges of both eyes"""
        o = []
        for i, (c, r) in enumerate(s.eb):
            x = np.linspace(s.xs[i][0], s.xs[i][-1], n)
            for y_, z_ in ((s.up[i], s.zu[i]), (s.lo[i], s.zl[i])): o.append(c + np.column_stack([np.sign(c[0]) * x, np.interp(x, s.xs[i], y_), np.interp(x, s.xs[i], z_)]))
        return np.vstack(o)
def calm_lower_lid(M, L, times=14):
    """evens out the groove of the base mesh under the lower lids (skin that folds there makes everybody look ill)"""
    F = M.F; e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = len(M.P); A = sp.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1); w = np.zeros(n)
    for i, (c, r) in enumerate(L.eb):
        sg = np.sign(c[0]); x = (M.P[:, 0] - c[0]) * sg; X = L.xs[i]; below = c[1] + np.interp(x, X, L.lo[i]) - M.P[:, 1]; w = np.maximum(w, sm(0.0022, 0.0060, below) * sm(0.021, 0.013, below) * sm(X[0] - 0.006, X[0] + 0.004, x) * sm(X[-1] + 0.014, X[-1] + 0.004, x) * (M.P[:, 2] > c[2] - 0.012) * (np.sign(M.P[:, 0]) == sg))
    P = M.P.copy()
    for _ in range(times): P = P + (0.5 * w)[:, None] * ((A @ P) / deg[:, None] - P)
    M.P = P; return M
def face_of(n_V_k, W):
    """head of a leading character with opened lids -> body, head mesh, eyeballs, lids"""
    V, k = n_V_k; B = Body(V, W); M, eb = head_piece(B, k); L = Lids(M, eb); N0 = M.N()
    for _ in range(3):          # to the wanted opening: edges above and below the middle of the eyeball
        i = len(L.xs[0]) // 2; up, lo = np.max(L.up[0]), np.min(L.lo[0]); a = L.turn(M.P, 0.0, k.get('lid_up', 0.0040) - up, k.get('lid_lo', -0.0058) - lo); M.P, N0 = L.move(M.P, a, N0); L.look(M)
    old = M.P.copy(); calm_lower_lid(M, L); ch = np.linalg.norm(M.P - old, axis=1) > 2e-6; near = np.zeros(len(ch), bool); near[M.F[ch[M.F].any(1)].ravel()] = True; near &= ch | (np.linalg.norm(M.P - old, axis=1) > 0); vn = H.vnormals(M.P, M.F); N0 = np.where(ch[:, None], vn, N0); print('groove under the lids filled by mm', round(float(np.linalg.norm(M.P - old, axis=1).max() * 1000), 2))
    M.nor = N0; M.N = lambda: N0; k['lidline'] = L.line(); print('lid edges (mm) %.1f %.1f' % (np.max(L.up[0]) * 1e3, np.min(L.lo[0]) * 1e3)); return B, M, eb, L
def eye_photo(kind='blue', dull=0.35, tint=None):
    """photographed iris and white, pupil in the middle, distance from the middle = angle from the line of sight"""
    im = lin(photo(sorted(glob.glob(f'/opt/src/mhassets/eyes/*/makehuman_eye_diffuse_{kind}.png'))[0])); S = im.shape[0]; Y, X = np.mgrid[0:EY, 0:EY]; X, Y = X + 0.5 - EY / 2, Y + 0.5 - EY / 2; a = np.hypot(X, Y) / EC * ER; t = np.arctan2(Y, X); R = np.interp(a, [0, IRIS, 1.45], [0, 0.1085, 0.285]) * S; e = bil(im, 0.7065 * S + np.cos(t) * R, 0.2945 * S + np.sin(t) * R); g = lum(e)[..., None]; ir = sm(IRIS + 0.03, IRIS - 0.03, a)[..., None]; e = e * (1 - dull * ir) + g * dull * ir; e = e if tint is None else e * (1 - ir + ir * np.array(tint, float)); ring = np.exp(-((a - IRIS * 0.97) / 0.045) ** 2)[..., None]; e = e * (1 - 0.35 * ring); wh = 1 - ir; e = e * (1 + 0.25 * wh) * (1 - 0.18 * wh * sm(0.7, 1.2, a)[..., None]); e = e * (1 + ir * 0.55 * sm(0.18, 0.34, a)[..., None]); return np.clip(e, 0, 0.85)
IRIS = 0.390
def eye_mesh(c, r, side, n=24, W0=None, at=(0, 0)):
    """front of the eyeball with a shallow cornea; at = corner of the eye texture on the sheet"""
    A_ = [0, 0.16, 0.30, 0.40, 0.50, 0.66, 0.86, 1.10, 1.35, 1.60]; r = np.asarray(r) * np.ones(3); P, N, U, F = [c + np.array([0, 0, r[2] * 1.012])], [np.array([0, 0, 1.0])], [np.array([EY / 2, EY / 2])], []
    for i, a in enumerate(A_[1:]):
        for j in range(n): t = 2 * np.pi * j / n; d = np.array([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)]); b = 1 + 0.012 * max(0.0, 1 - (a / 0.50) ** 2); P.append(c + d * r * b); N.append(nz(d / r)); q = min(a, ER) / ER * EC; U.append(np.array([EY / 2 + q * np.cos(t), EY / 2 - q * np.sin(t)]))
    for j in range(n): F.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(len(A_) - 2):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; F += [(a, a + n, b + n), (a, b + n, b)]
    m = Mesh(np.array(P), F, F, np.array(U) + np.array(at), np.tile(np.eye(33)[5] if W0 is None else W0, (len(P), 1))); m.tag[:] = 5; m.nor = np.array(N); m.N = lambda: m.nor; return m
