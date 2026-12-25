"""Hair for Port Maren's people. Every haircut is grown strand by strand, wrapped in one closed shape, and the strands are baked onto that shape.
`python3 groom.py [styles]` writes build/people/hair_<style>.bin with its own colour and relief picture."""
from hair import *
from scipy import ndimage as ndi
import fast_simplification, xatlas
from skimage import measure
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
F4 = 'f4'
class Head(Scalp):
    """The scalp as a cloud of close points, so that thousands of strands can ask for the nearest skin at once."""
    def __init__(s, sex, hair_h=0.056, peak=0.5, n=90000):
        super().__init__(sex, hair_h, peak); r = np.random.default_rng(3); A = s.V[s.F]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); c = r.choice(len(A), n, p=ar / ar.sum()); u, v = r.random((2, n)); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; b = np.column_stack([1 - u - v, u, v])[:, :, None]
        s.Q = (A[c] * b).sum(1); s.QN = nz((s.NB[s.F[c]] * b).sum(1)); s.tree = cKDTree(s.Q); s.cb = (c, b); s.Qh = (s.hl[s.F[c]] * b[..., 0]).sum(1)
    def near(s, p):
        """-> skin point, its normal, height above the skin"""
        _, i = s.tree.query(p, workers=2); n = s.QN[i]; return s.Q[i], n, ((p - s.Q[i]) * n).sum(-1)
    def sow(s, n, seed, dens=None, lo=-0.004, hi=0.011):
        """n roots, thinning out over the hairline"""
        r = np.random.default_rng(seed); A = s.V[s.SFw]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); m = n * 5; c = r.choice(len(A), m, p=ar / ar.sum()); u, v = r.random((2, m)); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; b = np.column_stack([1 - u - v, u, v])[:, :, None]; P = (A[c] * b).sum(1); N = nz((s.NB[s.SFw[c]] * b).sum(1)); h = hairline(s.V, P, N, s.k)
        w = sm(lo, hi, h + 0.0035 * (noise(P, 210, seed, 2) - 0.5) * 2) ** 1.3 * (dens(P - s.c) if dens else 1.0); k = r.random(m) < w; P, N, h = P[k][:n], N[k][:n], h[k][:n]; return P, N, h
    @property
    def SFw(s):
        if not hasattr(s, '_w'):
            ears = np.zeros(len(s.V), bool); T = cache('topo', topo); ears[T['v'][T['ear']]] = True; W = H.weights(); hd = W[:, BI['head']] > 0.25; f = s.F; s._w = f[(s.hl[f].max(1) > -0.008) & (~ears[f]).all(1) & hd[f].all(1)]
        return s._w
dot = lambda a, b: (a * b).sum(-1, keepdims=True)
tg = lambda v, n: v - n * dot(v, n)
v3 = lambda x, y, z: np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)), -1)
def run(S, P, N, L, field, segs, off, stiff=0.45, cling=0.0, first=None):
    """Guides: follow field(p rel. head centre, direction, normal, t, root) and stay `off` above the skin. L per strand; off, cling: number or f(t, X0)."""
    X0 = P - S.c; p = P + N * 0.0006; d = N.copy() if first is None else nz(first(X0, N)); out = [p.copy()]
    for j in range(segs):
        t = (j + 1) / segs; _, n, _ = S.near(p); f = nz(field(p - S.c, d, n, t, X0)); d = nz(d * stiff + f * (1 - stiff)); q = p + d * (L / segs)[:, None]; _, n, h = S.near(q); o = off(t, X0) if callable(off) else off * min(1.0, 0.25 + t * 2.2); c = cling(t, X0) if callable(cling) else cling; e = h - o; q = q - n * (np.where(e < 0, e, e * c))[:, None]; d = nz(q - p); p = q; out.append(p.copy())
    return np.stack(out, 1)
def fill(S, G, GR, P, N, r, side=None, clump=0.6, sharp=1.4, frizz=0.0010, vary=0.22, off=0.0012, clump2=None, curl=None, K=3):
    """Strands between the guides: weighted mean of the nearest guides, gathered into locks. curl = (radius, pitch, start)."""
    ex = lambda Q: np.column_stack([Q, (side(Q - S.c) * 0.08)]) if side else Q
    T = cKDTree(ex(GR)); D_, I_ = T.query(ex(P), k=K); w = 1 / (D_ ** 2 + 1e-7); w /= w.sum(1, keepdims=True); m = G.shape[1]; n = len(P); ln = 1 - vary * r.random(n) ** 1.5; t = np.linspace(0, 1, m); rel = G - G[:, :1]
    C = P[:, None] + sum(w[:, k, None, None] * rel[I_[:, k]] for k in range(K)); g = I_[:, 0]; lk = G[g] + (P - GR[g])[:, None] * 0.35; k_ = (clump * r.uniform(0.6, 1.15, n)).clip(0, 0.97)[:, None, None] * (sm(0.02, 1.0, t) ** sharp)[None, :, None]; C = C * (1 - k_) + lk * k_
    # shorter strands stop earlier on the same way
    s_ = t[None] * ln[:, None] * (m - 1); a = np.minimum(s_.astype(int), m - 2); f = (s_ - a)[..., None]; ii = np.arange(n)[:, None]; C = C[ii, a] * (1 - f) + C[ii, a + 1] * f
    if curl:
        rad, pitch, st = curl; T_ = nz(np.gradient(C, axis=1)); e1 = nz(np.cross(T_, v3(0.3, 0.2, 1.0))); e2 = np.cross(T_, e1); al = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=2), 1)], 1); gp = np.random.default_rng(77); ph = gp.uniform(0, 6.28, len(G))[g] + r.normal(0, 0.55, n); pt = pitch * gp.uniform(0.75, 1.3, len(G))[g]; a_ = 2 * pi_ * al / pt[:, None] * np.where(gp.random(len(G))[g] < 0.5, 1, -1)[:, None] + ph[:, None]; R_ = rad * r.uniform(0.7, 1.25, n)[:, None] * sm(0, st, al / np.maximum(al[:, -1:], 1e-6)); C = C + (e1 * np.cos(a_)[..., None] + e2 * np.sin(a_)[..., None]) * R_[..., None]
    if frizz:
        for q in range(3): fr = r.uniform(1.0, 3.2, (n, 1)) * (q + 1); ph = r.uniform(0, 6.28, (n, 1)); C = C + r.standard_normal((n, 1, 3)) * (np.sin(t[None] * fr * 3 + ph) * t[None] ** 0.8)[..., None] * frizz / (q + 1)
    _, nn, h = S.near(C.reshape(-1, 3)); o = off * np.minimum(1, 0.2 + 3 * np.tile(t, n)); e = np.minimum(h - o, 0); C = (C.reshape(-1, 3) - nn * e[:, None]).reshape(n, m, 3); return C, g
def ribbons(C, S, w0, tip=0.45, face=None):
    """Flat hairs facing away from the head -> triangles (n*segs*2, 3, 3)"""
    n, m, _ = C.shape; T = nz(np.gradient(C, axis=1)); _, nn, _ = S.near(C[:, ::3].reshape(-1, 3)); nn = np.repeat(nn.reshape(n, -1, 3), 3, axis=1)[:, :m]; o = nz(C - S.c); nn = nz(nn * 0.5 + o * 0.5) if face is None else face(C, nn); sd = nz(np.cross(T, nn)); t = np.linspace(0, 1, m); w = (w0 if np.ndim(w0) else np.full(n, w0))[:, None] * (1 - (1 - tip) * t[None] ** 1.5) * 0.5; a, b = C - sd * w[..., None], C + sd * w[..., None]
    q = np.stack([np.stack([a[:, :-1], b[:, :-1], b[:, 1:]], 2), np.stack([a[:, :-1], b[:, 1:], a[:, 1:]], 2)], 2); return q.reshape(-1, 3, 3), T
def shape(C, S, vox=0.0024, blur=1.15, iso=0.42, thick=0.0, tris=1500, keep=None, floor=1.0, tight=True):
    """Closed hull round the strands, open towards the bare skin -> vertices, faces"""
    P = C.reshape(-1, 3); mid = (C[:, 1:] + C[:, :-1]).reshape(-1, 3) / 2; P = np.vstack([P, mid]); lo = P.min(0) - 0.016; dim = np.ceil((P.max(0) + 0.016 - lo) / vox).astype(int); g = np.zeros(dim, F4); i = ((P - lo) / vox).astype(int); np.add.at(g, tuple(i.T), 1.0)
    D = ndi.gaussian_filter(g, blur + 0.35); ref = np.percentile(D[tuple(i.T)], 30); B = D > ref * 0.16 * floor; B0 = B; B = ndi.binary_closing(np.pad(B, 5), ndi.generate_binary_structure(3, 1), iterations=4)[5:-5, 5:-5, 5:-5]
    X = np.argwhere(ndi.binary_dilation(B, iterations=5)); W = lo + (X + 0.5) * vox; _, iq = S.tree.query(W, workers=2); h = ((W - S.Q[iq]) * S.QN[iq]).sum(1); inside = np.zeros(dim, bool); inside[tuple(X[h < 0.0010].T)] = True
    # the hull may bridge gaps between locks over haired skin, but not reach out over the forehead, the temples or the neck
    ey = H.joint(S.V, 'joint-l-eye'); bare = np.zeros(dim, bool); bare[tuple(X[(S.Qh[iq] < -0.0015) & (h < 0.024) & (tight | (W[:, 2] > ey[2] - 0.045) & (W[:, 1] > ey[1] + 0.004))].T)] = True; B = B0 | B & ~bare; inside &= ~bare; near = ndi.distance_transform_edt(~B) * vox
    U = B | (inside & (near < 0.011)); E = ndi.gaussian_filter(U.astype(F4), blur); V, F, _, _ = measure.marching_cubes(np.pad(E, 1), iso, spacing=(vox,) * 3); V = V + lo - 0.5 * vox
    # bare skin is not hair: drop faces far from any strand or lying under the hairline
    c = V[F].mean(1); d, _ = cKDTree(mid).query(c, workers=2); _, _, h = S.near(c); _, iq = S.tree.query(c, workers=2); fn = nz(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); w_ = c + fn * 0.003; up = ndi.map_coordinates(E, ((w_ - lo) / vox - 0.5).T, order=1) - ndi.map_coordinates(E, ((c - fn * 0.003 - lo) / vox - 0.5).T, order=1); fn = fn * np.where(up > 0, -1, 1)[:, None]
    grown = (S.Qh[iq] > 0.0025) & (h > -0.0045) & ((fn * S.QN[iq]).sum(1) > 0.1)          # over haired skin the hull stays whole, however thin the hair lies there
    F = F[((d < 0.0042) | (h > 0.0045) & (d < 0.007)) & (h > -0.0016) | grown]
    lab = _parts(F, len(V)); big = np.bincount(lab); F = F[big[lab] > 0.02 * len(F)]; u, inv = np.unique(F, return_inverse=True); V, F = V[u], inv.reshape(-1, 3)
    # smooth without shrinking, then bring the number of faces down
    V = _taubin(V, F, 6); k = max(0.0, 1 - tris * 1.0 / len(F)); V2, F2 = fast_simplification.simplify(V.astype(F4), F.astype('i4'), k, agg=4) if k > 0 else (V, F); V2 = np.asarray(V2, float); F2 = np.asarray(F2, int); a = V2[F2]; ok = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-9; F2 = F2[ok]
    e_ = np.sort(np.vstack([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]]), 1); u_, n_ = np.unique(e_, axis=0, return_counts=True); rim = np.zeros(len(V2), bool); rim[u_[n_ == 1].ravel()] = True; _, nn, h = S.near(V2); lo_ = np.where(rim, 0.0004, 0.0021); V2 = V2 + nn * np.clip(lo_ - h, 0, 0.006)[:, None]; a = V2[F2]
    q = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); c = a.mean(1); e = ndi.map_coordinates(E, ((c + nz(q) * 0.003 - lo) / vox - 0.5).T, order=1) - ndi.map_coordinates(E, ((c - nz(q) * 0.003 - lo) / vox - 0.5).T, order=1); return V2, (F2[:, [0, 2, 1]] if np.median(e) > 0 else F2)
def _parts(F, n):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.vstack([F[:, :2], F[:, 1:]]); _, l = connected_components(coo_matrix((np.ones(len(e)), e.T), (n, n)), False); return l[F[:, 0]]
def _taubin(V, F, it):
    from scipy.sparse import coo_matrix, diags
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), e.T), (len(V),) * 2).tocsr(); A.data[:] = 1; A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(it): V = V + 0.5 * (A @ V - V); V = V - 0.52 * (A @ V - V)
    return V
def unwrap(V, F, box=(0.0, 0.125, 1.0, 1.0)):
    """Charts packed into `box` of the picture -> vertex index, uv, faces"""
    at = xatlas.Atlas(); at.add_mesh(V.astype(F4), F.astype('u4')); co = xatlas.ChartOptions(); co.max_cost = 9.0; co.normal_deviation_weight = 1.1; co.roundness_weight = 0.01; co.straightness_weight = 3.0; co.normal_seam_weight = 1.0; co.max_iterations = 3; po = xatlas.PackOptions(); W = int(Z * (box[2] - box[0])); Hh = int(Z * (box[3] - box[1])); lo, hi = 200.0, 2600.0; best = None
    for _ in range(9):                                            # largest scale that still fits the box
        k = (lo * hi) ** 0.5; at = xatlas.Atlas(); at.add_mesh(V.astype(F4), F.astype('u4')); po.texels_per_unit = k; po.padding = 5; po.resolution = 0; po.bilinear = True; po.rotate_charts = True; po.bruteForce = False; at.generate(co, po)
        if at.width <= W and at.height <= Hh and at.atlas_count == 1: best = (k, at[0], at.width, at.height); lo = k
        else: hi = k
    k, (vm, ix, uv), w, h = best; return vm.astype(int), uv * [w / Z, h / Z] + [box[0], box[1]], ix.astype(int), k
def bake(V, F, uv, C, S, r, shade, width=0.0009, n=14, depth=0.022, tex=None):
    """Rays from just outside the hull inwards: which hair do they meet, how deep, which way does it run."""
    N = H.vnormals(V, F); T_, B_ = H.tangents(V, F, uv); im, cov = H.raster(uv, F, np.hstack([V, N, T_, B_]), Z, 5); core = np.abs(H.raster(uv, F, np.hstack([V, N, T_, B_]), Z, 1)[0][..., 3:6]).sum(-1) > 0; R, T = ribbons(C, S, width); sc = rtcs.EmbreeScene(); sk = S.V[S.F].astype(F4); TriangleMesh(sc, np.concatenate([R.astype(F4), sk])); nr = len(R); m = C.shape[1] - 1
    used = np.abs(im[..., 3:6]).sum(-1) > 0; y, x = np.nonzero(used); p, nn, tt, bb = (im[y, x][:, i:i + 3].astype(float) for i in (0, 3, 6, 9)); nn = nz(nn); tt = nz(tg(tt, nn)); bb = nz(tg(bb, nn)); px = 1.0 / tex; sh = np.zeros(len(p)); al = np.zeros(len(p)); dp = np.zeros(len(p)); ca = np.zeros(len(p)); sa = np.zeros(len(p)); oc = np.zeros(len(p)); no = np.zeros(len(p)); pn = np.zeros((len(p), 2))
    for k in range(n):
        j = (np.array([(k + 0.5) / n, (k * 0.61803) % 1.0]) - 0.5) * 1.15 * px; o = p + tt * j[0] + bb * j[1] + nn * 0.0065; hit = sc.run(o.astype(F4), (-nn).astype(F4), output=True); q = hit['primID']; t = hit['tfar']; ok = (q >= 0) & (q < nr) & (t < depth); q = np.where(ok, q, 0); st = q // (2 * m); sg_ = (q // 2) % m; u = np.where(q % 2 == 0, hit['v'], hit['u'] + hit['v']); a = sg_ + np.clip(u, 0, 1); s_ = shade(st, a / m); d = T[st, np.minimum(sg_ + 1, m)]; cx, cy = (d * tt).sum(1), (d * bb).sum(1); l = np.maximum(np.hypot(cx, cy), 1e-6); an = 2 * np.arctan2(cy, cx); al += ok; sh += ok * s_; dp += ok * t; ca += ok * np.cos(an) * l; sa += ok * np.sin(an) * l
        w_ = np.where(q % 2 == 0, hit['u'] + hit['v'], hit['u'])                                               # across the hair, for its round side
        if k % 3 == 0:                                            # light reaching the hit
            h_ = o - nn * (t - 0.0004)[:, None]; g = r.standard_normal((len(p), 3)); g = nz(nz(g) + nn * 1.05); e = sc.run(h_.astype(F4), g.astype(F4), np.full(len(p), 0.016, F4), output=True); oc += ok * (e['primID'] < 0); no += ok
    # is there haired skin straight below?  Then no hole may open here, however thin the hair happens to lie
    s2 = rtcs.EmbreeScene(); TriangleMesh(s2, sk); hs = s2.run((p + nn * 0.004).astype(F4), (-nn).astype(F4), output=True); qs = hs['primID']; o2 = (qs >= 0) & (hs['tfar'] < 0.085); qs = np.where(o2, qs, 0); hb = np.column_stack([1 - hs['u'] - hs['v'], hs['u'], hs['v']]); sn = nz((S.NB[S.F[qs]] * hb[..., None]).sum(1)); ov = np.where(o2, sm(0.0015, 0.0055, (S.hl[S.F[qs]] * hb).sum(1)) * sm(0.15, 0.45, (sn * nn).sum(1)), 0.0)
    c = np.maximum(al, 1); sh, dp = sh / c, dp / c; oc = oc / np.maximum(no, 1); an = (np.arctan2(sa, ca) / 2) % pi_; I = lambda v, f=0.0: (lambda a: (a.__setitem__((y, x), v), a)[1])(np.full((Z, Z), f, F4)); return dict(over=I(ov), alpha=I(al / n), shade=I(sh, 0.6), depth=I(dp, 0.0065), ao=I(oc, 1.0), ang=I(an), used=used, cov=cov, core=core)
def finish(b, tex, wisps=True, solid0=0.50):
    """Pictures for the shader: A = strand brightness ×3, coverage; B = relief, light, strand direction / pi"""
    al = b['alpha']; ok = al > 0.03; _, (iy, ix) = ndi.distance_transform_edt(~ok, return_indices=True); g = lambda a: a[iy, ix]; sh, dp, ao, an = g(b['shade']), g(b['depth']), g(b['ao']), g(b['ang']); hgt = -ndi.gaussian_filter(dp, 0.7); lowp = ndi.gaussian_filter(dp, 9.0); cav = np.clip((dp - lowp) / 0.004, -1, 1.6); gx, gy = np.gradient(hgt, axis=1) * tex, np.gradient(hgt, axis=0) * tex; l = np.sqrt(1 + gx * gx + gy * gy); nx, ny = np.clip(-gx / l, -0.75, 0.75) * 0.75, np.clip(-gy / l, -0.75, 0.75) * 0.75
    soft = ndi.gaussian_filter(al * b['used'], 4.0) / np.maximum(ndi.gaussian_filter(b['used'].astype(F4), 4.0), 1e-3); solid = np.maximum(sm(solid0, solid0 + 0.22, soft), ndi.gaussian_filter(b['over'], 1.2)) * b['used']; miss = 1 - np.clip(al * 1.1, 0, 1); sh = sh * (1 - miss * solid) + 0.42 * miss * solid; ao = ao * (1 - miss * solid) + 0.35 * miss * solid; al = np.maximum(al, solid)          # inside the hair nothing shines through, only the border is loose
    ao = np.clip(0.30 + 0.85 * ndi.gaussian_filter(ao, 0.6), 0, 1) * np.clip(1 - 0.30 * cav, 0.45, 1.1); G = np.clip(sh, 0, 1.4) / 1.4
    # beyond the rim of a chart everything carries on, coverage too: otherwise the smaller mip levels open a slit along every seam
    _, (jy, jx) = ndi.distance_transform_edt(~b['core'], return_indices=True); w = lambda q: q[jy, jx]; al, G, ao, an, nx, ny = w(np.clip(al * 1.08, 0, 1)), w(G), w(ao), w(an), w(nx), w(ny)
    # the direction as a doubled angle: it has no jump, so it can be averaged; written so that it survives the sRGB decoding of this picture
    c2, s2 = (ndi.gaussian_filter(f(2 * an), 0.8) for f in (np.cos, np.sin)); e_ = np.maximum(np.hypot(c2, s2), 1e-3); enc = lambda v: np.where(v < 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)
    A = np.dstack([G, enc(0.5 + 0.5 * c2 / e_), enc(0.5 + 0.5 * s2 / e_), al]); B = np.dstack([0.5 + 0.5 * nx, 0.5 + 0.5 * ny, np.clip(ao, 0, 1), np.clip(sh / 1.4, 0, 1)])
    if wisps: a, c = wisp_strip(); A[:60] = a; B[:60] = c
    return np.clip(A, 0, 1), np.clip(B, 0, 1)
_ws = []
def wisp_strip():
    """Top 60 rows: loose hairs lying along x, root at the left. Three rows of 20 pixels: sparse, medium, dense."""
    if _ws: return _ws[0]
    K = 4; im = Image.new('L', (Z * K, 60 * K), 0); g = Image.new('L', (Z * K, 60 * K), 128); d, e = ImageDraw.Draw(im), ImageDraw.Draw(g); r = np.random.default_rng(8)
    for row, cnt in enumerate((9, 17, 34)):
        c = 10 + 20 * row
        for k in range(cnt):
            t = np.linspace(0, 1, 40); x1 = Z * r.uniform(0.55, 0.995); u = r.uniform(-1, 1); y = c + 8.2 * np.clip(u * (1 - 0.55 * t ** 1.4 * r.uniform(0.2, 1.2)) + 0.16 * np.sin(t * r.uniform(2, 7) + r.uniform(0, 6)), -1, 1); b = int(np.clip(r.normal(135, 34), 60, 235)); w = r.uniform(0.9, 1.7) * K; P = list(zip(t * x1 * K, y * K))
            for i in range(39): q = max(1, int(w * (1 - 0.75 * (i / 39) ** 2))); d.line([P[i], P[i + 1]], fill=255, width=q); e.line([P[i], P[i + 1]], fill=b, width=q + 2)
    dn = lambda i: np.asarray(i).astype(F4).reshape(60, K, Z, K).mean((1, 3)) / 255; a, h = dn(im), dn(g); A = np.dstack([h, np.ones_like(h), np.full_like(h, 0.7354), np.clip(a * 1.1, 0, 1)]); B = np.dstack([np.full_like(a, 0.5), np.full_like(a, 0.5), np.full_like(a, 0.92), h]); _ws.append((A, B)); return A, B
def cards(S, C, pick, width, segs, r, row=(0, 3), lift=0.0012, u1=1.0):
    """A few strips of loose hairs over the hull, along strands of the cut"""
    X = C[pick]; n, m, _ = X.shape; j = np.linspace(0, m - 1, segs + 1).round().astype(int); X = X[:, j]; _, nn, _ = S.near(X.reshape(-1, 3)); nn = nn.reshape(X.shape); o = nz(X - S.c); nn = nz(nn * 0.4 + o * 0.6); T = nz(np.gradient(X, axis=1)); sd = nz(np.cross(T, nn)); a = r.normal(0, 0.45, n)[:, None, None]; sd = sd * np.cos(a) + nn * np.sin(a); t = np.linspace(0, 1, segs + 1); w = (width * r.uniform(0.7, 1.3, n))[:, None] * (0.75 + 0.25 * np.sin(t * pi_)) / 2; X = X + nn * (lift * (0.3 + t))[None, :, None]; Vs = np.stack([X - sd * w[..., None], X + sd * w[..., None]], 2).reshape(-1, 3); Ns = np.repeat(nn.reshape(-1, 3), 2, 0); rw = r.integers(row[0], row[1], n); f = r.random(n) < 0.5
    v0 = (20 * rw + 1.0) / Z; v1 = (20 * rw + 19.0) / Z; v0, v1 = np.where(f, v0, v1), np.where(f, v1, v0); U = np.stack([np.stack([np.broadcast_to(0.004 + 0.992 * u1 * t, (n, segs + 1)), np.broadcast_to(v0[:, None], (n, segs + 1))], -1), np.stack([np.broadcast_to(0.004 + 0.992 * u1 * t, (n, segs + 1)), np.broadcast_to(v1[:, None], (n, segs + 1))], -1)], 2).reshape(-1, 2); b = np.arange(n)[:, None] * 2 * (segs + 1) + np.arange(segs)[None] * 2; b = b.ravel(); Fs = np.vstack([np.column_stack([b, b + 1, b + 3]), np.column_stack([b, b + 3, b + 2])]); return Vs, Ns, U, np.ones((len(Vs), 4)), Fs
CUT = {}
def cut(sex, **k):
    def d(f): CUT[f.__name__] = (f, sex, k); return f
    return d
def zone(X):
    """How much a point belongs to the top, the front, the back, the sides of the head"""
    return dict(top=sm(0.030, 0.072, X[..., 1]), front=sm(-0.01, 0.06, X[..., 2]), back=sm(-0.03, -0.075, X[..., 2]), low=sm(0.0, -0.06, X[..., 1]))
def lens(X, top, front, side, back, nape):
    z = zone(X); lo = side * (1 - z['back']) + (back * (1 - z['low']) + nape * z['low']) * z['back']; return lo * (1 - z['top']) + (top * (1 - z['front']) + front * z['front']) * z['top']
def make(name, tris=(1500, 480, 150), only=None):
    f, sex, k = CUT[name]; S = Head(sex, **k); r = np.random.default_rng(zlib.crc32(name.encode())); d = f(S, r); C, sh = d['C'], d['shade']; V, F = shape(C, S, tris=int(tris[0] * d.get('fine', 1.0)), **d.get('hull', {})); vm, uv, I, tex = unwrap(V, F); V = V[vm]; b = bake(V, I, uv, C, S, r, sh, width=d.get('width', 0.0009), tex=tex, depth=d.get('depth', 0.022)); A, B = finish(b, tex, solid0=d.get('solid', 0.50)); return S, V, I, uv, tex, A, B, d, r
def tint_of(n, r, g=None, locks=0.10, fine=0.17, root=0.72, tip=1.08):
    """Brightness per strand and along it"""
    a = np.clip(r.normal(1.0, fine, n), 0.5, 1.5);
    if g is not None: a = a * np.clip(np.random.default_rng(5).normal(1.0, locks, g.max() + 1), 0.7, 1.3)[g]
    return lambda i, t: a[i] * (root + (1 - root) * sm(0.0, 0.35, t) + (tip - 1) * sm(0.5, 1.0, t))
sgn = lambda x: np.where(x >= 0, 1.0, -1.0)
def pull(S, P, N, at, segs, off):
    """Hair combed tight over the skin towards one point"""
    p = P + N * 0.0006; out = [p.copy()]; X0 = P - S.c
    for j in range(segs):
        t = (j + 1) / segs; _, n, _ = S.near(p); g = at - p; l = np.linalg.norm(g, axis=1, keepdims=True); d = nz(tg(g, n) * 0.93 + g * 0.07); p = p + d * l / (segs - j) * np.where(j < segs - 1, 1.05, 1.0); _, n, h = S.near(p); o = off(t, X0) if callable(off) else off; e = 1 - sm(0.75, 1.0, t) * (l < 0.05); p = p + n * ((o - h)[:, None] * e); out.append(p.copy())
    return np.stack(out, 1)
def hang(S, P, D, L, segs, grav, off=0.016, sway=None):
    """Free hair falling from its starting points"""
    p = P.copy(); d = nz(D); out = [p.copy()]
    for j in range(segs):
        t = (j + 1) / segs; d = nz(d + v3(0, -grav / segs, 0) + (sway(p - S.c, t) if sway else 0)); p = p + d * (L / segs)[:, None]; _, n, h = S.near(p); e = np.minimum(h - off, 0); q = p - n * e[:, None]; p = np.where((e < 0)[:, None], q, p); out.append(p.copy())
    return np.stack(out, 1)
def parted(px, back=0.35, ear=-0.030, wave=None, inward=0.0, face=0.060):
    """Long hair: away from the parting over the head, round the face, then down"""
    def f(p, d, n, t, X0):
        s_ = sgn(X0[:, 0] - px); top_ = sm(0.030, 0.085, p[:, 1]); fr = sm(0.02, 0.07, p[:, 2]); a = v3(s_ * (0.10 + 1.0 * top_), -0.95 + 0.65 * top_, -back * (0.35 + 0.65 * fr) - 1.6 * fr * sm(face, face - 0.03, np.abs(p[:, 0])) * (1 - top_)); a = tg(a, n); b = v3(-np.sign(p[:, 0]) * inward * sm(0.70, 1.0, t), -1.0, -0.06 + inward * 0.5 * sm(0.7, 1.0, t) * np.where(p[:, 2] < 0, 1, -0.4)); k = sm(ear + 0.020, ear - 0.030, p[:, 1])[:, None]; return nz(a) * (1 - k) + b * k
    return f
@cut(1, hair_h=0.057, peak=0.45)
def crop(S, r):
    P, N, h = S.sow(17000, 1); X = P - S.c; z = zone(X); n = len(P); L = lens(X, 0.019, 0.024, 0.0085, 0.009, 0.0045) * r.uniform(0.72, 1.1, n) * (0.45 + 0.55 * sm(0, 0.012, h)); J = r.normal(0, 0.30, (n, 3)); T = z['top'][:, None]; lock = 0.55 * (noise(P, 95, 4, 2) - 0.5)[:, None]
    f = lambda p, d, nn, t, X0: (tg(v3(-0.30 + 6 * lock[:, 0], 0, 1.0), nn) * (0.55 + 0.7 * t) + nn * (0.95 - 0.75 * t)) * T + (tg(v3(0.0, -1.0, 0.10 - 0.5 * z['back']), nn) + nn * 0.32) * (1 - T) + J
    return dict(C=run(S, P, N, L, f, 6, 0.0006, 0.35), shade=tint_of(n, r, None, fine=0.22), hull=dict(blur=1.0, floor=0.7), width=0.0008, fine=0.9)
@cut(1, hair_h=0.058, peak=0.7)
def quiff(S, r):
    G0, GN, gh = S.sow(900, 21); X = G0 - S.c; z = zone(X); L = lens(X, 0.050, 0.064, 0.015, 0.015, 0.006) * (0.5 + 0.5 * sm(0, 0.010, gh)) * r.uniform(0.9, 1.08, len(X)); J = r.normal(0, 0.10, (len(X), 3)); T = z['top'][:, None]; fr = (sm(0.015, 0.075, X[:, 2]) * z['top'])[:, None]
    f = lambda p, d, nn, t, X0: (tg(v3(0.42 + 2.2 * X0[:, 0], 0.0, -1.0), nn) * (0.30 + 1.0 * t) + v3(0, 1, 0) * fr * (1.55 - 1.5 * t) + nn * (0.55 - 0.45 * t)) * T + (tg(v3(0, -0.9, -0.62), nn) + nn * 0.10) * (1 - T) + J
    G = run(S, G0, GN, L, f, 12, lambda t, X0: 0.0012 + 0.008 * t * sm(0.03, 0.07, X0[:, 1]), 0.55); P, N, h = S.sow(17000, 2); C, g = fill(S, G, G0, P, N, r, clump=0.62, sharp=1.1, frizz=0.0014, vary=0.3); return dict(C=C, shade=tint_of(len(P), r, g, locks=0.12), hull=dict(blur=1.0))
@cut(1, hair_h=0.057, peak=0.45)
def sidepart(S, r):
    px = 0.032; G0, GN, gh = S.sow(900, 31); X = G0 - S.c; z = zone(X); L = lens(X, 0.082, 0.088, 0.026, 0.026, 0.008) * (0.45 + 0.55 * sm(0, 0.010, gh)) * r.uniform(0.92, 1.05, len(X)); J = r.normal(0, 0.045, (len(X), 3)); T = z['top'][:, None]; s_ = sgn(X[:, 0] - px); near = np.exp(-(X[:, 0] - px) ** 2 / 0.02 ** 2)
    f = lambda p, d, nn, t, X0: (tg(v3(s_ * 0.95, -0.05, -0.42 + 0.5 * sm(0.04, 0.08, X0[:, 2])), nn) + nn * (0.75 * (1 - t) ** 2 * (0.25 + near))[:, None]) * T + tg(v3(0, -0.85, -0.6), nn) * (1 - T) + J
    G = run(S, G0, GN, L, f, 14, lambda t, X0: 0.0012 + 0.0075 * min(1, t * 3) * sm(0.02, 0.06, X0[:, 1]), 0.5, 0.12); P, N, h = S.sow(17000, 3); C, g = fill(S, G, G0, P, N, r, side=lambda Q: sgn(Q[:, 0] - px) * sm(0.03, 0.05, Q[:, 1]), clump=0.55, sharp=1.2, frizz=0.0009, vary=0.22); return dict(C=C, shade=tint_of(len(P), r, g), hull=dict(blur=1.0))
@cut(1, hair_h=0.060, peak=0.9)
def slick(S, r):
    G0, GN, gh = S.sow(1000, 41); X = G0 - S.c; L = lens(X, 0.105, 0.115, 0.060, 0.042, 0.012) * r.uniform(0.9, 1.05, len(X)); J = r.normal(0, 0.03, (len(X), 3)); fr = sm(0.03, 0.08, X[:, 2]) * sm(0.02, 0.05, X[:, 1])
    f = lambda p, d, nn, t, X0: tg(v3(X0[:, 0] * 1.4, -0.10 - 0.5 * sm(-0.03, -0.09, p[:, 2]), -1.0), nn) + nn * (0.55 * fr * (1 - t) ** 2)[:, None] + J
    G = run(S, G0, GN, L, f, 15, lambda t, X0: 0.0014 + 0.0045 * min(1, t * 2.5), 0.5, 0.25); P, N, h = S.sow(17000, 4); C, g = fill(S, G, G0, P, N, r, clump=0.72, sharp=0.8, frizz=0.0004, vary=0.18); return dict(C=C, shade=tint_of(len(P), r, g, locks=0.14), hull=dict(blur=0.95))
@cut(1, hair_h=0.056, peak=0.15)
def curls(S, r):
    G0, GN, gh = S.sow(900, 51); X = G0 - S.c; L = lens(X, 0.052, 0.050, 0.026, 0.028, 0.012) * (0.55 + 0.45 * sm(0, 0.012, gh)) * r.uniform(0.8, 1.15, len(X)); J = r.normal(0, 0.45, (len(X), 3)); z = zone(X)
    f = lambda p, d, nn, t, X0: nn * (1.0 - 0.75 * t) + tg(v3(2.5 * X0[:, 0], -0.45, 0.15 * z['front'] - 0.25), nn) * (0.30 + 0.75 * t) + J * (1 if t < 0.5 else -0.6)
    G = run(S, G0, GN, L, f, 16, 0.002, 0.45); P, N, h = S.sow(16000, 5); C, g = fill(S, G, G0, P, N, r, clump=0.72, sharp=0.55, frizz=0.0016, vary=0.3, curl=(0.0036, 0.0155, 0.25)); return dict(C=C, shade=tint_of(len(P), r, g, locks=0.15, root=0.6), hull=dict(blur=1.0, floor=0.8), fine=1.5, width=0.0010, solid=0.38, fuzz=0.8)
def kinky(S, r, seed, L, n, rad=0.0021, pitch=0.0068, down=0.0):
    G0, GN, gh = S.sow(520, seed); X = G0 - S.c; l = L(X) * (0.30 + 0.70 * sm(-0.002, 0.022, gh)) * r.uniform(0.93, 1.05, len(X)); J = r.normal(0, 0.16, (len(X), 3)); f = lambda p, d, nn, t, X0: nz(X0 * [1, 1, 1]) * 0.75 + nn * 0.45 + v3(0, -down * t, 0) + J; G = run(S, G0, GN, l, f, 26, 0.001, 0.3); P, N, h = S.sow(n, seed + 1); C, g = fill(S, G, G0, P, N, r, clump=0.55, sharp=0.6, frizz=0.0012, vary=0.12, curl=(rad, pitch, 0.10)); return C, g
@cut(1, hair_h=0.056, peak=0.05)
def afro(S, r): C, g = kinky(S, r, 61, lambda X: lens(X, 0.040, 0.036, 0.026, 0.032, 0.018), 15000); return dict(C=C, shade=tint_of(len(C), r, g, locks=0.10, fine=0.25, root=0.5), hull=dict(blur=1.25), width=0.0010, fine=1.35, solid=0.30, wisps=1.6, fuzz=1.0)
@cut(1, hair_h=0.078, peak=-0.6)
def thinning(S, r):
    dn = lambda X: 1 - 0.93 * sm(0.045, 0.072, X[:, 1]); P, N, h = S.sow(12000, 7, dn, -0.004, 0.016); X = P - S.c; z = zone(X); n = len(P); L = lens(X, 0.016, 0.014, 0.020, 0.018, 0.008) * r.uniform(0.7, 1.1, n); J = r.normal(0, 0.12, (n, 3)); f = lambda p, d, nn, t, X0: tg(v3(3 * X0[:, 0] * z['top'], -1.0 + 0.9 * z['top'], -0.55), nn) + nn * 0.12 + J; return dict(C=run(S, P, N, L, f, 7, 0.0008, 0.4), shade=tint_of(n, r, None, fine=0.2), hull=dict(blur=0.95, floor=1.5), width=0.0008)
def tied(S, r, at, n, seed, off, loose=0.0, dark=0.35):
    """Everything combed back into one point; -> strands, locks"""
    G0, GN, gh = S.sow(700, seed); G = pull(S, G0, GN, at, 16, lambda t, X0: (off[0] + (off[1] - off[0]) * sm(-0.02, 0.09, X0[:, 1])) * min(1, 0.25 + t * 2.4) + loose * np.sin(min(t, 0.8) * 3.9) * sm(0.02, 0.09, X0[:, 2])); P, N, h = S.sow(n, seed + 1); return fill(S, G, G0, P, N, r, clump=0.55, sharp=0.6, frizz=0.0005, vary=0.0, clump2=None)
def bunch(S, r, at, ax, n, k, L, segs, grav, spread, tie, back, sway=None, off=0.018, curl=None, clump=0.6, frizz=0.002):
    """A tail: guides start on a small disc and open up"""
    e1 = nz(np.cross(ax, (1.0, 0, 0))); e2 = np.cross(ax, e1); q = np.sqrt(r.random(k)); a = r.uniform(0, 6.28, k); o = e1 * (q * np.cos(a))[:, None] + e2 * (q * np.sin(a))[:, None]; G = hang(S, at + o * tie, ax * back[0] + v3(0, back[1], 0) + o * 0.25, np.full(k, L) * r.uniform(0.86, 1.04, k), segs, grav, off, sway); t = np.linspace(0, 1, segs + 1); G = G + o[:, None] * (spread * np.sin(np.minimum(t * 1.5, 1) * pi_ * 0.62) * (1 - 0.35 * t ** 2))[None, :, None]; q = np.sqrt(r.random(n)); a = r.uniform(0, 6.28, n); o2 = e1 * (q * np.cos(a))[:, None] + e2 * (q * np.sin(a))[:, None]; P = at + o2 * tie; T = cKDTree(o); _, g = T.query(o2, k=3); g = g[:, 0]; ln = r.uniform(0.74, 1.0, n); m = segs + 1; s_ = np.linspace(0, 1, m)[None] * ln[:, None] * (m - 1); i = np.minimum(s_.astype(int), m - 2); f = (s_ - i)[..., None]; ii = g[:, None]; C = G[ii, i] * (1 - f) + G[ii, i + 1] * f; w = np.linalg.norm(o2 - o[g], axis=1); C = C + (o2 - o[g])[:, None] * ((tie + spread * np.sin(np.minimum(t * 1.5, 1) * pi_ * 0.62)) * (1 - clump * t))[None, :, None]
    for c in range(3): C = C + r.standard_normal((n, 1, 3)) * (np.sin(t[None] * r.uniform(2, 9, (n, 1)) + r.uniform(0, 6, (n, 1))) * t[None])[..., None] * frizz
    return C, g
def pad(C, m): i = np.linspace(0, C.shape[1] - 1, m); a = np.minimum(i.astype(int), C.shape[1] - 2); f = (i - a)[None, :, None]; return C[:, a] * (1 - f) + C[:, a + 1] * f
@cut(0, hair_h=0.056, peak=0.45)
def pony(S, r):
    ax = nz(np.array([0, 0.30, -0.95])); at = S.c + on_scalp(S, ax, 0.012); C1, g1 = tied(S, r, at, 15000, 81, (0.0025, 0.0065), 0.003); C2, g2 = bunch(S, r, at + ax * 0.002, ax, 6500, 90, 0.25, 20, 5.0, 0.017, 0.0105, (0.62, 0.05)); m = 21; C = np.concatenate([pad(C1, m), C2]); n1 = len(C1); s1 = tint_of(n1, r, g1, tip=1.0); s2 = tint_of(len(C2), r, g2, locks=0.12, root=1.0); band = lambda i, t: np.where(i < n1, s1(np.minimum(i, n1 - 1), t), s2(np.maximum(i - n1, 0), t) * np.where(t < 0.045, 0.16, 1.0)); return dict(C=C, shade=band, hull=dict(blur=0.95), fine=1.15, wisp=8)
@cut(0, hair_h=0.055, peak=0.4)
def bun(S, r):
    ax = nz(np.array([0, 0.72, -0.72])); at = S.c + on_scalp(S, ax, 0.012); C1, g1 = tied(S, r, at, 15000, 101, (0.0025, 0.0060), 0.004); n = 6500; m = 24; e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1); c = at + ax * 0.018; k = 46; gi = r.integers(0, k, n); g = np.random.default_rng(9); a0 = g.uniform(0, 6.28, k)[gi] + r.normal(0, 0.10, n); la = g.uniform(-0.9, 1.15, k)[gi] + r.normal(0, 0.09, n); tr = g.uniform(1.5, 3.2, k)[gi]; wob = g.uniform(-0.5, 0.5, k)[gi]; t = np.linspace(0, 1, m); a = a0[:, None] + tr[:, None] * t; b = la[:, None] + wob[:, None] * np.sin(t * 3); R_ = 0.031 + r.normal(0, 0.0012, n)[:, None] + 0.0035 * np.sin(gi * 2.1)[:, None]; C2 = c + (e1 * (np.cos(a) * np.cos(b))[..., None] + e2 * (np.sin(a) * np.cos(b))[..., None]) * R_[..., None] * 1.12 + ax * (np.sin(b) * R_ * 0.88)[..., None]; C = np.concatenate([pad(C1, m), C2]); n1 = len(C1); s1 = tint_of(n1, r, g1, tip=1.0); s2 = tint_of(n, r, gi, locks=0.16, root=1.0); return dict(C=C, shade=lambda i, t: np.where(i < n1, s1(np.minimum(i, n1 - 1), t), s2(np.maximum(i - n1, 0), t)), hull=dict(blur=0.95), fine=1.05, wisp=8)
def curtain_(S, r, seed, y1, px, off, back, inward=0.0, curl=None, n=17000, clump=0.55, frizz=0.0014, vary=0.14, body=0.018, layers=0.05, face=0.062, m=24):
    G0, GN, gh = S.sow(800, seed); X = G0 - S.c; yy = X[:, 1]; L = np.maximum(yy - y1, 0.05) + 0.055 * sm(0.0, 0.09, yy); L *= r.uniform(1 - layers, 1.02, len(X)); J = r.normal(0, 0.03, (len(X), 3)); fd = parted(px, back, inward=inward, face=face); f = lambda p, d, nn, t, X0: fd(p, d, nn, t, X0) + J + nn * (0.35 * (1 - t) ** 4 * np.exp(-(X0[:, 0] - px) ** 2 / 0.03 ** 2))[:, None]
    def of(t, X0): return off[0] + (off[1] - off[0]) * min(1, t * 3.0) + 0
    def cl(t, X0): return 0.0
    P0 = G0 + GN * 0.0006; p = P0.copy(); d = GN.copy(); out = [p.copy()]
    for j in range(m):
        t = (j + 1) / m; _, nn, _ = S.near(p); w = nz(f(p - S.c, d, nn, t, X)); d = nz(d * 0.45 + w * 0.55); q = p + d * (L / m)[:, None]; _, nn, h = S.near(q); up = sm(-0.045, -0.015, q[:, 1] - S.c[1]); o = of(t, X) * up + body * (1 - up); e = h - o; q = q - nn * np.where(e < 0, e, e * 0.35 * up)[:, None]; d = nz(q - p); p = q; out.append(p.copy())
    G = np.stack(out, 1); P, N, h = S.sow(n, seed + 1); sd = lambda Q: sgn(Q[:, 0] - px) * sm(0.02, 0.05, Q[:, 1]); return fill(S, G, G0, P, N, r, side=sd, clump=clump, sharp=1.0, frizz=frizz, vary=vary, off=0.0015, curl=curl)
@cut(0, hair_h=0.055, peak=0.35)
def bob(S, r): C, g = curtain_(S, r, 111, -0.112, -0.024, (0.003, 0.0125), 0.45, inward=0.75, body=0.014, frizz=0.0010); return dict(C=C, shade=tint_of(len(C), r, g, locks=0.09), hull=dict(blur=1.1, tight=False), fine=1.1, depth=0.018)
@cut(0, hair_h=0.055, peak=0.35)
def long(S, r): C, g = curtain_(S, r, 121, -0.285, 0.018, (0.003, 0.0120), 0.50, curl=(0.0030, 0.16, 0.5), body=0.022, vary=0.16, layers=0.10); return dict(C=C, shade=tint_of(len(C), r, g, locks=0.10), hull=dict(blur=1.15, tight=False), fine=1.35, depth=0.018)
@cut(0, hair_h=0.054, peak=0.25)
def waves(S, r): C, g = curtain_(S, r, 131, -0.190, -0.020, (0.004, 0.0175), 0.42, curl=(0.0085, 0.085, 0.45), body=0.024, vary=0.22, clump=0.78, frizz=0.0024, layers=0.12); return dict(C=C, shade=tint_of(len(C), r, g, locks=0.16), hull=dict(blur=1.1, floor=0.85, tight=False), fine=1.45, depth=0.020)
@cut(0, hair_h=0.054, peak=0.2)
def puff(S, r): C, g = kinky(S, r, 141, lambda X: lens(X, 0.062, 0.050, 0.056, 0.064, 0.040), 17000, 0.0030, 0.0095, 0.25); return dict(C=C, shade=tint_of(len(C), r, g, locks=0.13, fine=0.25, root=0.45), hull=dict(blur=1.3), width=0.0011, fine=1.6, solid=0.28, wisps=1.6, fuzz=1.0)
@cut(0, hair_h=0.055, peak=0.35)
def pixie(S, r):
    G0, GN, gh = S.sow(850, 151); X = G0 - S.c; z = zone(X); L = lens(X, 0.060, 0.074, 0.036, 0.036, 0.020) * (0.6 + 0.4 * sm(0, 0.012, gh)) * r.uniform(0.85, 1.08, len(X)); J = r.normal(0, 0.09, (len(X), 3)); T = z['top'][:, None]
    f = lambda p, d, nn, t, X0: (tg(v3(-0.95 - 1.0 * X0[:, 0], -0.10, 0.55 * z['front'] - 0.35), nn) + nn * 0.42 * (1 - t) ** 2) * T + (tg(v3(0.0, -1.0, -0.42), nn) + nn * 0.10) * (1 - T) + J
    G = run(S, G0, GN, L, f, 13, lambda t, X0: 0.0015 + 0.0075 * min(1, t * 2.5), 0.5, 0.06); P, N, h = S.sow(17000, 15); C, g = fill(S, G, G0, P, N, r, clump=0.68, sharp=0.9, frizz=0.0014, vary=0.28); return dict(C=C, shade=tint_of(len(P), r, g, locks=0.13), hull=dict(blur=1.0), fine=1.05)
@cut(1, hair_h=0.057, peak=0.45)
def under_m(S, r):
    """What shows below a cap: sides and nape"""
    dn = lambda X: sm(0.052, 0.040, X[:, 1]); P, N, h = S.sow(12000, 171, dn); X = P - S.c; z = zone(X); n = len(P); L = lens(X, 0.008, 0.008, 0.012, 0.013, 0.006) * r.uniform(0.72, 1.1, n) * (0.45 + 0.55 * sm(0, 0.012, h)); J = r.normal(0, 0.22, (n, 3)); f = lambda p, d, nn, t, X0: tg(v3(0.0, -1.0, -0.45), nn) + nn * 0.22 + J; return dict(C=run(S, P, N, L, f, 6, 0.0006, 0.35), shade=tint_of(n, r, None, fine=0.2), hull=dict(blur=0.95, floor=0.8), width=0.0008, fine=0.55, wisps=0.5)
@cut(0, hair_h=0.055, peak=0.35)
def under_f(S, r):
    C, g = curtain_(S, r, 181, -0.165, -0.02, (0.0015, 0.0035), 0.42, inward=0.25, body=0.016, frizz=0.0012); return dict(C=C, shade=tint_of(len(C), r, g, locks=0.10), hull=dict(blur=1.05), fine=0.95, depth=0.018)
def write(name):
    import time
    t0 = time.time(); S, V, I, uv, tex, A, B, d, r = make(name); f, sex, k = CUT[name]; N = H.vnormals(V, I); nk = H.joint(S.V, 'joint-neck')[1]; fr = d.get('fine', 1.0); sm_ = np.zeros(len(V), bool); q = np.round(V, 6); _, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True); sm_ = cnt[inv.ravel()] > 1
    acc = np.zeros((inv.max() + 1, 3)); np.add.at(acc, inv.ravel(), N); N = nz(acc[inv.ravel()]); red = H.reduce(V, I, int(520 * fr), None, None, sm_, (int(170 * fr),)); L = []; al = ndi.gaussian_filter(np.asarray(A[..., 3]), 2.0)
    def wt(P): w = np.zeros((len(P), len(H.BONES))); b = sm(nk + 0.03, nk - 0.10, P[:, 1]) * 0.75; w[:, BI['head']] = 1 - b; w[:, BI['spine3']] = b; return w
    for i, F in enumerate((I, red[0], red[1])):
        G = [rows(V, N, uv, HAIR, KHAIR + 0.4 * d.get('fuzz', 0.0), wt(V), F, np.column_stack([np.ones((len(V), 3)), np.ones(len(V))]))]
        if i == 0 and d.get('wisp', 1):
            C = d['C']; n = len(C); ln = np.linalg.norm(np.diff(C, axis=1), axis=2).sum(1); pk = r.choice(n, min(int(70 * d.get('wisps', 1.0)), n), replace=False, p=ln / ln.sum()); g = cards(S, C, pk, 0.010 if ln.mean() > 0.03 else 0.007, 5 if ln.mean() > 0.05 else 3, r, (0, 2)); G.append(rows(g[0], g[1], g[2], HAIR, KHAIR, wt(g[0]), g[4], g[3]))
            _, iq = S.tree.query(C[:, 0], workers=2); hl = S.Qh[iq]; e_ = np.nonzero((hl < 0.007) & (C[:, 0, 2] > H.joint(S.V, 'joint-l-eye')[2] - 0.055) & (C[:, 0, 1] > H.joint(S.V, 'joint-l-eye')[1] + 0.01))[0]
            if len(e_) > 60: pk = r.choice(e_, int(54 * d.get('edge', 1.0)), replace=False); g = cards(S, C, pk, 0.0085, 3, r, (0, 2), 0.0004); G.append(rows(g[0], g[1], g[2], HAIR, KHAIR, wt(g[0]), g[4], g[3]))
        L.append(dict(hair=join(G)))
    write_part('hair_' + name, L, A, B, dict(kind='hair', sex=sex)); print(name, [len(l['hair']['I']) for l in L], 'strands', len(d['C']), 'px/m', int(tex * Z) if tex < 50 else int(tex), round(time.time() - t0, 1), 's', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or CUT: write(n)
