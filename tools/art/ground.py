"""16 ground materials (texture-array layers). A = albedo + height, B = normal.xy + roughness + AO."""
import sys, os, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from meshlib import srgb, to_srgb
R = 1024
def spec(beta, seed, sx=1.0, sy=1.0, res=R, lo=0):
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(res)[:, None] * sy; fx = np.fft.fftfreq(res)[None] * sx; k = np.sqrt(fx * fx + fy * fy); k[0, 0] = 1; a = k ** (-beta); a[k < lo / res] = 0; a[0, 0] = 0
    n = np.fft.ifft2(np.fft.fft2(r.standard_normal((res, res))) * a).real; return n / n.std()
def blur(a, s): return ndi.gaussian_filter(a, s, mode='wrap')
def worley(n, seed, res=R, k=2, jit=None):
    r = np.random.default_rng(seed); p = r.random((n, 2)) if jit is None else jit; t = cKDTree(p, boxsize=1.0); g = (np.arange(res) + 0.5) / res; X, Y = np.meshgrid(g, g); d, i = t.query(np.stack([X.ravel(), Y.ravel()], -1), k=k); return d.reshape(res, res, k), i.reshape(res, res, k), p
def lines(paths, width, res=R):
    im = Image.new('L', (res, res), 0); d = ImageDraw.Draw(im)
    for p in paths:
        for ox in (-res, 0, res):
            for oy in (-res, 0, res): d.line([(x * res + ox, y * res + oy) for x, y in p], fill=255, width=width)
    return np.asarray(im) / 255.0
def cracks(n, seed, ln=0.35, branch=0.35, step=0.012):
    r = np.random.default_rng(seed); out = []
    def walk(x, y, a, l):
        p = [(x, y)]
        while l > 0:
            a += r.normal(0, 0.42); x += math.cos(a) * step; y += math.sin(a) * step; p.append((x, y)); l -= step
            if r.random() < branch * step / 0.05 and l > 0.06: walk(x, y, a + r.choice([-1, 1]) * r.uniform(0.5, 1.2), l * 0.5)
        out.append(p)
    for _ in range(n): walk(r.random(), r.random(), r.random() * 6.28, ln * r.uniform(0.5, 1.4))
    return out
def normal(h, m, amp):
    """h height in 0..1 scaled by amp metres over a tile of m metres."""
    d = m / h.shape[0]; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * amp / (2 * d); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * amp / (2 * d); n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def pack(alb, h, n, ro, ao): return np.dstack([to_srgb(np.clip(alb, 0, 1)), np.clip(h, 0, 1)]), np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, np.clip(ro, 0.04, 1), np.clip(ao, 0, 1)])
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
def C(h): return srgb(h)[None, None] * np.ones((R, R, 1))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def asphalt(seed, old):
    agg = np.random.default_rng(seed).random((R, R)); agg = blur(agg, 0.75); agg = (agg - agg.mean()) / agg.std(); big = spec(1.7, seed + 1); mid = spec(1.1, seed + 2)
    v = 0.094 + 0.017 * agg + 0.006 * mid + 0.006 * big; light = S(1.5, 2.6, agg); v = v + light * 0.1; alb = v[..., None] * np.array([1.02, 1.0, 0.965]); h = 0.5 + 0.12 * agg + 0.05 * mid; ro = 0.88 + 0.04 * mid - 0.03 * light
    if old:
        im = Image.new('L', (R, R), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(seed + 9)
        for x, y, w, hh in ((0.08, 0.12, 0.3, 0.2), (0.55, 0.58, 0.24, 0.33)): d.rectangle([x * R, y * R, (x + w) * R, (y + hh) * R], fill=255)
        pt = np.asarray(im) / 255.0; pt = S(0.35, 0.65, blur(pt, 2) + 0.05 * mid); alb = mix(alb, alb * 0.62, pt); edge = np.clip(blur(pt, 1.5) * (1 - blur(pt, 1.5)) * 4, 0, 1); alb = mix(alb, C('#1b1b1b'), S(0.45, 0.9, edge) * 0.85); h = h + 0.18 * pt
        seal = S(0.25, 0.7, blur(lines(cracks(5, seed + 4, 0.9, 0.15), 9), 2.0)); alb = mix(alb, C('#191919'), seal * 0.9); ro = ro - 0.3 * seal; h = h + 0.1 * seal
    cr = blur(lines(cracks(16 if old else 5, seed + 3, 0.4), 2), 0.7); alb = mix(alb, C('#141312'), S(0.1, 0.7, cr) * 0.9); h = h - 0.7 * cr
    st = S(1.2, 2.6, spec(2.0, seed + 6)); alb = mix(alb, alb * 0.6, st * 0.6); ro = ro - 0.16 * st; return pack(alb, h, normal(h, 5.0, 0.006), ro, 1 - 0.5 * cr)
def slabs(nx, m, seed, col, joint=6, tone=0.12, stain=0.5, gum=60, crack=4, bev=5):
    g = np.arange(R); s = R // nx; dx = np.minimum(g % s, s - 1 - g % s); d = np.minimum(dx[None], dx[:, None]).astype(float); jt = S(joint * 0.35, joint * 0.5 + 1.0, d); edge = S(joint * 0.5, joint * 0.5 + bev, d); r = np.random.default_rng(seed); ton = r.normal(0, tone, (nx, nx)); T = ton[(g // s)[:, None], (g // s)[None]]
    fine = blur(r.random((R, R)), 0.8); fine = (fine - fine.mean()) / fine.std(); lo = spec(1.6, seed + 1); md = spec(0.9, seed + 2); alb = C(col) * (1 + T + 0.05 * fine + 0.045 * md + 0.06 * lo)[..., None]; st = S(0.7, 2.4, spec(1.9, seed + 3)); alb = mix(alb, alb * np.array([0.62, 0.6, 0.57]), st * stain); alb = mix(alb * 0.86, alb, S(0, 26, d)); alb = mix(C('#2d2a26'), alb, jt)
    h = 0.6 * edge + 0.06 * fine + 0.05 * md; cr = blur(lines(cracks(crack, seed + 5, 0.35, 0.2), 2), 0.7) if crack else 0 * d; alb = mix(alb, C('#2b2824'), S(0.12, 0.7, cr) * 0.85); h = h - 0.4 * cr
    im = Image.new('L', (R, R), 0); dr = ImageDraw.Draw(im); [dr.ellipse([x - q, y - q * 0.8, x + q, y + q * 0.8], fill=255) for x, y, q in zip(r.random(gum) * R, r.random(gum) * R, r.uniform(2.5, 5.5, gum))]; gm = blur(np.asarray(im) / 255.0, 0.9); alb = mix(alb, C('#35322e'), gm * 0.7); return pack(alb, np.clip(h, 0, 1), normal(h, m, 0.007), 0.83 + 0.04 * md + 0.06 * st, 0.55 + 0.45 * S(0, joint + 5, d))
def sand():
    rp = np.sin(2 * math.pi * (np.arange(R)[:, None] / R * 26 + 0.5 * spec(2.4, 31) + 0.22 * spec(1.8, 35))); f = blur(np.random.default_rng(3).random((R, R)), 0.6); f = (f - f.mean()) / f.std(); lo = spec(1.9, 33); h = 0.5 + 0.15 * rp * S(-1.3, 1.0, lo) + 0.07 * lo + 0.03 * f; alb = C('#bfa67d') * (1 + 0.05 * f + 0.055 * lo + 0.05 * rp)[..., None]; dk = S(2.3, 3.2, blur(np.random.default_rng(8).standard_normal((R, R)), 0.8) * 2.6); return pack(mix(alb, C('#6b5a45'), dk * 0.6), h, normal(h, 4.0, 0.035), 0.93 + 0 * h, 0.85 + 0.15 * rp)
def rock():
    d, i, _ = worley(70, 51); d2, i2, _ = worley(420, 52); wy = spec(1.5, 53, 1.0, 3.2); a = np.random.default_rng(5).random(420)[i2[..., 0]]; b = np.random.default_rng(6).random(70)[i[..., 0]]; cr = S(0, 0.035, d[..., 1] - d[..., 0]); cr2 = S(0, 0.014, d2[..., 1] - d2[..., 0]); f = spec(0.8, 54); h = np.clip(0.35 + 0.22 * b + 0.13 * a + 0.09 * wy + 0.03 * f - 0.25 * (1 - cr) - 0.1 * (1 - cr2), 0, 1); alb = mix(C('#6d665a'), C('#938a78'), 0.5 + 0.22 * wy + 0.35 * (b - 0.5)) * (1 + 0.09 * f + 0.2 * (a - 0.5))[..., None] * (0.55 + 0.45 * cr * (0.6 + 0.4 * cr2))[..., None]; alb = mix(alb, C('#58603c'), S(0.9, 2.0, spec(1.7, 57)) * 0.55); return pack(alb, h, normal(blur(h, 1.0), 8.0, 0.32), 0.9 + 0.03 * f, 0.5 + 0.5 * cr * cr2)
def roof():
    d, i, _ = worley(26000, 61); a = np.random.default_rng(7).random(26000)[i[..., 0]]; e = S(0, 0.0022, d[..., 1] - d[..., 0]); lo = spec(1.7, 63); alb = mix(C('#4a4742'), C('#8b867c'), a) * (0.45 + 0.55 * e)[..., None] * (1 + 0.08 * lo)[..., None]; seam = np.minimum(np.arange(R) % 256, 255 - np.arange(R) % 256)[:, None] * np.ones((1, R)); bare = S(0.9, 1.7, spec(1.8, 66)); alb = mix(alb, C('#2c2b2a') * (1 + 0.08 * lo)[..., None], bare); alb = mix(C('#232221'), alb, S(1, 5, seam)); h = 0.3 + 0.4 * a * e * (1 - bare); return pack(alb, h, normal(h, 5.0, 0.016), 0.93 - 0.2 * bare, 0.6 + 0.4 * e)
def dirt(col1, col2, seed, stones=5000):
    lo = spec(1.7, seed); md = spec(1.1, seed + 1); f = blur(np.random.default_rng(seed).random((R, R)), 0.7); f = (f - f.mean()) / f.std(); d, i, _ = worley(stones, seed + 3); rr = np.random.default_rng(seed + 4).random(stones); rad = 0.0008 + 0.0052 * rr ** 5; dome = np.clip(1 - (d[..., 0] / rad[i[..., 0]]) ** 2, 0, 1); alb = mix(C(col1), C(col2), 0.5 + 0.27 * lo) * (1 + 0.06 * f + 0.08 * md)[..., None]; st = S(0.05, 0.3, dome); tone = np.random.default_rng(seed + 5).uniform(0.7, 1.3, stones)[i[..., 0]]; alb = mix(alb, C('#857c6d') * tone[..., None], st * 0.85); h = 0.4 + 0.1 * lo + 0.07 * md + 0.03 * f + 0.4 * np.sqrt(dome) * rad[i[..., 0]] / 0.006; return pack(alb, h, normal(h, 4.0, 0.045), 0.95 + 0 * h, 0.75 + 0.25 * S(0, 0.004, d[..., 0]))
def field():
    y = np.arange(R)[:, None] / R; w = 0.012 * spec(2.2, 91); rows = 0.5 + 0.5 * np.cos(2 * math.pi * (y + w) * 8); A, B = dirt('#5a4632', '#6f5840', 92, 3500); h = 0.65 * rows + 0.35 * A[..., 3]; alb = srgb_img(A) * (0.72 + 0.4 * rows)[..., None]; r = np.random.default_rng(93); im = Image.new('RGBA', (R, R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(8):
        for q in range(150):
            x0 = r.random() * R; y0 = ((k + 0.0) / 8) * R + r.normal(0, 7)
            for _ in range(7): a = r.random() * 6.28; l = r.uniform(5, 15); c = r.choice([(84, 104, 48), (100, 118, 56), (70, 88, 42)]) if False else (int(70 + 36 * r.random()), int(92 + 36 * r.random()), int(42 + 18 * r.random())); [d.line([(x0 + ox, y0 + oy), (x0 + ox + math.cos(a) * l, y0 + oy + math.sin(a) * l)], fill=c + (255,), width=2) for ox in (-R, 0, R) for oy in (-R, 0, R)]
    L_ = np.asarray(im).astype(float) / 255; alb = mix(alb, srgb(L_[..., :3]), L_[..., 3]); h = np.clip(h + 0.2 * L_[..., 3], 0, 1); return pack(alb, h, normal(blur(h, 1), 6.0, 0.16), 0.95 + 0 * h, 0.6 + 0.4 * rows)
def srgb_img(A): return srgb(A[..., :3])
def granite():
    f = np.random.default_rng(15).random((R, R)); f = blur(f, 0.9); f = (f - f.mean()) / f.std(); lo = spec(1.6, 16); g = np.arange(R); s = R // 3; d = np.minimum(g % s, s - 1 - g % s)[None] * np.ones((R, 1)); jt = S(1, 4, d); alb = C('#8f8b84') * (1 + 0.13 * f + 0.06 * lo)[..., None]; alb = mix(C('#33302c'), alb, jt); h = 0.5 * jt + 0.05 * f; return pack(alb, h, normal(h, 3.0, 0.006), 0.78 + 0.04 * f, 0.6 + 0.4 * jt)

def geo(kind, m, seed):
    """Materials built from real scattered geometry and baked with Cycles."""
    import bpy; from meshlib import Mesh, Mat, to_blender, rotm; import baker, facades as F
    baker.reset(); M = Mesh(); r = np.random.default_rng(seed); M._rng = r; bed = {'grass': '#3a3a20', 'dry': '#5c4d34', 'setts': '#3b362f', 'herring': '#57493c', 'planks': '#171411', 'plaza': '#4b463e', 'gravel': '#6a6154'}[kind]
    # a rolling bed: x right, z up, -y towards camera
    n = 40; g = np.linspace(0, m, n + 1); bump = {'grass': 0.03, 'dry': 0.03, 'gravel': 0.015}.get(kind, 0); H = spec(1.8, seed + 1, res=n) * bump; H = np.pad(H, ((0, 1), (0, 1)), mode='wrap'); V = np.array([(x, -H[j, i], z) for j, z in enumerate(g) for i, x in enumerate(g)]); M.add(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], True, Mat(bed, 0.97, 0, 'concrete'))
    hb = lambda x, z: H[(z / m * n).astype(int) % n, (x / m * n).astype(int) % n]
    if kind in ('grass', 'dry'):
        N = 26000 if kind == 'grass' else 13000; x = r.random(N) * m; z = r.random(N) * m; a = r.random(N) * 2 * np.pi; clump = spec(1.4, seed + 2, res=256); dens = clump[(z / m * 256).astype(int) % 256, (x / m * 256).astype(int) % 256]; keep = r.random(N) < (0.75 + 0.25 * dens); x, z, a, dens = x[keep], z[keep], a[keep], dens[keep]; pal = ['#4c5e2a', '#5a6c31', '#6a7a3a', '#3f5226', '#7b8145'] if kind == 'grass' else ['#8b7d4c', '#9c8b57', '#6f6d3a', '#b09c66', '#5d6433']
        for xi, zi, ai, di in zip(x, z, a, dens):
            l = r.uniform(0.05, 0.12) * (1 + 0.25 * di); w = r.uniform(0.0035, 0.006); dx, dz = math.cos(ai), math.sin(ai); px, pz = -dz * w, dx * w; h0 = float(H[int(zi / m * n) % n, int(xi / m * n) % n]); lift = r.uniform(0.02, 0.05)
            P = [(xi - px, -h0, zi - pz), (xi + px, -h0, zi + pz), (xi + dx * l * 0.5 + px * 0.9, -h0 - lift, zi + dz * l * 0.5 + pz * 0.9), (xi + dx * l * 0.5 - px * 0.9, -h0 - lift, zi + dz * l * 0.5 - pz * 0.9), (xi + dx * l, -h0 - lift * r.uniform(0.6, 1.1), zi + dz * l)]; M.add(P, [(0, 1, 2, 3), (3, 2, 4)], False, Mat(pal[r.integers(len(pal))], 0.8, 0, 'smooth', 0, 0.2))
    if kind == 'gravel':
        N = 5200; import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); iv = np.array([v.co for v in bm.verts]); iff = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); pal = ['#8c8377', '#6e675c', '#a59b8a', '#59544c', '#7c6d5a']
        for _ in range(N): s = 0.008 + 0.03 * r.random() ** 3; x, z = r.random(2) * m; v = iv * s * np.array([1, 0.6, 1]) * r.uniform(0.7, 1.3, 3) * (1 + 0.16 * r.standard_normal((len(iv), 1))); an = r.random() * 6.28; v = v @ rotm('y', math.degrees(an)).T; M.add(v + (x, -s * 0.15, z), iff, True, Mat(pal[r.integers(5)], 0.9, 0, 'stone', 0, 0.2))
    if kind == 'setts':
        ny = 20; d = m / ny
        for j in range(ny):
            nx = 12; w = m / nx; off = (j % 2) * w / 2 + r.uniform(-0.01, 0.01)
            for i in range(nx): e = r.uniform(0, 0.012); M.box((i * w + off + 0.006, -0.03 - e, j * d + 0.006), ((i + 1) * w + off - 0.006, 0.05, (j + 1) * d - 0.006), 0.022, Mat(['#6d675e', '#7c756a', '#5d5850', '#837868'][r.integers(4)], 0.72, 0, 'stone', 0, 0.12), R=rotm('y', r.uniform(-1.5, 1.5)))
    if kind == 'herring':
        a = m / 24; b = 2 * a                                   # true 45-degree-free herringbone, period 4a
        for i in range(-2, 26):
            for j in range(-2, 26):
                k = (i - j) % 4
                if k == 0: M.box((i * a + 0.004, -0.03 - r.uniform(0, 0.005), j * a + 0.004), (i * a + b - 0.004, 0.02, j * a + a - 0.004), 0.008, Mat(['#8a5846', '#7a4c3d', '#95674f', '#6f463a'][(i * 7 + j * 13) % 4], 0.85, 0, 'brick', 0, 0.12), )
                if k == 3 : M.box((i * a + 0.004, -0.03 - r.uniform(0, 0.005), j * a + 0.004 ), (i * a + a - 0.004, 0.02, j * a + b - 0.004), 0.008, Mat(['#8a5846', '#7a4c3d', '#95674f', '#6f463a'][(i * 5 + j * 11) % 4], 0.85, 0, 'brick', 0, 0.12))
    if kind == 'planks':
        n = 24; w = m / n
        for j in range(n):
            c = r.random() * m
            for a_, b_ in ((c, c + m * 0.5), (c + m * 0.5, c + m)):
                M.box((a_ + 0.004, -0.03 - r.uniform(0, 0.004), j * w + 0.005), (b_ - 0.004, 0.02, (j + 1) * w - 0.005), 0.006, Mat(['#8d7b63', '#7b6a54', '#9a8970', '#6d5e4b'][r.integers(4)], 0.82, 0, 'planks', 0, 0.1)); [M.sphere(0.007, 6, (x, -0.034, j * w + w * q), mat=Mat('#3d3833', 0.5)) for x in (a_ + 0.05, b_ - 0.05) for q in (0.3, 0.7)]
    if kind == 'plaza':
        n = 5; w = m / n
        for i in range(n):
            for j in range(n):
                split = (i + j) % 3 == 0; c = ['#a89f8f', '#978d7e', '#b3aa9a', '#8b8478'][r.integers(4)]
                for k in range(2 if split else 1): M.box((i * w + 0.005, -0.03, j * w + 0.005 + k * w / 2), ((i + 1) * w - 0.005, 0.02, j * w + (k + 1) * w / (2 if split else 1) - 0.005), 0.007, Mat(c, 0.7, 0, 'stone', 0, 0.08))
    full = Mesh(); [full.merge(M, t=(dx, 0, dz)) for dx in (-m, 0, m) for dz in (-m, 0, m)] if kind in ('setts', 'herring', 'planks', 'plaza') else [full.merge(M, t=(dx, 0, dz)) for dx, dz in ((0, 0), (m, 0), (-m, 0), (0, m), (0, -m), (-m, -m), (m, m), (-m, m), (m, -m))]
    o = to_blender(full, 'g'); used = sorted({q.layer for q in full.mat}); F.SPEC['planks'] = (3, 40, 0.3, 0.0012, 0.08); slot = {}
    for l in used: o.data.materials.append(F.layer_mat(F.LAYERS[l], m, m)); slot[l] = len(slot)
    o.data.polygons.foreach_set('material_index', np.array([slot[q.layer] for q in full.mat], 'i')); baker.ortho(m, m, R); baker.ao_dist(0.06 if kind in ('grass', 'dry', 'gravel') else 0.05); out = []
    for c in range(3): baker.channel(c); out.append(baker.shoot(8 if c < 2 else 8))
    alb, nr, orm = out; q = nr * 2 - 1; q = np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1); q[..., 2] = np.maximum(q[..., 2], 0.35); q /= np.linalg.norm(q, axis=-1, keepdims=True); ao = np.clip(orm[..., 0], 0, 1); lo = spec(1.9, seed + 8); alb = alb * (0.35 + 0.65 * ao)[..., None] * (1 + 0.05 * lo)[..., None]
    if kind in ('setts', 'herring', 'plaza'): dk = S(0.8, 2.4, spec(1.9, seed + 9)); alb = mix(alb, alb * 0.6, dk * 0.6)
    return pack(alb, ao * 0.8 + 0.1, q, np.clip(orm[..., 1], 0.3, 1), ao)
JOBS = [('asphalt', lambda: asphalt(11, False)), ('asphalt_old', lambda: asphalt(21, True)), ('sidewalk', lambda: slabs(4, 6.0, 41, '#918c82')), ('concrete', lambda: slabs(2, 6.0, 45, '#8d887d', 5, 0.05, 0.75, 12, 9)), ('herring', lambda: geo('herring', 2.4, 70)), ('setts', lambda: geo('setts', 3.0, 71)), ('grass', lambda: geo('grass', 2.6, 72)), ('dry', lambda: geo('dry', 2.6, 73)), ('dirt', lambda: dirt('#6b5a43', '#85725a', 81)), ('sand', sand), ('rock', rock), ('roof', roof), ('planks', lambda: geo('planks', 3.6, 74)), ('field', field), ('plaza', lambda: geo('plaza', 4.0, 75)), ('granite', granite)]
TILE_M = [5, 5, 6, 6, 2.4, 3.0, 2.6, 2.6, 4, 4, 8, 5, 3.6, 6, 4, 3]
if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'ground'); os.makedirs(out, exist_ok=True); t0 = time.time()
    for i in ([int(a) for a in sys.argv[1:]] or range(16)):
        A, B = JOBS[i][1](); q = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8'); Image.fromarray(q(A), 'RGBA').save(f'{out}/A{i:02d}.png'); Image.fromarray(q(B), 'RGBA').save(f'{out}/B{i:02d}.png'); print('GROUND', i, JOBS[i][0], round(time.time() - t0, 1), flush=True)
