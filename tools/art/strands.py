"""Hair made of strands for people seen up close: one sheet of painted locks (strands.png) and ribbons that carry them along combed guides.
Sheet: R how light a hair is, G how high it lies in its lock, B its slant across the ribbon (0.5 = straight along), A cover"""
import os
from herolib import *
import herohead as HH, hair as HR
from groom import Head, run, zone, lens, v3, tg
AT = 1024; AH = 2048; AS = np.array([1024.0, 2048.0]); HERO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'hero') + '/'
def tiles():
    """name -> list of (x, y, w, h) in pixels; the root is at the top edge"""
    T = {}; T['thick'] = [(i * 128, 0, 128, 384) for i in range(3)]; T['front'] = [(384, 0, 128, 384)]; T['frontlo'] = [(512, 0, 128, 384)]; T['mid'] = [(640 + i * 128, 0, 128, 384) for i in range(2)]; T['loose'] = [(896, 0, 128, 384)]; T['short'] = [(i * 128, 384, 128, 256) for i in range(5)]; T['shortlo'] = [(640 + i * 128, 384, 128, 256) for i in range(3)]; T['lashup'] = [(0, 640, 512, 128)]; T['lashlo'] = [(512, 640, 512, 128)]; T['brow'] = [(i * 128, 768, 128, 128) for i in range(4)]; T['fuzz'] = [(512 + i * 128, 768, 128, 128) for i in range(4)]; T['cap'] = [(0, 896, 512, 128)]
    # lower half: long hair (locks that keep their roots, a dense curtain, single hairs), waves, corkscrews, tufts of tight curls, a closed coat for tails and buns
    T['long'] = [(i * 128, 1024, 128, 640) for i in range(4)]; T['longthin'] = [(512 + i * 128, 1024, 128, 640) for i in range(2)]; T['curtain'] = [(768, 1024, 256, 640)]; T['coat'] = [(0, 1664, 256, 384)]; T['curl'] = [(256 + i * 128, 1664, 128, 256) for i in range(4)]; T['coil'] = [(256 + i * 128, 1920, 128, 128) for i in range(4)]; T['wave'] = [(768 + i * 128, 1664, 128, 384) for i in range(2)]; T['stray'] = [(512, 896, 128, 128), (640, 896, 128, 128)]; T['hem'] = [(768, 896, 256, 128)]; return T
def stroke_(XY, w, a, v, W, H_, out, col):
    L = HH.lib(); n, m, _ = XY.shape; f = lambda x: np.ascontiguousarray(x, 'f4'); L.strokes(n, m, f(XY), f(w), f(a), f(v), W, H_, out, col)
def hairs(w, h, n, r, tips=3, gather=0.65, ln=(0.72, 1.0), wide=(0.8, 1.35), start=0.0, bend=0.05, edge=0.07, lean=0.0, SS=2, m=15, deep=0.5, fine=0.0, depth=1.0, core=False):
    """n hairs in one lock on a tile of w x h pixels -> (h, w, 4)"""
    W, H_ = w * SS, h * SS; m = max(m, h // 14); i3, i9 = m // 5, m * 3 // 5; t = np.linspace(0, 1, m)[None]; x0 = r.uniform(edge, 1 - edge, n); c = np.sort(r.uniform(0.18, 0.82, tips)); g = np.abs(x0[:, None] - c[None] + r.normal(0, 0.10, (n, tips))).argmin(1); xt = x0 * (1 - gather) + (c[g] + r.normal(0, 0.055, n)) * gather + lean; y0 = start * r.random(n) ** 1.0; le = r.uniform(*ln, n) * (1 - y0) * (0.88 + 0.12 * r.random(tips)[g]); f = r.uniform(0.5, 1.25, n); ph = r.uniform(0, 6.28, tips)[g] + r.normal(0, 0.5, n)
    x = x0[:, None] + (xt - x0)[:, None] * t ** 1.25 + bend * (np.sin(ph[:, None] + t * f[:, None] * 5) - np.sin(ph[:, None])) * t; x = np.clip(x, 0.02, 0.98); y = y0[:, None] + le[:, None] * t; d = np.clip(1.05 - np.abs(x0 - 0.5) * 2 + r.normal(0, 0.20, n), 0, 1) if core else r.random(n); o = np.argsort(d); XY = np.stack([x * W, y * (H_ - 3 * SS) + SS], -1)[o]; wd = (r.uniform(*wide, n)[:, None] * (1 - 0.72 * t ** 2.2) * (1 - fine * np.exp(-(t / 0.16) ** 2)) * SS)[o] * 0.5 * 1.6; sl = ((x[:, i9] - x[:, i3]) * w / np.maximum((y[:, i9] - y[:, i3]) * h, 1))[o]; d = d[o]; val = np.clip(r.normal(1.0, 0.17, n) * r.normal(1.0, 0.10, tips)[g[o]], 0.55, 1.45) * (deep + (1 - deep) * d); R_ = []
    for v in (val / 1.5, 1 - (1 - d) * depth, np.clip(np.arctan(sl) / (np.pi / 2) + 0.5, 0, 1)):
        out, col = np.zeros((H_, W), 'f4'), np.full((H_, W), float(np.mean(v)), 'f4'); stroke_(XY, wd, np.ones(n), v, W, H_, out, col); R_.append(col)
    im = np.dstack(R_ + [out]); q = im.reshape(h, SS, w, SS, 4); a = q[..., 3:]; c = (q[..., :3] * a).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1e-4); a = a.mean((1, 3)); c = np.where(a > 1e-3, c, [[np.mean(val) / 1.5, 0.5, 0.5]]); return np.dstack([c, a])
def lash(w, h, n, r, up=True, SS=2):
    """a row of eyelashes, inner corner on the left"""
    W, H_ = w * SS, h * SS; m = 12; t = np.linspace(0, 1, m)[None]; s = np.sort(r.uniform(0.02, 0.985, n)); k = np.round(s * n / 3.4) * 3.4 / n; s0 = s; L = (0.50 + 0.42 * sm(0.05, 0.62, s) - 0.14 * sm(0.85, 1.0, s)) * r.uniform(0.72, 1.06, n) * (1.0 if up else 0.92); fan = (s - 0.42) * (0.10 if up else 0.08); tip = s + (k - s) * 0.75 + fan + r.normal(0, 0.0035, n); x = s0[:, None] + (tip - s0)[:, None] * t ** 1.4; y = L[:, None] * t; XY = np.stack([x * W, y * (H_ - 2 * SS) + SS], -1); wd = np.repeat((r.uniform(1.0, 1.5, n)[:, None] * (1 - 0.84 * t ** 1.5) * SS) * 0.5 * (2.0 if up else 1.4), 1, 0); out, col = np.zeros((H_, W), 'f4'), np.full((H_, W), 0.35, 'f4'); stroke_(XY, wd, np.ones(n), r.uniform(0.25, 0.42, n), W, H_, out, col); a = out.reshape(h, SS, w, SS).mean((1, 3)); return np.dstack([np.full_like(a, 0.33), np.full_like(a, 0.8), np.full_like(a, 0.5), a])
def corkscrew(w, h, r, turns=2.6, n=74, SS=2):
    """a curl: a bundle of hairs wound round an axis, the far side of the winding in the shade"""
    W, H_ = w * SS, h * SS; m = 40; t = np.linspace(0, 1, m)[None]; ph = r.uniform(0, 6.28); d = np.sort(r.random(n)); o_ = (r.uniform(-0.5, 0.5, n))[:, None]; le = r.uniform(0.72, 1.0, n)[:, None]; rad = (0.29 * (1 - 0.30 * t) * sm(-0.06, 0.12, t)) * r.uniform(0.55, 1.12, n)[:, None]; a = ph + 6.283 * turns * t * le * r.uniform(0.93, 1.07, n)[:, None] + o_ * 2.7 + 0.5 * np.sin(t * 5 + ph + 1.5 * o_); x = 0.5 + rad * np.cos(a) + 0.10 * o_ * (0.4 + t); y = 0.02 + 0.94 * t * le + 0.055 * np.sin(a) + 0.05 * o_ * (1 - t); front = 0.5 + 0.5 * np.sin(a)
    out, col = np.zeros((H_, W), 'f4'), np.zeros((H_, W), 'f4'); o2, hi = np.zeros((H_, W), 'f4'), np.zeros((H_, W), 'f4'); o3, sl = np.zeros((H_, W), 'f4'), np.full((H_, W), 0.5, 'f4'); seg = []
    for i in range(n):
        for j in range(m - 1): seg.append((front[i, j], i, j))
    seg.sort(); I = np.array([(i, j) for _, i, j in seg]); XY = np.stack([np.stack([x[I[:, 0], I[:, 1] + q] * W, y[I[:, 0], I[:, 1] + q] * H_], -1) for q in (0, 1)], 1); f = front[I[:, 0], I[:, 1]]; wd = np.repeat((1.15 * SS * (1 - 0.5 * t[0, I[:, 1]]))[:, None], 2, 1) * 0.62; val = (0.42 + 0.90 * f ** 1.3) * r.normal(1, 0.14, n)[I[:, 0]]; dx, dy = (XY[:, 1] - XY[:, 0]).T; an = np.arctan(dx / np.where(np.abs(dy) < 1e-3, 1e-3, dy)) / np.pi + 0.5
    op = np.ones(len(I)); stroke_(XY, wd, op, np.clip(val, 0.15, 1.5) / 1.5, W, H_, out, col); stroke_(XY, wd, op, f, W, H_, o2, hi); stroke_(XY, wd, op, np.clip(an, 0, 1), W, H_, o3, sl); q = np.dstack([col, hi, sl, out]).reshape(h, SS, w, SS, 4); a_ = q[..., 3:]; c = (q[..., :3] * a_).sum((1, 3)) / np.maximum(a_.sum((1, 3)), 1e-4); a_ = a_.mean((1, 3)); return np.dstack([np.where(a_ > 1e-3, c, [[0.55, 0.5, 0.5]]), a_])
def tuft(w, h, r, n=330, SS=2):
    """tight curls seen from the side: small rings, thinning out to the top"""
    W, H_ = w * SS, h * SS; m = 14; t = np.linspace(0, 1, m)[None]; cx = r.uniform(0.07, 0.93, n); up = r.random(n) ** 1.55 * (0.78 + 0.22 * np.sin(cx * 11 + r.uniform(0, 6))) * (1 - 0.55 * (2 * cx - 1) ** 4); cy = 0.05 + 0.80 * up; o = np.argsort(cy)[::-1]; cx, cy = cx[o], cy[o]; R = r.uniform(0.022, 0.050, n) * (1.15 - 0.3 * cy); a = r.uniform(0, 6.28, n)[:, None] + 6.283 * r.uniform(0.35, 1.25, n)[:, None] * t * r.choice([-1, 1], n)[:, None]; gr = 0.55 + 0.6 * t; x = cx[:, None] + R[:, None] * gr * np.cos(a); y = cy[:, None] + R[:, None] * gr * np.sin(a) * 0.9; XY = np.stack([x * W, y * H_], -1); wd = np.full((n, m), 0.66 * SS); out, col = np.zeros((H_, W), 'f4'), np.zeros((H_, W), 'f4'); v = r.uniform(0.60, 1.25, n) * (0.55 + 0.60 * np.clip(cy, 0, 1)); stroke_(XY, wd, np.ones(n), v / 1.5, W, H_, out, col)
    q = np.dstack([col, out]).reshape(h, SS, w, SS, 2); a_ = q[..., 1:]; c = (q[..., :1] * a_).sum((1, 3)) / np.maximum(a_.sum((1, 3)), 1e-4); a_ = a_.mean((1, 3)); return np.dstack([np.where(a_ > 1e-3, c, 0.55), 0.35 + 0.65 * np.broadcast_to(np.arange(h)[:, None, None] / h, (h, w, 1)), np.full((h, w), 0.5), a_])
def sheet(seed=11):
    r = np.random.default_rng(seed); A = np.zeros((AH, AT, 4), 'f4'); A[..., :3] = 0.5; T = tiles()
    def put(n, i, im): x, y, w, h = T[n][i]; A[y:y + h, x:x + w] = im
    # sparse: the body of hair lies behind them, a full tile would look like a leaf
    for i in range(3): put('thick', i, hairs(128, 384, 50, r, tips=3 + i % 2, gather=0.50, ln=(0.45, 1.0), start=0.35, wide=(0.8, 1.35)))
    put('front', 0, hairs(128, 384, 54, r, tips=4, gather=0.45, ln=(0.50, 1.0), start=0.34, fine=0.70, deep=0.84, depth=0.35)); put('frontlo', 0, hairs(128, 384, 25, r, tips=6, gather=0.30, ln=(0.45, 1.0), start=0.40, wide=(0.55, 0.90), fine=0.75, deep=0.92, depth=0.20))
    for i in range(2): put('mid', i, hairs(128, 384, 27, r, tips=2, gather=0.62, ln=(0.55, 1.0), start=0.20, wide=(0.8, 1.4), bend=0.07))
    for i in range(1): put('loose', i, hairs(128, 384, 9, r, tips=5, gather=0.25, ln=(0.50, 1.0), start=0.15, wide=(0.8, 1.2), bend=0.10))
    for i in range(5): put('short', i, hairs(128, 256, 30, r, tips=9, gather=0.10, ln=(0.55, 0.95), start=0.45, bend=0.03, wide=(0.50, 0.85), deep=0.86, fine=0.6))
    for i in range(3): put('shortlo', i, hairs(128, 256, 28, r, tips=9, gather=0.15, ln=(0.35, 0.80), start=0.60, bend=0.03, wide=(0.8, 1.2), deep=0.62))
    la_ = lash(512, 128, 118, r); g_ = np.arange(128)[:, None] / 128; x_ = np.arange(512)[None] / 512; ln_ = sm(0.085, 0.045, g_ + 0.03 * np.sin(x_ * 160) * np.sin(x_ * 73)) * sm(0.01, 0.10, x_) * sm(0.995, 0.96, x_); la_[..., 3] = np.maximum(la_[..., 3], ln_ * (1.0 if la_.max() <= 1.001 else 255)); put('lashup', 0, la_); put('lashlo', 0, lash(512, 128, 62, r, False))
    for i in range(4): put('brow', i, hairs(128, 128, 17, r, tips=4, gather=0.35, ln=(0.55, 0.98), start=0.30, bend=0.05, wide=(1.4, 2.1)))
    for i in range(4): put('fuzz', i, hairs(128, 128, 8, r, tips=6, gather=0.15, ln=(0.35, 0.75), start=0.55, bend=0.04, wide=(0.7, 1.1)))
    A[896:1024, 0:512] = [0.5, 0.2, 0.5, 1.0]
    for i in range(4): put('long', i, hairs(128, 640, 58, r, tips=2 + i % 3, gather=0.42 + 0.08 * (i % 2), ln=(0.72, 1.0), start=0.05, wide=(0.8, 1.4), bend=0.05, deep=0.45))
    for i in range(2): put('longthin', i, hairs(128, 640, 13, r, tips=3, gather=0.40, ln=(0.60, 1.0), start=0.06, wide=(0.7, 1.15), bend=0.10, deep=0.7))
    put('curtain', 0, hairs(256, 640, 230, r, tips=9, gather=0.30, ln=(0.80, 1.0), start=0.02, wide=(0.9, 1.6), bend=0.02, edge=0.02, deep=0.30))
    hairs(256, 384, 520, r, tips=1, gather=0.0, ln=(1.4, 1.6), start=0.0, wide=(0.9, 1.7), bend=0.012, edge=0.0, deep=0.35)          # keeps the dice of the tiles below where they were
    # the closed body of long hair and its ends are one picture: every hair of the last strip goes on where the strip above left it (rows 14 and 370 of the coat = row 14 of the hem)
    a = hairs(320, 484, 640, np.random.default_rng(77), tips=36, gather=0.05, ln=(0.946, 1.014), start=0.0, wide=(0.9, 1.6), bend=0.012, edge=0.0, deep=0.35)[:, 32:288].copy(); a[..., 0] = np.where(a[..., 3] > 0.3, a[..., 0], 0.18); a[:384, :, 3] = 1.0; a[356:, :, 3] = np.maximum(a[356:, :, 3], sm(0.80, 0.66, np.arange(128) / 128)[:, None]); put('coat', 0, a[:384]); put('hem', 0, a[356:])
    for i in range(4): put('curl', i, hairs(128, 256, 74, r, tips=1 + (i == 3), gather=0.70, ln=(0.74, 1.0), start=0.0, wide=(0.8, 1.35), bend=0.05, edge=0.06, deep=0.40, core=True))
    for i in range(4): put('coil', i, tuft(128, 128, r))
    for i in range(2): put('wave', i, hairs(128, 384, 40, r, tips=3, gather=0.45, ln=(0.70, 1.0), start=0.08, wide=(0.8, 1.35), bend=0.16, deep=0.5))
    for i in range(2): put('stray', i, hairs(128, 128, 4, r, tips=4, gather=0.0, ln=(0.7, 1.0), start=0.2, bend=0.22, wide=(0.7, 0.9)))
    return A
class Own(Head):
    """the scalp of one particular head"""
    def __init__(s, V, sex, hair_h, peak):
        old = HR.REF; HR.REF = (lambda: V,) * 2
        try: super().__init__(sex, hair_h, peak)
        finally: HR.REF = old
        s.SF = s.SFw; el = s.el; v = V[H.idx('body')]; m = (np.abs(v[:, 0]) > 0.055) & (np.abs(v[:, 1] - el[1] + 0.012) < 0.050) & (np.abs(v[:, 2] - el[2] + 0.095) < 0.045); q = v[m]; w = np.median(np.abs(q[:, 0])); s.earpts = q[np.abs(q[:, 0]) > w + 0.0045]
class Ribbons:
    """collects ribbons: corner places, normals, sheet places, tints"""
    def __init__(s, S): s.S = S; s.P, s.N, s.U, s.C, s.F, s.n, s.root = [], [], [], [], [], 0, []
    def add(s, G, nn, wide, kind, r, twist=0.25, round_=0.55, shade=None, tip=0.86, ao=(0.45, 1.0), up=None, v1=1.0):
        """G (n, m, 3) guides, nn (n, m, 3) direction away from the skin, wide per ribbon"""
        n, m, _ = G.shape; T = nz(np.gradient(G, axis=1)); sd = nz(np.cross(T, nn)); fn = np.cross(sd, T); a = r.normal(0, twist, n)[:, None, None]; sd, fn = sd * np.cos(a) + fn * np.sin(a), fn * np.cos(a) - sd * np.sin(a); t = np.linspace(0, 1, m); w = np.broadcast_to(np.asarray(wide, float), (n,))[:, None] * (1 - (1 - tip) * t[None] ** 2) * 0.5; L_, R_ = G - sd * w[..., None], G + sd * w[..., None]; soft = nz(nn * 0.65 + fn * 0.35); NL, NR = nz(soft - sd * round_), nz(soft + sd * round_); T_ = np.array(tiles()[kind], float)[r.integers(0, len(tiles()[kind]), n)]; fl = r.random(n) < 0.5; u0, u1 = np.where(fl, T_[:, 0] + T_[:, 2] - 1, T_[:, 0] + 1), np.where(fl, T_[:, 0] + 1, T_[:, 0] + T_[:, 2] - 1); v = T_[:, 1:2] + 1 + (T_[:, 3:4] - 2) * t[None] * v1
        c = np.ones((n, 3)) if shade is None else shade; c = np.broadcast_to(c[:, None], (n, m, 3)); al = np.broadcast_to((ao[0] + (ao[1] - ao[0]) * sm(0, 0.75, t))[None], (n, m)); P = np.stack([L_, R_], 2).reshape(-1, 3); s.P.append(P); s.N.append(np.stack([NL, NR], 2).reshape(-1, 3)); s.U.append(np.stack([np.stack([np.broadcast_to(u0[:, None], (n, m)), v], -1), np.stack([np.broadcast_to(u1[:, None], (n, m)), v], -1)], 2).reshape(-1, 2) / AS); s.C.append(np.repeat(np.concatenate([c, al[..., None]], -1).reshape(-1, 4), 2, 0)); i = np.arange(n * m).reshape(n, m)[:, :-1].ravel() * 2 + s.n; s.F.append(np.stack([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)], 1).reshape(-1, 3)); s.n += len(P); return s
    def done(s): s.P, s.N, s.U, s.C, s.F = [np.vstack(q) for q in (s.P, s.N, s.U, s.C, s.F)]; return s
def even_roots(S, n, seed, where, r): return S.roots(n, seed, -0.003, where)
def quiff(V, sex, k, q=0, seed=5, skin=None):
    """short sides, a textured top whose front stands up and leans back. q: 0 close, 1 medium, 2 far"""
    S = Own(V, sex, k.get('hair_h', 0.056), k.get('peak', 0.5)); r = np.random.default_rng(seed); R = Ribbons(S); sk_ = BVHTree.FromPolygons(skin.P.tolist(), skin.F.tolist()) if skin is not None else None; f_ = (1.0, 0.36, 0.13)[q]; wk = (1.0, 1.55, 2.4)[q]; ear = cKDTree(S.earpts)
    upper = lambda X: np.maximum(sm(0.040, 0.080, X[:, 1] + 0.12 * (0.062 - np.abs(X[:, 0])).clip(-0.02, 0.06)), sm(0.055, 0.080, X[:, 2]) * sm(0.004, 0.014, X[:, 1]) * sm(0.068, 0.050, np.abs(X[:, 0])))
    def turn(v, X): a = 0.8 * np.exp(-((X[:, 0] + 0.008) ** 2 + (X[:, 2] + 0.055) ** 2) / 0.028 ** 2) * sm(0.04, 0.07, X[:, 1]); c, s_ = np.cos(a), np.sin(a); return np.stack([v[:, 0] * c + v[:, 2] * s_, v[:, 1], -v[:, 0] * s_ + v[:, 2] * c], 1)
    def coherent(P, f, sd): return np.stack([noise(P, f, sd + i, 2) for i in range(3)], 1) * 2 - 1
    def field(lift, wild):
        def g(X0, P0):
            T = upper(X0)[:, None]; fr = (sm(0.030, 0.082, X0[:, 2]))[:, None] * T; calm = ((0.30 + 0.70 * sm(-0.055, 0.020, X0[:, 2])) * (1 - 0.62 * sm(0.030, 0.060, np.abs(X0[:, 0]))))[:, None]; J = coherent(P0, 70, 3) * wild + r.normal(0, 0.07 + 0.07 * wild, X0.shape); bk = sm(0.0, -0.05, X0[:, 2])[:, None]
            def h(p, d, nn, t, X): back = tg(turn(v3(0.38 + 1.5 * X0[:, 0], 0.0, -1.0), X0), nn); side = tg(v3(0, -0.90, -0.60) * (1 - bk) + v3(-0.9 * X0[:, 0], -1.0, -0.10) * bk, nn); return (back * (0.55 + 0.95 * t) + v3(0, 1, 0) * fr * (1.75 - 1.75 * t) + nn * lift * calm * (1 - 0.85 * t)) * T + (side + nn * 0.15) * (1 - T) + J * (0.25 + 0.75 * T) * (0.55 + 0.45 * calm)
            return h
        return g
    tint = lambda n, s_=0.13: np.clip(r.normal(1.0, s_, n), 0.62, 1.42)[:, None] * np.column_stack([1 + 0.05 * r.standard_normal(n), np.ones(n), 1 - 0.05 * r.standard_normal(n)])
    def LN(X, h): T, F_, z = upper(X), sm(0.0, 0.075, X[:, 2]), zone(X); lo = 0.0085 * (1 - z['back']) + (0.0105 * (1 - z['low']) + 0.0055 * z['low']) * z['back']; return (lo * (1 - T) + (0.024 + 0.012 * F_) * T) * (0.62 + 0.38 * sm(-0.001, 0.008, h))
    def grow(P, N, h, ln, segs, fld, off, stiff=0.5, sunk=0.0012):
        X = P - S.c; cl = 0.55 * (1 - sm(0.015, 0.060, X[:, 2]) * upper(X)); G = run(S, P, N, ln, fld(X, P), segs, off, stiff, lambda t, X0: cl); G = G - (N * sunk)[:, None] * (1 - np.linspace(0, 1, segs + 1))[None, :, None]; _, nn, _ = S.near(G.reshape(-1, 3)); clear = (ear.query(G.reshape(-1, 3))[0].reshape(G.shape[:2]).min(1) > 0.0030) & (ear.query(P)[0] > 0.0088)
        if sk_ is not None:          # the locks were combed over the rough shape of the skull: every point keeps its height, but above the real skin
            q = G.reshape(-1, 3); place, n_, _ = S.near(q); hs = ((q - place) * n_).sum(1); near = [sk_.find_nearest(Vector(a))[0] for a in q]; m = np.array([a if b is None else np.array(b) for a, b in zip(q, near)]); hm = ((q - m) * n_).sum(1); sh = np.clip(hs - hm, -0.014, 0.014).reshape(G.shape[:2]); G = G + n_.reshape(G.shape) * sh[..., None]
        return G, nn.reshape(G.shape), clear
    def lay(P, N, h, ln, segs, fld, off, wide, kind, twist, round_, tn, ao, stiff=0.5, sunk=0.0012):
        if not len(P): return
        G, nn, ok = grow(P, N, h, ln, segs, fld, off, stiff, sunk); wide = np.broadcast_to(np.asarray(wide, float), (len(P),)); tn = np.broadcast_to(tn, (len(P), 3)); R.add(G[ok], nn[ok], wide[ok], kind, r, twist, round_, tn[ok], ao=ao)
    # the sides and the back: short, flat, no rows
    P, N, h = S.roots(int(1000 * f_), 1, -0.0025, lambda X: upper(X) < 0.72); P = P.copy(); X = P - S.c; ln = np.maximum(LN(X, h), 0.0058) * r.uniform(0.9, 1.3, len(P)) * (1 + 0.5 * (q > 0)) * 1.55; o = lambda t, X0: 0.0007 + 0.0016 * sm(0.0, 0.05, X0[:, 1]); thin = h < 0.0045
    for m_, kd in ((~thin, 'short'), (thin, 'shortlo')): lay(P[m_], N[m_], h[m_], ln[m_], (2, 1, 1)[q], field(0.2, 0.40), o, (0.0125 + 0.05 * (ln[m_] - 0.012).clip(0)) * wk, kd, 0.10, 0.22, tint(m_.sum(), 0.12), (0.84, 1.0), 0.5, 0.0003)
    # the top: a thick lower layer, single locks over it, stray hairs; the front edge gets its own dense rows
    top = lambda X: upper(X) > 0.25; sg = (3, 2, 1)[q]; o1 = lambda t, X0: 0.0012 + 0.0042 * t * upper(X0)
    P, N, h = S.roots(int(430 * f_), 2, -0.001, top); X = P - S.c; ln = LN(X, h) * r.uniform(0.85, 1.08, len(P)); wd = (0.0125 + 0.08 * (ln - 0.02).clip(0)) * wk; tn = tint(len(P)); fr_ = X[:, 2] > 0.030; soft = h < 0.0135
    lay(*[x[~soft] for x in (P, N, h, ln)], sg, field(0.36, 0.42), o1, wd[~soft], 'thick', 0.18, 0.55, tn[~soft], (0.38, 0.88)); m_ = soft & ~fr_; lay(*[x[m_] for x in (P, N, h, ln)], sg, field(0.30, 0.42), o1, wd[m_], 'front', 0.18, 0.55, tn[m_], (0.45, 0.88))
    edge = lambda X: (X[:, 2] > 0.030) & (upper(X) > 0.06) & (hairline(S.V, X + S.c, X, S.k) < 0.0150); P, N, h = S.roots(int(230 * f_), 8, -0.0012, edge); X = P - S.c; ln = LN(X, h) * r.uniform(0.80, 1.1, len(P)); lo_ = h < 0.0048
    for m_, kd, w_ in ((~lo_, 'front', 0.0110), (lo_, 'frontlo', 0.0105)): lay(P[m_], N[m_], h[m_], ln[m_], sg, field(0.24, 0.36), o1, w_ * wk, kd, 0.20, 0.50, tint(m_.sum(), 0.09), (0.55, 0.92))
    P, N, h = S.roots(int(280 * f_), 3, 0.0070, top); X = P - S.c; ln = LN(X, h) * r.uniform(0.92, 1.18, len(P)); lay(P, N, h, ln, sg, field(0.52, 0.62), lambda t, X0: 0.0014 + 0.0070 * t * upper(X0), 0.0098 * wk, 'mid', 0.38, 0.60, tint(len(P), 0.16) * 1.07, (0.45, 1.0))
    if q == 0:
        P, N, h = S.roots(105, 4, -0.001, lambda X: upper(X) > 0.12); X = P - S.c; lay(P, N, h, LN(X, h) * r.uniform(1.0, 1.32, len(P)), 3, field(0.72, 0.95), lambda t, X0: 0.0014 + 0.0092 * t * upper(X0), 0.0105, 'loose', 0.6, 0.45, tint(len(P), 0.18) * 1.05, (0.5, 1.0), 0.6)
        P, N, h = S.roots(420, 6, -0.0030, lambda X: hairline(S.V, X + S.c, X, S.k) < 0.0020); m_ = h < 0.0022; P, N, h = P[m_], N[m_], h[m_]; lay(P, N, h, np.full(len(P), 0.0052), 1, field(0.3, 0.6), 0.0007, 0.0085, 'fuzz', 0.15, 0.3, tint(len(P), 0.1), (0.75, 0.95))
    R.done(); R.S = S; return R
class Coat:
    """the outside of the body of hair as a cloud of close points: thousands of locks can ask for the nearest one at once"""
    def __init__(s, V, k, M, Q, NQ, h, n=140000, seed=2):
        s.V = V; r = np.random.default_rng(seed); de = cKDTree(HH.ears(V)).query(M.P)[0]; f = M.F[(M.tag == 1) & (h[M.F].max(1) > -0.004) & (de[M.F].min(1) > 0.0035)]; A = Q[f]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); c = r.choice(len(f), n, p=ar / ar.sum()); u, v = r.random((2, n)); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; b = np.column_stack([1 - u - v, u, v])[:, :, None]
        s.P, s.N, s.B, s.NB, s.h = (A[c] * b).sum(1), nz((NQ[f][c] * b).sum(1)), (M.P[f][c] * b).sum(1), nz((M.N()[f][c] * b).sum(1)), (h[f][c] * b[..., 0]).sum(1); s.tree = cKDTree(s.P); s.top, s.bk, s.q = HH.cut_zones(V, s.B); s.area = ar.sum() / 2
    def near(s, p): i = s.tree.query(p, workers=4)[1]; return i, s.P[i] + (d := p - s.P[i]) - s.N[i] * (d * s.N[i]).sum(1, keepdims=True), s.N[i]
    def roots(s, n, w, seed, space=0.62):
        """n places thinned out so that none crowd: w = density over the cloud"""
        r = np.random.default_rng(seed); w = np.clip(w, 0, None); m = min(n * 7, (w > 0).sum()); c = r.choice(len(w), m, replace=False, p=w / w.sum()); d = space * np.sqrt(s.area * w.sum() / len(w) / max(n, 1)); nb = cKDTree(s.P[c]).query_ball_point(s.P[c], d, workers=4); dead = np.zeros(m, bool); o = []
        for i in range(m):
            if dead[i]: continue
            o.append(c[i]); dead[nb[i]] = True
            if len(o) >= n: break
        return np.array(o, int)
def crop(V, k, M, Q, NQ, h, q=0, seed=5):
    """short sides, a brushed-back top: single locks over the body of hair. q: 0 play, 1 middle, 2 far, 3 portrait"""
    r = np.random.default_rng(seed); S = Coat(V, k, M, Q, NQ, h); R = Ribbons(S); S.c = H.joint(V, 'joint-l-eye') * [0, 1, 1] + [0, 0.02, -0.075]; many = (1.0, 0.22, 0.0, 2.1)[q]; wk = (1.0, 1.7, 2.4, 0.80)[q]; x, y, z = S.q.T; top, h_ = S.top, S.h; front = sm(-0.035, 0.0, z) * top; warp = lambda P_, f, sd: np.stack([noise(P_.astype('f4'), f, sd + i, 2) for i in range(3)], 1) * 2 - 1
    tint = lambda n, s_=0.12: np.clip(r.normal(1.0, s_, n), 0.66, 1.40)[:, None] * np.column_stack([1 + 0.05 * r.standard_normal(n), np.ones(n), 1 - 0.05 * r.standard_normal(n)])
    def lay(i, L, segs, h0, rise, wide, kind, twist, round_, tn, ao, wild=0.10, lock=0.35, ease=0.85):
        if not len(i): return
        n = len(i); segs = max(1, segs); p = S.P[i].copy(); f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)); L, h0, rise = f(L), f(h0), f(rise); jt = r.normal(0, wild, (n, 3)) + warp(S.B[i], 85, 90) * lock; G = [p + S.N[i] * h0[:, None]]; nn = [S.N[i]]
        for j in range(segs):
            t = (j + 1) / segs; m, pl, n_ = S.near(p); d = HH.flow(V, S.B[m], n_) + jt * (0.4 + 0.6 * t); d = nz(d - n_ * (d * n_).sum(1, keepdims=True)); p = p + d * (L / segs)[:, None]; m, p, n_ = S.near(p); G.append(p + n_ * (h0 + (rise - h0) * t ** ease)[:, None]); nn.append(n_)
        R.add(np.stack(G, 1), np.stack(nn, 1), f(wide) * wk, kind, r, twist, round_, np.broadcast_to(tn, (n, 3)), ao=ao)
    sg = (2, 1, 1, 4)[q]; u = lambda a, b, n: r.uniform(a, b, n); N_ = lambda n: int(n * many)
    # sides, back and sideburns: short, close to the head; they only roughen the outline
    i = S.roots(N_(130), (1 - top) * sm(0.0055, 0.014, h_), 11); n = len(i); lay(i, u(0.0085, 0.0120, n), 1 + (q == 3), -0.0006, u(0.0002, 0.0012, n), 0.0098, 'short', 0.45, 0.25, tint(n, 0.09), (0.80, 1.0), 0.16, 0.30)
    # the top: locks close together, then taller single ones, then stray hairs
    i = S.roots(N_(165), top * sm(0.004, 0.016, h_), 12); n = len(i); lay(i, u(0.017, 0.023, n), sg, -0.0010, u(0.0012, 0.0030, n) + 0.0008 * front[i], 0.0118, 'thick', 0.30, 0.50, tint(n), (0.66, 0.96), 0.10, 0.40)
    i = S.roots(N_(115), top * sm(0.002, 0.012, h_), 13); n = len(i); lay(i, u(0.017, 0.024, n), sg + (q == 0), -0.0010, u(0.0026, 0.0056, n) + 0.0014 * front[i], 0.0098, 'mid', 0.60, 0.55, tint(n, 0.15) * 1.05, (0.62, 1.0), 0.16, 0.55)
    if q in (0, 3): i = S.roots(N_(46), top * sm(0.0, 0.010, h_), 14); n = len(i); lay(i, u(0.018, 0.027, n), sg + (q == 0), -0.0008, u(0.0050, 0.0090, n), 0.0095, 'loose', 0.95, 0.45, tint(n, 0.18) * 1.05, (0.65, 1.0), 0.28, 0.75)
    # the front edge: every lock leaves the forehead by itself
    e_ = sm(0.030, 0.050, y) * sm(-0.030, -0.010, z)
    i = S.roots(N_(64), e_ * (h_ > 0.0030) * sm(0.0125, 0.0080, h_), 15); n = len(i); lay(i, u(0.0150, 0.0205, n), sg + (q == 0), -0.0006, u(0.0014, 0.0046, n), 0.0108, 'front', 0.35, 0.50, tint(n, 0.10) * 1.04, (0.88, 1.0), 0.13, 0.45)
    i = S.roots(N_(44), e_ * (h_ > 0.0008) * (h_ < 0.0046), 16, 0.5); n = len(i); lay(i, u(0.0110, 0.0165, n), sg + (q == 0), -0.0004, u(0.0010, 0.0036, n), 0.0100, 'frontlo', 0.35, 0.45, tint(n, 0.10) * 1.10, (0.95, 1.0), 0.16, 0.45)
    if not R.P: return None
    R.done(); return R
def occlusion(R, head, rays=40, reach=0.030, solid=0.62):
    """how much sky reaches the hair (lying between other locks, behind the ears)"""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    sc = rtcs.EmbreeScene(); V = np.vstack([R.P, head.P]).astype('f4'); F = np.vstack([R.F, head.F + len(R.P)]).astype('i4'); TriangleMesh(sc, V, F); r = np.random.default_rng(3); d = nz(r.standard_normal((rays, 3))); n = len(R.P); o = np.zeros(n); w = np.zeros(n); nn = nz(R.P - R.S.c); q = R.P + nn * 0.0012
    for i in range(rays): c = (nn @ d[i]) + 0.25; k = c > 0; h = sc.run((q[k] + d[i] * 0.0015).astype('f4'), np.repeat(d[i:i + 1], k.sum(), 0).astype('f4'), dists=np.full(k.sum(), reach, 'f4'), query='INTERSECT'); hit = h if not isinstance(h, dict) else h['geomID']; w[k] += c[k]; o[k] += c[k] * np.where(np.asarray(hit) >= 0, np.where(np.asarray(hit) >= len(R.F), 0.0, 1 - solid), 1.0)
    return o / w
def lashes(L):
    """rows of lashes on both lid edges (L = herohead.Lids) -> places, normals, sheet places, tints, triangles, the point of the edge each belongs to"""
    out = []; T = tiles(); m = 17
    for i, (c, r) in enumerate(L.eb):
        sg = np.sign(c[0]); X = L.xs[i]
        for up in (True,):                                   # the short lower ones are painted on the skin
            y_, z_ = (L.up[i], L.zu[i]) if up else (L.lo[i], L.zl[i]); x = np.linspace(X[0] + (0.0035 if up else 0.0075), X[-1] - 0.0010, m); z = c + np.column_stack([sg * x, np.interp(x, X, y_), np.interp(x, X, z_)]); t = np.linspace(0, 1, m)[:, None]; upv = np.array([0, 1.0 if up else -1.0, 0]); n0 = nz((z - c) * [1.0, 0.25, 1.0]); fan = np.array([sg, 0, 0]) * (-0.30 + 0.95 * t); l = (0.0056 + 0.0020 * t) if up else (0.0034 + 0.0006 * t)
            root = z + n0 * 0.0001 - upv * 0.00015; a = nz(n0 + upv * (-0.10 if up else 0.30) + fan * 0.5); b = nz(n0 * 0.90 + upv * (0.55 if up else 0.75) + fan); e = nz(n0 * 0.45 + upv * 1.0 + fan); P = np.stack([root, root + a * l * 0.34, root + a * l * 0.34 + b * l * 0.36, root + a * l * 0.34 + b * l * 0.36 + e * l * 0.30], 1); q = P.shape[1]; X_, Y_, w, h = T['lashup' if up else 'lashlo'][0]; U = np.stack(np.broadcast_arrays((X_ + 2 + (w - 4) * t[:, 0])[:, None], (Y_ + 1 + (h - 2) * np.array([0, 0.34, 0.70, 1.0]))[None]), -1) / AS; g = np.arange(m - 1); F = []
            for j in range(q - 1): A_ = g * q + j; B_ = A_ + q; F += [np.stack([A_, B_, B_ + 1], 1), np.stack([A_, B_ + 1, A_ + 1], 1)]
            F = np.vstack(F); F = F if (sg > 0) == up else F[:, ::-1]; out.append((P.reshape(-1, 3), np.repeat(nz(n0 + upv * 0.5), q, 0), U.reshape(-1, 2), np.tile([1, 1, 1, 0.95], (m * q, 1)), F, np.repeat(z, q, 0)))
    n = 0; F = []
    for o in out: F.append(o[4] + n); n += len(o[0])
    return [np.vstack([o[j] for o in out]) for j in (0, 1, 2, 3)] + [np.vstack(F), np.vstack([o[5] for o in out])]
def mips(A, edge=0.40):
    """the sheet and its smaller pictures in one go (RGBA8, large to small). Averaging thins out hair until it is gone, so every smaller tile is made denser until it covers as much as the large one.
    edge = ALPHA_SCISSOR_THRESHOLD + ALPHA_ANTIALIASING_EDGE of strands.gdshader; the engine multiplies cover by 1 + level / 4 before it compares"""
    import struct
    thin_ = dict(short=0.60, shortlo=0.55, fuzz=0.4, front=0.88, frontlo=0.72, loose=0.85); rc = [(*r_, thin_.get(n_, 1.0)) for n_, t in tiles().items() for r_ in t]; o = [A]; a = A; l = 0          # locks at the edges may thin out with distance, the rest keeps its cover
    while a.shape[0] > 1 or a.shape[1] > 1:
        h, wi = max(a.shape[0] // 2, 1), max(a.shape[1] // 2, 1); q = (a if a.shape[1] > 1 else np.repeat(a, 2, 1)).reshape(h, 2, wi, 2, 4); w = q[..., 3:]; c = (q[..., :3] * (w + 1e-4)).sum((1, 3)) / (w + 1e-4).sum((1, 3)); a = np.dstack([c, w.mean((1, 3))]); l += 1; b = a.copy(); k = 2 ** l
        for x, y, ww, hh, th_ in rc:
            if ww // k < 2 or hh // k < 2: continue
            z = np.s_[y // k:(y + hh) // k, x // k:(x + ww) // k]; goal = (A[y:y + hh, x:x + ww, 3] > edge).mean() * th_ ** l; v = a[z][..., 3]; soft = 0.10 + 0.08 * l
            if goal <= 0: continue
            lo, hi = 0.2, 12.0
            for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if np.clip((v * m * (1 + 0.25 * l) - edge) / soft + 0.5, 0, 1).mean() < goal else (lo, m)
            b[z][..., 3] = np.clip(v * m, 0, 1)
        if h < 32: b[..., 3] = np.clip(b[..., 3] * 1.6, 0, 1)
        o.append(b)
    open(HERO + 'strands.mip', 'wb').write(struct.pack('<II', A.shape[1], A.shape[0]) + b''.join((np.clip(q, 0, 1) * 255 + 0.5).astype('u1').tobytes() for q in o)); return o
if __name__ == '__main__':
    A = sheet(); os.makedirs(HERO, exist_ok=True); Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(HERO + 'strands.png'); mips(A); print('sheet', A.shape, 'cover', {n: round(float(np.mean([A[y:y + h, x:x + w, 3].mean() for x, y, w, h in t])), 2) for n, t in tiles().items()})
