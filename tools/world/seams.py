"""Finds and closes cracks between ground patches. Every free edge of a patch is followed; where the neighbouring surface lies lower
and nothing stands in between, a small vertical face is wanted there."""
import numpy as np, math
def free_edges(P, I):
    """Edges used by one triangle only (vertices joined by position): (a, b, triangle) as they run round the triangle."""
    k = np.round(P * 500).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.reshape(-1); J = inv[I]; e = np.vstack([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]); raw = np.vstack([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); tri = np.tile(np.arange(len(I)), 3); s = np.sort(e, 1); u, ix, cnt = np.unique(s, axis=0, return_inverse=True, return_counts=True); one = cnt[ix.reshape(-1)] == 1; one &= e[:, 0] != e[:, 1]
    return raw[one, 0], raw[one, 1], tri[one]
class Scene:
    """Everything solid that the player can see round one cell, with one-sided rays (backs of faces are looked through, as in the game)."""
    def __init__(s, parts):
        import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
        c = 0; Ps, Is = [], []
        for P, I in parts: Ps.append(P); Is.append(I + c); c += len(P)
        s.P, s.I = np.vstack(Ps), np.vstack(Is); s.R = RayMeshIntersector(trimesh.Trimesh(s.P, s.I, process=False, validate=False)); n = np.cross(s.P[s.I[:, 1]] - s.P[s.I[:, 0]], s.P[s.I[:, 2]] - s.P[s.I[:, 0]]); s.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    def cast(s, o, d):
        """distance to the first face seen from its front (inf = none) and its index"""
        o = np.array(o, float); d = np.asarray(d, float); t = np.full(len(o), np.inf); f = np.full(len(o), -1); live = np.arange(len(o)); went = np.zeros(len(o))
        for _ in range(8):
            if not len(live): break
            loc, ir, it = s.R.intersects_location(o[live] + d[live] * went[live, None], d[live], multiple_hits=False); g = live[ir]; dist = went[g] + np.linalg.norm(loc - (o[g] + d[g] * went[g, None]), axis=1); vis = np.einsum('ij,ij->i', s.n[it], d[g]) > 0; t[g[vis]] = dist[vis]; f[g[vis]] = it[vis]; went[g[~vis]] = dist[~vis] + 0.002; live = g[~vis]
        return t, f
    def blocked(s, o, d, l):
        loc, ir, _ = s.R.intersects_location(o, d, multiple_hits=False); r = np.zeros(len(o), bool); r[ir] = np.linalg.norm(loc - o[ir], axis=1) < l[ir] - 0.05; return r
def cracks(P, I, sc, step=1.0, eps=0.012, upmost=0.35, cap=4.0):
    """Open steps along the free edges of the patch mesh (P, I) inside the scene sc. Returns a list of (a, b, triangle, ya, yb): faces to hang from edge a-b down to those heights."""
    a, b, tr = free_edges(P, I); A, B = P[a].astype(float), P[b].astype(float); C = P[I[tr]].mean(1); d = B - A; L = np.hypot(d[:, 0], d[:, 2]); up = np.abs(np.cross(P[I[tr][:, 1]] - P[I[tr][:, 0]], P[I[tr][:, 2]] - P[I[tr][:, 0]])); flat_ = up[:, 1] > 0.6 * np.linalg.norm(up, axis=1); ok = (L > 0.02) & flat_; A, B, C, d, L, tr = A[ok], B[ok], C[ok], d[ok], L[ok], tr[ok]
    o = np.stack([-d[:, 2], np.zeros(len(d)), d[:, 0]], 1) / L[:, None]; o *= np.where(np.einsum('ij,ij->i', o, C - A) > 0, -1, 1)[:, None]; n = np.maximum(1, np.ceil(L / step)).astype(int); e = np.repeat(np.arange(len(L)), n); k = np.concatenate([np.arange(q) for q in n]) if len(n) else np.zeros(0, int); t0, t1 = k / n[e], (k + 1) / n[e]
    if not len(e): return []
    drop = []; pts = []
    for t in (t0 * 0.98 + t1 * 0.02, (t0 + t1) / 2, t0 * 0.02 + t1 * 0.98):
        p = A[e] + d[e] * t[:, None]; q = p + o[e] * 0.03; t_, _ = sc.cast(q + (0, upmost, 0), np.tile((0, -1.0, 0), (len(q), 1))); drop.append(np.where(np.isfinite(t_), t_ - upmost, 1.2)); pts.append(p)
    drop = np.stack(drop, 1); worst = drop.max(1); w = np.flatnonzero(worst > eps)
    if not len(w): return []
    j = drop[w].argmax(1); p = np.stack(pts, 1)[w, j]; g = np.minimum(worst[w], cap); open_ = np.zeros(len(w), bool)
    seen = np.zeros(len(w), bool); s0 = p + o[e[w]] * 0.03 + (0, 0.04, 0)                              # can somebody standing on the patch look into it at all?
    for r_ in (1.1, 2.6, 6.0):
        v = -o[e[w]] * r_ + (0, 1.6, 0); l_ = np.linalg.norm(v, axis=1); seen |= ~sc.blocked(s0, v / l_[:, None], l_)
    for fr in (0.12, 0.5, 0.9):                                # look at the step from outside: does anything stand there?
        s0 = p + o[e[w]] * 0.22 - np.stack([np.zeros(len(w)), g * fr, np.zeros(len(w))], 1); t_, _ = sc.cast(s0, -o[e[w]]); open_ |= t_ > 0.30
    r = []
    for q in np.flatnonzero(open_ & seen): i = w[q]; m = e[i]; r.append((A[m] + d[m] * t0[i], A[m] + d[m] * t1[i], int(tr[m]), float(min(max(drop[i, 0], drop[i, 1], 0), cap)), float(min(max(drop[i, 2], drop[i, 1], 0), cap)), o[m]))
    return r
def runs(cr, over=0.05, deepest=4.0):
    """Joins the pieces of one edge to a single face: (a, b, triangle, depth, outward)."""
    r = []
    for a, b, t, ga, gb, o in cr:
        g = min(max(ga, gb) + over, deepest)
        if r and r[-1][2] == t and np.abs(r[-1][1] - a).max() < 1e-4: r[-1][1] = b; r[-1][3] = max(r[-1][3], g)
        else: r.append([a, b, t, g, o])
    return r
if __name__ == '__main__':
    import sys, os, time; from multiprocessing import Pool; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gaps; W = gaps.W
    def parts(i, j):
        r = []
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                q = gaps.cellmesh(i + a, j + b)
                if q: r.append((q[0], q[1]))
        return r
    def one(ij):
        q = gaps.cellmesh(*ij)
        if not q: return ij, []
        g = np.isin(q[2], (0,)); 
        if not g.any(): return ij, []
        return ij, cracks(q[0], q[1][g], Scene(parts(*ij)))
    t = time.time(); only = [tuple(map(int, a.split(','))) for a in sys.argv[1:]] or [(i, j) for i in range(16) for j in range(16)]; tot = 0; big = []; ln = 0
    with Pool(int(os.environ.get('NP', 3))) as pool:
        for ij, r in pool.imap_unordered(one, only):
            for a, b, _, ga, gb, _o in r: l = np.hypot(*(b - a)[[0, 2]]); tot += l * (ga + gb) / 2; ln += l; big.append((l * (ga + gb) / 2, (a + b) / 2, max(ga, gb), l))
    print('open steps', len(big), 'length', round(ln), 'm  area', round(tot, 1), 'm2 ', round(time.time() - t, 1), 's'); H = [b[2] for b in big]; print('height quantiles', [round(float(v), 3) for v in np.quantile(H, [0.1, 0.5, 0.9, 0.99, 1])] if H else '')
    C = {}
    for ar, p, h, l in big: c = C.setdefault((round(p[0] / 24), round(p[2] / 24)), [0, 0, 0, None]); c[0] += ar; c[1] += l; c[2] = max(c[2], h); c[3] = p
    for ar, l, h, p in sorted(C.values(), key=lambda q: -q[0])[:int(os.environ.get('TOP', 25))]: print(f'{ar:7.2f} m2  {l:6.1f} m  max {h:.2f}  near {p[0]:.0f} {p[1]:.1f} {p[2]:.0f}')
