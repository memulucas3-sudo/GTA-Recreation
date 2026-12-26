"""2048x2048 signage atlas: every brand here is invented for Port Maren."""
import os, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, '..', 'fonts'); OUT = os.path.join(HERE, '..', '..', 'build', 'signs'); os.makedirs(OUT, exist_ok=True)
Z = 2; S = 2048; atlas = Image.new('RGBA', (S * Z, S * Z), (0, 0, 0, 0)); uv = {}; cur = [0, 0, 0]; rng = np.random.default_rng(9)
def font(n, sz): f = ImageFont.truetype(os.path.join(FD, n + '.ttf'), int(sz)); return f
def cell(name, im):
    w, h = im.size[0] // Z, im.size[1] // Z
    if cur[0] + w > S: cur[0] = 0; cur[1] += cur[2]; cur[2] = 0
    x, y = cur[0], cur[1]; assert y + h <= S, name; atlas.paste(im, (x * Z, y * Z)); uv[name] = [(x + 1) / S, (y + 1) / S, (x + w - 1) / S, (y + h - 1) / S, w / h]; cur[0] += w; cur[2] = max(cur[2], h)
def hexc(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
def fit(txt, fn, w, h, spacing=0):
    sz = h
    while sz > 8:
        f = font(fn, sz); b = f.getbbox(txt)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: return f, b
        sz *= 0.95
    return f, b
def centre(d, box, txt, fn, col, pad=0.12, stroke=0, sc=None):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; f, b = fit(txt, fn, w * (1 - pad), h * (1 - pad * 1.6)); d.text((x0 + w / 2 - (b[0] + b[2]) / 2, y0 + h / 2 - (b[1] + b[3]) / 2), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=sc)
def grime(im, k=0.16):
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; n = np.asarray(Image.fromarray((rng.random((max(h // 24, 2), max(w // 10, 2))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype(float) / 255; a[..., :3] *= (1 - k * n)[..., None]; g = np.linspace(0, 1, h)[:, None]; a[..., :3] *= (1 - 0.1 * g)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')
def neon(txt, fn, w, h, col, bg='#0d0f14', col2=None):
    im = Image.new('RGBA', (w * Z, h * Z), hexc(bg)); gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(gl); lines = txt.split('|'); n = len(lines)
    for i, t in enumerate(lines): centre(d, (0, h * Z * i / n, w * Z, h * Z * (i + 1) / n), t, fn, hexc(col if i % 2 == 0 or not col2 else col2), 0.2)
    b = gl.filter(ImageFilter.GaussianBlur(7 * Z)); im = Image.alpha_composite(im, b); im = Image.alpha_composite(im, b); im = Image.alpha_composite(im, gl); core = Image.new('RGBA', im.size, (255, 255, 255, 0)); core.putalpha(gl.split()[3].filter(ImageFilter.MinFilter(5)).point(lambda v: int(v * 0.65))); return Image.alpha_composite(im, core)
SHOPS = [("The Gull & Anchor", 'PlayfairSC', '#1c2b3a', '#d8b665', 0), ("ROPEWALK RECORDS", 'Alfa', '#e8dcc0', '#b23a2a', 0), ("Maren Deli", 'Lobster', '#23492f', '#f1e6c8', 0), ("COPPERLINE COFFEE", 'Oswald', '#2a1d16', '#d08a4e', 0), ("Tidewell Pharmacy", 'Barlow-Bold', '#f2f2ee', '#1c7a55', 0), ("BRANDT MOTORS", 'Barlow-ExtraBoldItalic', '#b32018', '#ffffff', 0), ("Osei's Kitchen", 'Pacifico', '#d98a24', '#3b140c', 0), ("NIGHT HERON", 'Monoton', None, '#5ad0ff', 1), ("FATHOM GYM", 'Staatliches', '#15181b', '#e7e34a', 0), ("Lantern Laundry", 'Righteous', '#e6f0f4', '#2465a0', 0), ("SABLE & FINCH", 'AbrilFatface', '#14110f', '#e9dfcf', 0), ("HOOK LINE BAIT", 'PermanentMarker', '#e9dfc4', '#1f4e6e', 0),
 ("PILOT PAWN", 'Alfa', '#f0c22d', '#1a1a1a', 0), ("LEDGER BANK", 'PlayfairSC', '#2d3a35', '#e6dfcd', 0), ("CORMORANT CINEMA", 'Monoton', None, '#ff5a6e', 1), ("Orrery Books", 'AbrilFatface', '#4a2036', '#f0dfb6', 0), ("QUILL PRINT CO.", 'Staatliches', '#f3efe6', '#20242b', 0), ("Saffron House", 'Lobster', '#8c2f14', '#f6c65a', 0), ("BLUE DOOR HOSTEL", 'Oswald', '#1f4f86', '#ffffff', 0), ("STRAND ARCADE", 'Righteous', None, '#ff4fd0', 1), ("Kettle & Crumb", 'Pacifico', '#f5ead6', '#7b3f25', 0), ("VOLT ELECTRONICS", 'Barlow-ExtraBoldItalic', '#121b3a', '#6de1ff', 0), ("Juniper Florist", 'Lobster', '#dfe9d8', '#3c6b3a', 0), ("HARBOUR HARDWARE", 'Alfa', '#20443f', '#f3d9a0', 0),
 ("MARINER'S REST", 'PlayfairSC', '#3b2620', '#e9cf98', 0), ("HALYARD INSURANCE", 'Barlow-Bold', '#dfe6ea', '#17385c', 0), ("NORTHLIGHT CLINIC", 'Barlow-Bold', '#ffffff', '#0d7f8c', 0), ("REDLINE TYRES", 'Barlow-ExtraBoldItalic', '#16181a', '#ff3b2f', 0), ("KILN STREET BOXING", 'BebasNeue', '#7a1d1a', '#f3e7cf', 0), ("Moth & Flame", 'Pacifico', None, '#ffb347', 1), ("PERCH BURGER", 'Righteous', '#f4b52a', '#a32315', 0), ("SLAB PIZZA", 'Alfa', '#c5281c', '#fff4dd', 0), ("NOODLE PIER", 'Staatliches', None, '#ff6a3d', 1), ("CINDER BBQ", 'PermanentMarker', '#2b1a14', '#ff9a3d', 0), ("DRIFT SURF SHOP", 'Righteous', '#ffd9a8', '#e0573a', 0), ("Salt Scoop", 'Pacifico', '#ffe3ec', '#d1477a', 0),
 ("PAPER LANTERN", 'Staatliches', '#a81f1f', '#ffe08a', 0), ("KEY & LOCK", 'Oswald', '#ece8dc', '#2a2a2a', 0), ("GANNET NEWS", 'SpecialElite', '#efe9d9', '#151515', 0), ("DOCKSIDE LOANS", 'BebasNeue', '#14532f', '#ffe14d', 0), ("BEACON STOP 24H", 'Barlow-Bold', '#0f6a4a', '#ffffff', 0), ("BULWARK SUPPLY", 'Staatliches', '#23261f', '#d6cf9a', 0), ("QUICK COAT", 'Barlow-ExtraBoldItalic', '#0b5fae', '#ffd52e', 0), ("THREAD THEORY", 'Oswald', '#f1ece2', '#222222', 0), ("CALLOWAY TOW & SALVAGE", 'Alfa', '#1d3f52', '#f2b84b', 0), ("PORT MAREN POLICE", 'Barlow-Bold', '#14284a', '#ffffff', 0), ("ST. ALDWYN HOSPITAL", 'Barlow-Bold', '#ffffff', '#1a4f8f', 0), ("PELL MARITIME", 'Oswald', '#101a2c', '#c9d3dc', 0)]
for i, (t, fn, bg, fg, ne) in enumerate(SHOPS):
    if ne: im = neon(t, fn, 512, 64, fg)
    else:
        im = Image.new('RGBA', (512 * Z, 64 * Z), hexc(bg)); d = ImageDraw.Draw(im); k = i % 4
        if k == 1: d.rectangle([5 * Z, 5 * Z, 507 * Z, 59 * Z], outline=hexc(fg), width=2 * Z)
        if k == 2: d.rectangle([0, 0, 512 * Z, 6 * Z], fill=hexc(fg)); d.rectangle([0, 58 * Z, 512 * Z, 64 * Z], fill=hexc(fg))
        centre(d, (14 * Z, 4 * Z, 498 * Z, 60 * Z), t, fn, hexc(fg), 0.1); im = grime(im)
    cell(f'shop{i:02d}', im)
def grad(w, h, a, b): g = np.linspace(0, 1, h * Z)[:, None, None]; A = np.array(hexc(a), float)[None, None]; B = np.array(hexc(b), float)[None, None]; return Image.fromarray((A * (1 - g) + B * g).repeat(w * Z, 1).astype('uint8'), 'RGBA')
def bill(i):
    w, h = 512, 256; d = None
    if i == 0:
        im = grad(w, h, '#052a49', '#0f86a8'); d = ImageDraw.Draw(im)
        for k in range(5): d.line([(x, h * Z * (0.55 + 0.08 * k) + math.sin(x / (60 * Z) + k) * 9 * Z) for x in range(0, w * Z + 1, 8)], fill=(120, 215, 230, 110 + 25 * k), width=5 * Z)
        d.rounded_rectangle([392 * Z, 62 * Z, 442 * Z, 244 * Z], 20 * Z, fill=hexc('#0a1c2c')); d.rounded_rectangle([405 * Z, 24 * Z, 429 * Z, 80 * Z], 8 * Z, fill=hexc('#0a1c2c')); d.rectangle([392 * Z, 116 * Z, 442 * Z, 176 * Z], fill=hexc('#f1e4c3')); centre(d, (392 * Z, 120 * Z, 442 * Z, 172 * Z), 'F', 'AbrilFatface', hexc('#c4392b')); centre(d, (20 * Z, 40 * Z, 375 * Z, 130 * Z), 'FATHOM COLA', 'Alfa', hexc('#ffffff'), 0.04); centre(d, (20 * Z, 160 * Z, 375 * Z, 200 * Z), 'Refreshment runs deep.', 'Pacifico', hexc('#ffe7a8'), 0.05)
    if i == 1:
        im = grad(w, h, '#2b1034', '#f07a3c'); d = ImageDraw.Draw(im); d.ellipse([310 * Z, 60 * Z, 450 * Z, 200 * Z], fill=hexc('#ffd36b')); d.polygon([(0, 256 * Z), (0, 210 * Z), (512 * Z, 188 * Z), (512 * Z, 256 * Z)], fill=hexc('#140a1a')); d.polygon([(p[0] * Z, p[1] * Z) for p in [(270, 206), (278, 184), (318, 176), (350, 156), (404, 154), (440, 174), (470, 180), (476, 200)]], fill=hexc('#0b0710')); [d.ellipse([(x - 15) * Z, 188 * Z, (x + 15) * Z, 218 * Z], fill=hexc('#0b0710')) for x in (305, 440)]; centre(d, (18 * Z, 34 * Z, 290 * Z, 116 * Z), 'VANTRO GT', 'Barlow-ExtraBoldItalic', hexc('#ffffff'), 0.03); centre(d, (18 * Z, 118 * Z, 260 * Z, 152 * Z), 'Leave the shore behind.', 'Barlow-Medium', hexc('#ffd9b0'), 0.03)
    if i == 2: im = grad(w, h, '#0c1728', '#1d3b5e'); d = ImageDraw.Draw(im); [d.rectangle([(30 + k * 58) * Z, (186 - (k % 3) * 26) * Z, (84 + k * 58) * Z, 236 * Z], fill=hexc(['#a5432f', '#2f6a77', '#c49a3a'][k % 3])) for k in range(8)]; centre(d, (20 * Z, 24 * Z, 492 * Z, 96 * Z), 'PELL MARITIME', 'Oswald', hexc('#e5ecf2'), 0.04); centre(d, (20 * Z, 96 * Z, 492 * Z, 132 * Z), 'We carry everything.', 'PlayfairSC', hexc('#c49a3a'), 0.05)
    if i == 3: im = grad(w, h, '#ffd6e4', '#fff3da'); d = ImageDraw.Draw(im); [d.ellipse([(370 + a) * Z, (40 + b) * Z, (450 + a) * Z, (120 + b) * Z], fill=hexc(c)) for a, b, c in ((-30, 40, '#f28db2'), (30, 40, '#fbe3a1'), (0, 0, '#9fd8cf'))]; d.polygon([(345 * Z, 140 * Z), (475 * Z, 140 * Z), (410 * Z, 248 * Z)], fill=hexc('#d39a55')); centre(d, (18 * Z, 50 * Z, 330 * Z, 150 * Z), 'Salt Scoop', 'Pacifico', hexc('#d1477a'), 0.02); centre(d, (18 * Z, 164 * Z, 330 * Z, 204 * Z), 'Strand Boulevard - open late', 'Barlow-SemiBold', hexc('#7a4a3a'), 0.05)
    if i == 4: im = grad(w, h, '#101010', '#3a1420'); d = ImageDraw.Draw(im); [d.arc([(256 - r) * Z, (300 - r) * Z, (256 + r) * Z, (300 + r) * Z], 180, 360, fill=hexc('#ff4f64'), width=4 * Z) for r in range(60, 290, 26)]; centre(d, (20 * Z, 20 * Z, 492 * Z, 120 * Z), 'RADIO UNDERTOW', 'BebasNeue', hexc('#ffffff'), 0.03); centre(d, (120 * Z, 120 * Z, 392 * Z, 186 * Z), '101.9', 'Monoton', hexc('#ffd84d'), 0.03)
    if i == 5: im = grad(w, h, '#e9efe8', '#a9c9b9'); d = ImageDraw.Draw(im); d.polygon([(0, 256 * Z), (120 * Z, 120 * Z), (230 * Z, 210 * Z), (340 * Z, 90 * Z), (512 * Z, 256 * Z)], fill=hexc('#3f6b5a')); centre(d, (24 * Z, 18 * Z, 488 * Z, 92 * Z), 'FAIRLIE HEIGHTS', 'PlayfairSC', hexc('#20362e'), 0.03); centre(d, (24 * Z, 206 * Z, 488 * Z, 246 * Z), 'New homes. Old views.', 'Barlow-SemiBold', hexc('#ffffff'), 0.03)
    if i == 6: im = grad(w, h, '#f6c417', '#f08a12'); d = ImageDraw.Draw(im); centre(d, (20 * Z, 20 * Z, 492 * Z, 150 * Z), 'GULL MOBILE', 'Righteous', hexc('#17233a'), 0.03); centre(d, (20 * Z, 164 * Z, 492 * Z, 220 * Z), 'Signal clear across the bay', 'Barlow-Bold', hexc('#ffffff'), 0.03)
    if i == 7: im = grad(w, h, '#16324a', '#4a90a4'); d = ImageDraw.Draw(im); [d.polygon([(x * Z, 210 * Z), ((x + q) * Z, 210 * Z), ((x + q * 0.35) * Z, (210 - q * 1.7) * Z)], fill=hexc('#f7f3e6')) for x, q in ((330, 66), (410, 48), (276, 38))]; d.rectangle([0, 212 * Z, 512 * Z, 256 * Z], fill=hexc('#0d2335')); centre(d, (20 * Z, 24 * Z, 300 * Z, 104 * Z), 'REGATTA WEEK', 'BebasNeue', hexc('#ffffff'), 0.02); centre(d, (20 * Z, 108 * Z, 280 * Z, 150 * Z), 'Strand Pier, all month', 'Barlow-SemiBold', hexc('#ffdf8c'), 0.03)
    return grime(im, 0.1)
for i in range(8): cell(f'bill{i}', bill(i))
BL = [('HOTEL', 'BebasNeue', '#ff4a4a'), ('BAR', 'BebasNeue', '#5ad0ff'), ('EATS', 'BebasNeue', '#ffb03a'), ('LOANS', 'BebasNeue', '#f6e34a'), ('CLUB', 'BebasNeue', '#ff4fd0'), ('OPEN', 'BebasNeue', '#5dff8f'), ('PIZZA', 'BebasNeue', '#ff7043'), ('MOTEL', 'BebasNeue', '#a98bff')]
for i, (t, fn, c) in enumerate(BL):
    im = Image.new('RGBA', (64 * Z, 256 * Z), hexc('#101319')); gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(gl); n = len(t); d.rounded_rectangle([4 * Z, 4 * Z, 60 * Z, 252 * Z], 8 * Z, outline=hexc(c), width=2 * Z)
    for k, ch in enumerate(t): centre(d, (6 * Z, (10 + 236 * k / n) * Z, 58 * Z, (10 + 236 * (k + 1) / n) * Z), ch, fn, hexc(c), 0.12)
    b = gl.filter(ImageFilter.GaussianBlur(5 * Z)); im = Image.alpha_composite(Image.alpha_composite(im, b), gl); cell(f'blade{i}', im)
POST = [('LOW TIDE|FESTIVAL', '#f0b53c', '#1d2b3a'), ('LOST|PARROT', '#f4f0e4', '#222222'), ('FIGHT|NIGHT', '#a81e1e', '#f6e6c6'), ('NO|TALLYMEN', '#1c1c1c', '#f4d03f'), ('OSTRANDER|FOR MAYOR', '#1d4e89', '#ffffff'), ('THE MOTHS|LIVE', '#3b1c4a', '#ff9ed2'), ('BOAT|SALE', '#dff0f2', '#0f5b78'), ('RADIO|UNDERTOW', '#111111', '#ff4f64')]
for i, (t, bg, fg) in enumerate(POST):
    im = Image.new('RGBA', (128 * Z, 192 * Z), hexc(bg)); d = ImageDraw.Draw(im); a, b = t.split('|'); centre(d, (6 * Z, 12 * Z, 122 * Z, 62 * Z), a, 'BebasNeue', hexc(fg), 0.05); centre(d, (6 * Z, 62 * Z, 122 * Z, 104 * Z), b, 'BebasNeue', hexc(fg), 0.05); [d.line([(12 * Z, y * Z), ((60 + 50 * ((y * 7) % 13) / 13) * Z, y * Z)], fill=hexc(fg, 150), width=3 * Z) for y in range(124, 180, 11)]; cell(f'post{i}', grime(im, 0.3))
def road(i):
    q = 96; im = Image.new('RGBA', (q * Z, q * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = q * Z / 2; r = q * Z * 0.47
    if i == 0: d.polygon([(c + r * math.cos(math.radians(22.5 + 45 * k)), c + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], fill=hexc('#b3201c')); centre(d, (8 * Z, 28 * Z, 88 * Z, 68 * Z), 'STOP', 'Barlow-Bold', hexc('#ffffff'), 0.02)
    if i == 1: d.rounded_rectangle([12 * Z, 2 * Z, 84 * Z, 94 * Z], 6 * Z, fill=hexc('#f4f4f0'), outline=hexc('#1a1a1a'), width=2 * Z); centre(d, (16 * Z, 8 * Z, 80 * Z, 34 * Z), 'LIMIT', 'Barlow-Bold', hexc('#1a1a1a'), 0.02); centre(d, (16 * Z, 34 * Z, 80 * Z, 90 * Z), '50', 'Barlow-Bold', hexc('#1a1a1a'), 0.02)
    if i == 2: d.ellipse([c - r, c - r, c + r, c + r], fill=hexc('#f4f4f0'), outline=hexc('#b3201c'), width=9 * Z); d.line([(c - r * 0.65, c + r * 0.65), (c + r * 0.65, c - r * 0.65)], fill=hexc('#b3201c'), width=8 * Z); centre(d, (22 * Z, 20 * Z, 74 * Z, 76 * Z), 'P', 'Barlow-Bold', hexc('#1a1a1a'), 0.02)
    if i == 3: d.polygon([(c, c - r), (c + r, c), (c, c + r), (c - r, c)], fill=hexc('#e7b416'), outline=hexc('#1a1a1a')); d.line([(c - 10 * Z, c + 20 * Z), (c - 10 * Z, c), (c + 12 * Z, c - 8 * Z), (c + 12 * Z, c - 24 * Z)], fill=hexc('#1a1a1a'), width=6 * Z)
    if i == 4: d.rounded_rectangle([4 * Z, 26 * Z, 92 * Z, 70 * Z], 4 * Z, fill=hexc('#1a1a1a')); d.polygon([(12 * Z, 40 * Z), (60 * Z, 40 * Z), (60 * Z, 32 * Z), (86 * Z, 48 * Z), (60 * Z, 64 * Z), (60 * Z, 56 * Z), (12 * Z, 56 * Z)], fill=hexc('#f4f4f0'))
    if i == 5: d.rounded_rectangle([8 * Z, 8 * Z, 88 * Z, 88 * Z], 8 * Z, fill=hexc('#1c56a8')); centre(d, (14 * Z, 12 * Z, 82 * Z, 84 * Z), 'BUS', 'Barlow-Bold', hexc('#ffffff'), 0.04)
    if i == 6: d.rounded_rectangle([8 * Z, 8 * Z, 88 * Z, 88 * Z], 8 * Z, fill=hexc('#1a4f8f')); centre(d, (14 * Z, 12 * Z, 82 * Z, 84 * Z), 'H', 'Barlow-Bold', hexc('#ffffff'), 0.04)
    if i == 7: d.rounded_rectangle([8 * Z, 8 * Z, 88 * Z, 88 * Z], 8 * Z, fill=hexc('#f08a12')); centre(d, (10 * Z, 22 * Z, 86 * Z, 74 * Z), 'WORK', 'Barlow-Bold', hexc('#1a1a1a'), 0.04)
    return im
for i in range(8): cell(f'road{i}', road(i))
for i, n in enumerate(['MARINER BLVD', 'MERIDIAN BLVD', 'STRAND BLVD', 'HARBOUR BLVD', 'ASSEMBLY AVE', 'PILOT AVE', 'ROUTE 9', 'RIDGE ROAD']):
    im = Image.new('RGBA', (256 * Z, 48 * Z), hexc('#14613c')); d = ImageDraw.Draw(im); d.rounded_rectangle([2 * Z, 2 * Z, 254 * Z, 46 * Z], 6 * Z, outline=(255, 255, 255, 255), width=2 * Z); centre(d, (8 * Z, 2 * Z, 248 * Z, 46 * Z), n, 'Barlow-Bold', (255, 255, 255, 255), 0.08); cell(f'street{i}', im)
im = Image.new('RGBA', (256 * Z, 192 * Z), hexc('#232a2e')); d = ImageDraw.Draw(im); d.rectangle([14 * Z, 10 * Z, 176 * Z, 182 * Z], fill=hexc('#0c1114'))
for r_ in range(5):
    for c_ in range(6): d.rounded_rectangle([(20 + c_ * 26) * Z, (14 + r_ * 33) * Z, (40 + c_ * 26) * Z, (40 + r_ * 33) * Z], 4 * Z, fill=hexc(['#d24a35', '#e8b93c', '#3a9a84', '#4a78c4', '#c45a96', '#e6e2d6'][(r_ * 2 + c_) % 6])); 
    d.rectangle([16 * Z, (41 + r_ * 33) * Z, 174 * Z, (44 + r_ * 33) * Z], fill=hexc('#6b7378'))
d.rounded_rectangle([190 * Z, 20 * Z, 242 * Z, 84 * Z], 4 * Z, fill=hexc('#99a2a6')); d.rectangle([186 * Z, 120 * Z, 246 * Z, 156 * Z], fill=hexc('#0a0d0f')); cell('vending', im)
n = 512; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = 8; q = n / k      # chain link, tiles on its own texture
for i in range(-k, 2 * k): d.line([(i * q, 0), (i * q + n, n)], fill=(158, 162, 160, 255), width=7); d.line([(i * q, 0), (i * q - n, n)], fill=(128, 133, 132, 255), width=7)
im.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, 'chainlink.png'))
# ---- the county: more shops, boards that point the way, names at the edge of the villages (placed by hand in what was left of the sheet)
def at(name, im, x, y): w, h = im.size[0] // Z, im.size[1] // Z; assert np.asarray(atlas.crop((x * Z, y * Z, (x + w) * Z, (y + h) * Z)))[..., 3].max() == 0, name; atlas.paste(im, (x * Z, y * Z)); uv[name] = [(x + 1) / S, (y + 1) / S, (x + w - 1) / S, (y + h - 1) / S, w / h]
MORE = [("The Drover's Rest", 'PlayfairSC', '#2b3324', '#e3c787', 0), ("Harrow Stores", 'Lobster', '#5a2320', '#f3e3c2', 0), ("NINE MILE DINER", 'Righteous', None, '#ff5548', 1), ("ROADHOUSE 9", 'BebasNeue', None, '#ffb03a', 1), ("NINE MILE MOTEL", 'Righteous', None, '#58d6c8', 1), ("The Lobster Pot", 'Pacifico', '#17323f', '#f0b9a0', 0), ("MERRIN FISH BAR", 'Alfa', '#e9e4d4', '#1d5674', 0), ("COVE CHANDLERY", 'Oswald', '#20333b', '#e0d3b2', 0), ("VALE FARM SUPPLY", 'Alfa', '#2f5a34', '#f2e6bf', 0), ("COUNTY POLICE", 'Barlow-Bold', '#14284a', '#ffffff', 0), ("LONG HAUL TRUCK STOP", 'Barlow-ExtraBoldItalic', '#7c1f16', '#f7e7c4', 0), ("KESTREL FIELD", 'Oswald', '#e6e3d8', '#23303c', 0)]
for i, (t, fn, bg, fg, ne) in enumerate(MORE):
    if ne: im = neon(t, fn, 512, 64, fg)
    else:
        im = Image.new('RGBA', (512 * Z, 64 * Z), hexc(bg)); d = ImageDraw.Draw(im); k = (i + 1) % 4
        if k == 1: d.rectangle([5 * Z, 5 * Z, 507 * Z, 59 * Z], outline=hexc(fg), width=2 * Z)
        if k == 2: d.rectangle([0, 0, 512 * Z, 6 * Z], fill=hexc(fg)); d.rectangle([0, 58 * Z, 512 * Z, 64 * Z], fill=hexc(fg))
        centre(d, (14 * Z, 4 * Z, 498 * Z, 60 * Z), t, fn, hexc(fg), 0.1); im = grime(im)
    at(f'shop{48 + i:02d}', im, (i % 4) * 512, 1840 + (i // 4) * 64)
for i, n in enumerate(['PORT MAREN', 'HARROW CROSS', 'MERRIN COVE', 'NINE MILE', 'BEACON PASS', 'KESTREL FIELD', 'FELL ROAD', 'WEST CLIFF', 'NORTH COAST', 'RIDGE QUARRY', 'SAWMILL', 'VIEWPOINT', 'CAMPSITE', 'MOOR ROAD', 'HEADLAND', 'COAST ROAD']):
    bg = '#14613c' if i not in (5, 9, 10, 11, 12) else '#6a4a2c' if i != 5 else '#1c4f7c'; im = Image.new('RGBA', (256 * Z, 48 * Z), hexc(bg)); d = ImageDraw.Draw(im); d.rounded_rectangle([2 * Z, 2 * Z, 254 * Z, 46 * Z], 6 * Z, outline=(236, 236, 228, 255), width=2 * Z); centre(d, (10 * Z, 3 * Z, 246 * Z, 45 * Z), n, 'Barlow-Bold', (240, 240, 232, 255), 0.08); at(f'dir{i:02d}', grime(im, 0.12), 832 + (i % 4) * 256, 1632 + (i // 4) * 48)
for i, (a, b, bg, fg) in enumerate((('HARROW CROSS', 'Market day every Saturday', '#efe8d4', '#4a2a1c'), ('MERRIN COVE', 'Mind the cats. Drive slowly.', '#e8eef0', '#1d4a63'), ('NINE MILE', 'Last fuel before the fells', '#2a2f33', '#f2c14e'), ('PORT MAREN', 'Twinned with the sea', '#14284a', '#f0ead8'))):
    im = Image.new('RGBA', (192 * Z, 64 * Z), hexc(bg)); d = ImageDraw.Draw(im); d.rectangle([3 * Z, 3 * Z, 189 * Z, 61 * Z], outline=hexc(fg), width=2 * Z); centre(d, (8 * Z, 6 * Z, 184 * Z, 42 * Z), a, 'PlayfairSC' if i < 2 else 'Oswald', hexc(fg), 0.05); centre(d, (8 * Z, 40 * Z, 184 * Z, 59 * Z), b, 'Barlow-SemiBold', hexc(fg), 0.1); at(f'town{i}', grime(im, 0.2), *((1856, 1632 + 64 * i) if i < 3 else (0, 1728)))
for i, k in enumerate((-1, 1, 0)):                          # arrows: left, right, straight on
    q = 48 * Z; im = Image.new('RGBA', (q, q), hexc('#14613c')); d = ImageDraw.Draw(im); d.rounded_rectangle([2 * Z, 2 * Z, 46 * Z, 46 * Z], 6 * Z, outline=(236, 236, 228, 255), width=2 * Z); P = [(9, 20), (26, 20), (26, 10), (40, 24), (26, 38), (26, 28), (9, 28)]; P = [(x, y) if k > 0 else (48 - x, y) if k < 0 else (y, 48 - x) for x, y in P]; d.polygon([(x * Z, y * Z) for x, y in P], fill=(240, 240, 232, 255)); at(f'arr{i}', im, 200 + i * 48, 1728)
im = Image.new('RGBA', (128 * Z, 92 * Z), hexc('#c9b48c')); d = ImageDraw.Draw(im); [d.line([(0, y * Z), (128 * Z, (y + 2) * Z)], fill=hexc('#a48f68'), width=Z) for y in (22, 45, 69)]; [centre(d, (6 * Z, (4 + 28 * k) * Z, 122 * Z, (32 + 28 * k) * Z), t, 'PermanentMarker', hexc(c), 0.1) for k, (t, c) in enumerate((('EGGS', '#7a2418'), ('HONEY', '#2d4a24'), ('FIREWOOD', '#2a2622')))]; at('farm0', grime(im, 0.25), 350, 1728)
im = Image.new('RGBA', (128 * Z, 92 * Z), hexc('#f0d64a')); d = ImageDraw.Draw(im); centre(d, (4 * Z, 4 * Z, 124 * Z, 50 * Z), 'PITCHES', 'BebasNeue', hexc('#1d2b1a'), 0.05); centre(d, (4 * Z, 46 * Z, 124 * Z, 88 * Z), 'TENT 8  VAN 15', 'BebasNeue', hexc('#1d2b1a'), 0.1); at('camp0', grime(im, 0.2), 1900 - 1900 + 0, 1840 + 192) if False else None
fin = atlas.resize((S, S), Image.LANCZOS); fin.save(os.path.join(OUT, 'signs.png')); json.dump(uv, open(os.path.join(OUT, 'signs.json'), 'w')); print(len(uv), 'cells, used rows', cur[1] + cur[2]); fin.convert('RGB').crop((0, 0, 2048, cur[1] + cur[2])).resize((1400, int(1400 * (cur[1] + cur[2]) / 2048))).save('/tmp/claude-0/s/204506615364/scratchpad/s.png')
