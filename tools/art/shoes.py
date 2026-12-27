"""Shoes for everybody. Laced leather shoes, trainers and ballet flats are CC0 MakeHuman models with photographed surfaces, set on our feet and given soles that reach the ground;
work boots are the hero's own pair, taken over to every foot. One 1024 sheet per style, shared by men and women.      python3 shoes.py [oxford sneaker flat boot]"""
from sewing import *
from cloth import border
import heroboot as HB
GROUND = -0.025; HERO = '/home/user/saltline/build/hero/'; PARTS = '/home/user/saltline/build/people/'
def stand(P, top):
    """The models stand like bare feet on the floor: the sole grows down to the ground, the upper follows less and less."""
    lo = P[:, 1].min(); k = np.clip((top - P[:, 1]) / (top - lo), 0, 1); P = P.copy(); P[:, 1] += (GROUND - lo) * k * k * (3 - 2 * k); return P
def creased(P, F, deg=46):
    """normals per corner: smooth across gentle bends, broken at the edges of soles and straps"""
    c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); n = nz(c + 1e-15); _, w = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_inverse=True); v = np.asarray(w).ravel()[F].ravel(); f = np.repeat(np.arange(len(F)), 3)
    A = sp.csr_matrix((np.ones(len(v)), (v, np.arange(len(v)))), (v.max() + 1, len(v))); M = (A.T @ A).tocoo(); a, b = M.row, M.col; ok = (n[f[a]] * n[f[b]]).sum(1) > np.cos(np.radians(deg)); o = np.zeros((len(v), 3)); np.add.at(o, a[ok], c[f[b[ok]]]); return nz(o + 1e-15).reshape(-1, 3, 3)
def corners(m, slot, kind):
    """finished rows: one place per position, texture place and direction"""
    N = creased(m.P, m.F).reshape(-1, 3); v, t = m.F.ravel(), m.T.ravel(); K = np.column_stack([v, t, np.round(N * 40).astype(int)]); _, one, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return rows(m.P[v[one]], N[one], m.U[t[one]], slot, kind, m.W[v[one]], np.asarray(inv).reshape(-1, 3))
def cover_(m, grow=10):
    """which texels the triangles use, and their piece"""
    q, k = H.raster(m.U[m.T.ravel()], np.arange(len(m.T) * 3).reshape(-1, 3), np.column_stack([np.repeat(m.tag, 3), m.U[m.T.ravel()]]), (Z2, Z2), grow); return np.where(k, np.round(q[..., 0]), -1).astype(int), np.asarray(k)
def slopes(L, s=0.8, k=1.0):
    """relief out of the light and dark of a photograph"""
    g = gaussian_filter(L, s); g = g - gaussian_filter(g, 9); gy, gx = np.gradient(g); return gx * k, gy * k
def sheet(style, col, tint, gx, gy, ro, ao, use):
    """writes the two pictures; col: share of the wearer's colour where tint is 1, own colour elsewhere"""
    from scipy.ndimage import distance_transform_edt as edt
    l = np.sqrt(1 + gx ** 2 + gy ** 2); A = np.dstack([srgb(np.clip(np.where(tint[..., None] > 0.5, col * REP, col), 0.0012, 1)), tint]); B = np.dstack([0.5 - 0.5 * gx / l, 0.5 - 0.5 * gy / l, np.clip(ao, 0.3, 1), np.clip(ro, 0.05, 1)]); iy, ix = edt(~use, return_indices=True)[1]
    for q, n in ((A, 'a'), (B, 'b')): Image.fromarray((np.clip(q[iy, ix], 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(PARTS + f'shoe_{style}_{n}.png')
def make(style, sex, m, goals, side, close=None, top=None, fab='leather'):
    """levels, shade and file of one pair. m: both shoes, places 0..1 on the sheet"""
    import hero as HE
    J = m.round(deg=16, least=0.004) if close is None else close; w = 1 + 1.2 * border(J.F, len(J.P)); full = len(J.F); fr = min(side / 4.0, 0.95); kind = CLOTH + 0.05 * FAB[fab]; L = []
    for i, q in enumerate((lambda q: q + [q[2].coarse(goals[3], w=w)])(J.lods([min(g, full) for g in goals[:3]], w))):
        L.append(join([corners(q, EXT + fr, kind)]))
    V = body(sex); f = H.tris(BG['body'])[0]; near = V[f][..., 1].max(1) < 0.6; HE.veil(L, [(J.P, J.F), (V, f[near & (V[f][..., 1].min(1) > 0.10)])], reach=0.12, rays=64, power=1.1); n = style + ('_m' if sex else '_f')
    write_part(n, [dict(body=L[1]), dict(body=L[2]), dict(body=L[3]), dict(body=L[0])], None, None, dict(kind='shoes', sex=sex, tex='shoe_' + style, mouth=mouth(J, sex, top))); print('  ' + n, [len(L[i]['I']) for i in (1, 2, 3, 0)], 'y %.3f .. %.3f' % (J.P[:, 1].min(), J.P[:, 1].max()), flush=True)
def model(src, sex, top):
    a = asset(src); F, T, Q = a.tris(); m = Mesh(stand(a.fit(body(sex)), top), F, T, np.column_stack([a.T[:, 0], 1 - a.T[:, 1]]), a.weights(WT), a.islands()[Q]); return welded(m)
def photo_(src, kind='diffuse'):
    f = [x for x in sorted(glob.glob(asset(src).dir + '/*.png')) if (kind in x.lower())]; im = Image.open(f[0]).convert('RGB'); im = im if im.size == (Z2, Z2) else im.resize((Z2, Z2), Image.LANCZOS); return np.asarray(im, 'f4') / 255
def leather(style, src, socks, under, contrast, sock, rough, gloss=0.0, tones=0.4):
    """photographed uppers: how each spot differs from the mean colour of the leather"""
    m = model(src, 1, 0.10); pc, use = cover_(m); D = lin(photo_(src)).astype('f4'); up = use & ~np.isin(pc, socks + under); mean = np.median(D[up], 0); R = D / mean; Lm = lum(R); hue = R / np.maximum(Lm, 1e-3)[..., None]; R = np.clip(Lm, 0.02, 9)[..., None] ** contrast * (1 + (np.clip(hue, 0.6, 1.7) - 1) * tones)
    R /= lum(R)[up].mean(); tint = np.where(up, 1.0, 0.0); col = np.where(up[..., None], np.clip(R, 0.03, 3.6), 0); us = use & np.isin(pc, under); col[us] = D[us] * 0.55; so = use & np.isin(pc, socks); q = lum(D); col[so] = (hexl(sock) * (q / max(q[so].mean(), 1e-3))[..., None] ** 0.8)[so]
    nm = [x for x in glob.glob(asset(src).dir + '/*normal.png')]
    if nm: n = photo_(src, 'normal') * 2 - 1; z = np.maximum(n[..., 2], 0.3); gx, gy = -n[..., 0] / z, n[..., 1] / z
    else: gx, gy = slopes(srgb(np.clip(lum(D), 0, 1)), 0.9, 5.0)
    a_, b_ = slopes(srgb(np.clip(lum(D), 0, 1)), 0.7, 2.0); gx, gy = np.where(so, 0.3, 1.0) * (gx + a_), np.where(so, 0.3, 1.0) * (gy + b_); hi = srgb(np.clip(lum(D), 0, 1)); cav = np.clip(1 - 2.2 * np.clip(gaussian_filter(hi, 7) - gaussian_filter(hi, 1.0), 0, 0.25), 0.5, 1)
    ro = np.where(so, 0.95, np.where(us, 0.85, rough - gloss * np.clip(Lm - 1, -0.6, 1.0) + 0.25 * (1 - cav))); sheet(style, col, tint, gx, gy, ro, cav, use); return m
def side_of(m):
    """metres that the whole sheet would measure on the shoe"""
    e = m.P[m.F]; A3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1).sum(); u = m.U[m.T]; A2 = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])).sum(); return float(np.sqrt(A3 / A2))
def pieces_(m): return [(int(i), int((m.tag == i).sum()), np.round(m.P[m.F[m.tag == i]].reshape(-1, 3).min(0), 3).tolist(), np.round(m.P[m.F[m.tag == i]].reshape(-1, 3).max(0), 3).tolist()) for i in np.unique(m.tag)]
def oxford():
    m = leather('oxford', 'shoes01', [4, 5], [1, 3], 0.85, '#1d1d20', 0.40, 0.10); s = side_of(m)
    for x in (1, 0): make('oxford', x, model('shoes01', x, 0.10), (3300, 1150, 430, 150), s, top=0.19)
def sneaker():
    m = leather('sneaker', 'shoes02', [6, 7], [2, 3], 0.50, '#c9c6be', 0.58, 0.06, 0.25); s = side_of(m)
    for x in (1, 0): make('sneaker', x, model('shoes02', x, 0.10), (3300, 1150, 430, 150), s, top=0.19)
def mouth(m, sex, top=None):
    """where the shoe ends, seen from the middle of the ankle: the centre of the left foot, 24 heights around it and, for shoes open over the instep, 24 distances. Skin below that line or in front of it is out of sight (people_lib.gd leaves it out)"""
    a = joints(sex)['an']; c = np.array([a[0], a[2] + 0.035])
    if top is not None: return [round(float(v), 4) for v in (*c, *[top] * 24)]
    _, back = np.unique(np.round(m.P * 2e4).astype(np.int64), axis=0, return_inverse=True); back = np.asarray(back).ravel(); F = back[m.F]; d = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1); u, n = np.unique(d, axis=0, return_counts=True); P = m.P[np.isin(back, u[n == 1]) & (m.P[:, 1] > 0) & (m.P[:, 0] > 0)]
    t = (np.arctan2(P[:, 0] - c[0], P[:, 2] - c[1]) + np.pi) / (2 * np.pi) * 24; o = np.argsort(t); t, P = t[o], P[o]; r = np.hypot(P[:, 0] - c[0], P[:, 2] - c[1]); k = np.arange(24) + 0.5; f = lambda v: np.interp(k, np.concatenate([t - 24, t, t + 24]), np.tile(v, 3)); R = np.where(np.abs(k - 12) < 4.6, f(r), 9.0); print('  opening', f(P[:, 1]).round(3).tolist(), R.round(3).tolist()); return [round(float(v), 4) for v in (*c, *f(P[:, 1]), *R)]
def darn(m, tol=0.00025):
    """the model's rim holds strips without width, which tear open when triangles are taken out: places closer together than tol become one, faces without area or lying back to back go"""
    pr = cKDTree(m.P).query_pairs(tol, output_type='ndarray'); g = sp.csr_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(m.P),) * 2); k = sp.csgraph.connected_components(g, directed=False)[1]; one = np.full(k.max() + 1, len(m.P)); np.minimum.at(one, k, np.arange(len(m.P))); F = one[k][m.F]
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); q = np.sort(F, axis=1); _, a, c = np.unique(np.where(ok[:, None], q, -1 - np.arange(len(F))[:, None]), axis=0, return_inverse=True, return_counts=True); twin = c[np.asarray(a).ravel()] > 1; print('  rim cleaned:', int((~ok).sum()), 'faces without area,', int((twin & ok).sum()), 'back to back'); keep = ok & ~twin
    use, inv = np.unique(F[keep], return_inverse=True); return Mesh(m.P[use], np.asarray(inv).reshape(-1, 3), m.T[keep], m.U, m.W[use], m.tag[keep])
def snug(m, sex, gap=0.0014, reach=0.026):
    """the edge of the opening lies against the foot, below it the leather follows less and less"""
    V = body(sex); f = H.tris(BG['body'])[0]; f = f[V[f][..., 1].max(1) < 0.22]; e = V[f]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); VN = np.zeros_like(V); [np.add.at(VN, f[:, i], n) for i in range(3)]; VN = nz(VN + 1e-15); b = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6.0; Q = np.einsum('kj,ijl->ikl', b, e).reshape(-1, 3); QN = nz(np.einsum('kj,ijl->ikl', b, VN[f]).reshape(-1, 3)); t = cKDTree(Q)
    _, back = np.unique(np.round(m.P * 2e4).astype(np.int64), axis=0, return_inverse=True); back = np.asarray(back).ravel(); F = back[m.F]; d = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1); u, c = np.unique(d, axis=0, return_counts=True); rim = np.isin(back, u[c == 1]) & (m.P[:, 1] > 0.0); far = cKDTree(m.P[rim]).query(m.P)[0]; g = np.clip(1 - far / reach, 0, 1); g = g * g * (3 - 2 * g); q = t.query(m.P)[1]; h = ((m.P - Q[q]) * QN[q]).sum(1); print('  opening stood off %.1f mm, at most %.1f' % (np.median(h[rim]) * 1e3, h[rim].max() * 1e3)); P = m.P - QN[q] * (np.maximum(h - gap, 0) * g)[:, None]; return Mesh(P, m.F, m.T, m.U, m.W, m.tag)
def flat():
    src = 'shoes/ballet_flats'; m = snug(darn(model(src, 0, 0.050)), 0); pc, use = cover_(m); D = lin(photo_(src, 'balletflats.png')).astype('f4'); print(pieces_(m)[:4]); up = use & np.isin(pc, [0, 4]); us = use & ~up; n = photo_(src, 'norm') * 2 - 1; z = np.maximum(n[..., 2], 0.3); L = lum(D); tint = np.where(up, 1.0, 0.0); q = L / max(np.median(L[up]), 1e-4); col = np.where(up[..., None], np.clip(q, 0.5, 1.6)[..., None] ** 0.5 * np.ones(3), hexl('#2a2320') * 1.0)
    ny, nx = np.mgrid[0:Z2, 0:Z2]; fl = np.random.default_rng(5).standard_normal((Z2, Z2)); fl = gaussian_filter(fl, 14); fl /= fl.std(); col = col * (1 + 0.05 * fl)[..., None]; use[-32:, -32:] = True; col[-32:, -32:] = 1.0; tint[-32:, -32:] = 1.0; ro = np.where(up, 0.34 + 0.03 * fl, 0.75); ro[-32:, -32:] = 0.55; gx, gy = -n[..., 0] / z * 0.8, n[..., 1] / z * 0.8; gx[-32:, -32:] = gy[-32:, -32:] = 0; sheet('flat', col, tint, gx, gy, ro, np.ones((Z2, Z2), 'f4'), use); s = side_of(m); make('flat', 0, m, (3600, 1100, 400, 130), s, close=m)
def boot():
    """the hero's boots: their part of his sheet laid out anew, the leather as a share of the wearer's colour"""
    d = np.load(HERO + 'jude_garb.npz'); k = np.isin(d['tag'], (90, 91, 92, 93, 94)); U = d['U'].astype(float); S = 2048.0; U = U * S if U.max() <= 1.5 else U; m = Mesh(d['P'], d['F'], d['T'], U, d['W'], d['tag']).sub(k); left = m.P[m.F].mean(1)[:, 0] > 0; print('boots', len(m.F), 'left', int(left.sum()), 'y', m.P[:, 1].min().round(4), m.P[:, 1].max().round(3)); lone = m.sub(left); old = lone.U.copy(); e = lone.P[lone.F]
    share = len(np.unique(np.round(m.U[m.T[left]].reshape(-1, 2), 1), axis=0)), len(np.unique(np.round(m.U[m.T].reshape(-1, 2), 1), axis=0)); print('texture places left/both', share); new = Mesh(lone.P, lone.F, lone.T, lone.U.copy(), lone.W, lone.tag); f_ = 1.0
    for _ in range(30):
        new.U = old * f_
        try: c = pack(new, Z2, pad=4, cell=4, turn=(), secs=8); break
        except ValueError: f_ *= 0.96
    print('scale %.2f cover %.2f' % (f_, c)); tri = np.arange(len(new.T) * 3).reshape(-1, 3); q, kv = H.raster(new.U[new.T.ravel()] / Z2, tri, np.column_stack([old[new.T.ravel()], np.repeat(new.tag, 3)]), (Z2, Z2), 8); kv = np.asarray(kv); A0, B0 = [np.asarray(Image.open(f'/home/user/saltline/game/art/hero/jude_garb_{z}.png').convert('RGBA'), 'f4') / 255 for z in 'ab']; k_ = A0.shape[0] / S
    from scipy.ndimage import map_coordinates as mc
    x, y = q[..., 0] * k_ - 0.5, q[..., 1] * k_ - 0.5; g = lambda I, z: mc(gaussian_filter(I[..., z], 0.35 / f_ if f_ < 0.9 else 0.0), [y, x], order=1, mode='nearest'); A, B = [np.dstack([g(I, z) for z in range(4)]) for I in (A0, B0)]; sx = np.sign(gaussian_filter(np.gradient(q[..., 0], axis=1).clip(-3, 3), 1.0)); sy = np.sign(gaussian_filter(np.gradient(q[..., 1], axis=0).clip(-3, 3), 1.0)); n1, n2 = (B[..., 0] * 2 - 1) * sx, (B[..., 1] * 2 - 1) * sy; z = np.sqrt(np.clip(1 - n1 ** 2 - n2 ** 2, 0.09, 1)); tg = np.round(q[..., 2]).astype(int); up = kv & (tg == 90); D = lin(A[..., :3]); mean = np.median(D[up], 0); print('leather', mean.round(4)); R = D / mean; Lm = np.maximum(lum(R), 1e-3); hue = R / Lm[..., None]; up &= hue[..., 2] < 1.7; R = np.clip(Lm, 0.03, 3.6)[..., None] * (1 + (np.clip(hue, 0.6, 1.6) - 1) * 0.5); R /= max(lum(R)[up].mean(), 1e-3)
    sheet('boot', np.where(up[..., None], R, D), np.where(up, 1.0, 0.0), -n1 / z, -n2 / z, B[..., 3], np.ones((Z2, Z2), 'f4'), kv); mir = {}; s = side_of(Mesh(new.P, new.F, new.T, new.U / Z2, new.W, new.tag))
    VM = body(1); sw = np.array([BI[b[0][:-2] + ('_r' if b[0].endswith('_l') else '_l')] if b[0][-2:] in ('_l', '_r') else j for j, b in enumerate(H.BONES)])
    for x in (1, 0):
        P = new.P.copy()
        if not x: V = body(0); i = np.unique(H.tris(BG['body'])[0]); i = i[(VM[i, 0] > 0.05) & (VM[i, 1] < 0.17)]; X = np.column_stack([VM[i], np.ones(len(i))]); M, *_ = np.linalg.lstsq(X, V[i], rcond=None); P = np.column_stack([P, np.ones(len(P))]) @ M
        P[:, 1] += GROUND - P[:, 1].min(); W = new.W[:, :33]; one = Mesh(P, new.F, new.T, new.U / Z2, W, new.tag); two = Mesh(P * [-1, 1, 1], new.F[:, [0, 2, 1]], new.T[:, [0, 2, 1]], new.U / Z2, W[:, np.argsort(sw)], new.tag); make('boot', x, join_mesh([one, two]), (4600, 1500, 480, 260), s, close=join_mesh([one, two]), top=0.125)
if __name__ == '__main__':
    for n in sys.argv[1:] or ('oxford', 'sneaker', 'flat', 'boot'): print(n, flush=True); globals()[n]()
