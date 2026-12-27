"""Laced work boots for close-up characters: lofted upper with toe cap, quarters and tongue, eyelets, real laces, stitched welt, sole with heel and tread. Built for the left foot; the right one is its mirror picture."""
from herolib import *
from canvas import grain, tile, lay
UPPER, WALL, UNDER, LACE, EYE = 90, 91, 92, 93, 94
from scipy.interpolate import PchipInterpolator as Pc
# local places: u = along the foot from the heel, y = up, x = outwards; metres
SU = Pc([-0.01, 0.0, 0.07, 0.12, 0.18, 0.23, 0.31], [0.030, 0.030, 0.030, 0.0245, 0.0165, 0.0165, 0.0245])
R_ = np.array([  # front/top point (u, y above the sole edge or height), back/bottom point, half width, squareness below
    (.2966, .0098, .2966, .0088, .0008), (.2958, .0165, .2958, .0045, .0110), (.2935, .0245, .2938, .0012, .0208), (.2880, .0330, .2885, 0, .0300), (.2790, .0402, .2795, 0, .0382), (.2670, .0452, .2675, 0, .0440), (.2540, .0476, .2545, 0, .0478), (.2400, .0488, .2400, 0, .0500), (.2250, .0502, .2250, 0, .0508), (.2090, .0535, .2090, 0, .0501), (.1920, .0597, .1920, 0, .0481), (.1750, .0680, .1750, 0, .0453), (.1590, .0772, .1580, 0, .0426), (.1440, .0868, .1410, 0, .0405), (.1335, .0945, .1230, 0, .0390),
    (.1290, .1215, .1000, .0272, .0379), (.1253, .1245, .0740, .0300, .0368), (.1222, .1275, .0450, .0300, .0361), (.1197, .1305, .0185, .0302, .0357), (.1176, .1335, .0025, .0375, .0353), (.1158, .1370, -.0008, .0520, .0350), (.1145, .1412, .0010, .0710, .0348), (.1137, .1470, .0055, .0915, .0350), (.1133, .1545, .0085, .1130, .0358), (.1135, .1635, .0085, .1360, .0371), (.1145, .1735, .0062, .1580, .0388)])
_q = np.arange(len(R_)); _I = np.column_stack([R_[:, 0], np.where(_q < 15, SU(R_[:, 0]) + R_[:, 1], R_[:, 1])]); _E = np.column_stack([R_[:, 2], np.where(_q < 15, SU(R_[:, 2]) + R_[:, 3], R_[:, 3])]); fI, fE, fW = Pc(_q, _I), Pc(_q, _E), Pc(_q, R_[:, 4]); NB = Pc(_q, np.where(_q < 15, 4.2, np.interp(_q, [15, 19, 25], [3.6, 2.25, 2.1]))); QM = len(R_) - 1
u2q = lambda u: np.interp(u, R_[:15, 0][::-1], _q[:15][::-1])
def place(q, a, push=0.0):
    """local point (x, y, u) on the upper; a = 0 on top/in front, +-pi below/behind, a > 0 outwards"""
    q, a, push = np.broadcast_arrays(np.asarray(q, float), np.asarray(a, float), np.asarray(push, float)); I, E, w, n2 = fI(q), fE(q), fW(q), NB(q); d = E - I; L = np.linalg.norm(d, axis=-1); d = d / L[..., None]; f = 0.60 - 0.08 * sm(13, 19, q); c, s_ = np.cos(a), np.sin(a); up = c > 0; n = np.where(up, 2.25, n2); r1, r2 = f * L, (1 - f) * L; pw = lambda v: np.sign(v) * np.abs(v) ** (2 / n); t = np.where(up, f * L - r1 * pw(c), f * L - r2 * pw(c)); x = w * pw(s_); foot = sm(17, 13, q); x = x + foot * (-0.0045 * sm(0.20, 0.285, I[..., 0]) + 0.0030 * np.exp(-((I[..., 0] - 0.195) / 0.03) ** 2) * (s_ > 0) * np.abs(s_)) + 0.0065 * np.exp(-((E[..., 0] - 0.115) / 0.035) ** 2) * (s_ < 0) * np.abs(s_) * (~up); p = np.stack([x, I[..., 1] + d[..., 1] * t, I[..., 0] + d[..., 0] * t], -1)
    if np.any(push): e = 1e-3; p = p + local_n(q, a) * push[..., None]
    return p
def local_n(q, a): e = 2e-3; q = np.asarray(q, float); a = np.asarray(a, float); dq = place(np.minimum(q + e, QM), a) - place(np.maximum(q - e, 0), a); da = place(q, a + e) - place(q, a - e); n = nz(np.cross(dq, da)); c = place(q, 0.0) * 0.5 + place(q, np.pi) * 0.5; return n * np.sign(((place(q, a) - c) * n).sum(-1, keepdims=True) + 1e-12)
def arc(q, s_, n=60):
    """angle at which one stands s_ metres beside the middle of the instep"""
    q = np.atleast_1d(np.asarray(q, float)); s_ = np.broadcast_to(np.asarray(s_, float), q.shape); o = np.zeros(len(q)); A = np.linspace(0, 2.2, n)
    for i, (k, v) in enumerate(zip(q, s_)): P = place(np.full(n, k), A); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o[i] = np.interp(abs(v), l, A) * np.sign(v)
    return o
GAP = lambda q: np.interp(q, [9.4, 10.6, 15, 25], [0.0040, 0.0072, 0.0095, 0.0120]); LACED = lambda q: sm(9.6, 10.6, q)
class Foot:
    """where the left foot stands: heel, direction of the foot, outwards"""
    def __init__(s, V):
        b = V[H.idx('body')]; f = b[(b[:, 0] > 0.05) & (b[:, 1] < 0.055)]; z0, z1 = f[:, 2].min(), f[:, 2].max(); he = f[f[:, 2] < z0 + 0.05]; to = f[(f[:, 2] > z1 - 0.085) & (f[:, 2] < z1 - 0.035)]; a, c = he.mean(0), to.mean(0); d = nz(np.array([c[0] - a[0], 0, c[2] - a[2]])); s.d = d; s.o = np.array([d[2], 0, -d[0]]); m = (f @ d); s.h = np.array([a[0], 0, a[2]]); s.h = s.h - d * (s.h @ d) + d * (m.min() - 0.0135); s.len = np.ptp(m); s.toe = H.joint(V, 'joint-l-toe-2-1') if 0 else None
    def out(s, p): p = np.asarray(p, float); return s.h + p[..., :1] * s.o + p[..., 1:2] * np.array([0, 1.0, 0]) + p[..., 2:3] * s.d
def bones(p):
    """weights from the local place: toes, foot, shin"""
    u, y = p[:, 2], p[:, 1]; W = np.zeros((len(p), 33)); t = sm(0.190, 0.246, u) * sm(0.115, 0.075, y); c = sm(0.092, 0.150, y); W[:, 28] = t; W[:, 26] = c * (1 - t); W[:, 27] = 1 - W[:, 28] - W[:, 26]; return W
def tube(P, n0, r, sides=5, flat=1.0, closed=False):
    """round or flat cord along points; n0 = direction away from the boot"""
    P = np.asarray(P, float); T = nz(np.gradient(P, axis=0)); N = nz(n0 - T * (n0 * T).sum(1, keepdims=True)); B = np.cross(T, N); a = np.arange(sides) * 2 * np.pi / sides + np.pi / 2; rr = np.broadcast_to(np.asarray(r, float), (len(P),)); return P[:, None] + (N[:, None] * (np.sin(a) * flat)[None, :, None] + B[:, None] * np.cos(a)[None, :, None]) * rr[:, None, None]
DU, DW = 0.00074, 0.00060                                          # metres per texel: upper, edge of the sole
def build(V, D=0.00100):
    """-> pieces of the left boot, helper data for the painter"""
    Ft = Foot(V); O = []; T = 33; qs = np.unique(np.r_[np.linspace(0, 2, 4), np.linspace(2, 7, 7), np.linspace(7, 15, 11), np.linspace(15, 25, 11)]); rows = []; grid_a = []
    for q in qs:
        g = float(GAP(q)); fx = [0, 0.55 * g, g - 0.0005, g + 0.0012, g + 0.0075]; a0 = arc(np.full(5, q), fx); rest = np.linspace(a0[-1], np.pi, 14)[1:]; a = np.r_[a0, rest]; a = np.r_[-a[::-1][1:], a[1:]]; a = np.r_[-a0[::-1][:-1], a0]  if False else np.r_[-np.r_[a0, rest][::-1][:-1], np.r_[a0, rest]]; grid_a.append(a); k = LACED(q); off = np.r_[a0 * 0, rest * 0]; ps = np.r_[-0.0034 * k, -0.0032 * k, -0.0030 * k, 0.0006 * k, 0.0004 * k, np.zeros(13)]; ps = np.r_[ps[::-1][:-1], ps]; rows.append(place(np.full(len(a), q), a, ps))
    R = np.stack(rows); m = grid(R, None, False, False, 1.0, UPPER); m.W = bones(m.P); lp = m.P.copy(); c = lp[m.F].mean(1); up_ = lp[m.F][..., 1].copy()
    # the part below the sole's edge is never seen
    keep = ~((c[:, 1] < SU(np.clip(c[:, 2], 0, 0.30)) + 0.0004) & (c[:, 2] < 0.293)); m.F, m.T, m.tag = m.F[keep], m.T[keep], m.tag[keep]; vu, F = np.unique(m.F, return_inverse=True); cen = (vu % R.shape[1]) == (R.shape[1] - 1) // 2; bot = np.isin(vu % R.shape[1], (0, R.shape[1] - 1)); m = Mesh(lp[vu], np.asarray(F).reshape(-1, 3), None, None, m.W[vu], m.tag); m.T = m.F.copy(); m.U = np.zeros((len(m.P), 2))
    if (nz(m.N()) * (m.P - np.array([0, 0.06, 0.12]))).sum() < 0: m.F = m.F[:, ::-1].copy()
    loc = m.P.copy(); # weld the back seam: both ends of each row are the same place
    t_ = cKDTree(loc); pr = np.arange(len(loc))
    for i, j in t_.query_pairs(1e-6): pr[max(i, j)] = min(i, j)
    F = pr[m.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); vu, F = np.unique(F[ok], return_inverse=True); loc = loc[vu]; cen = cen[vu]; bot = bot[vu]; m = Mesh(loc, np.asarray(F).reshape(-1, 3), None, None, m.W[vu], np.full(ok.sum(), UPPER)); back = np.flatnonzero((np.abs(loc[:, 0]) < 0.0011) & (loc[:, 2] < 0.03)); bs = set(back.tolist()); se = [(a, b) for f in m.F for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])) if (a in bs and b in bs) or (cen[a] and cen[b]) or (bot[a] and bot[b])]
    m.T = m.F.copy(); m.U = np.zeros((len(loc), 2)); u = unwrap(m, se, loc[m.F][..., 1] + 0.6 * loc[m.F][..., 2]); u.U = u.U / DU; u.loc = loc; O.append(u)
    # sole: rows of an outline that runs round the boot
    qg, ag = np.meshgrid(np.linspace(0.3, 21, 420), np.linspace(1.2, np.pi, 260), indexing='ij'); hv = {}
    for sd in (1, -1):
        Pg = place(qg, sd * ag); fg = Pg[..., 1] - SU(np.clip(Pg[..., 2], 0, 0.30)) - 0.0030; cr = (fg[:, :-1] > 0) & (fg[:, 1:] <= 0); i, j = np.where(cr); k = (fg[i, j] / (fg[i, j] - fg[i, j + 1]))[:, None]; hv[sd] = Pg[i, j] * (1 - k) + Pg[i, j + 1] * k
    lo_u, hi_u = min(hv[1][:, 2].min(), hv[-1][:, 2].min()), max(hv[1][:, 2].max(), hv[-1][:, 2].max())
    def half(u, sd): q = hv[sd]; o = np.argsort(q[:, 2]); return gaussian_filter(np.interp(np.clip(u, lo_u + 0.0002, hi_u - 0.0002), q[o, 2], q[o, 0]), 0.4, mode='nearest')
    st = np.r_[0.279 + (hi_u - 0.279) * np.cos(np.radians([0, 14, 28, 42, 57, 73])), 0.2770, 0.2660, 0.2530, 0.2360, 0.2170, 0.1960, 0.1750, 0.1540, 0.1330, 0.1120, 0.0940, 0.0790, 0.0750, 0.0600, 0.0430, 0.0280, (0.018 - (0.018 - lo_u) * np.cos(np.radians([80, 62, 45, 29, 14, 0])))]; hl, hm = half(st, 1), half(st, -1); mid = (hl + hm) / 2; hw = (hl - hm) / 2; hw = np.maximum(hw, 0.0); end = np.sqrt(np.clip(1 - ((st - 0.279) / (hi_u - 0.279)).clip(0, 1) ** 2.0, 0, 1)); hw = np.where(st > 0.279, half(np.array([0.279]), 1)[0] / 2 * end - half(np.array([0.279]), -1)[0] / 2 * end, hw); end = np.sqrt(np.clip(1 - ((0.018 - st) / (0.018 - lo_u)).clip(0, 1) ** 2.0, 0, 1)); hw = np.where(st < 0.018, half(np.array([0.018]), 1)[0] / 2 * end - half(np.array([0.018]), -1)[0] / 2 * end, hw); mid = np.where(st > 0.29, np.interp(0.288, st[::-1], mid[::-1]), mid)
    out = np.vstack([np.column_stack([mid + hw, st]), np.column_stack([mid - hw, st])[::-1]]); nr = np.zeros_like(out); d = np.roll(out, -1, 0) - np.roll(out, 1, 0); nr = nz(np.column_stack([-d[:, 1], d[:, 0]])); nr = nr * np.sign((nr * (out - [0, 0.14])).sum(1).mean())
    su = SU(out[:, 1]); gy = np.where(out[:, 1] < 0.0770, 0.0, np.interp(out[:, 1], [0.0770, 0.080, 0.112, 0.150, 0.185, 0.225, 0.262, 0.301], [0.0125, 0.0130, 0.0105, 0.0035, 0.0, 0.0004, 0.0035, 0.0125])); hh = out[:, 1] < 0.0770; low = np.where(hh, su - 0.0135, gy + 0.0)
    rw = [(-0.0030, su + 0.0032), (0.0044, su + 0.0032), (0.0050, su + 0.0024), (0.0050, su - 0.0008), (0.0034, su - 0.0015), (0.0044, su - 0.0024), (0.0040, np.where(hh, su - 0.0125, np.maximum(gy + 0.0045, su - 0.0125))), (0.0030, gy)]; hx = 0.0022 * sm(0.035, 0.010, out[:, 1]); Rr = np.stack([np.column_stack([out[:, 0] + nr[:, 0] * (o + hx), y, out[:, 1] + nr[:, 1] * (o + hx)]) for o, y in rw]); w = grid(Rr, None, True, False, DW, WALL); w.loc = w.P.copy(); w.W = bones(w.P); w.rows = Rr
    if (nz(w.N()) * (w.P - np.array([0, 0.01, 0.14]))).sum() < 0: w.F, w.T = w.F[:, ::-1].copy(), w.T[:, ::-1].copy()
    O.append(w); n = len(st); lo = Rr[-1]; Q = np.stack([lo[:n], lo[::-1][:n]], 1); un = grid(Q, None, False, False, D * 2.0, UNDER); un.loc = un.P.copy(); un.W = bones(un.P)
    if un.N()[:, 1].mean() > 0: un.F, un.T = un.F[:, ::-1].copy(), un.T[:, ::-1].copy()
    O.append(un)
    # eyelets and laces
    ek = np.array([10.55, 11.75, 12.95, 14.10, 15.6, 17.8, 20.2]); eo = np.array([GAP(q) + 0.0078 for q in ek]); aL = arc(ek, eo); EP = {s_: place(ek, s_ * aL) for s_ in (1, -1)}; EN = {s_: local_n(ek, s_ * aL) for s_ in (1, -1)}; MN = local_n(ek, np.zeros(len(ek))); MP = place(ek, np.zeros(len(ek)))
    for s_ in (1, -1):
        for i in range(len(ek)): p, n_ = EP[s_][i], EN[s_][i]; t1 = nz(np.cross(n_, [0.3, 1, 0.2])); t2 = np.cross(n_, t1); a = np.arange(8) * np.pi / 4; c = lambda r, h: p + n_ * h + (t1 * np.cos(a)[:, None] + t2 * np.sin(a)[:, None]) * r; e = grid(np.stack([c(0.0040, 0.0004), c(0.0033, 0.0014), c(0.0021, 0.0011), c(0.0004, -0.0006)]), None, True, False, D * 0.8, EYE); e.loc = e.P.copy(); e.W = bones(e.P); outward(e, None, c=(p - n_ * 0.02, np.zeros(3))); O.append(e)
    def cord(A, nA, B_, nB, lift, k=7):
        t = np.linspace(0, 1, k)[:, None]; P = A * (1 - t) + B_ * t; N = nz(nA * (1 - t) + nB * t); b = 4 * t * (1 - t); P = P + N * (0.0012 + b * lift); P[0] = A - nA * 0.0010; P[-1] = B_ - nB * 0.0010; g = grid(tube(P, N, 0.00165, 5, 0.80), None, True, False, D * 0.8, LACE); g.loc = g.P.copy(); g.W = bones(g.P); return outward(g, None, c=(P.mean(0) - N.mean(0) * 0.004, np.zeros(3))) if 0 else fix(g, P)
    def fix(g, P):
        N = g.N(); c = P[np.abs(g.P[:, None] - P[None]).sum(2).argmin(1)]
        if ((g.P - c) * N).sum() < 0: g.F, g.T = g.F[:, ::-1].copy(), g.T[:, ::-1].copy()
        return g
    O.append(cord(EP[-1][0], EN[-1][0], EP[1][0], EN[1][0], 0.0026))
    for i in range(len(ek) - 1):
        for s_ in (1, -1): O.append(cord(EP[s_][i], EN[s_][i], EP[-s_][i + 1], EN[-s_][i + 1], 0.0040 + (0.0016 if (s_ > 0) == (i % 2 == 0) else -0.0010)))
    for p in O: p.P = Ft.out(p.loc)
    # turning to the world keeps the orientation only if (o, y, d) is right-handed
    if np.linalg.det(np.stack([Ft.o, [0, 1, 0], Ft.d])) < 0:
        for p in O: p.F, p.T = p.F[:, ::-1].copy(), p.T[:, ::-1].copy()
    return O, Ft
def mirrored(m):
    """the other foot: same picture, mirrored geometry, bones of the other side"""
    W = m.W.copy(); W[:, 25:29], W[:, 29:33] = m.W[:, 29:33], m.W[:, 25:29]; o = Mesh(m.P * [-1, 1, 1], m.F[:, ::-1].copy(), m.T[:, ::-1].copy(), m.U, W, m.tag); return o
LEATHER, WELTC, RUBBER, CORD = '#5c3c25', '#8d6a43', '#2b2320', '#b08a52'
def paint(C, Ft, D=0.00100, welt_=None):
    """leather, seams, creases, dust, laces, metal, rubber; writes into the garment canvas"""
    g = C.on(UPPER); w = C.on(WALL); un = C.on(UNDER); la = C.on(LACE); ey = C.on(EYE); al = g | w | un | la | ey
    if not al.any(): return
    X = C.p - Ft.h; x, y, u = (X * Ft.o).sum(-1), C.p[..., 1], (X * Ft.d).sum(-1); pt = lambda q, a, p=0.0: Ft.out(place(q, a, p)); hs = lambda m: 0; ln = lin(np.array([1.0])); r = np.random.default_rng(6)
    def edge(P, hi=0.0011, side=1, rows=(0.0022,), col='#d8c49a', plate=0.022, dark=0.35):
        """the edge of an upper layer of leather: a step, a dark cut edge, stitches behind it"""
        c = Curve(P); yy, xx, a, l, _ = c.at(C, plate, g); a = a * side; px = C.px[yy, xx]; q = np.clip(a / (px * 1.4) + 0.5, 0, 1); C.h[yy, xx] += (hi * q * np.exp(-np.clip(a, 0, 1) / (plate * 0.45))).astype('f4'); C.w[yy, xx] += (0.32 * np.exp(-((a - 0.0010) / 0.0009) ** 2) - dark * np.exp(-((a + 0.0006) / 0.0010) ** 2)).astype('f4')
        for k in rows: C.stitch(None, k * side, g, col, L=0.0031, wide=0.0009, curve=c)
    n = 60; A = np.linspace(-2.7, 2.7, n); q_cap = u2q(0.2420 - 0.0065 * (1 - np.cos(A))); cap = pt(q_cap, A); c0 = Curve(cap); yy, xx, a, l, d_ = c0.at(C, 0.01, g); 
    # which side of the line is the toe?
    sg = np.sign(np.median(np.sign(u[yy, xx] - np.interp(l / c0.L, np.linspace(0, 1, n), 0.2420 - 0.0065 * (1 - np.cos(A)))) * np.sign(a) + 1e-9)) or 1; edge(cap, 0.0013, sg, (0.0024, 0.0052))
    for s_ in (1, -1):
        t = np.linspace(0, 1, 40); uu = np.interp(t, [0, 0.25, 0.6, 1], [0.2030, 0.1960, 0.1690, 0.1290]); aa = np.interp(t, [0, 0.25, 0.6, 1], [0.10, 0.62, 1.55, 2.55]) * s_; P = pt(u2q(uu), aa); cv = Curve(P); yy, xx, a, l, _ = cv.at(C, 0.008, g); sd = np.sign(np.median(np.sign(np.interp(l / cv.L, t, uu) - u[yy, xx]) * np.sign(a)) + 1e-9); edge(P, 0.0012, sd, (0.0024, 0.0050))
        q = np.linspace(10.0, 24.6, 50); ga = np.array([GAP(k) for k in q]); P = pt(q, arc(q, s_ * (ga + 0.0010))); cv = Curve(P); yy, xx, a, l, _ = cv.at(C, 0.02, g); an = np.abs(a); C.w[yy, xx] += (0.30 * np.exp(-(a / 0.0011) ** 2)).astype('f4')
        for o in (0.0028, 0.0150): Q = pt(q, arc(q, s_ * (ga + o))); C.stitch(Q, 0, g, '#d8c49a', L=0.0031, wide=0.0009)
        q = np.linspace(15.2, 22.5, 40); P = pt(q, s_ * np.interp(q, [15, 18, 20, 22.5], [2.02, 2.05, 2.25, 2.62])); cv = Curve(P); yy, xx, a, l, _ = cv.at(C, 0.008, g); sd = np.sign(np.median(np.sign(0.03 - u[yy, xx] + 0.001 * 0) * np.sign(a)) + 1e-9); edge(P, 0.0010, sd, (0.0022, 0.0046))
    # creases where the foot bends, wrinkles at the ankle
    for i, u0 in enumerate((0.2300, 0.2215, 0.2130, 0.2065)): A = np.linspace(-1.7, 1.7, 30); P = pt(u2q(u0 - 0.006 * np.abs(A) ** 1.6 + 0.0016 * np.sin(A * 3.1 + i)), A); C.fold(P, 0.0026, -0.00105 * (1.0, 0.8, 0.9, 0.55)[i], g, 0.1, 40 + i)
    for i, q0 in enumerate((16.2, 18.0, 19.6)): A = np.linspace(0.75, 2.3, 24); [C.fold(pt(q0 + 0.5 * np.sin(A * 2 + i), s_ * A), 0.0045, -0.0011, g, 0.2, 60 + i) for s_ in (1, -1)]
    leather = tile('brown_leather', 420, DU); lp_ = np.stack([x, y, u], -1); ln3 = np.stack([(C.n * Ft.o).sum(-1), C.n[..., 1], (C.n * Ft.d).sum(-1)], -1); wt = np.nan_to_num(np.abs(ln3)) ** 4; wt = wt / (wt.sum(-1, keepdims=True) + 1e-6); mir = lambda v, n_: np.abs((v % (2 * n_)) - n_) % n_; pick = lambda a, b: bil(leather, mir(a / DU + 700, leather.shape[1] - 1), mir(b / DU + 700, leather.shape[0] - 1)); lum_ = wt[..., 0] * pick(u, y) + wt[..., 1] * pick(x + 0.21, u) + wt[..., 2] * pick(x + 0.37, y); n3 = lambda f, sd, o=3: (lambda q: ((q - q[g].mean()) / (q[g].std() + 1e-6)).astype('f4'))(noise(lp_, f, sd, o)); pore = lum_ / gaussian_filter(lum_, 3.0) - 1; pat = n3(28, 71); fine = n3(420, 72, 2); base = hexl(LEATHER); low = sm(0.016, 0.002, y - SU(np.clip(u, 0, 0.30)) - 0.002) ; toe = sm(0.245, 0.285, u); C.h[g] += (0.00016 * np.clip(pore, -0.4, 0.4) + 0.000035 * fine)[g]; cav = C.cavity((2.0, 0.6), (6.0, 0.4)); wear = C.w + 0.10 * pat + np.clip(-cav / 0.0006, -1, 1) * 0.18; cc = base * (1.0 + 0.16 * pat + 0.5 * np.clip(pore, -0.3, 0.5))[..., None]; cc = cc * (1 + np.clip(wear, -0.75, 0.9))[..., None]; scr = np.zeros_like(C.h)
    for i in range(70): uu = 0.262 + 0.030 * r.random(); aa = r.uniform(-1.5, 1.5); ll = r.uniform(0.004, 0.016); th_ = r.uniform(-0.9, 0.9); P = pt(u2q(np.clip(uu + np.linspace(-1, 1, 7) * ll / 2 * np.sin(th_), 0.2, 0.2955)), aa + np.linspace(-1, 1, 7) * ll / 2 * np.cos(th_) / 0.035); cv = Curve(P); yy, xx, a, l, _ = cv.at(C, 0.002, g); np.maximum.at(scr, (yy, xx), (np.exp(-(a / 0.00045) ** 2) * r.uniform(0.3, 1.0)).astype('f4'))
    rub_ = 0.5 + 0.5 * np.tanh(0.95 * n3(95, 73, 5) - 0.9); scuff = np.clip(rub_ * (0.10 + 0.75 * toe) + 0.75 * scr, 0, 1); cc = cc * (1 - 0.34 * scuff[..., None]) + hexl('#94714d') * 0.34 * scuff[..., None]; C.h[g] -= (0.00012 * scr)[g]; dust = np.clip(low * (0.7 + 0.25 * pat), 0, 1) * 0.55; cc = cc * (1 - dust[..., None]) + hexl('#94826a') * dust[..., None]; tg = (np.abs(arc_of(C, Ft, g)) < 1)
    C.col[g] = np.clip(cc, 0.004, 1)[g]; C.ro[g] = np.clip(0.50 + 0.10 * pat - 0.10 * toe + 0.22 * dust + 0.20 * scuff - 0.10 * np.clip(wear, 0, 1), 0.30, 0.95)[g]
    # welt, midsole, rubber
    su = SU(np.clip(u, 0, 0.30)); dy = y - su; top = w & (C.n[..., 1] > 0.6); welt = w & (dy > -0.0012); mid_ = w & ~welt & (dy > -0.0030); rub = w & ~welt & ~mid_; gn = C.noise((0.7, 1.0), (2.2, 0.5), seed=75); slow = C.noise((16, 1.0), seed=76); cw = hexl(WELTC) * (1 + 0.07 * gn + 0.10 * slow)[..., None]; cw = cw * np.where(top, 1.0, 0.66)[..., None]; C.col[welt] = cw[welt]; C.ro[welt] = 0.66; C.col[mid_] = (hexl('#4a3526') * (1 + 0.06 * gn)[..., None])[mid_]; C.ro[mid_] = 0.7; C.h[mid_] -= 0.0006; C.col[rub] = (hexl(RUBBER) * 1.15 * (1 + 0.06 * gn + 0.06 * slow)[..., None])[rub]; C.ro[rub] = 0.78; C.h[rub] += (0.00003 * gn)[rub]
    groove = (np.abs(((u * 1000) % 13.0) - 6.5) < 1.6) & rub & (y < 0.0085) & ((u > 0.13) | (u < 0.074)); C.h[groove] -= 0.0022; C.col[groove] *= 0.40; ln_ = rub & (np.abs(y - 0.0155) < 0.0006) & (u < 0.076); C.h[ln_] -= 0.0008; C.col[ln_] *= 0.5; d2 = np.clip(sm(0.010, 0.001, y) * 0.34 + 0.10 * np.clip(slow, -1, 1.5) * sm(0.020, 0.0, y) + 0.05 * gn, 0, 0.42) * rub * ~groove; C.col[rub] = (C.col * (1 - d2[..., None]) + hexl('#75685a') * d2[..., None])[rub]; C.ro[rub] = np.clip(C.ro + 0.25 * d2, 0, 0.95)[rub]
    if welt_ is not None: C.stitch(welt_, 0, w, '#d6c39a', L=0.0046, wide=0.0012, seed=88)
    C.col[un] = hexl('#4a4038') * 0.8; bl = un & (((np.floor(u / 0.011) + np.floor(x / 0.013)) % 2) < 1); C.h[bl] += 0.002; C.ro[un] = 0.9
    # laces: braided cord
    ub = C.uv[..., 1] * D * 0.8; vb = C.uv[..., 0] * D * 0.8; br = np.sin(2 * np.pi * (ub / 0.0022 + vb / 0.0034)) * np.sin(2 * np.pi * (ub / 0.0022 - vb / 0.0034)); C.h[la] += (0.00022 * br)[la]; C.col[la] = (hexl(CORD) * (0.86 + 0.22 * br + 0.10 * C.noise((4, 1.0), seed=78))[..., None])[la]; C.ro[la] = 0.86
    q = (C.th * (g | w))[..., None]; C.col = (C.col * (1 - q) + C.thc * (1 - 0.35 * dust[..., None]) * q).astype('f4'); C.ro = np.where(g | w, C.ro * (1 - q[..., 0]) + 0.85 * q[..., 0], C.ro).astype('f4')
    C.col[ey] = hexl('#8f7444') * 0.9; C.metal[ey] = 1.0; C.ro[ey] = 0.42; C.th[al] = np.where((g | w)[al], C.th[al], 0)
def arc_of(C, Ft, g): return np.ones((C.size, C.size)) * 2
def solids(O):
    """both boots as one mesh each for shadows"""
    L = join_mesh(O); return [L, mirrored(L)]
def parts_(V):
    """pieces with their own place on the sheet, and the pieces that share a place with one of them (eyelets, laces)"""
    O, Ft = build(V); own, rest, first = [], [], {}
    for p in O:
        t = int(p.tag[0])
        if t in (LACE, EYE) and t in first: rest.append((p, first[t]))
        else: first[t] = len(own); own.append(p)
    return own, rest, Ft
