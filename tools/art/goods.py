"""What stands on the shelves of the shops you can walk into: rows of packets, tins, bottles, books and clothes with printed labels,
menu boards, posters and lit screens. Everything is drawn here, brands and all; python3 goods.py [cell...] writes game/art/tex/goods.png (2048 x 2048).
Rows are 1024 x 160 pixels and stand for 1.60 x 0.30 m of shelf, drawn at more than double size."""
import sys, os, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); FD = R + '/tools/fonts/'; OUT = R + '/build/goods/'; os.makedirs(OUT, exist_ok=True)
W, H = 2048, 384; PM = 1280                      # one row at double size, pixels per metre
def hx(c): c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)
def font(n, s): return ImageFont.truetype(FD + n + '.ttf', max(int(s), 6))
FAT = ['Alfa', 'BebasNeue', 'Lobster', 'Oswald', 'Pacifico', 'Righteous', 'Staatliches', 'Barlow-ExtraBoldItalic', 'AbrilFatface', 'PlayfairSC']
BRAND = ["Brinewell", "Marrow's", "Pellow", "Dockers", "Cobb & Fen", "Lumo", "Zestra", "Old Tern", "Fennick", "Quayside", "Huxo", "Merrow", "Tarn", "Pip", "Gannet", "Hollin", "Saltby", "Orrin", "Velda", "Nookie Bay", "Bramling", "Skerry", "Wick & Son", "Kelpie", "Mallow"]
PACK = ['#b3372b', '#d8952f', '#23566b', '#ddd4c0', '#4c6d3c', '#7c2f47', '#c8662c', '#22344a', '#c2b590', '#6a4a30', '#6f9087', '#d5b94c', '#8f1f2a', '#2f6e62', '#e4dfd2', '#3a3357', '#b0643a', '#506f9a']
def ink(bg): return '#1c1c1c' if np.dot(hx(bg) if isinstance(bg, str) else bg, (0.3, 0.6, 0.1)) > 140 else '#f3ede0'
def fit(d, txt, f, w, h, y, cx, col, lo=8):
    """Text as large as the box allows, centred on cx, top at y; returns its height"""
    s = h
    while s > lo:
        F = font(f, s); b = d.textbbox((0, 0), txt, font=F)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: break
        s *= 0.92
    F = font(f, s); b = d.textbbox((0, 0), txt, font=F); d.text((cx - (b[2] + b[0]) / 2, y - b[1]), txt, font=F, fill=col); return b[3] - b[1]
def blobart(d, r, x0, y0, x1, y1, pal):
    """A picture on a packet: fruit, leaves, waves, suns or stripes"""
    k = r.integers(6); w, h = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; c = lambda: pal[r.integers(len(pal))]
    if k == 0:
        for _ in range(r.integers(5, 10)): a = r.uniform(0.12, 0.24) * min(w, h); x, y = r.uniform(x0 + a, x1 - a), r.uniform(y0 + a, y1 - a); q = c(); d.ellipse((x - a, y - a, x + a, y + a), fill=q); d.ellipse((x - a * 0.5, y - a * 0.6, x - a * 0.1, y - a * 0.2), fill='#fff6e4')
    elif k == 1:
        for i in range(5): t = i / 5; y = y0 + h * (0.35 + 0.65 * t); d.polygon([(x0 + w * u, y + math.sin(u * 9 + i * 1.7) * h * 0.07) for u in np.linspace(0, 1, 24)] + [(x1, y1), (x0, y1)], fill=c())
    elif k == 2: a = min(w, h) * 0.42; d.ellipse((cx - a, cy - a, cx + a, cy + a), fill=c()); d.ellipse((cx - a * 0.7, cy - a * 0.7, cx + a * 0.7, cy + a * 0.7), fill=c())
    elif k == 3:
        for i in range(9): a = i * 2 * math.pi / 9 + 0.2; l = min(w, h) * 0.45; d.polygon([(cx, cy), (cx + math.cos(a - 0.2) * l * 0.7, cy + math.sin(a - 0.2) * l * 0.7), (cx + math.cos(a) * l, cy + math.sin(a) * l), (cx + math.cos(a + 0.2) * l * 0.7, cy + math.sin(a + 0.2) * l * 0.7)], fill=c())
    elif k == 4: [d.polygon([(x0 + w * i / 6, y1), (x0 + w * (i + 0.5) / 6, y1), (x0 + w * (i + 1.4) / 6, y0), (x0 + w * (i + 0.9) / 6, y0)], fill=c()) for i in range(-1, 6)]
    else: d.pieslice((cx - w * 0.4, cy - h * 0.1, cx + w * 0.4, cy + h * 0.9), 180, 360, fill=c()); [d.line((cx, cy + h * 0.38, cx + math.cos(a) * w * 0.5, cy + h * 0.38 - math.sin(a) * h * 0.6), fill=c(), width=max(2, int(w * 0.03))) for a in np.linspace(0.3, 2.84, 7)]
def label(w, h, r, words, pal=PACK, plain=0.2):
    """Front of one packet"""
    w, h = max(int(w), 8), max(int(h), 8); bg = pal[r.integers(len(pal))]; im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); b = BRAND[r.integers(len(BRAND))]; word = words[r.integers(len(words))]; f = FAT[r.integers(len(FAT))]; k = r.random(); c2 = pal[r.integers(len(pal))]
    if c2 == bg: c2 = '#efe7d6'
    if k < plain:                                                                     # sober: pale ground, band of colour, small print
        d.rectangle((0, 0, w, h), fill='#e9e4d8'); d.rectangle((0, 0, w, h * 0.3), fill=bg); fit(d, b, f, w * 0.84, h * 0.17, h * 0.07, w / 2, ink(bg)); fit(d, word, 'BarlowCondensed-Bold', w * 0.84, h * 0.12, h * 0.38, w / 2, '#2a2a2a'); [d.rectangle((w * 0.12, h * (0.58 + 0.07 * i), w * (0.88 - 0.13 * (i % 2)), h * (0.58 + 0.07 * i) + max(1, h * 0.018)), fill='#8f8a7e') for i in range(4)]
    elif k < 0.62: d.rectangle((0, h * 0.42, w, h), fill=c2); blobart(d, r, w * 0.08, h * 0.46, w * 0.92, h * 0.95, pal); d.rectangle((0, h * 0.40, w, h * 0.43), fill='#f0e8d6'); fit(d, b, f, w * 0.88, h * 0.20, h * 0.07, w / 2, ink(bg)); fit(d, word, 'BarlowCondensed-Bold', w * 0.8, h * 0.08, h * 0.29, w / 2, ink(bg))
    else: blobart(d, r, 0, h * 0.02, w, h * 0.52, pal); d.ellipse((w * -0.1, h * 0.42, w * 1.1, h * 0.82), fill='#efe8d8'); fit(d, b, f, w * 0.82, h * 0.17, h * 0.50, w / 2, bg if ink(bg) == '#f3ede0' else '#2a2a2a'); fit(d, word, 'BarlowCondensed-Bold', w * 0.7, h * 0.075, h * 0.70, w / 2, '#3a3a3a'); fit(d, str(r.integers(2, 10) * 50) + ' g', 'Barlow-Bold', w * 0.4, h * 0.05, h * 0.90, w * 0.78, ink(bg))
    return np.asarray(im, float)
class Row:
    """A stretch of shelf seen straight on: the back is dark, goods throw soft shadows on it and on each other"""
    def __init__(s, back='#2c2a27', w=W, h=H):
        s.w, s.h = w, h; y = np.linspace(0.55, 1.0, h)[:, None, None]; s.A = np.ones((h, w, 3)) * hx(back) * 0.55 * y; s.r = None
    def stamp(s, x, img, mask, sh=9, dy=0):
        h, w = mask.shape; x = int(x); y0 = s.h - h - dy; X0, X1 = max(x, 0), min(x + w, s.w); Y0 = max(y0, 0)
        if X1 <= X0: return
        m = mask[Y0 - y0:, X0 - x:X1 - x]; pad = sh * 2
        S = np.zeros((s.h, s.w)); S[Y0:Y0 + m.shape[0], X0:X1] = m; a, b, c, d = max(Y0 - pad, 0), s.h, max(X0 - pad, 0), min(X1 + pad, s.w); q = ndi.gaussian_filter(S[a:b, c:d], sh * 0.6); s.A[a:b, c:d] *= (1 - 0.62 * q)[..., None]
        s.A[Y0:Y0 + m.shape[0], X0:X1] = s.A[Y0:Y0 + m.shape[0], X0:X1] * (1 - m[..., None]) + img[Y0 - y0:, X0 - x:X1 - x] * m[..., None]
    def done(s): L = np.linspace(0.74, 1.04, s.h)[::-1][:, None, None]; return np.clip(s.A * L, 0, 255)
def box(w, h, r, words, pal=PACK, depth=1.0, **k):
    L = label(w, h, r, words, pal, **k); hh, ww = L.shape[:2]; x = np.linspace(-1, 1, ww); y = np.linspace(0, 1, hh)[:, None]; g = 1.02 - 0.14 * y - 0.05 * np.abs(x)[None]; L = L * g[..., None] * depth; e = max(2, ww // 60); L[:, :e] *= 0.72; L[:, -e:] *= 0.62; L[:e + 1] = L[:e + 1] * 0.5 + 118 * depth; return L, np.ones((hh, ww))
def tin(w, h, r, words, pal=PACK, lid=True, col=None):
    L = label(w * 1.25, h, r, words, pal); hh = L.shape[0]; ww = int(w); u = np.linspace(-1, 1, ww); s = (np.arcsin(u * 0.985) / (math.pi / 2) * 0.5 + 0.5) * (L.shape[1] - 1); L = L[:, s.astype(int)]
    sh = 0.42 + 0.62 * np.sqrt(np.clip(1 - u * u, 0, 1)) + 0.30 * np.exp(-((u + 0.38) / 0.13) ** 2); L = L * sh[None, :, None]
    if lid: m = max(4, hh // 22); g = (150 * sh + 20)[None, :, None]; L[:m] = g; L[-m:] = g * 0.8; L[m:m + 2] *= 0.5; L[-m - 2:-m] *= 0.5
    return np.clip(L, 0, 255), np.ones((hh, ww))
def bottle(w, h, r, words, liquid, cap, pal=PACK, neck=0.34, shoulder=0.62, glass=0.55, lab=(0.24, 0.58)):
    """Bottle by its outline: body, shoulder, neck, stopper, a wrapped label"""
    ww, hh = int(w), int(h); y = np.linspace(1, 0, hh)[:, None]; u = np.linspace(-1, 1, ww)[None]; t = np.clip((y - shoulder) / 0.16, 0, 1); rad = 1.0 + (neck - 1.0) * (t * t * (3 - 2 * t)); rad = np.where(y > 0.93, neck * 1.15, rad) * np.where(y < 0.02, 0.94, 1); v = u / rad; m = np.clip((1 - np.abs(v)) * rad * ww / 2, 0, 1)
    c = hx(liquid)[None, None] * (0.45 + 0.75 * np.sqrt(np.clip(1 - v * v, 0, 1)))[..., None]; c = c + (np.exp(-((v + 0.55) / 0.10) ** 2) * 95 * glass + np.exp(-((v - 0.72) / 0.07) ** 2) * 45 * glass)[..., None]
    lv = y > shoulder + 0.10; c = np.where((lv & (y <= 0.86))[..., None], c * 0.75 + 30, c); cc = hx(cap)[None, None] * (0.5 + 0.7 * np.sqrt(np.clip(1 - v * v, 0, 1)))[..., None]; c = np.where((y > 0.86)[..., None], cc, c)
    T, _ = tin(ww * 0.96, hh * (lab[1] - lab[0]), r, words, pal, lid=False); a = int(hh * (1 - lab[1])); b = a + T.shape[0]; x0 = (ww - T.shape[1]) // 2; c = np.array(np.broadcast_to(c, (hh, ww, 3))); c[a:b, x0:x0 + T.shape[1]] = T; return np.clip(c, 0, 255), m
def bag(w, h, r, words, pal=PACK):
    L = label(w, h, r, words, pal, plain=0.0); hh, ww = L.shape[:2]; n = ndi.gaussian_filter(r.standard_normal((hh, ww)), (hh * 0.05, ww * 0.03)); n /= n.std(); u = np.linspace(-1, 1, ww)[None]; y = np.linspace(0, 1, hh)[:, None]; L = L * (0.9 + 0.13 * n + 0.22 * np.exp(-((u + 0.35) / 0.18) ** 2))[..., None]
    e = 1 - 0.055 * np.sin(np.pi * np.clip(y * 1.0, 0, 1)) ** 0.5; m = np.clip((e - np.abs(u) + 0.05) * ww * 0.25, 0, 1); z = max(4, hh // 18); L[:z] *= (0.75 + 0.35 * (np.arange(ww) // 4 % 2))[None, :, None]; L[-z:] *= (0.7 + 0.3 * (np.arange(ww) // 4 % 2))[None, :, None]; return np.clip(L, 0, 255), m
def fillrow(s, r, make, gap=(2, 10), start=6, runs=(2, 5), end=None):
    """Lines the shelf up with small groups of the same thing"""
    x = start; end = end or s.w
    while x < end - 20:
        seed = r.integers(1 << 30); n = r.integers(*runs); img, m = make(np.random.default_rng(seed))
        for _ in range(n):
            if x + m.shape[1] > end + 4: return
            if r.random() < 0.05: x += m.shape[1]; continue
            s.stamp(x, img * r.uniform(0.90, 1.0), m, dy=0); x += m.shape[1] + r.integers(*gap)
        x += r.integers(2, 14)
m_ = lambda a: a * PM
ROWS = {}
def row(fn): ROWS[fn.__name__] = fn; return fn
@row
def cereal(r): s = Row(); fillrow(s, r, lambda q: box(m_(q.uniform(0.15, 0.20)), m_(q.uniform(0.22, 0.28)), q, ['OAT RINGS', 'MALT FLAKES', 'CORN STARS', 'MUESLI', 'PORRIDGE', 'RICE POPS', 'CRACKERS'])); return s.done()
@row
def tins(r): s = Row(); fillrow(s, r, lambda q: tin(m_(q.choice([0.075, 0.085, 0.10])), m_(q.uniform(0.10, 0.15)), q, ['TOMATOES', 'BLACK BEANS', 'SWEETCORN', 'TUNA', 'PEACHES', 'PEA SOUP', 'CHOWDER', 'LENTILS']), runs=(3, 7)); return stack(s, r).done()
def stack(s, r):
    """a second layer on top of the first, here and there"""
    base = s.A.copy(); h = int(m_(0.125)); x0 = r.integers(0, s.w // 3); x1 = x0 + r.integers(s.w // 3, s.w * 2 // 3); s.A[s.h - 2 * h:s.h - h, x0:x1] = base[s.h - h:, x0:x1] * 0.97; s.A[s.h - h - 3:s.h - h, x0:x1] *= 0.45; return s
@row
def jars(r):
    s = Row(); L = ['#8c2f1c', '#c98a1e', '#5d6b22', '#b5522a', '#d8c08a', '#6b1f2e', '#3f2414']
    fillrow(s, r, lambda q: bottle(m_(q.uniform(0.07, 0.10)), m_(q.uniform(0.13, 0.17)), q, ['JAM', 'HONEY', 'PICKLES', 'SALSA', 'MUSTARD', 'OLIVES', 'CHUTNEY'], L[q.integers(7)], ['#c9a13a', '#a3282a', '#dcd8cc', '#2a2a2a'][q.integers(4)], neck=0.82, shoulder=0.78, lab=(0.18, 0.66)) if q.random() < 0.65 else bottle(m_(0.065), m_(q.uniform(0.22, 0.27)), q, ['KETCHUP', 'HOT SAUCE', 'VINEGAR', 'OLIVE OIL', 'SOY'], L[q.integers(7)], ['#c9a13a', '#a3282a', '#1f4a2a'][q.integers(3)])); return s.done()
@row
def crisps(r): s = Row(); fillrow(s, r, lambda q: bag(m_(q.uniform(0.17, 0.22)), m_(q.uniform(0.24, 0.29)), q, ['SEA SALT', 'VINEGAR', 'CHILLI', 'CHEESE & ONION', 'PAPRIKA', 'SMOKY']), runs=(1, 4)); return s.done()
@row
def soaps(r):
    s = Row(); fillrow(s, r, lambda q: bottle(m_(q.uniform(0.09, 0.13)), m_(q.uniform(0.22, 0.28)), q, ['WASH', 'BLEACH', 'SOFT', 'FLOOR', 'SHAMPOO', 'DISHES'], ['#2c6fa0', '#d8d4c6', '#cf7d2a', '#3f8a5a', '#8a4a8c'][q.integers(5)], ['#d23b2f', '#f0ece0', '#22548a', '#e0b030'][q.integers(4)], neck=0.42, shoulder=0.70, glass=0.25, lab=(0.12, 0.62)) if q.random() < 0.6 else box(m_(q.uniform(0.15, 0.2)), m_(q.uniform(0.18, 0.25)), q, ['WASHING POWDER', 'TISSUES', 'SOAP FLAKES'])); return s.done()
@row
def drinks(r):
    s = Row('#5f6e75'); L = ['#3a1a10', '#d9822b', '#b8d24a', '#a33a2c', '#cfe4ea', '#e8c84a', '#4a2a5a']
    fillrow(s, r, lambda q: bottle(m_(0.068), m_(q.uniform(0.23, 0.27)), q, ['COLA', 'ORANGE', 'LIME', 'SPRING WATER', 'ICED TEA', 'GINGER'], L[q.integers(7)], ['#d23b2f', '#f0ece0', '#22548a', '#3f8a5a'][q.integers(4)], glass=0.8), runs=(3, 7), gap=(2, 5)); return s.done()
@row
def dairy(r):
    s = Row('#76848a'); fillrow(s, r, lambda q: box(m_(0.09), m_(q.uniform(0.21, 0.25)), q, ['WHOLE MILK', 'OAT MILK', 'ORANGE JUICE', 'CREAM'], ['#e8e4da', '#2f6e9a', '#d98a2b', '#4a7a4a', '#b3372b'], plain=0.6) if q.random() < 0.55 else tin(m_(0.068), m_(0.125), q, ['LAGER', 'STOUT', 'PALE ALE', 'CIDER']), runs=(3, 7), gap=(1, 5)); return s.done()
@row
def pills(r): s = Row('#8a8d88'); fillrow(s, r, lambda q: box(m_(q.uniform(0.09, 0.15)), m_(q.uniform(0.07, 0.13)), q, ['PAIN RELIEF', 'COLD & FLU', 'VITAMIN C', 'ALLERGY', 'SLEEP AID', 'PLASTERS', 'ANTISEPTIC', 'COUGH DROPS'], ['#dfe6e6', '#2f7f9a', '#b8433a', '#4f8f6a', '#e2dccb', '#3a4f8a', '#d9a23c'], plain=0.75), runs=(2, 5)); return s.done()
@row
def lotions(r):
    s = Row('#8a8d88'); fillrow(s, r, lambda q: bottle(m_(q.uniform(0.055, 0.085)), m_(q.uniform(0.13, 0.22)), q, ['CREAM', 'SUN 30', 'SYRUP', 'TONIC', 'BABY OIL', 'HAND WASH'], ['#e4e0d4', '#7a3a1c', '#cfd8dc', '#d8b48a', '#5f8f9a'][q.integers(5)], ['#f0ece0', '#22548a', '#c9a13a'][q.integers(3)], ['#e4e0d4', '#5f8f9a', '#c97f7a', '#2f5a6a'], neck=0.5, shoulder=0.76, glass=0.35, lab=(0.16, 0.66))); return s.done()
TITLES = ['The Salt Road', 'Low Water', 'Marl', 'A Lamp for Anna', 'Harbour Law', 'The Long Quay', 'Nine Winters', 'Glass Tide', 'Ordinary Saints', 'The Ferryman', 'Copper & Rain', 'Drift', 'Letters to Wick', 'North of Here', 'The Cold Room', 'Birds of the Coast', 'Knots', 'Bread', 'Atlas of Fog', 'The Tenant', 'Small Engines', 'Tidal', 'Black Kiln', 'The Orchard', 'Seven Bells', 'Sleepers']
def spines(r, back, h0, h1, w0, w1, pal):
    s = Row(back); x = 4
    while x < W - 12:
        if r.random() < 0.03: x += r.integers(20, 70); continue
        w = int(m_(r.uniform(w0, w1))); h = int(m_(r.uniform(h0, h1))); c = pal[r.integers(len(pal))]; im = Image.new('RGB', (h, w), c); d = ImageDraw.Draw(im); t = TITLES[r.integers(len(TITLES))]; f = ['Oswald', 'PlayfairSC', 'BarlowCondensed-Bold', 'SpecialElite', 'AbrilFatface'][r.integers(5)]; g = ['#e6d8ae', '#f0ece0', '#1f1c18', '#d9b45a'][r.integers(3) if ink(c) != '#1c1c1c' else 2]
        if r.random() < 0.5: [d.rectangle((h * a, 0, h * a + 5, w), fill=g) for a in (0.06, 0.92)]
        if r.random() < 0.3: d.rectangle((h * 0.62, 0, h * 0.86, w), fill=pal[r.integers(len(pal))])
        if w > 16: fit(d, t.upper() if r.random() < 0.4 else t, f, h * 0.5, w * 0.62, w * 0.2, h * 0.36, g)
        a = np.asarray(im.rotate(90, expand=True), float); u = np.linspace(-1, 1, a.shape[1]); a = a * (0.62 + 0.45 * np.sqrt(np.clip(1 - u ** 4, 0, 1)))[None, :, None] * r.uniform(0.85, 1.05); s.stamp(x, a, np.ones(a.shape[:2]), sh=5); x += a.shape[1] + r.integers(0, 3)
    return s.done()
BOOK = ['#5f2723', '#24404e', '#37492f', '#7a673a', '#c4b795', '#322b3f', '#8f4c2c', '#1b2631', '#a09a88', '#6d2f3c', '#3f5f5a', '#d2c9b2']
@row
def books(r): return spines(r, '#241a12', 0.19, 0.275, 0.018, 0.052, BOOK)
@row
def books_b(r): return spines(r, '#241a12', 0.17, 0.25, 0.014, 0.034, ['#b3372b', '#d8952f', '#23566b', '#e4dfd2', '#4c6d3c', '#d5b94c', '#1f1c18', '#6f9087', '#8a3d52'])
def cover(w, r):
    """Front of a record sleeve"""
    pal = [PACK[i] for i in r.permutation(len(PACK))[:4]]; im = Image.new('RGB', (w, w), pal[0]); d = ImageDraw.Draw(im); k = r.integers(4)
    if k == 0: [d.ellipse((w * (0.5 - q), w * (0.52 - q), w * (0.5 + q), w * (0.52 + q)), fill=pal[i % 4]) for i, q in enumerate(np.linspace(0.40, 0.06, 6))]
    elif k == 1: [d.polygon([(w * u, w * (0.4 + 0.12 * i + 0.07 * math.sin(u * 7 + i * 1.3))) for u in np.linspace(0, 1, 30)] + [(w, w), (0, w)], fill=pal[(i + 1) % 4]) for i in range(5)]
    elif k == 2: [d.rectangle((w * r.uniform(0, 0.8), w * r.uniform(0.2, 0.8), w * r.uniform(0.3, 1), w * r.uniform(0.4, 1)), fill=pal[i % 4]) for i in range(7) if True] if False else [d.rectangle((w * 0.12 * i, w * 0.25, w * (0.12 * i + 0.07), w * (0.95 - 0.09 * (i % 5))), fill=pal[1 + i % 3]) for i in range(8)]
    else: blobart(d, r, w * 0.05, w * 0.22, w * 0.95, w * 0.95, pal[1:])
    fit(d, ['LOW TIDE', 'Night Crane', 'THE SLIPWAY FIVE', 'Kelp', 'Rosa Quill', 'STATIC HARBOUR', 'Undertow', 'BRASS & SALT', 'Lantern Street'][r.integers(9)], FAT[r.integers(len(FAT))], w * 0.86, w * 0.13, w * 0.05, w / 2, ink(pal[0])); return np.asarray(im, float)
@row
def records(r):
    s = Row('#2a2119'); x = 6
    while x < W - 60: w = int(m_(0.285)); a = cover(w, r); u = np.linspace(1.05, 0.92, w); s.stamp(x, a * u[None, :, None], np.ones((w, w)), dy=2); x += w + r.integers(6, 22)
    return s.done()
@row
def spirits(r):
    s = Row('#1f1712'); L = ['#8a4a12', '#c98a2a', '#dfe8e6', '#5a2208', '#2f5a34', '#a8c8d0', '#6a1420', '#d9b45a']
    fillrow(s, r, lambda q: bottle(m_(q.uniform(0.070, 0.10)), m_(q.uniform(0.23, 0.295)), q, ['RUM', 'DRY GIN', 'BOURBON', 'WHISKY', 'VODKA', 'BITTERS', 'BRANDY', 'VERMOUTH'], L[q.integers(8)], ['#1c1c1c', '#c9a13a', '#7a1f1c', '#d8d4c6'][q.integers(4)], ['#e4dcc4', '#1f1c18', '#7a1f1c', '#c9a94a', '#2a3f4a'], neck=q.uniform(0.26, 0.42), shoulder=q.uniform(0.5, 0.68), glass=1.0, lab=(0.12, 0.46)), runs=(1, 4), gap=(4, 14)); return s.done()
@row
def paint(r): s = Row('#4a4d4c'); fillrow(s, r, lambda q: tin(m_(q.choice([0.11, 0.17])), m_(q.uniform(0.13, 0.19)), q, ['EXTERIOR WHITE', 'PRIMER', 'DECK STAIN', 'VARNISH', 'METAL GREY'], ['#dcd8cc', '#23566b', '#b3372b', '#4c6d3c', '#d8952f', '#2a2a2a']) if q.random() < 0.6 else box(m_(q.uniform(0.10, 0.2)), m_(q.uniform(0.09, 0.2)), q, ['WOOD SCREWS', 'WALL PLUGS', 'HINGES', 'SANDPAPER', 'FUSES'], ['#c2b590', '#d8952f', '#23566b', '#dcd8cc', '#b3372b'], plain=0.6)); return s.done()
@row
def gadgets(r): s = Row('#33363a'); fillrow(s, r, lambda q: box(m_(q.uniform(0.16, 0.32)), m_(q.uniform(0.14, 0.27)), q, ['RADIO', 'HEADPHONES', 'SPEAKER', 'CAMERA', 'ROUTER', 'CHARGER', 'TURNTABLE'], ['#e4e0d4', '#22344a', '#1c1c1e', '#b3372b', '#6f9087', '#d5b94c'], plain=0.55), runs=(1, 4)); return s.done()
@row
def ammo(r): s = Row('#26282a'); fillrow(s, r, lambda q: box(m_(q.uniform(0.08, 0.14)), m_(q.uniform(0.05, 0.10)), q, ['9 MM', '12 GAUGE', '.44', '5.56', 'SMOKELESS', 'TARGET LOAD'], ['#8f1f2a', '#2a3a2c', '#c2b590', '#22344a', '#c8662c', '#1c1c1e'], plain=0.3), runs=(3, 8), gap=(1, 4)); return stack(s, r).done()
@row
def folded(r):
    s = Row('#3b3026'); C = ['#c9c2b0', '#2f3a4c', '#5d2f2f', '#4d5a47', '#8a7a62', '#1f2124', '#6d7f8c', '#a8734a', '#d8d2c4', '#7a3a44']; x = 14
    while x < W - 200:
        w = int(m_(r.uniform(0.24, 0.30))); n = r.integers(3, 8); y = 0; c0 = hx(C[r.integers(len(C))])
        for i in range(n):
            h = int(m_(r.uniform(0.026, 0.040)));
            if y + h > H * 0.92: break
            c = c0 if r.random() < 0.6 else hx(C[r.integers(len(C))]); u = np.linspace(-1, 1, w); v = np.linspace(1, -1, h)[:, None]; m = np.clip((1 - np.abs(u) ** 9)[None] * 40 * (1 - np.abs(v) ** 6), 0, 1); a = c[None, None] * (0.55 + 0.45 * (v * 0.5 + 0.5) + 0.10 * np.sin(u * 5 + i)[None] * 0.4)[..., None]; a = a * np.ones((h, w, 1)); a[h // 2] *= 0.72; s.stamp(x + r.integers(-3, 4), a, m, sh=4, dy=y); y += h - 2
        x += w + r.integers(18, 46)
    return s.done()
@row
def shoes(r):
    s = Row('#4a4137'); x = 20
    while x < W - 200:
        w, h = int(m_(0.27)), int(m_(r.uniform(0.10, 0.17))); c = hx(['#2a1c14', '#1c1c1e', '#c9c2b0', '#7a2f2a', '#2f3a4c', '#8a6440', '#d8d4c6'][r.integers(7)]); sole = hx('#e4e0d4' if r.random() < 0.5 else '#2a2624')
        for q in range(2):
            im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tl = h * 0.02; P = [(w * 0.03, h * 0.84), (w * 0.02, tl + h * 0.10), (w * 0.10, tl), (w * 0.33, tl + h * 0.05), (w * 0.42, h * 0.32), (w * 0.66, h * 0.52), (w * 0.90, h * 0.60), (w * 0.98, h * 0.74), (w * 0.98, h * 0.84)]; d.polygon(P, fill=tuple(c.astype(int)) + (255,)); d.rectangle((w * 0.02, h * 0.83, w * 0.98, h * 0.97), fill=tuple(sole.astype(int)) + (255,)); [d.line((w * (0.36 + 0.07 * i), h * (0.20 + 0.10 * i), w * (0.44 + 0.07 * i), h * (0.14 + 0.10 * i)), fill=(230, 226, 214, 255), width=4) for i in range(4)]
            im = im.filter(ImageFilter.GaussianBlur(1.2)); a = np.asarray(im, float); g = np.linspace(1.15, 0.7, h)[:, None, None]; s.stamp(x + q * int(w * 0.16), a[..., :3] * g, a[..., 3] / 255, sh=6)
        x += int(w * 1.16) + r.integers(30, 90)
    return s.done()
@row
def bread(r):
    s = Row('#5a4632'); x = 10
    while x < W - 90:
        k = r.integers(4); w = int(m_([0.22, 0.12, 0.30, 0.14][k])); h = int(m_([0.12, 0.075, 0.075, 0.09][k])); u, v = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); m = np.clip((1 - (np.abs(u) ** 2.6 + np.abs(np.where(v > 0, v * 0.8, v)) ** 2.4)) * h * 0.3, 0, 1); z = np.sqrt(np.clip(1 - u * u * 0.9 - v * v * 0.8, 0, 1)); n = ndi.gaussian_filter(r.standard_normal((h, w)), 5); n /= n.std() + 1e-6; c = hx(['#b4722f', '#c98f45', '#a8652a', '#8f5226'][k])[None, None] * (0.45 + 0.7 * z + 0.07 * n)[..., None]
        if k in (0, 2):
            for q in np.linspace(-0.7, 0.7, 4 if k == 0 else 6): c = np.where((np.abs(u - q - v * 0.18) < 0.045)[..., None], hx('#e3c793')[None, None] * (0.6 + 0.4 * z)[..., None], c)
        for _ in range(r.integers(1, 4)):
            if x > W - w: break
            s.stamp(x, np.clip(c * r.uniform(0.9, 1.08), 0, 255), m, sh=6); x += int(w * r.uniform(0.86, 1.0))
        x += r.integers(4, 24)
    return s.done()
# ------------------------------------------------------------------ pictures: name -> (width, height) in final pixels
PICS = {}
def pic(w, h):
    def d(fn): PICS[fn.__name__] = (w, h, fn); return fn
    return d
def grain(a, r, k=4): return np.clip(a + r.standard_normal(a.shape[:2])[..., None] * k, 0, 255)
def board(w, h, title, L, r, bg='#1c211f', fg='#e9e2d0', ac='#e0a83a', f='PermanentMarker', cols=2):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.rectangle((6, 6, w - 7, h - 7), outline=fg, width=4); t = fit(d, title, f, w * 0.8, h * 0.13, h * 0.055, w / 2, ac); y0 = h * 0.24; n = -(-len(L) // cols); cw = w / cols
    for i, (a, b) in enumerate(L): x = (i // n) * cw + cw * 0.08; y = y0 + (i % n) * (h * 0.72 / n); s = min(h * 0.62 / n, cw * 0.085); d.text((x, y), a, font=font('BarlowCondensed-Bold' if f != 'PermanentMarker' else f, s), fill=fg); q = font('BarlowCondensed-Bold' if f != 'PermanentMarker' else f, s); d.text((x + cw * 0.86 - d.textlength(b, font=q), y), b, font=q, fill=ac)
    return np.asarray(im, float)
@pic(512, 320)
def menu_cafe(r, w, h):
    a = board(w, h, 'Today', [('Flat white', '3.40'), ('Espresso', '2.20'), ('Long black', '2.80'), ('Hot chocolate', '3.60'), ('Mint tea', '2.40'), ('Oat slice', '2.90'), ('Almond bun', '3.10'), ('Rye toast', '4.50'), ('Crab roll', '9.80'), ('Soup & bread', '7.20')], r); n = ndi.gaussian_filter(r.standard_normal((h, w)), 26); return grain(a + (n / n.std() * 5)[..., None], r, 3)
@pic(512, 320)
def menu_food(r, w, h):
    im = Image.new('RGB', (w, h), '#a3271f'); d = ImageDraw.Draw(im); X = [('PERCH BURGER', '6.50'), ('DOUBLE STACK', '8.90'), ('SALT FRIES', '3.20'), ('FISH & SLAW', '7.80')]; cw = w / 4
    for i, (n, p) in enumerate(X):
        x0 = i * cw + 8; d.rounded_rectangle((x0, 12, x0 + cw - 16, h - 12), 14, fill='#f1e6cc'); cx = x0 + cw / 2 - 8; cy = h * 0.40; s = cw * 0.34
        if i < 2:
            lay = ['#c98a3e', '#5f8a35', '#5a2f1c', '#e2a92f'] * (i + 1); d.pieslice((cx - s, cy - s * 1.1, cx + s, cy + s * 0.5), 180, 360, fill='#c98a3e'); y = cy - s * 0.28
            for c in lay[1:]: d.rounded_rectangle((cx - s * 1.05, y, cx + s * 1.05, y + s * 0.17), 6, fill=c); y += s * 0.17
            d.rounded_rectangle((cx - s, y, cx + s, y + s * 0.34), 12, fill='#c98a3e')
        elif i == 2: d.polygon([(cx - s * 0.7, cy - s * 0.2), (cx + s * 0.7, cy - s * 0.2), (cx + s * 0.5, cy + s), (cx - s * 0.5, cy + s)], fill='#a3271f'); [d.line((cx + s * u, cy - s * 0.15, cx + s * u * 1.25, cy - s * (0.7 + 0.4 * ((i_ * 7) % 5) / 5)), fill='#e8b84a', width=9) for i_, u in enumerate(np.linspace(-0.6, 0.6, 9))]
        else: d.ellipse((cx - s, cy - s * 0.5, cx + s, cy + s * 0.7), fill='#dcd6c6'); d.ellipse((cx - s * 0.75, cy - s * 0.35, cx + s * 0.35, cy + s * 0.25), fill='#c9862f'); d.ellipse((cx + s * 0.05, cy, cx + s * 0.75, cy + s * 0.5), fill='#8fa84a')
        fit(d, n, 'BebasNeue', cw * 0.78, h * 0.10, h * 0.68, cx, '#2a1c16'); fit(d, p, 'Alfa', cw * 0.6, h * 0.12, h * 0.82, cx, '#a3271f')
    return np.asarray(im, float)
@pic(256, 320)
def poster_a(r, w, h):
    im = Image.new('RGB', (w, h), '#d8c9a4'); d = ImageDraw.Draw(im); d.rectangle((14, 14, w - 15, h * 0.74), fill='#2f7f86'); d.ellipse((w * 0.52, h * 0.10, w * 0.82, h * 0.34), fill='#e6a63c'); d.polygon([(w * 0.2, h * 0.58), (w * 0.44, h * 0.16), (w * 0.44, h * 0.58)], fill='#f0e8d4'); d.polygon([(w * 0.47, h * 0.22), (w * 0.47, h * 0.58), (w * 0.72, h * 0.58)], fill='#e4d6b4'); d.polygon([(w * 0.16, h * 0.60), (w * 0.78, h * 0.60), (w * 0.66, h * 0.68), (w * 0.26, h * 0.68)], fill='#8f2f26'); [d.line([(x, h * (0.69 + 0.012 * i) + math.sin(x * 0.11 + i) * 3) for x in range(14, w - 14, 6)], fill='#d9ece8', width=3) for i in range(3)]; fit(d, 'REGATTA WEEK', 'Staatliches', w * 0.86, h * 0.13, h * 0.79, w / 2, '#22384a'); fit(d, 'PORT MAREN', 'BarlowCondensed-Bold', w * 0.6, h * 0.05, h * 0.925, w / 2, '#8f2f26'); return grain(np.asarray(im, float), r, 5)
@pic(256, 320)
def poster_b(r, w, h):
    im = Image.new('RGB', (w, h), '#1d1a2c'); d = ImageDraw.Draw(im); [d.arc((w * (0.5 - q), h * (0.42 - q * 0.8), w * (0.5 + q), h * (0.42 + q * 0.8)), 200, 520, fill=c, width=9) for q, c in zip((0.42, 0.34, 0.26, 0.18), ('#d8533a', '#e08a3a', '#e6c04a', '#6fb0a4'))]; d.ellipse((w * 0.44, h * 0.38, w * 0.56, h * 0.47), fill='#f0e8d4'); fit(d, 'UNDERTOW', 'Righteous', w * 0.86, h * 0.12, h * 0.73, w / 2, '#f0e8d4'); fit(d, '101.9 · ALL NIGHT', 'BarlowCondensed-Bold', w * 0.7, h * 0.055, h * 0.88, w / 2, '#e08a3a'); return grain(np.asarray(im, float), r, 5)
@pic(256, 320)
def poster_c(r, w, h):
    im = Image.new('RGB', (w, h), '#e2dac6'); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h * 0.62), fill='#b5472f'); d.polygon([(0, h * 0.62), (w * 0.3, h * 0.30), (w * 0.55, h * 0.52), (w * 0.78, h * 0.24), (w, h * 0.5), (w, h * 0.62)], fill='#5a2a2a'); d.polygon([(0, h * 0.62), (w * 0.2, h * 0.5), (w * 0.6, h * 0.62)], fill='#33201f'); d.ellipse((w * 0.36, h * 0.08, w * 0.62, h * 0.28), fill='#efd79c'); fit(d, 'RIDGE ROAD', 'Alfa', w * 0.88, h * 0.11, h * 0.68, w / 2, '#33201f'); fit(d, 'TAKE THE LONG WAY', 'BarlowCondensed-Bold', w * 0.8, h * 0.06, h * 0.84, w / 2, '#b5472f'); return grain(np.asarray(im, float), r, 5)
@pic(256, 320)
def notice(r, w, h):
    n = ndi.gaussian_filter(r.standard_normal((h, w)), 1.2); a = np.ones((h, w, 3)) * hx('#a67c4e') * (1 + 0.09 * n / n.std())[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype('u1')); d = ImageDraw.Draw(im)
    for i in range(11): x, y = r.uniform(6, w - 90), r.uniform(6, h - 100); q, p = r.uniform(56, 92), r.uniform(48, 96); c = ['#f1ecdd', '#efe08a', '#cfe0e4', '#f0c8b0', '#dfe8cf'][r.integers(5)]; d.rectangle((x + 3, y + 4, x + q + 3, y + p + 4), fill='#6f5232'); d.rectangle((x, y, x + q, y + p), fill=c); fit(d, ['LOST CAT', 'ROOM TO LET', 'BAND PRACTICE', 'FOR SALE', 'YOGA', 'TIDES', 'WANTED: COOK'][r.integers(7)], 'Oswald', q * 0.85, p * 0.2, y + p * 0.12, x + q / 2, '#2a2a2a'); [d.line((x + 7, y + p * (0.45 + 0.11 * k), x + q - 7 - 12 * (k % 2), y + p * (0.45 + 0.11 * k)), fill='#8a8678', width=2) for k in range(4)]; d.ellipse((x + q / 2 - 4, y + 1, x + q / 2 + 4, y + 9), fill=['#c0392b', '#2f6e9a', '#3f8a5a'][r.integers(3)])
    return np.asarray(im, float)
def screen(w, h, kind, r):
    im = Image.new('RGB', (w, h), '#06070c'); d = ImageDraw.Draw(im)
    if kind == 0:                                                             # a little shooter: rows of crabs over a harbour
        [d.rectangle((x - 5, y - 3, x + 5, y + 3), fill=c) or d.rectangle((x - 8, y - 6, x - 5, y), fill=c) or d.rectangle((x + 5, y - 6, x + 8, y), fill=c) for j, c in enumerate(('#ff5a4a', '#ffb03a', '#5ae07a')) for y in (26 + j * 20,) for x in range(18, w - 10, 24)]; d.polygon([(w / 2 - 9, h - 14), (w / 2, h - 28), (w / 2 + 9, h - 14)], fill='#7ad8ff'); d.line((w / 2, h - 34, w / 2, h - 62), fill='#ffffff', width=2); d.text((6, 4), '01280', font=font('BebasNeue', 14), fill='#ffffff')
    elif kind == 1: d.rectangle((0, 0, w, h * 0.45), fill='#3a2a7a'); d.ellipse((w * 0.3, h * 0.14, w * 0.7, h * 0.5), fill='#ff8a3a'); d.rectangle((0, h * 0.45, w, h), fill='#1c3a2a'); d.polygon([(w * 0.45, h * 0.45), (w * 0.55, h * 0.45), (w * 1.0, h), (0, h)], fill='#3a3a44'); [d.polygon([(w * (0.5 - 0.006 * k), h * (0.45 + 0.018 * k * k)), (w * (0.5 + 0.006 * k), h * (0.45 + 0.018 * k * k)), (w * (0.5 + 0.009 * k), h * (0.46 + 0.02 * k * k)), (w * (0.5 - 0.009 * k), h * (0.46 + 0.02 * k * k))], fill='#ffffff') for k in range(1, 6)]; d.rectangle((w * 0.40, h * 0.76, w * 0.60, h * 0.90), fill='#e0332a'); d.rectangle((w * 0.44, h * 0.68, w * 0.56, h * 0.77), fill='#8ad0ff')
    elif kind == 2: d.rectangle((0, 0, w, h), fill='#1f4a7a'); d.rectangle((0, h * 0.74, w, h * 0.92), fill='#b8281f'); fit(d, 'HARBOUR NEWS', 'BebasNeue', w * 0.9, h * 0.12, h * 0.77, w / 2, '#ffffff'); d.ellipse((w * 0.38, h * 0.16, w * 0.62, h * 0.44), fill='#c08a6a'); d.pieslice((w * 0.24, h * 0.42, w * 0.76, h * 1.06), 180, 360, fill='#22344a'); d.rectangle((0, h * 0.74, w, h * 0.92), outline='#ffffff')
    elif kind == 4:                                                           # till
        d.rectangle((0, 0, w, h), fill='#e9ecee'); d.rectangle((0, 0, w, 22), fill='#22344a'); fit(d, 'SALE 0412', 'BarlowCondensed-Bold', w * 0.7, 14, 3, w / 2, '#ffffff'); [d.rectangle((6 + 30 * (i % 4), 74 + 28 * (i // 4), 32 + 30 * (i % 4), 98 + 28 * (i // 4)), fill=['#d8952f', '#2f7f9a', '#4c8a5c', '#b3372b'][(i * 5) % 4]) for i in range(12)]; [d.line((8, 32 + 10 * i, 60 + 9 * (i % 3), 32 + 10 * i), fill='#59616a', width=3) for i in range(4)]; d.text((82, 38), '18.40', font=font('BarlowCondensed-Bold', 20), fill='#1c1c1c')
    elif kind == 5:                                                           # office machine: a table and a chart
        d.rectangle((0, 0, w, h), fill='#dfe5ea'); d.rectangle((0, 0, w, 12), fill='#2b5d8a'); [d.line((0, 20 + 9 * i, w, 20 + 9 * i), fill='#b4bec8') for i in range(9)]; [d.line((x, 16, x, 94), fill='#b4bec8') for x in range(0, w, 22)]; [d.rectangle((12 + 19 * i, 152 - q, 25 + 19 * i, 152), fill='#2b7da0' if i % 2 else '#d8752f') for i, q in enumerate((22, 34, 28, 46, 40, 52))]
    elif kind == 6:                                                           # a match on television
        d.rectangle((0, 0, w, h), fill='#2d7a3a'); [d.rectangle((0, y, w, y + 13), fill='#34883f') for y in range(0, h, 26)]; d.line((w / 2, 0, w / 2, h), fill='#dfeee0', width=2); d.ellipse((w / 2 - 22, h / 2 - 22, w / 2 + 22, h / 2 + 22), outline='#dfeee0', width=2); [d.rectangle((x, y, x + 5, y + 9), fill=c) for x, y, c in ((22, 40, '#d8332a'), (50, 90, '#d8332a'), (88, 60, '#e8e8f0'), (100, 112, '#e8e8f0'), (70, 30, '#d8332a'), (34, 124, '#e8e8f0'))]; d.rectangle((4, 4, 58, 18), fill='#14202c'); d.text((8, 4), 'PTM 2-1', font=font('BarlowCondensed-Bold', 13), fill='#ffffff')
    elif kind == 7:                                                           # falling blocks
        d.rectangle((0, 0, w, h), fill='#120c22'); [d.rectangle((24 + 10 * x, 146 - 10 * y, 32 + 10 * x, 154 - 10 * y), fill=['#ff4a7a', '#4ad8ff', '#ffd84a', '#7aff6a'][(x * 3 + y * 5) % 4]) for x in range(8) for y in range(7) if (x * 7 + y * 11) % 5 > y - 3]; [d.rectangle((54 + 10 * x, 30 + 10 * y, 62 + 10 * x, 38 + 10 * y), fill='#4ad8ff') for x, y in ((0, 0), (1, 0), (2, 0), (1, 1))]; d.rectangle((20, 8, 108, 156), outline='#8a6aff', width=2)
    else: d.rectangle((0, 0, w, h), fill='#0d3a2a'); [d.line((x, h, x + 26, 0), fill='#1f6a4a', width=2) for x in range(-20, w, 22)]; fit(d, 'INSERT', 'BebasNeue', w * 0.8, h * 0.2, h * 0.24, w / 2, '#ffe04a'); fit(d, 'COIN', 'BebasNeue', w * 0.8, h * 0.24, h * 0.5, w / 2, '#ffe04a')
    a = np.asarray(im, float); a[::3] *= 0.72; return a
@pic(128, 160)
def screen_a(r, w, h): return screen(w, h, 0, r)
@pic(128, 160)
def screen_b(r, w, h): return screen(w, h, 1, r)
@pic(128, 160)
def screen_c(r, w, h): return screen(w, h, 2, r)
@pic(128, 160)
def screen_d(r, w, h): return screen(w, h, 3, r)
@pic(128, 160)
def screen_till(r, w, h): return screen(w, h, 4, r)
@pic(128, 160)
def screen_desk(r, w, h): return screen(w, h, 5, r)
@pic(128, 160)
def screen_match(r, w, h): return screen(w, h, 6, r)
@pic(128, 160)
def screen_blocks(r, w, h): return screen(w, h, 7, r)
def plate(w, h, bg, fg, top, sub='', f='BarlowCondensed-Bold', frame=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); fit(d, top, f, w * 0.84, h * (0.50 if sub else 0.66), h * (0.12 if sub else 0.16), w / 2, fg)
    if not sub: a = np.asarray(im).astype(int); y = np.nonzero(np.abs(a - a[0, 0]).sum(-1).any(1))[0]; im = Image.fromarray(np.roll(a, int(h / 2 - (y[0] + y[-1]) / 2), 0).astype('u1')); d = ImageDraw.Draw(im)
    frame and d.rectangle((6, 6, w - 7, h - 7), outline=frame, width=5); sub and fit(d, sub, 'BarlowCondensed-Bold', w * 0.8, h * 0.2, h * 0.70, w / 2, fg); return np.asarray(im, float)
@pic(256, 128)
def sign_open(r, w, h): return plate(w, h, '#0a0a10', '#ff5a4a', 'OPEN', f='Monoton', frame='#4ac8ff')
@pic(256, 128)
def sign_exit(r, w, h): return plate(w, h, '#0f7a46', '#f4fff6', 'EXIT')
@pic(256, 128)
def sign_staff(r, w, h): return plate(w, h, '#e6e2d6', '#24282c', 'STAFF ONLY', frame='#24282c')
@pic(256, 128)
def sign_sale(r, w, h): return plate(w, h, '#b3271f', '#fff6e4', 'SALE', 'UP TO HALF PRICE', 'Alfa')
@pic(256, 128)
def sign_atm(r, w, h): return plate(w, h, '#12406a', '#f2f6fa', 'ATM', 'CASH 24 HOURS')
@pic(256, 128)
def sign_care(r, w, h): return plate(w, h, '#f2f6f4', '#0f7a46', 'PRESCRIPTIONS', 'PLEASE WAIT TO BE CALLED')
@pic(256, 128)
def sign_rules(r, w, h): return plate(w, h, '#e8c22a', '#1c1c1c', 'CAMERAS ON', 'ALL THIEVES WILL BE CAUGHT')
@pic(256, 128)
def sign_house(r, w, h): return plate(w, h, '#1c211f', '#e0a83a', 'Fresh daily', f='PermanentMarker')
def main(names):
    S = Image.open(OUT + 'sheet.png').convert('RGB') if names and os.path.exists(OUT + 'sheet.png') else Image.new('RGB', (2048, 2048), '#3a3632'); UV = {}
    for i, (n, fn) in enumerate(ROWS.items()):
        x, y = (i % 2) * 1024, (i // 2) * 160; UV[n] = [x, y, x + 1024, y + 160]
        if not names or n in names: S.paste(Image.fromarray(fn(np.random.default_rng(100 + i)).astype('u1')).resize((1024, 160), Image.LANCZOS), (x, y))
    y0 = -(-len(ROWS) // 2) * 160; x = 0; y = y0; assert y0 + 448 <= 2048, y0; small = []; flat_ = []
    for i, (n, (w, h, fn)) in enumerate(PICS.items()):
        if h == 160: small.append(n); px, py = 1024 + (len(small) - 1) * 128, y0 - 160                  # the free half of the last row
        elif h == 128: flat_.append(n); px, py = (len(flat_) - 1) * 256, y0 + 320
        else: px, py = x, y; x += w
        UV[n] = [px, py, px + w, py + h]
        if not names or n in names: S.paste(Image.fromarray(np.clip(fn(np.random.default_rng(500 + i), w * 2, h * 2) if h > 160 else fn(np.random.default_rng(500 + i), w, h), 0, 255).astype('u1')).resize((w, h), Image.LANCZOS), (px, py))
    S.save(OUT + 'sheet.png'); json.dump({k: [round(c / 2048, 6) for c in v] for k, v in UV.items()}, open(OUT + 'goods.json', 'w')); S.save(R + '/game/art/tex/goods.png'); print(len(ROWS), 'rows', len(PICS), 'pictures, used height', y0 + 320)
if __name__ == '__main__': main(sys.argv[1:])
