"""Small numpy mesh kit shared by every asset script.
A Mesh stores polygons with per-face material data so one asset can mix paint, steel, wood... in one draw call."""
import numpy as np, math

def srgb(h):
    """'#rrggbb' or tuple -> linear rgb."""
    if isinstance(h, str): h = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = np.asarray(h, float); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def to_srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def rotm(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])

# detail-texture layers of the shared "kit" material (see kit_textures.py)
LAYERS = ['smooth', 'paintworn', 'rust', 'galv', 'planks', 'grain', 'concrete', 'plastic', 'rubber', 'fabric', 'leather', 'brick', 'tar', 'corrugated', 'shingle', 'stone']
L = {n: i for i, n in enumerate(LAYERS)}

class Mat:
    def __init__(s, col, rough=0.6, metal=0.0, layer='smooth', emit=0.0, var=0.0, flag=0):
        s.flag = flag; s.col = srgb(col); s.rough = rough; s.metal = metal; s.layer = L[layer] if isinstance(layer, str) else layer; s.emit = emit; s.var = var

class Mesh:
    def __init__(s): s.v = []; s.n = 0; s.f = []; s.mat = []; s.smooth = []; s.tag = []; s._m = Mat('#888888'); s._t = ''; s._rng = np.random.default_rng(1); s.jit = []
    def use(s, mat, tag=None):
        s._m = mat
        if tag is not None: s._t = tag
        return s
    def add(s, verts, faces, smooth=False, mat=None, jitter=None):
        verts = np.asarray(verts, float).reshape(-1, 3); b = s.n; s.v.append(verts); s.n += len(verts); m = mat or s._m
        j = (1 + m.var * (s._rng.random() * 2 - 1)) if jitter is None else jitter
        for f in faces: s.f.append(tuple(int(i) + b for i in f)); s.mat.append(m); s.smooth.append(smooth); s.tag.append(s._t); s.jit.append(j)
        return s
    # -------------------------------------------------------- primitives
    def box(s, a, b, bevel=0.0, mat=None, R=None, at=None, seg=1, skip=''):
        """Axis box between corners a and b with chamfered edges; optional rotation R about its centre and offset."""
        a = np.minimum(a, b).astype(float) if False else np.asarray(a, float); b = np.asarray(b, float); lo = np.minimum(a, b); hi = np.maximum(a, b); c = (lo + hi) / 2; h = (hi - lo) / 2
        bv = min(bevel, h.min() * 0.95) if bevel else 0
        if not bv:
            sg = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); V = sg * h
            F = [f for f, k in zip([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'xXyYzZ') if k not in skip]
        else:
            V = []; idx = {}
            for x in (-1, 1):
                for y in (-1, 1):
                    for z in (-1, 1):
                        for k in range(3):
                            p = np.array([x * h[0], y * h[1], z * h[2]]); q = np.array([x, y, z]) * bv; q[k] = 0; p = p - q; idx[(x, y, z, k)] = len(V); V.append(p)
            F = []
            def order(fs, n):
                P = np.array([V[i] for i in fs]); cc = P.mean(0); u = P[0] - cc; u /= np.linalg.norm(u); w = np.cross(n, u); an = [math.atan2(np.dot(p - cc, w), np.dot(p - cc, u)) for p in P]
                return tuple(fs[i] for i in np.argsort(an))
            for k in range(3):
                for sgn in (-1, 1):
                    n = np.zeros(3); n[k] = sgn; o = [i for i in range(3) if i != k]
                    fs = []
                    for p in (-1, 1):
                        for q in (-1, 1):
                            t = [0, 0, 0]; t[k] = sgn; t[o[0]] = p; t[o[1]] = q; fs.append(idx[(*t, k)])
                    F.append(order(fs, n))
            for k in range(3):
                o = [i for i in range(3) if i != k]
                for p in (-1, 1):
                    for q in (-1, 1):
                        fs = []
                        for r in (-1, 1):
                            t = [0, 0, 0]; t[k] = r; t[o[0]] = p; t[o[1]] = q; fs += [idx[(*t, o[0])], idx[(*t, o[1])]]
                        n = np.zeros(3); n[o[0]] = p; n[o[1]] = q; F.append(order(fs, n / np.linalg.norm(n)))
            for x in (-1, 1):
                for y in (-1, 1):
                    for z in (-1, 1): F.append(order([idx[(x, y, z, k)] for k in range(3)], np.array([x, y, z]) / 3 ** 0.5))
            V = np.array(V)
        if R is not None: V = V @ np.asarray(R).T
        V = V + c
        if at is not None: V = V + np.asarray(at)
        return s.add(V, F, False, mat)
    def lathe(s, prof, n=24, axis='z', at=(0, 0, 0), mat=None, caps=True, smooth=True, R=None, arc=360, mats=None):
        """Revolve (radius, height) profile."""
        prof = np.asarray(prof, float); full = arc >= 360; m = n if full else n + 1; an = np.radians(np.linspace(0, arc, n + 1))[:m]
        V = np.stack([np.outer(np.cos(an), prof[:, 0]), np.outer(np.sin(an), prof[:, 0]), np.tile(prof[:, 1], (m, 1))], -1)
        if axis == 'x': V = V[..., [2, 0, 1]]
        elif axis == 'y': V = V[..., [1, 2, 0]]
        k = len(prof); V = V.reshape(-1, 3)
        if R is not None: V = V @ np.asarray(R).T
        base = s.n; first = True
        s.v.append(V + np.asarray(at, float)); s.n += len(V); s_m = mat or s._m
        for i in range(n):
            i2 = (i + 1) % m
            for j in range(k - 1):
                a, b, c, d = i * k + j, i2 * k + j, i2 * k + j + 1, i * k + j + 1
                if prof[j, 0] < 1e-6 and prof[j + 1, 0] < 1e-6: continue
                f = (a, b, c, d) if prof[j, 0] > 1e-6 and prof[j + 1, 0] > 1e-6 else ((a, b, c) if prof[j, 0] > 1e-6 and prof[j + 1, 0] < 1e-6 else (a, c, d))
                s.f.append(tuple(t + base for t in f)); s.mat.append(mats[j] if mats else s_m); s.smooth.append(smooth); s.tag.append(s._t); s.jit.append(1.0)
        if caps and full:
            for j, rev in ((0, True), (k - 1, False)):
                if prof[j, 0] > 1e-6:
                    ring = [i * k + j + base for i in range(n)]; s.f.append(tuple(ring[::-1] if rev else ring)); s.mat.append((mats[min(j, k - 2)] if mats else s_m)); s.smooth.append(False); s.tag.append(s._t); s.jit.append(1.0)
        return s
    def cyl(s, r, h, n=16, at=(0, 0, 0), axis='z', bevel=0.0, r2=None, mat=None, R=None, smooth=True):
        r2 = r if r2 is None else r2
        p = [(r, 0), (r2, h)] if not bevel else [(r - bevel, 0), (r, bevel), (r2, h - bevel), (r2 - bevel, h)]
        return s.lathe(p, n, axis, at, mat, R=R, smooth=smooth)
    def sphere(s, r, n=16, at=(0, 0, 0), sc=(1, 1, 1), mat=None, half=False):
        a = np.linspace(0 if half else -90, 90, n // 2 + 1); p = np.stack([r * np.cos(np.radians(a)), r * np.sin(np.radians(a))], -1); p[-1, 0] = 0
        if not half: p[0, 0] = 0
        b = s.n; s.lathe(p, n, 'z', (0, 0, 0), mat, caps=half); s.v[-1] = s.v[-1] * np.asarray(sc) + np.asarray(at); return s
    def tube(s, path, r, n=8, mat=None, caps=True, closed=False, up=(0, 0, 1), sect=None):
        """Sweep a circle (or 2D section) along a polyline; r may be per-point."""
        P = np.asarray(path, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); T = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.asarray(up, float); u = u - T[0] * np.dot(u, T[0])
        if np.linalg.norm(u) < 1e-3: u = np.array([1., 0, 0]) - T[0] * T[0][0]
        u /= np.linalg.norm(u); V = []
        an = np.linspace(0, 2 * np.pi, n, endpoint=False); S = np.stack([np.cos(an), np.sin(an)], -1) if sect is None else np.asarray(sect, float); n = len(S)
        for i in range(m):
            u = u - T[i] * np.dot(u, T[i]); u /= max(np.linalg.norm(u), 1e-9); w = np.cross(T[i], u); V.append(P[i] + r[i] * (S[:, :1] * u + S[:, 1:] * w))
        F = []; mm = m if closed else m - 1
        for i in range(mm):
            i2 = (i + 1) % m
            for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, i2 * n + (j + 1) % n, i2 * n + j))
        s.add(np.vstack(V), F, sect is None, mat)
        if caps and not closed: b = s.n - m * n; s.f += [tuple(b + j for j in range(n))[::-1], tuple(b + (m - 1) * n + j for j in range(n))]; s.mat += [mat or s._m] * 2; s.smooth += [False] * 2; s.tag += [s._t] * 2; s.jit += [1.0] * 2
        return s
    def prism(s, poly, h, axis='z', at=(0, 0, 0), mat=None, bevel=0.0, R=None, smooth=False):
        """Extrude a simple 2D polygon (ccw) by h; caps are ear-clipped when concave."""
        import mapbox_earcut as ec
        P = np.asarray(poly, float); area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
        if area < 0: P = P[::-1]
        n = len(P); rings = [(P, 0), (P, h)]
        if bevel:
            import shapely.geometry as sg
            d1 = np.roll(P, -1, 0) - P; d1 /= np.linalg.norm(d1, axis=1, keepdims=True); d0 = np.roll(d1, 1, 0); nrm = np.stack([-(d0[:, 1] + d1[:, 1]), d0[:, 0] + d1[:, 0]], -1); nrm /= np.maximum(1 + np.sum(d0 * d1, 1, keepdims=True), 0.3); I = P + nrm * bevel; rings = [(I, 0), (P, bevel), (P, h - bevel), (I, h)]
        V = np.vstack([np.column_stack([q, np.full(n, z)]) for q, z in rings]); F = []
        for k in range(len(rings) - 1):
            for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        tri = ec.triangulate_float64(rings[0][0], np.array([n], dtype=np.uint32)).reshape(-1, 3); t0 = rings[0][0]
        for a, b, c in tri:
            if np.cross(np.append(t0[b] - t0[a], 0), np.append(t0[c] - t0[a], 0))[2] < 0: b, c = c, b
            F.append((a, c, b)); o = (len(rings) - 1) * n; F.append((o + a, o + b, o + c))
        if axis == 'x': V = V[:, [2, 0, 1]]
        elif axis == 'y': V = np.stack([V[:, 0], V[:, 2], V[:, 1]], -1); F = [f[::-1] for f in F]
        if R is not None: V = V @ np.asarray(R).T
        return s.add(V + np.asarray(at, float), F, smooth, mat)
    def quad(s, a, b, c, d, mat=None): return s.add([a, b, c, d], [(0, 1, 2, 3)], False, mat)
    # -------------------------------------------------------- editing
    def verts(s): return np.vstack(s.v) if s.v else np.zeros((0, 3))
    def xform(s, R=None, t=None, sc=None):
        V = s.verts()
        if sc is not None: V = V * np.asarray(sc)
        if R is not None: V = V @ np.asarray(R).T
        if t is not None: V = V + np.asarray(t)
        s.v = [V]; 
        if sc is not None and np.prod(np.broadcast_to(sc, 3)) < 0: s.f = [f[::-1] for f in s.f]
        return s
    def merge(s, o, R=None, t=None, sc=None):
        V = o.verts()
        if sc is not None: V = V * np.asarray(sc)
        if R is not None: V = V @ np.asarray(R).T
        if t is not None: V = V + np.asarray(t)
        flip = sc is not None and np.prod(np.broadcast_to(sc, 3)) < 0; b = s.n; s.v.append(V); s.n += len(V)
        s.f += [tuple(i + b for i in (f[::-1] if flip else f)) for f in o.f]; s.mat += o.mat; s.smooth += o.smooth; s.tag += o.tag; s.jit += o.jit; return s
    def copy(s): m = Mesh(); return m.merge(s)
    def tris(s): return sum(len(f) - 2 for f in s.f)

def to_blender(M, name, link=True, colors=True):
    """Create a Blender object; face attributes carry albedo/rough/metal/layer for baking."""
    import bpy
    V = M.verts(); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], M.f); me.update()
    if colors:
        nf = len(M.f); col = np.ones((nf, 4)); prm = np.zeros((nf, 4))
        for i, (m, j) in enumerate(zip(M.mat, M.jit)): col[i, :3] = np.clip(m.col * j, 0, 1); prm[i] = (m.rough, m.metal, m.layer / 32, m.emit)
        for nm, arr in (('Col', col), ('Prm', prm)):
            a = me.attributes.new(nm, 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', arr.ravel().astype('f'))
    me.polygons.foreach_set('use_smooth', np.array(M.smooth, bool)); ob = bpy.data.objects.new(name, me)
    if link: bpy.context.scene.collection.objects.link(ob)
    return ob
