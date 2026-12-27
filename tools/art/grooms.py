"""Haircuts. Every one says how the hair lies on the head (herohead lifts the scalp to the outside of the hair and paints it hair by hair along this flow)
and lays locks of the strand sheet over it: a few that break the outline for short hair, tails, curtains and curls for the rest.
Places are given relative to the middle between the eyes, in metres of an average man's head: x to the wearer's left, y up, z to the front."""
from herolib import *
import herohead as HH, strands as ST
from strands import Ribbons, Coat, AS, tiles
v3 = lambda a, b, c: np.stack(np.broadcast_arrays(a, b, c), -1).astype(float)
def tang(d, n): d = d - n * (d * n).sum(-1, keepdims=True); return d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)
def turned(d, n, a): b = np.cross(n, d); return d * np.cos(a)[..., None] + b * np.sin(a)[..., None]
EAR = [('z', -0.0350, 0.0070), ('z', -0.0425, -0.0070), ('z', -0.0450, -0.0230), ('z', -0.0540, -0.0270), ('z', -0.0635, -0.0235), ('z', -0.0650, -0.0050), ('z', -0.0660, 0.0120), ('z', -0.0790, 0.0195), ('z', -0.0940, 0.0150), ('z', -0.1020, 0.0010), ('z', -0.1060, -0.0250), ('z', -0.1110, -0.0480), ('z', -0.1220, -0.0670), ('z', -0.1430, -0.0790), ('z', -0.1580, -0.0820), ('z', -0.1685, -0.0810)]
MAN = [('x', 0.0, 0.0530), ('x', 0.013, 0.0540), ('x', 0.028, 0.0575), ('x', 0.041, 0.0625), ('x', 0.052, 0.0635), ('z', -0.0170, 0.0560), ('z', -0.0245, 0.0420), ('z', -0.0230, 0.0270), ('z', -0.0230, 0.0165)] + EAR
RECEDE = [('x', 0.0, 0.0600), ('x', 0.012, 0.0615), ('x', 0.026, 0.0690), ('x', 0.038, 0.0775), ('x', 0.047, 0.0800), ('z', -0.0330, 0.0660), ('z', -0.0330, 0.0480), ('z', -0.0290, 0.0310), ('z', -0.0270, 0.0180)] + EAR
WOMAN = [('x', 0.0, 0.0560), ('x', 0.014, 0.0565), ('x', 0.029, 0.0560), ('x', 0.043, 0.0530), ('z', -0.0010, 0.0470), ('z', -0.0110, 0.0370), ('z', -0.0200, 0.0260), ('z', -0.0300, 0.0140), ('z', -0.0400, 0.0010), ('z', -0.0470, -0.0100), ('z', -0.0560, -0.0165), ('z', -0.0640, -0.0130), ('z', -0.0655, -0.0010)] + EAR[6:]
class Cut:
    line = MAN; tie = None; covers = False                                        # covers: hair over the ears
    P = dict(base=(0.93, 0.05), n=1.0, len=(0.0030, 0.0075), more=1.1, wild=(0.13, 0.16, 0.20), lock=(0.30, 0.45), wide=0.0065, wideb=0.0050, burn=0.0060, ring=0.0, turns=(0.8, 1.4), fine=1.0)
    def __init__(s, V, k):
        s.V, s.k = V, k; el = H.joint(V, 'joint-l-eye'); s.o = el * [0, 1, 1]; s.g = float((V[H.idx('body'), 1].max() - el[1]) / 0.111); s.r = np.random.default_rng(zlib.crc32(k['name'].encode())); k['line'] = [(a, b * s.g, c * s.g) for a, b, c in s.line]; k['skull'] = tuple(q * s.g for q in (0.0745, 0.096, -0.0725)); k['under'] = 1.0; k['scalp'] = 0.9
    def rel(s, p): return (np.asarray(p, float) - s.o) / s.g
    def back(s, z): return sm(-0.100, -0.150, z)
    def zones(s, p):
        q = s.rel(p); ax = np.abs(q[..., 0]); top = np.maximum(sm(0.050, 0.090, q[..., 1]), sm(-0.045, -0.010, q[..., 2]) * sm(0.068, 0.052, ax) * sm(0.030, 0.050, q[..., 1])); return top, s.back(q[..., 2]), q
    def flow(s, p, n): return tang(s.way(s.rel(p), n), n)
    def cover(s, p): return 1.0
    def thick(s, q, h): return np.full(q.shape[:-1], 0.006)
    edge = 0.017; steep = 1.9; lumps = (0.42, 95, 0.35); grooves = 0.0
    def volume(s, p, n, h):
        q = s.rel(p); a = np.clip(h / (s.edge * s.g), 0, 1); P_ = np.asarray(p, float); f = s.flow(p, n); sd = np.cross(f, n); amp, fr, al = s.lumps; u = P_ * al + sd * (P_ * sd).sum(-1, keepdims=True) * (1 - al); l = noise(u.astype('f4'), fr, 71, 2) - 0.5
        if s.grooves: u = P_ * 0.12 + sd * (P_ * sd).sum(-1, keepdims=True) * 0.88; l = l * amp + s.grooves * (noise(u.astype('f4'), 210, 72, 2) - 0.5)
        else: l = l * amp
        return s.thick(q, h) * s.g * (1 - (1 - a) ** s.steep) * (1 + l)
    # ---- locks
    def ribbons(s, c): pass
class Comb:
    """lays locks over the body of hair of one head. q: 0 play, 1 middle, 2 far, 3 portrait"""
    def __init__(s, cut, M, Q, NQ, h, B, q, seed=5):
        s.cut, s.q, s.g = cut, q, cut.g; s.S = S = Coat(cut.V, cut.k, M, Q, NQ, h); s.R = R = Ribbons(S); S.c = cut.o + np.array([0, 0.02, -0.075]) * cut.g; s.r = np.random.default_rng(seed); s.many, s.wk, s.sg = (1.0, 0.30, 0.0, 2.3)[q], (1.0, 1.6, 2.4, 0.80)[q], (2, 1, 1, 4)[q]; s.few = (1.0, 0.36, 0.0, 1.75)[q]; t_ = getattr(cut, 'thin', 1.0); s.many, s.few, s.wk = s.many * t_, s.few * t_, s.wk * t_ ** -0.45; s.cs = (5, 3, 2, 8)[q]; s.rel = cut.rel(S.B); s.low, s.loose = [], []
        # what long hair falls over: the hair itself, bare skin, shoulders under clothes
        nk = H.joint(cut.V, 'joint-neck')[1]; e = cKDTree(HH.ears(cut.V)); m = (B.P[:, 1] < nk + 0.01) & (B.P[:, 1] > nk - 0.45) & (np.abs(B.P[:, 0]) < 0.27); f = np.zeros(len(M.P), bool); f[M.F[M.tag == 1].ravel()] = True; f &= (h < 0.0) & (e.query(M.P)[0] > (0.010 if cut.covers else 0.0))
        sP, sN = B.P[m] + B.N[m] * 0.014, B.N[m]
        if getattr(cut, 'rests', None):          # over this very garment (a hood, a collar)
            import skins; from sewing import spread; _, gP, gN = spread(skins.garment(cut.rests), 0.007); k_ = (gP[:, 1] > nk - 0.45) & (np.abs(gP[:, 0]) < 0.27); sP, sN = np.vstack([sP, gP[k_] + gN[k_] * 0.005]), np.vstack([sN, gN[k_]])
        s.cP, s.cN, s.ch = np.vstack([S.P, M.P[f], sP]), np.vstack([S.N, M.N()[f], sN]), np.r_[S.h, np.full(f.sum(), -1.0), np.full(len(sP), -2.0)]; s.cB = np.vstack([S.B, M.P[f], sP]); s.tree = cKDTree(s.cP); s.nk = nk; s.ear = e
    def n(s, k): return int(round(k * s.many))
    def u(s, a, b, n): return s.r.uniform(a, b, n)
    def tint(s, n, w=0.12): r = s.r; return np.clip(r.normal(1.0, w, n), 0.62, 1.42)[:, None] * np.column_stack([1 + 0.05 * r.standard_normal(n), np.ones(n), 1 - 0.05 * r.standard_normal(n)])
    def put(s, G, nn, wide, kind, twist, round_, tn, ao, low=None, loose=None, **k):
        ok = np.ones(len(G), bool)
        if not s.cut.covers and kind not in ('long', 'curtain'):          # nothing grows through the ears
            lim = 0.0085 if kind == 'longthin' else 0.0032; ok = s.ear.query(G.reshape(-1, 3), distance_upper_bound=lim, workers=4)[0].reshape(G.shape[:2]).min(1) > lim; f = lambda v: v if v is None or np.ndim(v) == 0 or len(v) != len(ok) else np.asarray(v)[ok]
            if not ok.all(): G, nn, wide, tn, low, loose = G[ok], np.broadcast_to(nn, G.shape)[ok], f(wide), f(tn), f(low), f(loose)
            if not len(G): return ok
        n, m = G.shape[:2]; s.R.add(G, nn, np.broadcast_to(np.asarray(wide, float), (n,)) * s.wk, kind, s.r, twist, round_, np.broadcast_to(tn, (n, 3)), ao=ao, **k); z = np.zeros((n, m)); s.low.append(np.repeat((z if low is None else low).ravel(), 2)); s.loose.append(np.repeat((z if loose is None else loose).ravel(), 2)); return ok
    def lay(s, i, L, segs, h0, rise, wide, kind, twist, round_, tn, ao, wild=0.10, lock=0.35, ease=0.85, up=0.0):
        """locks that stay on the head and follow its flow"""
        if not len(i): return
        S, r = s.S, s.r; n = len(i); segs = max(1, segs); p = S.P[i].copy(); f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)) * s.g; L, h0, rise = f(L), f(h0), f(rise); jt = r.normal(0, wild, (n, 3)) + s.warp(S.B[i], 85, 90) * lock; G = [p + S.N[i] * h0[:, None]]; nn = [S.N[i]]
        for j in range(segs):
            t = (j + 1) / segs; m, pl, n_ = S.near(p); d = tang(HH.flow(s.cut.V, S.B[m], n_) + jt * (0.4 + 0.6 * t), n_); p = p + d * (L / segs)[:, None]; m, p, n_ = S.near(p); G.append(p + n_ * (h0 + (rise - h0) * t ** ease)[:, None]); nn.append(n_)
        s.put(np.stack(G, 1), np.stack(nn, 1), wide, kind, twist, round_, tn, ao)
    def warp(s, P_, f, sd): return np.stack([noise(P_.astype('f4'), f, sd + i, 2) for i in range(3)], 1) * 2 - 1
    def curl(s, i, R, turns, h0, lift, wide, tn, ao, segs, wild=0.6, tilt=0.35, kind='curl'):
        """curls that lie on the head: every lock runs round in an arc, its end lifts off"""
        n = len(i)
        if not n: return
        S, r = s.S, s.r; f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)); R, h0, lift = f(R) * s.g, f(h0) * s.g, f(lift) * s.g; turns = f(turns); a0 = 5.0 * noise(S.B[i].astype('f4'), 40, 61, 1) + r.normal(0, wild, n); si = np.where(r.random(n) < 0.5, 1.0, -1.0); m_ = max(segs, 6 if segs > 2 else 4); L = 6.2832 * R * turns; p, N = S.P[i].copy(), S.N[i]; G, nn = [p + N * h0[:, None]], [N]
        for j in range(m_):
            t = (j + 0.5) / m_; m, _, n_ = S.near(p); fl = tang(HH.flow(s.cut.V, S.B[m], n_), n_); a = a0 + si * 6.2832 * turns * t; d = turned(fl, n_, a); p = p + d * (L / m_)[:, None]; m, p, n_ = S.near(p); t1 = (j + 1) / m_; G.append(p + n_ * (h0 + lift * np.sin(np.pi * 0.62 * t1) ** 1.2)[:, None]); out = nz(np.cross(n_, d) * -si[:, None]); nn.append(nz(n_ + out * tilt))
        G, nn = np.stack(G, 1), np.stack(nn, 1); k = np.linspace(0, m_, segs + 1).round().astype(int); s.put(G[:, k], nn[:, k], wide, kind, 0.12, 0.45, tn, ao)
    def stand(s, i, L, segs, sink, lean, wide, kind, tn, ao, fall=0.25, twist=1.2):
        """tufts and curls that stand off the head"""
        if not len(i): return
        S, r = s.S, s.r; n = len(i); L = np.broadcast_to(np.asarray(L, float), (n,)) * s.g; N = S.N[i]; a = tang(r.standard_normal((n, 3)), N) * lean; d0 = nz(N + a); G = [S.P[i] - N * sink * s.g]; d = d0
        for j in range(segs): d = nz(d + v3(0, -fall, 0) * (j + 0.5) / segs); G.append(G[-1] + d * (L / segs)[:, None])
        G = np.stack(G, 1); nn = nz(np.repeat((N * 0.4 + a + nz(r.standard_normal((n, 3))) * 0.6)[:, None], G.shape[1], 1)); k = len(s.R.N); m = len(s.R.N); ok = s.put(G, nn, wide, kind, twist, 0.35, tn, ao)
        if len(s.R.N) > m: s.R.N[k] = nz(s.R.N[k] * 0.25 + np.repeat(N[ok], 2 * G.shape[1], 0))          # lit like the body they grow from
    def fall(s, i, L, segs, gap, wide, kind, tn, ao, stiff=0.72, wave=(0.0, 0.055), clump=0.45, wild=0.10, twist=0.22, round_=0.5, start=None, drift=None, tip=0.7):
        """long hair: follows the flow on the head, then its weight; slides over ears, neck and shoulders"""
        n = len(i)
        if not n: return
        S, r = s.S, s.r; m = segs * (4 if segs < 6 else 3); L = np.broadcast_to(np.asarray(L, float), (n,)); gap = np.broadcast_to(np.asarray(gap, float), (n,)); p = S.P[i].copy() if start is None else start.copy(); d = HH.flow(s.cut.V, S.B[i], S.N[i]) if start is None else np.tile([0, -1.0, 0], (n, 1)); jt = r.normal(0, wild, (n, 3)); X, N = [p], [S.N[i] if start is None else nz(p - S.c)]
        for j in range(m):
            t = (j + 1) / m; k = s.tree.query(p, workers=4)[1]; P0, N0, h_ = s.cP[k], s.cN[k], s.ch[k]; sd = ((p - P0) * N0).sum(1); on = (sm(-0.002, 0.012, h_) * sm(0.030, 0.012, sd))[:, None]; fl = HH.flow(s.cut.V, s.cB[k], N0); g = v3(0 * sd, -1.0, 0 * sd) + (0 if drift is None else drift(s.cut.rel(p))); d = nz(d * stiff + (1 - stiff) * (fl * on + nz(g + jt) * (1 - on))); p = p + d * (L / m)[:, None]
            k = s.tree.query(p, workers=4)[1]; q_ = ((p - s.cP[k]) * s.cN[k]).sum(1); p = p - s.cN[k] * (np.clip(q_ - gap * 1.15, 0, 0.02) * 0.65 * (s.ch[k] > 0) * sm(0.35, 0.75, s.cN[k][:, 1]))[:, None]
            for _ in range(2): k = s.tree.query(p, workers=4)[1]; P0, N0 = s.cP[k], s.cN[k]; sd = ((p - P0) * N0).sum(1); w = gap * min(1.0, 0.25 + 3 * t); p = p + N0 * np.clip(w - sd, 0, 0.02)[:, None]
            X.append(p); ax = p - (s.cut.o + np.array([0, 0, -0.085]) * s.g); ax[:, 1] *= 0.15; N.append(nz(N0 * np.clip(1.4 - sd / 0.02, 0, 1)[:, None] + nz(ax) * 0.5))
        X, N = np.stack(X, 1), np.stack(N, 1); st = m // segs; G, nn = X[:, ::st], N[:, ::st]; t = np.linspace(0, 1, segs + 1)
        if clump and n > 24:          # neighbours gather towards their tips
            c = r.choice(n, max(n // 7, 3), replace=False); e, j = cKDTree(G[c, 0]).query(G[:, 0]); near = (e < 0.040)[:, None, None]; G = G + near * (G[c][j] - G) * (clump * t[None, :, None] ** 1.6)
        if wave[0]: T = nz(np.gradient(G, axis=1)); b = nz(np.cross(T, nn)); ph = 6.283 * (noise((G[:, 0] * 1.0).astype('f4'), 22, 33, 1) * 1.6 + t[None].T.T * 0)[:, None] if False else 6.283 * noise(G[:, 0].astype('f4'), 26, 33, 1)[:, None] * 1.5; a = ph + 6.283 * t[None] * L[:, None] / wave[1]; A_ = wave[0] * sm(0.12, 0.45, t)[None]; G = G + b * (A_ * np.sin(a))[..., None] + nn * (A_ * 0.6 * np.cos(a))[..., None]
        low = 0.62 * sm(s.nk + 0.050, s.nk - 0.060, G[..., 1]); loose = np.clip((t[None] * L[:, None] - 0.05) / 0.22, 0, 1) * np.clip((s.nk + 0.10 - G[..., 1]) / 0.12, 0, 1); s.put(G, nn, wide, kind, twist, round_, tn, ao, low, loose, tip=tip)
    def hull(s, q, L, segs, gap, tn, ao, drift, stiff=0.72, soft=2, hem=0.045, wave=None, line=None):
        """the closed surface of long hair: neighbouring paths from the parting down to the ends, sewn together; the last bit breaks up into tips.
        Whatever the single locks leave open shows hair, never skin. -> (paths, normals, lengths) for the locks that lie on it"""
        S = s.S; m0, p, n0 = S.near(np.asarray(q, float) * s.g + s.cut.o); n = len(p); m = 40; L = np.broadcast_to(np.asarray(L, float), (n,)); L = L * 1.30 + 0.02 if line else L; d = HH.flow(s.cut.V, S.B[m0], n0); p = p + n0 * gap * 0.4; X = [p]
        for j in range(m):
            t = (j + 1) / m; k = s.tree.query(p, workers=4)[1]; P0, N0, h_ = s.cP[k], s.cN[k], s.ch[k]; sd = ((p - P0) * N0).sum(1); on = (sm(-0.002, 0.012, h_) * sm(0.030, 0.012, sd))[:, None]; fl = HH.flow(s.cut.V, s.cB[k], N0); g = v3(0 * sd, -1.0, 0 * sd) + drift(s.cut.rel(p)); st_ = stiff ** (27 / m); d = nz(d * st_ + (1 - st_) * (fl * on + nz(g) * (1 - on)))
            d[1:-1] = nz(d[:-2] * 0.25 + d[1:-1] * 0.5 + d[2:] * 0.25); p = p + d * (L / m)[:, None]; k = s.tree.query(p, workers=4)[1]; q_ = ((p - s.cP[k]) * s.cN[k]).sum(1); p = p - s.cN[k] * (np.clip(q_ - gap * 1.15, 0, 0.02) * 0.45 * (s.ch[k] > 0) * sm(0.35, 0.75, s.cN[k][:, 1]))[:, None]; p[1:-1] = p[:-2] * 0.12 + p[1:-1] * 0.76 + p[2:] * 0.12
            for _ in range(2): k = s.tree.query(p, workers=4)[1]; P0, N0 = s.cP[k], s.cN[k]; sd = ((p - P0) * N0).sum(1); p = p + N0 * np.clip(gap * min(1.0, 0.4 + 3 * t) - sd, 0, 0.02)[:, None]
            X.append(p)
        X = np.stack(X, 1)
        for _ in range(soft): Y_ = X.copy(); Y_[1:-1, 1:] = X[:-2, 1:] * 0.22 + X[1:-1, 1:] * 0.56 + X[2:, 1:] * 0.22; X = Y_
        X[:, 1:-1] = X[:, :-2] * 0.25 + X[:, 1:-1] * 0.5 + X[:, 2:] * 0.25
        if line:          # cut off along one line round the head, as scissors do it
            q_ = s.cut.rel(X); f = q_[..., 1] - line(q_); L = np.zeros(n)
            for i in range(n):
                l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[i], axis=0), axis=1))]; j = np.flatnonzero((f[i] < 0) & (np.arange(m + 1) > m * 0.25)); j = j[0] if len(j) else m; e = l[j - 1] + (l[j] - l[j - 1]) * np.clip(f[i, j - 1] / max(f[i, j - 1] - f[i, j], 1e-6), 0, 1) if j < m or f[i, m] < 0 else l[m]; e = min(e, l[m]); w = np.linspace(0, e, m + 1); L[i] = e; X[i] = np.stack([np.interp(w, l, X[i, :, a]) for a in range(3)], 1)
        ax = X - (s.cut.o + np.array([0, 0, -0.085]) * s.g); ax[..., 1] *= 0.15
        def normals(X): N = nz(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))); return N * np.where((N * ax).sum(-1).mean() < 0, -1.0, 1.0)
        N = normals(X); t = np.linspace(0, 1, m + 1)
        if wave: ph = 6.283 * noise(X[:, 0].astype('f4'), 14, 35, 1)[:, None] * 1.3; a_ = ph + 6.283 * t[None] * L[:, None] / wave[1]; A_ = wave[0] * sm(0.18, 0.55, t)[None]; X = X + N * (A_ * np.sin(a_))[..., None] + nz(np.gradient(X, axis=0)) * (A_ * 0.7 * np.cos(a_))[..., None]; N = normals(X)
        s.keep(X, gap * 0.7); N = normals(X)
        for _ in range(3): N[1:-1] = nz(N[:-2] + 2 * N[1:-1] + N[2:]); N[:, 1:-1] = nz(N[:, :-2] + 2 * N[:, 1:-1] + N[:, 2:])
        # rows of the drawn surface: even steps, then the hem
        r = segs + 1; hm = np.clip(hem / L, 0.12, 0.34); w = np.concatenate([np.linspace(0, 1, segs)[None] * (1 - hm)[:, None], np.ones((n, 1))], 1) * m; i0 = np.minimum(w.astype(int), m - 1); f = (w - i0)[..., None]; row = np.arange(n)[:, None]; PR, NR = X[row, i0] * (1 - f) + X[row, i0 + 1] * f, nz(N[row, i0] * (1 - f) + N[row, i0 + 1] * f); R = s.R; tr = w / m
        for kind, lo, hi in (('coat', 0, segs), ('hem', segs - 1, r)):
            P_, N_, k = PR[:, lo:hi].reshape(-1, 3), NR[:, lo:hi].reshape(-1, 3), hi - lo; i = np.arange(n * k).reshape(n, k); a, b, c, d_ = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, d_])])
            if (np.cross(P_[F[:, 1]] - P_[F[:, 0]], P_[F[:, 2]] - P_[F[:, 0]]) * N_[F[:, 0]]).sum() < 0: F = F[:, ::-1]
            x, y, tw, th = tiles()[kind][0]; v = np.linspace(0, 1, k); U = np.stack(np.broadcast_arrays(np.where(np.arange(n)[:, None] % 2 == 0, x + 26.0, x + tw - 26.0), y + 14 + (th - (28 if kind == 'coat' else 15)) * v[None]), -1) / AS; al = ao[0] + (ao[1] - ao[0]) * tr[:, lo:hi]; c_ = np.broadcast_to(np.asarray(tn, float), (n, k, 3)); R.P.append(P_); R.N.append(N_); R.U.append(U.reshape(-1, 2)); R.C.append(np.concatenate([c_, al[..., None]], -1).reshape(-1, 4)); R.F.append(F + R.n); R.n += len(P_)
            s.low.append((0.62 * sm(s.nk + 0.050, s.nk - 0.060, P_[:, 1]))); s.loose.append(np.clip((tr[:, lo:hi].ravel() * np.repeat(L, k) - 0.05) / 0.22, 0, 1) * np.clip((s.nk + 0.10 - P_[:, 1]) / 0.12, 0, 1))
        return X, N, L
    def keep(s, X, gap):
        """in place: nothing lies closer to head, neck and shoulders than gap"""
        p = X.reshape(-1, 3); k = s.tree.query(p, workers=4)[1]; p += s.cN[k] * np.clip(gap - ((p - s.cP[k]) * s.cN[k]).sum(1), 0, 0.012)[:, None]
    def sheaf(s, H_, n, segs, wide, kind, tn, ao, lift=(0.0012, 0.0034), start=(0.0, 0.30), end=(0.93, 1.06), sway=0.30, twist=0.10, round_=0.5, tip=0.72, more=None):
        """locks that lie on the closed surface of long hair and go their way with it: they never stand off as single strings"""
        if n < 1: return
        X, N, L = H_; r = s.r; nc, m = X.shape[0], X.shape[1] - 1; c0 = 0.15 + (r.permutation(n) + r.random(n)) / n * (nc - 1.30)
        if more is not None: w = more(X[np.round(c0).astype(int), 0]); c0 = c0[r.random(n) < w]; n = len(c0)
        if not n: return
        tt = np.linspace(0, 1, segs + 1)[None]; t0, t1 = r.uniform(*start, n)[:, None], r.uniform(*end, n)[:, None]; c = np.clip(c0[:, None] + r.normal(0, sway, n)[:, None] * np.sin(tt * r.uniform(1.6, 3.2, n)[:, None]), 0, nc - 1.001); t = t0 + (t1 - t0) * tt; ci, w = c.astype(int), np.minimum(t, 1.0) * m; wi = np.minimum(w.astype(int), m - 1); a, b = (c - ci)[..., None], (w - wi)[..., None]
        at = lambda A: (A[ci, wi] * (1 - b) + A[ci, wi + 1] * b) * (1 - a) + (A[ci + 1, wi] * (1 - b) + A[ci + 1, wi + 1] * b) * a
        G, nn = at(X), nz(at(N)); over_ = np.maximum(t - 1, 0) * L[ci]; G = G + nz(X[ci, m] - X[ci, m - 3]) * over_[..., None]; li = r.uniform(*lift, n)[:, None]; G = G + nn * (-0.0012 + (li + 0.0012) * sm(0, 0.22, tt))[..., None]
        low = 0.62 * sm(s.nk + 0.050, s.nk - 0.060, G[..., 1]); loose = np.clip((t * L[ci] - 0.05) / 0.22, 0, 1) * np.clip((s.nk + 0.10 - G[..., 1]) / 0.12, 0, 1); s.put(G, nn, wide if np.ndim(wide) == 0 else r.uniform(*wide, n), kind, twist, round_, s.tint(n, tn[1]) * tn[0], ao, low, loose, tip=tip)
    def tube(s, X, rad, tn=(0.8, 0.8, 0.8), sides=10, ao=(0.5, 0.8), loose=0.0, kind='coat', turns=0.0):
        """a closed body of hair along a curve"""
        X, rad = np.asarray(X, float), np.asarray(rad, float); m = len(X); T = nz(np.gradient(X, axis=0)); a = nz(np.cross(T, [1.0, 0.02, 0.0])); b = np.cross(T, a); w = np.linspace(0, 2 * np.pi, sides + 1); P = np.stack([X + (a * np.cos(q) + b * np.sin(q)) * rad[:, None] for q in w], 1); N = np.stack([a * np.cos(q) + b * np.sin(q) for q in w], 1); x, y, tw, th = tiles()[kind][0]; t = np.linspace(0, 1, m); U = np.stack(np.broadcast_arrays(x + 22 + (tw - 44) * np.abs(((w[None] / np.pi + turns * t[:, None]) % 2) - 1), y + 14 + (th - 28) * t[:, None]), -1) / AS; R = s.R; i = np.arange(m * (sides + 1)).reshape(m, sides + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); P_, N_ = P.reshape(-1, 3), N.reshape(-1, 3); fn = np.cross(P_[F[:, 1]] - P_[F[:, 0]], P_[F[:, 2]] - P_[F[:, 0]]); F = F if (fn * N_[F[:, 0]]).sum() > 0 else F[:, ::-1]; al = np.broadcast_to((ao[0] + (ao[1] - ao[0]) * t)[:, None], (m, sides + 1)); c = np.broadcast_to(np.asarray(tn, float), (m, sides + 1, 3)); R.P.append(P_); R.N.append(N_); R.U.append(U.reshape(-1, 2)); R.C.append(np.concatenate([c, al[..., None]], -1).reshape(-1, 4)); R.F.append(F + R.n); R.n += len(P_); s.low.append(np.zeros(len(P_))); s.loose.append(np.broadcast_to((np.broadcast_to(loose, (m,)))[:, None], (m, sides + 1)).ravel())
    def done(s, head=None):
        if not s.R.P: return None
        s.R.done(); s.R.S = s.S; s.R.low, s.R.loose = np.concatenate(s.low), np.concatenate(s.loose)
        if head is not None: a = ST.occlusion(s.R, head, 32, 0.045 * s.g); e, i = cKDTree(s.R.P).query(s.R.P, k=min(6, len(s.R.P))); a = a[i].mean(1); a = np.minimum(a / max(np.percentile(a, 70), 0.25), 1.0); s.R.C = s.R.C.copy(); s.R.C[:, 3] *= np.clip(0.30 + 0.85 * a, 0.25, 1.0)
        return s.R
# ------------------------------------------------------------------------------------------------ short hair
class Short(Cut):
    """clipped sides, a short top"""
    top, side, bk, fr = 0.0075, 0.0030, 0.0036, 0.0020; lift = 1.0; P = dict(Cut.P, more=0.8)
    def way(s, q, n):
        x, y, z = q[..., 0], q[..., 1], q[..., 2]; top, bk = sm(0.050, 0.090, y), s.back(z); top = np.maximum(top, sm(-0.045, -0.010, z) * sm(0.068, 0.052, np.abs(x)) * sm(0.030, 0.050, y)); burn = sm(-0.070, -0.058, z) * sm(0.030, 0.005, y); c_ = 0.7 * np.exp(-((x + 0.010) ** 2 + (z + 0.128) ** 2) / 0.030 ** 2) * top; d = s.topway(x, y, z) * top[..., None] + (v3(0 * x, -0.80, -0.62) * (1 - burn)[..., None] + v3(0 * x, -1.0, -0.12) * burn[..., None]) * ((1 - top) * (1 - bk))[..., None] + v3(-3.2 * x, -1.0, 0 * x) * ((1 - top) * bk)[..., None]; return np.stack([d[..., 0] * np.cos(c_) + d[..., 2] * np.sin(c_), d[..., 1], -d[..., 0] * np.sin(c_) + d[..., 2] * np.cos(c_)], -1)
    def topway(s, x, y, z): return v3(0.24 + 1.6 * x, 1.10 * sm(-0.040, 0.004, z), -1.0)
    def thick(s, q, h):
        top = np.maximum(sm(0.050, 0.090, q[..., 1]), sm(-0.045, -0.010, q[..., 2]) * sm(0.068, 0.052, np.abs(q[..., 0])) * sm(0.030, 0.050, q[..., 1])); bk = s.back(q[..., 2]); return (s.top + s.fr * sm(-0.055, 0.005, q[..., 2])) * top + (s.side * (1 - bk) + s.bk * bk) * (1 - top)
    def ribbons(s, c):
        S, q, u = c.S, c.q, c.u; x, y, z = c.rel.T; top, h_ = S.top, S.h; front = sm(-0.035, 0.0, z) * top; k = s.top / 0.0100; L = lambda a, b, n: u(a, b, n) * (0.55 + 0.45 * k); up = lambda a, b, n: u(a, b, n) * k * s.lift
        i = S.roots(c.n(130), (1 - top) * sm(0.0055, 0.014, h_), 11); n = len(i); c.lay(i, u(0.0070, 0.0110, n), 1 + (q == 3), -0.0006, u(0.0002, 0.0011, n), 0.0098, 'short', 0.45, 0.25, c.tint(n, 0.09), (0.80, 1.0), 0.16, 0.30)
        i = S.roots(c.n(165), top * sm(0.004, 0.016, h_), 12); n = len(i); c.lay(i, L(0.017, 0.023, n), c.sg, -0.0010, up(0.0012, 0.0030, n), 0.0118, 'thick', 0.30, 0.50, c.tint(n), (0.66, 0.96), 0.10, 0.40)
        i = S.roots(c.n(115), top * sm(0.002, 0.012, h_), 13); n = len(i); c.lay(i, L(0.017, 0.024, n), c.sg + (q == 0), -0.0010, up(0.0026, 0.0056, n) + 0.0014 * front[i], 0.0098, 'mid', 0.60, 0.55, c.tint(n, 0.15) * 1.05, (0.62, 1.0), 0.16, 0.55)
        if q in (0, 3): i = S.roots(c.n(40), top * sm(0.0, 0.010, h_), 14); n = len(i); c.lay(i, L(0.018, 0.027, n), c.sg + (q == 0), -0.0008, up(0.0050, 0.0090, n), 0.0095, 'loose', 0.95, 0.45, c.tint(n, 0.18) * 1.05, (0.65, 1.0), 0.28, 0.75)
        e_ = sm(0.030, 0.050, y) * sm(-0.030, -0.010, z); i = S.roots(c.n(64), e_ * (h_ > 0.0030) * sm(0.0125, 0.0080, h_), 15); n = len(i); c.lay(i, L(0.0150, 0.0205, n), c.sg + (q == 0), -0.0006, up(0.0014, 0.0046, n), 0.0108, 'front', 0.35, 0.50, c.tint(n, 0.10) * 1.04, (0.88, 1.0), 0.13, 0.45)
        i = S.roots(c.n(44), e_ * (h_ > 0.0008) * (h_ < 0.0046), 16, 0.5); n = len(i); c.lay(i, L(0.0110, 0.0165, n), c.sg + (q == 0), -0.0004, up(0.0010, 0.0036, n), 0.0100, 'frontlo', 0.35, 0.45, c.tint(n, 0.10) * 1.10, (0.95, 1.0), 0.16, 0.45)
class Slick(Short):
    """combed straight back, longer over the ears and at the nape"""
    line = RECEDE; edge = 0.022; steep = 1.6; lumps = (0.25, 60, 0.12); grooves = 0.34; top, side, bk, fr = 0.0100, 0.0058, 0.0075, 0.0030; P = dict(Cut.P, len=(0.012, 0.026), more=0.5, wild=(0.05, 0.06, 0.08), lock=(0.06, 0.10), wide=0.0050, wideb=0.0040, burn=0.0030)
    def way(s, q, n): x, y, z = q[..., 0], q[..., 1], q[..., 2]; bk = s.back(z); t = sm(0.030, 0.085, y); return v3(1.3 * x * t, 1.3 * sm(-0.050, 0.006, z) * t - 0.34 * (1 - t), -1.0) * (1 - bk)[..., None] + v3(-2.2 * x, -1.0, -0.25) * bk[..., None]
    def ribbons(s, c):
        S, u, q = c.S, c.u, c.q; x, y, z = c.rel.T; h_ = S.h; low = sm(0.0, -0.045, y) * sm(-0.09, -0.13, z)
        i = S.roots(c.n(200), sm(0.004, 0.016, h_), 12); n = len(i); c.lay(i, u(0.034, 0.056, n), c.sg + 1, -0.0010, u(0.0004, 0.0014, n), 0.0125, 'thick', 0.16, 0.45, c.tint(n, 0.10), (0.75, 1.0), 0.04, 0.10)
        i = S.roots(c.n(90), sm(0.003, 0.014, h_), 13); n = len(i); c.lay(i, u(0.030, 0.052, n), c.sg + 1, -0.0008, u(0.0008, 0.0024, n), 0.0100, 'mid', 0.22, 0.5, c.tint(n, 0.12) * 1.05, (0.75, 1.0), 0.07, 0.22)
        i = S.roots(c.n(56), (h_ > 0.0012) * (h_ < 0.009) * sm(0.030, 0.045, y), 15); n = len(i); c.lay(i, u(0.024, 0.036, n), c.sg + 1, -0.0004, u(0.0010, 0.0024, n), 0.0105, 'front', 0.20, 0.45, c.tint(n, 0.08) * 1.04, (0.92, 1.0), 0.05, 0.14)
        i = S.roots(c.n(60), low * (h_ > 0.002), 17); n = len(i); c.lay(i, u(0.020, 0.034, n), c.sg, -0.0006, u(0.0020, 0.0070, n), 0.0105, 'mid', 0.35, 0.5, c.tint(n, 0.12), (0.75, 1.0), 0.12, 0.35)
        if q in (0, 3): i = S.roots(c.n(22), sm(0.0, 0.010, h_) * sm(0.0, 0.05, y), 14); n = len(i); c.lay(i, u(0.030, 0.050, n), c.sg + 1, -0.0006, u(0.0020, 0.0045, n), 0.0095, 'loose', 0.7, 0.45, c.tint(n, 0.14), (0.75, 1.0), 0.10, 0.3)
class Side(Short):
    """parted at the side, the longer half swept across"""
    part = 0.030; top, side, bk, fr = 0.0135, 0.0042, 0.0055, 0.0055; lumps = (0.34, 70, 0.22); grooves = 0.22; P = dict(Cut.P, len=(0.008, 0.017), more=0.9, wild=(0.08, 0.10, 0.13), lock=(0.12, 0.26))
    def topway(s, x, y, z): a = sm(s.part - 0.004, s.part + 0.004, x); f = sm(-0.050, 0.004, z); return v3(-1.0, 0.45 * f, -0.85 + 0.25 * f) * (1 - a)[..., None] + v3(0.8, -0.3, -0.7) * a[..., None]
    def thick(s, q, h): t = super().thick(q, h); x = q[..., 0]; pt = np.exp(-((x - s.part) / 0.0026) ** 2) * sm(0.050, 0.075, q[..., 1]) * sm(-0.115, -0.085, q[..., 2]); return t * (1 - 0.34 * pt) * (1 - 0.30 * sm(s.part - 0.006, s.part + 0.022, x))
class Pixie(Side):
    """a woman's short cut: soft fringe to the side, feathered at the temples and the nape"""
    line = WOMAN; part = 0.034; top, side, bk, fr = 0.0165, 0.0085, 0.0100, 0.0045; edge = 0.022; lumps = (0.38, 62, 0.25); grooves = 0.26
    def topway(s, x, y, z): a = sm(s.part - 0.004, s.part + 0.004, x); f = sm(-0.070, -0.010, z); return v3(-1.0, 0.0, 0.85 * f - 0.45 * (1 - f)) * (1 - a)[..., None] + v3(0.9, -0.4, 0.25 * f - 0.3) * a[..., None]
    def ribbons(s, c):
        super().ribbons(c); S, u = c.S, c.u; x, y, z = c.rel.T; h_ = S.h
        i = S.roots(c.n(76), (h_ < 0.030) * (h_ > 0.002) * sm(0.030, 0.045, y) * sm(-0.045, -0.020, z) * sm(0.045, 0.028, x), 31); n = len(i); c.lay(i, u(0.034, 0.056, n), c.sg + 2, 0.0, u(0.0016, 0.0050, n), 0.0125, 'thick', 0.25, 0.5, c.tint(n, 0.10) * 1.03, (0.85, 1.0), 0.07, 0.25)
        i = S.roots(c.n(70), sm(0.050, 0.020, y) * (h_ > 0.002) * (h_ < 0.030), 32); n = len(i); c.lay(i, u(0.020, 0.034, n), c.sg + 1, 0.0, u(0.0016, 0.0055, n), 0.0108, 'mid', 0.35, 0.5, c.tint(n, 0.12), (0.8, 1.0), 0.12, 0.3)
        i = S.roots(c.n(90), sm(0.045, 0.075, y) * (h_ > 0.012), 33); n = len(i); c.lay(i, u(0.032, 0.050, n), c.sg + 1, 0.0, u(0.0020, 0.0070, n), 0.0120, 'thick', 0.35, 0.5, c.tint(n, 0.12), (0.75, 1.0), 0.10, 0.35)
class Thin(Short):
    """an old man's wreath of hair, a few combed over"""
    line = RECEDE; top, side, bk, fr = 0.0022, 0.0065, 0.0075, 0.0; P = dict(Cut.P, len=(0.006, 0.014), more=1.4, wild=(0.12, 0.15, 0.20), lock=(0.2, 0.3), wide=0.013)
    def cover(s, p): q = s.rel(p); return 1 - 0.90 * sm(0.055, 0.078, q[..., 1] + 0.25 * (q[..., 2] + 0.07).clip(0, 1)) * sm(-0.165, -0.135, q[..., 2])
    def thick(s, q, h): return super().thick(q, h) * (1 - 0.85 * sm(0.050, 0.075, q[..., 1]) * sm(-0.165, -0.135, q[..., 2]))
    def ribbons(s, c):
        S, u = c.S, c.u; x, y, z = c.rel.T; h_ = S.h; w = sm(0.060, 0.040, y)
        i = S.roots(c.n(150), w * sm(0.003, 0.012, h_), 11); n = len(i); c.lay(i, u(0.012, 0.021, n), c.sg, -0.0006, u(0.0008, 0.0032, n), 0.0105, 'mid', 0.4, 0.4, c.tint(n, 0.10), (0.8, 1.0), 0.16, 0.4)
        if c.q in (0, 3): i = S.roots(c.n(46), sm(0.045, 0.06, y) * (h_ > 0.004), 12); n = len(i); c.lay(i, u(0.024, 0.040, n), c.sg, 0.0, u(0.0008, 0.0028, n), 0.0100, 'loose', 0.4, 0.3, c.tint(n, 0.10), (0.9, 1.0), 0.14, 0.4)
class Curls(Short):
    """loose curls all over, shorter at the sides"""
    top, side, bk, fr = 0.0200, 0.0095, 0.0120, 0.0030; edge = 0.016; steep = 2.6; lumps = (0.95, 78, 1.0); P = dict(Cut.P, ring=0.0046, turns=(0.55, 0.95), hw=0.0021, per=13, fine=0.00034, wide=0.0032, wideb=0.0030, burn=0.0040, tiers=((950, (0.16, 0.38)), (850, (0.42, 0.90)), (600, (0.80, 1.45))))
    def ribbons(s, c):
        S, u, q = c.S, c.u, c.q; x, y, z = c.rel.T; h_, top = S.h, S.top; k = s.top / 0.020
        m = lambda v: int(round(v * c.few)); z_ = lambda i: k * (0.62 + 0.38 * top[i])
        i = S.roots(m(135), (0.35 + 0.65 * top) * sm(0.002, 0.008, h_), 21); n = len(i); c.curl(i, u(0.0078, 0.0110, n) * z_(i), u(0.55, 0.90, n), 0.0002, u(0.0020, 0.0048, n) * z_(i), u(0.0125, 0.0155, n), c.tint(n, 0.13) * 0.80, (0.50, 0.85), c.cs)
        i = S.roots(m(150), (0.35 + 0.65 * top) * sm(0.002, 0.010, h_), 22); n = len(i); c.curl(i, u(0.0066, 0.0100, n) * z_(i), u(0.60, 1.05, n), 0.0016, u(0.0050, 0.0105, n) * z_(i), u(0.0115, 0.0150, n), c.tint(n, 0.15), (0.70, 1.0), c.cs, 0.9)
        e_ = (h_ > 0.0008) * (h_ < 0.0085); i = S.roots(m(120), e_ * (0.45 + 0.55 * sm(0.03, 0.05, y)), 23); n = len(i); c.curl(i, u(0.0058, 0.0088, n) * z_(i), u(0.50, 0.85, n), 0.0002, u(0.0018, 0.0060, n) * z_(i), u(0.0090, 0.0118, n), c.tint(n, 0.12) * 1.04, (0.85, 1.0), c.cs, 1.0)
        if q in (0, 3): i = S.roots(c.n(46), sm(0.0, 0.006, h_) * (0.3 + 0.7 * top), 24); n = len(i); c.curl(i, u(0.0080, 0.0130, n) * z_(i), u(0.5, 0.9, n), 0.0040, u(0.0070, 0.0140, n) * z_(i), 0.0120, c.tint(n, 0.12) * 1.05, (0.8, 1.0), c.cs, 1.2, 0.35, 'loose')
class Afro(Curls):
    """tight natural curls, round"""
    line = WOMAN; full = 0.036; edge = 0.030; steep = 2.8; lumps = (0.34, 60, 1.0); P = dict(Cut.P, ring=0.0016, turns=(0.6, 1.2), hw=0.0008, per=6, fine=0.00030, wide=0.0016, wideb=0.0, burn=0.0, dark=0.65, tiers=((6000, (0.14, 0.40)), (5000, (0.40, 0.95)), (3200, (0.90, 1.75))))
    def thick(s, q, h): y, z = q[..., 1], q[..., 2]; return s.full * (0.52 + 0.48 * sm(-0.030, 0.070, y)) * (0.80 + 0.20 * sm(0.02, -0.06, z)) * (1 - 0.55 * sm(-0.020, -0.075, y))
    def ribbons(s, c):
        S, u, q = c.S, c.u, c.q; x, y, z = c.rel.T; h_ = S.h; k = min(s.full / 0.030, 1.25)
        i = S.roots(c.n(520), sm(0.0, 0.004, h_), 21); n = len(i); c.stand(i, u(0.0140, 0.0215, n) * k, 1, 0.0060, 0.80, u(0.0190, 0.0260, n), 'coil', c.tint(n, 0.14), (0.62, 1.0), 0.0)
        i = S.roots(c.n(210), (h_ > -0.0006) * (h_ < 0.008), 22); n = len(i); c.stand(i, u(0.0085, 0.0130, n) * k, 1, 0.0022, 1.0, u(0.0140, 0.0190, n), 'coil', c.tint(n, 0.12), (0.80, 1.0), 0.0)
class Buzz(Short):
    """clipped all over"""
    top, side, bk, fr = 0.0026, 0.0012, 0.0014, 0.0004; lumps = (0.15, 95, 0.35); P = dict(Cut.P, len=(0.0016, 0.0034), more=0.35, wild=(0.25, 0.28, 0.32), n=1.5, wide=0.0060)
    def ribbons(s, c): pass
class Fade(Buzz):
    """tight curls on top, faded sides"""
    top, side, bk, fr = 0.0095, 0.0012, 0.0016, 0.0010; edge = 0.012; steep = 2.6; lumps = (0.35, 80, 1.0); P = dict(Cut.P, ring=0.0015, turns=(0.6, 1.2), hw=0.0008, per=6, fine=0.00030, wide=0.0040, dark=0.65, tiers=((6000, (0.14, 0.40)), (5000, (0.40, 0.95)), (3200, (0.90, 1.75))))
    def cover(s, p):
        q = s.rel(p); y = q[..., 1]; top, bk, _ = s.zones(p); low = 0.16 + 0.84 * (sm(-0.028, 0.048, y) * (1 - bk) + sm(-0.085, 0.010, y) * bk); return np.maximum(top, low)          # shaved shorter and shorter towards the ears and the nape
    def ribbons(s, c): S, u = c.S, c.u; h_, top = S.h, S.top; i = S.roots(c.n(210), top * sm(0.0, 0.005, h_), 21); n = len(i); c.stand(i, u(0.0060, 0.0095, n), 1, 0.0025, 0.6, u(0.0140, 0.0190, n), 'coil', c.tint(n, 0.14), (0.75, 1.0), 0.0)
# ------------------------------------------------------------------------------------------------ tied and falling hair
class Pony(Cut):
    """combed back to a tie, a tail that falls between the shoulders, loose hair at the temples"""
    line = WOMAN; edge = 0.026; steep = 1.7; lumps = (0.22, 55, 0.12); grooves = 0.40; at = (0.0, 0.036, -0.200); long = 0.25; P = dict(Cut.P, len=(0.014, 0.030), more=0.3, wild=(0.04, 0.05, 0.07), lock=(0.05, 0.08), wide=0.0105, burn=0.0)
    def way(s, q, n): return np.array(s.at) - q
    def thick(s, q, h): e = np.linalg.norm(q - np.array(s.at), axis=-1); return (0.0048 + 0.0042 * sm(0.03, 0.08, q[..., 1])) * (0.75 + 0.55 * sm(0.09, 0.03, e))
    def knot(s, c):
        S = c.S; T = s.o + np.array(s.at) * s.g; k = S.tree.query(T)[1]; a = nz((S.N[k] + [0, 0.30, 0])[None])[0]; return S.P[k], a
    def over(s, c):
        """the combed hair on the head itself"""
        S, u, q = c.S, c.u, c.q; x, y, z = c.rel.T; h_ = S.h; e = np.linalg.norm(c.rel - np.array(s.at), axis=1)
        i = S.roots(c.n(170), sm(0.0095, 0.022, h_) * sm(0.030, 0.050, e), 12); n = len(i); c.lay(i, np.minimum(u(0.040, 0.062, n), e[i] - 0.012), c.sg + 1, -0.0008, u(0.0004, 0.0016, n), 0.0125, 'thick', 0.12, 0.45, c.tint(n, 0.09), (0.85, 1.0), 0.03, 0.06)
        i = S.roots(c.n(70), (h_ > 0.0100) * (h_ < 0.021), 15); n = len(i); c.lay(i, u(0.024, 0.038, n), c.sg + 1, -0.0006, u(0.0006, 0.0018, n), 0.0110, 'front', 0.14, 0.45, c.tint(n, 0.08) * 1.05, (0.94, 1.0), 0.04, 0.10)
        if q in (0, 3):
            i = S.roots(c.n(34), sm(0.002, 0.010, h_) * sm(0.04, 0.06, e), 14); n = len(i); c.lay(i, u(0.030, 0.050, n), c.sg + 1, -0.0004, u(0.0022, 0.0060, n), 0.0095, 'loose', 0.8, 0.45, c.tint(n, 0.12) * 1.05, (0.85, 1.0), 0.10, 0.35)
            i = S.roots(c.n(16), (h_ > 0.0020) * (h_ < 0.0070) * (y > 0.0), 16, 0.5); n = len(i); c.lay(i, u(0.016, 0.026, n), c.sg + 1, -0.0002, u(0.0030, 0.0070, n), 0.0090, 'loose', 0.6, 0.4, c.tint(n, 0.1) * 1.25, (0.95, 1.0), 0.18, 0.5)
    def ribbons(s, c):
        s.over(c); q, r, g = c.q, c.r, s.g; T, a = s.knot(c); L = s.long * g; m = 40; p, d = T + a * 0.002, a.copy(); X = [p]; k_ = np.array([0.10, -1.0, -0.06])
        for j in range(m):          # the middle of the tail: out of the tie, then down by its weight, clear of the neck
            t = (j + 1) / m; d = nz((d * (1 - 0.13) + 0.13 * k_)[None])[0]; p = p + d * L / m; i = c.tree.query(p)[1]; sd = (p - c.cP[i]) @ c.cN[i]; p = p + c.cN[i] * max(0.021 - 0.008 * t - sd, 0) * 0.6; X.append(p)
        X = np.array(X); t = np.linspace(0, 1, m + 1); rad = np.interp(t, [0, 0.05, 0.16, 0.42, 0.72, 0.90, 1.0], [0.0088, 0.0092, 0.0165, 0.0205, 0.0165, 0.0095, 0.002]) * g; w = lambda k: np.linspace(0, m, k).round().astype(int); lo = np.clip((t - 0.10) / 0.9, 0, 1) * 1.0
        i = w((9, 5, 4, 15)[q]); i = i[i <= int(m * 0.9)]; e_ = np.interp(np.linspace(0, 1, len(i)), [0, 0.62, 0.86, 1.0], [0.84, 0.84, 0.55, 0.06]); c.tube(X[i], rad[i] * e_, (0.62, 0.62, 0.62), (9, 6, 4, 14)[q], (0.55, 0.75), lo[i])
        nr = (78, 14, 0, 170)[q]; sg = (7, 4, 1, 12)[q]
        if nr:
            i = w(sg + 1); T_ = nz(np.gradient(X, axis=0))[i]; a1 = nz(np.cross(T_, [1.0, 0.02, 0.0])); b1 = np.cross(T_, a1); an = r.uniform(0, 2 * np.pi, nr); of = r.uniform(0.82, 1.10, nr); tw = r.normal(0.0, 0.35, nr); an_ = an[:, None] + tw[:, None] * t[i][None] + 0.18 * np.sin(6.283 * (t[i][None] * r.uniform(0.6, 1.4, nr)[:, None]) + an[:, None]); e = np.cos(an_)[..., None] * a1[None] + np.sin(an_)[..., None] * b1[None]; le = r.uniform(0.84, 1.04, nr)[:, None, None]; Xi = X[None, i] * 1.0; G = X[0] + (Xi - X[0]) * le + e * (rad[i][None] * (of[:, None] + 0.10 * np.sin(5 * t[i][None] + an[:, None])))[..., None]; c.put(G, np.broadcast_to(e, G.shape), r.uniform(0.0125, 0.0165, nr), 'long', 0.22, 0.5, c.tint(nr, 0.12), (0.62, 1.0), None, np.broadcast_to(lo[i][None], (nr, len(i))))
            nr = (12, 0, 0, 26)[q]
            if nr: an = r.uniform(0, 2 * np.pi, nr); an_ = an[:, None] + r.normal(0, 0.5, nr)[:, None] * t[i][None]; e = np.cos(an_)[..., None] * a1[None] + np.sin(an_)[..., None] * b1[None]; G = X[None, i] + e * (rad[i][None] * (1.05 + 0.55 * t[i][None] * r.random(nr)[:, None]) + 0.002)[..., None]; c.put(G, np.broadcast_to(e, G.shape), 0.0130, 'longthin', 0.5, 0.4, c.tint(nr, 0.12) * 1.08, (0.75, 1.0), None, np.broadcast_to(lo[i][None], (nr, len(i))))
        b = T + a * 0.004; c.tube(np.array([b - a * 0.004, b, b + a * 0.006, b + a * 0.010]), np.array([0.0088, 0.0118, 0.0118, 0.0085]) * g, (0.10, 0.10, 0.11), (8, 5, 4, 14)[q], (0.8, 0.8), 0.0, 'cap')          # hair band
        s.wisps(c)
    def wisps(s, c, many=9):
        if c.q in (1, 2): return
        x, y, z = c.rel.T; h_ = c.S.h
        for sg in (-1, 1): i = c.S.roots(c.n(many), (h_ > 0.0005) * (h_ < 0.007) * sm(0.030, 0.015, y) * sm(-0.020, -0.005, y) * (x * sg > 0), 40 + sg, 0.4); n = len(i); c.fall(i, c.u(0.055, 0.115, n), 5, 0.0030, 0.0110, 'stray' if False else 'longthin', c.tint(n, 0.1) * 1.05, (0.85, 1.0), 0.80, (0.0035, 0.075), 0.0, 0.10, 0.4, 0.4, drift=lambda q: v3(0 * q[:, 0], 0, 0.12))
class Bun(Pony):
    """combed up into a knot"""
    at = (0.0, 0.052, -0.198); size = 0.030
    def ribbons(s, c):
        s.over(c); q, r, g = c.q, c.r, s.g; T, a = s.knot(c); R0 = s.size * g; C = T + a * R0 * 0.62; k = (12, 7, 5, 22)[q]; u_ = np.linspace(0.12, np.pi - 0.02, k); c.tube(C - a * np.cos(u_)[:, None] * R0 * 0.80, np.sin(u_) * R0 * 1.02 + 0.0003, (0.60, 0.60, 0.60), (12, 8, 6, 22)[q], (0.55, 0.85), 0.0, 'coat', 1.2); b0 = nz(np.cross(a, [1.0, 0.1, 0.0])[None])[0]; b1 = np.cross(a, b0); nr, sg = (46, 10, 0, 100)[q], (6, 4, 1, 11)[q]
        if nr: t = np.linspace(0, 1, sg + 1)[None]; f0 = r.uniform(0, 2 * np.pi, nr)[:, None]; lat = r.uniform(0.35, 2.5, nr)[:, None]; f = f0 + t * r.uniform(1.4, 2.6, nr)[:, None]; l = np.clip(lat + (t - 0.5) * r.normal(0, 0.5, nr)[:, None], 0.18, 2.75); e = -np.cos(l)[..., None] * a * 0.80 + np.sin(l)[..., None] * (np.cos(f)[..., None] * b0 + np.sin(f)[..., None] * b1); G = C + e * R0 * (1.03 + 0.05 * np.sin(np.pi * t))[..., None]; c.put(G, nz(e), r.uniform(0.0125, 0.0165, nr), 'long', 0.18, 0.5, c.tint(nr, 0.13), (0.80, 0.95))
        if q in (0, 3): nr = c.n(16); f = r.uniform(0, 2 * np.pi, nr); d = np.cos(f)[:, None] * b0 + np.sin(f)[:, None] * b1; p = C + d * R0 * 0.95; G = np.stack([p, p + d * 0.010 + a * 0.006, p + d * 0.019 + a * 0.004], 1); c.put(G, np.repeat(a[None, None], nr, 0).repeat(3, 1), 0.011, 'loose', 0.9, 0.4, c.tint(nr, 0.12), (0.8, 1.0))
        s.wisps(c)
class Long(Cut):
    """parted, falling over the shoulders"""
    line = WOMAN; covers = True; part = ((0.012, 0.070, 0.012), (0.006, 0.118, -0.095)); long = (0.33, 0.40); face = 1.0; edge = 0.020; steep = 1.7; lumps = (0.25, 48, 0.14); grooves = 0.36; wave = (0.0022, 0.13); kinds = ('long', 'longthin'); gapw = 0.0042; body = 0.97; hem = 0.050; dens = 1.0; P = dict(Cut.P, len=(0.014, 0.030), more=0.3, wild=(0.05, 0.06, 0.08), lock=(0.07, 0.12), wide=0.0080, burn=0.0)
    def away(s, q): A, B = np.array(s.part[0]), np.array(s.part[1]); d = B - A; t = np.clip(((q - A) @ d) / (d @ d), 0, 1); return q - (A + t[..., None] * d), t
    def way(s, q, n): w, t = s.away(q); l = np.linalg.norm(w, axis=-1, keepdims=True); f = sm(-0.045, 0.012, q[..., 2]) * sm(0.004, 0.030, l[..., 0]); return w / np.maximum(l, 1e-4) + v3(0, -1.0, 0) * sm(0.030, 0.090, l[..., 0])[..., None] * 1.4 + v3(0, 0, -0.95 * s.face) * f[..., None]
    def thick(s, q, h): w, t = s.away(q); l = np.linalg.norm(w, axis=-1); return (0.0095 + 0.0060 * sm(0.015, 0.070, l)) * (0.62 + 0.38 * sm(0.0005, 0.0060, l + 0.02 * (t >= 1)))
    def side(s, q): return np.where(s.away(q)[0][..., 0] >= 0, 1.0, -1.0)
    def free(s, q): x, y, z = q.T; return sm(-0.060, -0.020, z) * sm(s.frame + 0.012, s.frame - 0.004, np.abs(x)) * sm(0.090, 0.060, y) * sm(-0.16, -0.10, y)          # the face: hair is led round it
    frame = 0.066
    def drift(s, q): x, y, z = q.T; f, sd = s.free(q), s.side(q); return v3(sd * (3.4 * f + 0.10 * sm(-0.02, -0.10, y)), 0.75 * f, -1.3 * f - 0.30 * s.face * sm(-0.050, 0.010, z) * sm(-0.10, -0.02, y))
    fore = 0.10          # how much shorter the front is than the back, per metre of depth
    def hemline(s, q): return -(0.5 * (s.long[0] + s.long[1]) + 0.012) + s.fore * (q[..., 2] + 0.10) + 0.004 * np.sin(q[..., 0] * 70 + q[..., 2] * 45)
    def ribbons(s, c):
        S, u, q, r, g = c.S, c.u, c.q, c.r, s.g; x, y, z = c.rel.T; h_ = S.h; w, t = s.away(c.rel); l = np.linalg.norm(w, axis=1); lo, hi = np.array(s.long) * g; below = lambda i: (np.clip(y[i] + 0.03, 0, 1) * g + lo)          # everything ends at about the same height
        side = sm(0.045, 0.080, l) * (h_ > 0.002); sg = (8, 4, 3, 14)[q]; dr = s.drift
        A, B = np.array(s.part[0]), np.array(s.part[1]); d = B - A; na, nb = ((7, 6), (5, 3), (4, 3), (12, 11))[q]; ts = np.linspace(-0.04, 1.0, na); sd = v3(1.0, 0, 0); bk = nz(d * [0, 0, 1]); th = np.linspace(0, np.pi, nb + 2)[1:-1]; left = A + d * ts[:, None] + sd * s.gapw; right = A + d * ts[::-1, None] - sd * s.gapw; back = B + (sd * np.cos(th)[:, None] + bk * np.sin(th)[:, None]) * s.gapw * 1.6; st = np.vstack([left, back, right]); Lh = (np.clip(st[:, 1] + 0.03, 0, 1) * g + lo) * s.body * (1 + 0.030 * np.sin(np.arange(len(st)) * 2.4))
        wv = s.wave if s.wave[0] > 0.002 else None; Q_ = c.hull(st, Lh, (10, 6, 4, 18)[q], (0.0062, 0.0070, 0.0080, 0.0050)[q], np.full(3, 0.80), (0.86, 0.60), dr, hem=s.hem, wave=wv, line=s.hemline); sg = (6, 3, 2, 12)[q]; k_ = s.kinds[0]
        c.sheaf(Q_, int(c.n(64) * s.dens), sg, (0.0170, 0.0230), k_, (0.92, 0.12), (0.84, 0.66), (0.0006, 0.0026), (0.0, 0.30), (0.95, 1.05))
        c.sheaf(Q_, int(c.n(34) * s.dens), sg, (0.0150, 0.0200), k_, (0.98, 0.12), (0.94, 0.72), (0.0022, 0.0046), (0.0, 0.10), (0.90, 1.03), sway=0.45)
        if q in (0, 3): c.sheaf(Q_, int(c.n(9) * s.dens), sg, 0.0150, s.kinds[1], (1.0, 0.12), (0.92, 0.72), (0.0040, 0.0078), (0.0, 0.25), (0.90, 1.06), sway=0.6, twist=0.3)
class Waves(Long):
    long = (0.27, 0.34); wave = (0.0070, 0.075); lumps = (0.45, 48, 0.22); part = ((0.026, 0.068, 0.010), (0.014, 0.118, -0.085)); kinds = ('wave', 'longthin')
class Bob(Long):
    """ends at the jaw"""
    long = (0.100, 0.115); fore = -0.13; wave = (0.0, 0.1); hem = 0.028; part = ((-0.020, 0.070, 0.012), (-0.010, 0.118, -0.090))
    def drift(s, q): x, y, z = q.T; f, sd = s.free(q), s.side(q); return v3(sd * (3.4 * f - 0.25 * sm(-0.06, -0.10, y)), 0.75 * f, -1.3 * f + 0.10 * sm(-0.02, -0.08, y))
CUTS = {c.__name__.lower(): c for c in (Short, Slick, Side, Pixie, Thin, Curls, Afro, Buzz, Fade, Pony, Bun, Long, Waves, Bob)}
def use(V, k, name, **over):
    """gives this head a haircut: from here on herohead asks it for flow, volume and zones"""
    c = CUTS[name]; c = type(name, (c,), over)(V, k) if over else c(V, k); HH.CUT = c; k['cut'] = c; return c
def locks(cut, M, Q, NQ, h, B, q):
    c = Comb(cut, M, Q, NQ, h, B, q); cut.ribbons(c); head = Mesh(Q, M.F, W=None); return c.done(head)
