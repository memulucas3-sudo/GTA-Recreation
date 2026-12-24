"""Launcher icon: a low sun going into the harbour behind a container crane. Drawn at 4x and shrunk."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math
O = '/home/user/saltline/game/art/app/'; Z = 4; N = 432 * Z
def grad(stops):
    y = np.linspace(0, 1, N)[:, None]; ks = [s[0] for s in stops]; c = np.stack([np.interp(y[:, 0], ks, [int(s[1][i:i + 2], 16) for s in stops]) for i in (1, 3, 5)], -1); return Image.fromarray(np.repeat(c[:, None], N, 1).astype('uint8'), 'RGB')
def back():
    im = grad([(0, '#0c1a24'), (0.30, '#16394a'), (0.52, '#7c4a42'), (0.635, '#e08a3c'), (0.64, '#0d2430'), (1, '#060d12')]); d = ImageDraw.Draw(im, 'RGBA'); cx, cy, r = N * 0.52, N * 0.60, N * 0.205
    gl = Image.new('RGB', (N, N)); ImageDraw.Draw(gl).ellipse([cx - r * 1.7, cy - r * 1.7, cx + r * 1.7, cy + r * 1.7], fill=(150, 62, 18)); gl = gl.filter(ImageFilter.GaussianBlur(N * 0.06)); a = np.asarray(im).astype(int); b = np.asarray(gl).astype(int); h = int(N * 0.638); a[:h] = np.minimum(a[:h] + b[:h], 255); im = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(im, 'RGBA')
    su = Image.new('L', (N, N)); ImageDraw.Draw(su).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255); ImageDraw.Draw(su).rectangle([0, h, N, N], fill=0); im.paste(Image.new('RGB', (N, N), '#f6b545'), (0, 0), su); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(13):
        y = h + N * (0.012 + 0.0245 * i + 0.0009 * i * i); w = r * (1.02 - 0.065 * i) * (0.82 + 0.18 * math.sin(i * 2.1)); d.rounded_rectangle([cx - w + math.sin(i * 1.7) * N * 0.012, y, cx + w + math.sin(i * 1.7) * N * 0.012, y + N * (0.0105 - 0.0004 * i)], N * 0.005, fill=(246, 170, 70, 235 - i * 14))
    return im
def fore(mono=False):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (255, 255, 255, 255) if mono else (8, 17, 23, 255); u = N / 432
    def L(p, q, w): d.line([(p[0] * u, p[1] * u), (q[0] * u, q[1] * u)], fill=c, width=int(w * u)); [d.ellipse([(x - w / 2) * u, (y - w / 2) * u, (x + w / 2) * u, (y + w / 2) * u], fill=c) for x, y in (p, q)]
    for x in (238, 292): L((x, 170), (x - 6, 276), 7.5)                       # ship-to-shore crane
    L((235, 226), (290, 226), 6); L((234, 176), (288, 224), 4); L((292, 176), (236, 224), 4); L((112, 168), (326, 168), 9.5); L((258, 104), (262, 166), 7); L((258, 106), (124, 166), 4); L((258, 106), (318, 166), 4); L((150, 170), (150, 204), 3); L((166, 170), (166, 204), 3)
    d.rectangle([138 * u, 204 * u, 178 * u, 224 * u], fill=c); d.rounded_rectangle([268 * u, 146 * u, 306 * u, 166 * u], 3 * u, fill=c); d.rectangle([222 * u, 272 * u, 300 * u, 281 * u], fill=c)
    f = ImageFont.truetype('/home/user/saltline/game/art/ui/SairaStencilOne-Regular.ttf', int(54 * u)); t = 'SALTLINE'; w = d.textlength(t, font=f); s = 236 * u / w; f = ImageFont.truetype(f.path, int(54 * u * s)); w = d.textlength(t, font=f); col = (255, 255, 255, 255) if mono else (236, 228, 208, 255)
    if not mono: d.text(((N - w) / 2 + 3 * u, 290 * u + 3 * u), t, font=f, fill=(150, 58, 34, 255))
    d.text(((N - w) / 2, 290 * u), t, font=f, fill=col); return im
B = back(); F = fore(); M = fore(True); sm = lambda im, n: im.resize((n, n), Image.LANCZOS); sm(B, 432).save(O + 'icon_back.png'); sm(F, 432).save(O + 'icon_fore.png'); sm(M, 432).save(O + 'icon_mono.png')
C = B.copy(); C.paste(F, (0, 0), F); k = int(N * 66 / 432); C = C.crop((k, k, N - k, N - k)); m = Image.new('L', C.size); ImageDraw.Draw(m).rounded_rectangle([0, 0, *C.size], C.size[0] * 0.2, fill=255); P = Image.new('RGBA', C.size); P.paste(C, (0, 0), m); sm(P, 512).save(O + 'icon.png'); sm(P, 192).save(O + 'icon_192.png'); print('icons')
