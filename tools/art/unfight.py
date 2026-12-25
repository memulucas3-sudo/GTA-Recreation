"""Two faces in the same plane flicker against each other. This finds them in any triangle list and lifts the smaller one a hair's breadth."""
import numpy as np, shapely
def _comps(n, a, b):                                  # connected parts by repeated minimum
    lab = np.arange(n)
    while True:
        m = np.minimum(lab[a], lab[b]); new = lab.copy(); np.minimum.at(new, a, m); np.minimum.at(new, b, m); new = new[new]
        if (new == lab).all(): return lab
        lab = new
def unfight(P, N, I, step=0.0012, least=2e-4, near=0.0007, most=6):
    """P positions, N corner normals, I triangles (n x 3). Returns the moved positions and the number of faces that were lifted."""
    P = np.array(P, float); N = np.asarray(N, float); I = np.asarray(I).reshape(-1, 3).astype(np.int64); T = P[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(g, axis=1); ok = np.flatnonzero(ln > 1e-10)
    if len(ok) < 2: return P, 0
    g = g[ok] / ln[ok][:, None]; ar = ln[ok] / 2; g *= np.where(np.einsum('ij,ij->i', g, N[I[ok]].sum(1)) < 0, -1.0, 1.0)[:, None]; d = np.einsum('ij,ij->i', T[ok].mean(1), g)
    k = np.round(g * 60 + 0.137).astype(np.int64); _, dirn = np.unique(k, axis=0, return_inverse=True); dirn = dirn.ravel(); o = np.lexsort((d, dirn)); cut = np.flatnonzero((np.diff(dirn[o]) != 0) | (np.diff(d[o]) > near)) + 1; lifted = 0; mv = np.zeros_like(P); cn = np.zeros(len(P))
    for G in np.split(o, cut):
        if len(G) < 2: continue
        n = g[G].mean(0); n /= np.linalg.norm(n); u = np.cross(n, [0, 1.0, 0] if abs(n[1]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); t = T[ok[G]]; Q = np.stack([t @ u, t @ v], -1)
        A = shapely.buffer(shapely.polygons(np.concatenate([Q, Q[:, :1]], 1)), -0.0006); i, j = shapely.STRtree(A).query(A, predicate='intersects'); w = i < j; i, j = i[w], j[w]
        if not len(i): continue
        w = shapely.area(shapely.intersection(A[i], A[j])) > least; i, j = i[w], j[w]
        if not len(i): continue
        F = I[ok[G]]; vs, inv = np.unique(F, return_inverse=True); inv = inv.reshape(-1, 3); q = np.round(P[vs] / 1e-4).astype(np.int64); _, loc = np.unique(q, axis=0, return_inverse=True); loc = loc.ravel()      # triangles that share an edge are one face, unless they lie over each other
        e = np.concatenate([np.sort(loc[inv[:, [a, b]]], 1) for a, b in ((0, 1), (1, 2), (2, 0))]); who = np.tile(np.arange(len(G)), 3); eo = np.lexsort((e[:, 1], e[:, 0])); same = (np.diff(e[eo], axis=0) == 0).all(1); a, b = who[eo][:-1][same], who[eo][1:][same]; bad = {(x, y) for x, y in zip(i, j)}; keep = np.array([(min(x, y), max(x, y)) not in bad for x, y in zip(a, b)], bool) if len(a) else np.zeros(0, bool)
        c = _comps(len(G), a[keep], b[keep]) if keep.any() else np.arange(len(G)); size = np.bincount(c, ar[G], len(G)); over = {}
        for x, y in zip(c[i], c[j]):
            if x == y: continue
            big, small = (x, y) if (size[x], -x) > (size[y], -y) else (y, x); over.setdefault(small, set()).add(big)
        lev = {}
        for s in sorted(over, key=lambda s: (-size[s], s)): lev[s] = min(most, 1 + max(lev.get(b_, 0) for b_ in over[s]))
        for s, l in lev.items(): vv = np.unique(F[c == s]); mv[vv] += n * step * l; cn[vv] += 1; lifted += 1
    return P + mv / np.maximum(cn, 1)[:, None], lifted
def settle(P, N, I, step=0.0012, least=2e-4, times=4):
    """Repeats until nothing lies on anything else (what was lifted may land in the plane of a third face)"""
    n = 0
    for k in range(times):
        P, c = unfight(P, N, I, step * (1 + 0.37 * k), least); n += c
        if not c: break
    return P, n
if __name__ == '__main__':                          # a small self-check: a plate on a table, two crossing plates
    q = lambda x0, z0, x1, z1, y=0.0: [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    P = np.array(q(0, 0, 4, 4) + q(1, 1, 2, 2) + q(1.5, 1.5, 3, 3) + q(5, 0, 6, 1), float); I = np.array([(0, 1, 2), (0, 2, 3)]); I = np.concatenate([I + 4 * k for k in range(4)]); R, n = unfight(P, np.tile([0, 1.0, 0], (16, 1)), I); print(n, R[:, 1].round(4))
