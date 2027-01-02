"""Heroes: puts head, eyes, hair, lashes, hands, clothes and boots of one person together, in four levels (0 play, 1 middle, 2 far, 3 close-up).
usage: hero.py head|hands|outfit|hair|pack [name]   (the first four may run at the same time, pack joins them)
Sheets: <name>_skin_a/_b 2048 x 1024 (colour + how far light runs through | normal, light, roughness), <name>_garb_a/_b 2048 x 2048 (colour + metal | normal, light, roughness), strands.png for all hair."""
import sys, time, struct
from herolib import *
import herohead as HH
DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/build/hero/'; TEX = os.path.abspath(DIR + '../../game/art/hero') + '/'
KSK, KEYE_, KNAIL = 0, 1, 2
SKIN_ = 1024 * 0.00034 / 0.024          # repeats of the pores over one half of the skin sheet
# fabrics of the fine weave (layers of art/hero/fabric.png)
DENIM, JERSEY, LEATHER_, RIBS, TWILL, PLAIN_ = 0, 1, 2, 3, 4, 5
# hairline of a short cut: forehead, receding corners, temples, sideburns, round the ear, down the nape
CROP = [('x', 0.0, 0.0530), ('x', 0.013, 0.0540), ('x', 0.028, 0.0575), ('x', 0.041, 0.0625), ('x', 0.052, 0.0635), ('z', -0.0170, 0.0560), ('z', -0.0245, 0.0420), ('z', -0.0230, 0.0270), ('z', -0.0230, 0.0165), ('z', -0.0350, 0.0070), ('z', -0.0425, -0.0070), ('z', -0.0450, -0.0230), ('z', -0.0540, -0.0270), ('z', -0.0635, -0.0235), ('z', -0.0650, -0.0050), ('z', -0.0660, 0.0120), ('z', -0.0790, 0.0195), ('z', -0.0940, 0.0150), ('z', -0.1020, 0.0010), ('z', -0.1060, -0.0250), ('z', -0.1110, -0.0480), ('z', -0.1220, -0.0670), ('z', -0.1430, -0.0790), ('z', -0.1580, -0.0820), ('z', -0.1685, -0.0810)]
def jude():
    V, k = HH.head_mesh('jude', **{'eyes/*-eye-height2-decr': 0, 'eyes/*-eye-height2-incr': 0.40, 'eyes/*-eye-height3-incr': 0.25, 'eyes/*-eye-height1-incr': 0.15, 'mouth/mouth-upperlip-height-incr': 0, 'mouth/mouth-lowerlip-height-incr': 0, 'eyes/*-eye-bag-decr': 0.75, 'ears/*-ear-scale-vert-incr': 0.35, 'ears/*-ear-trans-up': 0.40, 'nose/nose-hump-incr': 0.28, 'nose/nose-scale-depth-decr': 0.22, 'nose/nose-point-up': 0.22, 'nose/nose-scale-vert-decr': 0.12}); k.update(name='jude', lid_up=0.0036, under=1.0, hair_h=0.055, line=CROP, vol=dict(side=0.0040, back=0.0050, top=0.0100, front=0.0035), skin='#bd8c6e', hair='#2a1e18', photo=[('young_lightskinned_male_diffuse2', 0.65), ('middleage_lightskinned_male_diffuse', 0.35)], eye=('blue', 0.40), tired=0.40); return V, k
BROWN = (0.50, 0.33, 0.22)
def person(n, cut, over=None, wear=None, **q):
    """one of the others: recipe of people.py, skin photographs, haircut of grooms.py"""
    import grooms as GR
    def f(): V, k = HH.head_mesh(n, **(over or {})); k.update({'name': n, 'lid_up': 0.0040, 'tired': 0.5, **q}); GR.use(V, k, cut, **(wear or {})); return V, k
    return f
YF, YF2, YF3, MF, OF, YM, YM2, YM3, MM, MM2, OM = 'young_lightskinned_female_diffuse', 'young_lightskinned_female_diffuse2', 'young_lightskinned_female_diffuse3', 'middleage_lightskinned_female_diffuse', 'old_lightskinned_female_diffuse', 'young_lightskinned_male_diffuse', 'young_lightskinned_male_diffuse2', 'young_lightskinned_male_diffuse3', 'middleage_lightskinned_male_diffuse', 'middleage_lightskinned_male_diffuse2', 'old_lightskinned_male_diffuse'; DF, DFM, DM, DMM = 'young_darkskinned_female_diffuse', 'middleage_darkskinned_female_diffuse', 'young_darkskinned_male_diffuse', 'middleage_darkskinned_male_diffuse'
OPEN = {'eyes/*-eye-height2-decr': 0, 'eyes/*-eye-height2-incr': 0.35, 'eyes/*-eye-height3-incr': 0.2, 'eyes/*-eye-bag-decr': 0.6}
FLAT = {'ears/*-ear-wing-decr': 1.0, 'ears/*-ear-scale-decr': 0.5}
WHO = {'jude': jude,
    'wren': person('wren', 'pony', {**OPEN, 'mouth/mouth-angles-up': 0.35, 'chin/chin-width-decr': 0.40, 'chin/chin-prominent-incr': 0.0, 'head/head-oval': 0.65, 'eyes/*-eye-scale-incr': 0.42, 'mouth/mouth-upperlip-volume-incr': 0.45, 'mouth/mouth-lowerlip-volume-incr': 0.42, 'nose/nose-scale-horiz-decr': 0.25, 'nose/nose-hump-incr': 0.1}, photo=[(YF, 0.6), (YF2, 0.4)], skin='#c99c80', hair='#532a16', lid_up=0.0046, eye=('blue', 0.35), makeup=0.35, brow=1.40, browh=-0.0022, lips=(0.88, 0.55, 0.52)),
    'abena': person('abena', 'afro', OPEN, photo=[(DF, 0.6), (DFM, 0.4)], skin='#6e4632', hair='#17110e', lid_up=0.0046, eye=('hazel', 0.30, BROWN), makeup=0.25, brow=1.25, browh=-0.0022, lips=(0.98, 0.66, 0.66), freckles=0.05),
    'tully': person('tully', 'curls', OPEN, photo=[(YM, 0.7), (YM2, 0.3)], skin='#d3a68c', hair='#80411f', eye=('sea_breeze', 0.35), brow=0.9),
    'haran': person('haran', 'pixie', OPEN, photo=[(MF, 0.65), (YF, 0.35)], skin='#cda189', hair='#8b7f6c', eye=('grey', 0.20), makeup=0.30, brow=1.25, browh=-0.0022, lips=(0.90, 0.58, 0.55), lines=0.55, folds=0.9, freckles=0.05),
    'pell': person('pell', 'slick', {'eyes/*-eye-bag-incr': 0.2}, photo=[(OM, 0.55), (MM, 0.45)], skin='#cb9e86', hair='#9d9a93', eye=('grey', 0.30), lines=0.85, folds=1.15, freckles=0.05, lid_up=0.0034),
    'nadia': person('nadia', 'long', {**OPEN, **FLAT}, dict(rests='hoodie_f'), photo=[(YF3, 0.5), (YF2, 0.5)], skin='#bb8a6a', hair='#1b120e', lid_up=0.0046, eye=('hazel', 0.20, BROWN), makeup=0.80, brow=1.5, browh=-0.0020, lips=(0.86, 0.36, 0.38), freckles=0.0),
    'crow': person('crow', 'short', {'eyes/*-eye-height2-decr': 0.2}, photo=[(MM, 0.7), (YM2, 0.3)], skin='#b9866a', hair='#1d1612', eye=('hazel', 0.45), lines=0.35, folds=1.0, red=1.15, freckles=0.05, lid_up=0.0032)}
LIDS = dict(blink=dict(close=1.0), smile=dict(close=0.16, drop=0.0010), mad=dict(close=0.20, drop=0.0006), fear=dict(lift=0.0017, drop=-0.0004))          # what the lids do in every expression
def save(f, M, **q): np.savez(DIR + f, P=M.P, F=M.F, T=M.T, U=M.U, W=M.W, N=M.N(), tag=M.tag, **q)
def load(f):
    d = np.load(DIR + f + '.npz'); m = Mesh(d['P'], d['F'], d['T'], d['U'], d['W'], d['tag']); n = d['N']; m.nor = n; m.N = lambda: n
    if f.endswith('_hand') and m.W.shape[1] < len(H.XI): import herohand as HN; HN.rigged(m, WHO[f[:-5]]()[0])
    return m, d
def png(f, A): Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(DIR + f, compress_level=1)
def head(n):
    V, k = WHO[n](); W = H.weights(); B, M, eb, L = HH.face_of((V, k), W); Q, NQ, up, hl = HH.crown(V, k, M); C = HH.paint_head(V, k, M, [Mesh(Q, M.F)] + [HH.eye_mesh(c, r, 1) for c, r in eb]); A, Bm = HH.sheet_of(C); png(n + '_head_a.png', A); png(n + '_head_b.png', Bm)
    D_ = {}; import heads as HD
    for e, m in HD.XT.items():
        d = np.zeros_like(HD.BV)
        for t, w in m.items(): i, q = H.target(HD.XU + t); d[i] += q * w * 0.1
        D_['x_' + e] = (B.S @ d)[M.v]
    # lids: turning shells of their own instead of the ready-made shapes
    on = np.clip(np.abs(L.turn(M.P, 1.0)) * 30, 0, 1)[:, None]
    for e, q in LIDS.items(): d = L.move(M.P, L.turn(M.P, **q)) - M.P; D_['x_' + e] = d if e == 'blink' else D_['x_' + e] * (1 - on) + d
    fl = HH.flow(V, M.P, M.N()) * (0.0 if HH.CUT is not None and HH.CUT.P['ring'] else 1.0); M.P = Q; M.N = lambda: NQ
    save(n + '_head', M, fl=fl, up=up, hl=hl, eb=np.array([[*c, *r] for c, r in eb]), v=M.v, lipc=np.asarray(k['lipc']), **D_); print('head', len(M.F))
def hands(n):
    import herohand as HN
    V, k = WHO[n](); W = H.weights(); B = HH.Body(V, W); F = HN.Frame(V); O = HN.hand_piece(B, F); O.append(HN.neck_piece(B, HH.parts(V)[3])); M = HH.link(O); goal = lin(np.array([int(k['skin'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0); C = HN.paint_hand(V, k, M, F, [M], goal); A, Bm = HH.sheet_of(C); ep = srgb(HH.eye_photo(*k['eye'])); E_ = HH.EY; A[:E_, 768:1024, :3] = ep; A[:E_, 768:1024, 3] = 0.3; Bm[:E_, 768:1024] = [0.5, 0.5, 1, 0.10]; png(n + '_hand_a.png', A); png(n + '_hand_b.png', Bm); nk = C.on(HN.NECK); yy, xx = np.nonzero(nk); save(n + '_hand', M, ny=yy.astype('i2'), nx=xx.astype('i2'), np_=C.p[yy, xx].astype('f4')); print('hands', len(M.F))
def outfit(n):
    import herojack as J
    V = refm(); W = H.weights(); M, L = J.outfit(V, W); rb = J.BO.mirrored(M.sub(M.tag >= 90)); C = J.paint(M, L, V, [M, rb]); A, B = J.finish(C); M = join_mesh([M, rb]); side = np.r_[np.zeros(len(M.F) - len(rb.F), int), np.ones(len(rb.F), int)]; png(n + '_garb_a.png', A); png(n + '_garb_b.png', B); save(n + '_garb', M, side=side, dt=L['dt']); print('outfit', len(M.F))
def hair(n):
    import strands as ST
    V, k = WHO[n](); W = H.weights(); B, M, eb, L_ = HH.face_of((V, k), W); o = {}; Q, NQ, up, hl = HH.crown(V, k, M)
    for q in (0, 1, 2, 3):
        if 'cut' in k: import grooms as GR; R = GR.locks(k['cut'], M, Q, NQ, hl, B, q)
        else: R = ST.crop(V, k, M, Q, NQ, hl, q)
        if R is not None: o.update({f'P{q}': R.P, f'N{q}': R.N, f'U{q}': R.U, f'C{q}': R.C, f'F{q}': R.F, f'L{q}': getattr(R, 'low', np.zeros(len(R.P))), f'S{q}': getattr(R, 'loose', np.zeros(len(R.P)))}); print('hair', q, len(R.F))
    L = ST.lashes(L_); o.update(lP=L[0], lN=L[1], lU=L[2], lC=L[3], lF=L[4], lZ=L[5])
    for e, q in LIDS.items(): o['l_' + e] = L_.move(L[0], L_.turn(L[0], root=L[5], **q), root=L[5]) - L[0]
    np.savez(DIR + n + '_hair.npz', **o)
import teeth as TH
TAT = (1584, 744)          # the field with the teeth, below the hands
# ---- levels and file
def surf(P, F, N, U, W, kind, dens=1.0, C=None, X=None, fl=None):
    """one piece of a surface: U texture places 0..1 (v down); kind + fine weave; dens = repeats of the weave per unit of U"""
    T, B = H.tangents(np.asarray(P, float), F, U); N = nz(N); s = np.sign((np.cross(N, T) * B).sum(1)); s[s == 0] = 1; b, w = H.top4(W); n = len(P); d = dict(P=np.asarray(P), N=N, G=np.column_stack([nz(T - N * (T * N).sum(1, keepdims=True)), s]), U=U, V=np.column_stack([np.broadcast_to(dens, (n,)), np.broadcast_to(kind, (n,))]), C=np.ones((n, 4)) if C is None else C, B=b, W=w, I=np.asarray(F, int))
    if fl is not None: a, b_ = (fl * T).sum(1), (fl * B).sum(1); l = np.maximum(np.hypot(a, b_), 1e-6); d['C'] = np.column_stack([d['C'][:, 0], 0.5 + 0.5 * a / l, 0.5 + 0.5 * b_ / l, d['C'][:, 3]])          # way of the hair in the frame of the sheet
    if X is not None: d['X'] = X
    return d
def of(m, size, kind, dens=1.0, X=None, at=(0, 0), mark=None, fl=None, dim=None):
    """Mesh -> piece, split along the texture seams; kind, dens: numbers or functions tag -> number"""
    vi, ui, F = m.corners(); tg = np.zeros(len(vi), int); tg[F.ravel()] = np.repeat(m.tag, 3); f = lambda q: np.array([q(t) for t in tg], float) if callable(q) else q; return surf(m.P[vi], F, m.N()[vi], (m.U[ui] + np.array(at)) / np.array(size), m.W[vi], f(kind), f(dens), None if mark is None else np.column_stack([np.where(mark[vi], 250 / 255, 1.0), np.ones((len(vi), 2)), np.ones(len(vi)) if dim is None else dim[vi]]), X=None if X is None else {e: x[vi] for e, x in X.items()}, fl=None if fl is None else fl[vi])
def join_(L):
    L = [l for l in L if l is not None and len(l['I'])]; o = 0; I = []
    for l in L: I.append(l['I'] + o); o += len(l['P'])
    d = {**{q: np.vstack([l[q] for l in L]) for q in 'PNGUVCBW'}, 'I': np.vstack(I)}
    if any('X' in l for l in L): d['X'] = {e: np.vstack([l['X'][e] if 'X' in l else np.zeros_like(l['P']) for l in L]) for e in EXPR}
    u, inv = np.unique(d['I'], return_inverse=True); o = {**{q: d[q][u] for q in 'PNGUVCBW'}, 'I': np.asarray(inv).reshape(-1, 3)}
    if 'X' in d: o['X'] = {e: x[u] for e, x in d['X'].items()}
    return o
def write(name, lods, meta):
    """lods: list of {surface: piece}"""
    blob = bytearray(); Hd = dict(name=name, meta=meta, lods=[]); ty = dict(P='<f4', N='<f4', G='<f4', U='<f4', V='<f4', C='u1', B='<i4', W='<f4', I='<i4')
    def put(x, t): nonlocal blob; b = np.ascontiguousarray(x, t).tobytes(); blob += b'\0' * (-len(blob) % 4); a = [len(blob), len(b)]; blob += b; return a
    for S in lods:
        d = {}
        for s, v in S.items():
            e = dict(n=len(v['P']), i=int(v['I'].size))
            for a, t in ty.items():
                if a not in v: continue
                x = v[a]; x = np.clip(x, 0, 1) * 255 + 0.5 if a == 'C' else (x[:, [0, 2, 1]] if a == 'I' else x); e[a] = put(x, t)
            for q in (EXPR if 'X' in v else ()): e['X_' + q] = put(v['X'][q], '<f4'); e['Y_' + q] = put(shape_normals(v['P'], v['N'], v['I'], v['X'][q]), '<f4')
            d[s] = e
        Hd['lods'].append(d)
    h = json.dumps(Hd).encode(); h += b' ' * (-len(h) % 4); open(HD_OUT + name + '.bin', 'wb').write(b'SLP1' + struct.pack('<I', len(h)) + h + bytes(blob)); print(f'{name:14}', [{s: len(v['I']) for s, v in S.items()} for S in lods])
from heads import OUT as HD_OUT, shape_normals
def band_fit(G, P, N, F):
    """the crew-neck band lies outside the neck all the way round"""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(P.tolist(), F.tolist()); i = np.unique(G.F[G.tag == 81]); Y = G.P[i]; an = np.arctan2(Y[:, 0], Y[:, 2] - 0.012); K = 72; s = np.full(K, -1.0)
    top_ = np.array([Y[np.abs(np.angle(np.exp(1j * (an - a)))) < 0.10, 1].max() for a in an])
    for y, a, t_ in zip(Y, an, top_):
        if y[1] < t_ - 0.0075: continue          # only its upper half touches the neck
        g, m, f, _ = t.find_nearest(Vector(y)); j = int((a + np.pi) / (2 * np.pi) * K) % K; s[j] = max(s[j], 0.0020 - (y - np.array(g)) @ np.array(m))
    s = np.where(s > -1, s, 0); print('band needs (mm, by angle)', (s[::6] * 1000).round(1).tolist()); s = np.clip(np.max([np.roll(s, j) for j in (-1, 0, 1)], 0), 0, 0.0040); s = gaussian_filter(s, 1.6, mode='wrap'); q = np.unique(G.F[np.isin(G.tag, (80, 81))]); Q = G.P[q]; a = np.arctan2(Q[:, 0], Q[:, 2] - 0.012); u = np.interp(a, (np.arange(-1, K + 1) + 0.5) / K * 2 * np.pi - np.pi, np.r_[s[-1], s, s[0]]); low = np.interp(a, *(lambda o: (an[o], Y[o, 1]))(np.argsort(an))); w = sm(0.040, 0.0, low - 0.010 - Q[:, 1]); G.P[q] = Q + np.column_stack([np.sin(a), 0 * a, np.cos(a)]) * (u * w)[:, None]; print('band moved out by mm', (s.min() * 1000).round(2), (s.max() * 1000).round(2))
def pack(n):
    t0 = time.time(); sk, gb, st = 'skin:' + n, 'garb:' + n, 'strand'; Z = (2048, 1024)
    # head: lids, lips, nose and ears keep their detail, the scalp under the hair goes first
    def with_n(m, src): t = cKDTree(src.P); q = src.N()[t.query(m.P)[1]]; m.nor = q; m.N = lambda: q; return m
    M, d = load(n + '_head'); up_ = d['up']; P = M.P; eb = d['eb']; X = {e: d['x_' + e] for e in EXPR}; ey = eb[0][1]; ez = eb[0][2]; w = np.ones(len(P)); near = np.minimum(*[np.linalg.norm(P - e[:3], axis=1) for e in eb]); w += 5.0 * sm(0.030, 0.014, near); mo = P[M.F[M.tag == 3]].reshape(-1, 3); my = ey - 0.066; w += 2.5 * np.exp(-(((P[:, 1] - my) / 0.016) ** 2 + (P[:, 0] / 0.030) ** 2)) * (P[:, 2] > ez - 0.015); w += 1.5 * np.exp(-(((P[:, 1] - ey + 0.034) / 0.022) ** 2 + (P[:, 0] / 0.020) ** 2)) * (P[:, 2] > ez); w += 1.0 * sm(0.066, 0.076, np.abs(P[:, 0])) * (np.abs(P[:, 1] - ey + 0.012) < 0.045); w *= np.where((P[:, 1] > ey + 0.055) | ((P[:, 2] < -0.02) & (P[:, 1] > ey - 0.03) & (np.abs(P[:, 0]) < 0.066)), 0.45, 1.0)
    lp = d['lipc']; w += 7.0 * np.exp(-((P[:, 1] - np.interp(P[:, 0], lp[:, 0], lp[:, 1])) / 0.0036) ** 2) * (np.abs(P[:, 0]) < 0.030) * (P[:, 2] > ez - 0.018)
    A, dh = load(n + '_hand'); import herohand as HN; nk = A.sub(A.tag == HN.NECK); nk.U = nk.U + [1024, 0]; J_ = join_mesh([M, nk]); nn = np.vstack([M.N(), A.N()[:len(nk.P)] if len(nk.P) == len(A.P) else cKDTree(A.P).query(nk.P)[1][:, None] * 0 + A.N()[cKDTree(A.P).query(nk.P)[1]]]); key = np.unique(np.round(J_.P / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); one, back = key[1], np.asarray(key[2]).ravel(); J_.P, J_.W, nn = J_.P[one], J_.W[one], nn[one]; J_.F = back[J_.F]; w = np.r_[w, np.ones(len(nk.P))][one]; XX = {e: np.vstack([X[e], np.zeros((len(nk.P), 3))])[one] for e in EXPR}; FL = np.vstack([d['fl'], np.tile([0.0, -1.0, 0.0], (len(nk.P), 1))])[one]; G, d = load(n + '_garb'); side = d['side']; low_ = np.unique(G.F[G.tag >= 90]); G.P[low_, 1] += -0.025 - G.P[low_, 1].min(); leg_ = np.unique(G.F[(G.tag == 70) | (G.tag == 71)]); G.P[leg_, 1] -= 0.016 * sm(0.42, 0.12, G.P[leg_, 1]); band_fit(G, J_.P, nn, J_.F); tee = G.sub(np.isin(G.tag, (80, 81))); from mathutils import Vector; from mathutils.bvhtree import BVHTree; bt = BVHTree.FromPolygons(tee.P.tolist(), tee.F.tolist()); low = np.flatnonzero(J_.P[:, 1] < H.joint(refm(), 'joint-neck')[1] + 0.06); mv = np.zeros(len(J_.P)); hide = np.zeros(len(J_.P), bool)
    e_ = np.vstack([J_.F[:, [0, 1]], J_.F[:, [1, 2]], J_.F[:, [2, 0]]]); import scipy.sparse as sps; Ad = sps.coo_matrix((np.ones(len(e_) * 2), (np.r_[e_[:, 0], e_[:, 1]], np.r_[e_[:, 1], e_[:, 0]])), (len(J_.P),) * 2).tocsr(); Ad.data[:] = 1; deg = np.maximum(np.asarray(Ad.sum(1)).ravel(), 1)
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    sc = rtcs.EmbreeScene(); cl = G.sub(np.isin(G.tag, (1, 2, 3, 10, 11, 20, 21, 30, 31, 40, 41, 50, 51, 80, 81))); TriangleMesh(sc, cl.P.astype('f4'), cl.F.astype('i4')); rd = np.random.default_rng(8); esc = np.zeros(len(low))
    for _ in range(96): d_ = nz(rd.standard_normal((len(low), 3))); d_ *= np.sign((d_ * nn[low]).sum(1, keepdims=True)); esc += np.asarray(sc.run((J_.P[low] + nn[low] * 0.0007 + d_ * 0.0005).astype('f4'), d_.astype('f4'))) < 0
    for i, free_ in zip(low, esc):
        a, b = J_.P[i], nn[i]; r1 = bt.ray_cast(Vector(a - b * 0.003), Vector(b), 0.05)[3]; r2 = bt.ray_cast(Vector(a + b * 0.0005), Vector(-b), 0.024)[3]; near = bt.find_nearest(Vector(a))[3]; under = r1 is not None or r2 is not None; hide[i] = free_ == 0 and near > 0.004; w[i] = max(w[i], 4.0 * np.exp(-(near / 0.010) ** 2)); mv[i] = (0.0050 + 0.0040 * max(0.0, 1 - free_ / 16.0) if under else 0.0012 * np.exp(-(near / 0.007) ** 2)) + (r2 if r1 is None and r2 is not None else 0.0)
    uw = np.zeros(len(J_.P)); uw[low] = [bt.ray_cast(Vector(J_.P[i] - nn[i] * 0.003), Vector(nn[i]), 0.05)[3] is not None for i in low]          # skin under the shirt moves with the shirt
    for _ in range(5): uw = 0.45 * uw + 0.55 * (Ad @ uw) / deg
    q_ = np.flatnonzero(uw > 0.02); St = Surf(tee); Wt = np.array([St.near(J_.P[i])[2] for i in q_]); Wt = np.pad(Wt, ((0, 0), (0, J_.W.shape[1] - Wt.shape[1]))); J_.W = np.array(J_.W, 'f8'); J_.W[q_] = J_.W[q_] * (1 - uw[q_, None]) + Wt * uw[q_, None]; print('skin that moves with the shirt', len(q_))
    dim = np.ones(len(J_.P)); dim[low] = np.clip(0.22 + 0.92 * esc / 96, 0, 1); dim0 = dim.copy()
    for _ in range(3): dim = np.where(np.isin(np.arange(len(dim)), low), 0.5 * dim + 0.5 * (Ad @ dim) / deg, 1.0)
    print('shade inside the collar: darkest', dim.min().round(2))
    for _ in range(4): mv = np.maximum(mv, 0.92 * (Ad @ mv) / deg)
    on_l = (np.abs(J_.P[:, 1] - np.interp(J_.P[:, 0], lp[:, 0], lp[:, 1])) < 0.0052) & (np.abs(J_.P[:, 0]) < 0.030) & (J_.P[:, 2] > ez - 0.014); ks_ = list(XX); T0_ = np.array(J_.T); J_, mo_ = J_.round(least=0.0009, where=on_l, more=[nn, w, mv, dim, hide.astype(float), FL] + [XX[e] for e in ks_]); nn, w, mv, dim, hide, FL = mo_[:6]; hide = hide > 0.99; nn = nz(nn); XX = {e: mo_[6 + i] for i, e in enumerate(ks_)}; low = np.flatnonzero(J_.P[:, 1] < H.joint(refm(), 'joint-neck')[1] + 0.06); print('lips finer:', int(on_l.sum()), 'points,', len(T0_), '->', len(J_.F));
    J_.P = J_.P - nn * mv[:, None]; free = cKDTree(J_.P[np.setdiff1d(low, np.flatnonzero(hide))]); hide[low] &= free.query(J_.P[low])[0] > 0.008; J_.N = lambda: nn; J_.nor = nn; full = J_; print('head and collar', len(J_.F), 'points shared', len(back) - len(one)); LH = [fitted(with_n(m, full), full) for m in J_.lods([10800, 5200, 1330, 300], w)]; Lv = [LH[1], LH[2], LH[3], LH[0]]; HT = lambda q: q in (1, 2, 3); hu = [of(m, Z, KSK, SKIN_, XX, mark=hide, fl=FL, dim=dim) for m in Lv]
    # eyes: light that reaches them between the lids
    def eyes(n_): 
        o = []
        for i, e in enumerate(eb):
            m = HH.eye_mesh(e[:3], e[3:6], 1 - 2 * i, n_, at=(1792, 0)); m.T = np.asarray(m.T); q = of(m, Z, KEYE_, 1.0); a = H.occlusion(q['P'], q['N'], M.P, M.F, 40, 0.030); a = np.asarray(a); D2 = ((q['P'][:, None] - q['P'][None]) ** 2).sum(-1); w_ = np.exp(-D2 / 0.0022 ** 2); a = (w_ * a[None]).sum(1) / w_.sum(1); y = (q['P'][:, 1] - e[1]); a = a * (1 - 0.50 * sm(-0.0005, 0.0045, y)); q['C'] = np.column_stack([np.ones((len(a), 3)), np.clip(0.12 + 0.95 * a, 0, 1)]); o.append(q)
        return o
    E3, E1 = eyes(24), eyes(12); eye = [E1, eyes(8), [], E3]; TJ = {q: TH.pieces(WHO[n]()[0], lp, q, Z, KSK, 0.0, TAT) for q in (0, 3)}; hd = [join_([hu[i]] + list(eye[i]) + TJ.get(i, [])) for i in range(4)]
    # lashes hang on the lids: every one follows the lid point it grows from
    h = np.load(DIR + n + '_hair.npz'); h5 = np.tile(np.eye(33)[5], (len(h['lP']), 1)); la = surf(h['lP'], h['lF'], h['lN'], h['lU'], h5, 1.0, 1.0, h['lC'], {e: h['l_' + e] for e in EXPR}); hr = {q: surf(h[f'P{q}'], h[f'F{q}'], h[f'N{q}'], h[f'U{q}'], np.tile(np.eye(33)[5], (len(h[f'P{q}']), 1)), 0.0, 1.0, h[f'C{q}']) if f'P{q}' in h else None for q in (0, 1, 2, 3)}
    # hands: left and mirrored right, collar bones with the head
    lh = A.sub(A.tag != HN.NECK)
    lh = with_n(lh, A); wh = np.ones(len(lh.P)); LL = lh.lods([3000, 1350, 330, 70], wh); LL = [with_n(m, lh) for m in (LL[1], LL[2], LL[3], LL[0])]; hn = []
    for m in LL: m.v = m.bt = None; q = HN.mirrored(m); q.U, q.T = m.U, q.T; hn.append(join_([of(m, Z, KSK, SKIN_, at=(1024, 0)), of(q, Z, KSK, SKIN_, at=(1024, 0))]))
    # size against the average head (for bought hats and haircuts) and how far every point lies inside the hairline
    import scalp as SC; V, k = WHO[n](); cl_ = G.sub(np.isin(G.tag, (1, 40, 41, 80, 81))); veil(hd, [(M.P, M.F), (nk.P, nk.F), (cl_.P, cl_.F)] + hull_of(n)); [seat(hr[q], LH[l], full) for q, l in ((0, 1), (1, 2), (3, 0))]; R = refm(); T_ = cache('topo', topo); q = T_['v'][(~T_['mouth']) & (~T_['ear'])]; q = q[R[q, 1] > H.joint(R, 'joint-l-eye')[1] + 0.01]; q = q[R[q, 2] < H.joint(R, 'joint-l-eye')[2] + 0.01]; ft = [np.polyfit(R[q, i], V[q, i], 1) for i in range(3)]; ft = [float(f[0]) for f in ft] + [float(f[1]) for f in ft]
    m_ = dict(sex=1.0); write('head_' + n, [{sk: hd[0], st: la}, {sk: hd[1]}, {sk: hd[2]}, {sk: hd[3], st: la}], dict(m_, kind='head', fit=ft, scalp=SC.field(n, [np.asarray(h_['P'], float) for h_ in hd]), hero=n, eye=[float(x) for x in eb.mean(0)[:3]], lift=lifts(hd, M.P, up_))); write('hair_' + n, [{st: hr[q]} if hr[q] is not None else {} for q in (0, 1, 2, 3)], dict(m_, kind='hair', strands=1)); write('hands_' + n, [{sk: q} for q in hn], dict(m_, kind='skin'))
    # clothes
    # the inside of the clothes: every place from which light escapes to the outside is seen from there, so it gets a surface of its own
    lined = (1, 2, 3, 10, 11, 20, 21, 30, 31, 70, 71); pv_ = [G.P, full.P, A.P, A.P * [-1, 1, 1]]; fv_ = [G.F, full.F, A.F, A.F[:, ::-1]]; of_ = np.cumsum([0] + [len(q) for q in pv_]); sc = rtcs.EmbreeScene(); TriangleMesh(sc, np.vstack(pv_).astype('f4'), np.vstack([f + o for f, o in zip(fv_, of_)]).astype('i4')); gn = G.N(); on_ = np.unique(G.F[np.isin(G.tag, lined)]); rd = np.random.default_rng(5); open_ = np.zeros(len(G.P)); K_ = 200
    for _ in range(K_): d_ = nz(rd.standard_normal((len(on_), 3)) - gn[on_] * 1.0); d_ *= -np.sign((d_ * gn[on_]).sum(1, keepdims=True)); open_[on_] += np.asarray(sc.run((G.P[on_] - gn[on_] * 0.0014 + d_ * 0.0004).astype('f4'), d_.astype('f4'))) < 0
    open_ /= K_; gt = cKDTree(G.P[on_]); bk_ = G.sub(G.tag == 1); bt_ = BVHTree.FromPolygons(bk_.P.tolist(), bk_.F.tolist()); fold_ = lambda v_, a_: np.abs((v_ + a_) % (4 * a_) - 2 * a_) - a_
    def lining(m):
        q = open_[on_][gt.query(m.P)[1]]; see = (q[m.F].max(1) > 0.012) & np.isin(m.tag, lined); l = m.sub(see)
        if not len(l.F): return None
        N_ = m.N()[cKDTree(m.P).query(l.P)[1]]; op = open_[on_][gt.query(l.P)[1]]; fn = np.abs(np.cross(l.P[l.F[:, 1]] - l.P[l.F[:, 0]], l.P[l.F[:, 2]] - l.P[l.F[:, 0]])); ax_ = np.argmax(fn * [1, 0.8, 1], 1); key, inv = np.unique(np.column_stack([l.F.ravel(), np.repeat(ax_, 3)]), axis=0, return_inverse=True); U = []
        for v_, a_ in key: p_ = l.P[v_]; c_ = (p_[2] if a_ == 0 else p_[0], p_[2] if a_ == 1 else p_[1]); o_ = np.array([fold_(c_[0], 0.085), 1.200 + fold_(c_[1] - 1.2, 0.075), -0.6]); g, _, fi, _ = bt_.ray_cast(Vector(o_), Vector((0, 0, 1))); a0, b0, c0 = bk_.P[bk_.F[fi]]; e1, e2, e0 = b0 - a0, c0 - a0, np.array(g) - a0; D_ = np.linalg.lstsq(np.column_stack([e1, e2]), e0, rcond=None)[0]; t_ = bk_.U[bk_.T[fi]]; U.append(t_[0] * (1 - D_.sum()) + t_[1] * D_[0] + t_[2] * D_[1])
        r = Mesh(l.P[key[:, 0]] - N_[key[:, 0]] * 0.0009, np.asarray(inv).reshape(-1, 3)[:, ::-1], W=l.W[key[:, 0]], tag=l.tag); r.T, r.U = r.F.copy(), np.array(U); nn_ = -N_[key[:, 0]]; r.nor = nn_; r.N = lambda: nn_; r.light = np.clip(0.10 + 1.15 * op[key[:, 0]], 0.10, 0.80); return r
    S2 = (2048, 2048); mm = {**{t: 0.00082 for t in range(1, 70)}, 70: 0.00141 * 0.8 / 0.86, 71: 0.00141 * 0.8 / 0.86, 80: float(d['dt']), 81: float(d['dt']), 90: 0.00074, 91: 0.0006, 92: 0.002, 93: 0.0008, 94: 0.0008}; fab = lambda t: 0.0 + 0.05 * (JERSEY if t == 80 else RIBS if t == 81 else LEATHER_ if t == 90 else PLAIN_ if t in (60, 91, 92, 93, 94) else DENIM); dens = lambda t: 2048 * mm[int(t)] / (0.040 if t < 90 else 0.050)
    def group(tags, goals, small=(), line=()):
        """small: laces and the like, left out further away"""
        m = with_n(G.sub(np.isin(G.tag, tags)), G); m0 = m; m = Mesh(m.P, m.F, m.T, m.U, m.W, m.tag); m = m.round(15).round(17); m = with_n(m, m); print('round', tags[0], len(m0.F), '->', len(m.F)); g = [min(q, len(m.F)) for q in goals]; L = m.lods(g); k = with_n(m.sub(~np.isin(m.tag, small)), m).lods([max(goals[2], 1), goals[3]]) if len(small) else L[2:]; o = []
        for i, q in enumerate((L[1], k[0], k[1], L[0])):
            q = with_n(q, m); a = of(q, S2, fab, dens); l = lining(q) if i in line else None
            if l is not None: vi_ = l.corners()[0]; q2 = l.light[vi_]; l = of(l, S2, lambda t: 0.05 * DENIM, dens); l['C'][:, 3] = q2; print('inside', len(l['I'])); a = join_([a, l])
            o.append(a)
        return o
    body = (1, 2, 3, 10, 11, 20, 21, 30, 31, 40, 41, 50, 51); ja = group(body, (11600, 5400, 1500, 330), line=(0, 1, 3)); kn = with_n(G.sub(G.tag == 60), G); kn = [with_n(q, kn) for q in kn.lods([550, 330, 66])]; kn = [of(q, S2, fab, dens) for q in kn]; ja = [join_([ja[0], kn[1]]), join_([ja[1], kn[2]]), ja[2], join_([ja[3], kn[0]])]; te = group((80, 81), (2300, 1100, 260, 60)); je = group((70, 71), (7000, 3200, 900, 220), line=(0, 3)); bo = group((90, 91, 92, 93, 94), (7800, 2900, 620, 130), (93, 94)); write(n + '_m', [{gb: join_([ja[i], te[i]])} for i in range(4)], dict(m_, kind='top', cover=0.985, crew=1)); write('jeans_' + n, [{gb: je[i]} for i in range(4)], dict(m_, kind='bottom', hem=0.135)); write('boot_' + n, [{gb: bo[i]} for i in range(4)], dict(m_, kind='shoes', worn=1)); print('packed', round(time.time() - t0, 1))
    # sheets for the game
    os.makedirs(TEX, exist_ok=True)
    ha, hb = (np.asarray(Image.open(DIR + f'{n}_{s_}_a.png')).astype('f4') / 255 for s_ in ('head', 'hand')); hb = hb.copy(); la, lb = lin(ha[..., :3]), lin(hb[..., :3]); blur = lambda a, s_: np.dstack([gaussian_filter(a[..., i], s_) for i in range(3)]); mk = np.zeros(hb.shape[:2], 'f4'); mk[dh['ny'], dh['nx']] = 1; bb = blur(lb * mk[..., None], 5) / (gaussian_filter(mk, 5)[..., None] + 1e-3); ba = blur(la, 4)
    t0_ = cKDTree(np.round(M.P, 5)); dq, iq = t0_.query(nk.P); shared = np.flatnonzero(dq < 2e-5); uvh, uvn = {}, {}
    for f, t in zip(M.F, M.T):
        for a, b in zip(f, t): uvh.setdefault(a, b)
    for f, t in zip(nk.F, nk.T):
        for a, b in zip(f, t): uvn.setdefault(a, b)
    sh = [i for i in shared if i in uvn and iq[i] in uvh]; pa, pb = M.U[[uvh[iq[i]] for i in sh]], nk.U[[uvn[i] for i in sh]] - [1024, 0]; ix = lambda im, p: im[np.clip(p[:, 1].astype(int), 0, 1023), np.clip(p[:, 0].astype(int), 0, 1023)]; gain = np.log(np.maximum(ix(ba, pa), 1e-3) / np.maximum(ix(bb, pb), 1e-3)); d_, j_ = cKDTree(nk.P[sh]).query(dh['np_'], k=16, workers=4); w_ = 1 / (d_ + 0.004) ** 2; lo_ = (gain[j_] * w_[..., None]).sum(1) / w_.sum(1)[:, None]; k_ = np.exp(-(d_[:, :1] / 0.045) ** 2) * 0.75 + 0.25; g_ = np.exp(lo_ * k_ + np.median(gain, 0) * (1 - k_)); G_ = np.ones_like(lb); G_[dh['ny'], dh['nx']] = g_; G_ = blur(G_ * mk[..., None], 3) / (gaussian_filter(mk, 3)[..., None] + 1e-3); lb = np.where(gaussian_filter(mk, 3)[..., None] > 0.02, lb * np.clip(G_, 0.4, 2.5), lb); hb[..., :3] = srgb(np.clip(lb, 0, 1)); png(n + '_hand2_a.png', hb); Image.open(DIR + n + '_hand_b.png').save(DIR + n + '_hand2_b.png'); print('collar tone', np.exp(np.median(gain, 0)).round(3), 'points', len(sh))
    eye_m = np.zeros((1024, 1024), bool); eye_m[:HH.EY, 768:] = True; pad_ = lambda s_, q: np.asarray(Image.open(DIR + f'{n}_{s_}_{q}.png')).astype('f4') / 255
    for q in 'ab': I = TH.lay(np.hstack([repad(pad_('head', q), M.U, M.T), repad(pad_('hand2', q), A.U, A.T, eye_m)]), q); Image.fromarray((np.clip(I, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(TEX + f'{n}_skin_{q}.png', compress_level=6); Image.open(DIR + f'{n}_garb_{q}.png').save(TEX + f'{n}_garb_{q}.png', compress_level=6)
    print('sheets', round(time.time() - t0, 1))
def shrink(im, w, h):
    """RGBA picture as floats -> smaller, every channel by itself (alpha carries a value, not cover)"""
    if im.shape[:2] == (h, w): return im
    return np.dstack([np.asarray(Image.fromarray(im[..., i].astype('f4'), 'F').resize((w, h), Image.LANCZOS)) for i in range(4)]).clip(0, 1)
def head_levels(n, goals, marks=None):
    """head with collar bones in several levels; -> pieces, eyeballs, mesh, data, hand mesh, its data, collar piece"""
    import herohand as HN
    M, d = load(n + '_head'); P = M.P; eb = d['eb']; X = {e: d['x_' + e] for e in EXPR}; ey, ez = eb[0][1], eb[0][2]; w = np.ones(len(P)); near = np.minimum(*[np.linalg.norm(P - e[:3], axis=1) for e in eb]); w += 5.0 * sm(0.030, 0.014, near); my = ey - 0.066; w += 2.5 * np.exp(-(((P[:, 1] - my) / 0.016) ** 2 + (P[:, 0] / 0.030) ** 2)) * (P[:, 2] > ez - 0.015); w += 1.5 * np.exp(-(((P[:, 1] - ey + 0.034) / 0.022) ** 2 + (P[:, 0] / 0.020) ** 2)) * (P[:, 2] > ez); w += 1.0 * sm(0.066, 0.076, np.abs(P[:, 0])) * (np.abs(P[:, 1] - ey + 0.012) < 0.045); w *= np.where(d['hl'] > 0.012, 0.45, 1.0)
    lp = d['lipc']; w += 7.0 * np.exp(-((P[:, 1] - np.interp(P[:, 0], lp[:, 0], lp[:, 1])) / 0.0036) ** 2) * (np.abs(P[:, 0]) < 0.030) * (P[:, 2] > ez - 0.018); A, dh = load(n + '_hand'); nk = A.sub((A.tag == HN.NECK) & ((WHO[n]()[1]['sex'] > 0.5) | (np.abs(A.P[A.F].mean(1)[:, 0]) < 0.119))); nk.U = nk.U + [1024, 0]; J_ = join_mesh([M, nk]); nn = np.vstack([M.N(), A.N()[cKDTree(A.P).query(nk.P)[1]]]); key = np.unique(np.round(J_.P / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); one, back = key[1], np.asarray(key[2]).ravel(); J_.P, J_.W, nn = J_.P[one], J_.W[one], nn[one]; J_.F = back[J_.F]; w = np.r_[w, np.ones(len(nk.P))][one]; XX = {e: np.vstack([X[e], np.zeros((len(nk.P), 3))])[one] for e in EXPR}; FL = np.vstack([d['fl'], np.tile([0.0, -1.0, 0.0], (len(nk.P), 1))])[one]; up = np.r_[d['up'], np.zeros(len(nk.P))][one]
    on_l = (np.abs(J_.P[:, 1] - np.interp(J_.P[:, 0], lp[:, 0], lp[:, 1])) < 0.0052) & (np.abs(J_.P[:, 0]) < 0.030) & (J_.P[:, 2] > ez - 0.014); ks_ = list(XX); J_, mo_ = J_.round(least=0.0009, where=on_l, more=[nn, w, up, FL] + [XX[e] for e in ks_]); nn, w, up, FL = mo_[:4]; nn = nz(nn); XX = {e: mo_[4 + i] for i, e in enumerate(ks_)}; J_.N = lambda: nn; J_.nor = nn; LV_ = [fitted(m, J_) for m in J_.lods(goals, w)]; LV_[0].full = J_; return LV_, XX, FL, up, eb, M, d, A, dh, nk
def with_n(m, src): t = cKDTree(src.P); q = src.N()[t.query(m.P)[1]]; m.nor = q; m.N = lambda: q; return m
def eyes_(eb, M, n_, Z, at, clear=1.0):
    """eyeballs with the light that reaches them between the lids"""
    o = []
    for i, e in enumerate(eb): m = HH.eye_mesh(e[:3], e[3:6], 1 - 2 * i, n_, at=at); m.T = np.asarray(m.T); q = of(m, Z, KEYE_, 1.0); a = np.asarray(H.occlusion(q['P'], q['N'], M.P, M.F, 40, 0.030)); D2 = ((q['P'][:, None] - q['P'][None]) ** 2).sum(-1); w_ = np.exp(-D2 / 0.0022 ** 2); a = (w_ * a[None]).sum(1) / w_.sum(1); a = a * (1 - 0.50 * sm(-0.0005, 0.0045, q['P'][:, 1] - e[1])); q['C'] = np.column_stack([np.ones((len(a), 3)), np.clip(0.12 + 0.95 * a, 0, 1)]); o.append(q)
    return o
def veil(L, solids, reach=0.30, rays=128, power=1.6, off=0.0018):
    """the wide soft shade of the body on itself, per vertex: under the jaw, behind the ears, below long hair; light from the sky counts most. L: finished pieces (their alpha is multiplied)"""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene(); TriangleMesh(sc, np.vstack([np.asarray(v, float)[np.asarray(f)] for v, f in solids]).astype('f4')); g = np.random.default_rng(3).standard_normal((rays, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True)
    for l in L:
        i = np.flatnonzero((l['V'][:, 1] < 0.5) | (np.abs(l['V'][:, 1] - 6.0) < 0.4)); P, N = np.asarray(l['P'], float)[i], nz(np.asarray(l['N'], float)[i]); D = nz(g[None] + N[:, None] * 1.02); O = np.repeat(P[:, None] + N[:, None] * off, rays, 1); t = np.asarray(sc.run(O.reshape(-1, 3).astype('f4'), D.reshape(-1, 3).astype('f4'), query='DISTANCE')).reshape(len(P), rays); w = 0.30 + 0.70 * sm(-0.35, 0.55, D[..., 1]); a = 1 - (w * np.where(t < reach, 1 - 0.5 * np.sqrt(np.clip(t / reach, 0, 1)), 0.0)).sum(1) / w.sum(1)
        j = cKDTree(P).query(P, k=min(9, len(P)))[1]; w = np.exp(-(np.linalg.norm(P[j] - P[:, None], axis=2) / 0.007) ** 2) * np.maximum((N[j] * N[:, None]).sum(-1), 0.0) ** 2 + 1e-6; a = (a[j] * w).sum(1) / w.sum(1); C = l['C'].copy(); C[i, 3] = C[i, 3] * np.clip(np.clip(0.03 + a, 0, 1) ** power, 0.30, 1.0); l['C'] = C
def hull_of(n):
    """the closed surfaces under long hair (tile 'coat'), for shade"""
    h = np.load(DIR + n + '_hair.npz'); q = 3 if 'P3' in h else 0
    if f'P{q}' not in h: return []
    U, F = h[f'U{q}'], h[f'F{q}']; m = ((U[F][..., 0] < 0.2505) & (U[F][..., 1] > 0.8120)).all(1); return [(h[f'P{q}'], F[m])] if m.any() else []
def hair_pieces(n):
    """lashes and locks out of <name>_hair.npz; long hair rests on the shoulders, so its lower half goes along with the upper back"""
    h = np.load(DIR + n + '_hair.npz'); I = np.eye(33); la = surf(h['lP'], h['lF'], h['lN'], h['lU'], np.tile(I[5], (len(h['lP']), 1)), 1.0, 1.0, h['lC'], {e: h['l_' + e] for e in EXPR}); hr = {}
    for q in (0, 1, 2, 3):
        if f'P{q}' not in h: hr[q] = None; continue
        lo = h[f'L{q}'][:, None]; hr[q] = surf(h[f'P{q}'], h[f'F{q}'], h[f'N{q}'], h[f'U{q}'], I[5][None] * (1 - lo) + I[3][None] * lo, 0.0, 1.0, h[f'C{q}']); hr[q]['V'][:, 0] = 1.0 + h[f'S{q}']          # above 1: how freely it swings
    return la, hr
def seat(h, low, full, reach=0.016, lift=0.0004):
    """the locks were combed over the full surface: on the reduced head every point keeps its height, otherwise they sink in here and there and show as light specks"""
    if h is None: return h
    f, l = Surf(full), Surf(low); P = np.array(h['P'], float)
    for i, p in enumerate(P):
        q, n, _ = f.near(p); a = (p - q) @ n
        if a > reach or a < -0.004: continue
        q2, n2, _ = l.near(p); b = (p - q2) @ n2; P[i] = p + n2 * np.clip(a - b + lift * (a > 0), -0.006, 0.006) * float(sm(reach, reach * 0.5, a))
    h['P'] = P; return h
def shards(h, low, stand=0.0028, name=''):
    """Locks that hardly rise above the painted hair are cut into light flakes by it: they go. The others start in the skin and lie clear of it from there on."""
    if h is None: return h
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    P = np.array(h['P'], float); F = np.asarray(h['I']).reshape(-1, 3); k, ix = np.unique(np.round(P, 6), axis=0, return_inverse=True); ix = ix.reshape(-1); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]]]); _, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(P), len(P))), directed=False)
    if len(np.unique(lab[F[:, 0]])) < 12: return h
    S = Surf(low); H = np.zeros(len(P)); M = np.zeros((len(P), 3)); far = np.zeros(len(P), bool)
    for i, p in enumerate(P): q, n, _ = S.near(p); H[i] = (p - q) @ n; M[i] = n; far[i] = np.linalg.norm(p - q) > 0.03
    top = np.full(lab.max() + 1, -1.0); np.maximum.at(top, lab, np.where(far, 1.0, H)); keep = top >= stand; up = keep[lab] & ~far & (H < 0.0009) & (H > -0.004); P[up] += M[up] * (0.0009 - H[up])[:, None]; used = np.unique(lab[F[:, 0]]); print(name, 'locks', len(used), 'kept', int(keep[used].sum()), 'heights (mm)', np.round(np.percentile(top[used], [5, 25, 50, 75, 95]) * 1000, 1))
    h['P'] = P.astype(np.asarray(h['P']).dtype); g = keep[lab[F[:, 0]]]; h['I'] = F[g] if np.asarray(h['I']).ndim == 2 else F[g].ravel(); return h
def sink(h, hair, low, gap=0.0055, reach=0.024):
    """under a closed body of hair the reduced skull may not show through: its points go at least so far below it"""
    if hair is None: return h
    import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    I = np.asarray(hair['I']).reshape(-1, 3); Q = np.asarray(hair['P'], float); m = (np.asarray(hair['U'], float) * [1024, 2048])[I].mean(1); I = I[((m[:, 0] < 256) & (m[:, 1] >= 1664)) | ((m[:, 0] >= 768) & (m[:, 1] >= 896) & (m[:, 1] < 1024))]
    if len(I) < 40: return h
    k, ix = np.unique(np.round(Q, 5), axis=0, return_inverse=True); I = ix.reshape(-1)[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; t = BVHTree.FromPolygons(k.tolist(), I.tolist()); fn = np.cross(k[I[:, 1]] - k[I[:, 0]], k[I[:, 2]] - k[I[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; mid = k[I].mean(1); c = np.array([0, k[:, 1].max() - 0.10, 0.0]); fn *= np.where(((mid - c) * fn).sum(1) < 0, -1, 1)[:, None]
    e = np.sort(np.vstack([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, n_ = np.unique(e, axis=0, return_counts=True); B = u[n_ == 1]; A_, D_ = k[B[:, 0]], k[B[:, 1]] - k[B[:, 0]]; L2 = (D_ * D_).sum(1) + 1e-12; P = np.array(h['P'], float); num = 0
    for i, p in enumerate(P):
        if p[1] < low: continue          # neck and shoulders stay where they are
        q, _, f, d = t.find_nearest(Vector(p), reach)
        if q is None: continue
        q = np.array(q); s_ = np.clip(((q - A_) * D_).sum(1) / L2, 0, 1); 
        if np.min(np.linalg.norm(A_ + D_ * s_[:, None] - q, axis=1)) < 0.0008: continue          # beside the hair, not under it
        a = (p - q) @ fn[f]
        if a > -gap: P[i] = p - fn[f] * (a + gap); num += 1
    h['P'] = P; print('sunk', num, 'of', len(P), end=' | '); return h
def lifts(L, P, up, reach=0.004):
    """how far the hair lifts every point of the head, in tenths of a millimetre: a hat presses it flat"""
    t = cKDTree(P); o = []
    for h in L: d, i = t.query(np.asarray(h['P'], float)); o.append([int(round(x)) for x in np.where((d < reach) & (np.asarray(h['V'])[:, 1] < 0.5), up[i], 0) * 1e4])
    return o
def torso(V):
    """shoulders and chest of the smooth base body, only for shade"""
    f = H.tris(H.BG['body'])[0]; y = V[f][..., 1]; k = (y.max(1) < H.joint(V, 'joint-neck')[1] - 0.005) & (y.min(1) > H.joint(V, 'joint-neck')[1] - 0.30); return V, f[k]
def fit_of(n):
    """size against the average head (for hats)"""
    V, k = WHO[n](); R = REF[int(k['sex'] > 0.5)](); T_ = cache('topo', topo); q = T_['v'][(~T_['mouth']) & (~T_['ear'])]; q = q[R[q, 1] > H.joint(R, 'joint-l-eye')[1] + 0.01]; q = q[R[q, 2] < H.joint(R, 'joint-l-eye')[2] + 0.01]; ft = [np.polyfit(R[q, i], V[q, i], 1) for i in range(3)]; return V, k, [float(f[0]) for f in ft] + [float(f[1]) for f in ft]
def repad(I, U, T, keep=None, reach=16):
    """the colours of every piece carried on beyond its outline, so that no seam shows the ground of the sheet"""
    from scipy.ndimage import distance_transform_edt, binary_erosion
    _, cv = H.raster(np.asarray(U) / I.shape[0], T, np.zeros((len(U), 1)), I.shape[:2], 0); cv = np.asarray(cv) > 0; cv = binary_erosion(cv, iterations=1) | (keep if keep is not None else False); d, ix = distance_transform_edt(~cv, return_indices=True); m = (d > 0) & (d <= reach); J = I.copy(); J[m] = I[ix[0][m], ix[1][m]]; return J
def sheets(n, M, nk, dh, size):
    """both squares side by side, the collar bones toned like the neck above them"""
    ha, hb = (np.asarray(Image.open(DIR + f'{n}_{s_}_a.png')).astype('f4') / 255 for s_ in ('head', 'hand')); hb = hb.copy(); la, lb = lin(ha[..., :3]), lin(hb[..., :3]); blur = lambda a, s_: np.dstack([gaussian_filter(a[..., i], s_) for i in range(3)]); mk = np.zeros(hb.shape[:2], 'f4'); mk[dh['ny'], dh['nx']] = 1; bb = blur(lb * mk[..., None], 5) / (gaussian_filter(mk, 5)[..., None] + 1e-3); ba = blur(la, 4); t0_ = cKDTree(np.round(M.P, 5)); dq, iq = t0_.query(nk.P); shared = np.flatnonzero(dq < 2e-5); uvh, uvn = {}, {}
    for f, t in zip(M.F, M.T):
        for a, b in zip(f, t): uvh.setdefault(a, b)
    for f, t in zip(nk.F, nk.T):
        for a, b in zip(f, t): uvn.setdefault(a, b)
    sh = [i for i in shared if i in uvn and iq[i] in uvh]; pa, pb = M.U[[uvh[iq[i]] for i in sh]], nk.U[[uvn[i] for i in sh]] - [1024, 0]; ix = lambda im, p: im[np.clip(p[:, 1].astype(int), 0, 1023), np.clip(p[:, 0].astype(int), 0, 1023)]; gain = np.log(np.maximum(ix(ba, pa), 1e-3) / np.maximum(ix(bb, pb), 1e-3)); d_, j_ = cKDTree(nk.P[sh]).query(dh['np_'], k=16, workers=4); w_ = 1 / (d_ + 0.004) ** 2; lo_ = (gain[j_] * w_[..., None]).sum(1) / w_.sum(1)[:, None]; k_ = np.exp(-(d_[:, :1] / 0.045) ** 2) * 0.75 + 0.25; g_ = np.exp(lo_ * k_ + np.median(gain, 0) * (1 - k_)); G_ = np.ones_like(lb); G_[dh['ny'], dh['nx']] = g_; G_ = blur(G_ * mk[..., None], 3) / (gaussian_filter(mk, 3)[..., None] + 1e-3); lb = np.where(gaussian_filter(mk, 3)[..., None] > 0.02, lb * np.clip(G_, 0.4, 2.5), lb); hb[..., :3] = srgb(np.clip(lb, 0, 1)); print('collar tone', np.exp(np.median(gain, 0)).round(3), 'points', len(sh)); png(n + '_hand2_a.png', hb)
    hm, _ = load(n + '_hand'); eye_ = np.zeros(hb.shape[:2], bool); eye_[:HH.EY, 768:] = True; two = lambda a, b: np.hstack([repad(a, M.U, M.T), repad(b, hm.U, hm.T, eye_)])
    A_ = two(ha, hb); B_ = two(*[np.asarray(Image.open(DIR + f'{n}_{s_}_b.png')).astype('f4') / 255 for s_ in ('head', 'hand')]); 
    A_, B_ = TH.lay(A_, 'a'), TH.lay(B_, 'b')
    if size is None: return A_, B_
    os.makedirs(TEX, exist_ok=True)
    for q, I_ in (('a', A_), ('b', B_)): Image.fromarray((shrink(I_, *size) * 255 + 0.5).astype('u1'), 'RGBA').save(TEX + f'{n}_skin_{q}.png', compress_level=6)
def pack_person(n, size=(1536, 768)):
    """the rest of the cast: head, hair and hands on a sheet of their own; they wear garments of the wardrobe"""
    import herohand as HN, scalp as SC
    t0 = time.time(); sk, st = 'skin:' + n, 'strand'; Z = (2048, 1024); LH, XX, FL, up, eb, M, d, A, dh, nk = head_levels(n, [8600, 3900, 1150, 270]); Lv = [LH[1], LH[2], LH[3], LH[0]]; hu = [of(m, Z, KSK, SKIN_, XX, mark=np.zeros(len(m.P), bool), fl=FL) for m in Lv]; at = (1792, 0); E3, E1, E2 = (eyes_(eb, M, q, Z, at) for q in (24, 12, 8)); TJ = {q: TH.pieces(WHO[n]()[0], d['lipc'], q, Z, KSK, 0.0, TAT) for q in (0, 3)}; hd = [join_([hu[i]] + list(e) + TJ.get(i, [])) for i, e in enumerate((E1, E2, [], E3))]; la, hr = hair_pieces(n); lh = with_n(A.sub(A.tag != HN.NECK), A); LL = [with_n(m, lh) for m in lh.lods([2800, 1150, 300, 70], np.ones(len(lh.P)))]; hn = []
    for m in (LL[1], LL[2], LL[3], LL[0]): m.v = m.bt = None; q = HN.mirrored(m); q.U, q.T = m.U, q.T; hn.append(join_([of(m, Z, KSK, SKIN_, at=(1024, 0)), of(q, Z, KSK, SKIN_, at=(1024, 0))]))
    V, k, ft = fit_of(n); veil(hd, [(M.P, M.F), (nk.P, nk.F), torso(V)] + hull_of(n)); [seat(hr[q], LH[l], LH[0].full) for q, l in ((0, 1), (1, 2), (3, 0))]; lf_ = lifts(hd, LH[0].full.P, up); [sink(hd[q], hr[q], eb.mean(0)[1] - 0.06) for q in (0, 1, 2, 3)]; m_ = dict(sex=float(k['sex'] > 0.5)); write('head_' + n, [{sk: hd[0], st: la}, {sk: hd[1]}, {sk: hd[2]}, {sk: hd[3], st: la}], dict(m_, kind='head', fit=ft, scalp=SC.field(n, [np.asarray(h_['P'], float) for h_ in hd]), hero=n, eye=[float(x) for x in eb.mean(0)[:3]], lift=lf_)); write('hair_' + n, [{st: hr[q]} if hr[q] is not None else {} for q in (0, 1, 2, 3)], dict(m_, kind='hair', strands=1)); write('hands_' + n, [{sk: q} for q in hn], dict(m_, kind='skin')); sheets(n, M, nk, dh, size); print('packed', n, round(time.time() - t0, 1))
if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True); n = sys.argv[2] if len(sys.argv) > 2 else 'jude'; {'head': head, 'hands': hands, 'outfit': outfit, 'hair': hair, 'pack': pack if n == 'jude' else pack_person}[sys.argv[1]](n)
