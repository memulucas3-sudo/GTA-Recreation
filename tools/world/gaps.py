"""Looks around from every pavement and lane point of the finished city and lists the places where one can see through the world:
rays that slip under a surface (first thing met is the back of something, which the game does not draw) or that find nothing at all below the horizon.
  python3 gaps.py [every n-th point] [x z radius]"""
import sys, os, json, struct, base64, math, time, numpy as np
from multiprocessing import Pool
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); W = ROOT + '/build/world/'; HALF = 1536; CELL = 192
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n; P = []; I = []; K = []; c = 0
    for k, s in h['s'].items():
        if k in ('decal', 'atlas', 'far'): continue
        v = np.frombuffer(b, '<f4', s['P'][1] // 4, o + s['P'][0]).reshape(-1, 3)[:s['n']]; i = np.frombuffer(b, '<i4', s['i'], o + s['I'][0]).reshape(-1, 3); P.append(v); I.append(i + c); c += len(v); K.append(np.full(len(i), {'ground': 0, 'terrain': 1, 'facade': 2, 'roof': 3, 'room': 5}.get(k, 4)))
    return (np.vstack(P), np.vstack(I), np.concatenate(K)) if P else None
HF = None
def height(x, z):
    global HF
    if HF is None: HF = np.fromfile(W + 'maps/height.f32', '<f4').reshape(1025, 1025)
    from scipy.ndimage import map_coordinates; return map_coordinates(HF, [(z + HALF) / 3.0, (x + HALF) / 3.0], order=1, mode='nearest')
NAME = ['ground', 'terrain', 'facade', 'roof', 'trim', 'room']; _c = {}
def cellmesh(i, j):
    if (i, j) not in _c:
        f = f'{W}cells/c_{i}_{j}.bin'; q = load(f) if os.path.exists(f) else None
        if q: q = (q[0] + np.array([-HALF + (i + 0.5) * CELL, 0, -HALF + (j + 0.5) * CELL], 'f4'), q[1], q[2])
        _c[(i, j)] = q
    return _c[(i, j)]
AZ = np.linspace(0, 2 * math.pi, 40, endpoint=False); EL = np.radians([-1.5, -3, -5, -8, -12, -17, -24, -33, -45, -62])
def work(job):
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    (ci, cj), E_ = job; Ps, Is, Ks, c = [], [], [], 0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = cellmesh(ci + a, cj + b)
            if q: Ps.append(q[0]); Is.append(q[1] + c); Ks.append(q[2]); c += len(q[0])
    if not Ps: return []
    P, I, K = np.vstack(Ps), np.vstack(Is), np.concatenate(Ks); m = trimesh.Trimesh(P, I, process=False, validate=False); R = RayMeshIntersector(m); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)      # game winding: front faces run clockwise, so the visible side is -n
    out = []; D = np.stack([np.cos(a) * np.cos(e) * np.array([1, 0, 0]) + np.sin(a) * np.cos(e) * np.array([0, 0, 1]) + np.sin(e) * np.array([0, 1, 0]) for a in AZ for e in EL]); rng = np.random.default_rng(ci * 50 + cj)
    for k in range(0, len(E_), 24):
        e = E_[k:k + 24]; ja = rng.uniform(0, 0.157, len(e)); d = np.concatenate([D @ np.array([[math.cos(q), 0, math.sin(q)], [0, 1, 0], [-math.sin(q), 0, math.cos(q)]]) for q in ja]); o = np.repeat(e, len(D), 0); own = np.arange(len(o)); org = o.copy(); first = np.full(len(o), -1); fp = np.zeros((len(o), 3)); live = np.ones(len(o), bool)
        for step in range(7):
            w = np.flatnonzero(live)
            if not len(w): break
            loc, ir, it = R.intersects_location(o[w], d[w], multiple_hits=False); hit = np.zeros(len(w), bool); hit[ir] = True
            none = w[~hit]; far_ = np.zeros(len(none))
            if len(none):                                  # nothing at all was hit: a hole if the ray dives under the land within 90 m
                T = np.arange(0.5, 90, 0.5); X = org[none][:, None, :] + d[none][:, None, :] * T[None, :, None]; h = height(X[..., 0], X[..., 2]); wet = (h < 0.05) & (X[..., 1] < 0.05); und = X[..., 1] < h - 0.25; iu = np.where(und.any(1), und.argmax(1), 10 ** 6); iw = np.where(wet.any(1), wet.argmax(1), 10 ** 6)
                for q, u, v, x in zip(none, iu, iw, X):
                    if u < v: out.append((*org[q], *(fp[q] if first[q] >= 0 else x[min(u, len(T) - 1)]), first[q], 'none', *d[q]))
            live[none] = False; g = w[ir]; vis = np.einsum('ij,ij->i', n[it], d[g]) > 0; front = g[vis]; got = first[front] >= 0
            for q, t_ in zip(front[got], it[vis][got]): out.append((*org[q], *fp[q], first[q], NAME[K[t_]], *d[q]))
            live[front] = False; back = g[~vis]; new = first[back] < 0; bi = it[~vis]; first[back[new]] = K[bi[new]]; fp[back[new]] = loc[~vis][new]; o[back] = loc[~vis] + d[back] * 0.003
    return out
if __name__ == '__main__':
    st = int(sys.argv[1]) if len(sys.argv) > 1 else 3; t0 = time.time(); g = json.load(open(W + 'maps/graph.json')); f = lambda k, n: np.frombuffer(base64.b64decode(g[k]), '<f4').reshape(-1, n); A = np.vstack([f('walk', 3)[::st], f('lane_pts', 3)[::st * 2]]).astype('f8') + (0, 1.6, 0)
    if len(sys.argv) > 4: x, z, r = map(float, sys.argv[2:5]); A = A[np.hypot(A[:, 0] - x, A[:, 2] - z) < r]
    by = {}
    for p in A: by.setdefault((int((p[0] + HALF) // CELL), int((p[2] + HALF) // CELL)), []).append(p)
    jobs = [(k, np.array(v)) for k, v in sorted(by.items())]; res = []
    with Pool(int(os.environ.get('NP', 3))) as pool:
        for r in pool.imap_unordered(work, jobs): res += r
    rays = len(A) * len(AZ) * len(EL); print('points', len(A), 'rays', rays, 'see-through', len(res), f'{100 * len(res) / rays:.3f} %', round(time.time() - t0, 1), 's')
    from collections import Counter; print(Counter((NAME[r[6]] if r[6] >= 0 else '-', r[7]) for r in res).most_common(14)); C = {}
    for r in res: C.setdefault((round(r[3] / 6), round(r[5] / 6), NAME[r[6]] if r[6] >= 0 else '-'), []).append(r)
    for (a, b, k), v in sorted(C.items(), key=lambda t: -len(t[1]))[:int(os.environ.get('TOP', 40))]: q = v[len(v) // 2]; print(f'{len(v):5d}  at {np.mean([t[3] for t in v]):8.1f} {np.mean([t[4] for t in v]):6.2f} {np.mean([t[5] for t in v]):8.1f}  back of {k:8s} -> {Counter(t[7] for t in v).most_common(1)[0][0]:8s} seen from {q[0]:.1f} {q[1]:.1f} {q[2]:.1f}')
    json.dump([[*map(float, r[:6]), int(r[6]), r[7]] for r in res], open(W + 'gaps.json', 'w'))
