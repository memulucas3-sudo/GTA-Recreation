"""Garment engine: pattern shaped on the clothing proxy -> cloth simulation -> light mesh + baked folds, seams and prints."""
from heads import *
import folds
from PIL import ImageDraw, ImageFont, ImageFilter
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from collections import Counter, defaultdict
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
lerp = lambda a, b, t: a + (b - a) * t
TF, _ = H.tris(BG['helper-tights'])
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
class Body:
    """Measurements of a reference body used to lay out garments."""
    def __init__(s, sex):
        s.sex = sex; s.V = V = REF[int(sex > 0.5)](); s.W = H.weights(); J = lambda n: H.joint(V, 'joint-' + n); s.sh, s.el, s.wr = J('l-shoulder'), J('l-elbow'), J('l-hand'); s.hip, s.kn, s.an = J('l-upper-leg'), J('l-knee'), J('l-ankle'); s.neck = J('neck'); s.l1 = np.linalg.norm(s.el - s.sh); s.l2 = np.linalg.norm(s.wr - s.el); s.arm = s.l1 + s.l2
        t = np.unique(TF); P = V[t]; aw = s.W[t][:, [BI[k + '_' + q] for k in ('uarm', 'farm', 'hand') for q in 'lr']].sum(1); lw = s.W[t][:, [BI[k + '_' + q] for k in ('thigh', 'calf', 'foot', 'toe') for q in 'lr']].sum(1); tor = P[(aw < 0.3)]; ys = np.linspace(0.75, 1.62, 60); s.ys = ys; A, B, Z0 = [], [], []
        for y in ys: q = tor[np.abs(tor[:, 1] - y) < 0.030]; A.append(np.abs(q[:, 0]).max() if len(q) else 0.1); B.append(np.ptp(q[:, 2]) / 2 if len(q) else 0.1); Z0.append((q[:, 2].max() + q[:, 2].min()) / 2 if len(q) else 0)
        g = lambda a: gaussian_filter(np.array(a), 2.0); s.a, s.b, s.z0 = g(A), g(B), g(Z0); s.crotch = s.hip[1] - 0.105; L = P[(P[:, 0] > 0.0) & (P[:, 1] < s.crotch - 0.02) & (P[:, 1] > 0.10)]; ly = np.linspace(0.10, s.crotch - 0.03, 40); s.ly = ly; X, Zz, R = [], [], []
        for y in ly: q = L[np.abs(L[:, 1] - y) < 0.03]; X.append((q[:, 0].max() + q[:, 0].min()) / 2); Zz.append((q[:, 2].max() + q[:, 2].min()) / 2); R.append((np.ptp(q[:, 0]) + np.ptp(q[:, 2])) / 4)
        s.lx, s.lz, s.lr = g(X), g(Zz), g(R); s.col = BVHTree.FromPolygons(V.tolist(), TF.tolist())
    def arm_at(s, P):
        """-> metres along the arm from the shoulder, angle round it (0 outside/top, + towards the front), radial vector"""
        M = P * [1, 1, 1]; M[:, 0] = np.abs(M[:, 0]); d1, d2 = nz(s.el - s.sh), nz(s.wr - s.el); t1 = (M - s.sh) @ d1; t2 = (M - s.el) @ d2; pl = nz(d1 + d2); second = (M - s.el) @ pl > 0; t = np.where(second, s.l1 + t2, t1); C = np.where(second[:, None], s.el + np.outer(t2, d2), s.sh + np.outer(t1, d1)); k = sm(-0.07, 0.07, (M - s.el) @ pl)[:, None]; ax = nz(d1 * (1 - k) + d2 * k); r = M - C; r = r - ax * (r * ax).sum(1, keepdims=True); out = np.array([0.80, 0.60, 0.0]); e1 = nz(out - ax * (ax @ out)[:, None]); e2 = np.cross(ax, e1); e2 *= np.sign(e2[:, 2:3]); return t, np.arctan2((r * e2).sum(1), (r * e1).sum(1)), r, C, ax
    def torso_at(s, P):
        a, b, z = np.interp(P[:, 1], s.ys, s.a), np.interp(P[:, 1], s.ys, s.b), np.interp(P[:, 1], s.ys, s.z0); return np.arctan2(P[:, 0] / a, (P[:, 2] - z) / b), np.hypot(P[:, 0] / a, (P[:, 2] - z) / b)
    def leg_at(s, P):
        x = np.abs(P[:, 0]); y = P[:, 1]; k = sm(s.crotch - 0.10, s.crotch + 0.04, y); cx = np.interp(y, s.ly, s.lx) * (1 - k) + 0.075 * k; cz = np.interp(y, s.ly, s.lz) * (1 - k) + np.interp(y, s.ys, s.z0) * k; return np.arctan2(x - cx, P[:, 2] - cz), cx, cz
@functools.lru_cache(None)
def body_(sex): return Body(sex)
def subdiv(F, n):
    """Midpoint subdivision -> weights matrix as (parent a, parent b) list, faces, face parents"""
    E = {}; o = []; G = []; 
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: E[k] = n + len(o); o.append(k)
        return E[k]
    for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); G += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
    return np.array(o), np.array(G)
def smooth(P, F, it, lam=0.5, fix=None):
    n = len(P); import scipy.sparse as sp; e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); b = border(F, n); P = P.copy()
    for _ in range(it):
        Q = A @ P / d[:, None]; 
        if fix is not None: Q[fix] = P[fix]
        Q[b] = P[b]; P = P + (Q - P) * lam
    return P
def fill(P, F, it):
    """Cloth spans hollows: move vertices outwards (never inwards) until the surface has no dents."""
    P = P.copy(); b = border(F, len(P))
    for i in range(it):
        if i % 4 == 0: N = H.vnormals(P, F)
        d = ((smooth(P, F, 1, 1.0) - P) * N).sum(1); d[b] = 0; P += N * np.clip(d, 0, None)[:, None]
    return P
def relax(D, F, it, lam=0.55):
    """Laplacian smoothing of any per-vertex value; open edges are smoothed along themselves, so hems come out straight"""
    import scipy.sparse as sp; n = len(D); e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); m = np.zeros(n, bool); m[u[c == 1].ravel()] = True; k = (c == 1) | ~(m[u[:, 0]] | m[u[:, 1]]); one = ~k & (m[u[:, 0]] ^ m[u[:, 1]]); I = [np.r_[u[k, 0], u[k, 1]]]; J = [np.r_[u[k, 1], u[k, 0]]]; q = u[one]; sw = m[q[:, 0]]; I.append(np.where(sw, q[:, 1], q[:, 0])); J.append(np.where(sw, q[:, 0], q[:, 1])); I, J = np.concatenate(I), np.concatenate(J); A = sp.coo_matrix((np.ones(len(I)), (I, J)), (n, n)).tocsr(); d = np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9)[:, None]; D = D.astype(float).copy(); has = d[:, 0] > 0.5
    for _ in range(it): Q = A @ D / d; D[has] += (Q[has] - D[has]) * lam
    return D
def border(F, n):
    e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); m = np.zeros(n, bool); m[u[c == 1].ravel()] = True; return m
def loops(F):
    """Ordered open boundary loops."""
    D_ = {}; E = Counter()
    for a, b, c in F:
        for e in ((a, b), (b, c), (c, a)): E[e] += 1
    for a, b in E:
        if (b, a) not in E: D_[a] = b
    out = []
    while D_:
        s = next(iter(D_)); l = [s]; n = D_.pop(s)
        while n != s and n in D_: l.append(n); n = D_.pop(n)
        out.append(l)
    return out
def simulate(P, F, col, pin, frames=28, extra=0.0, rest=None, stiff=12.0, bend=1.0, mass=0.25, grav=1.0, thick=0.004, press=0.0, quality=5, damp=3.0):
    """Blender cloth. P,F garment; col [(V,F)] colliders; pin 0..1 per vertex."""
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.gravity = (0, 0, -9.81 * grav); S.render.fps = 24; up = lambda V: np.column_stack([V[:, 0], -V[:, 2], V[:, 1]])
    def ob(n, V, F): m = bpy.data.meshes.new(n); m.from_pydata(up(V).tolist(), [], F.tolist()); m.update(); o = bpy.data.objects.new(n, m); S.collection.objects.link(o); return o
    for i, (V, G) in enumerate(col): c = ob(f'c{i}', V, G); c.modifiers.new('C', 'COLLISION'); c.collision.thickness_outer = thick; c.collision.thickness_inner = 0.02; c.collision.cloth_friction = 6
    o = ob('g', P, F); g = o.vertex_groups.new(name='pin')
    for w in np.unique(np.round(pin, 2)):
        if w > 0: g.add(np.nonzero(np.round(pin, 2) == w)[0].tolist(), float(w), 'REPLACE')
    if rest is not None: o.shape_key_add(name='b'); q = o.shape_key_add(name='rest'); q.data.foreach_set('co', up(rest).ravel()); q.value = 0.0
    m = o.modifiers.new('K', 'CLOTH'); k = m.settings; k.quality = quality; k.mass = mass; k.tension_stiffness = stiff; k.compression_stiffness = stiff * 0.8; k.shear_stiffness = stiff * 0.45; k.bending_stiffness = bend; k.tension_damping = damp; k.compression_damping = damp; k.air_damping = 1.5; k.vertex_group_mass = 'pin'; k.pin_stiffness = 1.0; k.shrink_min = -extra; k.rest_shape_key = o.data.shape_keys.key_blocks['rest'] if rest is not None else None; k.time_scale = 1.0; m.collision_settings.distance_min = 0.003; m.collision_settings.collision_quality = 3; m.collision_settings.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    if press: k.use_pressure = True; k.uniform_pressure_force = press
    for f in range(1, frames + 1): S.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3).astype(float); return np.column_stack([q[:, 0], q[:, 2], -q[:, 1]])

def clip(P, F, W, f, snap=0.33):
    """Keep where f >= 0, with a clean cut edge. Vertices close to the line slide onto it, the rest of the crossing triangles are split."""
    P, W, f = P.copy(), W.copy(), f.copy(); e = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); a, b = e[:, 0], e[:, 1]; c = (f[a] > 0) != (f[b] > 0); a, b = a[c], b[c]; t = f[a] / (f[a] - f[b]); best = {}
    for i, j, u in zip(a, b, t):
        for v, o, q in ((i, j, u), (j, i, 1 - u)):
            if q < snap and q < best.get(v, (9,))[0]: best[v] = (q, o)
    P0, W0 = P.copy(), W.copy()
    for v, (q, o) in best.items(): P[v] = P0[v] * (1 - q) + P0[o] * q; W[v] = W0[v] * (1 - q) + W0[o] * q; f[v] = 0
    pts, ws, key, out = [P], [W], {}, []; n = len(P)
    def cut(i, j):
        k = (min(i, j), max(i, j))
        if k not in key: u = f[k[0]] / (f[k[0]] - f[k[1]]); key[k] = n + len(key); pts.append((P[k[0]] * (1 - u) + P[k[1]] * u)[None]); ws.append((W[k[0]] * (1 - u) + W[k[1]] * u)[None])
        return key[k]
    for t in F:
        s = np.sign(f[t]); 
        if (s >= 0).all():
            if (s > 0).any(): out.append(tuple(t))
            continue
        if (s <= 0).all(): continue
        for r in range(3):
            i, j, k = t[r], t[(r + 1) % 3], t[(r + 2) % 3]; si, sj, sk = np.sign(f[i]), np.sign(f[j]), np.sign(f[k])
            if si > 0 and sj < 0 and sk < 0: out.append((i, cut(i, j), cut(k, i))); break
            if si < 0 and sj > 0 and sk > 0: x, y = cut(i, j), cut(k, i); out += [(x, j, k), (x, k, y)]; break
            if si == 0 and sj > 0 and sk < 0: out.append((i, j, cut(j, k))); break
            if si == 0 and sj < 0 and sk > 0: out.append((i, cut(j, k), k)); break
    P, W = np.vstack(pts), np.vstack(ws); F = np.array(out, int); u, inv = np.unique(F, return_inverse=True); return P[u], inv.reshape(-1, 3), W[u]
SS = 3
FAB = ['denim', 'jersey', 'cotton', 'wool', 'leather', 'nylon', 'rib', 'silk']      # layers of the weave picture (fabric.py); 0.05 of the material number each
def fabric(n):
    """what a garment is made of, by its name"""
    q = n.rsplit('_', 1)[0]; has = lambda *k: any(x in q for x in k)
    return 'denim' if has('jeans', 'jude', 'jorts') else 'jersey' if has('tee', 'hoodie', 'tank', 'jogger', 'polo') else 'leather' if has('leather', 'boot', 'shoe', 'heel', 'wren') else 'nylon' if has('bomber', 'hivis', 'puffer', 'track', 'cap', 'hardhat') else 'wool' if has('coat', 'suit', 'blazer', 'haran', 'pell', 'cardigan', 'sweater', 'beanie', 'skirt') else 'silk' if has('blouse', 'dress') else 'cotton'
class Paint:
    """Fabric canvas in texture space, drawn in garment coordinates."""
    def __init__(s, base=0.5, tint=1.0, rough=0.85, seed=0):
        n = Z * SS; s.n = n; s.col = Image.new('RGB', (n, n), tuple(int(255 * c) for c in (np.ones(3) * base))); s.tin = Image.new('L', (n, n), int(255 * tint)); s.h = Image.new('F', (n, n), 0.0); s.ro = Image.new('L', (n, n), int(255 * rough)); s.map = {}; s.r = np.random.default_rng(seed)
    def px(s, ch, pts): f = s.map[ch]; q = np.array([f(*p) for p in pts], float) * SS; return [tuple(x) for x in q]
    def _each(s, fn, col=None, tint=None, h=None, rough=None):
        if col is not None: fn(ImageDraw.Draw(s.col), tuple(int(255 * np.clip(c, 0, 1)) for c in (hexc(col) if isinstance(col, str) else np.ones(3) * col)))
        if tint is not None: fn(ImageDraw.Draw(s.tin), int(255 * tint))
        if h is not None: fn(ImageDraw.Draw(s.h), float(h))
        if rough is not None: fn(ImageDraw.Draw(s.ro), int(255 * rough))
    def poly(s, ch, pts, **k): p = s.px(ch, pts); s._each(lambda d, f: d.polygon(p, fill=f), **k)
    def line(s, ch, pts, w=0.8, **k):
        p = s.px(ch, pts); q = max(1, int(round(w * SS))); s._each(lambda d, f: d.line(p, fill=f, width=q, joint='curve'), **k)
    def seam(s, ch, pts, w=0.9, d=0.9): s.line(ch, pts, w, h=-d); s.dark(ch, pts, w * 1.8, 0.22)
    def dark(s, ch, pts, w, k):
        m = Image.new('L', (s.n, s.n), 0); ImageDraw.Draw(m).line(s.px(ch, pts), fill=int(255 * k), width=max(1, int(w * SS)), joint='curve'); m = m.filter(ImageFilter.GaussianBlur(w * SS * 0.35)); s.col = Image.composite(Image.new('RGB', s.col.size, (0, 0, 0)), s.col, m)
    def shade(s, ch, pts, k, blur=6, light=False):
        m = Image.new('L', (s.n, s.n), 0); ImageDraw.Draw(m).polygon(s.px(ch, pts), fill=int(255 * k)); m = m.filter(ImageFilter.GaussianBlur(blur * SS)); s.col = Image.composite(Image.new('RGB', s.col.size, (255, 255, 255) if light else (0, 0, 0)), s.col, m)
    def stitch(s, ch, pts, col=0.68, w=0.5, step=2.4, gap=1.3, tint=None):
        p = np.array(s.px(ch, pts)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        if L[-1] < 1: return
        for a in np.arange(0, L[-1], (step + gap) * SS): q = [(np.interp(x, L, p[:, 0]), np.interp(x, L, p[:, 1])) for x in (a, min(a + step * SS, L[-1]))]; s._each(lambda d, f: d.line(q, fill=f, width=max(1, int(w * SS))), col=col, h=0.35, tint=tint)
    def dot(s, ch, c, r, **k): x, y = s.px(ch, [c])[0]; q = r * SS; s._each(lambda d, f: d.ellipse([x - q, y - q, x + q, y + q], fill=f), **k)
    def text(s, ch, c, t, hpx, col='#ffffff', font='LiberationSans-Bold', wx=0.75, tint=0.0, spacing=0, h=None):
        import glob; f = ImageFont.truetype(glob.glob(f'/usr/share/fonts/truetype/**/{font}.ttf', recursive=True)[0], 120); b = f.getbbox(t); w_ = sum(f.getlength(q) + spacing for q in t); m = Image.new('L', (int(w_) + 20, b[3] - b[1] + 16), 0); d = ImageDraw.Draw(m); x = 10
        for q in t: d.text((x, 8 - b[1]), q, fill=255, font=f); x += f.getlength(q) + spacing
        k = hpx * SS / (b[3] - b[1]); m = m.resize((max(1, int(m.width * k * wx)), max(1, int(m.height * k))), Image.LANCZOS); x, y = s.px(ch, [c])[0]; at = (int(x - m.width / 2), int(y - m.height / 2)); s.col.paste(Image.new('RGB', m.size, tuple(int(255 * q) for q in hexc(col))), at, m); s.tin.paste(Image.new('L', m.size, int(255 * tint)), at, m)
        if h: s.h.paste(Image.new('F', m.size, h), at, m)
    def arrays(s):
        dn = lambda i, k: np.asarray(i).astype('f4').reshape(Z, SS, Z, SS, -1).mean((1, 3)) / k; return dn(s.col, 255), dn(s.tin, 255)[..., 0], dn(s.h, 1.0)[..., 0], dn(s.ro, 255)[..., 0]
class Garment:
    """kind 'top' (torso front/back + sleeves), 'bottom' (legs) or 'dress'."""
    def __init__(s, name, sex, kind='top', y1=1.60, y0=0.90, slot=TOP):
        s.name, s.sex, s.kind, s.slot = name, sex, kind, slot; s.B = body_(sex); s.y1, s.y0 = y1, y0; s.P = s.B.V.copy(); s.F = TF.copy(); u, inv = np.unique(s.F, return_inverse=True); s.P, s.W, s.F = s.P[u], s.B.W[u].copy(), inv.reshape(-1, 3); s.N = H.vnormals(s.P, s.F); s.extra = []; s.paint = Paint(seed=zlib.crc32(name.encode())); s.sim_args = {}
        if kind == 'bottom': s.paint.map = dict(front=lambda a, y: s.rect((2, 2, 200, 510), (a + 1.12) / 2.24, s.vy(y)), back=lambda a, y: s.rect((204, 2, 402, 510), (a + 1.12) / 2.24, s.vy(y)))
        else: s.paint.map = dict(front=lambda a, y: s.rect((2, 2, 204, 336), (a + 1.12) / 2.24, s.vy(y)), back=lambda a, y: s.rect((208, 2, 410, 336), (a + 1.12) / 2.24, s.vy(y)), sleeve=lambda b, t: s.rect((2, 340, 330, 510), t / 0.60, (b + 1.12) / 2.24))
        s.paint.map['px'] = lambda x, y: (x, y)
    def rect(s, r, u, v): return r[0] + (r[2] - r[0]) * u, r[1] + (r[3] - r[1]) * v
    def vy(s, y): return (s.y1 - y) / (s.y1 - s.y0)
    def armw(s, W=None): W = s.W if W is None else W; return W[:, [BI[k + '_' + q] for k in ('uarm', 'farm', 'hand') for q in 'lr']].sum(1)
    def keep(s, fn): s.P, s.F, s.W = clip(s.P, s.F, s.W, fn(s)); s.N = H.vnormals(s.P, s.F)
    def cut(s, hem=None, neck=None, cuff=None, waist=None):
        """hem/waist heights (numbers or f(a)); neck(P) field; cuff metres along the arm"""
        aw = s.armw; val = lambda h, a: h(a) if callable(h) else h
        if hem is not None: s.keep(lambda g: np.where((aw() > 0.35), 1.0, g.P[:, 1] - val(hem, g.B.torso_at(g.P)[0])))
        if waist is not None: s.keep(lambda g: val(waist, g.B.torso_at(g.P)[0]) - g.P[:, 1])
        if neck is not None: s.keep(lambda g: neck(g.P, g.B.torso_at(g.P)[0]))
        if cuff is not None: s.keep(lambda g: np.where(aw() > 0.4, cuff - g.B.arm_at(g.P)[0], 1.0))
        g = s.F; import scipy.sparse.csgraph as cg, scipy.sparse as sp; e = np.vstack([g[:, [0, 1]], g[:, [1, 2]]]); n, l = cg.connected_components(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(s.P),) * 2), False)
        if n > 1: k = np.bincount(l).argmax(); m = l == k; f = g[m[g].all(1)]; u, inv = np.unique(f, return_inverse=True); s.P, s.F, s.W = s.P[u], inv.reshape(-1, 3), s.W[u]; s.N = H.vnormals(s.P, s.F)
    def shape(s, ease, rest=None, pin=None):
        """ease(g, a, y, aw, t) metres outwards per vertex; rest(g, P) -> pattern positions; pin(g) weights"""
        s.P = fill(s.P, s.F, 26 if s.kind != 'bottom' else 14); s.N = H.vnormals(s.P, s.F); a, _ = s.B.torso_at(s.P); t = s.B.arm_at(s.P)[0]; N = smooth(s.N, s.F, 3, 0.6); N = nz(N); s.P0 = s.P + N * ease(s, a, s.P[:, 1], s.armw(), t)[:, None]; s.R0 = rest(s, s.P0) if rest else s.P0; s.pin = pin(s) if pin else np.zeros(len(s.P)); return s
    def run(s, levels=2, low_smooth=9, sym=None, **k):
        P, F, R, pn, W = s.P0, s.F, s.R0, s.pin, s.W; fp = np.arange(len(F)); bc = np.tile(np.eye(3), (len(F), 1, 1))
        for _ in range(levels):
            o, G = subdiv(F, len(P)); m = lambda A: np.concatenate([A, (A[o[:, 0]] + A[o[:, 1]]) / 2]); P, R, pn = m(P), m(R), m(pn); A, B, C = bc[:, 0], bc[:, 1], bc[:, 2]; x, y, z = (A + B) / 2, (B + C) / 2, (C + A) / 2; bc = np.stack([np.stack(q, 1) for q in ((A, x, z), (x, B, y), (z, y, C), (x, y, z))], 1).reshape(-1, 3, 3); fp = np.repeat(fp, 4); F = G
        R = smooth(R, F, 3, 0.5); P = smooth(P, F, 3, 0.5); t = np.unique(TF); col = k.pop('col', None) or [((s.B.V + H.vnormals(s.B.V, TF) * (np.where((s.B.V[:, 1] < s.B.hip[1] + 0.075) & (s.armw(s.B.W) < 0.2), 0.013, 0.0))[:, None])[t], np.searchsorted(t, TF))]; key = json.dumps([s.name, s.sex, k, float(np.abs(P).sum()), float(np.abs(R).sum()), float(pn.sum()), len(P), [float(np.abs(c[0]).sum()) for c in col]], default=str); cf = OUT + 'sim_' + s.name + '.npz'
        if os.path.exists(cf) and str(np.load(cf)['key']) == key: Q = np.load(cf)['Q']
        else: Q = simulate(P, F, col, pn, rest=R, **k); np.savez(cf, Q=Q.astype('f4'), key=key)
        Q = Q.astype(float); n = len(s.P0)
        if sym is not None:                                           # charts shared by both sides need mirrored geometry
            M = P * [-1, 1, 1]; _, j = cKDTree(P).query(M); w = np.tile(sm(0, 1, sym(s)), 1); 
            f0 = s.F; G0 = s.P0; 
            for _ in range(levels): o, G1 = subdiv(f0, len(G0)); w = np.concatenate([w, (w[o[:, 0]] + w[o[:, 1]]) / 2]); G0 = np.concatenate([G0, (G0[o[:, 0]] + G0[o[:, 1]]) / 2]); f0 = G1
            mir = Q[j] * [-1, 1, 1]; left = np.where(P[:, 0:1] >= 0, Q, mir); mid = sm(0.0, 0.03, np.abs(P[:, 0]))[:, None]; both = left * mid + (Q + mir) / 2 * (1 - mid); Q = Q * (1 - w[:, None]) + both * w[:, None]
        s.Q, s.FH, s.fp, s.bc = Q, F, fp, bc; L = s.clear(P + relax(Q - P, F, 26)); s.L, s.LN = L[:n], H.vnormals(L, F)[:n]; s.HN = H.vnormals(Q, F); s.charts(); return s
    def clear(s, L, gap=0.0045):
        """push cloth that ended up under the skin back out"""
        t = s.B.col; L = L.copy()
        for i, p in enumerate(L):
            co, n, _, d = t.find_nearest(Vector(p), 0.05)
            if co is None: continue
            n = np.array(n); co = np.array(co); k = (p - co) @ n
            if k < gap: L[i] = p + n * (gap - k)
        return L
    def creases(s, f, k):
        """which folds this piece gets; k = how much cloth there is to fold (0 tight or stiff)"""
        if s.kind == 'bottom': f.legs(k)
        elif s.kind == 'dress': f.torso(k * 0.6, 0.5); f.sleeve(k * 0.8, short=True)
        else: f.torso(k); f.sleeve(k, short=float(s.armw().max()) < 0.5 or np.percentile(np.abs(s.P[:, 0]), 99) < s.B.el[0] * 0.92 + 0.02)
    def charts(s):
        """Chart per face and texture coordinate per (vertex, chart)."""
        P, F = s.P, s.F; f = P[F].mean(1); uv = {}; ch = np.zeros(len(F), int); s.pxuv = {}
        if s.kind == 'bottom':
            a, _, _ = s.B.leg_at(P); fa, _, _ = s.B.leg_at(f); back = np.abs(fa) > pi_ / 2; ch = back * 1 + (f[:, 0] < 0) * 2; names = ['front', 'back'] * 2
            def co(v, c): q = a[v] if c % 2 == 0 else (pi_ - a[v] if a[v] > 0 else -pi_ - a[v]); q = q if c % 2 == 0 else np.arctan2(np.sin(q), np.cos(q)); return names[c], q / (pi_ / 2), P[v, 1]
        else:
            a, _ = s.B.torso_at(P); fa, _ = s.B.torso_at(f); aw = s.armw()[F].mean(1) > 0.5; t, b, *_ = s.B.arm_at(P); _, fb, *_ = s.B.arm_at(f); back = np.abs(fa) > pi_ / 2; ch = np.where(aw, 2 + (fb < 0) * 1 + (f[:, 0] < 0) * 2, back * 1)
            def co(v, c):
                if c < 2: q = a[v] if c == 0 else np.arctan2(np.sin(a[v] - pi_), np.cos(a[v] - pi_)); return ('front', 'back')[c], q / (pi_ / 2), P[v, 1]
                q = b[v]; m = pi_ / 2 if (c - 2) % 2 == 0 else -pi_ / 2; q = m + np.arctan2(np.sin(q - m), np.cos(q - m)); return 'sleeve', q / pi_, t[v]
        for i, t_ in enumerate(F):
            for v in t_:
                if (v, ch[i]) not in uv: n, x, y = co(v, ch[i]); uv[(v, ch[i])] = np.array(s.paint.map[n](x, y)) / Z
        s.ch, s.uv = ch, uv; E = defaultdict(list)
        for i, t_ in enumerate(F):
            for x, y in ((t_[0], t_[1]), (t_[1], t_[2]), (t_[2], t_[0])): E[(min(x, y), max(x, y))].append(ch[i])
        s.seams = {e for e, c in E.items() if len(c) == 2 and c[0] != c[1]}
    def split(s, F, fi):
        key, G = {}, []
        for t, i in zip(F, fi): G.append([key.setdefault((v, s.ch[i]), len(key)) for v in t])
        K = list(key); return np.array([k[0] for k in K]), np.array([s.uv[k] for k in K]), np.array(G)
    def bake(s, ao_reach=0.16, extra_col=()):
        """-> per-texel fold normal, occlusion, cavity"""
        UVf = np.array([[s.uv[(v, c)] for v in t] for t, c in zip(s.F, s.ch)]); U = np.einsum('fij,fjk->fik', s.bc, UVf[s.fp]).reshape(-1, 2); LNf = nz(np.einsum('fij,fjk->fik', s.bc, s.LN[s.F][s.fp])).reshape(-1, 3); LPf = np.einsum('fij,fjk->fik', s.bc, s.L[s.F][s.fp]).reshape(-1, 3); G = np.arange(len(U)).reshape(-1, 3); T_, B_ = H.tangents(s.Q[s.FH].reshape(-1, 3), G, U); fl = s.FH.ravel()
        cv, cf = [s.Q], [s.FH]; o = len(s.Q); t = np.unique(TF); V = s.B.V[t]; cv.append(V - H.vnormals(s.B.V, TF)[t] * 0.004); cf.append(np.searchsorted(t, TF) + o); ao = H.occlusion(s.Q, s.HN, np.vstack(cv), np.vstack(cf), 28, ao_reach); ao = smooth(np.column_stack([ao] * 3), s.FH, 2)[:, 0]; lap = ((smooth(s.Q, s.FH, 4, 0.6) - s.Q) * s.HN).sum(1); cav = np.clip(-lap / 0.0016, -1, 1)
        nx = ((s.HN[fl] - LNf) * T_).sum(1); ny = ((s.HN[fl] - LNf) * B_).sum(1); im, cov = H.raster(U, G, np.column_stack([nx, ny, ao[fl], cav[fl]]), Z, 999); s.cov = cov; return im
    def finish(s, tris=(1500, 520, 170), rough=None, fold=1.0, worn=0.0, weave=0.05, lod2_extra=False, relief=1.0, sheen=0.0, crease=1.0, fab=None):
        """Write the part: light meshes from the coarse pattern, textures from the bake and the painted canvas."""
        im = s.bake(); im = folds.lowpass(im, s.cov, folds.rects(s.kind)); fs = folds.Sheet(s); s.creases(fs, crease); fx, fy, cr = fs.maps(); im[..., 0] -= fx; im[..., 1] -= fy; im[..., 3] = 0.5 * im[..., 3] + cr; im[..., 2] *= 1 - 0.30 * np.clip(-cr, 0, 1); C, T, hh, R = s.paint.arrays(); r = np.random.default_rng(3); fine = r.random((Z, Z)); fine = gaussian_filter(fine, 0.6); fine = (fine - fine.mean()) / fine.std() * 0.45; big = gaussian_filter(r.random((Z, Z)), 9); big = (big - big.mean()) / big.std(); cav = im[..., 3]; ao = np.clip(im[..., 2], 0, 1); C = C * (1 + weave * fine + 0.035 * big + 0.13 * np.clip(cav, 0, 1) * (1 + worn) + 0.20 * np.clip(cav, -1, 0))[..., None]; C = C * (0.78 + 0.22 * ao)[..., None]; hh = gaussian_filter(hh, 0.55); gx, gy = np.gradient(hh, axis=1) * 0.42 * relief, np.gradient(hh, axis=0) * 0.42 * relief; nx = im[..., 0] * fold - gx - np.gradient(fine, axis=1) * weave * 0.4; ny = im[..., 1] * fold - gy - np.gradient(fine, axis=0) * weave * 0.4; exm = np.ones((Z, Z), bool)
        A = np.dstack([np.clip(C, 0, 1), np.clip(T, 0, 1)]); B = np.dstack([np.clip(0.5 + 0.5 * nx, 0, 1), np.clip(0.5 + 0.5 * ny, 0, 1), ao, np.clip(R + 0.03 * fine, 0.05, 1)]); X0 = s.ex_mask() if s.extra else None
        if X0 is not None: B[X0, 0] = np.clip(0.5 - 0.5 * gx, 0, 1)[X0]; B[X0, 1] = np.clip(0.5 - 0.5 * gy, 0, 1)[X0]; B[X0, 2] = 1; A[X0, :3] = np.clip(s.paint.arrays()[0] * (1 + weave * fine + 0.03 * big)[..., None], 0, 1)[X0]
        w = 1 + 1.2 * border(s.F, len(s.P)); red = H.reduce(s.L, s.F, tris[0], w, None, set(s.seams), tris[1:], True); L = []
        kf = CLOTH + 0.05 * FAB.index(fab or fabric(s.name))
        for i, (F, fi) in enumerate(red): v, uv, G = s.split(F, fi); S = [rows(s.L[v], s.LN[v], uv, s.slot, kf, s.W[v], G)] + (s.lining(F, fi, kf) if i < 2 else []) + [e if i == 0 else e2 for e, e2, lv in s.extra if i <= lv]; L.append(dict(body=join(S)))
        s.lods, s.A, s.Bm = L, A, B; return s
    def lining(s, F, fi, kf, deep=0.030):
        """what one sees when looking into a sleeve, a trouser leg or under the hem: a dark band of cloth inside every open end"""
        out = []; nb = defaultdict(set); ch = {}
        for t, i in zip(F, fi):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): nb[a].add(b); nb[b].add(a); ch.setdefault((a, b), s.ch[i])
        for l in loops(F):
            if len(l) < 5: continue
            on = set(l); d = np.array([np.mean([s.L[q] - s.L[v] for q in nb[v] if q not in on] or [np.zeros(3)], 0) for v in l]); ax = nz(d.mean(0)); P0 = s.L[l]; N0 = s.LN[l]; P1 = P0 - N0 * 0.005 + ax * deep; n = len(l); P, U, W, C, G = [], [], [], [], []
            for i in range(n):
                a, b = l[i], l[(i + 1) % n]; c = ch.get((a, b), ch.get((b, a))); o = len(P); j = (i + 1) % n
                if c is None or (a, c) not in s.uv or (b, c) not in s.uv: continue
                P += [P0[i], P0[j], P1[j], P1[i]]; U += [s.uv[(a, c)], s.uv[(b, c)], s.uv[(b, c)], s.uv[(a, c)]]; W += [s.W[a], s.W[b], s.W[b], s.W[a]]; C += [(0.72, 0.72, 0.72, 0.55)] * 2 + [(0.35, 0.35, 0.35, 0.12)] * 2; q = np.cross(P0[j] - P0[i], P1[j] - P0[i]) @ (N0[i] + N0[j]); G += [(o, o + 1, o + 2), (o, o + 2, o + 3)] if q < 0 else [(o, o + 2, o + 1), (o, o + 3, o + 2)]
            if not G: continue
            P = np.array(P); M = np.concatenate([-(np.vstack([N0[i], N0[(i + 1) % n], N0[(i + 1) % n], N0[i]])) for i in range(n)])[:len(P)]; out.append(rows(P, M, np.array(U), s.slot, kf, np.array(W), G, np.array(C, float)))
        return out
    def ex_mask(s): m = np.zeros((Z, Z), bool); (m.__setitem__((slice(None), slice(404, 512)), True) if s.kind == 'bottom' else (m.__setitem__((slice(0, 338), slice(412, 512)), True), m.__setitem__((slice(338, 512), slice(332, 512)), True))); return m
    def write(s, **meta): write_part(s.name, s.lods, s.A, s.Bm, {**dict(kind='bottom' if s.slot == BOT else 'top', sex=s.sex), **meta}); print(s.name, [len(l['body']['I']) for l in s.lods]); return s
    # ---- extras that sit on the finished garment
    def surf(s):
        if not hasattr(s, '_bvh'): s._bvh = BVHTree.FromPolygons(s.L.tolist(), s.F.tolist())
        return s._bvh
    def on(s, a, y, off=0.0):
        """Point of the garment's torso at angle a (units of 90 degrees, 0 front) and height y, pushed out by off."""
        th = a * pi_ / 2; z0 = np.interp(y, s.B.ys, s.B.z0); ra, rb = np.interp(y, s.B.ys, s.B.a), np.interp(y, s.B.ys, s.B.b); d = nz(np.array([np.sin(th) * ra, 0, np.cos(th) * rb])); o = np.array([0, y, z0]) + d * 0.6; co, n, i, _ = s.surf().ray_cast(Vector(o), Vector(-d), 0.6)
        if co is None: co, n, i, _ = s.surf().find_nearest(Vector(np.array([0, y, z0]) + d * ra))
        n = np.array(n); return np.array(co) + n * off, n
    def walk(s, a, y, dist, off=0.0, down=1.0):
        """Follow the cloth outwards and down from a point of the torso for `dist` metres."""
        p, n = s.on(a, y); o = np.array([np.sin(a * pi_ / 2), 0, np.cos(a * pi_ / 2)]); m = max(1, int(round(abs(dist) / 0.008))); st = abs(dist) / m
        for _ in range(m):
            d = o + np.array([0, -down, 0]); d = nz(d - n * (d @ n)); co, nn, i, _ = s.surf().find_nearest(Vector(p + d * st)); p = np.array(co); n = nz(np.array(nn) * 0.6 + n * 0.4)
        return p + n * off, n
    def bind(s, P):
        t = cKDTree(s.L); d, i = t.query(P, k=4); w = 1 / np.maximum(d, 1e-4); return (s.W[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
    def add(s, P, F, UV, N=None, slot=None, kind=CLOTH, W=None, C=None, lv=1, simple=None):
        P = np.asarray(P, float); F = np.asarray(F, int); N = H.vnormals(P, F) if N is None else N; q = rows(P, N, np.asarray(UV, float), s.slot if slot is None else slot, kind, s.bind(P) if W is None else W, F, C); s.extra.append((q, simple or q, lv)); return s
    def strip(s, rowsP, uvr, thick=0.0, closed=False, flip=False, **k):
        """Grid of points (rows x columns) as cloth, double sided when thick is 0 is left open. uvr: pixel rect."""
        G = np.array(rowsP); m, n = G.shape[:2]; P = G.reshape(-1, 3); x0, y0, x1, y1 = uvr; U = np.array([((x0 + (x1 - x0) * j / (n - 1)) / Z, (y0 + (y1 - y0) * i / (m - 1)) / Z) for i in range(m) for j in range(n)]); F = []
        for i in range(m - 1):
            for j in range(n - 1): a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j; F += [(a, b, c), (a, c, d)] if not flip else [(a, c, b), (a, d, c)]
        return s.add(P, F, U, **k)

    def on_arm(s, b, t, off=0.0, side=1):
        """Point on a sleeve: b angle (units of 180 degrees, 0 outside), t metres from the shoulder; side 1 left, -1 right"""
        B = s.B; d1, d2 = nz(B.el - B.sh), nz(B.wr - B.el); ax = d1 if t < B.l1 else d2; C = B.sh + d1 * t if t < B.l1 else B.el + d2 * (t - B.l1); out = np.array([0.80, 0.60, 0.0]); e1 = nz(out - ax * (ax @ out)); e2 = np.cross(ax, e1); e2 = e2 * np.sign(e2[2]); d = e1 * np.cos(b * pi_) + e2 * np.sin(b * pi_); m = np.array([side, 1, 1]); C, d = C * m, d * m; co, n, i, _ = s.surf().ray_cast(Vector(C + d * 0.22), Vector(-d), 0.22); co = np.array(co) if co is not None else C + d * 0.06; return co + d * off, d
    def skirt(s, y1, rad, rows_=7, thigh=0.75, zb=0.0):
        """Continue the open bottom edge downwards to height y1. rad(y, a) -> multiplier on the hip ellipse."""
        L = max((l for l in loops(s.F)), key=lambda l: -s.P[l, 1].mean()); L = np.array(L); P = s.P[L]; y0 = P[:, 1].mean(); a, r0 = s.B.torso_at(P); F = list(map(tuple, s.F)); Ps, Ws = [s.P], [s.W]; o = len(s.P); prev = L; n = len(L); hip = s.B.hip[1]
        for i in range(1, rows_ + 1):
            t = i / rows_; y = P[:, 1] * (1 - t) + (y1(a) if callable(y1) else y1) * t; k = rad(y, a); ra, rb, z0 = np.interp(np.maximum(y, hip - 0.04), s.B.ys, s.B.a), np.interp(np.maximum(y, hip - 0.04), s.B.ys, s.B.b), np.interp(np.maximum(y, hip - 0.04), s.B.ys, s.B.z0); kk = k * sm(0, 0.35, t) + r0 * (1 - sm(0, 0.35, t)); q = np.column_stack([np.sin(a) * ra * kk, y, z0 + zb * t + np.cos(a) * rb * kk]); th = thigh * sm(hip + 0.02, hip - 0.30, y); lf = sm(-0.09, 0.09, q[:, 0]); w = np.zeros((n, len(H.BONES))); w[:, BI['pelvis']] = 1 - th; w[:, BI['thigh_l']] = th * lf; w[:, BI['thigh_r']] = th * (1 - lf); c = sm(s.B.kn[1] + 0.06, s.B.kn[1] - 0.12, y) * 0.5; 
            for q_, g_ in (('thigh_l', 'calf_l'), ('thigh_r', 'calf_r')): w[:, BI[g_]] = w[:, BI[q_]] * c; w[:, BI[q_]] *= 1 - c
            Ps.append(q); Ws.append(w); cur = np.arange(o, o + n); o += n
            for j in range(n): b = (j + 1) % n; F += [(prev[b], prev[j], cur[j]), (prev[b], cur[j], cur[b])]
            prev = cur
        s.P, s.W, s.F = np.vstack(Ps), np.vstack(Ws), np.array(F, int); s.N = H.vnormals(s.P, s.F); return s
    def grid(s, pts, chart=None, uvr=None, flip=False, lv=1, **k):
        """rows x columns of (a, y, off): cloth lying on the torso, textured from the front/back chart or a pixel rect"""
        R = [[s.on(*q)[0] for q in r] for r in pts]; m, n = len(R), len(R[0]); P = np.array(R).reshape(-1, 3); U = np.array([np.array(s.paint.map[chart](q[0], q[1])) / Z for r in pts for q in r]) if chart else np.array([((uvr[0] + (uvr[2] - uvr[0]) * j / (n - 1)) / Z, (uvr[1] + (uvr[3] - uvr[1]) * i / (m - 1)) / Z) for i in range(m) for j in range(n)]); F = []
        for i in range(m - 1):
            for j in range(n - 1): a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j; F += [(a, d, c), (a, c, b)]
        F = np.array(F); X = P[F]; q = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]).sum(0); nn = s.on(pts[m // 2][n // 2][0], pts[m // 2][n // 2][1])[1]; F = F[:, [0, 2, 1]] if q @ nn < 0 else F; return s.add(P, F, U, lv=lv, **k)
    def placket(s, edge, y0, y1, width=0.14, lift=0.013, rows_=9, both=True):
        """Raised jacket front edges beside a painted opening."""
        for sd in (1, -1) if both else (1,):
            R = []
            for y in np.linspace(y1, y0, rows_): e = edge(y); R.append([(sd * (e - 0.030), y, 0.0005), (sd * e, y, lift), (sd * (e + 0.05), y, lift * 0.85), (sd * (e + width), y, 0.0012)])
            s.grid(R, 'front', lv=0)
    def lapel(s, roll, outer, ys, lift=0.012, chart='front'):
        for sd in (1, -1):
            R = []
            for y in ys: r, o = roll(y), outer(y); o = max(o, r + 0.02); R.append([(sd * (r - 0.02), y, 0.0008), (sd * r, y, lift), (sd * (r + o) / 2, y, lift * 0.95), (sd * (o - 0.012), y, lift * 0.75), (sd * o, y, 0.001)])
            s.grid(R, chart, lv=0)
    def neck(s, a, y, off=0.0):
        """Point beside the neck: direction a (units of 90 degrees), height y, off metres away from the skin."""
        B = s.B
        if not hasattr(B, 'nkr'):
            F, _ = H.tris(BG['body']); V = B.V; j0, j1 = H.joint(V, 'joint-neck'), H.joint(V, 'joint-head'); f = V[F].mean(1); F = F[(f[:, 1] > j0[1] - 0.2) & (f[:, 1] < j1[1] + 0.1) & (np.abs(f[:, 0]) < 0.14)]; bv = BVHTree.FromPolygons([Vector(p) for p in V], F.tolist()); B.nkx = lambda y: np.array([0, y, np.interp(y, [j0[1] - 0.1, j0[1], j1[1]], [j0[2] - 0.012, j0[2] + 0.004, j1[2] - 0.004])]); T = np.linspace(0, 4, 49); r = []
            for t in T:
                o = np.array([np.sin(t * pi_ / 2), 0, np.cos(t * pi_ / 2)]); f_ = 0.5 + 0.5 * o[2]; h = [bv.ray_cast(Vector(B.nkx(yy)), Vector(o), 0.3)[3] for yy in np.linspace(j0[1] + 0.028 - 0.058 * f_, j0[1] + 0.044 - 0.050 * f_, 4)]; r.append(np.median([q if q else 0.06 for q in h]))
            r = gaussian_filter(np.array(r[:-1] * 3), 1.2)[48:97]; B.nkr = lambda t: np.interp(t % 4, T, r); B.nky = j0[1]
        o = np.array([np.sin(a * pi_ / 2), 0, np.cos(a * pi_ / 2)]); return B.nkx(y) + o * (B.nkr(a) + off)
    def collar(s, yn, open_=0.10, stand=0.030, fall=0.055, tip=0.03, flare=0.012, rect=(416, 6, 508, 60), n=26, spread=0.0, inrect=None, off=0.008, rise=0.0, gap=0.008, slack=0.0):
        """Fold-over collar: a band that follows the neck, folded outwards and laid on the cloth below."""
        A = np.linspace(open_, 4 - open_, n); R = [[] for _ in range(6)]; yk = None; s.neck(0, 1.5); yk = s.B.nky
        for a in A:
            c = 0.5 + 0.5 * np.cos(a * pi_ / 2); f = 1 - sm(0.0, 0.8, min(a, 4 - a) - open_); top = yk + 0.040 + rise - 0.066 * c ** 1.5 - 0.006 * f - slack * 1.7 * f; gap_ = gap + slack * f; o = np.array([np.sin(a * pi_ / 2), 0, np.cos(a * pi_ / 2)]); a2 = a + (1 if a < 2 else -1) * spread * f
            R[0].append(s.neck(a, top - stand, gap_ - 0.003)); R[1].append(s.neck(a, top - 0.002, gap_)); R[2].append(s.neck(a, top + 0.0015, gap_ + 0.0045)); fl = fall + tip * f; g = s.neck(a2, top - fl * 0.80, gap_ + 0.006 + fl * 0.62); co, nn, i, _ = s.surf().find_nearest(Vector(g)); e = np.array(co) + np.array(nn) * off; fo = R[2][-1]; R[3].append(fo * 0.52 + e * 0.48 + o * 0.0075 + [0, 0.0035, 0]); R[4].append(e); R[5].append(np.array(co) + np.array(nn) * 0.0006 + (e - fo) * 0.03)
        x0, y_0, x1, y_1 = rect; h = y_1 - y_0; g = np.array(R); g[3:5, 1:-1] = g[3:5, 1:-1] * 0.5 + (g[3:5, :-2] + g[3:5, 2:]) * 0.25; s.strip(g[[2, 3, 4, 5]], (x0, y_0, x1, y_1 - h * 0.35)); s.face(1); s.strip(g[[2, 1, 0]], (x0, y_1 - h * 0.33, x1, y_1)); s.face(-1); return s
    def face(s, sign):
        """Turn the piece added last so that it faces away from (1) or towards (-1) the neck."""
        q = s.extra[-1][0]; d = q['P'] - s.B.nkx(s.B.nky); d[:, 1] = np.where(sign > 0, 0.03, 0.0)
        if (q['N'] * d).sum() * sign < 0: q['I'] = q['I'][:, [0, 2, 1]]; q['N'] = -q['N']
    def tube_ring(s, A, base, radius, rect, m=7, close=False, lv=1):
        """Padded roll following points base(a) with radius(a): hoods, knitted collars."""
        C = np.array([base(a) for a in A]); T = nz(np.gradient(C, axis=0)); R = []
        for j in range(m + 1): t = 2 * pi_ * j / m; R.append([c + (nz(np.cross(tt, (0, 1, 0))) * np.cos(t) + nz(np.cross(nz(np.cross(tt, (0, 1, 0))), tt)) * np.sin(t)) * radius(a) for a, c, tt in zip(A, C, T)])
        s.strip(np.array(R), rect, lv=lv, flip=True); q = s.extra[-1][0]; X = q['P'][q['I']]; c = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); cc = np.repeat(C[None], m + 1, 0).reshape(-1, 3)[q['I'][:, 0]]
        if (c * (X.mean(1) - cc)).sum() < 0: q['I'] = q['I'][:, [0, 2, 1]]; q['N'] = -q['N']
        return s
    def boxon(s, a, y, w, h, d, rect, off=0.004, lv=0):
        """Small box on the torso: pouch, radio, holster. w is in metres."""
        c, n = s.on(a, y, off); n = nz(n * [1, 0, 1]); r = nz(np.cross((0, 1, 0), n)); V = []; 
        for dz in (0, d):
            for sy in (1, -1):
                for sx in (-1, 1): k = 1.0 if dz == 0 else 0.88; V.append(c + r * sx * w / 2 * k + np.array([0, sy * h / 2 * (1 if dz == 0 else 0.94), 0]) + n * dz)
        V = np.array(V); Q = [(4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; P, F, U = [], [], []; x0, y0, x1, y1 = rect; fr = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; sd = [(x0, y0), (x0, y0 + 3), (x1, y0 + 3), (x1, y0)]
        for i, q in enumerate(Q): o = len(P); P += [V[v] for v in q]; U += [(u[0] / Z, u[1] / Z) for u in (fr if i == 0 else sd)]; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        P = np.array(P); F = np.array(F); X = P[F]; nn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ctr = V.mean(0); bad = (nn * (X.mean(1) - ctr)).sum(1) < 0; F[bad] = F[bad][:, [0, 2, 1]]; return s.add(P, F, U, lv=lv)
