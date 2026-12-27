"""Hero hands, wrists and collar bones: the smooth base mesh, photographed skin, knuckle folds, creases, tendons, veins, nails. Paints the right square of the skin sheet; the right hand is the mirror picture of the left one."""
from herohead import *
import handrest
HAND, FORE, NECK = 6, 7, 8
ZR = 1024; KH = 3820.0                                   # pixels per unit of the photograph for the hand
class Frame:
    """joints and directions of the left hand"""
    def __init__(s, V):
        s.wr, s.el = H.joint(V, 'joint-l-hand'), H.joint(V, 'joint-l-elbow'); s.J = {f: np.array([H.joint(V, f'joint-l-finger-{f}-{k}') for k in range(1, 5)]) for f in range(1, 6)}; K = {f: s.J[f][0] for f in s.J}; n = nz(np.cross(K[2] - s.wr, K[5] - s.wr)); b = sum(np.cross(s.J[f][2] - s.J[f][1], s.J[f][3] - s.J[f][2]) for f in (2, 3, 4)); mid = s.J[3][3] - K[3]; s.palm = n if n @ np.cross(b, mid) > 0 else -n; s.fwd = nz(K[3] - s.wr); s.side = nz(np.cross(s.palm, s.fwd)); s.side = s.side if s.side @ (K[2] - K[5]) > 0 else -s.side; s.bend, s.back = {}, {}
        for f, j in s.J.items():
            a = nz(j[3] - j[0]); q = np.cross(j[2] - j[1], j[3] - j[2]) + np.cross(j[1] - j[0], j[2] - j[1]); q = nz(q - a * (q @ a)); d = nz(np.cross(a, q)); ref = -s.palm if f > 1 else nz(-s.palm + 0.9 * s.side); d = d if d @ ref > 0 else -d; s.bend[f], s.back[f] = q, d
def hand_piece(B, F, at=(6, 6)):
    """left hand with nails and wrist, collar bones"""
    f = BG['body']; T = np.array([BT[t].mean(0) for _, t in f]); P = np.array([B.V[q].mean(0) for q, _ in f]); L = P[:, 0] > 0; d = nz(F.el - F.wr); s = (P - F.wr) @ d; hand = np.flatnonzero((T[:, 0] > .565) & (T[:, 1] < .205) & (P[:, 0] > .3) & (P[:, 1] < 1.3) & (T[:, 0] < .768)); rest = L & (s > -0.05) & (s < 0.085) & (np.linalg.norm(P - F.wr, axis=1) < .13); rest[hand] = False; fore = np.flatnonzero(rest)
    lo = T[hand].min(0) - 0.004; hi = T[hand].max(0) + 0.004; hu = lambda t: np.column_stack([(t[:, 0] - lo[0]) * KH + at[0], (hi[1] - t[:, 1]) * KH + at[1]]); lf, hf = np.array([.709, .790]), np.array([.756, .866]); fu = lambda t: np.column_stack([(t[:, 0] - lf[0]) / (hf[0] - lf[0]) * 236 + 780, (hf[1] - t[:, 1]) / (hf[1] - lf[1]) * 400 + 270]); O = [B.piece(hand, hu, HAND), B.piece(fore, fu, FORE)]
    return O
def neck_piece(B, chest):
    lo, hi = np.array([.200, .770]), np.array([.562, .974]); return B.piece(chest, lambda t: np.column_stack([(t[:, 0] - lo[0]) * 1345 + 8, (hi[1] - t[:, 1]) * 1345 + 742]), NECK)
def mirrored(m):
    W = H.swap(m.W); o = Mesh(m.P * [-1, 1, 1], m.F[:, ::-1].copy(), m.T[:, ::-1].copy(), m.U, W, m.tag); o.nor = m.nor * [-1, 1, 1]; o.N = lambda: o.nor; o.v, o.bt = m.v, m.bt; return o
def rigged(m, V):
    """a finished left hand (and collar bones) with a bone for every finger joint: weights of the nearest place of the smooth body"""
    B = Body(V, H.fine()); d, i = cKDTree(B.P).query(m.P, k=4); w = 1 / (d + 1e-5); w /= w.sum(1, keepdims=True); m.W = np.einsum('ij,ijk->ik', w, B.W[i]); return m
def heal(col, mask, s=16, lo=0.80):
    """dark or bright specks that the photograph shows at its borders take the tone of their surroundings"""
    m = mask.astype('f4'); f = lambda a, w: gaussian_filter(a * w, s) / (gaussian_filter(w, s) + 1e-4); L = lum(col); q = f(L, m); bad = mask & ((L < lo * q) | (L > q / lo)); bad = gaussian_filter(bad.astype('f4'), 1.5) > 0.12; w = m * (~bad); fill = np.dstack([f(col[..., i], w) for i in range(3)]); k = np.clip(gaussian_filter(bad.astype('f4'), 1.2) * 1.6, 0, 1)[..., None] * m[..., None]; return col * (1 - k) + fill * k
def paint_hand(V, k, M, F, solids, goal):
    """-> canvas of the right square"""
    r = np.random.default_rng(9); C = Canvas(M, ZR, {HAND: 0.00042, FORE: 0.0004, NECK: 0.0007}); p, n = C.p.astype('f4'), C.n; hd, fo, nk = (C.on(t) for t in (HAND, FORE, NECK)); skin = hd | fo | nk; uvb, _ = texel(M, ZR, M.bt[M.T]); ph = 0
    for f, w in k['photo']: im = skin_photo(f); ph = ph + w * bil(im, uvb[..., 0] * im.shape[1], (1 - uvb[..., 1]) * im.shape[0])
    H2 = Hair2D(p, n, C.cov); C.px2 = (np.clip(gaussian_filter(H2.sx, 1.0), 1.5e-4, 1.2e-3), np.clip(gaussian_filter(H2.sy, 1.0), 1.5e-4, 1.2e-3)); th = lambda f, s, o=3: noise(p, f, s, o) - 0.5; ht = np.zeros((ZR, ZR), 'f4'); col = heal(ph.astype('f4'), nk)
    # the photograph: its blotches of light fade, its hue comes closer to the face
    L = lum(col)
    for m, g in ((hd, goal * np.array([0.90, 0.82, 0.78])), (fo, goal * np.array([0.90, 0.84, 0.80])), (nk, goal * np.array([0.98, 0.93, 0.91]))):
        lo = gaussian_filter(np.where(m, L, 0), 30) / (gaussian_filter(m.astype('f4'), 30) + 1e-3); L0 = np.median(L[m]); c = col * ((np.clip(lo, 0.02, 1) / L0) ** -0.55)[..., None]; hue = c / (lum(c)[..., None] + 1e-4); hm = np.median(hue[m], 0); hue = hm + (hue - hm) * 0.55; c = hue * lum(c)[..., None]; c = tone(c, m, g); col = np.where(m[..., None], c, col)
    back = np.zeros((ZR, ZR), 'f4'); back = ((p - 0) * 0).sum(-1); back = (n @ (-F.palm)); red = np.zeros((ZR, ZR), 'f4'); crease = np.zeros_like(red); dark = np.zeros_like(red); lin_ = lambda d, w: np.exp(-(d / w) ** 2)
    own = np.argmax(np.stack([-np.min([np.linalg.norm(p - (j[i] + np.clip(((p - j[i]) @ (j[i + 1] - j[i])) / ((j[i + 1] - j[i]) @ (j[i + 1] - j[i])), 0 if i else -0.4, 1)[..., None] * (j[i + 1] - j[i])), axis=-1) for i in range(3)], axis=0) for f, j in F.J.items()], 0), 0) + 1
    for f, j in F.J.items():
        m = hd & (own == f); d_, b_ = F.back[f], F.bend[f]; dors = np.where(m, sm(-0.10, 0.55, n @ d_), 0); pal = np.where(m, sm(0.15, 0.70, -(n @ d_)), 0); w_ = 0.0088 if f > 1 else 0.0105; w_ = w_ * (0.86 if f == 5 else 1)
        for q in (1, 2):
            a = nz(nz(j[q + 1] - j[q]) + nz(j[q] - j[q - 1])); s = (p - j[q]) @ a; t = (p - j[q]) @ b_; e = np.exp(-(s / 0.0085) ** 2) * dors; red += 0.55 * np.exp(-(s / 0.0060) ** 2 - (t / 0.007) ** 2) * dors
            lines = [(-0.0052, .55, .35), (-0.0034, .9, .20), (-0.0016, 1, .05), (0.0004, 1, -.03), (0.0022, .95, -.12), (0.0042, .65, -.28)] if q == 1 else [(-0.0024, .7, .14), (-0.0006, 1, .02), (0.0013, .8, -.08)]
            for i, (o, h, cv) in enumerate(lines): g = lin_(s - o - cv * t * t / 0.012 - 0.00035 * np.sin(t * 900 + 2.1 * i + f), 0.00042 + 0.00022 * h) * sm(w_ * 1.05, w_ * 0.35, np.abs(t)) * dors * h; crease += g * (0.85 if q == 1 else 0.6)
            ht += (0.00040 * np.exp(-((s - 0.0002) / 0.0058) ** 2 - (t / 0.0055) ** 2) * dors * (1 if q == 1 else 0.5)).astype('f4')
        for q, wd in ((0, 0.82 * np.linalg.norm(j[1] - j[0])), (1, 0.0), (2, 0.0)):
            if q == 0 and f == 1: continue
            a = nz(j[q + 1] - j[q]) if q == 0 else nz(nz(j[q + 1] - j[q]) + nz(j[q] - j[q - 1])); s = (p - j[q]) @ a - wd; t = (p - j[q]) @ b_; pair = ((-0.0011, 1), (0.0012, .85)) if q < 2 else ((0, 1),)
            for o, h in pair: crease += 0.95 * h * (0.6 * lin_(s - o * (1 + 60 * t) + 0.10 * t * t / 0.01 - 0.00025 * np.sin(t * 800 + f + q), 0.00055) + 0.4 * lin_(s - o, 0.0017)) * pal * sm(w_ * 1.1, w_ * 0.6, np.abs(t))
        tip = np.exp(-(np.linalg.norm(p - j[3], axis=-1) / 0.011) ** 2) * m; red += 0.50 * tip
    # knuckles of the fist, tendons, veins
    db = hd & (back > 0.1); fade = np.where(hd | fo, sm(0.15, 0.75, back), 0)
    for f in (2, 3, 4, 5):
        c = F.J[f][0] - F.palm * 0.012; d = np.linalg.norm(p - c, axis=-1); red += 0.42 * np.exp(-(d / 0.0085) ** 2) * fade; ht += (0.0007 * np.exp(-(d / 0.0075) ** 2) * fade).astype('f4'); a, b = c, F.wr - F.palm * 0.015 + F.side * (3.4 - f) * 0.0065; u = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1.2); e = np.linalg.norm(p - (a + u[..., None] * (b - a)) - (((p - (a + u[..., None] * (b - a))) @ F.palm)[..., None] * F.palm), axis=-1); ht += (0.00075 * lin_(e, 0.0021) * sm(0.02, 0.14, u) * sm(1.0, 0.55, u) * fade).astype('f4')
        for i, o in enumerate((-0.0022, 0.0004, 0.0030)): s = (p - c) @ F.fwd; t = (p - c) @ F.side; crease += 0.38 * lin_(s - o - 0.0005 * np.sin(t * 700 + i * 2 + f), 0.0005) * np.exp(-(t / 0.0065) ** 2) * fade
    loc = lambda x, y: F.wr + F.fwd * y + F.side * x - F.palm * 0.014; X_, Y_ = (p - F.wr) @ F.side, (p - F.wr) @ F.fwd
    vein = np.zeros_like(ht)
    for q in ([(0.004, -0.09), (0.006, -0.03), (0.012, 0.018), (0.017, 0.045), (0.013, 0.074)], [(0.011, 0.016), (0.001, 0.036), (0.002, 0.072)], [(-0.012, -0.05), (-0.013, 0.004), (-0.008, 0.032), (-0.013, 0.066)], [(-0.008, 0.032), (0.001, 0.045), (0.003, 0.07)], [(0.017, 0.045), (0.026, 0.060)]): q = np.array(q, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = np.linspace(0, l[-1], 700); from scipy.interpolate import PchipInterpolator as Pc_; Q = np.column_stack([Pc_(l, q[:, 0])(g) + 0.0009 * np.sin(g * 170) + 0.0005 * np.sin(g * 410 + 1), Pc_(l, q[:, 1])(g)]); e = cKDTree(Q).query(np.stack([X_, Y_], -1)[hd | fo])[0]; z = np.zeros_like(ht); z[hd | fo] = np.exp(-(e / 0.0019) ** 2); vein = np.maximum(vein, z)
    vein = vein * fade; ht += (0.00042 * vein).astype('f4'); col = col * (1 - vein[..., None] * np.array([0.085, 0.035, 0.010]))
    # lines of the palm
    pal = np.where(hd, sm(0.10, 0.55, -back), 0)
    for q, h in (([(0.036, 0.062), (0.024, 0.058), (0.006, 0.050), (-0.012, 0.042), (-0.026, 0.030)], 1.0), ([(-0.040, 0.058), (-0.022, 0.066), (-0.004, 0.071), (0.010, 0.078), (0.016, 0.090)], 1.0), ([(0.036, 0.061), (0.022, 0.050), (0.011, 0.032), (0.007, 0.014), (0.010, 0.002)], 1.15), ([(-0.002, 0.010), (-0.001, 0.035), (0.001, 0.060)], 0.45), ([(-0.024, -0.004), (0, -0.003), (0.024, -0.006)], 0.8), ([(-0.024, -0.010), (0, -0.0095), (0.024, -0.012)], 0.5)): q = np.array(q, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = np.linspace(0, l[-1], 500); Q = np.column_stack([Pc_(l, q[:, i])(g) + 0.0005 * np.sin(g * (230 + 40 * i) + h * 9) for i in (0, 1)]); m = hd | fo; e, i = cKDTree(Q).query(np.stack([X_, Y_], -1)[m]); z = np.zeros_like(ht); u = g[i] / l[-1]; z[m] = (0.62 * np.exp(-(e / 0.00065) ** 2) + 0.38 * np.exp(-(e / 0.0022) ** 2)) * (0.72 + 0.28 * np.sin(u * 23 + h * 5)) * sm(0, 0.12, u) * sm(1, 0.85, u) * h; crease += z * np.where(m, sm(0.0, 0.5, -back), 0)
    # fine folds everywhere, pores, hairs
    crease = np.clip(crease, 0, 1.6); d1, r1 = worley((ZR, ZR), 5, 51); d2, r2 = worley((ZR, ZR), 9, 52); cell = np.clip(d1 / 3.4, 0, 1.3) ** 2; rough = np.where(nk, 0.35, 0.55 + 0.45 * fade); fine = th(900, 54, 2); ht -= ((0.000055 * cell + 0.00004 * (d2 < 1.3)) * rough + 0.00006 * fine * rough + 0.00030 * crease).astype('f4'); line = np.sin(((p - F.wr) @ nz(F.fwd + 0.7 * F.side)) * 5200 + 6 * th(120, 55)) + np.sin(((p - F.wr) @ nz(F.fwd - 0.7 * F.side)) * 5200 + 6 * th(120, 56)); ht += (0.000022 * line * fade).astype('f4'); col = col * (1 - 0.23 * crease[..., None] * np.array([0.75, 1.0, 1.0])) * (1 - (0.05 * cell * rough)[..., None]); red = np.clip(red + 0.40 * th(45, 57) + 0.25 * th(170, 58), -0.4, 1.0); col = col * np.exp(red[..., None] * np.array([0.03, -0.20, -0.17])); pig = 0.12 * th(30, 59) + 0.10 * th(500, 60, 2); col = col * np.exp(pig[..., None] * np.array([0.8, 1.0, 1.15])); pc = np.where(hd, sm(0.15, 0.75, -back), 0); col = col * (1 + pc[..., None] * np.array([0.12, 0.08, 0.10]))
    for i in range(26): j = r.choice(np.flatnonzero(skin & (back > 0))); c = p.reshape(-1, 3)[j]; s_ = r.uniform(0.0004, 0.0011); d = np.linalg.norm(p - c, axis=-1); col = col * (1 - (r.uniform(0.15, 0.40) * np.exp(-(d / s_) ** 2))[..., None] * np.array([0.8, 1.0, 1.05]))
    if k['sex'] > 0.5:
        w = np.where(fo, sm(-0.4, 0.4, back), 0) * 0.9 + np.where(hd, fade * sm(0.058, 0.012, Y_) * 0.40, 0); X = H2.roots(w.astype('f4'), 2300, r); q = nz(F.wr - F.el); rnd = r.standard_normal((len(X), 3)) * 0.35; H2.draw(X, r.uniform(0.004, 0.010, len(X)), lambda a, b, t: q - F.side * 0.9 + rnd, 5, 0.00007, r.uniform(0.10, 0.34, len(X)), 0.5, 0.2); hr = np.clip(H2.out, 0, 1)[..., None]; hc = lin(np.array([int(k['hair'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0) * 1.4; col = col * (1 - 0.7 * hr) + hc * 0.7 * hr
    ro = np.where(skin, 0.60 + 0.05 * th(80, 61) + 0.04 * cell - 0.05 * crease - 0.05 * np.clip(red, 0, 1), 0.6); thin = np.where(skin, 0.30, 0)
    for f, j in F.J.items(): thin = np.maximum(thin, np.where(hd & (own == f), 0.55, 0))
    # nails
    nm = gaussian_filter(np.clip(mask('mpfb_fingernails')(uvb), 0, 1).astype('f4') * hd, 0.6)
    for f, j in F.J.items():
        m = (nm > 0.5) & (own == f)
        if m.sum() < 30: print('no nail', f, int(m.sum())); continue
        a = nz(j[3] - j[2]); nn = nz(n[m].mean(0)); a = nz(a - nn * (a @ nn)); b = np.cross(nn, a); o = p[m].mean(0); X = np.column_stack([(p[m] - o) @ b, (p[m] - o) @ a]); (x0, y0), (x1, y1) = np.percentile(X, 1.0, 0), np.percentile(X, 99.0, 0); print('nail', f, 'mm', round((x1 - x0) * 1000, 1), round((y1 - y0) * 1000, 1), int(m.sum()), 'px') if k.get('say') else 0
        g = hd & (np.linalg.norm(p - o, axis=-1) < 0.016) & (n @ nn > 0.05); x, y = (p - o) @ b, (p - o) @ a; tx = (x - (x0 + x1) / 2) / ((x1 - x0) / 2); ty = (y - y0) / (y1 - y0); q = np.where(ty < 0.5, np.hypot(tx, np.clip(0.42 - ty, 0, 9) / 0.42 * 0.94), np.abs(tx)); q = np.where(ty > 0.9, np.maximum(q, 1 + (ty - 1.0) * 1.2), q); plate = sm(1.03, 0.95, q) * g; edge = 0.955 - 0.085 * (1 - np.clip(tx, -1, 1) ** 2) + 0.012 * np.sin(tx * 5 + f); base = goal * np.array([1.08, 0.88, 0.86]); c = np.broadcast_to(base, (ZR, ZR, 3)).copy(); lun = sm(0.03, -0.03, np.hypot(tx * 0.52, ty - 0.02) - 0.24); c = c * (1 - 0.22 * lun[..., None]) + 0.22 * lun[..., None] * np.array([0.70, 0.56, 0.50]); fr = sm(-0.02, 0.03, ty - edge); c = c * (1 - 0.62 * fr[..., None]) + 0.62 * fr[..., None] * np.array([0.52, 0.42, 0.33]); c = c * (1 - 0.13 * np.exp(-((ty - edge + 0.025) / 0.025) ** 2)[..., None]); rim = np.exp(-((q - 0.98) / 0.075) ** 2) * g; str_ = np.sin(tx * 24 + 0.8 * np.sin(tx * 7)); c = c * (1 + 0.025 * str_[..., None]); col = col * (1 - plate[..., None]) + c * plate[..., None]; col = col * (1 - 0.40 * rim[..., None] * np.array([0.7, 1.0, 1.0])); fold = np.exp(-((q - 1.14) / 0.10) ** 2) * g * (ty < 1.0); ht = ht * (1 - plate) + (plate * 0.00002 * str_ - 0.00026 * rim + 0.00022 * fold).astype('f4'); red = red * (1 - plate); ro = ro * (1 - plate) + 0.31 * plate; thin = np.maximum(thin, 0.5 * plate)
    C.h = ht.astype('f4'); ao = C.occlude(solids, rays=48, step=2, reach=(0.012, 0.070), mix=(0.45, 0.55)); C.ro = np.clip(ro, 0.15, 0.95).astype('f4'); C.thin = np.clip(thin, 0, 1).astype('f4'); C.col = np.clip(col, 0.002, 1).astype('f4'); return C
def handrest_w(f, q): return handrest.fw(len(BV))['l', f, q]
