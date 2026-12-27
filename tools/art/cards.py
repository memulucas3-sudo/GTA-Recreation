"""Tufts of real grass for the game: scanned plants (Poly Haven, CC0) are planted in short rows and photographed from the side.
python3 cards.py            -> build/leaves/grassy.png (1024 x 1024: 2 columns, 4 rows of 1.2 m x 0.6 m; rows: meadow, lawn, dry, weeds) + grassy.mip (mip chain that keeps its cover)"""
import sys, os, json, struct, math, numpy as np
from PIL import Image
PM = '/opt/src/ph/models/'; O = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'leaves')); CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def model(n):
    """[(name, P, UV, F)] of a scanned model, every piece at its own origin, y up"""
    d = PM + n + '/'; g = json.load(open(d + n + '.gltf')); B = [open(os.path.join(d, os.path.basename(b['uri'])), 'rb').read() for b in g['buffers']]
    def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = CT[a['componentType']]; k = NC[a['type']]; off = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0); z = np.dtype(t).itemsize * k; b = B[v['buffer']]; return np.frombuffer(b, t, a['count'] * k, off).reshape(-1, k) if s in (0, z) else np.stack([np.frombuffer(b, t, k, off + s * j) for j in range(a['count'])])
    out = []
    for nd in g['nodes']:
        if 'mesh' in nd:
            for p in g['meshes'][nd['mesh']]['primitives']: out.append((nd['name'], acc(p['attributes']['POSITION']).astype('f8'), acc(p['attributes']['TEXCOORD_0']).astype('f8'), acc(p['indices']).reshape(-1, 3).astype(int)))
    return out
class Shot:
    """Collects placed plants and draws them flat, from the side, with their own colours"""
    def __init__(s, w=1.2, h=0.6, px=(512, 256), ss=3): s.w, s.h, s.px, s.ss = w, h, px, ss; s.L = []
    def put(s, m, tex, x, z, yaw, sc=1.0, lean=0.0, shade=1.0, y=0.0): s.L.append((m, tex, x, z, yaw, sc, lean, shade, y))
    def draw(s):
        W, H = s.px[0] * s.ss, s.px[1] * s.ss; C = np.zeros((H, W, 3)); Zb = np.full((H, W), -1e9); A = np.zeros((H, W), bool)
        for m, (T, Al), x, z, yaw, sc, lean, shade, y in s.L:
            _, P, U, F = m; c, s_ = math.cos(yaw), math.sin(yaw); X = (P[:, 0] * c + P[:, 2] * s_) * sc; D = (-P[:, 0] * s_ + P[:, 2] * c) * sc; Y = P[:, 1] * sc; X = X + Y * lean + x; D = D + z; sx = (X / s.w + 0.5) * W; sy = (1 - (Y + y) / s.h) * H; th, tw = T.shape[:2]
            for f in F:
                ax, ay, bx, by, cx, cy = sx[f[0]], sy[f[0]], sx[f[1]], sy[f[1]], sx[f[2]], sy[f[2]]; x0, x1 = int(max(min(ax, bx, cx), 0)), int(min(max(ax, bx, cx) + 1, W - 1)); y0, y1 = int(max(min(ay, by, cy), 0)), int(min(max(ay, by, cy) + 1, H - 1)); d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5); u = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / d; v = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / d; w = 1 - u - v; k = (u >= -0.002) & (v >= -0.002) & (w >= -0.002)
                if not k.any(): continue
                q = u * D[f[0]] + v * D[f[1]] + w * D[f[2]]; zb = Zb[y0:y1 + 1, x0:x1 + 1]; k &= q > zb
                if not k.any(): continue
                tu = u * U[f[0], 0] + v * U[f[1], 0] + w * U[f[2], 0]; tv = u * U[f[0], 1] + v * U[f[1], 1] + w * U[f[2], 1]; i = (np.mod(tv, 1) * th).astype(int) % th; j = (np.mod(tu, 1) * tw).astype(int) % tw; k &= Al[i, j] > 0.45
                if not k.any(): continue
                zb[k] = q[k]; hh = (u * (Y[f[0]] + y) + v * (Y[f[1]] + y) + w * (Y[f[2]] + y)); lo = np.clip(hh / 0.16, 0, 1); dp = np.clip((q + 0.22) / 0.44, 0, 1); sh = shade * (0.46 + 0.54 * lo ** 0.8) * (0.70 + 0.30 * dp); C[y0:y1 + 1, x0:x1 + 1][k] = (T[i, j] * sh[..., None])[k]; A[y0:y1 + 1, x0:x1 + 1][k] = True
        n = s.ss; a = A.astype(float).reshape(s.px[1], n, s.px[0], n).mean((1, 3)); c = (C * A[..., None]).reshape(s.px[1], n, s.px[0], n, 3).mean((1, 3)) / np.maximum(a, 1e-6)[..., None]; return c, a
lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - 0.055)
def tex(n, dry=False):
    d = PM + n + '/'; f = d + n + ('_dry_2k.jpg' if dry else '_diff_2k.jpg'); a = np.asarray(Image.open(f).convert('RGB'), float) / 255; al = np.asarray(Image.open(d + n + '_alpha_2k.png').convert('L').resize((a.shape[1], a.shape[0])), float) / 255; from twigs import clean; a = clean(a, al * 255, 4); return lin(a), al
def row(S, r, sets, n, depth=0.20, edge=0.50, bow=1.0):
    """n plants along the row, fewer and lower towards its ends"""
    for k in range(n):
        ms, t, sc, up = sets[int(r.choice(len(sets), p=[q[3] for q in sets]))][:4] if len(sets[0]) == 4 else None; x = r.uniform(-edge, edge); m = ms[int(r.integers(len(ms)))]; f = 1 - bow * 0.45 * (abs(x) / edge) ** 2; S.put(m, t, x, r.uniform(-depth, depth), r.uniform(0, 6.283), sc * f * r.uniform(0.78, 1.18), r.normal(0, 0.10) + 0.10 * x / edge, r.uniform(0.82, 1.12))
def fill(c, a, n=60):
    """colours carried on beyond the outline"""
    from scipy import ndimage as ndi
    i = ndi.distance_transform_edt(a < 0.25, return_distances=False, return_indices=True); return c[i[0], i[1]]
def main():
    r = np.random.default_rng(12); G1, G2, GB = model('grass_medium_01'), model('grass_medium_02'), model('grass_bermuda_01'); t1, t2, tb = tex('grass_medium_01'), tex('grass_medium_02'), tex('grass_bermuda_01'); d1, d2 = tex('grass_medium_01', True), tex('grass_medium_02', True); sel = lambda M, *w: [m for m in M if any(k in m[0] for k in w)]
    N, W_, D_, C_ = model('nettle_plant'), model('weed_plant_02'), model('dandelion_01'), model('celandine_01'); tn, tw, td, tc = tex('nettle_plant'), tex('weed_plant_02'), tex('dandelion_01'), tex('celandine_01'); F_, tf = model('fern_02'), tex('fern_02'); hi = lambda M: [(m[0], round(float(m[1][:, 1].max()), 2), round(float(np.ptp(m[1][:, 0])), 2), len(m[3])) for m in M]
    for n, M in (('g1', G1), ('g2', G2), ('gb', GB), ('nettle', N), ('weed', W_), ('dandelion', D_), ('celandine', C_), ('fern', F_)): print(n, hi(M)[:20])
    tall, mid, big = sel(G1, 'tall'), sel(G1, 'mid', 'large'), sel(G2, '_d', '_e', '_c'); sh = []
    for k in range(2):                                       # meadow
        S = Shot(); row(S, r, [(tall, t1, 1.75, 0.34), (mid, t1, 1.9, 0.30), (big, t2, 1.35, 0.36)], 74); k and [S.put(D_[int(r.integers(len(D_)))], td, x, 0.22, r.uniform(0, 6), 1.5) for x in (-0.3, 0.05, 0.36)]; sh.append(S)
    for k in range(2): S = Shot(1.2, 0.3); row(S, r, [(mid, t1, 1.15, 0.50), (sel(G1, 'small', 'tiny'), t1, 1.5, 0.30), (sel(G2, '_a', '_b'), t2, 1.0, 0.20)], 105, 0.12, 0.52, 0.6); sh.append(S)      # lawn: 1.2 m x 0.3 m
    for k in range(2): S = Shot(); row(S, r, [(tall, d1, 1.95, 0.50), (mid, d1, 1.8, 0.18), (big, d2, 1.45, 0.32)], 66 if k else 58); sh.append(S)      # dry
    S = Shot(); row(S, r, [(tall, t1, 1.5, 0.45), (mid, t1, 1.7, 0.55)], 34); [S.put(N[int(r.integers(len(N)))], tn, x, r.uniform(-0.1, 0.1), r.uniform(0, 6), r.uniform(0.8, 1.1)) for x in (-0.36, -0.12, 0.14, 0.38)]; sh.append(S); S = Shot(); row(S, r, [(tall, t1, 1.5, 0.45), (mid, t1, 1.7, 0.55)], 36); [S.put(F_[int(r.integers(len(F_)))], tf, x, r.uniform(-0.1, 0.1), r.uniform(0, 6), r.uniform(0.55, 0.8)) for x in (-0.25, 0.22)]; [S.put(C_[int(r.integers(len(C_)))], tc, x, 0.2, r.uniform(0, 6), 1.6) for x in (-0.05, 0.42, -0.45)]; sh.append(S)
    from concurrent.futures import ThreadPoolExecutor
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as X: R = X.map(shoot, sh)
    np.savez(O + '/grassy.npz', c=np.stack([c for c, _ in R]).astype('f4'), a=np.stack([a for _, a in R]).astype('f4')); tone()
def tone(hue=0.40):
    """the sheet: how light a blade is against the mean of its picture, and a little of its own hue; the land gives the colour"""
    Q = np.load(O + '/grassy.npz'); R = list(zip(Q['c'].astype('f8'), Q['a'].astype('f8'))); LU = np.array([0.2126, 0.7152, 0.0722])
    A = np.zeros((1024, 1024, 4)); M_ = []
    for k, (c, a) in enumerate(R):
        a[:2] = 0; a[:, :1] = 0; a[:, -1:] = 0; m = (c * a[..., None]).sum((0, 1)) / a.sum(); M_.append(m.round(4).tolist()); y, x = (k // 2) * 256, (k % 2) * 512; c = fill(c, a); lc = np.maximum(c @ LU, 1e-4)[..., None]; lm = m @ LU; h_ = np.clip((c / lc) / (m / lm), 0.35, 2.4) ** hue; h_ /= (h_ @ LU)[..., None]; rat = (lc / lm) ** 0.66 * h_ * 0.30; rat = rat / np.maximum(1, rat.max(-1, keepdims=True)); A[y:y + 256, x:x + 512, :3] = srgb(np.clip(rat, 0, 1)); A[y:y + 256, x:x + 512, 3] = a
    im = (np.clip(A, 0, 1) * 255 + 0.5).astype('u1'); Image.fromarray(im, 'RGBA').save(O + '/grassy.png'); print('mean colours (linear), stored as 0.30:', M_, 'cover', [round(float(a.mean()), 2) for _, a in R])
    json.dump(M_, open(O + '/grassy.json', 'w')); mips(im, O + '/grassy.mip')
def shoot(S): return S.draw()
def mips(im, path, thr=0.40):
    """a mip chain in which every level keeps the cover of the first (cells of 512 x 256)"""
    a = im.astype('f4') / 255; L = [im]; H, W = im.shape[:2]; cov = [(a[y:y + 256, x:x + 512, 3] > thr).mean() for y in range(0, H, 256) for x in range(0, W, 512)]
    c = np.dstack([lin(a[..., :3]), a[..., 3]])
    while c.shape[0] > 1:
        w = np.maximum(c[..., 3:], 0.02); p = c[..., :3] * w; q = lambda t: t.reshape(t.shape[0] // 2, 2, t.shape[1] // 2, 2, -1).mean((1, 3)); w2 = q(w); al = q(c[..., 3:]); c = np.concatenate([q(p) / w2, al], -1); o = c.copy(); h = c.shape[0] // 4
        if h >= 2:
            for k in range(8):
                y, x = (k // 2) * h, (k % 2) * h * 2; t = o[y:y + h, x:x + 2 * h, 3]; lo, hi = 0.2, 8.0
                for _ in range(18): m = (lo + hi) / 2; (lo, hi) = (m, hi) if (np.clip(t * m, 0, 1) > thr).mean() < cov[k] else (lo, m)
                o[y:y + h, x:x + 2 * h, 3] = np.clip(t * hi, 0, 1)
        L.append((np.clip(np.concatenate([srgb(np.clip(o[..., :3], 0, 1)), o[..., 3:]], -1), 0, 1) * 255 + 0.5).astype('u1'))
    with open(path, 'wb') as f: f.write(struct.pack('<II', W, H)); [f.write(l.tobytes()) for l in L]
    print('levels', len(L))
if __name__ == '__main__': tone() if 'tone' in sys.argv and os.path.exists(O + '/grassy.npz') else main()
