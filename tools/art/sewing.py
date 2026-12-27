"""Clothes for everybody: the CC0 MakeHuman suits, fitted to our bodies, taken apart into single garments and finished anew: one 1024 sheet each, photographed folds, seams, hems, wear, own cloth.
Colours are shares of the wearer's colour (1 = just that), stored as share * 0.214 so that the shader's tint * 4.66 gives them back; places with alpha 0 keep their own colour.   The cuts themselves are in tailor.py"""
from herolib import *
import functools, glob, sys, time, zlib
from PIL import Image, ImageDraw, ImageFont
from collections import defaultdict
Z2 = 1024; REP = 0.214; WT = H.weights(); TOP, BOT, EXT = 3, 4, 5
FAB = dict(denim=0, jersey=1, leather=2, rib=3, twill=4, plain=5, wool=7); ROUGH = dict(denim=0.86, jersey=0.90, leather=0.46, rib=0.92, twill=0.80, plain=0.78, wool=0.93)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', '')
import scipy.sparse as sp
body = functools.lru_cache(None)(lambda sex: (refm if sex else reff)()); asset = functools.lru_cache(None)(lambda n: mhclo.Asset(('sys/clothes/' if '/' not in n else '') + n))
@functools.lru_cache(None)
def joints(sex):
    V = body(sex); j = lambda n: H.joint(V, 'joint-' + n)
    return dict(neck=j('neck'), sh=j('l-shoulder'), el=j('l-elbow'), ha=j('l-hand'), hip=j('l-upper-leg'), kn=j('l-knee'), an=j('l-ankle'), pel=j('pelvis'))
def Y(sex, v):
    """a height of the men's body on the women's"""
    return float(v if sex else v * joints(0)['neck'][1] / joints(1)['neck'][1])
@functools.lru_cache(None)
def picture(name, kind):
    """diffuse in linear light, normal or shade map of a suit"""
    f = [x for x in glob.glob(asset(name).dir + '/*') if x.lower().endswith(('_' + kind + '.png', '_' + kind + '.jpg'))]
    if not f: return None
    im = photo(f[0]); return lin(im).astype('f4') if kind == 'diffuse' else im
def welded(m, tol=3e-4):
    """the suits' files give some patches texture corners of their own although they lie in the same place as their neighbours': made one again, else every such patch gets its own directions on the cloth"""
    vi, ui, G = m.corners(); u = m.U[ui]; o = np.argsort(vi, kind='stable'); b = np.r_[0, np.nonzero(np.diff(vi[o]))[0] + 1, len(o)]; to = np.arange(len(vi))
    for a, e in zip(b[:-1], b[1:]):
        for i in range(a + 1, e):
            d = np.abs(u[o[a:i]] - u[o[i]]).max(1); j = int(d.argmin())
            if d[j] < tol: to[o[i]] = to[o[a + j]]
    one, inv = np.unique(to, return_inverse=True); return Mesh(m.P, m.F, np.asarray(inv).ravel()[G], u[one], m.W, m.tag)
def take(sex, name, isl=None, shell=None, tag=None):
    a = asset(name); F, T, Q = a.tris(); I, S = a.islands()[Q], a.shells()[Q]; k = np.ones(len(F), bool)
    if shell is not None: k &= np.isin(S, shell)
    if isl is not None: k &= np.isin(I, isl)
    m = Mesh(a.fit(body(sex)), F, T, np.column_stack([a.T[:, 0], 1 - a.T[:, 1]]), a.weights(WT), I).sub(k); m = welded(m)
    if tag is not None: m.tag[:] = tag
    return plug(m) if name == 'male_elegantsuit01' else m
@functools.lru_cache(None)
def folds(sex, name, isl=None, shell=None):
    """the folds a normal map shows, as directions in space: places, how far the normal leans, smooth normal"""
    m = take(sex, name, isl, shell); M = Mesh(m.P, m.F, m.T, m.U * Z2, m.W, m.tag); n, _, cov = bring_normal(m, M, (Z2, Z2), picture(name, 'normal'), grow=0); b = Bake(M, Z2, grow=0); k = b.cov & cov; k[1::2] = False; k[:, 1::2] = False
    return cKDTree(b.p[k]), (n - b.n)[k], b.n[k]
def push(m, d):
    """moves the cloth outwards by d metres (number or one per place)"""
    m.P = m.P + softn(m, 0.02) * np.broadcast_to(np.asarray(d, float), (len(m.P),))[:, None]; return m
def neigh(P, F):
    e = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); n = len(P); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); l = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); return A, max(float(np.median(l)), 1e-4), np.maximum(np.asarray(A.sum(1)).ravel(), 1)
def iron(m, n, edge=0, lam=0.50, mu=-0.53):
    """takes out crumples as small as the mesh itself (n rounds, size kept); edge rounds make open hems even lines, corners stay"""
    A, l, k = neigh(m.P, m.F); P = m.P.copy(); L_ = [np.asarray(q) for q in loops(m.F) if len(q) > 5]; b = np.zeros(len(P), bool)
    for q in L_: b[q] = True
    for _ in range(n):
        for f in (lam, mu): D = np.asarray(A @ P) / k[:, None] - P; D[b] = 0; P = P + f * D
    if edge:
        for q in L_:
            Q = P[q]; s_ = max(2, min(int(round(0.022 / max(np.median(np.linalg.norm(np.diff(Q, axis=0), axis=1)), 1e-4))), len(q) // 6)); a, c = nz(Q - np.roll(Q, s_, 0) + 1e-9), nz(np.roll(Q, -s_, 0) - Q + 1e-9); w = sm(0.45, 0.80, (a * c).sum(1)); w = np.minimum(w, np.minimum(np.roll(w, 1), np.roll(w, -1)))[:, None]
            for _ in range(edge):
                for f in (lam, mu): Q = Q + f * w * ((np.roll(Q, 1, 0) + np.roll(Q, -1, 0)) / 2 - Q)
            P[q] = Q
    m.P = P; m.v = m.bt = None; return m
def ease(m, reach, pieces=None):
    """the same cloth without its small folds (they are in the normal map): for the levels of the game. Layers that lie on each other move together"""
    A, l, k = neigh(m.P, m.F); n = int(np.clip((reach / l) ** 2 * 1.4, 2, 40)); q = iron(Mesh(m.P.copy(), m.F, m.T, m.U, m.W, m.tag), n, max(n, 6)); D = q.P - m.P; t = cKDTree(m.P); d, i = t.query(m.P, k=min(24, len(m.P)), distance_upper_bound=0.016); w = np.exp(-(np.where(np.isfinite(d), d, 9) / 0.007) ** 2); i = np.where(np.isfinite(d), i, 0); D = (D[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; q.P = m.P + D; return q
def softn(m, reach):
    """normals of the large shape only, small folds smoothed away"""
    N = m.N(); A, l, k = neigh(m.P, m.F)
    for _ in range(int(np.clip((reach / l) ** 2, 1, 40))): N = nz(0.4 * N + 0.6 * (A @ N) / k[:, None] + 1e-12)
    return N
def ring(m, where=lambda c: c[1]):
    """the open edge with the highest value of `where` (of its middle) as an ordered list of places"""
    L = [l for l in loops(m.F) if len(l) > 5]; return max(L, key=lambda l: where(m.P[l].mean(0)))
def rings(m): return [l for l in loops(m.F) if len(l) > 5 and np.linalg.norm(np.ptp(m.P[l], axis=0)) > 0.05]
def gather(m, sel, wide=0.05, pull=0.004, puff=0.004):
    """a knitted band pulls the cloth in at an opening, right behind it the cloth puffs out"""
    q = [m.P[l] for l in rings(m) if sel(m.P[l].mean(0))]
    if not q: return m
    d = cKDTree(np.vstack([even(x, 160, closed=True) for x in q])).query(m.P)[0]; return push(m, np.where(d < wide, -pull * sm(wide, wide * 0.7, d), puff * sm(wide + 0.045, wide + 0.012, d)))
def spread(m, step=0.005):
    """points all over a surface with their normals, for distances"""
    N = softn(m, 0.012); P, F = m.P, m.F; e = np.linalg.norm(P[F[:, [1, 2, 0]]] - P[F], axis=2).max(1); u = np.unique(F); O, Q = [P[u]], [N[u]]          # only places the faces use: the base body also has helper points that float outside of the skin
    for k in np.unique(np.clip(np.ceil(e / step), 1, 14)).astype(int):
        f = F[np.clip(np.ceil(e / step), 1, 14) == k]; b = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i) if max(i, j, k - i - j) < k]) / k
        if len(b): O.append(np.einsum('bi,fij->fbj', b, P[f]).reshape(-1, 3)); Q.append(nz(np.einsum('bi,fij->fbj', b, N[f])).reshape(-1, 3))
    return cKDTree(np.vstack(O)), np.vstack(O), np.vstack(Q)
def links(m, k=9, reach=0.014):
    """edges of the mesh and, across layers that lie on each other, to the nearest places: what moves together"""
    e = np.unique(np.sort(np.vstack([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1), axis=0); d, i = cKDTree(m.P).query(m.P, k=k, distance_upper_bound=reach); a = np.repeat(np.arange(len(m.P)), k); i = i.ravel(); ok = np.isfinite(d.ravel()) & (a < np.minimum(i, len(m.P)))
    return np.unique(np.vstack([e, np.column_stack([a[ok], i[ok]])]), axis=0)
def apart(m, wall, gap, side, reach=0.05, where=None, times=3, slope=0.16, cap=0.018):
    """keeps cloth m at least `gap` outside (side 1) or inside (side -1) of a surface. The space round the surface is stretched smoothly, so all layers of the cloth keep their shape and their order"""
    t, P, N = wall if isinstance(wall, tuple) else spread(wall); n = len(m.P); e = links(m); a_, b_ = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; A = sp.coo_matrix((np.ones(len(a_)), (a_, b_)), (n, n)).tocsr(); k = np.maximum(np.asarray(A.sum(1)).ravel(), 1); f = m.F; tot = np.zeros(n)
    for r in range(times):
        S = np.vstack([m.P, (m.P[f] + m.P[f[:, [1, 2, 0]]]).reshape(-1, 3) / 2, m.P[f].mean(1)]); d, j = t.query(S, distance_upper_bound=reach); ok = np.isfinite(d); j = np.where(ok, j, 0); h = ((S - P[j]) * N[j]).sum(1) * side; need = np.where(ok & (np.abs(h) > 0.35 * np.minimum(d, 9)), np.clip(gap - h, 0, cap), 0)
        if where is not None: need = need * where(S)
        if need.max() < 3e-4: break
        w = need[:n].copy(); q = need[n:n + 3 * len(f)].reshape(-1, 3); c = need[n + 3 * len(f):]; [np.maximum.at(w, f[:, z], np.maximum(np.maximum(q[:, z], q[:, z - 1]), c)) for z in range(3)]; le = np.linalg.norm(m.P[a_] - m.P[b_], axis=1); v = w.copy()
        for _ in range(80):
            u = v.copy(); np.maximum.at(u, a_, v[b_] - slope * le)
            if np.abs(u - v).max() < 1e-5: break
            v = u
        for _ in range(8): v = np.maximum(0.4 * v + 0.6 * np.asarray(A @ v) / k, w * 0.85)
        x, i = t.query(m.P, k=24, distance_upper_bound=0.09); g = np.isfinite(x); i = np.where(g, i, 0); y = np.where(g, np.exp(-(np.where(g, x, 9) / 0.030) ** 2), 0) + 1e-9 * g; D = (N[i] * (y * np.clip((N[i] * N[i[:, :1]]).sum(-1), 0, 1))[..., None]).sum(1); D = nz(D + 1e-12)
        for _ in range(6): D = nz(0.4 * D + 0.6 * np.asarray(A @ D) / k[:, None] + 1e-12)
        v = np.clip(v, 0, np.maximum(cap - tot, 0)); tot += v; m.P = m.P + D * (side * v)[:, None]; m.v = m.bt = None
    return m
def plug(m, size=0.05):
    """closes the small holes behind buttons"""
    ch = {}; nF, nT, tg = [], [], []
    for f_, t_, g_ in zip(m.F, m.T, m.tag):
        for a, b in ((0, 1), (1, 2), (2, 0)): ch[(f_[a], f_[b])] = (t_[a], t_[b], g_)
    P, U, W = [m.P], [m.U], [m.W]; np_, nu = len(m.P), len(m.U)
    for l in loops(m.F):
        if len(l) < 3 or np.linalg.norm(np.ptp(m.P[l], axis=0)) > size: continue
        E_ = [(a, b) if (a, b) in ch else (b, a) for a, b in zip(l, list(l[1:]) + [l[0]])]
        if any(x not in ch for x in E_): continue
        P.append(m.P[l].mean(0)[None]); W.append(m.W[l].mean(0)[None]); U.append(np.mean([m.U[ch[x][0]] for x in E_], 0)[None])
        for x in E_: c = ch[x]; nF.append((x[1], x[0], np_)); nT.append((c[1], c[0], nu)); tg.append(c[2])
        np_ += 1; nu += 1
    if not nF: return m
    r = Mesh(np.vstack(P), np.vstack([m.F, nF]), np.vstack([m.T, nT]), np.vstack(U), np.vstack(W), np.r_[m.tag, tg]); r.holes = list(range(len(m.P), np_)); return r
def holes(m): return [m.P[i] for i in getattr(m, 'holes', ())]
@functools.lru_cache(None)
def skinwall(sex):
    V = body(sex); f = H.tris(BG['body'])[0]; return spread(Mesh(V, f, W=WT), 0.008)
@functools.lru_cache(None)
def legwall(sex):
    """all trousers of one sex at the waist and hips, for shirts worn outside"""
    O = [take(sex, 'male_elegantsuit01', (0, 1)), take(sex, *(('male_casualsuit02', (0, 1)) if sex else ('female_casualsuit01', (4, 5))))]; O = [spread(m.sub(m.P[m.F][..., 1].min(1) > joints(sex)['pel'][1] - 0.25), 0.006) for m in O]; P, N = np.vstack([o[1] for o in O]), np.vstack([o[2] for o in O]); return cKDTree(P), P, N
@functools.lru_cache(None)
def waist(sex):
    """height of the upper edge of the trousers: lowest of all"""
    return min(float(np.min(m.P[ring(m)][:, 1])) for m in (take(sex, 'male_elegantsuit01', (0, 1)), take(sex, *(('male_casualsuit02', (0, 1)) if sex else ('female_casualsuit01', (4, 5))))))
def dressed(m, sex, skin=0.0045, legs=0.0065, tuck=False):
    """cloth lies outside of the skin; a shirt worn outside hangs over the trousers, a tucked one goes into them"""
    j = joints(sex); apart(m, skinwall(sex), skin, 1, where=lambda S: (S[:, 1] < j['neck'][1] - 0.02) * 1.0)
    if legs and not tuck: apart(m, legwall(sex), legs, 1, where=lambda S: (np.abs(S[:, 0]) < j['sh'][0] + 0.05) * 1.0)
    if tuck: w = waist(sex); apart(m, legwall(sex), 0.0035, -1, where=lambda S: sm(w + 0.004, w - 0.012, S[:, 1]))
    return m
def sdf(x, y, pts):
    """distance to a polygon, negative inside"""
    d = np.full(x.shape, 9.0, 'f4'); ins = np.zeros(x.shape, bool); n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]; ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t)); c = ((ay <= y) & (by > y)) | ((by <= y) & (ay > y)); ins ^= c & (x < ax + (y - ay) / np.where(by == ay, 1e-9, by - ay) * ex)
    return np.where(ins, -d, d)
@functools.lru_cache(None)
def tints(sex, name, isl=None, shell=None, soft=0.22, sat=0.55):
    """the photographed cloth of a suit as shares of its middle tone, as places in space"""
    m = take(sex, name, isl, shell); M = Mesh(m.P, m.F, m.T, m.U * Z2, m.W, m.tag); b = Bake(M, Z2, grow=0); im = picture(name, 'diffuse'); h, w = im.shape[:2]; g = (np.arange(Z2) + 0.5) / Z2; c = bil(im, *np.meshgrid(g * w, g * h)); k = b.cov.copy(); q = np.median(c[k], 0); r = c / np.maximum(q, 1e-3); l = (r * [0.25, 0.55, 0.20]).sum(-1, keepdims=True); r = np.clip(l + (r - l) * sat, 0.05, 3.4) ** (1 - soft); return cKDTree(b.p[k]), r[k], b.n[k]
class Part:
    def __init__(s, P, F, nor=None): s.P, s.F, s.nor = P, F, nor
def rows_of(m, sel_up, sel_arm, arm_axis):
    """stripes as a weaver makes them: a measure along the cloth that grows by one metre per metre, straight across the body and across the sleeves (the smoothest solution over the whole surface)"""
    import scipy.sparse as sps; from scipy.sparse.linalg import spsolve
    P, F = m.P, m.F; e = P[F]; e0, e1, e2 = e[:, 2] - e[:, 1], e[:, 0] - e[:, 2], e[:, 1] - e[:, 0]; n = np.cross(e2, -e1); a2 = np.linalg.norm(n, axis=1) + 1e-12; n = n / a2[:, None]; G = np.stack([np.cross(n, x) / a2[:, None] for x in (e0, e1, e2)], 1)          # gradients of the three corner weights
    up = np.where(sel_arm[:, None], arm_axis(e.mean(1)), np.array([[0.0, 1.0, 0.0]])); g = up - n * (up * n).sum(1, keepdims=True); l = np.linalg.norm(g, axis=1, keepdims=True); w = (a2 * np.clip(l[:, 0], 0.03, 1) ** 2); g = g / np.maximum(l, 1e-6); R = np.repeat(np.arange(len(F)), 3); C = F.ravel(); K = [sps.csr_matrix((G[..., i].ravel(), (R, C)), (len(F), len(P))) for i in range(3)]; W_ = sps.diags(w); A = sum(k.T @ W_ @ k for k in K); b = sum(k.T @ (w * g[:, i]) for i, k in enumerate(K)); u = np.zeros(len(P)); used = np.unique(F); lam = 1e-9; A = (A + sps.diags(np.full(len(P), lam * w.sum()))).tocsc(); return spsolve(A, b + lam * w.sum() * P[:, 1])
class Wear:
    """one garment: pieces from one or several suits"""
    def __init__(s, name, sex, slot): s.name, s.sex, s.slot, s.L, s.sd = name, sex, slot, [], zlib.crc32(name.encode()) % 900
    def add(s, m, src=None, fab='jersey', **k):
        """k: slot, col (own colour, no tint), fold (how strong its own folds are)"""
        s.L.append(dict(m=m, src=src, fab=fab, **k)); return s
    def lay(s, fill=0.76, soft=0.018):
        """texture places in true size, all pieces on one sheet as large as possible"""
        O = []
        for i, p in enumerate(s.L):
            m = p['m']; isl = m.isle(); U = m.U.copy(); e = m.P[m.F]; A3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); u = m.U[m.T]; A2 = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])); fi = isl[m.T[:, 0]]
            for k in np.unique(fi): q = fi == k; f_ = np.sqrt(A3[q].sum() / max(A2[q].sum(), 1e-12)) * p.get('dens', 1.0); U[isl == k] *= f_
            p['grain'] = U; p['size'] = A3.sum() / 2 * p.get('dens', 1.0) ** 2; O.append(Mesh(m.P, m.F, m.T, U, m.W, m.tag * 0 + i * 100 + m.tag % 100))
        J = join_mesh(O); s.J = J; D = np.sqrt(sum(p['size'] for p in s.L) / (fill * Z2 ** 2)); U0 = J.U.copy(); tags = tuple(np.unique(J.tag))
        for _ in range(26):
            J.U = U0 / D
            try: c = pack(J, Z2, pad=6, cell=8, turn=tags, secs=6); break
            except ValueError: D *= 1.03
        else: raise SystemExit('no layout for ' + s.name)
        s.D = D; s.Ns = softn(J, soft); full = J.N(); b = s.b = Bake(J, Z2, N=s.Ns, grow=10, extra=None); uvc = J.U[J.T.ravel()] / Z2; tri = np.arange(len(J.T) * 3).reshape(-1, 3)
        old = np.vstack([p['m'].U for p in s.L]); gra = np.vstack([p['grain'] for p in s.L]); X = np.hstack([old[J.T.ravel()], gra[J.T.ravel()], full[J.F.ravel()], np.repeat(J.tag, 3)[:, None]]); q, _ = H.raster(uvc, tri, X, (Z2, Z2), 10); s.uv, s.gr, s.n0, tg = q[..., :2], q[..., 2:4], nz(q[..., 4:7]), np.round(q[..., 7]).astype(int); s.pc = np.where(b.cov, tg // 100, -1); s.isl = tg % 100; s.own = np.asarray(H.raster(uvc, tri, np.ones((len(tri) * 3, 1)), (Z2, Z2), 0)[1]) > 0; o = 0
        for p in s.L: p['o'] = o; o += len(p['m'].U)
        s.p = b.p.astype('f4'); print(f'  {s.name}: {len(J.F)} triangles, {D * 1000:.2f} mm a pixel, cover {c:.2f}'); return s
    def on(s, *i): return np.isin(s.pc, i)
    def relief(s, k=1.0, extra=()):
        """folds: of the model itself, of the suit's own map, and those of others laid over it. extra: (weight, folds(...), piece or None)"""
        b = s.b; n = s.n0.copy()
        for i, p in enumerate(s.L):
            if p.get('src') is None or picture(p['src'], 'normal') is None: continue
            m = p['m']; ix = np.arange(p['o'], p['o'] + len(m.U)); new = Mesh(m.P, m.F, m.T, s.J.U[ix], m.W, m.tag); q = s.on(i); r, _, _ = bring_normal(m, new, (Z2, Z2), picture(p['src'], 'normal'), grow=10); n[q] = nz(s.n0 + (r - s.n0) * p.get('fold', 1.0) * k)[q]
        for w, (t, dn, nn), i in extra:
            q = b.cov if i is None else s.on(*np.atleast_1d(i)); x0, to = s.glide(q, t); x, j = t.query(to, k=6, workers=2); v = np.exp(-(x ** 2 - x[:, :1] ** 2) / 0.004 ** 2) * np.clip((nn[j] * b.n[q][:, None]).sum(-1), 0, 1) ** 2 + 1e-9; e = (dn[j] * v[..., None]).sum(1) / v.sum(1)[:, None] * sm(0.045, 0.015, x0[:, None]); im = np.zeros_like(n); im[q] = e; c = gaussian_filter(q.astype('f4'), 1.2)[..., None] + 1e-4; im = np.dstack([gaussian_filter(im[..., z], 1.2) for z in range(3)]) / c; n[q] = nz(n + im * np.broadcast_to(np.asarray(w, 'f4'), (Z2, Z2))[..., None])[q]
        s.n = nz(n); nx, ny = local(s.n, b); z = np.maximum((s.n * b.n).sum(-1), 0.25); s.gx, s.gy = np.where(b.cov, -nx / z, 0), np.where(b.cov, -ny / z, 0); g_ = np.hypot(s.gx, s.gy); g_ = 0.95 * np.tanh(g_ / 0.95) / np.maximum(g_, 1e-6); s.gx, s.gy = s.gx * g_, s.gy * g_; h = s.h = slope_to_height(s.gx * s.D, s.gy * s.D, s.own.astype('f4')); w = s.own.astype('f4'); blur = lambda q: gaussian_filter(h * w, q) / (gaussian_filter(w, q) + 1e-3); s.hill = np.clip((h - blur(14)) / 0.0035, -1.5, 1.5); s.hill1 = np.clip((h - blur(4)) / 0.0010, -1.5, 1.5); s.add = np.zeros((Z2, Z2), 'f4'); return s
    def glide(s, q, t, soft=14):
        """where the texels q read on another suit's cloth (tree t): the nearest places would jump from one side of a crumple to the other, so the way there is evened out within every pattern piece; -> distance, places"""
        p = s.b.p[q]; x, j = t.query(p, workers=2); o = np.zeros((Z2, Z2, 3), 'f4'); o[q] = t.data[j] - p; O = o.copy(); ids = np.where(q, s.pc * 100 + s.isl, -1)
        for k in np.unique(ids[q]):
            m = ids == k; y_, x_ = np.nonzero(m); c = (slice(y_.min(), y_.max() + 1), slice(x_.min(), x_.max() + 1)); w = m[c].astype('f4'); d = gaussian_filter(w, soft) + 1e-4
            for z in range(3): O[c][..., z][m[c]] = (gaussian_filter(o[c][..., z] * w, soft) / d)[m[c]]
        return x, p + O[q]
    def carry(s, T, i=0, w=1.0):
        """lays the colours of another suit's cloth (tints) over piece i"""
        t, r, nn = T; q = s.on(i); x, j = t.query(s.b.p[q], k=5, workers=2); v = (1 / (x + 0.0004) ** 2) * (0.02 + np.clip((nn[j] * s.b.n[q][:, None]).sum(-1), 0, 1) ** 2); e = (r[j] * v[..., None]).sum(1) / v.sum(1)[:, None]; e = 1 + (e - 1) * w * sm(0.06, 0.03, x[:, :1]); s.col[q] = s.col[q] * e; return s
    def edges(s):
        """places of the seams and of the open ends (hems, neck, cuffs)"""
        J = s.J; _, inv = np.unique(np.round(J.P * 2e4).astype(np.int64), axis=0, return_inverse=True); inv = np.asarray(inv).ravel() + (0 if len(s.L) == 1 else 0); P = np.zeros((inv.max() + 1, 3)); P[inv] = J.P; F = inv[J.F]; can = np.asarray(np.unique(np.round(J.U * 1.5).astype(int), axis=0, return_inverse=True)[1]).ravel(); e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); te = can[np.vstack([J.T[:, [0, 1]], J.T[:, [1, 2]], J.T[:, [2, 0]]])]; flip = e[:, 0] > e[:, 1]; u, ix, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); ix = np.asarray(ix).ravel(); t2 = np.where(flip[:, None], te[:, ::-1], te); a = np.full((len(u), 2), -1); np.maximum.at(a, ix, t2); b = np.full((len(u), 2), 1 << 40); np.minimum.at(b, ix, t2)
        s.eP, s.eu = P, u; s.lone = cn == 1; s.cutline = (cn > 1) & (a != b).any(1); s.em = (P[u[:, 0]] + P[u[:, 1]]) / 2; pc = np.full(len(u), -1); pc[ix] = np.tile(J.tag // 100, 3); s.epc = pc; s.dseam = s.dist(s.cutline); return s
    def dist(s, k, piece=None):
        """distance of every texel to the edges k"""
        k = np.asarray(k) if piece is None else np.asarray(k) & np.isin(s.epc, piece); o = np.full((Z2, Z2), 9.0, 'f4')
        if not k.any(): return o
        A, B = s.eP[s.eu[k, 0]], s.eP[s.eu[k, 1]]; n = np.maximum((np.linalg.norm(B - A, axis=1) / 0.0012).astype(int), 1); q = np.concatenate([a_ + (b_ - a_) * np.linspace(0, 1, m + 1)[:, None] for a_, b_, m in zip(A, B, n)]); c = s.b.cov if piece is None else s.on(*np.atleast_1d(piece)); o[c] = cKDTree(q).query(s.b.p[c], workers=2, distance_upper_bound=0.12)[0]; return np.minimum(o, 9.0)
    def line(s, d, at, wide=0.0007, deep=0.0004, dark=0.18, mask=1.0, dash=0.0):
        """a seam or a row of stitches at the distance `at` from an edge"""
        w = max(wide, s.D * 0.55); q = np.exp(-((d - at) / w) ** 2) * mask; q = q * (1 if not dash else 0.55 + 0.45 * np.sin((s.p[..., 0] + s.p[..., 1] + s.p[..., 2] * 0.7) * 2 * np.pi / dash)); s.add -= (deep * min(1.0, wide / w * 1.6) * q).astype('f4'); s.col *= (1 - dark * min(1.0, wide / w * 1.4) * q)[..., None]; return q
    def cloth(s):
        """first coat: just the wearer's colour, soft mottling"""
        p, sd = s.p, s.sd; m = 0.10 * (noise(p, 9, sd, 3) - 0.5) + 0.07 * (noise(p, 60, sd + 1, 3) - 0.5) + 0.05 * (noise(p, 420, sd + 2, 2) - 0.5); hu = 0.05 * (noise(p, 14, sd + 3, 2) - 0.5); s.col = np.ones((Z2, Z2, 3), 'f4') * (1 + m)[..., None] * np.stack([1 + hu, np.ones_like(hu), 1 - hu], -1); s.tint = np.ones((Z2, Z2), 'f4'); s.ro = np.full((Z2, Z2), 0.85, 'f4')
        for i, q in enumerate(s.L):
            k = s.on(i); s.ro[k] = ROUGH[q['fab']]
            if q.get('col') is not None: s.col[k] = s.col[k] * hexl(q['col']); s.tint[k] = 0.0
        return s
    def shade(s, deep=0.24, ridge=0.08, mask=1.0):
        s.col *= (1 + mask * (-deep * np.clip(-s.hill, 0, 1.2) + ridge * np.clip(s.hill, 0, 1.2)))[..., None]; s.col *= (1 + mask * (-0.10 * np.clip(-s.hill1, 0, 1.2) + 0.06 * np.clip(s.hill1, 0, 1.2)))[..., None]; return s
    def ratio(s, i, soft=0.0, sat=1.0, lo=0.05, hi=3.4, mid=50):
        """the photographed cloth of piece i as a share of its own middle tone"""
        im = picture(s.L[i]['src'], 'diffuse'); h, w = im.shape[:2]; c = bil(im, s.uv[..., 0] * w, s.uv[..., 1] * h); k = s.on(i) & s.own; m = np.array([np.percentile(c[k][:, z], mid) for z in range(3)]); r = c / np.maximum(m, 1e-3); g = (r * [0.25, 0.55, 0.20]).sum(-1, keepdims=True); r = np.clip(g + (r - g) * sat, lo, hi) ** (1 - soft); return np.where(s.on(i)[..., None], r, 1.0)
    def heal(s, r, m, R=0.015):
        """takes the photographed buttons out of the cloth"""
        for p in holes(m):
            d = np.linalg.norm(s.p - p.astype('f4'), axis=-1); k = (d < R) & s.on(0); q = (d >= R) & (d < R * 1.7) & s.on(0)
            if k.any() and q.any(): r[k] = np.median(r[q], 0) * (r[k] * 0 + 1)
        return r
    def seams(s, dark=0.16, wide=0.0009, top=0.0):
        """sewn edges: a groove, a little pucker beside it, on demand a row of stitches"""
        s.line(s.dseam, 0.0, wide, 0.0007, dark); s.add += (0.00025 * np.exp(-((s.dseam - 0.0035) / 0.0022) ** 2) * (0.6 + 0.8 * noise(s.p, 160, 21, 1))).astype('f4')
        if top: s.line(s.dseam, top, 0.0005, 0.00035, 0.14, dash=0.0055)
        return s
    def hem(s, d, at=(0.0165, 0.0205), dark=0.10):
        for a in at: s.line(d, a, 0.0006, 0.0004, dark)
        s.add += (0.0003 * sm(max(at) + 0.001, max(at) - 0.002, d)).astype('f4'); return s
    def ribs(s, d, wide, along, n, dark=0.94, deep=0.00032):
        """a knitted band beside an edge. along: an angle or length, n: ribs per unit"""
        k = sm(wide + 0.0015, wide - 0.0005, d); c = np.cos(along * n * 2 * np.pi); s.add += (deep * c * k + 0.0005 * k).astype('f4'); s.col *= (1 - (1 - dark) * k + 0.07 * c * k)[..., None]; s.line(d, wide, 0.0008, 0.0006, 0.22); return s
    def around(s, sex_axis='neck'):
        """angle round the neck, the trunk or the arms"""
        p, j = s.p, joints(s.sex)
        if sex_axis == 'arm':
            q = p.copy(); q[..., 0] = np.abs(q[..., 0]); a = j['el']; d = nz(j['ha'] - j['el']); r = q - a; r = r - (r @ d)[..., None] * d; e1 = nz(np.cross(d, [0, 0, 1.0])); e2 = np.cross(d, e1); return np.arctan2(r @ e1, r @ e2)
        c = j['neck'] if sex_axis == 'neck' else j['pel']; return np.arctan2(p[..., 0] - c[0], p[..., 2] - c[2])
    def patch(s, d, mask, lift=0.0012, stitch=(0.003,), dark=0.10, col=None):
        """something sewn on. d: distance to its outline, negative inside"""
        k = sm(0.0006, -0.0010, d) * mask; s.add += (lift * k).astype('f4'); s.line(np.abs(d), 0.0, 0.0009, 0.0002, 0.30, mask)
        for a in stitch: s.line(-d, a, 0.0005, 0.00035, dark + 0.06, mask, dash=0.0055)
        if col is not None: s.own_col(k, col)
        return k
    def own_col(s, k, col, ro=None):
        """places with a colour of their own"""
        k = np.clip(k, 0, 1); c = hexl(col) if isinstance(col, str) else np.asarray(col); t = s.tint; hard = k > 0.5; base = np.clip(s.col.mean(-1, keepdims=True) if s.col.ndim == 3 else s.col, 0.4, 1.3); s.col = np.where(hard[..., None], c * np.where(t[..., None] > 0.5, base, 1.0), s.col); s.tint = np.where(hard, 0.0, t)
        if ro is not None: s.ro = np.where(hard, ro, s.ro)
        return s
    def soft_col(s, w, col):
        """print on the cloth with soft edges: w = share of the print per texel. Goes on last, over everything"""
        c = hexl(col) if isinstance(col, str) else np.asarray(col); w = (np.clip(w, 0, 1) * s.b.cov).astype('f4')[..., None]; base = np.clip(s.col.mean(-1, keepdims=True), 0.4, 1.3); o, a = getattr(s, 'over', (np.zeros((Z2, Z2, 3), 'f4'), np.zeros((Z2, Z2, 1), 'f4'))); s.over = (o * (1 - w) + c * base * w, a + w - a * w); return s
    def button(s, c, r=0.0056, col='#2b2723', mask=True):
        d = np.linalg.norm(s.p - np.asarray(c, 'f4'), axis=-1); k = (d < r) & s.b.cov & mask; q = s.pc * 100 + s.isl          # only on the outermost of the layers that lie there
        if k.any(): k &= q == q[np.unravel_index(np.argmin(np.where(k, d, 9)), d.shape)]
        k_ = q == q[k][0] if k.any() else k; s.own_col(k, col, 0.42); s.add += (np.where(k, 0.0016 * np.sqrt(np.clip(1 - (d / r) ** 4, 0, 1)), 0)).astype('f4'); s.col *= (1 - 0.35 * np.exp(-((d - r * 1.05) / 0.0010) ** 2) * k_)[..., None]; return s
    def print_(s, text, font, size, at, col, mask, turn=0.0, wear_=0.35):
        """lettering or a picture on the chest: at = (x, y) of its middle in metres, size = height of the letters"""
        px = 6; f = ImageFont.truetype(FONTS + font, 200) if isinstance(text, str) else None
        if f is not None:
            L = text.split('\n'); w = max(f.getbbox(l)[2] for l in L); h = 235 * len(L); im = Image.new('L', (w + 40, h + 60)); d = ImageDraw.Draw(im); [d.text(((w + 40 - f.getbbox(l)[2]) / 2, 10 + 235 * i), l, font=f, fill=255) for i, l in enumerate(L)]; I = np.asarray(im).astype('f4') / 255; mm = size / 150
        else: I = text; mm = size / I.shape[0]
        I = gaussian_filter(I, 0.45 * s.D / mm); x = (s.p[..., 0] - at[0]); y = (at[1] - s.p[..., 1]); u = x / mm + I.shape[1] / 2; v = y / mm + I.shape[0] / 2; ok = (u > 0) & (u < I.shape[1]) & (v > 0) & (v < I.shape[0]) & mask; q = np.where(ok, bil(I[..., None], np.clip(u, 0.5, I.shape[1] - 0.6), np.clip(v, 0.5, I.shape[0] - 0.6))[..., 0], 0); q = q * (1 - wear_ * sm(0.52, 0.72, noise(s.p, 260, 31, 3))); s.ro = np.where(q > 0.5, 0.62, s.ro); return s.soft_col(q, col)
    def finish(s, tris=(4600, 1900, 620, 170), detail=1.0, ao=1.0, deg=17, cave=1.0, **meta):
        """sheets, levels and the file"""
        import hero as HE
        b = s.b; gy, gx = np.gradient(gaussian_filter(s.add, 0.6)); gx = s.gx * detail + gx / s.D; gy = s.gy * detail + gy / s.D; l = np.sqrt(1 + gx ** 2 + gy ** 2); cav = np.clip(1 - 0.36 * cave * np.clip(-s.hill, 0, 1.3) - 0.16 * cave * np.clip(-s.hill1, 0, 1.3), 0.45, 1); col, ti = np.where(s.tint[..., None] > 0.5, s.col * REP, s.col), s.tint; o_, w_ = getattr(s, 'over', (0.0, np.zeros((Z2, Z2, 1), 'f4'))); A = np.dstack([srgb(np.clip(col * (1 - w_) + o_, 0.0012, 1)), ti * (1 - w_[..., 0])]); B = np.dstack([0.5 - 0.5 * gx / l, 0.5 - 0.5 * gy / l, cav, np.clip(s.ro, 0.05, 1)]); from scipy.ndimage import distance_transform_edt as edt; iy, ix = edt(~(s.own | b.cov), return_indices=True)[1]; s.A, s.Bm = np.clip(A[iy, ix], 0, 1), np.clip(B[iy, ix], 0, 1)
        J = s.J; ns = s.Ns; pcs = J.tag // 100; key = np.round(J.P * 2e4).astype(np.int64); vp = np.zeros(len(J.P), int); vp[J.F.ravel()] = np.repeat(pcs, 3); _, first, inv = np.unique(np.column_stack([key, vp]), axis=0, return_index=True, return_inverse=True); inv = np.asarray(inv).ravel(); F = inv[J.F]; g = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); J = Mesh(J.P[first], F[g], J.T[g], J.U / Z2, J.W[first], J.tag[g]); J, (N,) = J.round(deg=deg, least=0.006, more=(ns[first],)); N = nz(N); w = 1 + 1.6 * border(J.F, len(J.P)); full = len(J.F); goals = [min(t, full) for t in tris]; kf = np.array([0.05 * FAB[p['fab']] for p in s.L]); sl = np.array([p.get('slot', s.slot) for p in s.L]); fr = min(s.D * Z2 / 4.0, 0.95); L = []; Js = J
        tree, at, an = spread(Mesh(J.P, J.F, J.T, J.U, J.W, J.tag), 0.006); K = J
        for g, m in zip(('close', 'play', 'mid', 'far'), (lambda q: q + [q[2].coarse(goals[3], w=w)])(J.lods(goals[:3], w))):
            pc = m.tag // 100; S = []
            for i in np.unique(pc):
                q = m.F[pc == i]; tq = m.T[pc == i]; k, ix = np.unique(np.column_stack([q.ravel(), tq.ravel()]), axis=0, return_inverse=True); v = k[:, 0]; Nq = fitted(Part(K.P, q), Part(K.P, K.F[K.tag // 100 == i], N)).nor; S.append(rows(K.P[v], Nq[v], J.U[k[:, 1]], sl[i] + fr, CLOTH + kf[i], J.W[v], np.asarray(ix).reshape(-1, 3)))
            if g != 'far': S += s.lining(K, N, m, sl + fr, kf, 0.042 if g != 'mid' else 0.030, tree, at, an)
            L.append(join(S))
        V = body(s.sex); f = H.tris(BG['body'])[0]; j = joints(s.sex); away = (np.abs(V[f][..., 0]).min(1) > j['sh'][0] + 0.02) | (V[f][..., 1].max(1) < j['pel'][1]) | (V[f][..., 1].min(1) > j['neck'][1]); HE.veil(L, [(J.P, J.F), (V, f[away])], reach=0.22, rays=64, power=1.25 * ao); s.lods = [dict(body=L[1]), dict(body=L[2]), dict(body=L[3]), dict(body=L[0])]; write_part(s.name, s.lods, s.A, s.Bm, {**dict(kind='bottom' if s.slot == BOT else 'top', sex=s.sex), **meta}); print('  ' + s.name, 'done', [len(l['body']['I']) for l in s.lods], meta); return s
    def lining(s, J, N, m, sl, kf, deep, tree, at, an):
        """what one sees looking into a sleeve, a leg or under the hem: a band of cloth that lies inside along every open end"""
        out = []; nb = defaultdict(set); ch = {}
        for t, tt, g in zip(m.F, m.T, m.tag):
            for a, b in ((0, 1), (1, 2), (2, 0)): nb[t[a]].add(t[b]); nb[t[b]].add(t[a]); ch[(t[a], t[b])] = (tt[a], tt[b], g // 100)
        allp = np.vstack([J.P[l] for l in loops(m.F) if len(l) >= 5] or [np.zeros((1, 3))])
        for l in loops(m.F):
            if len(l) < 5: continue
            on = set(l); P0 = J.P[l]; N0 = N[l]; n = len(l)
            if np.linalg.norm(np.ptp(P0, axis=0)) < 0.05 or s.L[ch.get((l[0], l[1]), (0, 0, 0))[2]].get('nolining'): continue
            tan = nz(np.roll(P0, -1, 0) - np.roll(P0, 1, 0) + 1e-9); ind = nz(np.cross(N0, tan)); d = np.array([np.mean([J.P[q] - J.P[v] for q in nb[v] if q not in on] or [np.zeros(3)], 0) for v in l]); ind = ind * np.sign((ind * d).sum() or 1.0); ax = nz(ind.mean(0)); ind = nz(ind * 0.6 + ax * (0.4 if np.linalg.norm(ind.mean(0)) > 0.5 else 0.0)); df = allp[None] - P0[:, None]; dl = np.linalg.norm(df, axis=-1); ahead = (df * ind[:, None]).sum(-1) > 0.75 * dl; wd = np.where(ahead & (dl > 0.008), dl, 9.0).min(1); dp = np.minimum(deep, 0.42 * wd)[:, None]; dk = 0.60 - 0.46 * dp[:, 0] / deep; P1 = P0 + ind * dp; i1 = tree.query(P1)[1]; P1 = at[i1] - an[i1] * 0.0045; Pm = P0 + ind * dp * 0.4; i2 = tree.query(Pm)[1]; Pm = at[i2] - an[i2] * 0.0030; P, U, W, C, G, K = [], [], [], [], [], []
            for i in range(n):
                j = (i + 1) % n; c = ch.get((l[i], l[j]))
                if c is None: continue
                o = len(P); q0, q1 = J.U[c[0]], J.U[c[1]]; P += [P0[i], P0[j], Pm[j], Pm[i], P1[j], P1[i]]; U += [q0, q1] * 1 + [q1, q0] * 2; W += [J.W[l[i]], J.W[l[j]], J.W[l[j]], J.W[l[i]], J.W[l[j]], J.W[l[i]]]; C += [(0.86, 0.86, 0.86, 0.60)] * 2 + [(0.80, 0.80, 0.80, 0.34)] * 2 + [(0.74, 0.74, 0.74, dk[j]), (0.74, 0.74, 0.74, dk[i])]; G += [(o, o + 2, o + 1), (o, o + 3, o + 2), (o + 3, o + 4, o + 2), (o + 3, o + 5, o + 4)]; K += [c[2]] * 6
            if not G: continue
            P = np.array(P); G = np.array(G); K = np.array(K); fn = np.cross(P[G[:, 1]] - P[G[:, 0]], P[G[:, 2]] - P[G[:, 0]]); M = np.zeros_like(P); [np.add.at(M, G[:, z], fn) for z in range(3)]; r = rows(P, nz(M + 1e-12), np.array(U), 0, CLOTH, np.array(W), G, np.array(C, float)); r['V'] = np.column_stack([sl[K], kf[K]]); r['lin'] = 1; out.append(r)
        return out
def write_part(name, lods, A, B, meta): import heads; return heads.write_part(name, lods, A, B, meta)
