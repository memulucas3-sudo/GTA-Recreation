"""Lamplit interiors. Every inner surface is cut into small tiles; lamps, soft shadows, several bounces and the daylight that
finds its way in through open doors are traced and stored per corner. The result goes into the `room` surface of the cell."""
import math, numpy as np
from wmesh import *
from meshlib import Mesh, Mat
def _norm(p): q = np.roll(p, -1, 0); n = np.array([np.sum((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])), np.sum((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])), np.sum((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1]))]); return n / max(np.linalg.norm(n), 1e-12)
ROOMS = []      # plan and mean lamp light of every baked room, for the sky-visibility map and the game
def split(M, box, sub=0.9):
    """(outer mesh, inner mesh): a face belongs to the room when the air right in front of it does."""
    if callable(box): inside = box
    else: lo, hi = np.array(box[0], float), np.array(box[1], float); inside = lambda c: (c > lo).all() and (c < hi).all()
    V = M.verts(); E, I = Mesh(), Mesh(); E.v = [V]; E.n = len(V); base = {}
    def keep(T, idx, i): T.f.append(idx); T.mat.append(M.mat[i]); T.smooth.append(M.smooth[i]); T.tag.append(M.tag[i]); T.jit.append(M.jit[i])
    I.v = [V.copy()]; I.n = len(V)
    for i, f in enumerate(M.f):
        p = V[list(f)]; c = p.mean(0) + _norm(p) * 0.06
        if not inside(c): keep(E, f, i); continue
        L = [np.linalg.norm(p[k] - p[(k + 1) % len(p)]) for k in range(len(p))]
        if max(L) <= sub * 1.4 or M.smooth[i] or len(f) > 4: keep(I, f, i); continue
        if len(f) == 4:
            nu, nv = max(1, math.ceil(max(L[0], L[2]) / sub)), max(1, math.ceil(max(L[1], L[3]) / sub)); u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); u, v = u.ravel()[:, None], v.ravel()[:, None]
            G = (1 - v) * ((1 - u) * p[0] + u * p[1]) + v * ((1 - u) * p[3] + u * p[2]); b = I.n; I.v.append(G); I.n += len(G); w = nu + 1
            for y in range(nv):
                for x in range(nu): a = b + y * w + x; keep(I, (a, a + 1, a + w + 1, a + w), i)
        else:
            todo = [p]
            while todo:
                t = todo.pop(); l = [np.linalg.norm(t[k] - t[(k + 1) % 3]) for k in range(3)]; k = int(np.argmax(l))
                if l[k] <= sub * 1.8: b = I.n; I.v.append(t); I.n += 3; keep(I, (b, b + 1, b + 2), i); continue
                a, c_, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; m = (a + c_) / 2; todo += [np.array([a, m, d]), np.array([m, c_, d])]
    return E, I
_G = {}
def _direct(P, N, S, n, g):
    from mathutils import Vector
    bvh = _G['bvh']; E = np.zeros((len(P), 3))
    for w, c, kind, rad, m in S:
        d = w - P; r2 = (d * d).sum(1); r = np.sqrt(r2); u = d / r[:, None]; e = np.clip((u * N).sum(1), 0, 1) / (r2 + 0.12); dn = u[:, 2]
        if kind == 'cone': e = e * np.clip((dn - 0.18) / 0.45, 0, 1) ** 1.2
        elif kind == 'tube': e = e * np.clip(0.55 + 0.6 * dn, 0.12, 1)
        k = n if m == 1 else 1
        for i in np.nonzero(e * c.max() > 4e-3)[0]:
            o = P[i] + N[i] * 0.012; hit = 0
            for t in w + g.standard_normal((k, 3)) * rad: v = t - o; l = math.sqrt(v @ v); hit += bvh.ray_cast(Vector(o), Vector(v / l), l - 0.02)[0] is not None
            E[i] += c * e[i] * (1 - hit / k)
    return E
def _shoot(P, N, n, g):
    from mathutils import Vector
    bvh = _G['bvh']; d = g.standard_normal((len(P), n, 3)); d /= np.linalg.norm(d, axis=2, keepdims=True); d = d + N[:, None] * 1.0002; d /= np.linalg.norm(d, axis=2, keepdims=True); H = np.full((len(P), n), -1)      # cosine-weighted
    dayf = _G['day']
    for i in range(len(P)):
        o = Vector(P[i] + N[i] * 0.012)
        for k, v in enumerate(d[i]):
            h = bvh.ray_cast(o, Vector(v), 90.0)
            if h[0] is not None and h[2] not in dayf: H[i, k] = h[2]
    return H
def _work(a): kind, P, N, n, seed = a; g = np.random.default_rng(seed); return _direct(P, N, _G['S'], n, g) if kind == 'd' else _shoot(P, N, n, g)
def bake(I, lamps, blockers=None, rays=56, fill=0.0, day=1.0, floor_stain=None):
    """lamps: dicts(p, col, k (candela-ish), kind 'cone'|'tube'|'bulb', to (tube end)). Returns arrays for the `room` surface."""
    import bpy; from mathutils.bvhtree import BVHTree; import multiprocessing as mp
    A = kit_arrays(I); A['P'] = A['P'].astype(float); em = A['W'][:, 1] >= 1.98; alb = A['C'][:, :3]
    # the occluders: everything in the room plus the outer shell, glowing parts excepted
    X = Mesh(); X.merge(I); blockers is None or X.merge(blockers); ok = [i for i, m in enumerate(X.mat) if not m.emit or getattr(m, 'day', False)]; _G['day'] = {k for k, i in enumerate(ok) if getattr(X.mat[i], 'day', False)}; Vx = X.verts(); F = [X.f[i] for i in ok]; _G['bvh'] = BVHTree.FromPolygons(Vx.tolist(), F)
    fa = np.array([np.clip(X.mat[i].col * X.jit[i], 0, 1) for i in ok]); fc = np.array([Vx[list(f)].mean(0) for f in F]); fn = np.array([_norm(Vx[list(f)]) for f in F]); fs = np.array([np.ptp(Vx[list(f)], 0).max() for f in F])
    P = np.stack([A['P'][:, 0], -A['P'][:, 2], A['P'][:, 1]], -1); N = np.stack([A['N'][:, 0], -A['N'][:, 2], A['N'][:, 1]], -1); S = []
    for q in lamps:
        c = np.array(q.get('col', (1, .82, .58)), float); pts = [np.array(q['p'], float)] if 'to' not in q else [np.array(q['p'], float) * (1 - t) + np.array(q['to'], float) * t for t in (0.12, 0.5, 0.88)]
        for w in pts: S.append((w, c * q['k'] / len(pts), q.get('kind', 'cone'), q.get('r', 0.1), len(pts)))
    _G['S'] = S
    # corners of small parts that nearly coincide share one sample
    T = A['I']; e = np.max([np.linalg.norm(P[T[:, k]] - P[T[:, (k + 1) % 3]], axis=1) for k in range(3)], 0); size = np.zeros(len(P)); [np.maximum.at(size, T[:, k], e) for k in range(3)]; g = np.where(size < 0.22, 0.05, 0.004)[:, None]; key = np.column_stack([np.round(P / g), np.round(N * np.where(size < 0.22, 1.6, 40)[:, None]), g * 1e4]).astype(np.int64)
    _, u, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); big = np.nonzero(fs > 0.12)[0]
    with mp.get_context('fork').Pool(4) as pool:
        def run(kind, P_, N_, n): L_ = np.array_split(np.arange(len(P_)), 48); return np.concatenate(pool.map(_work, [(kind, P_[q], N_[q], n, 7 + k) for k, q in enumerate(L_)], 1))
        Df = np.zeros((len(F), 3)); Df[big] = run('d', fc[big], fn[big], 1); Hf = run('s', fc[big], fn[big], 28); D = run('d', P[u], N[u], 3); Hv = run('s', P[u], N[u], rays)
    fg = fa.mean(1); L = Df.copy(); esc = (Hf < 0).mean(1); K = np.zeros(len(F)); K[big] = esc
    for _ in range(5): m = np.where(Hf[..., None] >= 0, (L * fa)[Hf], 0.0).mean(1); k_ = np.where(Hf >= 0, (K * fg)[Hf], 0.0).mean(1); L[big] = Df[big] + m; K[big] = esc + k_
    light = D + np.where(Hv[..., None] >= 0, (L * fa)[Hv], 0.0).mean(1) + fill; sky = (Hv < 0).mean(1) + np.where(Hv >= 0, (K * fg)[Hv], 0.0).mean(1); light, sky = light[inv], sky[inv]
    if floor_stain is not None: light = light * floor_stain(P, N)[:, None]
    q5 = lambda v, b: np.clip(np.round(np.sqrt(np.clip(v, 0, 1)) * b), 0, b).astype(int); code = q5(alb[:, 0], 31) + 32 * q5(alb[:, 1], 63) + 2048 * q5(alb[:, 2], 31); rough = np.clip(np.round((A['W'][:, 1] % 1.0) * 15), 0, 15); metal = ((A['W'][:, 1] % 2.0) >= 1).astype(int)      # a glowing metal is a window: it shows the sky
    W = np.column_stack([A['W'][:, 0] + 16 * metal + 32 * em, code + rough / 16.0]); C = np.column_stack([np.sqrt(np.clip(light / 4.0, 0, 1)), np.clip(sky * day, 0, 1)])
    return dict(P=A['P'], N=A['N'], U=A['U'], W=W, C=C, I=A['I']), light, sky, len(u)
def furnish(S, box, lamps, sub=0.9, plan=None, sky_in=0.3, **k):
    """Take a Site's mesh apart, light the inside, and write both halves into the cell."""
    import time; t0 = time.time(); E, I = split(S.M, box, sub); A, l, s, nu = bake(I, lamps, E, **k); put(S.o.trim, kit_arrays(E), (S.pos[0], S.y, S.pos[1]), S.yaw); put(S.o.room, A, (S.pos[0], S.y, S.pos[1]), S.yaw)
    p = plan or (box[0][0], box[0][1], box[1][0], box[1][1], box[1][2]); up = (A['N'][:, 1] > 0.7) & (A['P'][:, 1] < 1.2); m = l[up].mean(0) if up.any() else l.mean(0); q = [S.w(a, b)[[0, 2]] for a, b in ((p[0], p[1]), (p[2], p[1]), (p[2], p[3]), (p[0], p[3]))]; ROOMS.append(dict(poly=[(float(a), float(b)) for a, b in q], y=float(S.y), h=float(p[4]), col=[round(float(v), 3) for v in m], sky=sky_in))
    print('ROOM', len(I.f), 'faces', len(A['P']), 'corners', len(A['I']), 'tris', nu, 'samples', 'light median %.2f p95 %.2f' % (np.median(l.mean(1)), np.percentile(l.mean(1), 95)), 'sky median %.2f' % np.median(s), round(time.time() - t0, 1), 's', flush=True)
