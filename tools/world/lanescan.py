"""Drives a car-sized box along every lane and every turn of the finished city and lists what stands in its way: walls, barriers, posts, trees.
  python3 lanescan.py [half width of the car, 1.05]"""
import os, json, struct, base64, sys, glob, numpy as np
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; from scipy.spatial import cKDTree
W = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/build/world/'; HALF = 1536; CELL = 192; HW = float(sys.argv[1]) if len(sys.argv) > 1 else 1.05
g = json.load(open(W + 'maps/graph.json')); arr = lambda k, t: np.frombuffer(base64.b64decode(g[k]), t)
LP = arr('lane_pts', '<f4').reshape(-1, 3); LO = arr('lane_off', '<i4'); LI = arr('lane_info', '<i4').reshape(-1, 8); TP = arr('turn_pts', '<f4').reshape(-1, 3); TO = arr('turn_off', '<i4')
CL = ['blvd', 'ave', 'st', 'lane', 'rural', 'hwy', 'ramp']; T = []; PR = []; KIND = {}
for f in glob.glob(W + '../props/*.bin'):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; KIND[os.path.basename(f)[:-4]] = json.loads(b[8:8 + n])['meta']
for f in os.listdir(W + 'cells'):
    if not f.startswith('c_'): continue
    i, j = map(int, f[2:-4].split('_')); b = open(W + 'cells/' + f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); c = h['x'].get('col'); o = np.array([-HALF + (i + .5) * CELL, 0, -HALF + (j + .5) * CELL])
    if c: T.append(np.frombuffer(b, '<f4', c[1] // 4, 8 + n + c[0]).reshape(-1, 3) + o)
    for k, c in h['x'].items():
        if k.startswith('p:') and KIND.get(k[2:], {}).get('phys') in ('fix', 'post', 'tree', 'boom'):
            for r in np.frombuffer(b, '<f4', c[1] // 4, 8 + n + c[0]).reshape(-1, 9): PR.append((k[2:], r[0] + o[0], r[1], r[2] + o[2], r[3], r[4]))
V = np.vstack(T).reshape(-1, 3, 3); M = RayMeshIntersector(trimesh.Trimesh(V.reshape(-1, 3), np.arange(len(V) * 3).reshape(-1, 3), process=False)); PX = np.array([q[1:4] for q in PR]); KT = cKDTree(PX[:, [0, 2]])
def dense(P):
    o = [P[0]]
    for a, b in zip(P, P[1:]): L = float(np.linalg.norm(b - a)); k = max(int(np.ceil(L)), 1); o += [a + (b - a) * (q + 1) / k for q in range(k)]
    return np.array(o)
way = [('lane', l, LP[LO[l]:LO[l + 1]]) for l in range(len(LO) - 1)] + [('turn', t, TP[TO[t]:TO[t + 1]]) for t in range(len(TO) - 1)]; way = [w for w in way if len(w[2]) > 1]
Q = [dense(p) for _, _, p in way]; A = np.vstack(Q); S = np.concatenate([[k] * len(q) for k, q in enumerate(Q)]); same = np.nonzero(S[1:] == S[:-1])[0]; a, b = A[same], A[same + 1]; d = b - a; L = np.linalg.norm(d, axis=1); ok = L > .05; a, b, d, L, same = a[ok], b[ok], d[ok], L[ok], same[ok]; d = d / L[:, None]
r = np.stack([-d[:, 2], np.zeros(len(d)), d[:, 0]], -1); r /= np.linalg.norm(r, axis=1)[:, None]; bad = {}
def note(kind, k, x): w = way[S[same[k]]]; key = (kind, round(a[k][0] / 8), round(a[k][2] / 8)); q = bad.setdefault(key, [0, a[k], w, x]); q[0] += 1
for hgt in (.55, 1.05):
    for x in (-HW, -HW / 2, 0, HW / 2, HW):                          # straight ahead, five rays side by side
        loc, ri, ti = M.intersects_location(a + r * x + [0, hgt, 0], d, multiple_hits=False); s = np.linalg.norm(loc - (a[ri] + r[ri] * x + [0, hgt, 0]), axis=1)
        for k, t, q in zip(ri, ti, s):
            if q < L[k] + .05: note('wall', k, '%+.1f m from the middle, %.1f m up' % (x, hgt))
AT = cKDTree(a[:, [0, 2]])
for kind, x, y, z, yaw, sc in PR:
    m = KIND[kind]; c = m.get('cyl'); bx = [[0, 1, 0, c[0], 1, c[0]]] if c else [q for q in (m.get('box') or []) if q[1] - q[4] < 1.6 / sc and q[1] + q[4] > .3 / sc]          # as in the game: a post is a cylinder, the rest boxes
    if not bx: continue
    co, si = np.cos(yaw), np.sin(yaw); R = max(np.hypot(abs(q[0]) + q[3], abs(q[2]) + q[5]) for q in bx) * sc
    for k in AT.query_ball_point((x, z), R + HW + .1):
        if abs(a[k][1] - y) > 1.6: continue
        w = a[k] - [x, y, z]; lx, lz = (co * w[0] - si * w[2]) / sc, (si * w[0] + co * w[2]) / sc
        for q in bx:
            e = np.hypot(max(abs(lx - q[0]) - q[3], 0), max(abs(lz - q[2]) - q[5], 0)) * sc
            if e < HW: note(kind, k, '%.2f m from the middle' % e); break
for (kind, *_), (n, p, w, x) in sorted(bad.items(), key=lambda q: (q[0][0], -q[1][0])): print(f'{kind:14s} {n:4d}x at ({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})  {w[0]} {w[1]} {CL[LI[w[1]][5]] if w[0] == "lane" else ""}  {x}')
print(len(way), 'ways', len(PR), 'props', len(bad), 'places')
