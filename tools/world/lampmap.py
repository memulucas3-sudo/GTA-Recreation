"""Light of all street lamps, shop windows and door lamps on the ground, as a map: every lamp throws a pool that falls off as light does, houses throw shade.
python3 lampmap.py = paint the colours of the finished maps anew (their alpha, the open sky, stays), from build/world/lights.npy and houses.pkl"""
import os, sys, math, pickle, numpy as np, scipy.ndimage as ndi
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); TOP = 1.6
def pools(L, houses, junctions, x0, z0, span, S=2048):
    """L: rows x, z, radius, r, g, b, strength -> S x S x 3, linear"""
    k = S / span; L = np.asarray(L, 'f4').copy(); im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    for p, *_ in houses: d.polygon([((x - x0) * k, (z - z0) * k) for x, z in p], fill=255)
    wall = np.asarray(im) > 0; al = np.zeros((S, S, 3), 'f4'); px, pz = (L[:, 0] - x0) * k - 0.5, (L[:, 1] - z0) * k - 0.5
    r0 = np.where(L[:, 2] >= 14.5, L[:, 2] * 0.275, L[:, 2] * 0.33) * k; r0 = np.maximum(r0, 1.25); A = 64; an = np.arange(A) / A * 2 * math.pi
    for i in range(len(L)):
        R = 3.4 * r0[i]; w = int(math.ceil(R)); cx, cz = int(round(px[i])), int(round(pz[i]))
        if cx - w < 0 or cz - w < 0 or cx + w >= S or cz + w >= S: continue
        yy, xx = np.mgrid[cz - w:cz + w + 1, cx - w:cx + w + 1]; dx, dz = xx - px[i], yy - pz[i]; q = np.hypot(dx, dz); e = (1 + (q / r0[i]) ** 2) ** -1.5 * np.clip(1 - (q / R) ** 2, 0, 1) ** 1.5
        sub = wall[cz - w:cz + w + 1, cx - w:cx + w + 1]
        if sub.any():          # how far the light gets in every direction before a house stands in its way
            t = np.arange(0.5, R + 0.5, 0.5); X, Z = np.rint(px[i] + np.cos(an)[:, None] * t).astype(int), np.rint(pz[i] + np.sin(an)[:, None] * t).astype(int); hit = wall[Z.clip(0, S - 1), X.clip(0, S - 1)]
            if hit[:, 0].mean() > 0.5: hit[:, :6] = False          # a lamp on the wall itself
            far = np.where(hit.any(1), t[hit.argmax(1)], 1e3); far = np.minimum(far, 60.0); a = (np.arctan2(dz, dx) / (2 * math.pi) * A) % A; j = a.astype(int) % A; f = a - np.floor(a); reach = far[j] * (1 - f) + far[(j + 1) % A] * f; e = e * np.clip((reach + 1.6 - q) / 1.2, 0, 1)
        al[cz - w:cz + w + 1, cx - w:cx + w + 1] += (e * L[i, 6])[..., None] * L[i, 3:6]
    for x, z in junctions:          # signal heads and the shops round the corner
        cx, cz = (x - x0) * k, (z - z0) * k; w = int(17 * k) + 1; i, j = int(cx), int(cz)
        if w <= i < S - w and w <= j < S - w: yy, xx = np.mgrid[j - w:j + w + 1, i - w:i + w + 1]; d2 = ((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cz) ** 2) / (17 * k) ** 2; al[j - w:j + w + 1, i - w:i + w + 1] += (np.clip(1 - d2, 0, 1) ** 1.5 * 0.13)[..., None] * np.array((1.0, 0.88, 0.72), 'f4')
    m = 1 / 1.5 * (k * 1.5); blur = lambda s: np.dstack([ndi.gaussian_filter(al[..., q], s * k) for q in range(3)])
    al = al + 0.08 * blur(6.0) + 0.12 * blur(20.0)          # thrown back by walls and street, and the glow over a lit quarter
    out = al.copy(); n = ndi.uniform_filter((~wall).astype('f4'), 5)          # inside a wall stands the light of the street before it, for what is mounted on the wall
    fill = np.dstack([ndi.uniform_filter(np.where(wall, 0, al[..., q]), 5) for q in range(3)]) / np.maximum(n, 0.04)[..., None]; out[wall] = np.where((n[wall] > 0.04)[..., None], fill[wall], al[wall]); return out
def save(al, sky, path): Image.fromarray((np.dstack([np.clip(al / TOP, 0, 1) ** 0.5, sky]) * 255 + 0.5).astype('u1'), 'RGBA').save(path)
if __name__ == '__main__':
    import time; t0 = time.time(); W = ROOT + '/build/world/'; L = np.load(W + 'lights.npy'); H, J = pickle.load(open(W + 'houses.pkl', 'rb'))
    for tag, x0, z0, span in (('', -1536, -1536, 3072), ('2', -1536, -4608, 6144)):
        p = W + 'maps/lamp%s.png' % tag; sky = np.asarray(Image.open(p))[..., 3] / 255.0; q = 40; I = [h for h in H if h[0][:, 0].max() > x0 - q and h[0][:, 0].min() < x0 + span + q and h[0][:, 1].max() > z0 - q and h[0][:, 1].min() < z0 + span + q]
        al = pools(L, I, J, x0, z0, span); save(al, sky, p); m = al.max(2); print(tag or 1, 'lights', len(L), 'houses', len(I), 'level: median of what is lit', round(float(np.median(m[m > 0.05])), 2), '99 %', round(float(np.quantile(m, 0.99)), 2), round(time.time() - t0, 1), 's', flush=True)
