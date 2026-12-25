"""Follows every lane and every turn of the finished city and lists the places where a car would fall through, hit a step or meet a wall:
no solid ground under the lane, ground at another height than the lane, or a stretch steeper than any road should be.
  python3 roadscan.py"""
import os, json, struct, base64, sys, numpy as np
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
W = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/build/world/'; HALF = 1536; CELL = 192
g = json.load(open(W + 'maps/graph.json')); arr = lambda k, t: np.frombuffer(base64.b64decode(g[k]), t)
LP = arr('lane_pts', '<f4').reshape(-1, 3); LO = arr('lane_off', '<i4'); LI = arr('lane_info', '<i4').reshape(-1, 8); TP = arr('turn_pts', '<f4').reshape(-1, 3); TO = arr('turn_off', '<i4')
CL = ['blvd', 'ave', 'st', 'lane', 'rural', 'hwy', 'ramp']; T = []; names = g['names']
for f in os.listdir(W + 'cells'):
    if not f.startswith('c_'): continue
    i, j = map(int, f[2:-4].split('_')); b = open(W + 'cells/' + f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); c = h['x'].get('col')
    if c: T.append(np.frombuffer(b, '<f4', c[1] // 4, 8 + n + c[0]).reshape(-1, 3) + np.array([-HALF + (i + .5) * CELL, 0, -HALF + (j + .5) * CELL]))
V = np.vstack(T).reshape(-1, 3, 3); up = -np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])[:, 1]; V = V[up > 1e-6]; M = RayMeshIntersector(trimesh.Trimesh(V.reshape(-1, 3), np.arange(len(V) * 3).reshape(-1, 3), process=False))
def dense(P):                                                     # a point every metre
    o = [P[0]]
    for a, b in zip(P, P[1:]):
        L = float(np.linalg.norm(b - a)); k = max(int(np.ceil(L)), 1); o += [a + (b - a) * (q + 1) / k for q in range(k)]
    return np.array(o)
way = [('lane', l, LP[LO[l]:LO[l + 1]]) for l in range(len(LO) - 1)] + [('turn', t, TP[TO[t]:TO[t + 1]]) for t in range(len(TO) - 1)]
print(len(way), 'ways,', len(V), 'triangles'); bad = {}
Q = [dense(p) for _, _, p in way if len(p) > 1]; W_ = [w for w in way if len(w[2]) > 1]
A = np.vstack(Q); S = np.concatenate([[k] * len(q) for k, q in enumerate(Q)])
o = A + [0, 2.5, 0]; loc, ri, _ = M.intersects_location(o, np.tile([0, -1.0, 0], (len(o), 1)), multiple_hits=False); y = np.full(len(A), -999.0); y[ri] = loc[:, 1]; d = y - A[:, 1]
def note(kind, k, val):
    w = W_[S[k]]; a = A[k]; key = (kind, round(a[0] / 25), round(a[2] / 25)); q = bad.setdefault(key, [0, 0.0, a, w]); q[0] += 1
    if abs(val) >= abs(q[1]): q[1] = val; q[2] = a; q[3] = w
for k in np.nonzero(d < -90)[0]: note('no ground', k, -99)
for k in np.nonzero((np.abs(d) > 0.3) & (d > -90))[0]: note('ground off', k, d[k])
same = S[1:] == S[:-1]; run = np.hypot(np.diff(A[:, 0]), np.diff(A[:, 2])); gr = np.diff(A[:, 1]) / np.maximum(run, 0.05)
for k in np.nonzero(same & (np.abs(gr) > 0.17))[0]: note('steep', k, gr[k])
dy = np.where(same & (d[1:] > -90) & (d[:-1] > -90), np.diff(y), 0)
for k in np.nonzero(np.abs(dy) > 0.3)[0]: note('step', k, dy[k])
for (kind, *_), (n, v, a, w) in sorted(bad.items(), key=lambda q: (q[0][0], -abs(q[1][1]))):
    c = CL[LI[w[1]][5]] if w[0] == 'lane' else ''
    print(f'{kind:10s} {n:4d}x  worst {v:7.2f}  at ({a[0]:.1f}, {a[1]:.1f}, {a[2]:.1f})  {w[0]} {w[1]} {c}')
print(len(bad), 'places')
