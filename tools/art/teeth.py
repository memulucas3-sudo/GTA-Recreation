"""Teeth and tongue for open mouths: two bands along the jaws and a tongue. Colour, relief and shade are baked once from the CC0 MakeHuman tooth model; every person gets bands that fit their own jaw.
bands(V, lip, q) -> pieces for hero.of() (texture places in a field of W x H pixels), picture() -> the two pictures of that field"""
import os, numpy as np, scipy.sparse as sps
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from herolib import *
import human as H, mhclo
W, HT = 448, 256; UP_ = (0, 104); LO_ = (108, 200); TO_ = (204, 256); SPAN = np.radians(100); TALL = (0.0140, 0.0120)          # field: upper band, lower band, tongue; how far round they reach; height of a band with its gum
_a = None
def model(V):
    global _a
    if _a is None: _a = mhclo.Asset('sys/teeth/teeth_base')
    X = _a.fit(V); F, T, _ = _a.tris(None); n = len(X); l = connected_components(sps.coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)), False)[1]; lab = l[F[:, 0]]; big = np.bincount(lab).argmax(); my = {c: X[np.unique(F[lab == c]), 1].mean() for c in np.unique(lab) if c != big}; kind = np.zeros(len(F), int)
    for c in my:          # teeth that touch one another at the edge: the upper row lies in front
        q = X[np.unique(F[lab == c])]; near = [d for d in my if d != c and abs(X[np.unique(F[lab == d])].mean(0)[0] - q[:, 0].mean()) < 0.0045 and abs(X[np.unique(F[lab == d])].mean(0)[2] - q[:, 2].mean()) < 0.006]; kind[lab == c] = 1 if not near or my[c] > np.mean([my[d] for d in near]) else 2
    return X, F, np.asarray(_a.T)[T] if np.asarray(T).max() < len(_a.T) else None, kind
def arch(X, F, sel, up):
    """front and edge of a row of teeth over the angle round the middle of the jaw"""
    zc = X[np.unique(F[sel]), 2].max() - 0.036; th = np.linspace(-SPAN, SPAN, 121); q = X[np.unique(F[sel])]; a = np.arctan2(q[:, 0], q[:, 2] - zc); r = np.hypot(q[:, 0], q[:, 2] - zc); R, E = [], []
    for t in th: m = np.abs(a - t) < 0.10; m = m if m.sum() > 4 else np.abs(a - np.clip(t, a.min(), a.max())) < 0.16; R.append(np.quantile(r[m], 0.97)); E.append(np.quantile(q[m, 1], 0.03 if up else 0.97))
    s = lambda v: gaussian_filter1d(0.5 * (np.array(v) + np.array(v)[::-1]), 5, mode='nearest'); return zc, th, s(R), s(E)
def place(A, t, v, up, shift=0.0):
    """point of a band: t angle, v = 0 gum ... 0.86 edge ... 1 behind the edge"""
    zc, th, R, E = A; r, e = np.interp(t, th, R), np.interp(t, th, E) + shift; tall = TALL[0 if up else 1]; s = 1 if up else -1; k = np.clip(v / 0.86, 0, 1); y = e + s * tall * (1 - k); d = np.interp(k, [0, 0.30, 0.62, 1.0], [-0.0016, 0.0003, 0.0004, -0.0007]); b = np.clip((v - 0.86) / 0.14, 0, 1); d = d - (0.0030 + 0.0050 * sm(0.5, 1.1, np.abs(t))) * b; y = y + s * 0.0010 * b; return np.stack([np.sin(t) * (r + d), y, zc + np.cos(t) * (r + d)], -1)
def picture():
    """field of W x HT: colour + alpha, relief + shade + gloss (as on the skin sheets)"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'hero', 'teeth.npz')
    if os.path.exists(f): d = np.load(f); return d['A'], d['B']
    from heads import refm
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    X, F, T, kind = model(refm()); tex = photo(os.path.join('/opt/src/mhassets/sys/teeth/teeth_base/teeth.png')) if False else np.asarray(__import__('PIL.Image', fromlist=['x']).open('/opt/src/mhassets/sys/teeth/teeth_base/teeth.png').convert('RGB')).astype('f4') / 255; N = H.vnormals(X, F); A = np.zeros((HT, W, 4), 'f4'); B = np.zeros((HT, W, 4), 'f4'); A[..., :3] = [0.10, 0.02, 0.02]; A[..., 3] = 0.30; B[...] = [0.5, 0.5, 0.4, 0.35]
    for up, (y0, y1), own, other in ((True, UP_, 1, 2), (False, LO_, 2, 1)):
        arc = arch(X, F, kind == own, up); h = (y1 - y0) * 3; w = W * 3; v, u = np.meshgrid((np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w, indexing='ij'); t = (u - 0.5) * 2 * SPAN; vv = np.minimum(v, 0.86); P = place(arc, t, vv, up); e = 1e-4; Tu = nz(place(arc, t + e, vv, up) - place(arc, t - e, vv, up)); Tv = place(arc, t, np.minimum(vv + 0.01, 0.859), up) - place(arc, t, np.minimum(vv + 0.01, 0.859) - 0.01, up); Tv = nz(Tv); No = nz(np.cross(Tu, Tv)); out = np.stack([np.sin(t), 0 * t, np.cos(t)], -1); No = No * np.sign((No * out).sum(-1, keepdims=True))
        cen = X[F].mean(1); gum = (kind == 0) & ((cen[:, 1] > np.interp(np.arctan2(cen[:, 0], cen[:, 2] - arc[0]), arc[1], arc[3]) + 0.004) if up else (cen[:, 1] < np.interp(np.arctan2(cen[:, 0], cen[:, 2] - arc[0]), arc[1], arc[3]) - 0.004)); G = np.flatnonzero((kind == own) | gum); sc = rs.EmbreeScene(); TriangleMesh(sc, X[F[G]].astype('f4'))
        O = (P + No * 0.006).reshape(-1, 3).astype('f4'); D = (-No).reshape(-1, 3).astype('f4'); q = sc.run(O, D, query='INTERSECT', output=1); hit = q['primID']; ok = (hit >= 0) & (q['tfar'] < 0.013); g = G[np.clip(hit, 0, len(G) - 1)]; b1, b2 = q['u'], q['v']; w3 = np.stack([1 - b1 - b2, b1, b2], -1); uv = (T[g] * w3[..., None]).sum(1); n = nz((N[F[g]] * w3[..., None]).sum(1)); c = lin(np.dstack([bil(tex[..., i], uv[:, 0] * 2048, (1 - uv[:, 1]) * 2048) for i in range(3)])[0] if False else tex[np.clip(((1 - uv[:, 1]) * 2048).astype(int), 0, 2047), np.clip((uv[:, 0] * 2048).astype(int), 0, 2047)]); tooth = (kind[g] == own) & ok
        L = np.maximum(lum(c), 1e-4); en = np.where(tooth); mid = np.median(L[tooth]); ivory = np.array([0.70, 0.635, 0.52]); k = np.clip(L / mid, 0.30, 1.35) ** 0.75; col = np.where(tooth[:, None], ivory * k[:, None], np.array([0.30, 0.095, 0.085]) * (np.clip(L / max(np.median(L[ok & ~tooth]) if (ok & ~tooth).any() else 1, 1e-4), 0.4, 1.5) ** 0.7)[:, None]); depth = np.where(ok, q['tfar'] - 0.006, 0.006).reshape(h, w); gap = sm(0.0006, 0.0030, depth - gaussian_filter(np.minimum(depth, 0.002), 9)); col = np.where(ok[:, None], col, [0.05, 0.012, 0.012]).reshape(h, w, 3) * (1 - 0.80 * gap)[..., None]
        rel = np.stack([(n * Tu.reshape(-1, 3)).sum(1), (n * Tv.reshape(-1, 3)).sum(1)], -1); rel = np.where(ok[:, None], np.clip(rel, -0.85, 0.85), 0).reshape(h, w, 2); at = np.abs(t); far = 0.12 + 0.88 * sm(np.radians(78), np.radians(24), at); col = col * far[..., None]; hgt = sm(0.0, 0.36, v); sh = (0.72 + 0.28 * hgt) * (1 - 0.45 * sm(0.86, 1.0, v)); col *= (0.80 + 0.20 * hgt)[..., None]; top_ = sm(0.845, 0.875, v)[..., None]; flat_ = ivory * 0.62 * far[..., None] * (1 - 0.45 * sm(0.90, 1.0, v))[..., None] * (1 - 0.35 * np.exp(-(((u * 15.0) % 1.0 - 0.5) / 0.10) ** 2))[..., None]; col = col * (1 - top_) + flat_ * top_; rel = rel * (1 - 0.8 * top_)
        s3 = lambda a: a.reshape(h // 3, 3, w // 3, 3, -1).mean((1, 3)); A[y0:y1, :, :3] = srgb(np.clip(s3(col), 0, 1)); B[y0:y1, :, :2] = s3(rel) * 0.5 + 0.5; B[y0:y1, :, 2] = s3((sh * (0.30 + 0.70 * far))[..., None])[..., 0]; B[y0:y1, :, 3] = s3(np.where(tooth.reshape(h, w), 0.24, 0.34)[..., None])[..., 0]
        print('band', 'up' if up else 'low', 'hit', round(float(ok.mean()), 2), 'teeth', round(float(tooth.mean()), 2))
    h = TO_[1] - TO_[0]; y, x = np.mgrid[0:h, 0:W] / np.array([h, W])[:, None, None]; r = np.random.default_rng(5); nn = gaussian_filter(r.standard_normal((h, W)), 1.1); nn /= nn.std(); m = 1 - 0.35 * np.exp(-((x - 0.5) / 0.03) ** 2); A[TO_[0]:, :, :3] = srgb(np.clip(np.array([0.27, 0.085, 0.080]) * (m * (1 + 0.10 * nn) * (0.25 + 0.75 * sm(0.0, 0.8, y)))[..., None], 0, 1)); B[TO_[0]:, :, 0] = 0.5 + 0.05 * nn; B[TO_[0]:, :, 2] = 0.55; B[TO_[0]:, :, 3] = 0.36
    np.savez(f, A=A, B=B); return A, B
def bands(V, lip, q):
    """q = 0 play, 3 portrait. lip = line between the closed lips (x, y). -> Meshes, texture places in pixels of the field"""
    X, F, T, kind = model(V); o = []; mid = float(np.interp(0.0, lip[:, 0], lip[:, 1])); nc = 17 if q == 3 else 9
    for up, (y0, y1), own, bone in ((True, UP_, 1, 5), (False, LO_, 2, 6)):
        A = arch(X, F, kind == own, up); sh = mid - (0.0034 if up else -0.0008) - np.interp(0.0, A[1], A[3]); t = np.linspace(-SPAN, SPAN, nc); t = SPAN * np.sign(t) * np.abs(t / SPAN) ** 1.15; vs = np.array([0.0, 0.30, 0.62, 0.86, 1.0] if q == 3 else [0.0, 0.40, 0.86, 1.0]); P = place(A, t[None].repeat(len(vs), 0), vs[:, None].repeat(nc, 1), up, sh); U = np.stack([(t[None].repeat(len(vs), 0) / SPAN * 0.5 + 0.5) * W, y0 + 0.5 + vs[:, None].repeat(nc, 1) * (y1 - y0 - 1)], -1); o.append(sheetmesh(P, U, bone, up, np.interp(np.abs(t), [0, 0.35, 0.9, 1.7], [0.95, 0.85, 0.35, 0.15])))
    zf = float(o[1].P[:, 2].max()); yl = mid - 0.0012; nx, ny = (7, 5) if q == 3 else (5, 3); x, s = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, ny)); wd = 0.0185 * np.sqrt(np.clip(1 - (s * 0.97) ** 4, 0, 1)) + 0.002; P = np.stack([x * wd, yl - 0.0030 + 0.0042 * (1 - x * x) * np.sin(np.clip(s * 1.1, 0, 1) * np.pi * 0.75 + 0.5) - 0.0045 * np.abs(x) ** 3 - 0.0055 * s ** 6, zf - 0.040 + 0.0345 * s], -1); U = np.stack([(x * 0.5 + 0.5) * (W - 2) + 1, TO_[0] + 1 + s * (TO_[1] - TO_[0] - 2)], -1); o.append(sheetmesh(P, U, 6, None, np.full(nx, 0.6))); return o
def sheetmesh(P, U, bone, up, ao):
    h, w = P.shape[:2]; i = np.arange(h * w).reshape(h, w); a, b, c, d = (q.ravel() for q in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); F = np.vstack([np.column_stack([a, d, c]), np.column_stack([a, c, b])]); Q = P.reshape(-1, 3); n = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]).sum(0) if up is None else (np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]) * (Q[F].mean(1) - [0, Q[:, 1].mean(), Q[:, 2].max() - 0.036])).sum()
    if (n[1] if up is None else n) < 0: F = F[:, ::-1]
    W_ = np.zeros((len(Q), 33)); W_[:, bone] = 1; m = Mesh(Q, F, F, U.reshape(-1, 2), W_); m.nor = H.vnormals(Q, F); m.N = lambda: m.nor; m.dim = np.tile(ao, h); return m
def pieces(V, lip, q, size, kind, dens, at, scale=(1.0, 1.0)):
    from hero import of
    L = []
    for m in bands(V, lip, q):
        m.U = m.U * np.array(scale); p = of(m, size, kind, dens, at=at); from scipy.spatial import cKDTree; p['C'] = np.column_stack([np.ones((len(p['P']), 3)), m.dim[cKDTree(m.P).query(p['P'])[1]]]); L.append(p)
    return L
def lay(I, q, at=(1584, 744)):
    """puts the field into a sheet of 2048 x 1024"""
    I = np.array(I); I[at[1] - 4:at[1] + HT + 4, at[0] - 4:at[0] + W + 4] = np.pad(picture()['ab'.index(q)], ((4, 4), (4, 4), (0, 0)), mode='edge'); return I
if __name__ == '__main__':
    from PIL import Image; import sys
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'hero', 'teeth.npz')
    if os.path.exists(f): os.remove(f)
    A, B = picture(); Image.fromarray((np.vstack([A[..., :3], np.dstack([B[..., :2], np.ones((HT, W))]), np.dstack([B[..., 2]] * 3)]) * 255).clip(0, 255).astype('u1')).resize((W * 2, HT * 6), 1).save(sys.argv[1])
