"""Looks for places that seem walkable but are not solid: visible faces looking up, with no collision surface close to them.
  python3 solidscan.py [least area m²]"""
import os, json, struct, sys, numpy as np, trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
from multiprocessing import Pool
W = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/build/world/'; HALF = 1536; CELL = 192
def one(f):
    i, j = map(int, f[2:-4].split('_')); b = open(W + 'cells/' + f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n; c = h['x'].get('col'); org = np.array([-HALF + (i + .5) * CELL, 0, -HALF + (j + .5) * CELL]); out = []
    if not c: return out
    V = np.frombuffer(b, '<f4', c[1] // 4, o + c[0]).reshape(-1, 3, 3); V = V[-np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])[:, 1] > 1e-6]; M = RayMeshIntersector(trimesh.Trimesh(V.reshape(-1, 3), np.arange(len(V) * 3).reshape(-1, 3), process=False))
    for k, s in h['s'].items():
        if k not in ('ground', 'trim', 'roof', 'terrain'): continue
        v = np.frombuffer(b, '<f4', s['P'][1] // 4, o + s['P'][0]).reshape(-1, 3); t = v[np.frombuffer(b, '<i4', s['i'], o + s['I'][0]).reshape(-1, 3)]; g = -np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(g, axis=1); ok = (a > 0.6) & (g[:, 1] > 0.8 * a); t = t[ok]; a = a[ok] / 2
        if not len(t): continue
        q = t.mean(1); loc, ri, _ = M.intersects_location(q + [0, 1.6, 0], np.tile([0, -1.0, 0], (len(q), 1)), multiple_hits=True); d = q[ri, 1] - loc[:, 1]; near = np.full(len(q), 99.0)          # nearest solid surface above (−) or below (+)
        for k_, v_ in zip(ri, d):
            if abs(v_) < abs(near[k_]): near[k_] = v_
        if k == 'terrain':                                         # the backing sheet under the streets lies deeper on purpose
            top, r2, _ = M.intersects_location(q + [0, 300.0, 0], np.tile([0, -1.0, 0], (len(q), 1)), multiple_hits=False); cov = np.zeros(len(q), bool); cov[r2] = top[:, 1] > q[r2, 1] - 0.9; bad = ~cov
        else: bad = (near > 0.45) | (near < -0.4)
        for p, ar, d in zip(q[bad] + org, a[bad], near[bad]): out.append((*p, ar, d, k))
    return out
if __name__ == '__main__':
    least = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0; R = []
    with Pool(3) as P:
        for r in P.imap_unordered(one, [f for f in os.listdir(W + 'cells') if f.startswith('c_')]): R += r
    C = {}
    for x, y, z, a, d, k in R: q = C.setdefault((k, round(x / 14), round(y / 2.5), round(z / 14)), [0, 0, 0, 0, 0]); q[0] += a; q[1] += x * a; q[2] += y * a; q[3] += z * a; q[4] = d if abs(d) > abs(q[4]) else q[4]
    L = sorted(((k[0], q[0], q[1] / q[0], q[2] / q[0], q[3] / q[0], q[4]) for k, q in C.items() if q[0] >= least), key=lambda r: -r[1]); print(len(L), 'places')
    for k, a, x, y, z, d in L[:int(os.environ.get('TOP', 60))]: print(f'{k:8s} {a:7.1f} m²  at ({x:.0f}, {y:.1f}, {z:.0f})  ' + ('nothing solid' if d > 50 else f'solid {abs(d):.1f} m ' + ('below' if d > 0 else 'above')))
