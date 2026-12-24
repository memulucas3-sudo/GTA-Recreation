"""Hair for Port Maren's people: strand cards grown over the scalp by a direction field, on top of a solid under-cap."""
from heads import *
from PIL import ImageDraw
from mathutils.bvhtree import BVHTree; from mathutils import Vector
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def strand_tex():
    """512²: columns 0-128 full lock, 128-256 wispy lock, 256-384 curls, 384-512 dense strands without gaps (tiles sideways). v runs root to tip."""
    S = 4; n = Z * S; r = np.random.default_rng(5); A = np.zeros((n, n), 'f4'); Lm = np.zeros((n, n), 'f4'); im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); al = Image.new('L', (n, n), 0); da = ImageDraw.Draw(al)
    def lock(x0, x1, cnt, wav, w, end, fr=0.0, tip=0.35, amp=None):
        c, h = (x0 + x1) / 2, (x1 - x0) / 2 * 0.94
        for k in range(cnt):
            u = r.uniform(-1, 1); e = end[0] + (end[1] - end[0]) * r.random() ** 0.7; m = 46; t0 = r.uniform(0, 0.09); t = np.linspace(t0, e, m); ph = r.uniform(0, 6.28); sp = u * (1 - tip * (t / max(e, 0.1)) ** 1.6) * (0.85 + 0.15 * np.sin(t * 5 + ph)); x = c + h * np.clip(sp + (amp or 0.05) * np.sin(t * wav + ph + u * 2), -1, 1); g = int(np.clip(r.normal(150, 42) * (0.75 + 0.35 * k / cnt), 40, 255)); P = [(a * S, b * n) for a, b in zip(x, t)]; ww = w * S * r.uniform(0.6, 1.3)
            for i in range(m - 1): q = max(1, int(ww * (1 - 0.86 * (i / m) ** 1.7) * min(1.0, 0.35 + i / 6))); d.line([P[i], P[i + 1]], fill=g, width=q); da.line([P[i], P[i + 1]], fill=255, width=q)
    lock(3, 125, 150, 4, 2.3, (0.42, 0.995), tip=0.5); lock(131, 253, 60, 5, 1.8, (0.40, 0.99), tip=0.6); lock(259, 381, 125, 46, 2.2, (0.42, 0.99), amp=0.17)
    for k in range(560):
        x = r.uniform(384, 512); ph = r.uniform(0, 6.28); t = np.linspace(-0.02, 1.02, 40); X = x + 3.0 * np.sin(t * 6 + ph); g = int(np.clip(r.normal(140, 45), 40, 255)); 
        for o in (-128, 0, 128):
            P = [(min(max(a + o, 384), 512) * S, b * n) for a, b in zip(X, t)]; d.line(P, fill=g, width=int(r.uniform(5, 13)))
    da.rectangle([384 * S, 0, n, n], fill=255); dn = lambda i: np.asarray(i).astype('f4').reshape(Z, S, Z, S).mean((1, 3)) / 255; g, a = dn(im), dn(al); g = np.where(a > 0.02, g / np.maximum(a, 0.02), 0.5); g = np.clip(g, 0, 1); f = gaussian_filter(a, (0.3, 0.3)); from scipy.ndimage import distance_transform_edt; dist, (iy, ix) = distance_transform_edt(a < 0.3, return_indices=True); g = g[iy, ix]
    v = np.linspace(0, 1, Z)[:, None]; A = np.dstack([g, g, g, np.clip(f * 1.15, 0, 1)]); gx = np.gradient(gaussian_filter(g, 0.7), axis=1); B = np.dstack([np.clip(0.5 - gx * 1.6, 0, 1), np.full((Z, Z), 0.5), np.clip(0.55 + 0.45 * sm(0.0, 0.30, v) * np.ones((1, Z)), 0, 1) * (0.72 + 0.28 * g), np.full((Z, Z), 0.55)]); return A, B
LOCK, WISP, CURL, DENSE = (0.004, 0.246), (0.254, 0.496), (0.504, 0.746), (0.752, 0.998)
class Scalp:
    def __init__(s, sex, hair_h=0.058, peak=0.5):
        s.sex = sex; s.V = V = REF[int(sex > 0.5)](); F, _ = H.tris(BG['body']); s.NB = H.vnormals(V, F); s.k = dict(hair_h=hair_h, peak=peak, round=sex < 0.5); y0 = H.joint(V, 'joint-neck')[1]; m = (V[F][:, :, 1].min(1) > y0 - 0.25) & (np.abs(V[F][:, :, 0]).max(1) < 0.26); s.F = F[m]; s.bvh = BVHTree.FromPolygons(V.tolist(), s.F.tolist()); s.hl = hairline(V, V, s.NB, s.k); s.el = H.joint(V, 'joint-l-eye'); s.top = V[H.idx('body'), 1].max(); s.c = np.array([0, s.el[1] + 0.028, s.el[2] - 0.092])
        ears = np.zeros(len(V), bool); topo_ = cache('topo', topo); ears[topo_['v'][topo_['ear']]] = True; W = H.weights(); hd = W[:, BI['head']] > 0.4; f = s.F; s.SF = f[(s.hl[f].min(1) > 0.001) & (~ears[f]).all(1) & hd[f].all(1)]
    def roots(s, n, seed, hmin=0.002, where=None):
        r = np.random.default_rng(seed); A = s.V[s.SF]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); c = r.choice(len(A), n * 14, p=ar / ar.sum()); u, v = r.random((2, len(c))); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; b = np.column_stack([1 - u - v, u, v]); P = (A[c] * b[:, :, None]).sum(1); N = nz((s.NB[s.SF[c]] * b[:, :, None]).sum(1)); h = hairline(s.V, P, N, s.k); k = h > hmin
        if where is not None: k &= where(P - s.c)
        P, N, h = P[k], N[k], h[k]
        if len(P) == 0: return P, N, h
        keep = [int(r.integers(len(P)))]; D_ = np.linalg.norm(P - P[keep[0]], axis=1)
        while len(keep) < min(n, len(P)): i = int(D_.argmax()); keep.append(i); D_ = np.minimum(D_, np.linalg.norm(P - P[i], axis=1))
        return P[keep], N[keep], h[keep]
    def push(s, p, off):
        """Keep a point at least `off` outside the head. -> point, surface normal there"""
        co, n, i, d = s.bvh.find_nearest(Vector(p)); co, n = np.array(co), np.array(n); v = p - co; sd = np.linalg.norm(v) * (1 if v @ n > 0 else -1); return (co + (nz(v) if sd > 0.004 else n) * off if sd < off else p), n
def _stick(s, p, off): co, n, i, d = s.bvh.find_nearest(Vector(p)); co, n = np.array(co), np.array(n); return co + n * off, n
Scalp.stick = _stick
def grow(S, P, N, L, steer, off, segs, width, uv, r, col=(0.8, 1.15), taper=0.55, lie=1.0, off0=0.0015, ao0=0.55, twist=0.25, puff=0.5, cling=None):
    """One card per root. L, off, width arrays per root; steer(p, d, n, t, i) -> wanted direction."""
    Vs, Ns, Us, Cs, Fs = [], [], [], [], []; o = 0; m = segs
    for i in range(len(P)):
        p = P[i] + N[i] * off0; d = nz(steer(P[i], N[i], N[i], 0.0, i)); pts = [p]; ns = [N[i]]
        for j in range(m):
            t = (j + 1) / m; d = nz(steer(p, d, ns[-1], t, i)); p = p + d * L[i] / m; o_ = off0 + (off[i] - off0) * min(1.0, t * 2.2) * lie; c_ = cling is not None and cling(p, t, i); p, n = S.push(p, 9.0 if False else o_) if not c_ else S.stick(p, o_); d = nz(p - pts[-1]) if c_ else d; pts.append(p); ns.append(n)
        X = np.array(pts); T = nz(np.gradient(X, axis=0)); Nn = nz(np.array(ns)); side = nz(np.cross(T, Nn)); a = r.normal(0, twist); up = nz(np.cross(side, T)); side = side * np.cos(a) + up * np.sin(a); t = np.linspace(0, 1, m + 1); w = width[i] / 2 * (0.82 + 0.25 * np.sin(np.minimum(t * 1.6, 1) * pi_ * 0.8)) * (1 - taper * t ** 2.2); a0, a1 = X - side * w[:, None], X + side * w[:, None]; pn = nz(Nn * (1 - puff) + nz(X - S.c) * puff); fl = r.random() < 0.5; uu = uv(i) if callable(uv) else uv; u0, u1 = (uu[0], uu[1]) if not fl else (uu[1], uu[0]); sh = r.uniform(*col); ao = ao0 + (1 - ao0) * sm(0.0, 0.5, t)
        for q, u, e in ((a0, u0, -1), (a1, u1, 1)): Vs.append(q); Ns.append(nz(pn + side * e * 0.35)); Us.append(np.column_stack([np.full(m + 1, u), 0.004 + 0.992 * t])); Cs.append(np.column_stack([np.full((m + 1, 3), min(sh, 1.25) / 1.25), ao]))
        for j in range(m): a, b = o + j, o + m + 1 + j; Fs += [(a, b, b + 1), (a, b + 1, a + 1)]
        o += 2 * (m + 1)
    return np.vstack(Vs), np.vstack(Ns), np.vstack(Us), np.vstack(Cs), np.array(Fs)
def cap(S, thick, par, tris, edge=0.012, shade=0.62, hmin=-0.004):
    """Under-layer: the scalp pushed out by thick(p) and faded into the hairline."""
    f = S.SF; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); P = S.V[u]; N = S.NB[u]; F = H.reduce(P, f, tris)[0]; h = S.hl[u]; t = thick(P - S.c) * sm(-0.002, edge, h); Q = P + N * (t[:, None] + 0.0006); n = H.vnormals(Q, f); U = par(P - S.c); C = np.column_stack([np.full((len(P), 3), shade), 0.45 + 0.45 * sm(0, 0.02, h)]); return Q, n, U, C, F
def tail(S, at, d0, L, cnt, r, spread, uv, segs=7, width=0.02, grav=1.2, sway=0.0, tie=0.012, curl=0.0):
    """Free hanging bunch from one point."""
    Vs, Ns, Us, Cs, Fs = [], [], [], [], []; o = 0; at = np.array(at, float)
    for i in range(cnt):
        a = 2 * pi_ * i / cnt + r.uniform(-0.3, 0.3); e = np.array([np.cos(a), np.sin(a) * 0.6, np.sin(a) * 0.4]); p = at + e * tie * 0.6; d = nz(np.array(d0, float) + e * 0.12); l = L * r.uniform(0.78, 1.05); pts = [p]
        for j in range(segs):
            t = (j + 1) / segs; b = sm(0, 0.45, t) * spread * (1 - 0.45 * t); d = nz(d + np.array([0, -grav, 0]) / segs * 1.6 + np.array([np.sin(t * 6 + a) * curl, 0, np.cos(t * 6 + a) * curl])); p = p + d * l / segs; q, _ = S.push(p + e * b * 0.0, 0.020); p = q; pts.append(p + e * b)
        X = np.array(pts); T = nz(np.gradient(X, axis=0)); out = nz(np.array([e[0], 0.0, e[2] - 0.35 + 0.0]) + e * 0.6); side = nz(np.cross(T, out)); t = np.linspace(0, 1, segs + 1); w = width / 2 * (0.55 + 0.6 * np.sin(np.minimum(t * 1.4, 1) * pi_ * 0.7)) * (1 - 0.55 * t ** 2); a0, a1 = X - side * w[:, None], X + side * w[:, None]; sh = r.uniform(0.7, 1.1); fl = r.random() < 0.5; u0, u1 = (uv[0], uv[1]) if fl else (uv[1], uv[0])
        for q, u, s_ in ((a0, u0, -1), (a1, u1, 1)): Vs.append(q); Ns.append(nz(out + side * s_ * 0.4)); Us.append(np.column_stack([np.full(segs + 1, u), 0.10 + 0.896 * t])); Cs.append(np.column_stack([np.full((segs + 1, 3), sh / 1.25), 0.6 + 0.4 * sm(0, 0.3, t)]))
        for j in range(segs): a, b = o + j, o + segs + 1 + j; Fs += [(a, b, b + 1), (a, b + 1, a + 1)]
        o += 2 * (segs + 1)
    return np.vstack(Vs), np.vstack(Ns), np.vstack(Us), np.vstack(Cs), np.array(Fs)
def ball(at, r3, uv, n=14, m=8, seed=1, bump=0.10, shade=0.8, frm=0.0):
    """Lumpy ellipsoid (bun, afro core) with strands wound round it."""
    g = np.random.default_rng(seed); P, N, U, C, I = [], [], [], [], []; at = np.array(at, float); r3 = np.array(r3, float)
    for i in range(m + 1):
        for j in range(n + 1): a, b = pi_ * i / m, 2 * pi_ * j / n; d = np.array([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)]); k = 1 + bump * (noise((d * 0.13 + 0.4)[None], 30, seed, 2)[0] - 0.5) * 2; P.append(at + d * r3 * k); N.append(nz(d / r3)); U.append((uv[0] + (uv[1] - uv[0]) * ((j * 3 / n) % 1.0001), 0.02 + 0.96 * i / m)); C.append((shade, shade, shade, 0.62 + 0.38 * (0.5 + 0.5 * d[1])))
    for i in range(m):
        for j in range(n): a, b = i * (n + 1) + j, (i + 1) * (n + 1) + j; I += [(a, b, b + 1), (a, b + 1, a + 1)]
    P = np.array(P); I = np.array(I); X = P[I]; q = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); I = I[:, [0, 2, 1]] if (q * (X.mean(1) - at)).sum() < 0 else I; return P, np.array(N), np.array(U), np.array(C), I
def cat(L):
    o = 0; F = []
    for l in L: F.append(l[4] + o); o += len(l[0])
    return tuple(np.vstack([l[i] for l in L]) for i in range(4)) + (np.vstack(F),)
def on_scalp(S, at, lift=0.0):
    """Point of the scalp in a direction from the head's centre"""
    d = nz(np.array(at, float)); X = S.V[np.unique(S.SF)] - S.c; k = nz(X) @ d; m = k > np.partition(k, -12)[-12]; return d * ((X[m] @ d).mean() + lift)
STYLE = {}
def style(sex, **k):
    def d(f): STYLE[f.__name__] = (f, sex, k); return f
    return d
az = lambda P: np.arctan2(P[:, 0], P[:, 2])                    # 0 at the face, ± pi at the back
def pole(at, rep=3):
    """Strands running away from (or towards) one point of the head: u goes round it, v outwards."""
    ax = nz(np.array(at, float)); e1 = nz(np.cross(ax, (1, 0, 0) if abs(ax[0]) < 0.9 else (0, 1, 0))); e2 = np.cross(ax, e1)
    def f(P): D_ = nz(P); a = np.arctan2(D_ @ e2, D_ @ e1) / (2 * pi_); return np.column_stack([DENSE[0] + (DENSE[1] - DENSE[0]) * np.abs(((a * rep) * 2 % 2) - 1), np.clip(np.arccos(np.clip(D_ @ ax, -1, 1)) / 2.4, 0.02, 0.98)])
    return f
def vpar(rep=4): return pole((0, 1, -0.25), min(rep, 4))
def zpar(rep=4): return pole((0, 0.15, -1), min(rep, 4))
def field(front, side, back, top): 
    """length/thickness by region"""
    def f(P): y = P[:, 1]; t = sm(0.030, 0.075, y); fr = sm(0.0, 0.06, P[:, 2]); bk = sm(-0.02, -0.07, P[:, 2]); low = side * (1 - bk) + back * bk; hi = top * (1 - fr) + front * fr; return low * (1 - t) + hi * t
    return f
fwd = np.array([0, 0, 1.0]); up = np.array([0, 1.0, 0]); down = -up
tang = lambda v, n: v - n * (v @ n)
def lods(S, make):
    """make(quality 0..2) -> geometry"""
    return [make(q) for q in range(2)]
@style(1, hair_h=0.060, peak=0.8)
def crop(S, q, r):
    n = (230, 80)[q]; P, N, h = S.roots(n, 1); X = P - S.c; L = field(0.034, 0.014, 0.014, 0.030)(X) * r.uniform(0.8, 1.2, len(P)); J = r.normal(0, 0.34, (len(P), 3)); sw = -0.25
    def st(p, d, nn, t, i): x = X[i]; f = fwd * (0.9 if x[1] > 0.045 else 0.25) + np.array([sw * 0.8, 0, 0]) * (x[1] > 0.045) + down * (0.95 if x[1] < 0.05 else 0.0) + back_(x) * 0.6; return tang(nz(f), nn) * (0.55 + 0.6 * t) + nn * (0.80 - 0.7 * t) * (1.0 if x[1] > 0.04 else 0.35) + J[i]
    low = X[:, 1] < 0.045; g = grow(S, P, N, np.where(low, L * 1.4, L), st, np.where(low, 0.0065, 0.010), (3, 2)[q], np.where(low, 0.011, 0.013 + 0.35 * L) * (1, 1.7)[q], lambda i: WISP if low[i] else LOCK, r, puff=0.6, twist=0.3, ao0=0.6, col=(0.85, 1.05)); return cat([cap(S, field(0.010, 0.005, 0.006, 0.010), vpar(6), (260, 110)[q]), g])
def back_(x): return np.array([0, 0, -1.0]) if x[2] < -0.02 else np.zeros(3)
@style(1, hair_h=0.063, peak=0.9)
def quiff(S, q, r):
    n = (260, 90)[q]; P, N, h = S.roots(n, 2); X = P - S.c; L = field(0.056, 0.018, 0.018, 0.046)(X) * r.uniform(0.8, 1.15, len(P)); J = r.normal(0, 0.24, (len(P), 3))
    def st(p, d, nn, t, i):
        x = X[i]
        if x[1] < 0.048: return tang(nz(down * 0.8 + np.array([0, 0, -0.75])), nn) + nn * 0.22 + J[i] * 0.7
        f = np.array([0.45 + 3 * x[0], 0.15, -0.85]); fr = sm(0.02, 0.075, x[2]); return tang(f, nn) * (0.35 + 1.0 * t) + (up * 1.15 * fr + nn * 0.55) * (1.15 - 1.0 * t) + J[i]
    low = X[:, 1] < 0.048; g = grow(S, P, N, np.where(low, L * 1.25, L), st, np.where(low, 0.0075, 0.013), (4, 2)[q], np.where(low, 0.011, 0.014 + 0.17 * L) * (1, 1.8)[q], lambda i: WISP if low[i] else LOCK, r, puff=0.55, twist=0.25, ao0=0.6, col=(0.85, 1.05)); return cat([cap(S, field(0.012, 0.006, 0.006, 0.014), zpar(6), (260, 110)[q]), g])
@style(1, hair_h=0.060, peak=0.5)
def sidepart(S, q, r):
    n = (230, 84)[q]; P, N, h = S.roots(n, 3); X = P - S.c; px = 0.034; L = field(0.075, 0.026, 0.026, 0.070)(X) * r.uniform(0.85, 1.1, len(P)); J = r.normal(0, 0.10, (len(P), 3)); y = (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1])
    def st(p, d, nn, t, i):
        x = X[i]; a = p - S.c
        if x[1] < 0.045: return tang(nz(down * 0.8 + np.array([0, 0, -0.7])), nn) + nn * 0.12 + J[i]
        s_ = 1.0 if x[0] > px else -1.0; f = np.array([s_ * 0.95, -0.15, -0.42]); return tang(f, nn) + nn * (0.55 * (1 - t) if abs(x[0] - px) < 0.045 else 0.12) + J[i]
    g = grow(S, P, N, L, st, 0.007 + 0.009 * y, (4, 2)[q], (0.017 + 0.10 * L) * (1, 1.8)[q], LOCK, r, puff=0.45, twist=0.18, ao0=0.55); return cat([cap(S, field(0.010, 0.006, 0.006, 0.011), zpar(6), (260, 110)[q]), g])
@style(1, hair_h=0.066, peak=1.0)
def slick(S, q, r):
    n = (200, 74)[q]; P, N, h = S.roots(n, 4); X = P - S.c; L = field(0.105, 0.055, 0.035, 0.085)(X) * r.uniform(0.85, 1.1, len(P)); J = r.normal(0, 0.05, (len(P), 3)); y = (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1])
    st = lambda p, d, nn, t, i: tang(np.array([X[i][0] * 1.5, -0.12 - (0.35 if p[2] < S.c[2] - 0.05 else 0), -1.0]), nn) + nn * (0.20 * (1 - t) if X[i][2] > 0.05 else 0.02) + J[i]
    g = grow(S, P, N, L, st, 0.005 + 0.007 * y, (5, 3)[q], np.full(len(P), 0.019) * (1, 1.8)[q], LOCK, r, puff=0.35, twist=0.10, ao0=0.65); return cat([cap(S, field(0.007, 0.005, 0.005, 0.008), zpar(6), (260, 110)[q]), g])
@style(1, hair_h=0.052, peak=0.2)
def curls(S, q, r):
    n = (260, 90)[q]; P, N, h = S.roots(n, 5); X = P - S.c; L = field(0.042, 0.022, 0.022, 0.042)(X) * r.uniform(0.75, 1.25, len(P)); J = r.normal(0, 0.55, (len(P), 3)); st = lambda p, d, nn, t, i: nn * (0.85 - 0.5 * t) + d * 0.5 + J[i] * (1.0 if t < 0.4 else -0.6) + down * 0.45 * t
    g = grow(S, P, N, L, st, np.full(len(P), 0.013), (4, 2)[q], (0.018 + 0.22 * L) * (1, 1.7)[q], CURL, r, puff=0.75, twist=0.9, taper=0.3, ao0=0.45); return cat([cap(S, field(0.016, 0.009, 0.009, 0.017), vpar(7), (260, 110)[q]), g])
@style(1, hair_h=0.056, peak=0.1)
def afro(S, q, r):
    n = (250, 90)[q]; P, N, h = S.roots(n, 6); X = P - S.c; L = field(0.030, 0.026, 0.026, 0.030)(X) * r.uniform(0.7, 1.2, len(P)); J = r.normal(0, 0.45, (len(P), 3)); th = field(0.036, 0.030, 0.034, 0.042); base = th(X) * sm(-0.002, 0.022, h) * 0.86; P2 = P + N * base[:, None]; st = lambda p, d, nn, t, i: nz(X[i] + [0, 0.0, 0]) + J[i] * (1 if t < 0.5 else -0.8)
    g = grow(S, P2, N, L * 0.62, st, base + 0.012, (3, 2)[q], (0.024 + 0.10 * L) * (1, 1.6)[q], CURL, r, puff=0.9, twist=1.2, taper=0.2, ao0=0.75, off0=0.0); return cat([cap(S, th, vpar(9), (380, 150)[q], edge=0.022, shade=0.7), g])
@style(1, hair_h=0.088, peak=-0.6)
def thinning(S, q, r):
    n = (150, 56)[q]; P, N, h = S.roots(n, 7); X = P - S.c; L = field(0.030, 0.022, 0.022, 0.034)(X) * r.uniform(0.8, 1.2, len(P)); J = r.normal(0, 0.12, (len(P), 3)); st = lambda p, d, nn, t, i: tang(nz(down * (0.9 if X[i][1] < 0.05 else 0.1) + np.array([X[i][0] * 6, 0, -0.8])), nn) + nn * 0.12 + J[i]
    g = grow(S, P, N, L, st, np.full(len(P), 0.007), (3, 2)[q], np.full(len(P), 0.018) * (1, 1.7)[q], WISP, r, puff=0.4, twist=0.2, ao0=0.7); return cat([cap(S, field(0.002, 0.007, 0.007, 0.002), vpar(6), (240, 100)[q], shade=0.7), g])
def pulled(S, q, r, at, n, off=(0.004, 0.009), seed=8, side_part=0.0):
    P, N, h = S.roots(n, seed); X = P - S.c; at = np.array(at) + S.c; D_ = np.linalg.norm(P - at, axis=1); L = D_ * 1.16; J = r.normal(0, 0.035, (len(P), 3)); y = (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1]); st = lambda p, d, nn, t, i: tang(nz(at - p), nn) + nz(at - p) * 0.12 + nn * (0.10 * (1 - t) ** 2 if X[i][2] > 0.03 else 0.0) + J[i]; return grow(S, P, N, L, st, off[0] + (off[1] - off[0]) * y, (6, 3)[q], np.full(len(P), 0.022) * (1, 1.8)[q], LOCK, r, puff=0.35, twist=0.08, ao0=0.7, taper=0.35, cling=lambda p, t, i: np.linalg.norm(p - at) > 0.03)
def wisps(S, q, r, n=8, L=0.075, seed=9, z=(0.02, 0.09)):
    P, N, h = S.roots(n * (2 if q == 0 else 1), seed, 0.0, lambda X: (X[:, 2] > z[0]) & (X[:, 2] < z[1]) & (np.abs(X[:, 0]) > 0.028) & (hairline(S.V, X + S.c, X, S.k) < 0.012)); X = P - S.c; J = r.normal(0, 0.12, (len(P), 3)); st = lambda p, d, nn, t, i: nz(np.array([np.sign(X[i][0]) * (0.9 - 1.1 * t), -0.5 - 1.2 * t, 0.35 - 0.3 * t])) + nn * 0.35 * (1 - t) + J[i]
    return grow(S, P, N, np.full(len(P), L) * r.uniform(0.6, 1.2, len(P)), st, np.full(len(P), 0.008), (5, 3)[q], np.full(len(P), 0.012), WISP, r, puff=0.3, twist=0.3, taper=0.7, ao0=0.8)
@style(0, hair_h=0.058, peak=0.6)
def pony(S, q, r):
    at = on_scalp(S, (0, 0.040, -0.118), 0.007); c = np.array(at) + S.c; return cat([cap(S, field(0.006, 0.005, 0.005, 0.009), pole(at), (300, 110)[q], edge=0.02), pulled(S, q, r, at, (180, 60)[q]), tail(S, c + nz(at) * 0.010, (0, 0.18, -1.0), 0.27, (34, 12)[q], r, 0.019, LOCK, (7, 5)[q], 0.030 * (1, 1.6)[q], 2.1, tie=0.017), tail(S, c + nz(at) * 0.006, (0, 0.18, -1.0), 0.24, (12, 6)[q], r, 0.011, DENSE, (6, 4)[q], 0.026, 2.1, tie=0.013), ball(c - nz(at) * 0.004, (0.020, 0.020, 0.015), DENSE, 9, 6, shade=0.55), ball(c + nz(at) * 0.011, (0.0135, 0.0135, 0.008), CURL, 9, 5, shade=0.10, bump=0.02), wisps(S, q, r, 7)])
@style(0, hair_h=0.056, peak=0.4)
def bun(S, q, r):
    at = on_scalp(S, (0, 0.078, -0.092), 0.005); c = np.array(at) + S.c + nz(at) * 0.018; a = tail(S, c + [0, 0.02, -0.01], (0, 0.5, -0.6), 0.10, (12, 4)[q], r, 0.012, WISP, (4, 2)[q], 0.02, 1.0); return cat([cap(S, field(0.006, 0.005, 0.005, 0.009), pole(at), (300, 110)[q], edge=0.02), pulled(S, q, r, at, (170, 60)[q], seed=10), ball(c, (0.036, 0.033, 0.033), DENSE, (14, 9)[q], (9, 6)[q], 3, 0.22), wisps(S, q, r, 6, 0.06)] + ([a] if q == 0 else []))
def curtain(S, q, r, L, px, flare, n, seed, off, uv=LOCK, wd=0.026, jit=0.06, puff=0.4, inward=0.0, drop=1.0):
    P, N, h = S.roots(n, seed); X = P - S.c; y = (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1]); y1 = S.c[1] - L; J = r.normal(0, jit, (len(P), 3)); ln = np.maximum(P[:, 1] - y1, 0.03) + 0.035 * y; ln *= r.uniform(0.9, 1.04, len(P))
    ear_y = -0.030
    def st(p, d, nn, t, i):
        x = X[i]; a = p - S.c; s_ = 1.0 if x[0] > px else -1.0; hold = a[1] > ear_y
        if hold:                                                     # over the head: away from the parting, then down, never across the face
            if a[2] > 0.012 and abs(a[0]) < 0.064: return tang(np.array([s_ * 1.0, -0.10 - 0.25 * sm(0.03, 0.06, abs(a[0])), -0.30 - 5 * max(0, abs(a[0]) - 0.03)]), nn) + J[i]
            top_ = sm(0.045, 0.085, a[1]); f = np.array([s_ * (0.95 * top_ + 0.05), -1.0 + 0.55 * top_, -0.55 * top_ - (0.62 if a[2] > 0.035 else 0.10)]); return tang(f, nn) + J[i]
        f = np.array([np.sin(t * 9 + i) * flare - np.sign(a[0]) * inward * sm(0.6, 1.0, t), -1.0, np.cos(t * 9 + i) * flare + inward * 0.4 * sm(0.6, 1.0, t) * (1 if a[2] < 0 else -1)]); return f + d * 0.5 + J[i]
    cl = lambda p, t, i: (p - S.c)[1] > ear_y
    return grow(S, P, N, ln, st, off[0] + (off[1] - off[0]) * y, (8, 4)[q], np.full(len(P), wd) * (1, 1.8)[q], uv, r, puff=puff, twist=0.12, ao0=0.6, taper=0.4, cling=cl)
@style(0, hair_h=0.058, peak=0.5)
def bob(S, q, r): return cat([cap(S, field(0.004, 0.009, 0.012, 0.010), vpar(), (300, 120)[q], edge=0.026), curtain(S, q, r, 0.125, -0.026, 0.0, (190, 66)[q], 11, (0.012, 0.022), inward=0.55)])
@style(0, hair_h=0.058, peak=0.5)
def long(S, q, r): return cat([cap(S, field(0.004, 0.009, 0.012, 0.010), vpar(), (300, 120)[q], edge=0.026), curtain(S, q, r, 0.29, 0.022, 0.10, (190, 66)[q], 12, (0.012, 0.024), wd=0.030)])
@style(0, hair_h=0.054, peak=0.3)
def waves(S, q, r): return cat([cap(S, field(0.007, 0.013, 0.016, 0.016), vpar(), (300, 120)[q], edge=0.03), curtain(S, q, r, 0.20, -0.020, 0.45, (210, 72)[q], 13, (0.018, 0.034), uv=CURL, wd=0.036, jit=0.18, puff=0.6)])
@style(0, hair_h=0.054, peak=0.3)
def puff(S, q, r):
    n = (270, 96)[q]; P, N, h = S.roots(n, 14); X = P - S.c; th = field(0.050, 0.052, 0.056, 0.054); base = th(X) * sm(-0.002, 0.026, h) * 0.86; P2 = P + N * base[:, None]; J = r.normal(0, 0.45, (len(P), 3)); st = lambda p, d, nn, t, i: nz(X[i]) + down * 0.4 * t + J[i] * (1 if t < 0.5 else -0.8); g = grow(S, P2, N, np.full(len(P), 0.030) * r.uniform(0.6, 1.3, len(P)), st, base + 0.014, (3, 2)[q], np.full(len(P), 0.032) * (1, 1.6)[q], CURL, r, puff=0.9, twist=1.2, taper=0.2, ao0=0.75, off0=0.0); return cat([cap(S, th, vpar(9), (400, 160)[q], edge=0.026, shade=0.7), g])
@style(0, hair_h=0.056, peak=0.4)
def pixie(S, q, r):
    n = (230, 80)[q]; P, N, h = S.roots(n, 15); X = P - S.c; L = field(0.060, 0.034, 0.030, 0.055)(X) * r.uniform(0.8, 1.15, len(P)); J = r.normal(0, 0.14, (len(P), 3))
    def st(p, d, nn, t, i): x = X[i]; f = np.array([-0.55 - 2 * x[0], -0.25, 0.75]) if x[1] > 0.045 and x[2] > -0.03 else np.array([np.sign(x[0]) * 0.1, -1.0, -0.35]); return tang(f, nn) + nn * 0.28 * (1 - t) + J[i]
    g = grow(S, P, N, L, st, np.full(len(P), 0.012), (4, 2)[q], (0.017 + 0.10 * L) * (1, 1.7)[q], LOCK, r, puff=0.45, twist=0.25, ao0=0.55); return cat([cap(S, field(0.012, 0.007, 0.007, 0.013), vpar(6), (260, 110)[q]), g])
def hair_part(n):
    f, sex, k = STYLE[n]; S = Scalp(sex, **k); L = []; W = np.zeros(len(H.BONES)); W[BI['head']] = 1; nk = H.joint(S.V, 'joint-neck')[1]
    for q in (0, 1):
        P, N, U, C, F = f(S, q, np.random.default_rng(zlib.crc32(n.encode()))); w = np.zeros((len(P), len(H.BONES))); b = sm(nk + 0.03, nk - 0.10, P[:, 1]) * 0.75; w[:, BI['head']] = 1 - b; w[:, BI['spine3']] = b; L.append(dict(hair=rows(P, N, U, HAIR, KHAIR, w, F, C)))
    th = dict(afro=0.044, puff=0.056, curls=0.024, waves=0.026).get(n, 0.013); P, N, U, C, F = cap(S, field(th * 1.05, th * 0.8, th * 0.9, th * 1.15), vpar(5), 60, shade=0.85)
    if n in ('bob', 'long', 'waves', 'pony'):
        l = dict(bob=0.12, long=0.27, waves=0.19, pony=0.22)[n]; g = tail(S, S.c + (on_scalp(S, (0, 0.04, -0.118), 0.004) if n == 'pony' else np.array([0, 0.0, -0.075])), (0, 0.3 if n == 'pony' else -0.4, -1), l, 5, np.random.default_rng(1), 0.02 if n == 'pony' else 0.055, LOCK, 3, 0.05 if n == 'pony' else 0.10, 1.4); P, N, U, C, F = cat([(P, N, U, C, F), g])
    w = np.tile(W, (len(P), 1)); L.append(dict(hair=rows(P, N, U, HAIR, KHAIR, w, F, C))); return L, dict(kind='hair', sex=sex, tex='hairtex')
if __name__ == '__main__':
    import time
    if not os.path.exists(OUT + 'hairtex_a.png') or 'tex' in sys.argv: A, B = strand_tex(); Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(OUT + 'hairtex_a.png'); Image.fromarray((np.clip(B, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(OUT + 'hairtex_b.png')
    for n in [a for a in sys.argv[1:] if a != 'tex'] or STYLE: t = time.time(); L, m = hair_part(n); write_part('hair_' + n, L, None, None, m); print(n, [len(l['hair']['I']) for l in L], round(time.time() - t, 1), 's')
