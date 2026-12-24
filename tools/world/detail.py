"""How much each piece of a mesh shows from a distance: triangles are grouped into patches (joined faces that turn by less than 60 degrees) and
every patch gets a size in metres: its length, or four times its width when it is long and thin. Small sizes are left out of distant detail levels."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def sizes(P, I):
    """size in metres for every triangle of a mesh given by positions and indices"""
    if not len(I): return np.zeros(0)
    q = np.round(P * 500.0).astype('i8'); _, w = np.unique(q, axis=0, return_inverse=True); w = w.reshape(-1); T = w[I]
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; g = np.cross(b - a, c - a); ar2 = np.linalg.norm(g, axis=1); n = g / np.maximum(ar2, 1e-12)[:, None]; ar = ar2 * 0.5; m = len(I)
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E.sort(1); t = np.tile(np.arange(m), 3); k = E[:, 0] * (w.max() + 1) + E[:, 1]; o = np.argsort(k, kind='stable'); k, t = k[o], t[o]
    # neighbours along an edge: every triangle on it is linked with the next one in the list
    same = k[1:] == k[:-1]; i, j = t[:-1][same], t[1:][same]; ok = np.einsum('ij,ij->i', n[i], n[j]) > 0.5; i, j = i[ok], j[ok]
    _, lab = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (m, m)), directed=False); N = lab.max() + 1
    lo = np.full((N, 3), 1e9); hi = np.full((N, 3), -1e9)
    for v in (a, b, c): np.minimum.at(lo, lab, v); np.maximum.at(hi, lab, v)
    A = np.bincount(lab, ar, N); f = np.linalg.norm(np.stack([np.bincount(lab, ar * n[:, d], N) for d in range(3)], 1), axis=1) / np.maximum(A, 1e-12); L = np.maximum(np.linalg.norm(hi - lo, axis=1), 1e-6)
    return np.minimum(L, 4.0 * A / L * (f + (1 - f) / np.pi))[lab]
LEVELS = [(0.3, 0.16), (0.6, 0.32), (1.2, 0.65), (2.4, 1.3)]     # pieces below the first number go once the second one is under the engine's pixel limit
SHADE = [0.8, 1.2, 1.6, 2.4, 4.0]                               # the same steps for the shadow shape, starting with the closest
def quarters(a):
    """arrays of one 192 m cell -> up to four pieces of 96 m, each with index lists for its detail levels (L) and for its shadow (S)"""
    P, I = a['P'], a['I']; z = sizes(P, I); m = P[I].mean(1); q = (m[:, 0] > 0).astype(int) + 2 * (m[:, 2] > 0); out = []
    for k in range(4):
        J = I[q == k]; s = z[q == k]
        if not len(J): continue
        u, w = np.unique(J, return_inverse=True); J = w.reshape(-1, 3).astype('i4'); r = {n: a[n][u] for n in 'PNUVC'}; r['I'] = J
        r['L'] = [(key, J[s >= e]) for e, key in LEVELS]; r['S'] = [J[s >= e] for e in SHADE]
        r['L'] = [(key, l if len(l) else J[:1]) for key, l in r['L']]; r['S'] = [l if len(l) else J[:1] for l in r['S']]; out.append(r)
    return out
if __name__ == '__main__':
    import sys, struct, json, time
    for f in sys.argv[1:]:
        b = open(f'/home/user/saltline/build/world/cells/{f}.bin', 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); s = h['s']['trim']; g = lambda r, t: np.frombuffer(b, t, r[1] // 4, 8 + n + r[0]); P = g(s['P'], '<f4').reshape(-1, 3); I = g(s['I'], '<i4').reshape(-1, 3); t0 = time.time(); z = sizes(P, I); print(f, len(I), 'tris; left at sizes', {e: int((z >= e).sum()) for e in (0.08, 0.15, 0.25, 0.4, 0.6, 1.0, 1.6, 2.5, 4)}, round(time.time() - t0, 2), 's')
