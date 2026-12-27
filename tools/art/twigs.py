"""Foliage pictures from scanned trees (Poly Haven, CC0): a bough is cut out of a crown and photographed onto the cells of the leaf sheet.
python3 twigs.py see <model>            -> overview;   python3 twigs.py [cells]  -> build/leaves/<cell>.npz in the format of leaves.py;   then python3 leaves.py pack"""
import sys, os, json, math, ctypes, numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); B_ = ROOT + '/build/leaves'; PM = '/opt/src/ph/models/'
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
C_ = ctypes.CDLL(ROOT + '/build/c/leafshot.so'); fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); LIN = np.array([(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in range(256)], 'f4')
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - 0.055)
def tree(n):
    """[(kind of material, P, UV, F)] of a scanned tree"""
    d = PM + n + '/'; g = json.load(open(d + n + '.gltf')); B = [np.memmap(os.path.join(d, os.path.basename(b['uri'])), 'u1', 'r') for b in g['buffers']]
    def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; off = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0); z = t.itemsize * k; assert s in (0, z); return np.frombuffer(B[v['buffer']][off:off + a['count'] * z].tobytes(), t).reshape(-1, k)
    out = []
    for nd in g['nodes']:
        if 'mesh' in nd:
            for p in g['meshes'][nd['mesh']]['primitives']: out.append((nd['name'], g['materials'][p['material']]['name'], acc(p['attributes']['POSITION']).astype('f4'), acc(p['attributes']['TEXCOORD_0']).astype('f4'), acc(p['indices']).reshape(-1, 3).astype('i4')))
    return out
TX = {}
def tex(n, mat):
    """RGBA picture of a material; without a cut-out map it is solid"""
    if (n, mat) in TX: return TX[n, mat]
    d = PM + n + '/'; k = mat[len(n):].strip('_'); k = {'branches': 'branches', 'trunk': 'trunk'}.get(k, k); L = [f for r in (d, d + 'textures/') if os.path.isdir(r) for f in [r + x for x in os.listdir(r)]]
    def find(w):
        for r in ('2k', '1k'):
            for key in ((k + '_') if k else '', {'branches': 'branch_', 'twigs': '', 'leaves': ''}.get(k, '')):
                for f in L:
                    if os.path.basename(f).startswith(f'{n}_{key}{w}_{r}'): return f
    c = find('diff'); a = find('alpha') or find('opacity'); im = np.asarray(Image.open(c).convert('RGB')); al = np.asarray(Image.open(a).convert('L').resize((im.shape[1], im.shape[0]), Image.BILINEAR)) if a else np.full(im.shape[:2], 255, 'u1'); 
    if a: im = clean(im, al)
    TX[n, mat] = np.ascontiguousarray(np.dstack([im, al]).astype('u1')); return TX[n, mat]
def clean(im, al, rim=3):
    """scans carry a dark rim inside their cut-out: colours come from a little further inside, and run on beyond the outline"""
    m = al >= 215; q = ndi.binary_erosion(m, iterations=rim); l = ndi.binary_dilation(q, iterations=rim + 3); q |= m & ~l; k = ndi.distance_transform_edt(~q, return_distances=False, return_indices=True); return im[k[0], k[1]]
class Pic:
    def __init__(s, w, h, px, ss=3, wrap=False): s.w, s.h, s.ss, s.wrap = w, h, ss, wrap; s.W, s.H = px[0] * ss, px[1] * ss; s.z = np.full(s.W * s.H, -1e9, 'f4'); s.c = np.zeros(s.W * s.H * 3, 'f4'); s.n = np.zeros(s.W * s.H * 3, 'f4'); s.px = px
    def add(s, T, V, UV, thr=0.45):
        """V = corners of the triangles (m, 3, 3) in picture space: metres right, up (0 at the bottom), towards the eye"""
        P = np.empty_like(V, 'f4'); P[..., 0] = (V[..., 0] / s.w + 0.5) * s.W; P[..., 1] = (1 - V[..., 1] / s.h) * s.H; P[..., 2] = V[..., 2]; g = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); g *= np.where(g[:, 2:] < 0, -1, 1); N = np.repeat(g[:, None], 3, 1).astype('f4'); P = np.ascontiguousarray(P, 'f4'); U = np.ascontiguousarray(UV, 'f4'); N = np.ascontiguousarray(N)
        C_.leafshot(len(P), fp(P), fp(U), fp(N), T.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)), T.shape[1], T.shape[0], s.W, s.H, int(s.wrap), ctypes.c_float(thr), fp(s.z), fp(s.c), fp(s.n), fp(LIN))
    def out(s, ao=0.05, deep=0.35, low=0.45):
        """albedo, normal (0..1), occlusion, cover at the size of the picture; the shade comes from how far a leaf lies behind its neighbourhood"""
        Z = s.z.reshape(s.H, s.W); K = Z > -1e8; C = s.c.reshape(s.H, s.W, 3); N = s.n.reshape(s.H, s.W, 3); zz = np.where(K, Z, 0); k = s.W / s.w * ao; m = 'wrap' if s.wrap else 'constant'; occ = np.zeros_like(Z)
        for f, w_ in ((0.5, 0.5), (1.6, 0.5)): w = ndi.gaussian_filter(K.astype('f4'), k * f, mode=m); b = ndi.gaussian_filter(zz, k * f, mode=m) / np.maximum(w, 1e-3); occ += w_ * np.clip((b - Z) / (ao * f * 1.6), 0, 1) * np.clip(w * 1.4, 0, 1)
        zt = np.quantile(Z[K], 0.97); A = np.clip(1 - 0.85 * occ, 0.12, 1) * np.clip(1 - (zt - Z) / deep * 0.45, low, 1); n = s.ss; q = lambda a: a.reshape(s.px[1], n, s.px[0], n, -1).mean((1, 3)); al = q(K.astype('f4')); e = np.maximum(al, 1e-4); return q(C * K[..., None]) / e, q((N * 0.5 + 0.5) * K[..., None]) / e, (q(np.where(K, A, 0)) / e)[..., 0], al[..., 0]
def show(p, path, bg=(150, 160, 170), size=None):
    c, n, a, al = p.out(); im = srgb(np.clip(c * (0.42 + 0.58 * a[..., None]), 0, 1)) * 255 * al[..., None] + np.array(bg) * (1 - al[..., None]); im = Image.fromarray(np.clip(im, 0, 255).astype('u1')); im = im.resize(size) if size else im; path and im.save(path, quality=90); return im
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def parts(P, F):
    """label of the connected piece of every triangle (one leaf, one twig)"""
    n = len(P); g = coo_matrix((np.ones(len(F) * 2, 'i1'), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)); return connected_components(g, False)[1][F[:, 0]]
KEEP = {}
def crown(n):
    """leaves with the middle of each, and the wood, of a scanned tree (first variant)"""
    if n in KEEP: return KEEP[n]
    M = tree(n); nm = M[0][0]; L, W = [], []
    for a, mat, P, U, F in M:
        if a != nm: continue
        leafy = mat.endswith(('leaves', 'twigs', 'twig')) and not (n == 'searsia_lucida' and mat.endswith('twigs'))
        if leafy: l = parts(P, F); c = P[F].mean(1); k = l.max() + 1; q = np.stack([np.bincount(l, c[:, j], k) for j in range(3)], 1) / np.maximum(np.bincount(l, minlength=k), 1)[:, None]; L.append((mat, P, U, F, q[l]))
        elif mat.endswith(('branches', 'twigs', 'bark')) or n == 'searsia_lucida':
            import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
            V = P[F]; g = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); sc = rs.EmbreeScene(); TriangleMesh(sc, V.astype('f4')); c = V.mean(1); a, b = (sc.run((c + s_ * g * 2e-4).astype('f4'), (s_ * g).astype('f4'), query='DISTANCE') for s_ in (-1, 1)); th = np.minimum(a, b); k = th < 0.013; W.append((mat, P, U, F[k], c[k]))
    KEEP[n] = (L, W); return KEEP[n]
def bough(n, o, v, L=1.1, wide=0.94, thick=0.24, seed=0, px=512, ss=3, fat=1.0, tone=None):
    """photograph of the bough that starts at o and runs along v; L = height of the picture in metres of the tree"""
    v = v / np.linalg.norm(v); u = np.cross((0, 1, 0), v); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 0.15 else np.array([1.0, 0, 0]); d = np.cross(u, v); r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4); R = np.stack([u, v, d]); p = Pic(L, L, (px, px), ss)
    lim = lambda t, s: (0.5 * wide * np.sin(np.pi * np.clip(0.06 + 0.92 * t, 0, 1) ** 0.72) * (1 + 0.14 * np.sin(t * 9 + ph[0] + s) + 0.08 * np.sin(t * 23 + ph[1] + 2 * s))) * fat
    for wood, Q in ((0, crown(n)[0]), (1, crown(n)[1])):
        for mat, P, U, F, c in Q:
            q = (c - o) @ R.T; t = q[:, 1] / L; x = q[:, 0] / L; k = (t > (-0.02 if wood else 0.05)) & (t < 0.955) & (np.abs(x) < np.minimum(lim(t, np.sign(x)), 0.462)) & (np.abs(q[:, 2]) < thick * (0.8 if wood else 1))
            if k.any(): V = ((P[F[k]] - o) @ R.T).astype('f4'); p.add(tex(n, mat), V, U[F[k]])
    return p
def tries(n, k=12, L=1.1, seed=1, thick=0.24):
    """directions from inside a crown to its rim that carry leaves all the way"""
    Q = crown(n)[0]; c = np.vstack([q[4][::7] for q in Q]); r = np.random.default_rng(seed); m = np.median(c, 0); out = []
    for i in range(400):
        e = c[r.integers(len(c))]; h = e - m; ln = np.linalg.norm(h * (1, 0.8, 1))
        if ln < np.quantile(np.linalg.norm((c - m) * (1, 0.8, 1), axis=1), 0.72): continue
        v = h / np.linalg.norm(h) + r.normal(0, 0.12, 3); v /= np.linalg.norm(v); out.append((e - v * L * 0.86, v))
        if len(out) == k: break
    return out
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'try':
    n = sys.argv[2]; L_ = float(sys.argv[3]); T = tries(n, 12, L_, int(sys.argv[4]) if len(sys.argv) > 4 else 1); W = Image.new('RGB', (300 * 6, 300 * 2))
    for i, (o, v) in enumerate(T): im = show(bough(n, o, v, L_, seed=i, px=300, ss=2), None); W.paste(im, (300 * (i % 6), 300 * (i // 6)))
    W.save(f'/tmp/claude-0/s/204506615364/scratchpad/try_{n}.jpg', quality=88); np.save(f'{B_}/try_{n}.npy', np.array([(o, v) for o, v in T]))
# ---------------------------------------------------------------- boughs put together from natural pieces
from scipy.spatial import cKDTree
rot = lambda a, ax: (lambda c, q: np.array([[1, 0, 0], [0, c, -q], [0, q, c]]) if ax == 0 else np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]]) if ax == 1 else np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]]))(math.cos(a), math.sin(a))
def sprigs(n, count=9, size=0.30, wide=0.13, seed=3):
    """natural ends of twigs: [(list of (material, corners, uv))], base at the origin, growing along +y, unit = metres of the tree"""
    L, W = crown(n); q = [np.unique(np.round(l[4], 5), axis=0) for l in L]; q = np.vstack(q); t = cKDTree(q); wood = np.vstack([w[4] for w in W]); r = np.random.default_rng(seed); best = []
    for b in wood[r.integers(len(wood), size=2600)]:
        i = t.query_ball_point(b, size * 1.05)
        if len(i) < 14: continue
        e = q[i] - b; v = e.mean(0); l = np.linalg.norm(v)
        if l < size * 0.22: continue
        v = v / l; h = e @ v; x = np.linalg.norm(e - h[:, None] * v, axis=1); a = (h > 0.02) & (h < size) & (x < wide); out = (~a) & (h < size * 1.0); best.append((a.sum() - 1.3 * out.sum() - 0.6 * (h[a] < size * 0.3).sum(), tuple(b), tuple(v)))
    best.sort(key=lambda z: -z[0]); P_, out = [], []
    for sc, b, v in best:
        b, v = np.array(b), np.array(v)
        if any(np.linalg.norm(b - c) < size * 0.8 for c in P_): continue
        P_.append(b); u = np.cross(v, (0.2, 1, 0.3)); u /= np.linalg.norm(u); d = np.cross(u, v); R = np.stack([u, v, d]); g = []
        for wood_, Q in ((0, L), (1, W)):
            for mat, P, U, F, c in Q:
                e = (c - b) @ R.T; k = (e[:, 1] > (-0.03 if wood_ else 0.0)) & (e[:, 1] < size) & (np.hypot(e[:, 0], e[:, 2]) < (wide * 0.8 if wood_ else wide))
                if k.any(): g.append((tex(n, mat), ((P[F[k]] - b) @ R.T).astype('f4'), U[F[k]].astype('f4')))
        out.append(g)
        if len(out) == count: break
    return out
# base and tip of the whole leaves in the photograph of the nettle (pixels of a 560 px copy), half width as a share of the length
LEAF = [((97, 85), (12, 74), 0.62), ((294, 118), (194, 160), 0.56), ((122, 208), (22, 236), 0.50), ((299, 215), (346, 322), 0.42), ((110, 352), (14, 346), 0.48), ((272, 468), (272, 350), 0.54), ((80, 464), (18, 456), 0.64), ((449, 471), (540, 482), 0.52), ((421, 350), (332, 410), 0.40)]
def leaves_of(n='nettle_plant'):
    """single whole leaves cut out of the photograph, base at the origin, along +y, length 1, folded along the midrib and arched"""
    T = tex(n, n).astype('f4'); H = T.shape[0]; f = H / 560; out = []
    for (bx, by), (tx, ty), w in LEAF:
        b, t = np.array([bx, by]) * f, np.array([tx, ty]) * f; y = t - b; L = np.linalg.norm(y); y /= L; x = np.array([-y[1], y[0]]); g = np.stack(np.meshgrid(np.linspace(-w, w, 200), np.linspace(1.06, -0.06, 224)), -1); q = b + g[..., :1] * L * x + g[..., 1:] * L * y; S = np.dstack([ndi.map_coordinates(T[..., k], (q[..., 1], q[..., 0]), order=1, mode='nearest') for k in range(4)]); green = (S[..., 1] > S[..., 2] * 1.10) & (S[..., 1] > 34) & (S[..., 3] > 120); l, _ = ndi.label(ndi.binary_opening(green, iterations=2)); m = l == np.bincount(l[70:150, 60:140].ravel())[1:].argmax() + 1; m = ndi.binary_fill_holes(ndi.binary_dilation(m, iterations=1)); k = ndi.distance_transform_edt(~ndi.binary_erosion(m, iterations=2), return_distances=False, return_indices=True); S = S[k[0], k[1]]; S[..., 3] = ndi.gaussian_filter(m.astype('f4'), 0.7) * 255; I = np.ascontiguousarray(np.clip(S, 0, 255).astype('u1'))
        gx, gy = np.linspace(-w, w, 7), np.linspace(-0.06, 1.06, 7); V, U = [], []; P = lambda a, c: (gx[a], gy[c], -0.42 * abs(gx[a]) - 0.22 * gy[c] ** 2 + 0.05 * math.sin(gy[c] * 7 + a)); R = lambda a, c: (a / 6, 1 - c / 6)
        for c in range(6):
            for a in range(6): V += [(P(a, c), P(a + 1, c), P(a + 1, c + 1)), (P(a, c), P(a + 1, c + 1), P(a, c + 1))]; U += [(R(a, c), R(a + 1, c), R(a + 1, c + 1)), (R(a, c), R(a + 1, c + 1), R(a, c + 1))]
        out.append((I, np.array(V, 'f4'), np.array(U, 'f4')))
    return out
def sector(n, var, az, half=52.0, reach=0.47, at=(0.0, 0.0), extra=()):
    """the branches of one side of a young conifer, seen from above, stem at the lower edge: what a bough of a big one looks like"""
    p = Pic(1, 1, (512, 512)); r = np.random.default_rng(2)
    for v_, az_, rc, dy in ((var, az, reach, 0.0),) + tuple(extra):
        M = [m for m in tree(n) if m[0].endswith(v_)]; a = math.radians(az_); v = np.array([math.cos(a), 0, math.sin(a)]); d = np.array([0, 1.0, 0]); u = np.cross(v, d); R = np.stack([u, v, d]); W = np.vstack([P for _, mat, P, U, F in M if mat.endswith(('branches', 'bark'))]); o = np.array([np.median(W[:, 0]), 0, np.median(W[:, 2])]); k_ = 0.95 / rc
        for _, mat, P, U, F in M:
            V = ((P - o) @ R.T)[F]; c = V.mean(1); g = (np.degrees(np.arctan2(np.abs(c[:, 0]), np.maximum(c[:, 1], 1e-6))) < half + 10 * np.sin(c[:, 1] * 40)) & (c[:, 1] > 0.0); V = V[g] * k_ + (0, 0.004 + dy, 0); e = (np.abs(V[..., 0]).max(1) < 0.49) & (V[..., 1].max(1) < 0.99); p.add(tex(n, mat), V[e].astype('f4') * np.array([1, 1, 0.5], 'f4'), U[F[g][e]])
    return p
def tube(p, B, rad, T, k=6):
    """a twig through the points B with the photographed bark T"""
    B = np.asarray(B, float); rad = np.broadcast_to(rad, len(B)); a = np.linspace(0, 2 * np.pi, k + 1); R = []
    for i in range(len(B)): d = B[min(i + 1, len(B) - 1)] - B[max(i - 1, 0)]; d /= np.linalg.norm(d); x = np.cross(d, (0, 0, 1.0)); x /= max(np.linalg.norm(x), 1e-6); y = np.cross(d, x); R.append(B[i] + rad[i] * (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)))
    V, U = [], []; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))] / 0.35
    for i in range(len(B) - 1):
        for j in range(k): A = (R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]); w = ((j / k * 0.25, ln[i]), ((j + 1) / k * 0.25, ln[i]), ((j + 1) / k * 0.25, ln[i + 1]), (j / k * 0.25, ln[i + 1])); V += [(A[0], A[1], A[2]), (A[0], A[2], A[3])]; U += [(w[0], w[1], w[2]), (w[0], w[2], w[3])]
    p.add(T, np.array(V, 'f4'), np.array(U, 'f4'))
def lay(p, g, at, R, sc):
    """set a piece; what would stick out of the picture is pushed back in and made a little smaller"""
    for t in range(7):
        Q = [(T, (V * sc) @ R.T.astype('f4') + np.asarray(at, 'f4'), U) for T, V, U in g]; A = np.vstack([q[1].reshape(-1, 3) for q in Q]); lo, hi = A.min(0), A.max(0)
        if lo[0] > -0.488 and hi[0] < 0.488 and hi[1] < 0.988 and lo[1] > 0.02: break
        at = np.asarray(at, float) + (max(0, -0.486 - lo[0]) - max(0, hi[0] - 0.486), max(0, 0.022 - lo[1]) - max(0, hi[1] - 0.986), 0); sc *= 0.96
    [p.add(*q) for q in Q]
def limb(r, kind):
    """the wood of a bough: main twig and side twigs (points), in a picture of 1 x 1 m"""
    ph = r.uniform(0, 6.28); t = np.linspace(0, 1, 9); bend = r.uniform(0.02, 0.05) * r.choice([-1, 1]); M = np.column_stack([bend * np.sin(t * 3 + ph) - bend * math.sin(ph), -0.02 + t * kind.get('top', 0.70), 0.03 * np.sin(t * 5 + ph)]); S = []; n = kind.get('n', 9)
    for i in range(n):
        f = i / max(n - 1, 1); y = kind.get('low', 0.14) + f * (kind.get('top', 0.70) - 0.05 - kind.get('low', 0.14)); b = np.array([np.interp(y, M[:, 1], M[:, k]) for k in range(3)]); sd = 1 if i % 2 else -1; a = math.radians(kind.get('a0', 66) * (1 - f) + kind.get('a1', 26) * f + r.normal(0, 5)); ln = kind.get('len', 0.40) * (0.86 + 0.5 * math.sin(math.pi * min(1, 0.25 + f * 0.75))) * r.uniform(0.86, 1.1) * (1 - 0.35 * f ** 3) if not kind.get('cone') else kind['len'] * (1 - 0.80 * f) * r.uniform(0.9, 1.08) + 0.03; s = np.linspace(0, 1, 6); up = kind.get('up', 0.16); dz = r.normal(0, 0.16)
        S.append(np.column_stack([b[0] + sd * math.sin(a) * ln * s, b[1] + math.cos(a) * ln * s + up * ln * s * s, b[2] + dz * ln * s]))
    return M, S
def wood(p, M, S, T, r0=0.0085): tube(p, M, np.linspace(r0, r0 * 0.35, len(M)), T); [tube(p, q, np.linspace(r0 * 0.5, r0 * 0.16, len(q)), T, 5) for q in S]
def along(q, s): i = s * (len(q) - 1); k = min(int(i), len(q) - 2); d = q[k + 1] - q[k]; return q[k] + d * (i - k), d / np.linalg.norm(d)
BARK = lambda: tex('island_tree_02', 'island_tree_02_branches')
def of_sprigs(n, seed, size=0.30, want=0.30, wide=0.13, kind={}, step=0.30, stamps=9, spin=3.14, first=0.30, bark=None):
    """a bough whose ends are natural twigs"""
    r = np.random.default_rng(seed); G = sprigs(n, stamps, size, wide); p = Pic(1, 1, (512, 512)); M, S = limb(r, kind); wood(p, M, S, bark() if bark else BARK()); sc = want / size
    for q in S + [M]:
        ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); top = q is M; ss = np.arange(0.62 if top else first, 1.01, step * want / ln)
        for j, s in enumerate(ss): b, d = along(q, min(s, 0.999)); a = math.atan2(d[0], d[1]); a += (0 if s > 0.93 else (1 if j % 2 else -1) * r.uniform(0.5, 0.95)); lay(p, G[int(r.integers(len(G)))], b, rot(-a, 2) @ rot(r.normal(0, 0.25), 0) @ rot(r.uniform(-spin, spin), 1), sc * r.uniform(0.82, 1.12))
    return p
def of_leaves(n, seed, size=0.085, gap=0.045, kind={}, droop=0.35):
    """a bough with single leaves set along its twigs"""
    r = np.random.default_rng(seed); G = leaves_of(n); p = Pic(1, 1, (512, 512)); M, S = limb(r, kind); wood(p, M, S, BARK())
    for q in S + [M[5:]]:
        ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); m = int(ln / gap)
        for j in range(m + 1):
            s = min(0.18 + 0.82 * j / max(m, 1), 0.999); b, d = along(q, s); a = math.atan2(d[0], d[1]) + (0 if j == m else (1 if j % 2 else -1) * r.uniform(0.6, 1.25)); g = G[int(r.integers(len(G)))]; lay(p, [g], b + (0, 0, r.normal(0, 0.012)), rot(-a, 2) @ rot(-droop + r.normal(0, 0.35), 0) @ rot(r.normal(0, 0.55), 1), size * r.uniform(0.7, 1.15) * (0.75 + 0.35 * math.sin(math.pi * s)))
    return p
def of_whole(n, var, w, h, tilt=0.0, yaw=0.0, px=(512, 512), base=0.02, grow=1.0):
    """a whole small plant, seen from the side or (tilt) from above"""
    p = Pic(w, h, px); T = tree(n); nm = sorted({m[0] for m in T}); nm = [q for q in nm if var in q][0]; A = np.vstack([m[2] for m in T if m[0] == nm]); c = (A.min(0) + A.max(0)) / 2; R = rot(tilt, 0) @ rot(yaw, 1); lo = ((A - (c[0], A[:, 1].min(), c[2])) @ R.T)[:, 1].min()
    for a, mat, P, U, F in T:
        if a == nm: p.add(tex(n, mat), (((P - (c[0], A[:, 1].min(), c[2])) @ R.T)[F] * grow - (0, lo * grow - base, 0)).astype('f4'), U[F])
    return p
def bush():
    p = Pic(0.92, 0.92, (512, 512)); T = tree('searsia_lucida'); r = np.random.default_rng(5)
    for var, x, z, yaw, g in (('_f_', 0.02, 0.0, 0.4, 1.10), ('_g_', -0.16, 0.10, 1.5, 0.92), ('_g_', 0.19, 0.08, 3.6, 0.86), ('_f_', -0.05, -0.16, 2.6, 1.02), ('_g_', 0.04, 0.16, 5.0, 0.78)):
        M = [m for m in T if var in m[0]]; A = np.vstack([m[2] for m in M]); c = (A.min(0) + A.max(0)) / 2; lean = rot(-x * 1.6, 2)
        for a, mat, P, U, F in M: V = ((((P - (c[0] * 0.4, A[:, 1].min(), c[2] * 0.4)) @ rot(yaw, 1).T) @ lean.T)[F] * g + (x * 0.35, 0.0, z)).astype('f4'); k = (np.abs(V[..., 0]).max(1) < 0.452) & (V[..., 1].max(1) < 0.91); p.add(tex('searsia_lucida', mat), V[k], U[F][k])
    return p
def apple():
    p = of_sprigs('searsia_lucida', 15, 0.24, 0.26, 0.10, dict(n=8, len=0.33, top=0.62), 0.34); r = np.random.default_rng(3); W, H = p.W, p.H; yy, xx = np.mgrid[0:H, 0:W]
    for x, y in ((-0.26, 0.60), (0.22, 0.66), (0.29, 0.36), (-0.17, 0.33), (0.03, 0.46), (-0.33, 0.44)):      # apples hang among the leaves
        R = 0.030 * r.uniform(0.9, 1.12); u = ((xx + 0.5) / W - 0.5 - x) / R; v = ((1 - (yy + 0.5) / H) - y) / R; k = u * u + v * v < 1; z = np.sqrt(np.maximum(1 - u * u - v * v, 0)); f = (k.ravel()) & (p.z < 0.03 + r.uniform(-0.03, 0.03) + (z * R).ravel()); red = np.clip(0.55 + 0.45 * u + 0.25 * v + 0.12 * np.sin(u * 9 + v * 4), 0, 1)[..., None]; col = (np.array([.42, .30, .07]) * (1 - red) + np.array([.36, .035, .025]) * red); p.c.reshape(-1, 3)[f] = col.reshape(-1, 3)[f]; p.n.reshape(-1, 3)[f] = np.stack([u, v, z], -1).reshape(-1, 3)[f]; p.z[f] = 0.03 + (z * R).ravel()[f]
    return p
def hedge():
    """a wall of leaves without a gap; carries on across its borders"""
    r = np.random.default_rng(21); p = Pic(0.92, 0.92, (512, 512), wrap=True); G = sprigs('island_tree_01', 12, 0.22, 0.11)
    for k in range(210): z = -0.50 * (1 - (k / 210) ** 1.8); [p.add(T, ((V * r.uniform(1.35, 1.75)) @ (rot(r.normal(0, 0.9), 2) @ rot(r.uniform(0.1, 0.8), 0) @ rot(r.uniform(0, 6.28), 1)).T.astype('f4') + np.array([a, b, z], 'f4')), U) for a, b in [r.uniform((-0.46, 0), (0.46, 0.92))] for T, V, U in G[int(r.integers(len(G)))]]
    return p
def tuft(seed, dry=False):
    """a clump of tall grass, 0.5 m wide and 1 m high"""
    r = np.random.default_rng(seed); p = Pic(0.5, 1.0, (256, 512)); T = [m for m in tree('grass_medium_01') if any(k in m[0] for k in ('tall', 'mid'))]; X = np.dstack([np.asarray(Image.open(PM + 'grass_medium_01/grass_medium_01_' + ('dry' if dry else 'diff') + '_2k.jpg').convert('RGB')), np.asarray(Image.open(PM + 'grass_medium_01/grass_medium_01_alpha_2k.png').convert('L').resize((2048, 2048)))]).astype('u1').copy(); X[..., :3] = clean(X[..., :3], X[..., 3], 4)
    for k in range(34 if dry else 44): nm, mat, P, U, F = T[int(r.integers(len(T)))]; x = r.normal(0, 0.055); h = float(P[:, 1].max()); R = rot(-x * 2.6 + r.normal(0, 0.10), 2) @ rot(r.uniform(0, 6.28), 1); lay(p, [(X, P[F].astype('f4'), U[F])], (x, 0.024, r.normal(0, 0.05)), R, r.uniform(0.62, 0.94) / h)
    return p
def bed():
    """a flower bed seen from the side: periwinkle behind, gazania and ursinia in front, a little white between"""
    r = np.random.default_rng(31); p = Pic(0.5, 1.0, (256, 512)); X = {}
    def put(n, var, x, z, h, yaw, lean=0.0):
        if n not in X: X[n] = tree(n)
        M = [m for m in X[n] if var in m[0]]; A = np.vstack([m[2] for m in M]); o = np.array([np.median(A[:, 0]), A[:, 1].min(), np.median(A[:, 2])]); sc = h / np.ptp(A[:, 1]); lay(p, [(tex(n, mat), (P - o)[F].astype('f4'), U[F]) for _, mat, P, U, F in M], (x, 0.024, z), rot(lean, 2) @ rot(yaw, 1), sc)
    for x, h, v in ((-0.12, 0.92, '_01_'), (0.10, 0.84, '_02_'), (-0.02, 0.74, '_03_'), (0.15, 0.62, '_04_'), (-0.16, 0.66, '_03_')): put('periwinkle_plant', v, x, -0.12, h, r.uniform(0, 6), -x * 0.4)
    for x, h, v in ((0.05, 0.60, '_small'), (-0.09, 0.52, '_small')): put('flower_heliophila', v, x, -0.03, h, r.uniform(0, 6))
    for x, h, v in ((-0.10, 0.44, '_g_'), (0.11, 0.42, '_f_'), (0.01, 0.36, '_h_'), (0.16, 0.30, '_e_'), (-0.17, 0.28, '_h_')): put('flower_gazania', v, x, 0.05, h, r.uniform(0, 6))
    for x, h, v in ((-0.03, 0.24, '_b_'), (0.09, 0.20, '_c_'), (-0.14, 0.20, '_a_')): put('flower_ursinia', v, x, 0.12, h, r.uniform(0, 6))
    yy, xx = np.mgrid[0:p.H, 0:p.W]; x = (xx + 0.5) / p.W - 0.5; y = 1 - (yy + 0.5) / p.H; low = 0.40 * np.abs(x) ** 1.7 + 0.022 * np.sin(x * 47) + 0.016 * np.sin(x * 111 + 1); p.z[(y < low).ravel()] = -1e9      # no straight lower edge
    return p
CELLS = dict(
 oak=lambda: of_sprigs('island_tree_01', 11, 0.28, 0.28, 0.12, dict(n=9, len=0.33, top=0.62), 0.42),
 plane=lambda: of_leaves('nettle_plant', 12, 0.150, 0.052, dict(n=9, len=0.38, top=0.66)),
 maple=lambda: of_leaves('nettle_plant', 13, 0.108, 0.036, dict(n=11, len=0.36, a0=64, top=0.68)),
 birch=lambda: of_sprigs('tree_small_02', 14, 0.24, 0.21, 0.11, dict(n=9, len=0.36, up=-0.14, a0=72, top=0.70), 0.46),
 spruce=lambda: sector('fir_sapling', '_a', 2, 50, 0.44, extra=(('_b', 28, 0.42, 0.01), ('_a', 128, 0.40, 0.0))),
 pine=lambda: sector('pine_sapling_small', '_a', 0, 56, 0.42, extra=(('_c', 90, 0.36, 0.02),)),
 flowers=bed, dense=hedge, grass=lambda: tuft(18), dune=lambda: tuft(19, True), apple=apple, shrub=bush, fern=lambda: of_whole('fern_02', '_b', 1.02, 1.02, tilt=0.62))
def want(nm):
    """mean colour (linear) the cell had so far: the trees keep their tone"""
    z = np.load(f'{B_}/{nm}_old.npz' if os.path.exists(f'{B_}/{nm}_old.npz') else f'{B_}/{nm}.npz'); al = z['m'][..., 2].astype('f8'); return (z['a'].astype('f8')).sum((0, 1)) / al.sum()
def bake(nm, keep=0.55):
    """photograph a cell, bring its mean colour half way to the one it had, store it in the format of leaves.py"""
    p = CELLS[nm](); c, n, ao, al = p.out(*({'dense': (0.05, 0.16, 0.10)}.get(nm, (0.035, 0.30)))); old = f'{B_}/{nm}_old.npz'
    if not os.path.exists(old): os.replace(f'{B_}/{nm}.npz', old)
    m = (c * al[..., None]).sum((0, 1)) / al.sum(); t = want(nm); t = {'apple': np.array([.085, .160, .034])}.get(nm, t); f = (t / m) ** {'dense': 0.9, 'dune': 0.35, 'grass': 0.4, 'flowers': 0.0, 'shrub': 0.95, 'apple': 0.85}.get(nm, keep); c = np.clip(c * f, 0, 1); k = al[..., None]; g = ((0.42 + 0.58 * ao) * al).sum() / al.sum(); c = np.clip(c * (0.86 / g), 0, 1);      # the shade that leaves.pack lays over it must not darken the whole
    np.savez_compressed(f'{B_}/{nm}.npz', a=(c * k).astype('f2'), n=(np.stack([n[..., 0], n[..., 2], n[..., 1]], -1) * k).astype('f2'), m=(np.stack([ao, ao * 0, np.ones_like(ao)], -1) * k).astype('f2')); print(nm, 'cover', round(float(al.mean()), 3), 'mean', m.round(3), 'aim', t.round(3), 'factor', f.round(2), flush=True)
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] not in ('see', 'try'): [bake(n) for n in sys.argv[1:]]
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'see':
    L = []
    for n in sys.argv[2:]:
        M = tree(n); nm = M[0][0]; M = [m for m in M if m[0] == nm]; A = np.vstack([m[2] for m in M]); lo, hi = A.min(0), A.max(0); c = (lo + hi) / 2; h = max(hi[1] - lo[1], hi[0] - lo[0], hi[2] - lo[2]) * 1.04; p = Pic(h, h, (560, 560), 2)
        for _, mat, P, U, F in M: V = (P - (c[0], lo[1] - 0.02 * h, c[2]))[F]; p.add(tex(n, mat), V, U[F])
        L.append(show(p, None)); print(n, np.round(hi - lo, 2), [(m[1], len(m[4])) for m in M], flush=True)
    W = Image.new('RGB', (560 * min(4, len(L)), 560 * ((len(L) + 3) // 4))); [W.paste(im, (560 * (i % 4), 560 * (i // 4))) for i, im in enumerate(L)]; W.save('/tmp/claude-0/s/204506615364/scratchpad/trees.jpg', quality=90)
