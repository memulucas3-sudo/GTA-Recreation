"""A big texture sheet painted in space: every texel knows its place, normal and directions on the garment. Relief in metres, wear, threads, metal; photographs for cloth and folds."""
from herolib import *
class Canvas:
    def __init__(s, M, size, dens):
        """M: all pieces laid out on the sheet; dens: tag -> metres per texel"""
        s.M, s.size = M, size; vi, ui, F = M.corners(); U = M.U[ui] / size; N = M.N(); T, B = H.tangents(M.P[vi], F, U); im, s.cov = H.raster(U, F, np.hstack([M.P[vi], N[vi], T, B]), (size, size), 8); s.p, s.n, s.t, s.b = im[..., :3], nz(im[..., 3:6]), im[..., 6:9], im[..., 9:12]; tg, _ = texel(M, size, np.repeat(M.tag[:, None], 3, 1)[..., None].astype(float)); s.tag = np.where(tg[..., 0] > 0, np.round(tg[..., 0]).astype(int), -1); s.any = s.tag >= 0; s.px = np.full((size, size), 0.00075, 'f4'); s.r = np.random.default_rng(5)
        for t, d in dens.items(): s.px[s.tag == t] = d
        z = lambda: np.zeros((size, size), 'f4'); s.h, s.ax, s.ay, s.w, s.th, s.metal, s.ao = z(), z(), z(), z(), z(), z(), z() + 1; s.ro = z() + 0.88; s.thc = np.zeros((size, size, 3), 'f4'); s.col = np.zeros((size, size, 3), 'f4')
        s.uv = np.stack(np.meshgrid(np.arange(size) + 0.5, np.arange(size) + 0.5), -1).astype('f4')
    def on(s, *t): return np.isin(s.tag, t)
    def noise(s, *ss, seed=1): return grain((s.size, s.size), seed, *ss)
    def photo_normals(s, mask, old, pic, k=1.0, blur=0.0):
        """folds of a photographed garment: old = its texture place per triangle corner (0..1, v down), green up"""
        M = s.M; g = mask; T_, B_ = [], []; o, _ = texel(M, s.size, old); P, F = M.P, M.F; e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; d1, d2 = old[:, 1] - old[:, 0], old[:, 2] - old[:, 0]; r = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; r = np.where(np.abs(r) < 1e-12, 1e-12, r)[:, None]; t = nz((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r); b = nz((e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r); key, inv = np.unique(np.column_stack([F.ravel(), np.round(old.reshape(-1, 2) * 8192).astype(int)]), axis=0, return_inverse=True); inv = np.asarray(inv).ravel(); t2, b2 = np.zeros((len(key), 3)), np.zeros((len(key), 3))
        for c in range(3): np.add.at(t2, inv.reshape(-1, 3)[:, c], t); np.add.at(b2, inv.reshape(-1, 3)[:, c], b)
        tb, _ = texel(M, s.size, np.concatenate([nz(t2)[inv].reshape(-1, 3, 3), nz(b2)[inv].reshape(-1, 3, 3)], -1)); y, x = np.where(g); pic = pic if not blur else np.dstack([gaussian_filter(pic[..., i], blur) for i in range(3)]); q = bil(pic, o[y, x, 0] * pic.shape[1], o[y, x, 1] * pic.shape[0]) * 2 - 1; n = q[:, :1] * tb[y, x, :3] - q[:, 1:2] * tb[y, x, 3:6] + np.clip(q[:, 2:3], 0.25, 1) * s.n[y, x]; w = np.clip((n * s.n[y, x]).sum(1), 0.2, None); s.ax[y, x] += k * (n * s.t[y, x]).sum(1) / w; s.ay[y, x] += k * (n * s.b[y, x]).sum(1) / w; s.old = o; return o
    def calm(s, mask, sg, rest, top):
        """thin scratches disappear from the photographed folds, extreme slopes are limited"""
        from scipy.ndimage import binary_dilation, label, sum as nsum
        e = np.zeros((s.size, s.size), 'f4')
        for a in (s.ax, s.ay): e = np.maximum(e, np.abs(a - gaussian_filter(a, sg)))
        bad = binary_dilation((e > 0.20) & mask, iterations=7); ok = (mask & ~bad).astype('f4'); den_ = gaussian_filter(ok, 7) + 1e-4; sf = gaussian_filter(bad.astype('f4'), 2.0); sf = np.clip(sf * 1.6, 0, 1)
        for a in (s.ax, s.ay): q = gaussian_filter(a * ok, 7) / den_; a[mask] = (a * (1 - sf) + q * sf)[mask]
        for a in (s.ax, s.ay): g = gaussian_filter(a, sg); q = np.clip(g + np.clip(a - g, -rest, rest), -top, top); a[mask] = q[mask]
    def folds(s, mask, hi=14, lo=0.8):
        """height of the photographed folds in metres, without the slow slopes"""
        h = slope_to_height(-s.ax * mask * s.px, -s.ay * mask * s.px, mask.astype('f4')); h = fillout(h, mask, 6); return (gaussian_filter(h, lo) - gaussian_filter(h, hi)) * mask
    def along(s, u, step, seed, soft=1.0): r = np.random.default_rng(seed); n = int(u.max() / step) + 4 if len(u) else 4; v = gaussian_filter(r.standard_normal(n), soft); v = v / max(v.std(), 1e-6); return np.interp(u / step, np.arange(n), v)
    def stitch(s, pts, off=0.0, mask=None, col='#b07a3a', L=0.0035, wide=0.0011, k=1.0, curve=None, seed=3):
        """a row of stitches beside a line on the cloth"""
        c = curve or Curve(pts); y, x, a, u, _ = c.at(s, 0.006 + abs(off), mask); d = np.abs(a - off); px = s.px[y, x]; ac = np.clip((wide / 2 + px * 0.55 - d) / px, 0, 1); f = (u / L) % 1.0; fl = np.clip((0.40 - np.abs(f - 0.5)) * L / px * 1.0 + 0.35, 0, 1); q = ac * fl * k; s.h[y, x] += (0.00042 * q - 0.00030 * np.exp(-(d / 0.0014) ** 2)).astype('f4'); m = q > s.th[y, x]; c3 = hexl(col) * (1 + 0.16 * s.along(u, L, seed, 0.6))[:, None]; s.th[y[m], x[m]] = q[m]; s.thc[y[m], x[m]] = c3[m]; s.w[y, x] -= (0.18 * np.exp(-(d / 0.0016) ** 2) * (1 - q)).astype('f4')
    def felled(s, pts, wide=0.0092, rows=(-0.0030, 0.0030), h=0.00085, mask=None, wear=0.55, col='#b07a3a', seed=1, side=1):
        """flat-felled denim seam: a raised strip with two rows of stitches, puckered and worn on its edges"""
        c = Curve(pts); y, x, a, u, _ = c.at(s, 0.030, mask); q = wide / 2; px = s.px[y, x]; flat = np.clip((q - np.abs(a)) / (px * 1.6) + 0.5, 0, 1); n1, n2 = s.along(u, 0.0045, seed, 0.8), s.along(u, 0.0045, seed + 50, 0.8); near = np.exp(-np.clip(np.abs(a) - q, 0, 1) / 0.0075); puck = 0.00030 * (n1 * (a > 0) + n2 * (a < 0)) * near * np.clip(np.abs(a) / q, 0, 1); s.h[y, x] += (h * flat + puck).astype('f4'); ed = np.exp(-((np.abs(a) - q * 0.92) / 0.0010) ** 2); lo = np.exp(-(((a * side) - q - 0.0011) / 0.0011) ** 2); s.w[y, x] += (wear * ed * (0.75 + 0.5 * n1) * flat + 0.13 * flat + 0.26 * np.where(a > 0, n1, n2) * near * (1 - flat) - 0.75 * lo).astype('f4')
        for i, r in enumerate(rows or ()): s.stitch(None, r, mask, col, curve=c, seed=seed + i)
    def seam(s, pts, mask=None, deep=0.0007, wear=0.3, seed=1):
        """plain seam: a groove with puckers"""
        c = Curve(pts); y, x, a, u, _ = c.at(s, 0.022, mask); n1, n2 = s.along(u, 0.005, seed, 0.8), s.along(u, 0.005, seed + 50, 0.8); n = np.where(a > 0, n1, n2); near = np.exp(-np.abs(a) / 0.008); g = np.exp(-(a / 0.0011) ** 2); s.h[y, x] += (-deep * g + 0.00028 * n * near * (1 - g)).astype('f4'); s.w[y, x] += (0.24 * n * near * (1 - g) + wear * np.exp(-((np.abs(a) - 0.0028) / 0.0012) ** 2) * (0.7 + 0.5 * n) - 0.8 * g).astype('f4')
    def fold(s, pts, wide, high, mask=None, skew=0.35, seed=1):
        """one soft fold of thin cloth along a line: a crest that fades at both ends, with the steeper side towards +across"""
        c = Curve(pts); R_ = wide * 5.0; y, x, a, u, _ = c.at(s, R_, mask); t = np.clip(u / c.L, 0, 1); q = np.sin(np.pi * t) ** 0.65 * (1 + 0.25 * s.along(u, 0.030, seed, 1.0)); w = wide * (0.75 + 0.5 * np.sin(np.pi * t)) * np.where(a > 0, 1 - skew, 1 + skew); s.h[y, x] += (high * q * (np.exp(-(a / w) ** 2) - 0.45 * np.exp(-((a - 1.7 * w * np.sign(a)) / (w * 0.9)) ** 2)) * sm(1.0, 0.60, np.abs(a) / R_)).astype('f4')
    def rubbed(s, pts, k=0.7, wide=0.0035, mask=None, seed=1, ropes=0.5):
        """bleached rim where cloth is folded over an edge, with the slanting ropes of a hem"""
        c = Curve(pts); y, x, a, u, _ = c.at(s, wide * 3, mask); n = s.along(u, 0.004, seed, 0.9); rope = np.sin(2 * np.pi * (u + 0.7 * a) / 0.0072 + 0.8 * n); s.w[y, x] += (k * np.exp(-(a / wide) ** 2) * np.clip(0.65 + 0.32 * n + 0.28 * ropes * rope, 0, 1.6)).astype('f4'); s.h[y, x] += (0.00018 * ropes * rope * np.exp(-(a / (wide * 1.4)) ** 2)).astype('f4')
    def blob(s, c, r, k, mask=None):
        """soft patch of wear (metres) around a place"""
        d = ((s.p - np.asarray(c)) ** 2).sum(-1) / np.asarray(r) ** 2 if np.ndim(r) == 0 else (((s.p - np.asarray(c)) / np.asarray(r)) ** 2).sum(-1); q = k * np.exp(-d); s.w += (q if mask is None else q * mask).astype('f4')
    def occlude(s, solids, rays=48, step=3, reach=(0.035, 0.22), mix=(0.5, 0.5), seed=0):
        """light that reaches each place: rays against the assembled figure"""
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        sc = rs.EmbreeScene(); V = np.vstack([m.P[m.F].reshape(-1, 3, 3) for m in solids]).astype('f4'); TriangleMesh(sc, V); m = np.zeros_like(s.any); m[step // 2::step, step // 2::step] = True; y, x = np.where(m & s.any); P, N = s.p[y, x], s.n[y, x]; g = np.random.default_rng(seed).standard_normal((rays, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); o = np.zeros(len(P), 'f4')
        for k, w in zip(reach, mix):
            occ = np.zeros(len(P), 'f4')
            for d in g: D = nz(N + d * 0.985); hit = sc.run((P + N * 0.0016).astype('f4'), D.astype('f4'), np.full(len(P), k, 'f4'), query='OCCLUDED'); occ += (np.asarray(hit) != -1) if np.asarray(hit).dtype.kind == 'i' else np.asarray(hit).astype('f4')
            o += w * (1 - occ / rays)
        g2 = np.zeros(((s.size + step - 1) // step,) * 2, 'f4'); c2 = np.zeros_like(g2); g2[y // step, x // step] = o; c2[y // step, x // step] = 1; k = gaussian_filter(c2, 0.8) + 1e-4; q = gaussian_filter(g2 * c2, 0.8) / k; from scipy.ndimage import distance_transform_edt; _, (iy, ix) = distance_transform_edt(c2 < 0.5, return_indices=True); q = np.where(c2 > 0.5, q, q[iy, ix]); s.ao = np.asarray(Image.fromarray(q).resize((g2.shape[1] * step, g2.shape[0] * step), Image.BILINEAR))[:s.size, :s.size].astype('f4'); return o.mean()
    def normal(s, k=1.0):
        gy, gx = np.gradient(s.h); x, y = s.ax * k - gx / s.px, s.ay * k - gy / s.px; l = np.sqrt(1 + x * x + y * y); return (x / l).astype('f4'), (y / l).astype('f4')
    def cavity(s, *sg):
        """how deep a place lies below its surroundings (metres), from the painted relief"""
        o = 0
        for g, w in sg: o = o + w * (gaussian_filter(s.h, g) - s.h)
        return o
def grain(shape, seed, *ss):
    r = np.random.default_rng(seed); o = 0
    for s, k in ss: q = gaussian_filter(r.standard_normal(shape).astype('f4'), s, mode='wrap'); o = o + k * q / q.std()
    return o
_ph = {}
def tile(name, mm, px, crop=None):
    """photograph of cloth as brightness ratio (mean 1) at px metres per texel; mm = real width of the picture"""
    k = (name, px)
    if k not in _ph: im = Image.open(PH + name + '_diff.jpg').convert('RGB'); im = im if crop is None else im.crop(crop); n = max(8, int(round(mm / 1000 * im.width / Image.open(PH + name + '_diff.jpg').width / px))); c = lin(np.asarray(im.resize((n, int(n * im.height / im.width)), Image.LANCZOS)).astype('f4') / 255); l = lum(c); _ph[k] = (l / l.mean()).astype('f4')
    return _ph[k]
def lay(t, uv, turn=False, mirror=True):
    """repeats a tile over the sheet, mirrored so that no edge shows"""
    h, w = t.shape; x, y = (uv[..., 1], uv[..., 0]) if turn else (uv[..., 0], uv[..., 1]); x, y = np.floor(x).astype(int), np.floor(y).astype(int)
    if mirror: x = np.abs((x % (2 * w)) - w) % w; y = np.abs((y % (2 * h)) - h) % h
    else: x %= w; y %= h
    return t[y, x]
_pal = None
def denim(L):
    """brightness -> colour of indigo denim, from raw to worn white (taken from a photograph)"""
    global _pal
    if _pal is None: _pal = darkdenim()
    q, t = _pal; o = np.stack([np.interp(L * 1.7, q, t[:, i]) for i in range(3)], -1); return (np.clip(L, 0.004, 0.75)[..., None] * o).astype('f4')
