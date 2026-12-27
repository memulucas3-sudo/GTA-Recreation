import os
"""Shared tools of the hero characters: meshes with texture seams, big texture sheets, baking from fitted photo assets, photographed seams along curves."""
from heads import *
import mhclo, cloth
from cloth import relax, smooth, nz, lerp, loops, border, subdiv, clip
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from PIL import ImageDraw, ImageFilter
import scipy.sparse as sp, scipy.sparse.csgraph as cg
PH = '/opt/src/ph/tex/'
def photo(p, size=None, mode='RGB'): im = Image.open(p).convert(mode); im = im if size is None else im.resize(size if isinstance(size, tuple) else (size, size), Image.LANCZOS); return np.asarray(im).astype('f4') / 255
lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(np.asarray(c) <= 0.0031308, np.asarray(c) * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - 0.055)
lum = lambda c: c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722
def bil(im, x, y, wrap=False):
    """samples a picture at pixel positions (centres at .5)"""
    h, w = im.shape[:2]; x = np.asarray(x) - 0.5; y = np.asarray(y) - 0.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    ix = (lambda q: q % w) if wrap else (lambda q: np.clip(q, 0, w - 1)); iy = (lambda q: q % h) if wrap else (lambda q: np.clip(q, 0, h - 1)); I = im if im.ndim == 3 else im[..., None]
    o = (I[iy(y0), ix(x0)] * (1 - fx) + I[iy(y0), ix(x0 + 1)] * fx) * (1 - fy) + (I[iy(y0 + 1), ix(x0)] * (1 - fx) + I[iy(y0 + 1), ix(x0 + 1)] * fx) * fy; return o if im.ndim == 3 else o[..., 0]
class Mesh:
    """P places (n, 3), F triangles into them, T triangles into U (texture places in pixels of the sheet, y down), W skin weights"""
    def __init__(s, P, F, T=None, U=None, W=None, tag=None): s.P, s.F, s.T, s.U, s.W = np.asarray(P, float), np.asarray(F, int).reshape(-1, 3), T, U, W; s.tag = np.zeros(len(s.F), int) if tag is None else np.asarray(tag, int)
    def N(s): return H.vnormals(s.P, s.F)
    def sub(s, keep):
        """only some of the triangles"""
        F = s.F[keep]; u, i = np.unique(F, return_inverse=True); o = Mesh(s.P[u], i.reshape(-1, 3), W=None if s.W is None else s.W[u], tag=s.tag[keep])
        if s.T is not None: t = s.T[keep]; v, j = np.unique(t, return_inverse=True); o.T, o.U = j.reshape(-1, 3), s.U[v].copy()
        return o
    def corners(s):
        """vertices split along the texture seams: indices into P, into U, triangles"""
        k, i = np.unique(np.column_stack([s.F.ravel(), s.T.ravel()]), axis=0, return_inverse=True); return k[:, 0], k[:, 1], np.asarray(i).reshape(-1, 3)
    def seam(s):
        """edges where the texture is cut"""
        E = {}
        for f, t in zip(s.F, s.T):
            for a, b in ((0, 1), (1, 2), (2, 0)): k = (min(f[a], f[b]), max(f[a], f[b])); v = (t[a], t[b]) if f[a] < f[b] else (t[b], t[a]); E.setdefault(k, set()).add(v)
        return {k for k, v in E.items() if len(v) > 1}
    def fine(s, n=1):
        """midpoint subdivision, texture along"""
        m = s
        for _ in range(n):
            o, G = subdiv(m.F, len(m.P)); q = lambda A: np.concatenate([A, (A[o[:, 0]] + A[o[:, 1]]) / 2]); r = Mesh(q(m.P), G, W=None if m.W is None else q(m.W), tag=np.repeat(m.tag, 4))
            if m.T is not None: o2, G2 = subdiv(m.T, len(m.U)); r.T, r.U = G2, np.concatenate([m.U, (m.U[o2[:, 0]] + m.U[o2[:, 1]]) / 2])
            m = r
        return m
    def round(s, deg=15, least=0.0035, flat=62, where=None, more=()):
        """splits the edges across which the cloth bends and lays the new points on the curve, so that outlines look round; hard creases stay"""
        P, F, T = s.P, s.F, s.T; N = s.N(); fn = nz(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); a = F[:, [0, 1, 2]].ravel(); b = F[:, [1, 2, 0]].ravel(); e, ie = np.unique(np.column_stack([np.minimum(a, b), np.maximum(a, b)]), axis=0, return_inverse=True); ie = np.asarray(ie).ravel(); fi = np.repeat(np.arange(len(F)), 3); n = np.bincount(ie, minlength=len(e)); s0 = np.zeros((len(e), 3)); np.add.at(s0, ie, fn[fi]); bend = np.degrees(2 * np.arccos(np.clip(np.linalg.norm(s0, axis=1) / np.maximum(n, 1), 0, 1))); i, j = e.T; d = P[j] - P[i]; L = np.linalg.norm(d, axis=1); dev = np.zeros(len(P)); np.maximum.at(dev, F.ravel(), np.degrees(np.arccos(np.clip((np.repeat(fn, 3, 0) * N[F.ravel()]).sum(1), -1, 1)))); hard = dev > flat; ang = np.degrees(np.arccos(np.clip((N[i] * N[j]).sum(1), -1, 1))); cut_ = (np.maximum(ang, bend) > deg) & (L > least) & (bend < flat)
        if where is not None: cut_ = (L > least) & where[i] & where[j]
        q = (P[i] + P[j]) / 2 - (N[i] * ((d * N[i]).sum(1) * ~hard[i])[:, None] - N[j] * ((d * N[j]).sum(1) * ~hard[j])[:, None]) / 8; ids = np.full(len(e), -1); ids[cut_] = len(P) + np.arange(cut_.sum()); Pn = np.vstack([P, q[cut_]]); mean = lambda A: np.vstack([A, (A[i[cut_]] + A[j[cut_]]) / 2]); m3 = ids[ie].reshape(-1, 3); ta = T[:, [0, 1, 2]].ravel(); tb = T[:, [1, 2, 0]].ravel(); te, it = np.unique(np.column_stack([np.minimum(ta, tb), np.maximum(ta, tb), ie]), axis=0, return_inverse=True); it = np.asarray(it).ravel(); tc = cut_[te[:, 2]]; tid = np.full(len(te), -1); tid[tc] = len(s.U) + np.arange(tc.sum()); Un = np.vstack([s.U, (s.U[te[tc, 0]] + s.U[te[tc, 1]]) / 2]); t3 = tid[it].reshape(-1, 3); OF, OT, src = [], [], []
        for k in range(len(F)):
            f, t, mf, mt = F[k], T[k], m3[k], t3[k]; c = [x for x in range(3) if mf[x] >= 0]
            if not c: OF.append(f); OT.append(t); src.append(k); continue
            if len(c) == 3: X = [((0, 0), (1, 0), (1, 2)), ((1, 0), (0, 1), (1, 1)), ((1, 2), (1, 1), (0, 2)), ((1, 0), (1, 1), (1, 2))]
            elif len(c) == 1: x = c[0]; X = [((0, x), (1, x), (0, (x + 2) % 3)), ((1, x), (0, (x + 1) % 3), (0, (x + 2) % 3))]
            else: x = ({0, 1, 2} - set(c)).pop(); y, z = (x + 1) % 3, (x + 2) % 3; X = [((1, y), (0, z), (1, z)), ((0, x), (0, y), (1, y)), ((0, x), (1, y), (1, z))]
            for r in X: OF.append([f[v] if w == 0 else mf[v] for w, v in r]); OT.append([t[v] if w == 0 else mt[v] for w, v in r]); src.append(k)
        src = np.array(src); o = Mesh(Pn, np.array(OF), np.array(OT), Un, None if s.W is None else mean(s.W), s.tag[src]); return o if not len(more) else (o, [mean(A) if A.ndim > 1 else mean(A[:, None])[:, 0] for A in more])
    def lods(s, goals, w=None, lock=None):
        """-> list of meshes with fewer triangles; texture places follow the kept vertices"""
        return s.placed(H.reduce(s.P, s.F, goals[0], w, lock, s.seam(), goals[1:], True))
    def coarse(s, goal, small=0.012, w=None):
        """the shape seen from far away: small loose pieces (flaps, buttons) go, and the seams of the texture hold nothing in place any more"""
        import scipy.sparse as sps; from scipy.sparse.csgraph import connected_components as cc
        q = np.round(s.P * 2e3).astype(np.int64); _, one, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = np.asarray(inv).ravel(); e = np.vstack([s.F[:, [0, 1]], s.F[:, [1, 2]]]); n = len(s.P); lab = cc(sps.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][s.F[:, 0]]; X = s.P[s.F]; ar = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); per = np.bincount(lab, ar); keep = per[lab] > small * ar.sum(); G = one[inv[s.F]]; keep &= (G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2]); m = Mesh(s.P, G[keep], s.T[keep], s.U, s.W, s.tag[keep]); return m.placed(H.reduce(m.P, m.F, goal, w, None, None, (), True))[0]
    def placed(s, R):
        """reduced triangles (with the number of the triangle they come from) -> meshes with texture places"""
        isl = s.isle(); at = {}; per = {}
        for f, t, i in zip(s.F, s.T, isl[s.T[:, 0]]):
            for a, b in zip(f, t):
                q = at.setdefault((a, i), [])
                if b not in q: q.append(b)
        for i in np.unique(isl[s.T[:, 0]]): k = isl[s.T[:, 0]] == i; v, j = np.unique(s.F[k].ravel(), return_index=True); per[i] = (cKDTree(s.P[v]), s.T[k].ravel()[j])
        mid = s.U[s.T].mean(1); out = []
        def place(v, i, c):
            """texture place of point v on the piece of the sheet around c: both sides of a seam may belong to the same piece, so the nearer one counts"""
            q = at.get((v, i))
            if q is None: t, j = per[i]; return j[t.query(s.P[v])[1]]
            return q[0] if len(q) == 1 else min(q, key=lambda b: ((s.U[b] - c) ** 2).sum())
        for F, fi in R:
            T = np.array([[place(v, isl[s.T[i, 0]], mid[i]) for v in f] for f, i in zip(F, fi)])
            # a corner on a seam goes with the two others of its triangle
            for _ in range(2):
                for a in range(3):
                    c = (s.U[T[:, (a + 1) % 3]] + s.U[T[:, (a + 2) % 3]]) / 2
                    for j in np.flatnonzero([len(at.get((v, isl[s.T[i, 0]]), (0,))) > 1 for v, i in zip(F[:, a], fi)]): T[j, a] = place(F[j, a], isl[s.T[fi[j], 0]], c[j])
            out.append(Mesh(s.P, F, T, s.U, s.W, s.tag[fi]))
        return out
    def isle(s):
        a = s.T[:, [0, 1, 2]].ravel(); b = s.T[:, [1, 2, 0]].ravel(); n = len(s.U); return cg.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), (n, n)), False)[1]
def join_mesh(L):
    P, F, T, U, W, G = [], [], [], [], [], []; o = q = 0
    for m in L: P.append(m.P); F.append(m.F + o); T.append(m.T + q); U.append(m.U); W.append(m.W); G.append(m.tag); o += len(m.P); q += len(m.U)
    n = max(w.shape[1] for w in W); W = [w if w.shape[1] == n else np.column_stack([w, np.zeros((len(w), n - w.shape[1]))]) for w in W]; return Mesh(np.vstack(P), np.vstack(F), np.vstack(T), np.vstack(U), np.vstack(W), np.concatenate(G))
def from_asset(a, V, W, isles=None):
    """a fitted MakeHuman piece as Mesh; U in pixels of its own picture (size 1 = whole picture)"""
    F, T, Q = a.tris(); m = Mesh(a.fit(V), F, T, np.column_stack([a.T[:, 0], 1 - a.T[:, 1]]), a.weights(W), a.islands()[Q]); return m if isles is None else m.sub(np.isin(m.tag, isles))
class Bake:
    """Everything known about every texel of a sheet region: place, normal, the two texture directions"""
    def __init__(s, m, size, N=None, grow=8, extra=None):
        w, h = size if isinstance(size, tuple) else (size, size); s.w, s.h = w, h; vi, ui, F = m.corners(); s.vi, s.ui, s.F = vi, ui, F; N = m.N() if N is None else N; U = m.U[ui] / [w, h]; T, B = H.tangents(m.P[vi], F, m.U[ui]); s.T, s.B = T, B; col = [m.P[vi], N[vi], T, B] + ([extra[vi]] if extra is not None else []); im, cov = H.raster(U, F, np.hstack(col), (h, w), grow); s.p, s.n, s.t, s.b = im[..., :3], nz(im[..., 3:6]), im[..., 6:9], im[..., 9:12]; s.x = im[..., 12:]; s.cov = cov; s.mm = None
def fitted(m, full, lam=0.10):
    """normals for the corners of a reduced mesh that, spread over its triangles, come closest to the normals of the full surface (full.P, full.F, full.nor)"""
    import scipy.sparse as sps; from scipy.sparse.linalg import spsolve; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    v, inv = np.unique(m.F, return_inverse=True); G = np.asarray(inv).reshape(-1, 3); P = m.P[v]; X = full.P[full.F]; c = X.mean(1); fn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ar = np.linalg.norm(fn, axis=1) / 2; Nc = nz(full.nor[full.F].mean(1)); n0 = full.nor[cKDTree(full.P).query(P)[1]]; t = BVHTree.FromPolygons(P.tolist(), G.tolist()); Y = P[G]; gn = nz(np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0])); R, C, D, rhs, w = [], [], [], [], []; k = 0
    for q, n, a_ in zip(c, Nc, ar):
        h = t.find_nearest(Vector(q))
        if h[2] is None or gn[h[2]] @ n < 0.25: continue
        A, B, C_ = Y[h[2]]; e1, e2, e0 = B - A, C_ - A, np.array(h[0]) - A; d11, d12, d22, d01, d02 = e1 @ e1, e1 @ e2, e2 @ e2, e0 @ e1, e0 @ e2; d = d11 * d22 - d12 * d12
        if d < 1e-18: continue
        b1, b2 = (d22 * d01 - d12 * d02) / d, (d11 * d02 - d12 * d01) / d; R += [k] * 3; C += list(G[h[2]]); D += [1 - b1 - b2, b1, b2]; rhs.append(n); w.append(a_); k += 1
    n_ = len(v); S = sps.csr_matrix((D, (R, C)), (k, n_)); W_ = sps.diags(w); L = S.T @ W_ @ S; dg = np.asarray(L.diagonal()); mu = lam * np.maximum(dg, dg[dg > 0].mean() * 0.05); N = spsolve((L + sps.diags(mu)).tocsc(), S.T @ W_ @ np.array(rhs) + mu[:, None] * n0); O = np.zeros_like(m.P); O[v] = nz(np.asarray(N)); m.nor = O; m.N = lambda: O; return m
def rebaked(low, full, nmap):
    """normal map for the reduced mesh: the painted relief of the full surface plus everything the reduction took away. nmap: along +u and +v, 0.5 = none"""
    h, w = nmap.shape[:2]; a, b = Bake(full, (w, h), full.nor), Bake(low, (w, h), low.nor); o = lambda t, n: nz(t - n * (t * n).sum(-1, keepdims=True)); q = nmap[..., :2] * 2 - 1; z = np.sqrt(np.clip(1 - (q ** 2).sum(-1, keepdims=True), 0.05, 1)); d = nz(o(a.t, a.n) * q[..., :1] + o(a.b, a.n) * q[..., 1:2] + a.n * z); x, y, z = (d * o(b.t, b.n)).sum(-1), (d * o(b.b, b.n)).sum(-1), (d * b.n).sum(-1); bad = z < 0.10; l = np.hypot(x, y); k = np.where(l > 0.94, 0.94 / np.maximum(l, 1e-6), 1.0); r = nmap.copy(); ok = a.cov & b.cov & ~bad; r[..., 0] = np.where(ok, 0.5 + 0.5 * x * k, r[..., 0]); r[..., 1] = np.where(ok, 0.5 + 0.5 * y * k, r[..., 1]); return r
def local(n, b): return (n * b.t).sum(-1), (n * b.b).sum(-1)                       # a direction in space -> along u and v
def bring(src, su, dst, du, size, im, bake=None, nor=None, grow=8):
    """Copies a picture that lies on `src` (texture places su in pixels of im) over to the layout du of the same triangles. nor: normal map, turned into the new directions."""
    vi, k = None, None; w, h = size; key, ix = np.unique(np.column_stack([src.T.ravel(), dst.T.ravel()]), axis=0, return_inverse=True); G = np.asarray(ix).reshape(-1, 3); co, cov = H.raster(du[key[:, 1]] / [w, h], G, su[key[:, 0]], (h, w), grow); return bil(im, co[..., 0], co[..., 1]), co, cov
def hexl(h): h = h.lstrip('#'); return lin(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
def highpass(x, s): return x - gaussian_filter(x, s if x.ndim == 2 else (s, s, 0))
def fillout(im, cov, s=12):
    """blurred continuation of a picture beyond its covered part"""
    k = gaussian_filter(cov.astype('f4'), s) + 1e-6; I = im if im.ndim == 3 else im[..., None]; q = gaussian_filter(I * cov[..., None], (s, s, 0)) / k[..., None]; o = np.where(cov[..., None], I, q); return o if im.ndim == 3 else o[..., 0]
def slope_to_height(gx, gy, m):
    """height whose slopes come closest to gx, gy (per pixel); outside m the ground is flat"""
    h, w = gx.shape; fx, fy = np.meshgrid(np.fft.fftfreq(w), np.fft.fftfreq(h)); a, b = 2j * np.pi * fx, 2j * np.pi * fy; d = (np.abs(a) ** 2 + np.abs(b) ** 2); d[0, 0] = 1; Z_ = (np.conj(a) * np.fft.fft2(gx * m) + np.conj(b) * np.fft.fft2(gy * m)) / d; Z_[0, 0] = 0; return np.real(np.fft.ifft2(Z_)).astype('f4')
class Curve:
    """A line on the cloth: for every texel near it the distance across (signed), the way along it and the place"""
    def __init__(s, pts, step=0.0007):
        p = np.asarray(pts, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.arange(0, l[-1], step); s.P = np.column_stack([np.interp(q, l, p[:, i]) for i in range(3)]); s.L = l[-1]; s.D = nz(np.gradient(s.P, axis=0)); s.D = nz(gaussian_filter(s.D, (6, 0))); s.q = q; s.t = cKDTree(s.P)
    def at(s, b, reach, mask=None):
        """-> index arrays (y, x), across, along"""
        lo, hi = s.P.min(0) - reach, s.P.max(0) + reach; ch = b.__dict__.setdefault('lists', {}); k = id(mask)
        if k not in ch: m = b.cov if mask is None else b.cov & mask; q = np.argwhere(m); ch[k] = (mask, q, b.p[q[:, 0], q[:, 1]])
        _, yx, p = ch[k]; q = ((p >= lo) & (p <= hi)).all(-1); yx, p = yx[q], p[q]; d, i = s.t.query(p, distance_upper_bound=reach); ok = np.isfinite(d); yx, p, i = yx[ok], p[ok], i[ok]; n = b.n[yx[:, 0], yx[:, 1]]; r = p - s.P[i]; sd = nz(np.cross(s.D[i], n)); a = (r * sd).sum(1); u = s.q[i] + (r * s.D[i]).sum(1); ok = (u > -0.0010) & (u < s.L + 0.0010); return yx[ok, 0], yx[ok, 1], a[ok], u[ok], s.D[i][ok]
def bring_normal(old, new, size, nmap, up=True, grow=8, k=1.0):
    """Normal map of the asset (its own layout, green up) -> directions in space for every texel of the new layout. `old` and `new` share P and F, only the layouts differ."""
    w, h = size; N = new.N(); vi, ui, G = old.corners(); T, B = H.tangents(old.P[vi], G, old.U[ui]); key = {(a, b): i for i, (a, b) in enumerate(zip(vi, ui))}; c = np.array([[key[(a, b)] for a, b in zip(f, t)] for f, t in zip(old.F, old.T)]); K, ix = np.unique(np.column_stack([c.ravel(), new.T.ravel()]), axis=0, return_inverse=True); X = np.hstack([old.U[ui[K[:, 0]]], T[K[:, 0]], B[K[:, 0]], N[vi[K[:, 0]]]]); im, cov = H.raster(new.U[K[:, 1]] / [w, h], np.asarray(ix).reshape(-1, 3), X, (h, w), grow); s = bil(nmap, im[..., 0] * nmap.shape[1], im[..., 1] * nmap.shape[0]) * 2 - 1; s[..., :2] *= k; n = s[..., :1] * im[..., 2:5] + (-1 if up else 1) * s[..., 1:2] * im[..., 5:8] + np.clip(s[..., 2:3], 0.2, 1) * im[..., 8:11]; return nz(n), im[..., :2], cov
def turned(m, f, deg, scale, at, px):
    """texture places of the triangles f: turned by deg, scaled (pixels of the sheet per pixel of the picture) and put with their upper left corner at `at`"""
    t = np.unique(m.T[f]); u = m.U[t] * px; a = np.radians(deg); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); q = u @ R.T * scale; o = q.min(0); m.U[t] = (q - o + at); return (q.max(0) - o).round(1)
def darkdenim():
    """how denim looks from raw to worn through: measured on a photograph (linear light)"""
    c = lin(photo(PH + 'denim_fabric_diff.jpg', 512)).reshape(-1, 3); l = lum(c); q = np.quantile(l, np.linspace(0.01, 0.99, 24)); o = np.array([c[np.abs(l - v) < (q[-1] - q[0]) / 24].mean(0) for v in q]); return q, o / np.maximum(lum(o), 1e-6)[:, None]
def cut(m, f, snap=0.33):
    """Keeps the part where f (one value per place) is >= 0; the texture places are cut along. Neighbours of the line slide onto it."""
    P, W, f = m.P.copy(), m.W.copy(), np.asarray(f, float).copy(); U = m.U.copy(); e = np.unique(np.sort(np.vstack([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1), axis=0); a, b = e[:, 0], e[:, 1]; c = (f[a] > 0) != (f[b] > 0); a, b = a[c], b[c]; t = f[a] / (f[a] - f[b]); best = {}
    for i, j, u in zip(a, b, t):
        for v, o, q in ((i, j, u), (j, i, 1 - u)):
            if q < snap and q < best.get(v, (9,))[0]: best[v] = (q, o)
    P0, W0, U0 = P.copy(), W.copy(), U.copy(); mv = {}
    for F_, T_ in zip(m.F, m.T):
        for k in range(3):
            v = F_[k]
            if v in best:
                for l in range(3):
                    if F_[l] == best[v][1]: mv[T_[k]] = (best[v][0], T_[l])
    for v, (q, o) in best.items(): P[v] = P0[v] * (1 - q) + P0[o] * q; W[v] = W0[v] * (1 - q) + W0[o] * q; f[v] = 0
    for v, (q, o) in mv.items(): U[v] = U0[v] * (1 - q) + U0[o] * q
    ps, ws, us, kp, ku, OF, OT, OG = [P], [W], [U], {}, {}, [], [], []; n, nu = len(P), len(U)
    def xp(i, j):
        k = (min(i, j), max(i, j))
        if k not in kp: u = f[k[0]] / (f[k[0]] - f[k[1]]); kp[k] = n + len(kp); ps.append((P[k[0]] * (1 - u) + P[k[1]] * u)[None]); ws.append((W[k[0]] * (1 - u) + W[k[1]] * u)[None])
        return kp[k]
    def xu(i, j, ti, tj):
        k = (min(ti, tj), max(ti, tj))
        if k not in ku: u = f[i] / (f[i] - f[j]); q = U[ti] * (1 - u) + U[tj] * u; ku[k] = nu + len(ku); us.append(q[None])
        return ku[k]
    for F_, T_, g in zip(m.F, m.T, m.tag):
        s = f[F_]
        if (s <= 0).all(): continue
        if (s >= 0).all(): OF.append(F_); OT.append(T_); OG.append(g); continue
        p, q = [], []
        for k in range(3):
            i, j, ti, tj = F_[k], F_[(k + 1) % 3], T_[k], T_[(k + 1) % 3]
            if f[i] >= 0: p.append(i); q.append(ti)
            if f[i] * f[j] < 0: p.append(xp(i, j)); q.append(xu(i, j, ti, tj))
        for k in range(1, len(p) - 1): OF.append((p[0], p[k], p[k + 1])); OT.append((q[0], q[k], q[k + 1])); OG.append(g)
    r = Mesh(np.vstack(ps), np.array(OF), np.array(OT), np.vstack(us), np.vstack(ws), np.array(OG)); return tidy(r)
def tidy(m):
    """drops empty triangles and unused places"""
    ok = (m.F[:, 0] != m.F[:, 1]) & (m.F[:, 1] != m.F[:, 2]) & (m.F[:, 2] != m.F[:, 0]); A = np.linalg.norm(np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]), axis=1); ok &= A > 1e-10; o = m.sub(ok); return o
def grid(R, W=None, wrap=False, flip=False, D=0.00075, tag=0, along=None):
    """A strip of cloth: rows of points (rows, n, 3) -> Mesh with texture places in pixels at D metres per pixel, starting at (0, 0). wrap closes the rows to rings."""
    R = np.asarray(R, float); r, n = R.shape[:2]; X = np.concatenate([R, R[:, :1]], 1) if wrap else R; c = X.shape[1]; du = np.linalg.norm(np.diff(X, axis=1), axis=2); dv = np.linalg.norm(np.diff(X, axis=0), axis=2); u = np.concatenate([np.zeros((r, 1)), np.cumsum(du, 1)], 1); u = np.repeat(u.mean(0)[None], r, 0) if along is None else np.repeat(np.asarray(along)[None], r, 0); v = np.r_[0, np.cumsum(np.median(dv, 1))][:, None].repeat(c, 1); U = np.stack([u, v], -1).reshape(-1, 2) / D; F, T = [], []
    for i in range(r - 1):
        for j in range(c - 1):
            a, b, e, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; ta, tb, te, td = i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j
            if np.linalg.norm(R[i, j] - R[i + 1, (j + 1) % n]) <= np.linalg.norm(R[i, (j + 1) % n] - R[i + 1, j]): q = ((a, d, e), (a, e, b)); t = ((ta, td, te), (ta, te, tb))
            else: q = ((a, d, b), (d, e, b)); t = ((ta, td, tb), (td, te, tb))
            for x, y in zip(q, t): F.append(x[::-1] if flip else x); T.append(y[::-1] if flip else y)
    m = Mesh(R.reshape(-1, 3), np.array(F), np.array(T), U, W, np.full(len(F), tag)); return m
class Surf:
    """Finds places on a mesh: nearest point, rays, and the weights there"""
    def __init__(s, m): s.m = m; s.t = BVHTree.FromPolygons(m.P.tolist(), m.F.tolist()); s.n = m.N()
    def bary(s, p, f): a, b, c = s.m.P[s.m.F[f]]; u, v, w = b - a, c - a, p - a; d00, d01, d11, d20, d21 = u @ u, u @ v, v @ v, w @ u, w @ v; d = d00 * d11 - d01 * d01 + 1e-18; y, z = (d11 * d20 - d01 * d21) / d, (d00 * d21 - d01 * d20) / d; return np.clip([1 - y - z, y, z], 0, 1)
    def _r(s, p, f): b = s.bary(p, f); b = b / b.sum(); t = s.m.F[f]; return p, nz(b @ s.n[t]), b @ s.m.W[t]
    def near(s, p):
        q, n, f, d = s.t.find_nearest(Vector(p)); return s._r(np.array(q), f)
    def ray(s, o, d):
        q, n, f, e = s.t.ray_cast(Vector(o), Vector(d)); return None if q is None else s._r(np.array(q), f)
    def polar(s, a, y, ax=(0.0, 0.015)):
        d = np.array([np.sin(a), 0, np.cos(a)])
        for e in (0, 0.002, -0.002, 0.005, -0.005, 0.010, -0.010, 0.018):
            h = s.ray(np.array([ax[0], y + e, ax[1]]) + d * 0.6, -d)
            if h is not None: return h
def ordered(m, L): return m.P[L], m.W[L]
def even(P, n, W=None, closed=False):
    """n places evenly spread along a line of points"""
    Q = np.vstack([P, P[:1]]) if closed else np.asarray(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; q = np.linspace(0, l[-1], n + 1)[:-1] if closed else np.linspace(0, l[-1], n); f = lambda A: np.column_stack([np.interp(q, l, A[:, i]) for i in range(A.shape[1])]); r = f(Q)
    if W is None: return r
    return r, f(np.vstack([W, W[:1]]) if closed else W)
def outward(m, S, rows=None, c=None):
    """turns a piece so that its visible side looks the way the cloth below it does (or away from the axis c = (point, direction))"""
    N = m.N(); P = m.P if rows is None else m.P[rows]; N = N if rows is None else N[rows]; R = np.array([S.near(p)[1] for p in P]) if c is None else (lambda q: q - np.outer(q @ c[1], c[1]))(P - c[0]); 
    if (nz(R) * N).sum() < 0: m.F = m.F[:, ::-1].copy(); m.T = m.T[:, ::-1].copy()
    return m
def unwrap(m, seams, up):
    """new texture layout (Blender, angle based) cut along `seams`; every piece in true size (metres), `up` (one value per triangle corner) pointing up"""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('u'); me.from_pydata(m.P.tolist(), [], m.F.tolist()); me.update(); S = {tuple(sorted(e)) for e in seams}
    for e in me.edges: e.use_seam = tuple(sorted(e.vertices)) in S
    ob = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.002); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2).astype(float); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); assert (vi.reshape(-1, 3) == m.F).all()
    k, i = np.unique(np.column_stack([m.F.ravel(), np.round(uv.reshape(-1, 2) * 1e5)]), axis=0, return_inverse=True); T = np.asarray(i).reshape(-1, 3); U = np.zeros((len(k), 2)); U[T.ravel()] = uv.reshape(-1, 2); vt = np.zeros(len(k), int); vt[T.ravel()] = m.F.ravel(); o = Mesh(m.P, m.F, T, U, m.W, m.tag); isl = o.isle()
    for g in np.unique(isl):
        t = isl == g; f = t[T[:, 0]]; a, b, c = (m.P[m.F[f][:, i]] for i in range(3)); A3 = np.linalg.norm(np.cross(b - a, c - a), axis=1).sum(); a, b, c = (U[T[f][:, i]] for i in range(3)); s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); q = U[t] * np.sqrt(A3 / np.abs(s).sum())
        if s.sum() < 0: q[:, 0] *= -1
        cu = np.zeros(len(U)); cu[T[f].ravel()] = up[f].ravel(); h, *_ = np.linalg.lstsq(np.column_stack([q, np.ones(len(q))]), cu[t], rcond=None); r = nz(h[:2]); q = np.column_stack([q @ np.array([r[1], -r[0]]), -(q @ r)]); U[t] = q - q.min(0)              # v runs down
    return o
def path(m, a, b, cost):
    """cheapest way along the edges of a mesh from place a to place b; cost(P) = extra price per place"""
    e = np.unique(np.sort(np.vstack([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1), axis=0); c = cost(m.P); l = np.linalg.norm(m.P[e[:, 0]] - m.P[e[:, 1]], axis=1) * (1 + (c[e[:, 0]] + c[e[:, 1]]) / 2); n = len(m.P); G = sp.coo_matrix((np.r_[l, l], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); d, p = cg.dijkstra(G, indices=a, return_predecessors=True); o = [b]
    while o[-1] != a and p[o[-1]] >= 0: o.append(p[o[-1]])
    return o[::-1]
def pieces(m, pad, cell, turn):
    """the texture pieces of a mesh as rough stencils: [(corners, places, stencil, tag)]"""
    from scipy.ndimage import maximum_filter
    isl = m.isle(); tg = np.zeros(len(m.U), int); tg[m.T.ravel()] = np.repeat(m.tag, 3); L = []
    for k in np.unique(isl):
        t = np.where(isl == k)[0]; q = m.U[t] - m.U[t].min(0)
        if tg[t[0]] in turn and np.ptp(q[:, 0]) > np.ptp(q[:, 1]): q = np.column_stack([q[:, 1], np.ptp(q[:, 0]) - q[:, 0]])
        w, h = (np.ceil((q.max(0) + 2 * pad) / cell).astype(int) + 1); im = Image.new('1', (int(w), int(h))); d = ImageDraw.Draw(im); f = isl[m.T[:, 0]] == k; ix = np.full(len(m.U), -1); ix[t] = np.arange(len(t))
        for a in m.T[f]: d.polygon([tuple((q[ix[i]] + pad) / cell) for i in a], fill=1, outline=1)
        L.append((t, q, (maximum_filter(np.asarray(im).astype('f4'), 3) > 0).astype('f4'), int(tg[t[0]])))
    return L
def _layout(g, order, wx, mode, FT, N):
    """places stencils one after the other, each where it touches most of what is there already"""
    from scipy import fft as sf; from scipy.ndimage import maximum_filter
    occ = np.zeros((g, g), 'f4'); at = {}; b_ = np.zeros((g, g), 'f4'); b_[:1] = b_[-1:] = 1; b_[:, :1] = b_[:, -1:] = 1
    for i in order:
        best = None; fo = sf.rfft2(occ, (N, N)); fr = sf.rfft2(np.maximum(maximum_filter(occ, 3) - occ, b_), (N, N)) if mode else None
        for z, (M, fm) in enumerate(FT[i]):
            h, w = M.shape; free = sf.irfft2(fo * fm, (N, N))[h - 1:g, w - 1:g] < 0.5
            if not free.any(): continue
            y, x = np.nonzero(free); s_ = (y + h) + x * wx
            if mode: s_ = s_ * 0.6 - sf.irfft2(fr * fm, (N, N))[h - 1:g, w - 1:g][y, x] * mode
            j = int(np.argmin(s_)); best = (s_[j], z, int(y[j]), int(x[j])) if best is None or s_[j] < best[0] else best
        if best is None: continue
        _, z, y, x = best; M = FT[i][z][0]; h, w = M.shape; occ[y:y + h, x:x + w] = np.maximum(occ[y:y + h, x:x + w], M); at[i] = (z, y, x)
    return at, occ
def _search(a):
    from scipy import fft as sf
    import time
    Ms, g, seed, secs, stop = a; r = np.random.default_rng(seed); N = sf.next_fast_len(g + max(max(M.shape) for M in Ms), True); FT = [[(Q, sf.rfft2(Q[::-1, ::-1], (N, N))) for Q in ((M, M[::-1, ::-1]) if M.sum() >= 400 else (M,))] for M in Ms]; area = np.array([M.sum() for M in Ms]); big = np.array([M.shape[0] * M.shape[1] + 10 * M.shape[0] for M in Ms], float); L_ = np.flatnonzero(area >= 400); S_ = np.flatnonzero(area < 400); t0 = time.time(); best = None; n = 0; pick = lambda: (r.choice([0, 0.1, 0.25, 0.5, 1.0]), r.choice([0.5, 1.0, 2.0]))
    while time.time() - t0 < secs and not os.path.exists(stop):
        if best is None or n < 8 or r.random() < 0.08: x = (np.log(big) + r.normal(0, 0.40 if n else 0, len(Ms)), *pick())
        else: q = best[1][0].copy(); k = r.choice(L_, r.integers(1, 4), p=area[L_] / area[L_].sum(), replace=False); q[k] += r.normal(0, 0.5, len(k)); x = (q, *(best[1][1:] if r.random() < 0.85 else pick()))
        n += 1; o = L_[np.argsort(-x[0][L_])]; at, _ = _layout(g, o, x[1], x[2], FT, N); s = sum(area[i] for i in at)
        if len(at) == len(L_): at, _ = _layout(g, np.r_[o, S_[np.argsort(-area[S_])]], x[1], x[2], FT, N); s = sum(area[i] for i in at)
        if best is None or s >= best[0]: best = (s, x, at)
        if len(at) == len(Ms): open(stop, 'w').close(); break
    if best is None: return 0.0, False, 0, {}
    return best[0] / area.sum(), len(best[2]) == len(Ms), n, best[2]
def pack(m, size, pad=5, cell=4, turn=(), secs=60, seed=0):
    """Places all texture pieces of a mesh (places in pixels) on the sheet without overlap; pieces of the tags in `turn` may lie on their side, every piece may stand on its head. Four searches side by side, known layouts are remembered."""
    import hashlib, pickle, tempfile; from multiprocessing import Pool
    L = pieces(m, pad, cell, turn); g = size // cell; Ms = [x[2] for x in L]; cover = sum(M.sum() for M in Ms) / g ** 2
    if cover > 0.90 or max(max(M.shape) for M in Ms) > g: raise ValueError(f'too much for the sheet: {cover:.2f}')
    key = hashlib.md5(b''.join(np.packbits(M.astype(bool)).tobytes() + bytes(str(M.shape), 'ascii') for M in Ms) + bytes(str(g), 'ascii')).hexdigest(); fn = f'/home/user/saltline/build/hero/pack_{key}.pkl'
    if os.path.exists(fn): at = pickle.load(open(fn, 'rb'))
    else:
        os.environ['OMP_NUM_THREADS'] = '1'; stop = tempfile.mktemp()
        with Pool(4) as p: R = p.map(_search, [(Ms, g, seed * 4 + s, secs, stop) for s in range(4)])
        if os.path.exists(stop): os.remove(stop)
        b = max(R, key=lambda x: (x[1], x[0])); print('packing', [(round(x[0], 3), x[2]) for x in R])
        if not b[1]: raise ValueError(f'sheet full, {b[0]:.3f} placed, cover {cover:.2f}')
        at = b[3]; pickle.dump(at, open(fn, 'wb'))
    for i, (z, y, x) in at.items(): t, q, M, _ = L[i]; h, w = M.shape; m.U[t] = (q + pad if z == 0 else np.array([w, h]) * cell - pad - q) + np.array([x, y]) * cell
    return cover
def texel(m, size, data, grow=8):
    """spreads values given per triangle corner (triangles, 3, channels) over the sheet"""
    n = len(m.F); X = np.asarray(data, float).reshape(n * 3, -1); return H.raster(m.U[m.T.ravel()] / size, np.arange(n * 3).reshape(-1, 3), X, (size, size), grow)
