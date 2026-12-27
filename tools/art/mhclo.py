"""Fits the CC0 MakeHuman community assets (clothes, hair, lashes, eyes, shoes) onto a body of ours."""
import numpy as np, os, glob, functools
A = '/opt/src/mhassets/'
class Asset:
    """verts bound to three points of the base mesh each; faces with texture coordinates (v up)"""
    def __init__(s, path):
        f = path if path.endswith('.mhclo') else sorted(glob.glob(A + path + '/*.mhclo'))[0]; s.dir = os.path.dirname(f); s.name = os.path.basename(f)[:-6]; I, Wt, D, sc, on, obj = [], [], [], {}, False, None; s.dele = []; dl = False
        for l in open(f, errors='ignore'):
            t = l.split()
            if not t: on = dl = False if not on else on; continue
            if t[0] == 'obj_file': obj = t[1]
            elif t[0] in ('x_scale', 'y_scale', 'z_scale'): sc[t[0][0]] = (int(t[1]), int(t[2]), float(t[3]))
            elif t[0] == 'verts': on, dl = True, False
            elif t[0] == 'delete_verts': on, dl = False, True
            elif on and t[0].lstrip('-').isdigit():
                if len(t) == 1: v = int(t[0]); I.append((v, v, v)); Wt.append((1, 0, 0)); D.append((0, 0, 0))
                elif len(t) >= 9: I.append(tuple(int(x) for x in t[:3])); Wt.append(tuple(float(x) for x in t[3:6])); D.append(tuple(float(x) for x in t[6:9]))
            elif on and I: on = False
        s.I, s.Wt, s.D, s.sc = np.array(I), np.array(Wt), np.array(D), sc; V, T, F, G, g = [], [], [], [], 0; gn = {}
        for l in open(os.path.join(s.dir, obj), errors='ignore'):
            t = l.split()
            if not t: continue
            if t[0] == 'v': V.append([float(x) for x in t[1:4]])
            elif t[0] == 'vt': T.append([float(x) for x in t[1:3]])
            elif t[0] in ('g', 'o', 'usemtl') and len(t) > 1: g = gn.setdefault(t[1], len(gn))
            elif t[0] == 'f': q = [x.split('/') for x in t[1:]]; F.append(([int(x[0]) - 1 for x in q], [int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in q])); G.append(g)
        s.V0, s.T, s.faces, s.G = np.array(V), np.array(T) if T else np.zeros((1, 2)), F, np.array(G); assert len(s.I) == len(V), (len(s.I), len(V))
    def fit(s, V):
        k = np.ones(3) * 0.1
        for i, a in enumerate('xyz'):
            if a in s.sc: p, q, r = s.sc[a]; k[i] = abs(V[p, i] - V[q, i]) / r
        return (V[s.I] * s.Wt[..., None]).sum(1) + s.D * k
    def weights(s, W): w = np.clip((W[s.I] * s.Wt[..., None]).sum(1), 0, None); return w / np.maximum(w.sum(1, keepdims=True), 1e-9)
    def tris(s, keep=None):
        F, T, Q = [], [], []
        for i, (f, t) in enumerate(s.faces):
            if keep is not None and not keep[i]: continue
            for k in range(1, len(f) - 1): F.append((f[0], f[k], f[k + 1])); T.append((t[0], t[k], t[k + 1])); Q.append(i)
        return np.array(F, int), np.array(T, int), np.array(Q, int)
    def islands(s):
        """number of the texture island of every face"""
        import scipy.sparse as sp, scipy.sparse.csgraph as cg
        a, b = [], []
        for f, t in s.faces:
            for i in range(len(t)): a.append(t[i]); b.append(t[(i + 1) % len(t)])
        n = len(s.T); _, l = cg.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), (n, n)), False); return np.array([l[t[0]] for _, t in s.faces])
    def shells(s):
        """number of the connected piece of every face"""
        import scipy.sparse as sp, scipy.sparse.csgraph as cg
        a, b = [], []
        for f, t in s.faces:
            for i in range(len(f)): a.append(f[i]); b.append(f[(i + 1) % len(f)])
        n = len(s.V0); _, l = cg.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), (n, n)), False); return np.array([l[f[0]] for f, _ in s.faces])
