"""Compares what one sees with what is solid, at body height and underfoot:
  inside-out = a visible face whose solid twin faces the other way; ghost = a visible wall one can walk through; invisible = a solid wall where nothing is seen
  python3 facescan.py [least area m²] [x z radius]"""
import os, json, struct, sys, numpy as np, trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
from multiprocessing import Pool
W = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/build/world/'; HALF = 1536; CELL = 192
SEE = ('facade', 'trim', 'roof', 'ground', 'terrain', 'room', 'fence', 'chain', 'atlas', 'pane')
ROOMS = json.load(open(W + 'maps/places.json')).get('shops', [])
def nrm(t): g = -np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(g, axis=1); return g / np.maximum(a, 1e-9)[:, None], a / 2
def pts(t, a, per, rng):
    k = np.maximum(1, np.minimum(np.ceil(a / per), 12)).astype(int); i = np.repeat(np.arange(len(t)), k); u, v = rng.random(len(i)), rng.random(len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; one_ = np.repeat(k == 1, k); u[one_] = v[one_] = 1 / 3
    return t[i, 0] + (t[i, 1] - t[i, 0]) * u[:, None] + (t[i, 2] - t[i, 0]) * v[:, None], i, (a / k)[i]
def rays(M, p, d, most):
    if not len(p): return np.zeros(0, int), np.zeros(0), np.zeros(0, int)
    loc, r, t = M.intersects_location(p, d, multiple_hits=True); s = np.einsum('ij,ij->i', loc - p[r], d[r]); k = s <= most; return r[k], s[k], t[k]
def one(f):
    rng = np.random.default_rng(1); org = np.zeros(3) if f == 'ship.bin' else np.array([-HALF + (int(f[2:-4].split('_')[0]) + .5) * CELL, 0, -HALF + (int(f[2:-4].split('_')[1]) + .5) * CELL]); b = open(W + ('cells/' if f != 'ship.bin' or os.path.exists(W + 'cells/ship.bin') else '') + f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n; c = h['x'].get('col'); out = []
    if not c: return out
    C = np.frombuffer(b, '<f4', c[1] // 4, o + c[0]).reshape(-1, 3, 3).astype('f8'); nc, ac = nrm(C); C, nc, ac = C[ac > 1e-5], nc[ac > 1e-5], ac[ac > 1e-5]; T = []; K = []
    for k, s in h['s'].items():
        if k not in SEE: continue
        v = np.frombuffer(b, '<f4', s['P'][1] // 4, o + s['P'][0]).reshape(-1, 3).astype('f8'); t = v[np.frombuffer(b, '<i4', s['i'], o + s['I'][0]).reshape(-1, 3)]; T.append(t); K += [k] * len(t)
    FAR = np.zeros((0, 3, 3))
    if 'far' in h['s']: q = h['s']['far']; v = np.frombuffer(b, '<f4', q['P'][1] // 4, o + q['P'][0]).reshape(-1, 3).astype('f8'); FAR = v[np.frombuffer(b, '<i4', q['i'], o + q['I'][0]).reshape(-1, 3)]
    T = np.concatenate(T); K = np.array(K); nv, av = nrm(T); ok = av > 1e-6; T, K, nv, av = T[ok], K[ok], nv[ok], av[ok]; MC = RayMeshIntersector(trimesh.Trimesh(C.reshape(-1, 3), np.arange(len(C) * 3).reshape(-1, 3), process=False)); MV = RayMeshIntersector(trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False))
    def floor(p, up=0.0):                                           # height above the ground one stands on
        r, s, t = rays(MC, p + [0, up, 0], np.tile([0, -1.0, 0], (len(p), 1)), 60.0); g = np.full(len(p), 99.0); q = nc[t][:, 1] > 0.6
        for a_, b_ in zip(r[q], s[q]): g[a_] = min(g[a_], b_ - up)
        return g
    def inside(p):                                                  # within some building's hollow shell: nobody ever gets there
        r, s, t = rays(MC, p, np.tile([0, 1.0, 0], (len(p), 1)), 400.0); best = np.full(len(p), 1e9); up = np.zeros(len(p), bool)
        for a_, b_, c_ in zip(r, s, nc[t][:, 1]):
            if b_ < best[a_]: best[a_] = b_; up[a_] = c_ > 0.05
        return up
    RM = [q for q in ROOMS if abs(q[0] - org[0]) < 110 and abs(q[2] - org[2]) < 110] if f != 'ship.bin' else []
    def room(p):                                                    # inside a walk-in shop: its fittings are drawn separately
        k = np.zeros(len(p), bool)
        for q in RM:
            d = p + org - np.array(q[:3], float); m = np.hypot(d[:, 0], d[:, 2]) < 14
            if not m.any(): continue
            c_, s_ = np.cos(q[3]), np.sin(q[3]); lx = d[m, 0] * c_ - d[m, 2] * s_; lz = d[m, 0] * s_ + d[m, 2] * c_; k[np.where(m)[0]] |= (lx > -0.4) & (lx < q[4] + 0.4) & (lz < 0.4) & (lz > -8.4) & (d[m, 1] > -0.6) & (d[m, 1] < 4.6)
        return k
    big = np.where((av > 0.12) & ~np.isin(K, ('terrain', 'atlas', 'pane')))[0]; p, i, a = pts(T[big], av[big], 3.0, rng); i = big[i]; N = nv[i]
    r, s, t = rays(MC, p + N * 0.25, -N, 0.62); al = np.einsum('ij,ij->i', nc[t], N[r]); d = s - 0.25; good = np.zeros(len(p), bool); bad = good.copy(); any_ = good.copy(); near = np.abs(d) < 0.13; good[r[near & (al > 0.7)]] = True; bad[r[near & (al < -0.7)]] = True; any_[r[(al > 0.5)]] = True
    g = floor(p + N * 0.35); g[inside(p + N * 0.35)] = 99.0; up_ = N[:, 1] > 0.75; wall = np.abs(N[:, 1]) < 0.35; j = bad & ~good & (up_ & (g > -0.5) | wall & (g < 3.0))
    for q, m, w in zip(p[j] + org, a[j], K[i][j]): out.append(('inside-out', *q, m, w))
    j = wall & ~any_ & ~bad & ~room(p) & (g > 0.55) & (g < 1.7) & (K[i] != 'chain')
    for q, m, w in zip(p[j] + org, a[j], K[i][j]): out.append(('ghost', *q, m, w))
    MF = RayMeshIntersector(trimesh.Trimesh(FAR.reshape(-1, 3), np.arange(len(FAR) * 3).reshape(-1, 3), process=False)) if len(FAR) else None
    def street(p, g):                                               # how high the floor lies above the street
        if MF is None: return np.zeros(len(p))
        l, r, t = MF.intersects_location(p + [0, 300, 0], np.tile([0, -1.0, 0], (len(p), 1)), multiple_hits=False); y = np.full(len(p), -99.0); y[r] = l[:, 1]; return p[:, 1] - g - y
    wl = np.where((np.abs(nc[:, 1]) < 0.35) & (ac > 0.12))[0]; p, i, a = pts(C[wl], ac[wl], 2.0, rng); i = wl[i]; N = nc[i]; g = floor(p + N * 0.35); g[inside(p + N * 0.35)] = 99.0; j = (g > 0.5) & (g < 1.7); p, N, a, g = p[j], N[j], a[j], g[j]; j = ~room(p); p, N, a, g = p[j], N[j], a[j], g[j]; lv = street(p, g)
    r, s, t = rays(MV, p + N * 0.45, -N, 0.9); seen = np.zeros(len(p), bool); seen[r[np.abs(np.einsum('ij,ij->i', nv[t], N[r])) > 0.4]] = True
    for q, m, l in zip(p[~seen] + org, a[~seen], lv[~seen]): out.append(('invisible' if l < 1.6 else 'invisible up high', *q, m, 'solid'))
    return out
if __name__ == '__main__':
    least = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5; F = [f for f in os.listdir(W + 'cells') if f.startswith('c_') or f == 'ship.bin']; R = []
    if len(sys.argv) > 4: X, Z, D = map(float, sys.argv[2:5]); F = [f for f in F if f == 'ship.bin' or abs(-HALF + (int(f[2:-4].split('_')[0]) + .5) * CELL - X) < D + 96 and abs(-HALF + (int(f[2:-4].split('_')[1]) + .5) * CELL - Z) < D + 96]
    with Pool(3) as P:
        for r in P.imap_unordered(one, F): R += r
    if len(sys.argv) > 4: R = [r for r in R if np.hypot(r[1] - X, r[3] - Z) < D]
    G = {}
    for w, x, y, z, a, k in R: q = G.setdefault((w, k, round(x / 12), round(y / 4), round(z / 12)), [0, 0, 0, 0]); q[0] += a; q[1] += x * a; q[2] += y * a; q[3] += z * a
    L = sorted(((k[0], k[1], q[0], q[1] / q[0], q[2] / q[0], q[3] / q[0]) for k, q in G.items() if q[0] >= least), key=lambda r: -r[2])
    for w in ('inside-out', 'ghost', 'invisible', 'invisible up high'):
        l = [q for q in L if q[0] == w]; print(w, len(l), 'places', round(sum(q[2] for q in l)), 'm²')
        for _, k, a, x, y, z in l[:int(os.environ.get('TOP', 16))]: print(f'   {k:7s} {a:7.1f} m²  ({x:.1f}, {y:.1f}, {z:.1f})')
