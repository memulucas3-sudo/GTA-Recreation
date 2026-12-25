"""Does any pavement path run through something solid?  Tests every pavement edge of the finished city against the collision
triangles of the cells and against the boxes of the larger props.
  python3 walkcheck.py [out.json]"""
import sys, os, json, struct, base64, math, time, numpy as np
from gaps import W, HALF, CELL, ROOT
def cols():
    P = []; I = []; c = 0; props = []
    for f in sorted(os.listdir(W + 'cells')):
        if not f.startswith('c_'): continue
        b = open(W + 'cells/' + f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n; i, j = map(int, f[2:-4].split('_')); org = np.array([-HALF + (i + 0.5) * CELL, 0, -HALF + (j + 0.5) * CELL])
        for k, v in h['x'].items():
            if k == 'col': q = np.frombuffer(b, '<f4', v[1] // 4, o + v[0]).reshape(-1, 3).astype('f8') + org; P.append(q)
            elif k.startswith('p:'): q = np.frombuffer(b, '<f4', v[1] // 4, o + v[0]).reshape(-1, 9).astype('f8').copy(); q[:, :3] += org; props.append((k[2:], q))
    return np.vstack(P), props
if __name__ == '__main__':
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    t0 = time.time(); g = json.load(open(W + 'maps/graph.json')); f = lambda k, t, n: np.frombuffer(base64.b64decode(g[k]), t).reshape(-1, n); N = f('walk', '<f4', 3).astype('f8'); E = f('walk_e', '<f4', 4); e = E[:, :2].astype(int); P, props = cols(); T = np.arange(len(P)).reshape(-1, 3)
    R = RayMeshIntersector(trimesh.Trimesh(P, T, process=False, validate=False)); bad = {}
    for h in (0.6, 1.0, 1.5):
        for a, b in ((0, 1), (1, 0)):
            A = N[e[:, a]] + (0, h, 0); D = N[e[:, b]] + (0, h, 0) - A; L = np.linalg.norm(D, axis=1); ok = L > 0.05; ii = np.flatnonzero(ok); loc, ir, it = R.intersects_location(A[ii], D[ii] / L[ii, None], multiple_hits=False); d = np.linalg.norm(loc - A[ii][ir], axis=1); w = d < L[ii][ir]
            for k, p in zip(ii[ir[w]], loc[w]): bad.setdefault(int(k), p)
    print('edges', len(e), 'blocked by walls', len(bad), round(time.time() - t0, 1), 's'); C = {}
    for k, p in bad.items(): C.setdefault((round(p[0] / 12), round(p[2] / 12)), []).append((k, p))
    for k, v in sorted(C.items(), key=lambda q: -len(q[1]))[:int(os.environ.get('TOP', 25))]: p = v[0][1]; print(f'  {len(v):3d}  at {p[0]:8.1f} {p[1]:6.1f} {p[2]:8.1f}   edge {tuple(e[v[0][0]])}')
    # props: boxes of everything that does not give way
    kinds = {}; hit = {}
    for f_ in os.listdir(ROOT + '/build/props'):
        if f_.endswith('.bin'): b_ = open(ROOT + '/build/props/' + f_, 'rb').read(200000); kinds[f_[:-4]] = json.loads(b_[8:8 + struct.unpack('<I', b_[4:8])[0]])['meta']
    A = N[e[:, 0]][:, [0, 2]]; B = N[e[:, 1]][:, [0, 2]]; from scipy.spatial import cKDTree; mid = (A + B) / 2; KT = cKDTree(mid)
    for name, q in props:
        m = kinds.get(name, {});
        if m.get('phys') not in ('fix', 'post', 'tree', 'boom'): continue
        lo, hi = m['lo'], m['hi']
        for p in q:
            c, s = math.cos(p[3]), math.sin(p[3])
            for k in KT.query_ball_point((p[0], p[2]), 9):
                if abs((N[e[k, 0]][1] + N[e[k, 1]][1]) / 2 - p[1]) > 2: continue
                loc = [(((v[0] - p[0]) * c - (v[1] - p[2]) * s) / p[4], ((v[0] - p[0]) * s + (v[1] - p[2]) * c) / p[4]) for v in (A[k], B[k])]; t = np.linspace(0, 1, 24); X = loc[0][0] + (loc[1][0] - loc[0][0]) * t; Z = loc[0][1] + (loc[1][1] - loc[0][1]) * t
                if np.any((X > lo[0] + 0.05) & (X < hi[0] - 0.05) & (Z > lo[2] + 0.05) & (Z < hi[2] - 0.05)): hit.setdefault(name, []).append((k, p))
    print('blocked by props', {k: len(v) for k, v in sorted(hit.items(), key=lambda q: -len(q[1]))}, round(time.time() - t0, 1), 's')
    if len(sys.argv) > 1: json.dump(dict(walls={str(k): list(map(float, p)) for k, p in bad.items()}, props={k: [(int(a), float(p[0]), float(p[2])) for a, p in v] for k, v in hit.items()}), open(sys.argv[1], 'w'))
