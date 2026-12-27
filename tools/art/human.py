"""Human bodies from the CC0 MakeHuman/MPFB base mesh and shape targets. Metres, y up, facing +z, the body's left is +x."""
import numpy as np, json, gzip, os, functools, itertools
from collections import Counter
D = '/opt/src/mpfb2/src/mpfb/data/'
def _load():
    V, VT, G, g = [], [], {}, None
    for l in open(D + '3dobjs/base.obj'):
        t = l.split()
        if not t: continue
        if t[0] == 'v': V.append([float(x) for x in t[1:4]])
        elif t[0] == 'vt': VT.append([float(x) for x in t[1:3]])
        elif t[0] in 'go' and len(t) > 1: g = t[1]
        elif t[0] == 'f': q = [[int(x) if x else 0 for x in s.split('/')] for s in t[1:]]; G.setdefault(g, []).append(([a[0] - 1 for a in q], [a[1] - 1 if len(a) > 1 else 0 for a in q]))
    return np.array(V), np.array(VT), G
BV, BT, BG = _load()
@functools.lru_cache(None)
def target(p):
    f = D + 'targets/' + p + '.target.gz'
    if not os.path.exists(f): return None
    I, X = [], []
    for l in gzip.open(f, 'rt'):
        t = l.split()
        if len(t) == 4 and t[0].isdigit(): I.append(int(t[0])); X.append([float(x) for x in t[1:]])
    return np.array(I, int), np.array(X).reshape(-1, 3)
def part(v, names):                                          # piecewise mix of neighbouring shapes
    n = len(names) - 1; x = np.clip(v, 0, 1) * n; i = min(int(x), n - 1); f = x - i; return [(a, w) for a, w in ((names[i], 1 - f), (names[i + 1], f)) if w > 1e-4]
def body(sex=1.0, age=0.5, muscle=0.5, weight=0.5, height=0.5, prop=0.7, race=(0.34, 0.33, 0.33), cup=0.45, firm=0.6, detail=None):
    """sex 0 female .. 1 male; age 0.5 = 25 years, 1 = 90. detail: {'nose/nose-hump-incr': 0.4, 'eyes/*-eye-scale-incr': .3}"""
    V = BV.copy()
    def add(p, w):
        t = target(p)
        if t is not None and abs(w) > 1e-5: V[t[0]] += t[1] * w
    S = [(a, w) for a, w in (('female', 1 - sex), ('male', sex)) if w > 1e-4]; A = [('child', max(0, 1 - age / 0.5) if age < 0.5 else 0), ('young', 1 - abs(age - 0.5) / 0.5), ('old', max(0, (age - 0.5) / 0.5))]; A = [(a, w) for a, w in A if w > 1e-4]; M = part(muscle, ['minmuscle', 'averagemuscle', 'maxmuscle']); W = part(weight, ['minweight', 'averageweight', 'maxweight']); s = sum(race)
    for (g, a), (y, b) in itertools.product(S, A):
        for r, q in zip(('african', 'asian', 'caucasian'), race): add(f'macrodetails/{r}-{g}-{y}', a * b * q / s)
        for (m, c), (w, d) in itertools.product(M, W):
            k = a * b * c * d; add(f'macrodetails/universal-{g}-{y}-{m}-{w}', k); add(f'macrodetails/height/{g}-{y}-{m}-{w}-' + ('minheight' if height < 0.5 else 'maxheight'), k * abs(height - 0.5) * 2); add(f'macrodetails/proportions/{g}-{y}-{m}-{w}-' + ('uncommonproportions' if prop < 0.5 else 'idealproportions'), k * abs(prop - 0.5) * 2)
            if g == 'female':
                for (cn, e), (fn, f) in itertools.product(part(cup, ['mincup', 'averagecup', 'maxcup']), part(firm, ['minfirmness', 'averagefirmness', 'maxfirmness'])): add(f'breast/{g}-{y}-{m}-{w}-{cn}-{fn}', k * e * f)
    for p, w in (detail or {}).items():
        for q in ((p.replace('*', 'l'), p.replace('*', 'r')) if '*' in p else (p,)):
            assert target(q) is not None, q; add(q, w)
    V *= 0.1; b = idx('body'); V[:, 1] -= V[b, 1].min(); import handrest; return handrest.relax(V, _groups())
@functools.lru_cache(None)
@functools.lru_cache(None)
def _groups(): return {g: idx(g) for g in BG if g.startswith('joint')}
def idx(g): return np.unique([i for f, _ in BG[g] for i in f])
@functools.lru_cache(None)
def joint_ids(): return {g: np.unique([i for f, _ in fs for i in f]) for g, fs in BG.items() if g.startswith('joint')}
def joint(V, n): return V[joint_ids()[n]].mean(0)
# ------------------------------------------------------------------ skeleton: 33 bones, rest rotations all identity
SIDE = ('l', 'r')
BONES = [('pelvis', None, 'joint-pelvis'), ('spine1', 'pelvis', 'joint-spine-3'), ('spine2', 'spine1', 'joint-spine-2'), ('spine3', 'spine2', 'joint-spine-1'), ('neck', 'spine3', 'joint-neck'), ('head', 'neck', 'joint-head'), ('jaw', 'head', None)]
for s in SIDE: BONES += [(f'clav_{s}', 'spine3', f'joint-{s}-clavicle'), (f'uarm_{s}', f'clav_{s}', f'joint-{s}-shoulder'), (f'farm_{s}', f'uarm_{s}', f'joint-{s}-elbow'), (f'hand_{s}', f'farm_{s}', f'joint-{s}-hand'), (f'thumb_{s}', f'hand_{s}', f'joint-{s}-finger-1-2'), (f'index1_{s}', f'hand_{s}', f'joint-{s}-finger-2-1'), (f'index2_{s}', f'index1_{s}', f'joint-{s}-finger-2-2'), (f'grip1_{s}', f'hand_{s}', f'joint-{s}-finger-3-1'), (f'grip2_{s}', f'grip1_{s}', f'joint-{s}-finger-3-2')]
for s in SIDE: BONES += [(f'thigh_{s}', 'pelvis', f'joint-{s}-upper-leg'), (f'calf_{s}', f'thigh_{s}', f'joint-{s}-knee'), (f'foot_{s}', f'calf_{s}', f'joint-{s}-ankle'), (f'toe_{s}', f'foot_{s}', f'joint-{s}-foot-1')]
BI = {b[0]: i for i, b in enumerate(BONES)}
def skeleton(V):
    P = []
    for n, p, j in BONES:
        if n == 'jaw': e = (joint(V, 'joint-l-eye') + joint(V, 'joint-r-eye')) / 2; h = joint(V, 'joint-head'); P.append(np.array([0, e[1] - 0.030, (h[2] + e[2]) / 2 - 0.008])); continue
        if n.startswith(('grip1', 'grip2')): s = n[-1]; k = 1 if n[4] == '1' else 2; P.append(np.mean([joint(V, f'joint-{s}-finger-{q}-{k}') for q in (3, 4, 5)], 0)); continue
        P.append(joint(V, j))
    return np.array(P)
_MAP = {'Root': 'pelvis', 'pelvis': 'pelvis', 'spine_01': 'spine1', 'spine_02': 'spine2', 'spine_03': 'spine3', 'neck_01': 'neck', 'head': 'head'}
for s in SIDE: _MAP.update({f'clavicle_{s}': f'clav_{s}', f'upperarm_{s}': f'uarm_{s}', f'lowerarm_{s}': f'farm_{s}', f'hand_{s}': f'hand_{s}', f'thumb_01_{s}': f'hand_{s}', f'thumb_02_{s}': f'thumb_{s}', f'thumb_03_{s}': f'thumb_{s}', f'index_01_{s}': f'index1_{s}', f'index_02_{s}': f'index2_{s}', f'index_03_{s}': f'index2_{s}', f'thigh_{s}': f'thigh_{s}', f'calf_{s}': f'calf_{s}', f'foot_{s}': f'foot_{s}', f'ball_{s}': f'toe_{s}'}); _MAP.update({f'{f}_01_{s}': f'grip1_{s}' for f in ('middle', 'ring', 'pinky')}); _MAP.update({f'{f}_0{k}_{s}': f'grip2_{s}' for f in ('middle', 'ring', 'pinky') for k in (2, 3)})
@functools.lru_cache(None)
def weights():
    W = np.zeros((len(BV), len(BONES))); R = json.load(open(D + 'rigs/standard/weights.game_engine.json')); R = R.get('weights', R)
    for b, L in R.items():
        if b in _MAP:
            for i, w in L: W[int(i), BI[_MAP[b]]] += w
    J = json.load(open(D + 'rigs/standard/weights.default.json')); J = J.get('weights', J); jw = np.zeros(len(BV))
    for b in ('jaw', 'oris02', 'oris01', 'oris06.L', 'oris06.R', 'oris07.L', 'oris07.R', 'tongue00', 'tongue01', 'tongue02', 'tongue03', 'tongue04', 'tongue05.L', 'tongue05.R', 'tongue06.L', 'tongue06.R', 'tongue07.L', 'tongue07.R', 'special04'):
        for i, w in J.get(b, ()): jw[int(i)] += w * (1.0 if b not in ('oris06.L', 'oris06.R') else 1.0)
    for g in ('helper-lower-teeth', 'helper-tongue'): jw[idx(g)] = 1.0; W[idx(g)] = 0; W[idx(g), BI['head']] = 1
    for g in ('helper-upper-teeth', 'helper-l-eye', 'helper-r-eye'): W[idx(g)] = 0; W[idx(g), BI['head']] = 1
    h = W[:, BI['head']]; k = np.clip(jw, 0, 1) * h; W[:, BI['jaw']] = k; W[:, BI['head']] = h - k; s = W.sum(1, keepdims=True); return np.divide(W, s, out=np.zeros_like(W), where=s > 0)
# ---- the finer hand and the twist of the arms: bones behind the 33 that the recordings know; the motion core derives them (native/motion.cpp, "fine")
XB = []
for s in SIDE: XB += [(f'utw_{s}', f'uarm_{s}', f'joint-{s}-shoulder'), (f'ftw_{s}', f'farm_{s}', f'joint-{s}-elbow'), (f'thumb0_{s}', f'hand_{s}', f'joint-{s}-finger-1-1'), (f'thumb3_{s}', f'thumb_{s}', f'joint-{s}-finger-1-3'), (f'index3_{s}', f'index2_{s}', f'joint-{s}-finger-2-3')] + [(f'{n}{k}_{s}', f'{n}{k - 1}_{s}' if k > 1 else f'hand_{s}', f'joint-{s}-finger-{q}-{k}') for n, q in (('mid', 3), ('ring', 4), ('pink', 5)) for k in (1, 2, 3)]
XI = {**BI, **{b[0]: len(BONES) + i for i, b in enumerate(XB)}}
@functools.lru_cache(None)
def fine():
    """weights with every finger joint of its own (hands only; the twist of the arms is shared out at import, for clothes and skin alike)"""
    W = np.zeros((len(BV), len(XI))); W[:, :len(BONES)] = weights(); hand = [BI[f'{b}_{s}'] for s in SIDE for b in ('hand', 'thumb', 'index1', 'index2', 'grip1', 'grip2')]; own = W[:, hand].sum(1); W[:, hand] = 0; R = json.load(open(D + 'rigs/standard/weights.game_engine.json')); R = R.get('weights', R); X = np.zeros_like(W)
    for s in SIDE:
        m = {f'hand_{s}': 'hand', f'thumb_01_{s}': 'thumb0', f'thumb_02_{s}': 'thumb', f'thumb_03_{s}': 'thumb3', f'index_01_{s}': 'index1', f'index_02_{s}': 'index2', f'index_03_{s}': 'index3'}; m.update({f'{a}_0{k}_{s}': f'{b}{k}' for a, b in (('middle', 'mid'), ('ring', 'ring'), ('pinky', 'pink')) for k in (1, 2, 3)})
        for a, b in m.items():
            for i, w in R[a]: X[int(i), XI[f'{b}_{s}']] += w
    t = X.sum(1); k = t > 1e-6; X[k] *= (own[k] / t[k])[:, None]; return W + X
_L = [XI[b[0]] for b in BONES + XB if b[0].endswith('_l')]; _R = [XI[b[0][:-1] + 'r'] for b in BONES + XB if b[0].endswith('_l')]
def swap(W):
    """weights of the mirror picture"""
    o = W.copy(); l = [i for i in _L if i < W.shape[1]]; r = [i for i in _R if i < W.shape[1]]; o[:, l], o[:, r] = W[:, r], W[:, l]; return o
def top4(W):
    I = np.argsort(-W, 1)[:, :4]; X = np.take_along_axis(W, I, 1); X[X < 0.02] = 0; return I, X / np.maximum(X.sum(1, keepdims=True), 1e-9)
def tris(faces):
    F, T = [], []
    for f, t in faces:
        for k in range(1, len(f) - 1): F.append((f[0], f[k], f[k + 1])); T.append((t[0], t[k], t[k + 1]))
    return np.array(F, int).reshape(-1, 3), np.array(T, int).reshape(-1, 3)
def vnormals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
# ------------------------------------------------------------------ mesh reduction that keeps a subset of the original vertices
def reduce(P, F, goal, w=None, lock=None, seam=None, levels=(), idx=False):
    """Half-edge collapse with quadrics. P: positions (may carry extra columns), F: triangles; w: importance per vertex; seam: set of vertices that may only slide along the outline.
    -> list of triangle arrays for `goal` and each further level."""
    import heapq
    P3 = P[:, :3]; n = len(P); w = np.ones(n) if w is None else w; F = [tuple(f) for f in F]; VF = [set() for _ in range(n)]; alive = [True] * len(F); FF = [list(f) for f in F]
    for i, f in enumerate(F):
        for v in f: VF[v].add(i)
    Q = np.zeros((n, 4, 4)); X = P3[np.array(F)]; nn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ar = np.linalg.norm(nn, axis=1); u = nn / np.maximum(ar, 1e-14)[:, None]; pl = np.column_stack([u, -(u * X[:, 0]).sum(1)]); K = pl[:, :, None] * pl[:, None, :] * (ar / 2)[:, None, None]
    for k in range(3): np.add.at(Q, np.array(F)[:, k], K)
    E = {}
    for f in F:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): E[(min(a, b), max(a, b))] = E.get((min(a, b), max(a, b)), 0) + 1
    bd = np.zeros(n, bool); ar_m = ar.mean() / 2
    for (a, b), c in E.items():
        if c == 1:
            bd[a] = bd[b] = True; f = next(i for i in VF[a] & VF[b]); e = P3[b] - P3[a]; m = np.cross(e, u[f]); l = np.linalg.norm(m)
            if l > 1e-12: m /= l; q = np.append(m, -m @ P3[a]); k = np.outer(q, q) * (e @ e) * 6; Q[a] += k; Q[b] += k
    sE = seam if isinstance(seam, set) else set(); sV = Counter(v for e in sE for v in e); lock = np.zeros(n, bool) if lock is None else lock.copy()
    for v, c in sV.items():
        if c != 2 and not bd[v]: lock[v] = True
    ver = [0] * n; H = []
    nb = lambda v: {x for f in VF[v] for x in FF[f] if x != v}
    def cost(a, b):                                          # move a onto b
        h = np.append(P3[b], 1.0); q = Q[a] + Q[b]; d = P3[a] - P3[b]; return float(h @ q @ h) * (w[a] ** 2) + 1e-9 * float(d @ d) * w[a]
    def push(a):
        if lock[a]: return
        best = None
        for b in nb(a):
            if bd[a] and not (bd[b] and len(VF[a] & VF[b]) == 1): continue
            if a in sV and (min(a, b), max(a, b)) not in sE: continue
            c = cost(a, b)
            if best is None or c < best[0]: best = (c, b)
        if best: heapq.heappush(H, (best[0], a, best[1], ver[a]))
    for v in range(n):
        if VF[v]: push(v)
    cnt = len(F); out = []; goals = [goal] + list(levels)
    while goals:
        while cnt > goals[0] and H:
            c, a, b, vr = heapq.heappop(H)
            if ver[a] != vr or not VF[a] or not VF[b] or b not in nb(a): continue
            sh = VF[a] & VF[b]
            if len(nb(a) & nb(b)) != len(sh): ver[a] += 1; continue
            bad = False
            for f in VF[a] - sh:
                t = FF[f]; o = [P3[x] for x in t]; p = [P3[b] if x == a else P3[x] for x in t]; n0 = np.cross(o[1] - o[0], o[2] - o[0]); n1 = np.cross(p[1] - p[0], p[2] - p[0]); l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
                if l1 < 1e-10 or n0 @ n1 < 0.25 * l0 * l1: bad = True; break
            if bad: ver[a] += 1; heapq.heappush(H, (c * 40 + 1e-7, a, b, ver[a])) if c < 1e-3 else None; continue
            for f in sh: alive[f] = False; cnt -= 1; [VF[x].discard(f) for x in FF[f]]
            for f in list(VF[a]): FF[f][FF[f].index(a)] = b; VF[b].add(f)
            if a in sV:
                for e in [e for e in sE if a in e]:
                    o = e[0] if e[1] == a else e[1]; sE.discard(e)
                    if o != b: sE.add((min(o, b), max(o, b)))
            VF[a] = set(); Q[b] += Q[a]
            for x in nb(b) | {b}: ver[x] += 1; push(x)
        k = [i for i in range(len(FF)) if alive[i]]; r = np.array([FF[i] for i in k], int).reshape(-1, 3); out.append((r, np.array(k, int)) if idx else r); goals.pop(0)
    return out
# ------------------------------------------------------------------ rasterise vertex data into texture space
@functools.lru_cache(None)
def _rast():
    """small C helper, built on first use"""
    import ctypes, subprocess
    here = os.path.dirname(os.path.abspath(__file__)); so = os.path.join(here, '../../build/c/rast.so'); src = os.path.join(here, 'rast.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): os.makedirs(os.path.dirname(so), exist_ok=True); subprocess.run(['clang-18', '-O3', '-shared', '-fPIC', '-o', so, src, '-lm'], check=True)
    f = ctypes.CDLL(so).rast; q = np.ctypeslib.ndpointer; f.argtypes = [q('f4', flags='C'), q('i4', flags='C'), ctypes.c_int, q('f4', flags='C'), ctypes.c_int, ctypes.c_int, ctypes.c_int, q('f4', flags='C'), q('u1', flags='C')]; f.restype = None; return f
def raster(UV, F, A, size, grow=6):
    """UV in 0..1 (v down), A per-vertex attributes -> (h, w, k) image and coverage, padded outwards by `grow` pixels."""
    h, w = size if isinstance(size, tuple) else (size, size); A = np.ascontiguousarray(np.asarray(A, 'f4').reshape(len(UV), -1)); im = np.zeros((h, w, A.shape[1]), 'f4'); cv = np.zeros((h, w), 'u1'); P = np.ascontiguousarray((np.asarray(UV) * [w, h] - 0.5).astype('f4')); F = np.ascontiguousarray(np.asarray(F).reshape(-1, 3).astype('i4')); _rast()(P, F, len(F), A, A.shape[1], w, h, im, cv); cov = cv > 0
    from scipy.ndimage import distance_transform_edt
    if grow and cov.any() and not cov.all(): dist, (iy, ix) = distance_transform_edt(~cov, return_indices=True); g = dist <= grow if grow < 900 else np.ones_like(cov); g &= ~cov; im[g] = im[iy[g], ix[g]]
    return im, cov
def tangents(V, F, UV):
    """Unit directions of growing u and growing v per vertex."""
    e1, e2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]; d1, d2 = UV[F[:, 1]] - UV[F[:, 0]], UV[F[:, 2]] - UV[F[:, 0]]; r = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; r = np.where(np.abs(r) < 1e-12, 1e-12, r); t = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r[:, None]; b = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r[:, None]; a = np.linalg.norm(np.cross(e1, e2), axis=1)[:, None]; t = t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12) * a; b = b / np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-12) * a; T, B = np.zeros_like(V), np.zeros_like(V)
    for k in range(3): np.add.at(T, F[:, k], t); np.add.at(B, F[:, k], b)
    return T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12), B / np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-12)
def occlusion(P, N, V, F, rays=48, reach=0.35, seed=0):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    bvh = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = np.random.default_rng(seed).standard_normal((rays, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); o = np.ones(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        d = g + n * 1.02; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); s = Vector(p + n * 0.0012); h = 0.0
        for e in d:
            t = bvh.ray_cast(s, Vector(e), reach)[3]
            if t is not None: h += 1 - 0.7 * (t / reach) ** 0.5
        o[i] = 1 - h / rays
    return o
def view(meshes, path, views=((0, 0.05), (180, 0.05), (90, 0.05)), size=(520, 1000), span=1.95, cy=0.92, cx=0.0):
    """Quick shaded painter's view for checking. meshes: [(V, F, colour)]; views: (yaw degrees, pitch)."""
    from PIL import Image, ImageDraw
    w, h = size; im = Image.new('RGB', (w * len(views), h), (92, 104, 112)); d = ImageDraw.Draw(im); s = h / span
    for k, (yw, pt) in enumerate(views):
        a = np.radians(yw); R = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); Q = []
        for V, F, c in meshes:
            P = V @ R.T; P = P @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]).T; X = P[F]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); l = 0.35 + 0.65 * np.clip(n @ (np.array([0.35, 0.55, 0.75]) / 1.0), 0, 1); f = n[:, 2] > 0
            for p, z, b in zip(X[f], X[f][:, :, 2].mean(1), l[f]): Q.append((z, p, tuple(int(np.clip(x * b, 0, 255)) for x in c)))
        Q.sort(key=lambda q: q[0])
        for _, p, c in Q: d.polygon([(k * w + w / 2 + (x[0] - cx) * s, h / 2 - (x[1] - cy) * s) for x in p], fill=c)
    im.save(path)
