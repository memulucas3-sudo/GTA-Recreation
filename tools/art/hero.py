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
    V, k = HH.head_mesh('jude', **{'eyes/*-eye-height2-decr': 0, 'eyes/*-eye-height2-incr': 0.40, 'eyes/*-eye-height3-incr': 0.25, 'eyes/*-eye-height1-incr': 0.15, 'mouth/mouth-upperlip-height-incr': 0, 'mouth/mouth-lowerlip-height-incr': 0, 'eyes/*-eye-bag-decr': 0.75, 'ears/*-ear-scale-vert-incr': 0.35, 'ears/*-ear-trans-up': 0.40, 'nose/nose-hump-incr': 0.28, 'nose/nose-scale-depth-decr': 0.22, 'nose/nose-point-up': 0.22, 'nose/nose-scale-vert-decr': 0.12}); k.update(name='jude', under=1.0, hair_h=0.055, line=CROP, vol=dict(side=0.0040, back=0.0050, top=0.0100, front=0.0035), skin='#bd8c6e', hair='#2a1e18', photo=[('young_lightskinned_male_diffuse2', 0.65), ('middleage_lightskinned_male_diffuse', 0.35)], eye=('blue', 0.40), tired=0.40); return V, k
WHO = {'jude': jude}
LIDS = dict(blink=dict(close=1.0), smile=dict(close=0.16, drop=0.0010), mad=dict(close=0.20, drop=0.0006), fear=dict(lift=0.0017, drop=-0.0004))          # what the lids do in every expression
def save(f, M, **q): np.savez(DIR + f, P=M.P, F=M.F, T=M.T, U=M.U, W=M.W, N=M.N(), tag=M.tag, **q)
def load(f):
    d = np.load(DIR + f + '.npz'); m = Mesh(d['P'], d['F'], d['T'], d['U'], d['W'], d['tag']); n = d['N']; m.nor = n; m.N = lambda: n; return m, d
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
    fl = HH.flow(V, M.P, M.N()); M.P = Q; M.N = lambda: NQ
    save(n + '_head', M, fl=fl, up=up, eb=np.array([[*c, *r] for c, r in eb]), v=M.v, **D_); print('head', len(M.F))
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
        R = ST.crop(V, k, M, Q, NQ, hl, q)
        if R is not None: o.update({f'P{q}': R.P, f'N{q}': R.N, f'U{q}': R.U, f'C{q}': R.C, f'F{q}': R.F}); print('hair', q, len(R.F))
    L = ST.lashes(L_); o.update(lP=L[0], lN=L[1], lU=L[2], lC=L[3], lF=L[4], lZ=L[5])
    for e, q in LIDS.items(): o['l_' + e] = L_.move(L[0], L_.turn(L[0], root=L[5], **q), root=L[5]) - L[0]
    np.savez(DIR + n + '_hair.npz', **o)
# ---- levels and file
def surf(P, F, N, U, W, kind, dens=1.0, C=None, X=None, fl=None):
    """one piece of a surface: U texture places 0..1 (v down); kind + fine weave; dens = repeats of the weave per unit of U"""
    T, B = H.tangents(np.asarray(P, float), F, U); N = nz(N); s = np.sign((np.cross(N, T) * B).sum(1)); s[s == 0] = 1; b, w = H.top4(W); n = len(P); d = dict(P=np.asarray(P), N=N, G=np.column_stack([nz(T - N * (T * N).sum(1, keepdims=True)), s]), U=U, V=np.column_stack([np.broadcast_to(dens, (n,)), np.broadcast_to(kind, (n,))]), C=np.ones((n, 4)) if C is None else C, B=b, W=w, I=np.asarray(F, int))
    if fl is not None: a, b_ = (fl * T).sum(1), (fl * B).sum(1); l = np.maximum(np.hypot(a, b_), 1e-6); d['C'] = np.column_stack([d['C'][:, 0], 0.5 + 0.5 * a / l, 0.5 + 0.5 * b_ / l, d['C'][:, 3]])          # way of the hair in the frame of the sheet
    if X is not None: d['X'] = X
    return d
def of(m, size, kind, dens=1.0, X=None, at=(0, 0), mark=None, fl=None):
    """Mesh -> piece, split along the texture seams; kind, dens: numbers or functions tag -> number"""
    vi, ui, F = m.corners(); tg = np.zeros(len(vi), int); tg[F.ravel()] = np.repeat(m.tag, 3); f = lambda q: np.array([q(t) for t in tg], float) if callable(q) else q; return surf(m.P[vi], F, m.N()[vi], (m.U[ui] + np.array(at)) / np.array(size), m.W[vi], f(kind), f(dens), None if mark is None else np.column_stack([np.where(mark[vi], 250 / 255, 1.0), np.ones((len(vi), 3))]), X=None if X is None else {e: x[vi] for e, x in X.items()}, fl=None if fl is None else fl[vi])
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
            for a, t in ty.items(): x = v[a]; x = np.clip(x, 0, 1) * 255 + 0.5 if a == 'C' else (x[:, [0, 2, 1]] if a == 'I' else x); e[a] = put(x, t)
            for q in (EXPR if 'X' in v else ()): e['X_' + q] = put(v['X'][q], '<f4')
            d[s] = e
        Hd['lods'].append(d)
    h = json.dumps(Hd).encode(); h += b' ' * (-len(h) % 4); open(HD_OUT + name + '.bin', 'wb').write(b'SLP1' + struct.pack('<I', len(h)) + h + bytes(blob)); print(f'{name:14}', [{s: len(v['I']) for s, v in S.items()} for S in lods])
from heads import OUT as HD_OUT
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
    M, d = load(n + '_head'); P = M.P; eb = d['eb']; X = {e: d['x_' + e] for e in EXPR}; ey = eb[0][1]; ez = eb[0][2]; w = np.ones(len(P)); near = np.minimum(*[np.linalg.norm(P - e[:3], axis=1) for e in eb]); w += 5.0 * sm(0.030, 0.014, near); mo = P[M.F[M.tag == 3]].reshape(-1, 3); my = ey - 0.066; w += 2.5 * np.exp(-(((P[:, 1] - my) / 0.016) ** 2 + (P[:, 0] / 0.030) ** 2)) * (P[:, 2] > ez - 0.015); w += 1.5 * np.exp(-(((P[:, 1] - ey + 0.034) / 0.022) ** 2 + (P[:, 0] / 0.020) ** 2)) * (P[:, 2] > ez); w += 1.0 * sm(0.066, 0.076, np.abs(P[:, 0])) * (np.abs(P[:, 1] - ey + 0.012) < 0.045); w *= np.where((P[:, 1] > ey + 0.055) | ((P[:, 2] < -0.02) & (P[:, 1] > ey - 0.03) & (np.abs(P[:, 0]) < 0.066)), 0.45, 1.0)
    A, dh = load(n + '_hand'); import herohand as HN; nk = A.sub(A.tag == HN.NECK); nk.U = nk.U + [1024, 0]; J_ = join_mesh([M, nk]); nn = np.vstack([M.N(), A.N()[:len(nk.P)] if len(nk.P) == len(A.P) else cKDTree(A.P).query(nk.P)[1][:, None] * 0 + A.N()[cKDTree(A.P).query(nk.P)[1]]]); key = np.unique(np.round(J_.P / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); one, back = key[1], np.asarray(key[2]).ravel(); J_.P, J_.W, nn = J_.P[one], J_.W[one], nn[one]; J_.F = back[J_.F]; w = np.r_[w, np.ones(len(nk.P))][one]; XX = {e: np.vstack([X[e], np.zeros((len(nk.P), 3))])[one] for e in EXPR}; FL = np.vstack([d['fl'], np.tile([0.0, -1.0, 0.0], (len(nk.P), 1))])[one]; G, d = load(n + '_garb'); side = d['side']; band_fit(G, J_.P, nn, J_.F); tee = G.sub(np.isin(G.tag, (80, 81))); from mathutils import Vector; from mathutils.bvhtree import BVHTree; bt = BVHTree.FromPolygons(tee.P.tolist(), tee.F.tolist()); low = np.flatnonzero(J_.P[:, 1] < H.joint(refm(), 'joint-neck')[1] + 0.06); mv = np.zeros(len(J_.P)); hide = np.zeros(len(J_.P), bool)
    e_ = np.vstack([J_.F[:, [0, 1]], J_.F[:, [1, 2]], J_.F[:, [2, 0]]]); import scipy.sparse as sps; Ad = sps.coo_matrix((np.ones(len(e_) * 2), (np.r_[e_[:, 0], e_[:, 1]], np.r_[e_[:, 1], e_[:, 0]])), (len(J_.P),) * 2).tocsr(); Ad.data[:] = 1; deg = np.maximum(np.asarray(Ad.sum(1)).ravel(), 1)
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    sc = rtcs.EmbreeScene(); cl = G.sub(np.isin(G.tag, (1, 2, 3, 10, 11, 20, 21, 30, 31, 40, 41, 50, 51, 80, 81))); TriangleMesh(sc, cl.P.astype('f4'), cl.F.astype('i4')); rd = np.random.default_rng(8); esc = np.zeros(len(low))
    for _ in range(96): d_ = nz(rd.standard_normal((len(low), 3))); d_ *= np.sign((d_ * nn[low]).sum(1, keepdims=True)); esc += np.asarray(sc.run((J_.P[low] + nn[low] * 0.0007 + d_ * 0.0005).astype('f4'), d_.astype('f4'))) < 0
    for i, free_ in zip(low, esc):
        a, b = J_.P[i], nn[i]; r1 = bt.ray_cast(Vector(a - b * 0.003), Vector(b), 0.05)[3]; r2 = bt.ray_cast(Vector(a + b * 0.0005), Vector(-b), 0.024)[3]; near = bt.find_nearest(Vector(a))[3]; under = r1 is not None or r2 is not None; hide[i] = free_ == 0 and near > 0.004; w[i] = max(w[i], 4.0 * np.exp(-(near / 0.010) ** 2)); mv[i] = (0.0034 if under else 0.0012 * np.exp(-(near / 0.007) ** 2)) + (r2 if r1 is None and r2 is not None else 0.0)
    for _ in range(4): mv = np.maximum(mv, 0.92 * (Ad @ mv) / deg)
    J_.P = J_.P - nn * mv[:, None]; free = cKDTree(J_.P[np.setdiff1d(low, np.flatnonzero(hide))]); hide[low] &= free.query(J_.P[low])[0] > 0.008; J_.N = lambda: nn; J_.nor = nn; full = J_; print('head and collar', len(J_.F), 'points shared', len(back) - len(one)); LH = [with_n(m, full) for m in J_.lods([10800, 5200, 1330, 300], w)]; Lv = [LH[1], LH[2], LH[3], LH[0]]; HT = lambda q: q in (1, 2, 3); hu = [of(m, Z, KSK, SKIN_, XX, mark=hide, fl=FL) for m in Lv]
    # eyes: light that reaches them between the lids
    def eyes(n_): 
        o = []
        for i, e in enumerate(eb):
            m = HH.eye_mesh(e[:3], e[3:6], 1 - 2 * i, n_, at=(1792, 0)); m.T = np.asarray(m.T); q = of(m, Z, KEYE_, 1.0); a = H.occlusion(q['P'], q['N'], M.P, M.F, 40, 0.030); a = np.asarray(a); D2 = ((q['P'][:, None] - q['P'][None]) ** 2).sum(-1); w_ = np.exp(-D2 / 0.0022 ** 2); a = (w_ * a[None]).sum(1) / w_.sum(1); y = (q['P'][:, 1] - e[1]); a = a * (1 - 0.50 * sm(-0.0005, 0.0045, y)); q['C'] = np.column_stack([np.ones((len(a), 3)), np.clip(0.12 + 0.95 * a, 0, 1)]); o.append(q)
        return o
    E3, E1 = eyes(24), eyes(12); eye = [E1, eyes(8), [], E3]; hd = [join_([hu[i]] + list(eye[i])) for i in range(4)]
    # lashes hang on the lids: every one follows the lid point it grows from
    h = np.load(DIR + n + '_hair.npz'); h5 = np.tile(np.eye(33)[5], (len(h['lP']), 1)); la = surf(h['lP'], h['lF'], h['lN'], h['lU'], h5, 1.0, 1.0, h['lC'], {e: h['l_' + e] for e in EXPR}); hr = {q: surf(h[f'P{q}'], h[f'F{q}'], h[f'N{q}'], h[f'U{q}'], np.tile(np.eye(33)[5], (len(h[f'P{q}']), 1)), 0.0, 1.0, h[f'C{q}']) if f'P{q}' in h else None for q in (0, 1, 2, 3)}
    # hands: left and mirrored right, collar bones with the head
    lh = A.sub(A.tag != HN.NECK)
    lh = with_n(lh, A); wh = np.ones(len(lh.P)); LL = lh.lods([3000, 1350, 330, 70], wh); LL = [with_n(m, lh) for m in (LL[1], LL[2], LL[3], LL[0])]; hn = []
    for m in LL: m.v = m.bt = None; q = HN.mirrored(m); q.U, q.T = m.U, q.T; hn.append(join_([of(m, Z, KSK, SKIN_, at=(1024, 0)), of(q, Z, KSK, SKIN_, at=(1024, 0))]))
    # size against the average head (for bought hats and haircuts) and how far every point lies inside the hairline
    import scalp as SC; V, k = WHO[n](); R = refm(); T_ = cache('topo', topo); q = T_['v'][(~T_['mouth']) & (~T_['ear'])]; q = q[R[q, 1] > H.joint(R, 'joint-l-eye')[1] + 0.01]; q = q[R[q, 2] < H.joint(R, 'joint-l-eye')[2] + 0.01]; ft = [np.polyfit(R[q, i], V[q, i], 1) for i in range(3)]; ft = [float(f[0]) for f in ft] + [float(f[1]) for f in ft]
    m_ = dict(sex=1.0); write('head_' + n, [{sk: hd[0], st: la}, {sk: hd[1]}, {sk: hd[2]}, {sk: hd[3], st: la}], dict(m_, kind='head', fit=ft, scalp=SC.field(n, [np.asarray(h_['P'], float) for h_ in hd]), hero=n)); write('hair_' + n, [{st: hr[q]} if hr[q] is not None else {} for q in (0, 1, 2, 3)], dict(m_, kind='hair', strands=1)); write('hands_' + n, [{sk: q} for q in hn], dict(m_, kind='skin'))
    # clothes
    def lining(m, rays=60000):
        """the inside of the jacket where one can look into it: the same triangles turned round"""
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        A_ = join_mesh([m, tee]); sc = rtcs.EmbreeScene(); TriangleMesh(sc, A_.P.astype('f4'), A_.F.astype('i4')); r = np.random.default_rng(4); az, el_ = r.uniform(-1.35, 1.35, rays), r.uniform(-0.25, 1.15, rays); d_ = -np.column_stack([np.sin(az) * np.cos(el_), np.sin(el_), np.cos(az) * np.cos(el_)]); o = np.column_stack([r.uniform(-0.16, 0.16, rays), r.uniform(0.94, 1.62, rays), r.uniform(-0.04, 0.12, rays)]) - d_ * 0.8; hit = np.asarray(sc.run(o.astype('f4'), d_.astype('f4'))); ok = (hit >= 0) & (hit < len(m.F)); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); k = ok.copy(); k[ok] = (f[hit[ok]] * d_[ok]).sum(1) > 0; see = np.bincount(hit[k], minlength=len(m.F)) >= 2; pt = np.zeros(len(m.P), bool); pt[m.F[see].ravel()] = True; see = pt[m.F].any(1) & np.isin(m.tag, (1, 2, 3)); q = m.sub(see)
        if not len(q.F): return None
        N_ = m.N()[cKDTree(m.P).query(q.P)[1]]; q.P = q.P - N_ * 0.0009; q.F, q.T = q.F[:, ::-1], q.T[:, ::-1]; q.nor = -N_; q.N = lambda: -N_; return q
    S2 = (2048, 2048); mm = {**{t: 0.00082 for t in range(1, 70)}, 70: 0.00141, 71: 0.00141, 80: float(d['dt']), 81: float(d['dt']), 90: 0.001, 91: 0.001, 92: 0.002, 93: 0.0008, 94: 0.0008}; fab = lambda t: 0.0 + 0.05 * (JERSEY if t == 80 else RIBS if t == 81 else LEATHER_ if t == 90 else PLAIN_ if t in (60, 91, 92, 93, 94) else DENIM); dens = lambda t: 2048 * mm[int(t)] / (0.040 if t < 90 else 0.050)
    def group(tags, goals, small=(), line=()):
        """small: laces and the like, left out further away"""
        m = with_n(G.sub(np.isin(G.tag, tags)), G); g = [min(q, len(m.F)) for q in goals]; L = m.lods(g); k = with_n(m.sub(~np.isin(m.tag, small)), m).lods([max(goals[2], 1), goals[3]]) if len(small) else L[2:]; o = []
        for i, q in enumerate((L[1], k[0], k[1], L[0])):
            q = with_n(q, m); a = of(q, S2, fab, dens); l = lining(q) if i in line else None
            if l is not None: l = of(l, S2, fab, dens); l['C'][:, 3] = 0.50; l['C'][:, :3] = 0.92; a = join_([a, l])
            o.append(a)
        return o
    body = (1, 2, 3, 10, 11, 20, 21, 30, 31, 40, 41, 50, 51, 60); ja = group(body, (12000, 5600, 1500, 330), line=(0, 1, 3)); te = group((80, 81), (2300, 1100, 260, 60)); je = group((70, 71), (7000, 3200, 900, 220)); bo = group((90, 91, 92, 93, 94), (7800, 2900, 620, 130), (93, 94)); write(n + '_m', [{gb: join_([ja[i], te[i]])} for i in range(4)], dict(m_, kind='top', cover=0.985, crew=1)); write('jeans_' + n, [{gb: je[i]} for i in range(4)], dict(m_, kind='bottom', hem=0.135)); write('boot_' + n, [{gb: bo[i]} for i in range(4)], dict(m_, kind='shoes', worn=1)); print('packed', round(time.time() - t0, 1))
    # sheets for the game
    os.makedirs(TEX, exist_ok=True)
    ha, hb = (np.asarray(Image.open(DIR + f'{n}_{s_}_a.png')).astype('f4') / 255 for s_ in ('head', 'hand')); hb = hb.copy(); la, lb = lin(ha[..., :3]), lin(hb[..., :3]); blur = lambda a, s_: np.dstack([gaussian_filter(a[..., i], s_) for i in range(3)]); mk = np.zeros(hb.shape[:2], 'f4'); mk[dh['ny'], dh['nx']] = 1; bb = blur(lb * mk[..., None], 5) / (gaussian_filter(mk, 5)[..., None] + 1e-3); ba = blur(la, 4)
    t0_ = cKDTree(np.round(M.P, 5)); dq, iq = t0_.query(nk.P); shared = np.flatnonzero(dq < 2e-5); uvh, uvn = {}, {}
    for f, t in zip(M.F, M.T):
        for a, b in zip(f, t): uvh.setdefault(a, b)
    for f, t in zip(nk.F, nk.T):
        for a, b in zip(f, t): uvn.setdefault(a, b)
    sh = [i for i in shared if i in uvn and iq[i] in uvh]; pa, pb = M.U[[uvh[iq[i]] for i in sh]], nk.U[[uvn[i] for i in sh]] - [1024, 0]; ix = lambda im, p: im[np.clip(p[:, 1].astype(int), 0, 1023), np.clip(p[:, 0].astype(int), 0, 1023)]; gain = np.log(np.maximum(ix(ba, pa), 1e-3) / np.maximum(ix(bb, pb), 1e-3)); d_, j_ = cKDTree(nk.P[sh]).query(dh['np_'], k=16, workers=4); w_ = 1 / (d_ + 0.004) ** 2; lo_ = (gain[j_] * w_[..., None]).sum(1) / w_.sum(1)[:, None]; k_ = np.exp(-(d_[:, :1] / 0.045) ** 2) * 0.75 + 0.25; g_ = np.exp(lo_ * k_ + np.median(gain, 0) * (1 - k_)); G_ = np.ones_like(lb); G_[dh['ny'], dh['nx']] = g_; G_ = blur(G_ * mk[..., None], 3) / (gaussian_filter(mk, 3)[..., None] + 1e-3); lb = np.where(gaussian_filter(mk, 3)[..., None] > 0.02, lb * np.clip(G_, 0.4, 2.5), lb); hb[..., :3] = srgb(np.clip(lb, 0, 1)); png(n + '_hand2_a.png', hb); Image.open(DIR + n + '_hand_b.png').save(DIR + n + '_hand2_b.png'); print('collar tone', np.exp(np.median(gain, 0)).round(3), 'points', len(sh))
    for q in 'ab': L_, R_ = (Image.open(DIR + f'{n}_{s}_{q}.png') for s in ('head', 'hand2')); I = Image.new('RGBA', (2048, 1024)); I.paste(L_, (0, 0)); I.paste(R_, (1024, 0)); I.save(TEX + f'{n}_skin_{q}.png', compress_level=6); Image.open(DIR + f'{n}_garb_{q}.png').save(TEX + f'{n}_garb_{q}.png', compress_level=6)
    print('sheets', round(time.time() - t0, 1))
if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True); n = sys.argv[2] if len(sys.argv) > 2 else 'jude'; {'head': head, 'hands': hands, 'outfit': outfit, 'hair': hair, 'pack': pack}[sys.argv[1]](n)
