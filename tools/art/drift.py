"""Litter and leaves that blow through the streets -> game/art/tex/drift.png, 4 x 2 cells of 128 px: newspaper, flyer, receipt, wrapper, maple leaf, birch leaf, plane leaf, bag"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); S = 4; N = 128 * S; rng = np.random.default_rng(5)
def cell(): return Image.new('RGBA', (N, N), (0, 0, 0, 0))
def crumple(im, k=0.35, n=9):
    """light and dark facets, as if the sheet had been creased a few times"""
    a = np.asarray(im).astype(float); y, x = np.mgrid[0:N, 0:N] / N; h = np.zeros((N, N))
    for _ in range(n): t = rng.uniform(0, math.pi); c = rng.uniform(0.15, 0.85, 2); d = (x - c[0]) * math.cos(t) + (y - c[1]) * math.sin(t); h += np.abs(d) * rng.uniform(-1, 1)
    gy, gx = np.gradient(h); s = (gx * 0.8 + gy * 0.6); s = s / (np.abs(s).max() + 1e-9); a[..., :3] = np.clip(a[..., :3] * (1 + k * s)[..., None], 0, 255); return Image.fromarray(a.astype('u1'))
def sheet(pts, col): im = cell(); d = ImageDraw.Draw(im); d.polygon([(p[0] * N, p[1] * N) for p in pts], fill=col); return im, d
def news():
    im, d = sheet([(.08, .14), (.52, .08), (.93, .16), (.90, .60), (.94, .88), (.50, .93), (.09, .85), (.12, .5)], (214, 209, 196, 255)); f = lambda *b, c=(62, 60, 58, 255): d.rectangle([q * N for q in b], fill=c); f(.15, .19, .50, .245); f(.15, .265, .42, .285); f(.56, .22, .85, .47, c=(120, 116, 110, 255)); f(.60, .32, .72, .47, c=(70, 68, 66, 255)); f(.70, .28, .80, .47, c=(92, 90, 86, 255))
    for x0, x1, y0 in ((.15, .30, .32), (.33, .49, .32), (.56, .69, .51), (.72, .86, .51)):
        for i in range(26): y = y0 + i * 0.0195; y < .83 and f(x0, y, x0 + (x1 - x0) * rng.uniform(0.72, 1.0), y + .008, c=(108, 105, 100, 255))
    f(.507, .16, .515, .88, c=(168, 163, 150, 255)); return crumple(im, 0.42, 12)
def flyer():
    im, d = sheet([(.22, .08), (.80, .12), (.78, .90), (.20, .92)], (226, 178, 48, 255)); f = lambda *b, c: d.rectangle([q * N for q in b], fill=c); f(.27, .17, .73, .30, c=(150, 36, 28, 255)); f(.31, .20, .60, .225, c=(236, 214, 170, 255)); f(.31, .245, .69, .27, c=(236, 214, 170, 255)); d.ellipse([.33 * N, .36 * N, .66 * N, .66 * N], fill=(28, 66, 74, 255)); d.polygon([(.36 * N, .56 * N), (.49 * N, .40 * N), (.63 * N, .56 * N)], fill=(222, 206, 170, 255)); [f(.27, .71 + i * .045, .27 + (.46 if i < 2 else .3), .73 + i * .045, c=(96, 60, 26, 255)) for i in range(4)]; return crumple(im, 0.3, 7)
def receipt():
    im, d = sheet([(.36, .05), (.64, .08), (.60, .35), (.66, .62), (.62, .95), (.34, .92), (.39, .66), (.33, .36)], (228, 228, 224, 255)); [d.rectangle([(.40 * N), (.13 + i * .043) * N, (.40 + rng.uniform(.08, .19)) * N, (.142 + i * .043) * N], fill=(120, 120, 126, 255)) for i in range(17)]; return crumple(im, 0.4, 8)
def wrapper():
    im, d = sheet([(.12, .26), (.40, .16), (.72, .20), (.90, .36), (.84, .66), (.62, .84), (.30, .80), (.10, .58)], (226, 222, 212, 255)); [d.line([(x * N - .3 * N, .95 * N), (x * N + .3 * N, .05 * N)], fill=(176, 40, 34, 255), width=int(.05 * N)) for x in np.arange(-0.1, 1.2, .16)]; m = sheet([(.12, .26), (.40, .16), (.72, .20), (.90, .36), (.84, .66), (.62, .84), (.30, .80), (.10, .58)], (255, 255, 255, 255))[0].split()[3]; o = cell(); o.paste(im, (0, 0), m); d = ImageDraw.Draw(o); d.ellipse([.36 * N, .36 * N, .64 * N, .64 * N], fill=(226, 222, 212, 255)); d.ellipse([.41 * N, .41 * N, .59 * N, .59 * N], fill=(176, 40, 34, 255)); return crumple(o, 0.5, 14)
def leaf(shape, col, col2, veins):
    P = shape; im, d = sheet(P, col); a = np.asarray(im).astype(float); y, x = np.mgrid[0:N, 0:N] / N; n = np.asarray(Image.fromarray((rng.random((14, 14)) * 255).astype('u1')).resize((N, N), Image.BICUBIC)).astype(float) / 255; k = np.clip((np.hypot(x - .5, y - .5) * 2.2 - .35 + (n - .5) * .9), 0, 1)[..., None]; a[..., :3] = a[..., :3] * (1 - k) + np.array(col2[:3]) * k; im = Image.fromarray(a.astype('u1')); d = ImageDraw.Draw(im); v = tuple(int(c * 0.62) for c in col[:3]) + (255,)
    for q in veins: d.line([(q[0] * N, q[1] * N), (q[2] * N, q[3] * N)], fill=v, width=int(q[4] * N))
    m = Image.new('L', (N, N), 0); md = ImageDraw.Draw(m); md.polygon([(p[0] * N, p[1] * N) for p in P], fill=255); md.line([(.5 * N, .78 * N), (.52 * N, .97 * N)], fill=255, width=int(.022 * N)); a = np.asarray(im).copy(); a[..., 3] = np.asarray(m); w = a[..., 3] > 0; a[w & (a[..., :3].sum(-1) == 0), :3] = v[:3]; return crumple(Image.fromarray(a), 0.25, 5)
MAPLE = [(.50, .04), (.57, .20), (.66, .16), (.65, .34), (.82, .22), (.85, .33), (.97, .36), (.86, .52), (.92, .60), (.72, .68), (.74, .77), (.52, .74), (.50, .80), (.48, .74), (.26, .77), (.28, .68), (.08, .60), (.14, .52), (.03, .36), (.15, .33), (.18, .22), (.35, .34), (.34, .16), (.43, .20)]
oval = lambda w, h, t=0.0: [(.5 + w * math.sin(a) * (1 - .25 * math.cos(a)), .45 - h * math.cos(a) + t) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
A = [news(), flyer(), receipt(), wrapper(), leaf(MAPLE, (196, 92, 26, 255), (140, 40, 18, 255), [(.5, .78, .5, .10, .016), (.5, .72, .88, .36, .012), (.5, .72, .12, .36, .012), (.5, .72, .80, .64, .009), (.5, .72, .20, .64, .009)]),
     leaf(oval(.23, .36), (206, 164, 40, 255), (150, 108, 24, 255), [(.5, .82, .5, .12, .015)] + [(.5, .7 - i * .11, .5 + s * .17, .60 - i * .11, .008) for i in range(5) for s in (-1, 1)]),
     leaf(oval(.31, .38), (122, 82, 40, 255), (78, 50, 26, 255), [(.5, .82, .5, .10, .016)] + [(.5, .72 - i * .12, .5 + s * .23, .58 - i * .12, .010) for i in range(5) for s in (-1, 1)])]
im, d = sheet([(.18, .24), (.30, .20), (.33, .06), (.40, .05), (.42, .22), (.60, .22), (.62, .05), (.69, .07), (.72, .22), (.84, .27), (.88, .60), (.80, .90), (.50, .95), (.20, .88), (.13, .58)], (206, 214, 214, 255)); d.rectangle([.33 * N, .46 * N, .68 * N, .60 * N], fill=(52, 112, 118, 255)); A.append(crumple(im, 0.55, 18))
O = Image.new('RGBA', (512, 256), (0, 0, 0, 0))
for i, q in enumerate(A):
    a = np.asarray(q).astype(float); w = a[..., 3:] / 255; b = Image.fromarray(np.dstack([a[..., :3] * w, a[..., 3]]).clip(0, 255).astype('u1')).resize((128, 128), Image.LANCZOS); b = np.asarray(b).astype(float); al = b[..., 3:] / 255; rgb = np.where(al > .02, b[..., :3] / np.maximum(al, .02), 0); mean = (b[..., :3].sum((0, 1)) / np.maximum(al.sum(), 1)); rgb = np.where(al > .02, rgb, mean); O.paste(Image.fromarray(np.dstack([rgb, b[..., 3]]).clip(0, 255).astype('u1')), ((i % 4) * 128, (i // 4) * 128))
O.save(os.path.join(R, 'game/art/tex/drift.png')); print('drift.png')
