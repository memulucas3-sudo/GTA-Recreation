"""Rocks from scans (Poly Haven, CC0): real shapes, brought down to a few hundred triangles, wearing the same photographed stone as the cliffs of the land.
python3 rocks.py [names]  -> build/props/<name>.bin (surface 'ground', three hand-made levels)"""
import sys, os, math, json, numpy as np
from propkit import *; import propkit as PK
from cards import model
import fast_simplification as fs
from scipy.spatial import cKDTree
import embreex.rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); CH = {}
def scan(n, k):
    if n not in CH: CH[n] = model(n)
    m = next(q for q in CH[n] if q[0].endswith(k)); P, F = m[1].copy(), m[3]; u, i = np.unique(np.round(P, 5), axis=0, return_inverse=True); F = i.reshape(-1)[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; g = sp.coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(u), len(u))); l = cc(g, False)[1]; b = np.bincount(l[F[:, 0]]).argmax(); F = F[l[F[:, 0]] == b]; q = np.unique(F); m = np.full(len(u), -1); m[q] = np.arange(len(q)); return u[q], m[F]      # the largest piece only
def vn(P, F): f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); n = np.zeros_like(P); [np.add.at(n, F[:, k], f) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def cut(P, F, goal):
    if len(F) <= goal: return P, F
    p, f = P.astype('f4'), F.astype('i4')
    for g, lim in ((5.0, 1.0), (7.0, 1.0), (9.0, 1.0), (10.0, 1.0)):
        if len(f) <= goal * 1.12: break
        p, f = fs.simplify(p, f, target_reduction=float(np.clip(1 - goal / len(f), 0.02, 0.9995)), agg=g)
    if len(f) > goal * 1.3:                                  # the open lower rim of a scan resists: round shape through the same points instead
        import trimesh; h = trimesh.convex.convex_hull(P[::max(1, len(P) // 4000)]); p, f = fs.simplify(h.vertices.astype('f4'), h.faces.astype('i4'), target_reduction=float(np.clip(1 - goal / len(h.faces), 0.02, 0.999)), agg=6.0)
    return p.astype(float), f
def group(parts):
    """[(scan, piece, half length wanted, (x, z), turn, how deep in the ground 0..1, flatten)] -> list of fine meshes, y up"""
    L = []
    for n, k, size, (x, z), a, deep, fl in parts:
        P, F = scan(n, k); P = P - (P.min(0) + P.max(0)) / 2; s = size / (np.ptp(P, axis=0)[[0, 2]].max() / 2); P = P * s * (1, fl, 1); c, q = math.cos(a), math.sin(a); P = np.column_stack([P[:, 0] * c + P[:, 2] * q, P[:, 1], -P[:, 0] * q + P[:, 2] * c]); h = np.ptp(P[:, 1]); P[:, 1] += h * (0.5 - deep); P += (x, 0, z); L.append((P, F))
    return L
def level(L, goals, tile, tint):
    """one level: every rock brought down to its share of triangles, normals of the scan, stone laid on from the side it faces"""
    off = 0; PP, NN, UU, VV, CC, II = [], [], [], [], [], []; sc = rs.EmbreeScene(); A = np.vstack([p for p, _ in L]); o = np.r_[0, np.cumsum([len(p) for p, _ in L])]; FA = np.vstack([f + o[i] for i, (_, f) in enumerate(L)]); g = 40.0; gp = np.array([(-g, 0, -g), (g, 0, -g), (g, 0, g), (-g, 0, g)], 'f4'); TriangleMesh(sc, A[FA].astype('f4')); TriangleMesh(sc, gp[np.array([(0, 1, 2), (0, 2, 3)])]); r = np.random.default_rng(1); D = r.normal(size=(96, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True)
    for (P, F), goal in zip(L, goals):
        p, f = cut(P, F, goal); keep = p[f][:, :, 1].max(1) > -0.45; f = f[keep]; t = cKDTree(P); n0 = vn(P, F); lo = vn(p, f); e = np.linalg.norm(p[f[:, 0]] - p[f[:, 1]], axis=1).mean(); d, i = t.query(p, 24, distance_upper_bound=e * 0.8); w = np.where(np.isfinite(d), 1.0, 0.0); i = np.minimum(i, len(P) - 1); n = (n0[i] * w[..., None]).sum(1); l = np.linalg.norm(n, axis=1, keepdims=True); n = np.where(l > 1e-6, n / np.maximum(l, 1e-6), lo); n = n * 0.55 + lo * 0.45; n /= np.linalg.norm(n, axis=1, keepdims=True)
        q = p + n * 0.012; O = np.repeat(q, len(D), 0); R = np.tile(D, (len(q), 1)); s_ = (R * np.repeat(n, len(D), 0)).sum(1); R = R * np.where(s_ < 0, -1, 1)[:, None]; c_ = np.abs(s_); h = sc.run(O.astype('f4'), R.astype('f4'), query='DISTANCE'); v = np.clip(h / 1.2, 0, 1) ** 0.6; ao = (v * c_).reshape(len(q), -1).sum(1) / c_.reshape(len(q), -1).sum(1); ao = np.clip(0.30 + 0.78 * ao, 0.25, 1.05)
        fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); ax = np.argmax(np.abs(fn) * (1.0, 0.9, 1.0), 1); uv = np.stack([np.where((ax == 0)[:, None], p[f][:, :, 2], p[f][:, :, 0]), np.where((ax == 1)[:, None], p[f][:, :, 2], -p[f][:, :, 1])], -1) / tile + np.array([0.37, 0.61]) * ax[:, None, None]; k = len(f) * 3; key = np.column_stack([f.reshape(-1), np.repeat(ax, 3)]); u_, i0, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        PP.append(p[u_[:, 0]]); NN.append(n[u_[:, 0]]); UU.append(uv.reshape(-1, 2)[i0]); VV.append(np.column_stack([np.full(len(u_), 10.0), np.zeros(len(u_))])); c4 = np.column_stack([np.asarray(tint)[None] * ao[u_[:, 0], None], np.ones(len(u_))]); CC.append(c4); II.append(inv.reshape(-1, 3)[:, ::1] + off); off += len(u_)
    P, N, U, V, C, I = (np.vstack(q) for q in (PP, NN, UU, VV, CC, II)); a = P[I]; g_ = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); flip = (g_ * N[I].mean(1)).sum(1) > 0; I[flip] = I[flip][:, ::-1]; return dict(P=P, N=N, U=U, V=V, C=C, I=I)      # the front of a triangle runs clockwise
def out(name, L, goals, tile, tint, **meta):
    S = {}
    for l, k in enumerate((1.0, 0.36, 0.13)): S['ground@%d' % l] = level(L, [max(14, int(g * k)) for g in goals], tile, tint)
    P = S['ground@0']['P']; lo, hi = P.min(0), P.max(0); big = L[0][0]; b0, b1 = big.min(0), big.max(0); hx = (b1 - b0) / 2 * (0.84, 1, 0.84); c = (b0 + b1) / 2; top = max(b1[1] * 0.90, 0.2); m = dict(phys='fix', mass=900, snd='stone', dist=230, mid=75, box=[[round(float(v), 3) for v in (c[0], top / 2, c[2], hx[0], top / 2, hx[2])]], cyl=None, lod_of=1, lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi], tris=len(S['ground@0']['I'])); m.update(meta); write(f'{ROOT}/build/props/{name}.bin', S, m); print(name, [len(S['ground@%d' % l]['I']) for l in range(3)], 'size', np.round(hi - lo, 2), 'box', m['box'])
M1, M2, NB, B1 = 'rock_moss_set_01', 'rock_moss_set_02', ('namaqualand_boulder_03', 'namaqualand_boulder_02', 'namaqualand_boulder_05'), 'boulder_01'; GREY, DES = (0.97, 0.95, 0.90), (1.12, 1.06, 0.98)
JOBS = {
 'rock_l': lambda: out('rock_l', group([(M1, 'rock01', 1.45, (0, 0), 0.3, 0.16, 1.05), (M1, 'rock03', 0.75, (1.55, -0.55), 1.1, 0.25, 1.0), (M2, 'rock08', 0.42, (-1.35, -0.85), 2.0, 0.25, 1.0)]), [230, 90, 40], 5.0, GREY),
 'rock_m': lambda: out('rock_m', group([(B1, 'boulder_01', 1.40, (0, 0), 1.4, 0.14, 1.0), (M1, 'rock06', 0.80, (-1.5, 0.5), 0.4, 0.28, 0.9), (M2, 'rock11', 0.45, (1.35, 0.9), 0.0, 0.25, 1.0)]), [230, 90, 40], 5.0, GREY),
 'rock_s': lambda: out('rock_s', group([(M2, 'rock13', 0.44, (0, 0), 0.2, 0.18, 0.9), (M2, 'rock09', 0.22, (0.5, -0.25), 1.3, 0.2, 1.0), (M2, 'rock08', 0.13, (-0.45, -0.3), 0.6, 0.2, 1.0)]), [80, 34, 20], 2.4, GREY, dist=110, mid=32, mass=300),
 'rock_t': lambda: out('rock_t', group([(M2, 'rock10', 0.46, (0, 0), 2.2, 0.2, 1.05), (M2, 'rock12', 0.24, (-0.5, 0.25), 0.3, 0.2, 1.0)]), [80, 38], 2.4, GREY, dist=110, mid=32, mass=300),
 'rockd': lambda: out('rockd', group([(NB[0], 'boulder_03_LOD0', 1.55, (0, 0), 0.6, 0.16, 0.95), (NB[2], 'boulder_05', 0.8, (1.6, 0.6), 0.2, 0.2, 1.1), (NB[1], 'boulder_02', 0.6, (-1.5, -0.8), 1.2, 0.2, 1.0)]), [230, 80, 60], 5.0, DES),
 'rocke': lambda: out('rocke', group([(NB[1], 'boulder_02', 1.5, (0, 0), 0.1, 0.14, 1.25), (NB[0], 'boulder_03_LOD0', 0.7, (-0.4, 1.2), 2.0, 0.25, 0.9)]), [220, 90], 5.0, DES)}
if __name__ == '__main__':
    for n in (sys.argv[1:] or JOBS): JOBS[n]()
