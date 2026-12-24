"""Photographed surfaces (Poly Haven, CC0, fetched to /opt/src/ph) turned into the game's own tiles.
A photo is loaded at its real size in metres, evened out so that no blotch gives the repeat away, and stored as a ratio
to its mean colour, so the city can paint it any believable colour."""
import json, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
D = '/opt/src/ph'; Image.MAX_IMAGE_PIXELS = None
_info = json.load(open(D + '/textures.json'))
to_lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
to_srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - 0.055)
LUM = np.array([0.2126, 0.7152, 0.0722])
def blur(a, s): return ndi.gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2), mode='wrap')
def size(n): return _info[n]['dimensions'][0] / 1000.0
def _img(n, m, mode):
    p = f'{D}/tex/{n}_{m}.jpg'
    if not os.path.exists(p): return None
    return np.asarray(Image.open(p).convert(mode)).astype('f4') / 255.0
def _rs(a, res):
    if a.shape[0] == res and a.shape[1] == res: return a
    ch = [a] if a.ndim == 2 else [a[..., i] for i in range(a.shape[2])]; o = [np.asarray(Image.fromarray(c.astype('f4'), 'F').resize((res, res), Image.LANCZOS)) for c in ch]; return o[0] if a.ndim == 2 else np.stack(o, -1)
def load(n, res=1024, reps=1, rot=0, flip=False):
    """dict(alb linear, nor xyz with y up, ro, ao, h) at res x res holding reps x reps copies; rot = quarter turns anticlockwise."""
    r = res // reps; alb = to_lin(np.clip(_rs(_img(n, 'diff', 'RGB'), r), 0, 1)); nor = _img(n, 'nor', 'RGB'); ro = _img(n, 'rough', 'L'); ao = _img(n, 'ao', 'L'); h = _img(n, 'disp', 'L')
    nor = np.dstack([np.zeros((r, r, 2)), np.ones((r, r))]) if nor is None else _rs(nor, r) * 2 - 1; ro = np.full((r, r), 0.8) if ro is None else _rs(ro, r); ao = np.ones((r, r)) if ao is None else _rs(ao, r); h = (alb @ LUM) if h is None else _rs(h, r)
    if rot:
        alb, nor, ro, ao, h = [np.rot90(x, rot).copy() for x in (alb, nor, ro, ao, h)]
        for _ in range(rot % 4): x, y = nor[..., 0].copy(), nor[..., 1].copy(); nor[..., 0], nor[..., 1] = -y, x
    lo, hi = np.percentile(h, 1), np.percentile(h, 99); h = np.clip((h - lo) / max(hi - lo, 1e-4), 0, 1); o = dict(alb=alb, nor=nor / np.maximum(np.linalg.norm(nor, axis=-1, keepdims=True), 1e-6), ro=ro, ao=ao, h=h)
    return {k: np.tile(v, (reps, reps) + (1,) * (v.ndim - 2)) for k, v in o.items()} if reps > 1 else o
def even(alb, keep=0.35, s=0.14):
    """Take most of the slow brightness and colour drift out."""
    lo = np.maximum(blur(alb, alb.shape[0] * s), 1e-4); m = alb.mean((0, 1)); return alb * (m / lo) ** (1 - keep)
def ratio(alb, chroma=1.0, amp=1.0, mean=0.4):
    """Colour as a multiple of the mean. chroma: how much of the hue variation stays; amp: contrast."""
    q = alb / np.maximum(alb.mean((0, 1)), 1e-4); g = q @ LUM; q = g[..., None] + (q - g[..., None]) * chroma; q = np.maximum(q, 1e-3) ** amp; return q / q.mean((0, 1)) * mean
def tilt(nor, k): n = nor * np.array([k, k, 1.0]); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def crop(o, frac, at=(0.1, 0.1), band=0.18):
    """A seamless smaller piece: cut out `frac` of the tile and cross-fade its edges."""
    res = o['h'].shape[0]; c = int(res * frac); b = int(c * band); y0, x0 = int(at[1] * res), int(at[0] * res); out = {}
    w = np.clip(np.arange(b) / b, 0, 1); w = w * w * (3 - 2 * w)
    for k, v in o.items():
        t = np.take(np.take(v, np.arange(y0, y0 + c + b), 0, mode='wrap'), np.arange(x0, x0 + c + b), 1, mode='wrap').astype('f8'); sh = lambda n: n.reshape((-1, 1) + (1,) * (v.ndim - 2)); a = t[:c].copy(); a[:b] = a[:b] * sh(w) + t[c:c + b] * (1 - sh(w)); sh2 = lambda n: n.reshape((1, -1) + (1,) * (v.ndim - 2)); q = a[:, :c].copy(); q[:, :b] = q[:, :b] * sh2(w) + a[:, c:c + b] * (1 - sh2(w)); out[k] = _rs(q, res)
    out['nor'] /= np.maximum(np.linalg.norm(out['nor'], axis=-1, keepdims=True), 1e-6); return out
q8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8')
def save(d, i, rgb, a, nor, ro, ao): Image.fromarray(q8(np.dstack([to_srgb(np.clip(rgb, 0, 1)), a])), 'RGBA').save(f'{d}/A{i:02d}.png', compress_level=3); Image.fromarray(q8(np.dstack([nor[..., 0] * 0.5 + 0.5, nor[..., 1] * 0.5 + 0.5, np.clip(ro, 0.04, 1), np.clip(ao, 0, 1)])), 'RGBA').save(f'{d}/B{i:02d}.png', compress_level=3)
