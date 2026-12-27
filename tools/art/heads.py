"""Heads: face shapes from the open base mesh, one shared light mesh for all of them, painted skin with brows, lips, stubble and lashes."""
import sys, os, json, zlib, pickle, numpy as np, bpy
import human as H
from human import BI, BG, BT, BV
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); OUT = ROOT + '/build/people/'; os.makedirs(OUT, exist_ok=True)
TX = '/opt/src/mpfb2/src/mpfb/data/textures/'; Z = 512
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
gs = lambda d, r: np.exp(-(d / r) ** 2)
def mask(n):
    im = np.asarray(Image.open(TX + n + '.jpg').convert('L')).astype('f4') / 255; return lambda uv: map_coordinates(im, [(1 - uv[..., 1]) * im.shape[0], uv[..., 0] * im.shape[1]], order=1, mode='nearest')
def noise(P, f, seed=0, oct=3):
    r = np.random.default_rng(seed); G = r.random((32, 32, 32)).astype('f4'); o = 0; a = 1.0; s = 0
    for k in range(oct): q = (P * f * 2 ** k) % 32; o = o + a * map_coordinates(G, [q[..., i] for i in range(3)], order=1, mode='grid-wrap'); s += a; a *= 0.5
    return o / s
# ---- texture layout: the base mesh's head island turned upright and stretched so the face gets most of the pixels
_wx = (np.array([0.140, 0.335, 0.385, 0.484, 0.583, 0.633, 0.828]), np.array([0.004, 0.170, 0.225, 0.5, 0.775, 0.830, 0.996])); _wy = (np.array([0.635, 0.76, 0.80, 0.955, 0.998]), np.array([0.004, 0.155, 0.225, 0.905, 0.996]))
def head_uv(t): return np.column_stack([np.interp(t[:, 1], *_wx), np.interp(t[:, 0], *_wy)])
def cache(name, fn):
    p = OUT + name + '.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    v = fn(); pickle.dump(v, open(p, 'wb')); return v
def split(faces, uvf):
    """Faces with texture indices -> meshed on (vertex, texture) pairs."""
    F, T = H.tris(faces); key = {}; X = []
    for f, t in zip(F, T): X.append([key.setdefault((a, b), len(key)) for a, b in zip(f, t)])
    K = np.array(list(key)); return K[:, 0], uvf(BT[K[:, 1]]), np.array(X, int)
def topo():
    """Head, neck, ears and mouth reduced once on an average face; every head shares it."""
    V = H.body(0.5, 0.5, 0.5, 0.45, 0.5); W = H.weights(); hw = W[:, [BI['head'], BI['jaw'], BI['neck']]].sum(1); F0 = BG['body']; nk = H.joint(V, 'joint-neck'); isl = lambda t: BT[t[0]]
    head, ears, mouth, chest = [], [], [], []
    for f, t in F0:
        u, v = BT[t[0]]; p = V[f]
        if u > 0.60 and v > 0.14 and p[:, 1].mean() > nk[1] - 0.12: head.append((f, t))
        elif u < 0.155 and 0.54 < v < 0.64: ears.append((f, t))
        elif u > 0.756 and v < 0.14: mouth.append((f, t))
        elif p[:, 1].min() > nk[1] - 0.165 and np.abs(p[:, 0]).max() < 0.155 and v > 0.7: chest.append((f, t))          # collar bones and nape, hidden or not by a collar
    def ear_uv(t): m = t[:, 0] > 0.0815; u = np.where(m, 0.163 - t[:, 0], t[:, 0]); return np.column_stack([0.872 + (u - 0.012) / 0.065 * 0.12, 0.885 + (0.633 - t[:, 1]) / 0.086 * 0.11])
    def chest_uv(t): return np.column_stack([0.006 + (t[:, 0] - 0.145) / 0.422 * 0.17, 0.885 + (0.975 - t[:, 1]) / 0.28 * 0.11])
    vi, uv, F = split(head, head_uv); ci, cu, C_ = split(chest, chest_uv); F = np.vstack([F, C_ + len(vi)]); vi = np.concatenate([vi, ci]); uv = np.vstack([uv, cu]); ei, eu, E = split(ears, ear_uv); mi, mu, M = split(mouth, lambda t: np.column_stack([0.46 + (t[:, 0] - 0.758) / 0.166 * 0.04, 0.006 + (t[:, 1]) / 0.136 * 0.03])); n = len(vi); m = n + len(ei)
    v = np.concatenate([vi, ei, mi]); U = np.vstack([uv, eu, mu]); A = np.vstack([F, E + n, M + m]); mo = np.arange(len(v)) >= m; cnt = np.bincount(v, minlength=len(BV)); seam = cnt[v] > 1; P = V[v]; el = H.joint(V, 'joint-l-eye'); er = H.joint(V, 'joint-r-eye')
    lip = mask('mpfb_lips'); w = np.ones(len(v)); de = np.minimum(np.linalg.norm(P - el, axis=1), np.linalg.norm(P - er, axis=1)); w += 5.0 * gs(de, 0.024); w += 3.5 * gs(np.linalg.norm((P - [0, el[1] - 0.075, el[2] + 0.02]) / [1.2, 1, 1], axis=1), 0.03); w += 2.2 * gs(np.linalg.norm(P - [0, el[1] - 0.035, el[2] + 0.035], axis=1), 0.03); w[mo] = 0.25; w[(P[:, 1] < nk[1] - 0.02)] = 0.5
    ea = (np.arange(len(v)) >= n) & ~mo; w[ea] = 1.3; L = H.reduce(P, A, 2500, w, seam, None, (900, 260)); return dict(v=v, uv=U, F=A, L=L, mouth=mo, ear=ea)
def face(name, sex, age, race, det, muscle=0.5, weight=0.5, body=None):
    b = dict(MALE if sex > 0.5 else FEMALE); V = H.body(sex, age, muscle, weight, b['height'], b['prop'], race, b['cup'], 0.6, det); R = REF[int(sex > 0.5)]()
    # sit the head on the shared body: blend to the reference body below the neck
    W = H.weights(); n0, n1 = H.joint(V, 'joint-head'), H.joint(R, 'joint-head'); V = V + (n1 - n0); y = R[:, 1]; nk = H.joint(R, 'joint-neck')[1]; k = sm(nk - 0.01, nk + 0.075, y)[:, None]; return R * (1 - k) + V * k
MALE = dict(height=0.56, prop=0.75, cup=0.5); FEMALE = dict(height=0.60, prop=0.8, cup=0.45)
import functools
@functools.lru_cache(None)
def refm(): return H.body(1, 0.5, 0.64, 0.52, MALE['height'], MALE['prop'], (0.3, 0.2, 0.5), MALE['cup'], 0.6)
@functools.lru_cache(None)
def reff(): return H.body(0, 0.5, 0.5, 0.42, FEMALE['height'], FEMALE['prop'], (0.3, 0.2, 0.5), FEMALE['cup'], 0.65)
REF = (reff, refm)
def paint(V, T, sex, age, k):
    """-> A (detail rgb around 0.5, hair mask), B (normal, AO, roughness)"""
    v, uv, F = T['v'], T['uv'], T['F']; P = V[v]; FB, _ = H.tris(BG['body']); NB = H.vnormals(V, FB); N = NB[v]; r = np.random.default_rng(zlib.crc32(k['name'].encode()))
    ao = H.occlusion(P, N, V, FB, 40, 0.10); T_, B_ = H.tangents(P, F, uv); L = T['L'][0]; Nl = H.vnormals(P, np.vstack([L]))
    # low mesh keeps the fine normals at its own vertices, so only the remainder between them goes into the normal map
    mh = np.zeros((len(v), 2)); f0 = {}
    for g, t in H.BG['body']:
        for a, b in zip(g, t): f0.setdefault(a, b)
    mh = BT[[f0[a] for a in v]]
    im, cov = H.raster(uv, F, np.hstack([P, N, ao[:, None], T_, B_, T['mouth'][:, None], T['ear'][:, None]]), Z, 999); lo, _ = H.raster(uv, L, np.hstack([N]), Z, 999); mu, _ = H.raster(uv, F, np.column_stack([mh]), Z, 999)
    p, n = im[..., :3], im[..., 3:6]; a = np.clip(im[..., 6], 0, 1); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6); nl = lo / np.maximum(np.linalg.norm(lo, axis=2, keepdims=True), 1e-6); t_, b_ = im[..., 7:10], im[..., 10:13]
    el, er = H.joint(V, 'joint-l-eye'), H.joint(V, 'joint-r-eye'); ez, ey = el[2], el[1]; ax = np.abs(p[..., 0]); x, y, z = p[..., 0], p[..., 1], p[..., 2]; front = sm(-0.2, 0.35, n[..., 2]); q = np.stack([ax, y, z], -1); D3 = lambda c, s=(1, 1, 1): np.linalg.norm((q - np.array(c)) / np.array(s), axis=-1)
    nos = y_of(V, 'nose'); mouth_y = lipline(V)[1]; C = np.full((Z, Z, 3), 0.5, 'f4'); fn = noise(p, 160, 3, 3)[..., None]; mo = noise(p, 38, 4, 3)[..., None]; C *= 1 + 0.10 * (fn - 0.5) + 0.12 * (mo - 0.5) * np.array([0.6, 1.0, 1.0])
    red = 0.55 * gs(D3((0.040, ey - 0.040, ez + 0.012), (1.1, 0.9, 1)), 0.024) + 0.65 * gs(D3((0, ey - 0.042, ez + 0.055)), 0.017) + 0.30 * gs(D3((0, mouth_y - 0.030, ez + 0.03)), 0.018) + 0.5 * im[..., 14] + 0.25 * gs(D3((0.03, ey, ez)), 0.022); red = np.clip(red, 0, 1)[..., None] * k.get('red', 1.0); C *= 1 + red * np.array([0.05, -0.11, -0.10])
    lips = np.clip(mask('mpfb_lips')(mu), 0, 1); lips = gaussian_filter(lips, 1.2)[..., None]; lc = np.array(k.get('lips', (1.00, 0.78, 0.76) if sex > 0.5 else (1.03, 0.68, 0.68))); C *= 1 + lips * 0.9 * (lc - 1); C *= 1 - 0.30 * gs(np.abs(y - mouth_y) / 0.0022, 1)[..., None] * sm(0.030, 0.022, ax)[..., None] * front[..., None] * sm(0.02, 0.05, z)[..., None] * k.get('lipline', 0.0)
    soc = gs(D3((0.032, ey + 0.002, ez + 0.005), (1.5, 0.85, 1)), 0.014)[..., None]; C *= 1 - soc * np.array([0.10, 0.17, 0.15]) * k.get('socket', 1.0); C *= 1 - 0.12 * age_(age) * noise(p, 90, 8, 2)[..., None]
    if sex < 0.5 and k.get('makeup', 0.5): C *= 1 - k.get('makeup', 0.5) * 0.28 * gs(D3((0.033, ey + 0.010, ez + 0.012), (1.7, 0.7, 1)), 0.0085)[..., None] * np.array([0.8, 1.0, 0.9])
    # lashes and lid line
    lash = np.concatenate([H.idx(g) for g in BG if 'eyelashes' in g]); tr = cKDTree(V[lash]); dl, _ = tr.query(p.reshape(-1, 3)); dl = dl.reshape(Z, Z); ln = gs(dl, 0.0019 if sex > 0.5 else 0.0025); C *= 1 - np.clip(ln * (0.70 if sex > 0.5 else 0.88), 0, 0.90)[..., None]
    # brows: short slanted hairs along an arch
    bw = k.get('brow', 1.0); t = np.clip((ax - 0.011) / 0.041, -0.2, 1.3); arch = ey + k.get('browh', 0) + (0.0148 + 0.0068 * sm(0.0, 0.62, t) - 0.0105 * np.clip(t - 0.66, 0, 1) if sex > 0.5 else 0.0165 + 0.0088 * sm(0.0, 0.66, t) - 0.0130 * np.clip(t - 0.68, 0, 1)); th = (0.0046 if sex > 0.5 else 0.0032) * bw * (1.12 - 0.75 * np.clip(t, 0, 1.2))
    ok = cov & (im[..., 13] < 0.5) & (im[..., 14] < 0.5) & (y > ey - 0.16); sg = np.sign(x); B_h = Hairs(p, n, ok, zlib.crc32(k['name'].encode())); band = np.exp(-(np.abs(y - arch) / (th * 0.72)) ** 2) * sm(-0.05, 0.10, t) * sm(1.18, 0.86, t) * sm(0.0, 0.03, z - ez + 0.03); i_ = B_h.roots(band * (1 - 0.35 * t.clip(0, 1)), int((330 if sex > 0.5 else 250) * min(bw, 1.5))); ti = t[tuple(B_h.ok[i_].T)]; dy = (y - arch)[tuple(B_h.ok[i_].T)]; sx = np.sign(B_h.P[i_][:, 0])
    B_h.grow(i_, B_h.r.uniform(0.0045, 0.0085, len(i_)) * (1 - 0.25 * ti.clip(0, 1)), lambda P_, N_, q: np.stack([sx * (0.35 + 0.9 * sm(0.05, 0.45, ti)), 1.05 - 1.35 * sm(0.0, 0.75, ti) - dy / 0.006 * 0.35, 0 * ti], 1), 4, 0.55, B_h.r.integers(150, 255, len(i_))); hair = noise(p, 330, 11, 2); m_h = np.clip(B_h.done() * 1.05 + 0.34 * band * min(bw, 1.2), 0, 0.93)
    beard = 0.0
    if sex > 0.5:
        jaw = sm(0.0, 0.020, (ey - 0.052) - y + 0.55 * np.clip(ax - 0.045, 0, 1)) * sm(-0.066, -0.046, y - mouth_y + 0.22 * np.clip(ez - 0.01 - z, 0, 1)) * sm(-0.088, -0.066, z - ez) * (1 - lips[..., 0]); mous = sm(0.034, 0.024, ax) * sm(mouth_y + 0.022, mouth_y + 0.014, y) * sm(mouth_y - 0.002, mouth_y + 0.002, y); chk = 1 - 0.75 * gs(D3((0.043, mouth_y + 0.018, ez)), 0.022); jaw = np.clip(jaw * chk + mous * 0.8, 0, 1) * (1 - lips[..., 0]); dots = sm(0.45, 0.72, noise(p, 620, 12, 1)); s = k.get('stubble', 0.35); C *= 1 - (jaw * s * 0.20)[..., None] * np.array([1.0, 0.9, 0.78]); beard = jaw ** 2 * np.clip(s * 0.55 * dots + max(0, s - 0.75) * 2.4 * sm(0.25, 0.6, noise(np.stack([x * 2, y * 0.6, z], -1), 420, 13, 2)), 0, 1); m_h = np.maximum(m_h, beard)
        if s > 0.6: C_h = Hairs(p, n, ok & (jaw > 0.05), 5 + zlib.crc32(k['name'].encode())); i_ = C_h.roots(jaw ** 1.6, int(2600 * min(s, 1.3))); C_h.grow(i_, C_h.r.uniform(0.0016, 0.0030 + 0.0022 * max(0, s - 0.8), len(i_)), lambda P_, N_, q: np.stack([P_[:, 0] * 4 + C_h.r.normal(0, 0.25, len(P_)), -np.ones(len(P_)), 0.2 + 0 * P_[:, 0]], 1), 2, 0.50, C_h.r.integers(110, 230, len(i_))); m_h = np.maximum(m_h, C_h.done() * 0.85)
    k.setdefault('round', sex < 0.5)
    # hairline: scalp tinted by the hair colour so thin spots never show bare skin
    hl = hairline(V, p, n, k); fz_ = z - ez; bk = sm(-0.10, -0.15, fz_); wb = 0.0035 * (noise(p, 120, 14, 2) - 0.5) * 2; sc = sm(0.001, 0.0135 + 0.010 * bk, hl + wb); m_h = np.maximum(m_h, sc * k.get('scalp', 0.92) * (0.82 + 0.18 * noise(np.stack([x, y * 0.4, z], -1), 420, 15, 2)))
    if k.get('scalp', 0.92) > 0.3:                                    # single hairs across the border, so that there is no edge
        D_h = Hairs(p, n, ok, 9 + zlib.crc32(k['name'].encode())); w_ = np.exp(-((hl + wb - 0.0055) / 0.0062) ** 2) * (hl > -0.0065); i_ = D_h.roots(w_, 4200); X_ = D_h.P[i_]; f_ = sm(-0.045, 0.0, X_[:, 2] - ez); lo_ = sm(ey + 0.012, ey - 0.012, X_[:, 1]); jt = D_h.r.normal(0, 0.28, (len(i_), 3)); D_h.grow(i_, D_h.r.uniform(0.004, 0.0105, len(i_)), lambda P_, N_, q: np.stack([P_[:, 0] * 5, 1.0 * f_ * (1 - lo_) - 1.15 * lo_ - 0.35 * (1 - f_), -0.55 - 0.3 * (1 - f_)], 1) + jt, 4, 0.55, D_h.r.integers(90, 235, len(i_))); m_h = np.maximum(m_h, D_h.done() * 0.86)
    if age > 0.62: ca = sm(0.55, 0.9, age); wr = np.abs(np.sin((y * 1.0 + 0.004 * np.sin(x * 70)) * 520)); fore = sm(ey + 0.036, ey + 0.045, y) * sm(ey + 0.085, ey + 0.07, y) * sm(0.05, 0.03, ax) * (1 - sc); C *= 1 - 0.10 * ca * (fore * sm(0.25, 0.0, wr))[..., None]
    for _ in range(int(k.get('moles', 3))): c = P[r.integers(0, len(P))]; C *= 1 - 0.45 * gs(np.linalg.norm(p - c, axis=-1), 0.0014)[..., None]
    if k.get('freckles'): C *= 1 - k['freckles'] * 0.30 * (sm(0.60, 0.72, noise(p, 300, 16, 1)) * gs(D3((0.026, ey - 0.030, ez + 0.02), (1.4, 0.8, 1)), 0.022))[..., None] * np.array([0.6, 0.9, 1.0])
    for sc_ in k.get('scar', ()): a0, a1 = np.array(sc_[0]) + [0, ey, ez], np.array(sc_[1]) + [0, ey, ez]; d = a1 - a0; tt = np.clip(((p - a0) @ d) / (d @ d), 0, 1); dd = np.linalg.norm(p - (a0 + tt[..., None] * d), axis=-1); C *= 1 + (gs(dd, 0.0013) * 0.28)[..., None] * np.array([1.0, 0.5, 0.5]); m_h *= 1 - gs(dd, 0.0022)
    C *= (0.62 + 0.38 * a)[..., None] * (1 - 0.10 * (1 - a)[..., None] * np.array([0, 1, 1])); C[im[..., 13] > 0.5] = (0.20, 0.07, 0.07); m_h[im[..., 13] > 0.5] = 0
    # normals: leftover of the fine surface plus pores
    hgt = -0.5 * fn[..., 0] * (1 - lips[..., 0]) - 1.2 * lips[..., 0] * noise(np.stack([x * 4, y * 0.8, z], -1), 260, 17, 2) + 1.4 * m_h * hair; hgt = gaussian_filter(hgt, 0.6); gx, gy = np.gradient(hgt, axis=1), np.gradient(hgt, axis=0); nx = ((n - nl) * t_).sum(-1) * 1.0 - gx * 0.30; ny = ((n - nl) * b_).sum(-1) * 1.0 - gy * 0.30; oil = 0.62 - 0.10 * gs(D3((0, ey - 0.03, ez + 0.05), (0.8, 2.2, 1)), 0.03) - 0.05 * gs(D3((0, ey + 0.05, ez + 0.03), (2, 1, 1)), 0.03) - 0.12 * lips[..., 0] + 0.06 * (fn[..., 0] - 0.5); oil = np.where(m_h > 0.5, 0.75, oil)
    A = np.dstack([np.clip(C, 0, 1), np.clip(m_h, 0, 1)]); Bm = np.dstack([np.clip(0.5 + 0.5 * nx, 0, 1), np.clip(0.5 + 0.5 * ny, 0, 1), a, np.clip(oil, 0, 1)])
    # eye patch in a free corner: the iris fills four fifths of it
    s = 48; Y, X = np.mgrid[0:s, 0:s]; X = (X + 0.5) / s * 2 - 1; Y = (Y + 0.5) / s * 2 - 1; R_ = np.hypot(X, Y); an = np.arctan2(Y, X); ic = np.array(k.get('iris', (0.30, 0.17, 0.08))); fib = 0.72 + 0.5 * np.abs(np.sin(an * 11 + 3 * np.sin(an * 5))) * sm(0.2, 0.7, R_); wh = np.ones((s, s, 3)) * (0.72, 0.68, 0.65) * (1 - 0.35 * sm(0.80, 1.0, R_))[..., None]; w = sm(0.80, 0.70, R_)[..., None]; e = wh * (1 - w) + (ic * fib[..., None] * (1.12 - 0.85 * sm(0.50, 0.74, R_))[..., None]) * w; e *= (1 - sm(0.32, 0.25, R_))[..., None]; x0, y0 = 398, 463; A[y0:y0 + s, x0:x0 + s, :3] = np.clip(e, 0, 1); A[y0:y0 + s, x0:x0 + s, 3] = 0; Bm[y0:y0 + s, x0:x0 + s] = (0.5, 0.5, 1, 0.08)
    A[474:508, 92:126] = (0.66, 0.62, 0.54, 0); Bm[474:508, 92:126] = (0.5, 0.5, 1, 0.35); return A, Bm
pi_ = np.pi
class Hairs:
    """Draws single hairs on the skin: every hair walks over the surface of the head and is carried over into the texture."""
    def __init__(s, p, n, ok, seed):
        s.ok = np.argwhere(ok); s.P = p[ok]; s.N = n[ok]; s.tree = cKDTree(s.P); s.r = np.random.default_rng(seed); s.k = 4; s.im = Image.new('L', (Z * s.k, Z * s.k), 0); from PIL import ImageDraw; s.d = ImageDraw.Draw(s.im)
    def roots(s, w, n):
        """n texels drawn with weight w (Z, Z)"""
        q = w[tuple(s.ok.T)]; q = q / max(q.sum(), 1e-9); return s.r.choice(len(q), n, p=q)
    def grow(s, i, L, steer, segs=5, width=0.62, ink=255, taper=0.6):
        """i: root texels, L: lengths, steer(p, n, t) -> direction"""
        P, N = s.P[i].copy(), s.N[i]; X = [s.xy(P)]
        for j in range(segs):
            d = steer(P, N, (j + 0.5) / segs); d = d - N * (d * N).sum(1, keepdims=True); d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); P = P + d * (L / segs)[:, None]; _, q = s.tree.query(P); P = P - s.N[q] * ((P - s.P[q]) * s.N[q]).sum(1, keepdims=True); N = s.N[q]; X.append(s.xy(P))
        X = np.stack(X, 1); st = np.linalg.norm(np.diff(X, axis=1), axis=2); k = s.k; w = np.broadcast_to(width, (len(i),)); v = np.broadcast_to(ink, (len(i),))
        for a in range(len(i)):
            for j in range(segs):
                if st[a, j] < 9: s.d.line([tuple(X[a, j] * k), tuple(X[a, j + 1] * k)], fill=int(v[a]), width=max(1, int(round(w[a] * k * (1 - taper * j / segs)))))
    def xy(s, P):
        D_, q = s.tree.query(P, k=3); w = 1 / (D_ + 1e-5); w /= w.sum(1, keepdims=True); c = s.ok[q].astype(float); far = np.abs(c - c[:, :1]).max((1, 2)) > 6; w[far] = (1, 0, 0); e = (c * w[..., None]).sum(1); return e[:, ::-1] + 0.5
    def done(s): return np.asarray(s.im).astype('f4').reshape(Z, s.k, Z, s.k).mean((1, 3)) / 255
def lipline(V):
    """Middle of the closed mouth."""
    ids = np.array(sorted({i for f, _ in BG['body'] for i in f})); f0 = {}
    for g, t in BG['body']:
        for a, b in zip(g, t): f0.setdefault(a, b)
    m = mask('mpfb_lips')(BT[[f0[i] for i in ids]]); L = ids[(m > 0.5)]; L = L[np.abs(V[L, 0]) < 0.004]; z = V[L, 2]; q = L[z < z.max() - 0.007]; q = q if len(q) else L; return np.array([0, V[q, 1].mean(), z.max()])
def age_(a): return max(0.0, (a - 0.5) / 0.5)
def y_of(V, n): return 0
def ears(V):
    """the two outer ears: points of the base mesh that turn with the ear"""
    i, q = [], []
    for s_ in 'lr': a, d = H.target(f'ears/{s_}-ear-wing-incr'); m = np.linalg.norm(d, axis=1); i.append(np.asarray(a)[m > 0.1 * m.max()])
    return V[np.concatenate(i)]
def unroll(V, p, k):
    """the head rolled out flat: way around it from the middle of the forehead, height over the eyes"""
    el = H.joint(V, 'joint-l-eye'); a, b, c = k.get('skull', (0.0745, 0.096, -0.0725)); t = np.linspace(0, pi_, 600); s = np.concatenate([[0], np.cumsum(np.hypot(a * np.cos(t[:-1]), b * np.sin(t[:-1])) * np.diff(t))])
    return np.interp(np.arctan2(np.abs(p[..., 0]) / a, (p[..., 2] - el[2] - c) / b), t, s), p[..., 1] - el[1], (lambda x: np.interp(np.arcsin(np.clip(x / a, 0, 1)), t, s)), (lambda z: np.interp(np.arccos(np.clip((z - c) / b, -1, 1)), t, s))
def drawn_line(V, p, k):
    """distance to a hairline given as points: ('x', distance from the middle, height) in front, ('z', depth, height) at the side; heights over the eyes. Positive inside the hair"""
    import shapely
    s, y, fx, fz = unroll(V, p, k); Q = np.array([[fx(a) if w == 'x' else fz(a), h] for w, a, h in k['line']]); E = np.vstack([[2 * Q[0] - Q[1]], Q, [2 * Q[-1] - Q[-2]]]); t = np.linspace(0, 1, 24, endpoint=False)[:, None]
    C = np.vstack([0.5 * (2 * E[i] + (E[i + 1] - E[i - 1]) * t + (2 * E[i - 1] - 5 * E[i] + 4 * E[i + 1] - E[i + 2]) * t ** 2 + (3 * E[i] - E[i - 1] - 3 * E[i + 1] + E[i + 2]) * t ** 3) for i in range(1, len(E) - 2)] + [Q[-1:]])
    C = np.vstack([[-1, C[0, 1]], C, [C[-1, 0] + 1, C[-1, 1]]]); d_ = np.linalg.norm(np.diff(C, axis=0), axis=1); D = np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(min(l, 0.3) / 0.0003)))[:, None] for a, b, l in zip(C[:-1], C[1:], d_)]); q = np.column_stack([s.ravel(), y.ravel()]); d = cKDTree(D).query(q, workers=4)[0]; poly = shapely.Polygon(np.vstack([C, [C[-1, 0], 2], [-1, 2]])); shapely.prepare(poly); return np.where(shapely.contains_xy(poly, q[:, 0], q[:, 1]), d, -d).reshape(s.shape)
def hairline(V, p, n, k):
    """Signed distance-like field, positive inside the hair area."""
    if 'line' in k: return drawn_line(V, np.asarray(p, float), k)
    el = H.joint(V, 'joint-l-eye'); top = V[H.idx('body'), 1].max(); x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; hh = k.get('hair_h', 0.056); fz = el[2] + 0.0; pk = k.get('peak', 0.5); front = el[1] + hh + (0.010 * np.cos(np.clip(x / 0.055, 0, 1.6) * pi_) * pk if k.get('round') else (-0.0030 * gs(x, 0.013) + 0.0100 * gs(x - 0.040, 0.0125)) * (0.35 + pk))
    ear = np.array([0.075, el[1] - 0.012, el[2] - 0.085]); t = (el[2] - 0.012 - z)                                       # distance behind the brow line
    line = np.where(t < 0.030, front - 0.3 * np.clip(x - 0.045, 0, 1), np.interp(t, [0.030, 0.050, 0.068, 0.085, 0.110, 0.19], [hh + el[1] - 0.012, el[1] + 0.014, el[1] - 0.018, el[1] + 0.012, el[1] - 0.035, el[1] - 0.076])); return y - line
# ------------------------------------------------------------------ writing parts
SKIN, HAIR, TOP, BOT, EXT = 1, 2, 3, 4, 5                    # tint slots
CLOTH, KSKIN, KHAIR, KEYE, PLAIN, GLOW = range(6)            # material kinds
EXPR = ('blink', 'smile', 'mad', 'fear')
XU = 'expression/units/caucasian/'
XT = dict(blink={'eye-left-closure': 1.0, 'eye-right-closure': 1.0}, smile={'mouth-corner-puller': 0.75, 'eye-left-slit': 0.25, 'eye-right-slit': 0.25, 'mouth-upward-retraction': 0.12}, mad={'eyebrows-left-down': 1.25, 'eyebrows-right-down': 1.25, 'nose-compression': 0.45, 'nose-left-elevation': 0.35, 'nose-right-elevation': 0.35, 'mouth-compression': 0.25, 'mouth-depression': 0.75, 'eye-left-slit': 0.3, 'eye-right-slit': 0.3}, fear={'eyebrows-left-inner-up': 0.8, 'eyebrows-right-inner-up': 0.8, 'eye-left-opened-up': 0.7, 'eye-right-opened-up': 0.7, 'mouth-depression': 0.4})
def shapes(v):
    o = {}
    for n, m in XT.items():
        D_ = np.zeros_like(BV)
        for t, w in m.items(): i, d = H.target(XU + t); D_[i] += d * w * 0.1
        o[n] = D_[v]
    return o
def rows(P, N, U, slot, kind, W, I, C=None):
    n = len(P); b, w = H.top4(W); return dict(P=P, N=N, U=U, V=np.column_stack([np.full(n, slot), np.broadcast_to(kind, (n,))]), C=np.ones((n, 4)) if C is None else C, B=b, W=w, I=np.asarray(I, int).reshape(-1, 3))
def join(L):
    L = [l for l in L if len(l['I'])]; o = 0; I = []
    for l in L: I.append(l['I'] + o); o += len(l['P'])
    d = {**{k: np.vstack([l[k] for l in L]) for k in 'PNUVCBW'}, 'I': np.vstack(I)}
    if any('X' in l for l in L): d['X'] = {e: np.vstack([l['X'][e] if 'X' in l else np.zeros_like(l['P']) for l in L]) for e in EXPR}
    return d
def compact(d):
    u, inv = np.unique(d['I'], return_inverse=True); o = {**{k: d[k][u] for k in 'PNUVCBW'}, 'I': inv.reshape(-1, 3)}
    if 'X' in d: o['X'] = {e: x[u] for e, x in d['X'].items()}
    return o
def shape_normals(P, N, I, X):
    """The normals of a face once it has moved by X. The engine keeps the normals of a blend shape as unit vectors, so it needs the whole normal, not the change."""
    I = np.asarray(I).reshape(-1, 3); _, w = np.unique(np.round(P * 1e6).astype(np.int64), axis=0, return_inverse=True); w = w.reshape(-1); F = w[I]; m = w.max() + 1
    def vn(Q):
        a = np.zeros((m, 3)); n = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])
        for j in range(3): np.add.at(a, F[:, j], n)
        return (a / np.maximum(np.linalg.norm(a, axis=1), 1e-20)[:, None])[w]
    a = vn(P.astype(np.float64)); b = vn(P.astype(np.float64) + X); still = np.linalg.norm(a - b, axis=1) < 1e-4; c = np.cross(a, b); d = (a * b).sum(1)          # turn the painted normal the way the surface turned
    R = N + np.cross(c, N) + np.cross(c, np.cross(c, N)) / np.maximum(1 + d, 0.15)[:, None]; R /= np.maximum(np.linalg.norm(R, axis=1), 1e-9)[:, None]; return np.where(still[:, None], N, R)
def write_part(name, lods, A, B, meta):
    """lods: list of {'body': rows, 'hair': rows}; winding is flipped here for the engine."""
    import struct
    blob = bytearray(); Hd = dict(name=name, meta=meta, lods=[])
    for S in lods:
        d = {}
        for k, v in S.items():
            v = compact(v); e = dict(n=len(v['P']), i=int(v['I'].size))
            for a, t in (('P', '<f4'), ('N', '<f4'), ('U', '<f4'), ('V', '<f4'), ('C', 'u1'), ('B', '<i4'), ('W', '<f4'), ('I', '<i4')):
                x = v[a]; x = (np.clip(x, 0, 1) * 255 + 0.5) if a == 'C' else (x[:, [0, 2, 1]] if a == 'I' else x); b = np.ascontiguousarray(x, t).tobytes(); blob += b'\0' * (-len(blob) % 4); e[a] = [len(blob), len(b)]; blob += b
            for q in (EXPR if 'X' in v else ()):
                for t_, x_ in (('X_', v['X'][q]), ('Y_', shape_normals(v['P'], v['N'], v['I'], v['X'][q]))): b = np.ascontiguousarray(x_, '<f4').tobytes(); blob += b'\0' * (-len(blob) % 4); e[t_ + q] = [len(blob), len(b)]; blob += b
            d[k] = e
        Hd['lods'].append(d)
    h = json.dumps(Hd).encode(); h += b' ' * (-len(h) % 4); open(OUT + name + '.bin', 'wb').write(b'SLP1' + struct.pack('<I', len(h)) + h + bytes(blob))
    if A is not None: Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(OUT + name + '_a.png'); Image.fromarray((np.clip(B, 0, 1) * 255 + 0.5).astype('u1'), 'RGBA').save(OUT + name + '_b.png')
def eyeball(c, r, n, m, W0):
    """Front of an eyeball with a gentle corneal bulge; texture radius follows the angle from the gaze axis."""
    P, N, U, I = [], [], [], []
    A_ = [0, 0.27, 0.52, 0.80, 1.2, 1.75] if m == 5 else [0, 0.52, 1.0, 1.75]
    for i in range(m + 1):
        a = A_[i]
        for j in range(n): t = 2 * pi_ * j / n; d = np.array([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)]); b = 1 + 0.075 * max(0.0, 1 - (a / 0.52) ** 2); P.append(c + d * r * b); N.append(d); q = a / 0.52 * 0.76 if a < 0.52 else min(0.76 + 0.2 * (a - 0.52), 0.97); U.append(((422 + 23 * q * np.cos(t)) / Z, (487 - 23 * q * np.sin(t)) / Z))
    for i in range(m):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; I += [(a, a + n, b + n), (a, b + n, b)]
    return rows(np.array(P), np.array(N), np.array(U), 0, KEYE, np.tile(W0, (len(P), 1)), I)
def head(name, sex, age, race, det, **k):
    T = cache('topo', topo); V = face(name, sex, age, race, det, k.pop('muscle', 0.5), k.pop('weight', 0.5)); k['name'] = name; A, B = paint(V, T, sex, age, k); FB, _ = H.tris(BG['body']); NB = H.vnormals(V, FB); W = H.weights(); v = T['v']; L = []; hd = np.eye(len(H.BONES))[BI['head']]
    for i, F in enumerate(T['L']):
        S = [rows(V[v], NB[v], T['uv'], SKIN, KSKIN, W[v], F)]; S[0].update({'X': shapes(v)} if i == 0 else {})
        if i < 2:
            for s in 'lr': g = H.idx(f'helper-{s}-eye'); c = (V[g].max(0) + V[g].min(0)) / 2; r = (V[g, 1].max() - V[g, 1].min()) / 2; S.append(eyeball(c, r * 0.985, 12 if i == 0 else 7, 5 if i == 0 else 3, hd))
        if i == 0:
            for g in ('helper-upper-teeth', 'helper-lower-teeth'): f, _ = H.tris(BG[g]); u = np.unique(f); ff = H.reduce(V, f, 60)[0]; n = H.vnormals(V, f); S.append(rows(V[u], n[u], np.tile((109 / Z, 491 / Z), (len(u), 1)), 0, PLAIN, W[u], np.searchsorted(u, ff)))
        L.append(dict(body=join(S)))
    R = REF[int(sex > 0.5)](); q = v[(~T['mouth']) & (~T['ear'])]; q = q[R[q, 1] > H.joint(R, 'joint-l-eye')[1] + 0.01]; q = q[R[q, 2] < H.joint(R, 'joint-l-eye')[2] + 0.01]; fit = [np.polyfit(R[q, i], V[q, i], 1) for i in range(3)]; return V, L, A, B, [float(f[0]) for f in fit] + [float(f[1]) for f in fit]
