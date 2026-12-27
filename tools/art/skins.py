"""Bare hands, arms and legs for everybody: the smooth base body, photographed skin as a share of the wearer's own tone, one 1024 sheet per sex.   python3 skins.py [0|1]"""
from sewing import *
import hero as HE, herohead as HH, herohand as HN
KBARE = 6; HAND_, ARM_, LEG_, FOOT_ = 1, 2, 3, 4
def hand_sheet(sex):
    """the detailed hand of the leading characters, painted for the ordinary body"""
    f = f'build/people/hand_{sex}.npz'; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', f)
    V = body(sex); k = dict(HE.WHO['jude' if sex else 'wren']()[1]); B = HH.Body(V, H.fine()); F = HN.Frame(V); O = HN.hand_piece(B, F); hand = O[0]
    if not os.path.exists(f):
        O = O + [HN.neck_piece(B, HH.parts(V)[3])]; M = HH.link(O); goal = lin(np.array([int(k['skin'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); C = HN.paint_hand(V, k, M, F, [M], goal); A, Bm = HH.sheet_of(C); np.savez_compressed(f, A=A.astype('f4'), B=Bm.astype('f4'), goal=goal)
    d = np.load(f); return B, F, k, hand, d['A'], d['B'], d['goal']
STRAP = 0.112            # metres from the middle: there the skin of the neck ends and that of the arm begins (women)
def limbs(sex, B):
    """arm with shoulder, leg down to the instep: left side"""
    V = B.V; f = BG['body']; T = np.array([BT[t].mean(0) for _, t in f]); P = np.array([V[q].mean(0) for q, _ in f]); X1 = np.array([np.abs(V[q][:, 0]).max() for q, _ in f]); X0 = np.array([V[q][:, 0].min() for q, _ in f]); bone = np.array([WT[q].mean(0) for q, _ in f]).argmax(1); j = joints(sex); L = X0 > 1e-5; chest = set(HH.parts(V)[3]); c = np.array([i in chest for i in range(len(f))])
    arm = L & (T[:, 0] > 0.44) & (T[:, 0] < 0.77) & (T[:, 1] > 0.655) & ~c & ((P[:, 1] > j['neck'][1] - 0.32) | (T[:, 0] > 0.60)) & (X1 > 0.10); own = arm.copy()
    if not sex:          # bare shoulders: two rows of the chest as well, a hair's breadth deeper. Head and arm are thinned out separately and would show slits along their common edge
        arm = arm | (L & c & (P[:, 0] > STRAP - 0.007))          # they meet under the strap of whatever leaves the shoulder bare
    def au(t):          # the forearm is far too thin on the photograph: spread out to its true width
        u, v = t[:, 0], t[:, 1]; g = 1 + 1.45 * sm(0.60, 0.70, u) + 0.35 * sm(0.70, 0.75, u); c_ = np.interp(u, [0.44, 0.60, 0.75], [0.81, 0.815, 0.826]); return np.column_stack([u * 1.0 + 0.16 * sm(0.64, 0.75, u) * 0, 1 - (c_ + (v - c_) * g)])
    leg = L & np.isin(bone, (25, 26)) & (T[:, 1] > 0.128) & (P[:, 1] < Y(sex, 0.80 if sex else 0.905)) & (T[:, 0] > 0.36); foot = L & (T[:, 0] < 0.36) & (T[:, 1] < 0.17) & (T[:, 1] > 0.05) & ((bone == 27) | (bone == 26)); flat = lambda t: np.column_stack([t[:, 0], 1 - t[:, 1]])
    A_ = B.piece(np.flatnonzero(arm), au, ARM_); deep = ~np.isin(A_.v, B.piece(np.flatnonzero(own), au, ARM_).v); A_.P = np.where(deep[:, None], A_.P - A_.nor * 0.0011, A_.P)
    return A_, B.piece(np.flatnonzero(leg), flat, LEG_), B.piece(np.flatnonzero(foot), flat, FOOT_)
def meet(col, p, a, b, near=0.004, reach=0.055):
    """two patches of skin with a common edge: each takes over half of the difference, fading out away from the edge"""
    X = p.reshape(-1, 3); C = col.reshape(-1, 3).copy(); I, J = np.flatnonzero(a), np.flatnonzero(b); I = I[cKDTree(X[J]).query(X[I], distance_upper_bound=near)[0] < near]; J = J[cKDTree(X[I]).query(X[J], distance_upper_bound=near)[0] < near]
    if len(I) < 50 or len(J) < 50: print('   no common edge', len(I), len(J)); return col
    tI, tJ = cKDTree(X[I]), cKDTree(X[J]); lI, lJ = np.log(np.maximum(C[I], 0.05)), np.log(np.maximum(C[J], 0.05)); print('   edge', len(I), len(J), 'difference', np.exp(lJ.mean(0) - lI.mean(0)).round(3))
    for z, sg in ((a, 0.5), (b, -0.5)):
        K = np.flatnonzero(z); d, i = tI.query(X[K], k=60, distance_upper_bound=reach * 2); ok = np.isfinite(d[:, 0]) & (d[:, 0] < reach * 2); K, d, i = K[ok], d[ok], np.minimum(i[ok], len(I) - 1); j = tJ.query(X[K], k=60)[1]; r = lJ[j].mean(1) - lI[i].mean(1); g = np.exp(-(d[:, :1] / reach) ** 2 * 2.0); C[K] *= np.exp(sg * r * g)
    return C.reshape(col.shape).astype(col.dtype)
def skin(sex):
    B, F, k, hand, HA, HB, goal = hand_sheet(sex); arm, leg, foot = limbs(sex, B); hand.U = hand.U / 1024.0; hand.tag[:] = HAND_; x = 'm' if sex else 'f'; s = Wear('hands_' + x, sex, SKIN); [s.add(m, None, 'jersey', dens=d) for m, d in ((hand, 1.75), (arm, 1.0), (leg, 0.86), (foot, 0.75))]; s.lay(0.72); p, n = s.p, s.b.n; j = joints(sex)
    # base texture places for the photographs
    J = s.J; uvc = J.U[J.T.ravel()] / Z2; tri = np.arange(len(J.T) * 3).reshape(-1, 3); bt = np.vstack([m.bt for m in (hand, arm, leg, foot)]); uvb = H.raster(uvc, tri, bt[J.T.ravel()], (Z2, Z2), 10)[0]; ph = 0
    for f, w in k['photo']: im = HH.skin_photo(f); ph = ph + w * bil(im, uvb[..., 0] * im.shape[1], (1 - uvb[..., 1]) * im.shape[0])
    lim = s.on(1, 2, 3); col = HN.heal(ph.astype('f4'), lim, 12); L = lum(col); r = np.random.default_rng(3 + sex); th = lambda f, q, o=3: noise(p, f, q, o) - 0.5
    for i in (1, 2, 3):
        m = s.on(i); w = m.astype('f4'); lo = gaussian_filter(np.where(m, L, 0), 26) / (gaussian_filter(w, 26) + 1e-3); L0 = np.median(L[m]); c = col * ((np.clip(lo, 0.02, 1) / L0) ** -0.62)[..., None]; hue = c / (lum(c)[..., None] + 1e-4); hm = np.median(hue[m], 0); c = (hm + (hue - hm) * 0.6) * lum(c)[..., None]; c = c / np.median(c[m], 0); col = np.where(m[..., None], np.clip(c, 0.3, 2.2), col)
    add = np.zeros((Z2, Z2), 'f4'); q = p.copy(); q[..., 0] = np.abs(q[..., 0]); red = 0.30 * th(28, 57) + 0.25 * th(150, 58); dark = np.zeros_like(red)
    # elbow and knee: darker, redder, creased; shin, collar and wrist bones a little lighter
    el = np.linalg.norm(q - (j['el'] - np.array([0, 0.0, 0.030])), axis=-1); kn = np.linalg.norm(q - (j['kn'] + np.array([0, 0.012, 0.048])), axis=-1); e1 = np.exp(-(el / 0.030) ** 2) * s.on(1); k1 = np.exp(-(kn / 0.036) ** 2) * s.on(2); red += 0.75 * e1 + 0.70 * k1; dark += 0.13 * e1 + 0.12 * k1; u = nz(j['ha'] - j['el']); v = (q - j['el']) @ u
    for i, o in enumerate((-0.016, -0.007, 0.002, 0.010, 0.018)): g = np.exp(-((v - o - 0.0012 * np.sin(q[..., 0] * 500 + i)) / 0.0011) ** 2) * e1; add -= (0.00055 * g).astype('f4'); dark += 0.12 * g
    for i, o in enumerate((-0.020, -0.010, 0.0, 0.011, 0.021)): g = np.exp(-((q[..., 1] - j['kn'][1] - 0.012 - o - 0.0015 * np.sin(q[..., 0] * 420 + i * 2)) / 0.0013) ** 2) * k1; add -= (0.00040 * g).astype('f4'); dark += 0.07 * g
    inner = np.exp(-(np.linalg.norm(q - (j['el'] + np.array([0, 0.0, 0.034])), axis=-1) / 0.030) ** 2) * s.on(1)
    for o in (-0.004, 0.004): g = np.exp(-((v - o) / 0.0011) ** 2) * inner; add -= (0.0004 * g).astype('f4'); dark += 0.10 * g
    cell, _ = HH.worley((Z2, Z2), 5, 51); cell = np.clip(cell / 3.4, 0, 1.3) ** 2; add -= (0.000045 * cell + 0.00005 * th(700, 54, 2)).astype('f4') * lim; col = col * np.where(lim[..., None], np.exp(red[..., None] * np.array([0.03, -0.19, -0.16])) * (1 - dark[..., None] * np.array([0.85, 1.0, 1.05])) * np.exp((0.10 * th(22, 59) + 0.09 * th(420, 60, 2))[..., None] * np.array([0.8, 1.0, 1.15])), 1)
    # veins on the inside of the forearm, tendons at the wrist
    W_ = np.where(s.on(1), v, 0); vein = np.zeros((Z2, Z2), 'f4'); side = nz(np.cross(u, [0, 0, 1.0])); a_ = (q - j['el']) @ side
    for c0, c1, f in ((0.012, 0.004, 2.0), (-0.010, 0.010, 1.3), (0.020, -0.012, 0.7)): d = a_ - (c0 + (c1 - c0) * v / 0.24 + 0.005 * np.sin(v * 38 * f + f)); vein += (np.exp(-(d / 0.0022) ** 2) * (v > 0.02) * s.on(1) * sm(-0.2, 0.5, np.abs(n @ F.palm))).astype('f4')
    vein = np.clip(vein, 0, 1); add += (0.00022 * vein).astype('f4'); col = col * (1 - vein[..., None] * np.array([0.060, 0.022, 0.004]))
    for _ in range(60 if sex else 40): i = r.choice(np.flatnonzero(lim & s.own)); c = p.reshape(-1, 3)[i]; q_ = r.uniform(0.0006, 0.0014); d = np.linalg.norm(p - c, axis=-1); col = col * (1 - (r.uniform(0.15, 0.45) * np.exp(-(d / q_) ** 2))[..., None] * np.array([0.8, 1.0, 1.05]))
    if sex:          # hairs of forearm and shin
        H2 = HH.Hair2D(p.astype('f4'), n, s.b.cov); fa = np.clip(v / 0.05, 0, 1) * s.on(1) * sm(0.35, -0.35, n @ F.palm); sh = s.on(2) * sm(j['kn'][1] + 0.10, j['kn'][1] - 0.06, p[..., 1]); X = H2.roots((fa * 0.9 + sh * 0.8).astype('f4'), 5200, r); rnd = r.standard_normal((len(X), 3)) * 0.35; pr = p.reshape(-1, 3)
        H2.draw(X, r.uniform(0.007, 0.016, len(X)), lambda a, b, t: np.where((a[:, 1] > 0.85)[:, None], u - F.side * 0.7, np.array([0.15, -1.0, 0.0])) + rnd, 5, 0.00010, r.uniform(0.10, 0.32, len(X)), 0.5, 0.2); hr = np.clip(H2.out, 0, 1)[..., None]; col = np.where(lim[..., None], col * (1 - 0.62 * hr), col)
    # the hand comes from the finished picture
    h1 = s.on(0); hs = HA.shape[0]; hc = lin(bil(HA, s.uv[..., 0] * hs, s.uv[..., 1] * hs)[..., :3]) / goal; col = np.where(h1[..., None], hc, col)
    # one tone from the hand to the arm: the palm keeps its light, the back of the wrist meets the forearm
    wr = np.linalg.norm(q - F.wr, axis=-1); a0 = np.median(col[h1 & s.own & (wr < 0.058)], 0); a1 = np.median(col[s.on(1) & s.own & (wr < 0.058)], 0); f0 = np.median(col[s.on(1) & s.own], 0); g = np.exp(-(wr / 0.16) ** 2)[..., None]; col = np.where(h1[..., None], col * (1 + (np.sqrt(a1 / a0) - 1) * np.exp(-(wr / 0.05) ** 2)[..., None]), np.where(s.on(1)[..., None], col * (1 + (np.sqrt(a0 / a1) - 1) * g), col))
    col = meet(col, p, s.on(2) & s.own, s.on(3) & s.own)          # the foot meets the leg in one tone
    for z, t_ in ((h1, 'hand'), (s.on(1), 'arm'), (s.on(2), 'leg'), (s.on(3), 'foot')): print('  ', t_, 'tone', np.median(col[z & s.own], 0).round(3), 'bad', int((~np.isfinite(col[z])).sum()), 'wrist', int((z & s.own & (wr < 0.058)).sum()), 'least', float(wr[z & s.own].min().round(4)))
    col = np.nan_to_num(col, nan=1.0)
    s.col = col; s.tint = np.ones((Z2, Z2), 'f4'); gy, gx = np.gradient(gaussian_filter(add, 0.5)); gx, gy = gx / s.D, gy / s.D; ro = np.where(h1, bil(HB, s.uv[..., 0] * hs, s.uv[..., 1] * hs)[..., 3], 0.66 + 0.05 * th(60, 61) + 0.04 * cell); ao = np.where(h1, bil(HB, s.uv[..., 0] * hs, s.uv[..., 1] * hs)[..., 2], 1.0)
    old = Mesh(hand.P, hand.F, hand.T, hand.U, hand.W, hand.tag); new = Mesh(hand.P, hand.F, hand.T, s.J.U[:len(hand.U)], hand.W, hand.tag); nm = HB[..., :3].copy(); nm[..., 1] = 1 - nm[..., 1]; nm[..., 2] = np.sqrt(np.clip(1 - (nm[..., 0] * 2 - 1) ** 2 - (nm[..., 1] * 2 - 1) ** 2, 0.05, 1)) * 0.5 + 0.5; rn, _, _ = bring_normal(old, new, (Z2, Z2), nm, grow=10); bh = Bake(new, Z2, grow=10); nx, ny = local(rn, bh); z = np.maximum((rn * bh.n).sum(-1), 0.25); gx = np.where(h1, -nx / z, gx); gy = np.where(h1, -ny / z, gy)
    l = np.sqrt(1 + gx ** 2 + gy ** 2); thin = np.where(h1, bil(HA, s.uv[..., 0] * hs, s.uv[..., 1] * hs)[..., 3], 0.32); A = np.dstack([srgb(np.clip(col * REP, 0.0012, 1)), np.clip(thin, 0.30, 1)]); Bm = np.dstack([0.5 - 0.5 * gx / l, 0.5 - 0.5 * gy / l, np.clip(ao, 0, 1), np.clip(ro, 0.2, 1)]); from scipy.ndimage import distance_transform_edt as edt; iy, ix = edt(~(s.own | s.b.cov), return_indices=True)[1]; A, Bm = np.clip(A[iy, ix], 0, 1), np.clip(Bm[iy, ix], 0, 1)
    # parts: the same skin, cut to what the clothes leave bare
    parts_ = []; o = 0; J_ = s.J; ks = [hand, arm, leg, foot]; ms = []; ov = np.cumsum([0] + [len(m.P) for m in ks]); ou = np.cumsum([0] + [len(m.U) for m in ks])
    for i, m in enumerate(ks): q = Mesh(m.P, m.F, m.T, J_.U[ou[i]:ou[i + 1]] / Z2, m.W, m.tag); q.nor = m.nor; ms.append(q)
    def whole(L):
        """joined, shared places welded, normals of the smooth body"""
        M = join_mesh(L); N = np.vstack([l.nor for l in L]); key, one, back = np.unique(np.round(M.P * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); back = np.asarray(back).ravel(); M = Mesh(M.P[one], back[M.F], M.T, M.U, M.W[one], M.tag); M.nor = N[one]; M.N = lambda: M.nor; return M
    def keep(m, f): q = m.sub(f(m.P[m.F].mean(1))); q.nor = m.nor[cKDTree(m.P).query(q.P)[1]]; return q
    su = nz(j['el'] - j['sh']); ls = np.linalg.norm(j['el'] - j['sh']); solids = [(body(sex), H.tris(BG['body'])[0])]; cloth_ = None
    def hidden(m, names, deep=0.030):
        """what lies far enough under every garment worn with bare shoulders goes"""
        if not names: return m
        k_ = np.ones(len(m.F), bool); c = m.P[m.F].mean(1)
        for g in names:
            sh = garment(g); t, P_, N_ = spread(sh, 0.006); d, i = t.query(c); inside = ((c - P_[i]) * N_[i]).sum(1) < 0; e = cKDTree(np.vstack([even(sh.P[l], 200, closed=True) for l in rings(sh)])).query(c)[0]; k_ &= inside & (d < 0.05) & (e > deep) & (d < 0.5 * e)          # beside the strap the nearest bit of cloth is its edge: that is not covered
        q = m.sub(~k_); q.nor = m.nor[cKDTree(m.P).query(q.P)[1]]; return q
    def put(name, L, goals, meta):
        M = whole(L); w = np.ones(len(M.P)); fing = np.linalg.norm(M.P - F.wr, axis=1); w += 0.6 * ((M.P - F.wr) @ F.fwd > 0.05) * (fing < 0.25); G = [min(g // 2, len(M.F)) for g in goals]; lods = []
        for q in M.lods(G, w):
            t = cKDTree(M.P); vi, ui, F_ = q.corners(); N = M.nor[t.query(q.P)[1]]; a = rows(q.P[vi], N[vi], q.U[ui], SKIN, KBARE, q.W[vi], F_); W = H.swap(q.W); b = rows(q.P[vi] * [-1, 1, 1], N[vi] * [-1, 1, 1], q.U[ui], SKIN, KBARE, W[vi], F_[:, ::-1].copy()); lods.append(join([a, b]))
        HE.veil(lods, solids, reach=0.16, rays=64, power=1.2, off=0.007); lods = [dict(body=lods[1]), dict(body=lods[2]), dict(body=lods[3]), dict(body=lods[0])]; write_part(name, lods, None, None, dict(sex=sex, kind='skin', tex='hands_' + x, **meta)); print('  ' + name, [len(l['body']['I']) for l in lods])
    ha, ar, le, fo = ms; low_ = lambda d: (lambda c: ((c - F.wr) @ nz(F.el - F.wr)) < d)
    put('hands_' + x, [ha, keep(ar, low_(0.095))], (2600, 900, 320, 80), {}); up_ = lambda t: (lambda c: ((c - j['sh']) @ su) / ls > t); put('arms_' + x, [ha, keep(ar, up_(0.22))], (4200, 1500, 560, 140), {})
    put('armsfull_' + x, [ha, hidden(ar, ['tank_f', 'dress_f'] if not sex else [])], (5200, 2000, 720, 170), {}); put('legs_' + x, [keep(le, lambda c: c[:, 1] < Y(sex, 0.80)), fo], (3000, 1000, 340, 100), {})
    if not sex: put('legsfull_f', [le, fo], (3400, 1150, 390, 110), {})          # under short trousers
    for q, im in (('a', A), ('b', Bm)): Image.fromarray((im * 255 + 0.5).astype('u1'), 'RGBA').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'people', f'hands_{x}_{q}.png'))
OUT_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'people', '')
def read_(n):
    """a finished part: its data, and places, colours and triangles of every level"""
    import json, struct
    f = open(OUT_ + n + '.bin', 'rb').read(); z = struct.unpack('<I', f[4:8])[0]; Hd = json.loads(f[8:8 + z]); o = 8 + z; g = lambda d, a, t, k: np.frombuffer(f, t, d[a][1] // np.dtype(t).itemsize, o + d[a][0]).reshape(-1, k); return Hd['meta'], [{s: dict(P=g(d, 'P', '<f4', 3), C=g(d, 'C', 'u1', 4), I=g(d, 'I', '<i4', 3)[:, [0, 2, 1]]) for s, d in l.items()} for l in Hd['lods']]
def garment(n):
    """the finest level of a finished garment as a mesh"""
    import json, struct
    f = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'people', n + '.bin'), 'rb').read(); z = struct.unpack('<I', f[4:8])[0]; Hd = json.loads(f[8:8 + z]); d = Hd['lods'][-1]['body']; o = 8 + z; g = lambda a, t, k: np.frombuffer(f, t, d[a][1] // np.dtype(t).itemsize, o + d[a][0]).reshape(-1, k); P, C, I = g('P', '<f4', 3), g('C', 'u1', 4), g('I', '<i4', 3)[:, [0, 2, 1]]; I = I[(C[I][..., 0] > 250).all(1)]; q = np.round(P * 2e4).astype(np.int64); _, one, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = np.asarray(inv).ravel(); I = inv[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; return Mesh(P[one].astype(float), I, W=np.zeros((len(one), 33)))
if __name__ == '__main__':
    for x in ([int(a) for a in sys.argv[1:]] or [1, 0]): t = time.time(); skin(x); print(round(time.time() - t, 1), 's')
