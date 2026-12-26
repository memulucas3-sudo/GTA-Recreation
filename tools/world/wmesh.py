"""Surface accumulators and conversion of kit meshes into game vertex data."""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshlib import *
from common import *
KIT_M = np.array([1, 1, 1, 1, 1.2, 0.6, 2, 0.5, 0.5, 0.2, 0.4, 1.84, 4, 1.0, 2.0, 2.4])

class Surf:
    """pos/nrm/uv/uv2/col triangle soup with indices."""
    def __init__(s): s.P = []; s.N = []; s.U = []; s.V = []; s.C = []; s.I = []; s.n = 0
    def add(s, P, N, U, V, C, I):
        P = np.asarray(P, 'f8').reshape(-1, 3); k = len(P); N = np.broadcast_to(np.asarray(N, 'f8'), (k, 3)); s.P.append(P); s.N.append(N); s.U.append(np.broadcast_to(np.asarray(U, 'f8'), (k, 2))); s.V.append(np.broadcast_to(np.asarray(V, 'f8'), (k, 2))); s.C.append(np.broadcast_to(np.asarray(C, 'f8'), (k, 4))); s.I.append(np.asarray(I, 'i8').reshape(-1, 3) + s.n); s.n += k
    def quad(s, a, b, c, d, N, uv, uv2, col): s.add([a, b, c, d], N, uv, uv2, col, [(0, 1, 2), (0, 2, 3)])
    def arrays(s, kit=False, wrap=False):
        """kit: store albedo as square roots for precision; wrap: shift each chunk's tiling UVs near zero so 16-bit packing stays exact."""
        if not s.n: return None
        P = np.vstack(s.P); N = np.vstack(s.N); I = np.vstack(s.I); a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; g = np.cross(b - a, c - a); nn = N[I].sum(1); ar = np.linalg.norm(g, axis=1); I = I[ar > 1e-7]; g = g[ar > 1e-7]; nn = nn[ar > 1e-7]
        fl = np.einsum('ij,ij->i', g, nn) > 0; I = I.copy(); I[fl] = I[fl][:, [0, 2, 1]]        # Godot front faces wind clockwise
        C = np.clip(np.vstack(s.C), 0, 1)
        if kit: C[:, :3] = np.sqrt(C[:, :3])
        U = np.vstack([u - np.floor(u.mean(0)) for u in s.U]) if wrap else np.vstack(s.U)
        return dict(P=P.astype('f4'), N=N.astype('f4'), U=U.astype('f4'), V=np.vstack(s.V).astype('f4'), C=(C * 255 + 0.5).astype('u1'), I=I.astype('i4'))

def kit_arrays(M, ao=None, uvscale=1.0):
    """meshlib Mesh (x right, y back, z up) -> game space arrays (x right, y up, z towards viewer)."""
    V = M.verts(); G = np.stack([V[:, 0], V[:, 2], -V[:, 1]], -1)             # (x, z, -y)
    fn = np.zeros((len(M.f), 3)); vn = np.zeros((len(G), 3))
    for i, f in enumerate(M.f):
        p = G[list(f)]; q = np.roll(p, -1, 0); n = np.array([np.sum((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])), np.sum((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])), np.sum((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1]))]); fn[i] = n
        if M.smooth[i]: vn[list(f)] += n
    P, N, U, W, C, I = [], [], [], [], [], []; n0 = 0; ln = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(ln, 1e-12); vl = np.linalg.norm(vn, axis=1, keepdims=True); vu = vn / np.maximum(vl, 1e-12); cache = {}
    for i, f in enumerate(M.f):
        m = M.mat[i]; n = fu[i]; ax = int(np.argmax(np.abs(n))); idx = []; sc = uvscale / KIT_M[m.layer]; col = np.clip(m.col * M.jit[i], 0, 1); own = getattr(m, 'uvs', None); w = (m.layer + (64 if own else 16 * m.flag), min(max(m.rough, 0.02), 0.98) + (1 if m.metal > 0.5 else 0) + (2 if m.emit > 0 else 0))
        for k_, v in enumerate(f):
            key = (v, id(m), ax, M.jit[i]) if M.smooth[i] else None
            if key is not None and key in cache: idx.append(cache[key]); continue
            p = G[v]; uv = (p[2], -p[1]) if ax == 0 else ((p[0], p[2]) if ax == 1 else (p[0], -p[1])); P.append(p); N.append(vu[v] if M.smooth[i] else n); U.append(own[k_] if own else (uv[0] * sc, uv[1] * sc)); W.append(w); C.append((*col, 1.0 if ao is None else ao[v])); idx.append(n0)
            if key is not None: cache[key] = n0
            n0 += 1
        I += [(idx[0], idx[k], idx[k + 1]) for k in range(1, len(idx) - 1)]
    return dict(P=np.array(P), N=np.array(N), U=np.array(U), W=np.array(W, float), C=np.array(C), I=np.array(I))
def put(S, A, pos, yaw=0.0, sc=1.0, tint=None):
    """Append kit arrays into a surface at pos with yaw (radians, about +y)."""
    c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); C = A['C'] if tint is None else np.column_stack([A['C'][:, :3] * tint, A['C'][:, 3]]); S.add((A['P'] * sc) @ R.T + np.asarray(pos), A['N'] @ R.T, A['U'], A['W'], C, A['I'])
def bake_ao(M, rays=40, dist=1.2, floor=True):
    """Per-vertex ambient occlusion by casting rays against the mesh itself."""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V = M.verts(); F = [f for f in M.f]; bvh = BVHTree.FromPolygons(V.tolist(), F, epsilon=0.0); vn = np.zeros_like(V)
    for f in F: p = V[list(f)]; q = np.roll(p, -1, 0); n = np.array([np.sum((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])), np.sum((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])), np.sum((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1]))]); vn[list(f)] += n
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); r = np.random.default_rng(0); D = r.standard_normal((rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); out = np.ones(len(V)); z0 = V[:, 2].min()
    for i, (v, n) in enumerate(zip(V, vn)):
        h = 0; o = v + n * 0.004
        for d in D:
            e = d if np.dot(d, n) > 0 else -d; t = bvh.ray_cast(Vector(o), Vector(e), dist)[3]
            if t is not None: h += 1 - 0.5 * t / dist
            elif floor and e[2] < 0 and (o[2] - z0) / -e[2] < dist: h += 0.6
        out[i] = 1 - 0.85 * h / rays
    return out
