"""Helpers for prop modelling plus export to the binary format shared with the world cells.
Model space: x right, y back, z up, metres; the front of a prop looks along -y."""
import sys, os, math, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
from meshlib import *
KIT_M = np.array([1, 1, 1, 1, 1.2, 0.6, 2, 0.5, 0.5, 0.2, 0.4, 1.84, 4, 1.0, 2.0, 2.4]); SG = json.load(open(ROOT + '/build/signs/signs.json')); pi = math.pi
cos, sin = math.cos, math.sin
# ------------------------------------------------------------------ palette
IRON = Mat('#25282a', 0.5, 0, 'paintworn'); STEEL = Mat('#8f9394', 0.42, 1, 'galv'); GALV = Mat('#a3a7a6', 0.5, 0, 'galv'); CHROME = Mat('#c9cdce', 0.14, 1, 'smooth'); BLACK = Mat('#17191a', 0.7, 0, 'plastic'); RUB = Mat('#1c1c1d', 0.92, 0, 'rubber'); CONC = Mat('#a39e92', 0.9, 0, 'concrete'); STONE = Mat('#a8a192', 0.88, 0, 'stone')
OAK = Mat('#8a6440', 0.72, 0, 'grain', 0, 0.18); PINE = Mat('#b08a5a', 0.8, 0, 'grain', 0, 0.2); GREYW = Mat('#8b8274', 0.86, 0, 'grain', 0, 0.22); TEAK = Mat('#7d5230', 0.62, 0, 'grain', 0, 0.16); RUSTY = Mat('#7a5a48', 0.85, 0, 'rust'); WHITE = Mat('#dcdad2', 0.5, 0, 'paintworn'); GLASS = Mat('#1e2a2c', 0.06, 0, 'smooth'); PALEGL = Mat('#9fb4b4', 0.08, 0, 'smooth'); BRASS = Mat('#a3885a', 0.33, 1, 'smooth')
TINT = lambda r=0.5, l='paintworn', m=0: Mat('#ffffff', r, m, l, 0, 0, 1)            # takes the instance colour
def V(col): return Mat(col, 0.95, 0, 'fabric')
def grainv(m): q = Mat('#000000', m.rough, m.metal, m.layer, m.emit, m.var, m.flag); q.col = m.col; q.rot = 1; return q
# ------------------------------------------------------------------ shapes
def rr(w, d, r, n=3, at=(0, 0)):
    """Rounded rectangle outline, counter-clockwise."""
    r = min(r, w / 2 - 1e-4, d / 2 - 1e-4); P = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); P.append((cx + r * cos(a) + at[0], cy + r * sin(a) + at[1]))
    return np.array(P)
def loft(M, rings, mat=None, cap=(True, True), smooth=True):
    """Skin a stack of equally sized closed rings (bottom to top)."""
    k = len(rings[0]); n = len(rings); Vv = np.vstack([np.asarray(r, float) for r in rings]); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]; M.add(Vv, F, smooth, mat)
    if cap[0]: M.add(rings[0], [tuple(range(k))[::-1]], False, mat)
    if cap[1]: M.add(rings[-1], [tuple(range(k))], False, mat)
    return M
def lift(P, z, c=None): P = np.asarray(P, float); return np.column_stack([P, np.full(len(P), z)])
def rbox(M, w, d, z0, z1, r=0.03, b=0.012, mat=None, at=(0, 0), taper=1.0, n=3, smooth=True):
    """Box with rounded vertical corners, soft top and bottom edges and optional taper."""
    a = lambda k, i: rr((w - 2 * i) * k, (d - 2 * i) * k, max(r * k - i, 0.002), n, at); t = lambda z: taper + (1 - taper) * (z - z0) / (z1 - z0)
    q = 0.3 * b; return loft(M, [lift(a(t(z0), b), z0), lift(a(t(z0 + q), q), z0 + q), lift(a(t(z0 + b), 0), z0 + b), lift(a(t(z1 - b), 0), z1 - b), lift(a(t(z1 - q), q), z1 - q), lift(a(1, b), z1)], mat, smooth=smooth)
def sheet(M, P, F, mat=None, smooth=True):
    """Thin two-sided surface; each side owns its vertices so normals stay clean."""
    M.add(P, F, smooth, mat); return M.add(P, [f[::-1] for f in F], smooth, mat)
def rod(M, p, q, r=0.012, mat=None, n=6, caps=False): return M.tube([p, q], r, n, mat, caps)
def rods(M, pts, r=0.012, mat=None, n=6, closed=False): return M.tube(pts, r, n, mat, not closed, closed)
def bend(p, c, q, n=6):
    """Quadratic curve through control c, for bent tubes."""
    p, c, q = map(lambda v: np.asarray(v, float), (p, c, q)); t = np.linspace(0, 1, n + 1)[:, None]; return (1 - t) ** 2 * p + 2 * t * (1 - t) * c + t * t * q
def bar(M, a, b, bev=0.004, mat=None, **k): return M.box(a, b, bev, mat, **k)
def bolts(M, pts, r=0.012, h=0.01, axis='z', mat=None): [M.cyl(r, h, 6, p, axis, mat=mat or STEEL, smooth=False) for p in pts]; return M
def blob(M, r, sc=(1, 1, 1), at=(0, 0, 0), mat=None, n=14, amp=0.12, freq=2.2, seed=0, flat=None, smooth=True, ridged=False):
    """Noisy sphere: rocks, sacks, heaps."""
    import opensimplex; g = opensimplex.OpenSimplex(seed); b = len(M.v); M.sphere(1.0, n, mat=mat); P = M.v[-1]; d = np.array([sum(g.noise3(*(p * freq * 2 ** o + 7 * o)) / 2 ** o for o in range(3)) for p in P]); d = -np.abs(d) if ridged else d; P = P * (1 + amp * d)[:, None] * r * np.asarray(sc)
    if flat is not None: P[:, 2] = np.maximum(P[:, 2], flat)
    M.v[-1] = P + np.asarray(at)
    if not smooth:
        for i in range(len(M.f) - n * (n // 2), len(M.f)):
            if i >= 0: M.smooth[i] = False
    return M
def wheel(M, r, w, at, axis='x', rim=None, n=14): M.lathe([(r * 0.6, 0), (r * 0.93, 0), (r, w * 0.2), (r, w * 0.8), (r * 0.93, w), (r * 0.6, w)], n, axis, at, RUB, caps=False); M.lathe([(0, w * 0.2), (r * 0.62, w * 0.12), (r * 0.62, w * 0.88), (0, w * 0.8)], n, axis, at, rim or GALV, caps=False); return M
def array(M, n, step, fn): [fn(np.asarray(step, float) * i) for i in range(n)]; return M
def noise2(P, f, seed=0): import opensimplex; g = opensimplex.OpenSimplex(seed); return np.array([g.noise2(x * f, y * f) for x, y in P])
class Prop:
    """One finished prop: kit mesh + sign panels + gameplay facts."""
    def __init__(s, M, phys='post', mass=40, snd='metal', dist=110, col=None, cyl=None, **k): s.M = M; s.q = []; s.phys = phys; s.mass = mass; s.snd = snd; s.dist = dist; s.col = col; s.cyl = cyl; s.k = k
    def sign(s, name, c, w, h, right=(1, 0, 0), up=(0, 0, 1), em=0.0, var=1, two=False):
        """Textured panel; `var` neighbouring atlas cells are picked by the instance's extra value."""
        u0, v0, u1, v1, _ = SG[name]; du = 0.0
        if var > 1: a = SG[name[:-1] + str(int(name[-1]) + 1)]; du = a[0] - u0
        r, t, c = (np.asarray(v, float) for v in (right, up, c)); n = np.cross(r, t); P = [c - r * w / 2 - t * h / 2, c + r * w / 2 - t * h / 2, c + r * w / 2 + t * h / 2, c - r * w / 2 + t * h / 2]; s.q.append((P, n, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], (du, var), em))
        if two: s.q.append(([P[1], P[0], P[3], P[2]], -n, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], (du, var), em))
        return s
G_ = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)
def arrays(M, rays=36, reach=1.0, ground=True, ao=True, seed=0):
    """Per-corner shaded arrays with ray-cast ambient occlusion, in game space."""
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    P = M.verts(); F = M.f; fn = np.zeros((len(F), 3)); vn = np.zeros_like(P)
    for i, f in enumerate(F):
        p = P[list(f)]; q = np.roll(p, -1, 0); fn[i] = (np.sum((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])), np.sum((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])), np.sum((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])))
        if M.smooth[i]: vn[list(f)] += fn[i]
    fu = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); vu = vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    bvh = BVHTree.FromPolygons(P.tolist(), F) if ao else None; g = np.random.default_rng(seed).standard_normal((rays, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); z0 = 0.0 if ground else -1e9
    pp, nn, uu, ww, cc, ii = [], [], [], [], [], []; cache = {}
    for i, f in enumerate(F):
        m = M.mat[i]; n = fu[i]; ax = int(np.argmax(np.abs(n))); sc = 1 / KIT_M[m.layer]; col = np.clip(m.col * M.jit[i], 0, 1); w = (m.layer + 16 * m.flag, min(max(m.rough, 0.02), 0.98) + (1 if m.metal > 0.5 else 0) + (2 if m.emit > 0 else 0)); idx = []; cen = P[list(f)].mean(0); rot = getattr(m, 'rot', 0); off = (M.jit[i] - 1) * 7.3
        for v in f:
            key = (v, id(m), ax, M.jit[i]) if M.smooth[i] else None
            if key is not None and key in cache: idx.append(cache[key]); continue
            p = P[v]; nv = vu[v] if M.smooth[i] else n; a = 1.0
            if ao and m.emit <= 0:
                o = p + (cen - p) * 0.12 + nv * 0.004; h = 0.0
                for d in g:
                    e = d if d @ nv > 0 else -d; t = bvh.ray_cast(Vector(o), Vector(e), reach)[3]
                    if t is not None: h += 1 - 0.6 * t / reach
                    elif ground and e[2] < -0.05 and (o[2] - z0) / -e[2] < reach * 0.7: h += 0.55
                a = 1 - 0.9 * h / rays
            uv = (-p[1], -p[2]) if ax == 0 else ((p[0], -p[1]) if ax == 2 else (p[0], -p[2])); uv = uv[::-1] if rot else uv; pp.append(p); nn.append(nv); uu.append((uv[0] * sc + off, uv[1] * sc + off * 0.37)); ww.append(w); cc.append((*np.sqrt(col), max(a, 0.05))); idx.append(len(pp) - 1)
            if key is not None: cache[key] = idx[-1]
        ii += [(idx[0], idx[k + 1], idx[k]) for k in range(1, len(idx) - 1)]          # clockwise for the engine
    return dict(P=G_(np.array(pp)), N=G_(np.array(nn)), U=np.array(uu), V=np.array(ww, float), C=np.array(cc), I=np.array(ii))
def quads(q):
    P, N, U, W, C, I = [], [], [], [], [], []
    for p, n, uv, vr, em in q: b = len(P); P += list(p); N += [n] * 4; U += uv; W += [vr] * 4; C += [(1, 1, 1, em)] * 4; I += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
    return dict(P=G_(np.array(P, float)), N=G_(np.array(N, float)), U=np.array(U), V=np.array(W, float), C=np.array(C, float), I=np.array(I))
def write(path, surfs, meta):
    blob_ = b''; H = dict(s={}, x={}, meta=meta)
    def push(a, t): nonlocal blob_; r = [len(blob_), 0]; b = np.ascontiguousarray(a, t).tobytes(); r[1] = len(b); blob_ += b; return r
    from unfight import unfight; surfs = {k: {**a, 'P': unfight(a['P'], a['N'], a['I'], *((0.012, 0.01, 0.006) if k.startswith('leaf') else (0.0012, 2e-5)))[0]} if k.startswith(('trim', 'leaf', 'bark')) else a for k, a in surfs.items()}
    for k, a in surfs.items(): H['s'][k] = dict(n=len(a['P']), i=int(a['I'].size), P=push(a['P'], '<f4'), N=push(a['N'], '<f4'), U=push(a['U'], '<f4'), V=push(a['V'], '<f4'), C=push((np.clip(a['C'], 0, 1) * 255 + 0.5).astype('u1'), 'u1'), I=push(a['I'], '<i4'))
    h = json.dumps(H).encode(); h += b' ' * (-(8 + len(h)) % 4); open(path, 'wb').write(b'SLT1' + struct.pack('<I', len(h)) + h + blob_)
def save(name, p, out=None):
    out = out or ROOT + '/build/props'; os.makedirs(out, exist_ok=True); S = dict(trim=arrays(p.M)) if p.M.f else {}
    if p.q: S['atlas'] = quads(p.q)
    if p.k.get('mesh'): w, h, z = 1.5, 2.02, 0.06; pp = np.array([(-w, 0, z), (w, 0, z), (w, 0, z + h), (-w, 0, z + h)], float); S['chain'] = quads([(pp, np.array([0, -1.0, 0]), [(0, h / 0.5), (2 * w / 0.5, h / 0.5), (2 * w / 0.5, 0), (0, 0)], (0, 0), 0)])
    low = p.k.pop('low', None)
    if low is not None: S = {**{k + '@0': v for k, v in S.items()}, 'trim@1': arrays(low), 'trim@2': arrays(low)}; p.k['lod_of'] = 1
    if low is not None and p.q: S['atlas@1'] = S['atlas@2'] = S['atlas@0']
    Pv = np.vstack([s['P'] for k_, s in S.items() if k_[-2:] not in ('@1', '@2')]); lo, hi = Pv.min(0), Pv.max(0); c, h = (lo + hi) / 2, (hi - lo) / 2
    box = p.col or ([[*map(float, c), *map(float, h)]] if p.phys not in ('soft',) else []); meta = dict(phys=p.phys, mass=p.mass, snd=p.snd, dist=p.dist, box=[[round(float(v), 3) for v in b] for b in box], cyl=p.cyl, lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi], tris=int(sum(len(s['I']) for k_, s in S.items() if k_[-2:] not in ('@1', '@2'))), **p.k); write(f'{out}/{name}.bin', S, meta); return meta['tris']
REG = {}
def reg(f): REG[f.__name__] = f; return f
def run(names=None):
    import time
    from concurrent.futures import ProcessPoolExecutor
    names = names or list(REG); t = time.time()
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, names))
    print(len(names), 'props', round(time.time() - t, 1), 's', ' '.join(f'{n}:{k}' for n, k in zip(names, R)))
def one(n):
    try: return save(n, REG[n]())
    except Exception as e: import traceback; return 'FAIL ' + traceback.format_exc().strip().splitlines()[-1] + ' @' + traceback.format_exc().strip().splitlines()[-3][:160]
