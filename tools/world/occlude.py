"""What hides what: every closed part of a building and the shape of the land, as one coarse set of triangles for the engine's occlusion culling. It must never stick out of what is really drawn."""
import numpy as np, shapely.geometry as sg, mapbox_earcut as ec
from shapely.ops import unary_union
def tri(g):
    rs = [np.array(g.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in g.interiors]; V = np.vstack(rs); return rs, V, ec.triangulate_float64(V, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3)
class Set:
    def __init__(s): s.v = []; s.i = []; s.n = 0
    def add(s, V, I): s.v.append(np.asarray(V, 'f4')); s.i.append(np.asarray(I, 'i4') + s.n); s.n += len(s.v[-1])
    def prism(s, g, y0, y1, bottom):
        rs, V, T = tri(g); n = len(V); lo = np.column_stack([V[:, 0], np.full(n, y0), V[:, 1]]); hi = lo.copy(); hi[:, 1] = y1; I = []; o = 0
        for r in rs: m = len(r); I += [t for k in range(m) for t in ((o + k, o + (k + 1) % m, n + o + (k + 1) % m), (o + k, n + o + (k + 1) % m, n + o + k))]; o += m
        s.add(np.vstack([lo, hi]), np.vstack([np.array(I), T + n] + ([T] if bottom else [])))
def parts(g, least): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > least]
def build(outs, HF, x0, z0, step, far=96.0, log=True):
    """outs = everything that wrote buildings; HF = heights of the land, one row per z"""
    S = Set(); cnt = [0, 0, 0]
    for o in outs:
        for P, y0, y1, holes, under in o.occ:
            if len(P) < 3: continue
            g = sg.Polygon(P)
            if not g.is_valid: g = g.buffer(0)
            if g.is_empty or g.area < 20 or y1 - y0 < 3.0: cnt[1] += 1; continue
            if holes: g = g.difference(unary_union(holes)); cnt[2] += len(holes)
            for q in parts(g, 6.0):
                q2 = q.simplify(0.06); q = q2 if q2.is_valid and q2.geom_type == 'Polygon' and len(q2.exterior.coords) > 3 else q; S.prism(sg.polygon.orient(q), y0, y1, under); cnt[0] += 1
    nb = sum(len(i) for i in S.i)
    # the land: a wide net that everywhere lies below the ground
    k = int(round(far / step)); n = (HF.shape[0] - 1) // k; lo = np.full((n + 1, n + 1), 1e9)
    from scipy import ndimage as ndi
    m = ndi.minimum_filter(HF, 2 * k + 1)[::k, ::k][:n + 1, :n + 1] - 0.8; X, Z = np.meshgrid(x0 + far * np.arange(n + 1), z0 + far * np.arange(n + 1)); V = np.stack([X, m, Z], -1).reshape(-1, 3); a = (np.arange(n)[:, None] * (n + 1) + np.arange(n)).reshape(-1)
    dry = np.maximum(np.maximum(m[:-1, :-1], m[1:, :-1]), np.maximum(m[:-1, 1:], m[1:, 1:])).reshape(-1) > -1.0; a = a[dry]; S.add(V, np.concatenate([np.stack([a, a + 1, a + n + 1], -1), np.stack([a + 1, a + n + 2, a + n + 1], -1)]))
    V, I = np.vstack(S.v), np.vstack(S.i); u, w = np.unique(I, return_inverse=True); V, I = V[u], w.reshape(-1, 3).astype('i4')
    if log: print('occluders: parts', cnt[0], ' left out', cnt[1], ' rooms cut out', cnt[2], ' building tris', nb, ' land tris', len(I) - nb, ' verts', len(V), flush=True)
    return V.astype('<f4'), I.astype('<i4')
