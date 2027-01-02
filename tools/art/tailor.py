"""The cuts: which suit becomes which garment, and what is sewn onto it.   python3 tailor.py [names]"""
from sewing import *
import sewing
ALL = {}
def wear(f): ALL[f.__name__] = f; return f
C01, C02, C03, C05, C06, EL, WK = ('male_' + x for x in ('casualsuit01', 'casualsuit02', 'casualsuit03', 'casualsuit05', 'casualsuit06', 'elegantsuit01', 'worksuit01')); F1, F2, FE, FS = ('female_' + x for x in ('casualsuit01', 'casualsuit02', 'elegantsuit01', 'sportsuit01'))
SOFT = functools.lru_cache(None)(lambda sex, name, isl, q=2.2: folds_soft(sex, name, isl, q))
def folds_soft(sex, name, isl, q):
    """the big folds of another garment without its stitching and pockets"""
    m = take(sex, name, isl); M = Mesh(m.P, m.F, m.T, m.U * Z2, m.W, m.tag); n, _, cov = bring_normal(m, M, (Z2, Z2), picture(name, 'normal'), grow=0); b = Bake(M, Z2, grow=0); k = b.cov & cov; d = np.where(k[..., None], n - b.n, 0); w = gaussian_filter(k.astype('f4'), q) + 1e-4; d = np.dstack([gaussian_filter(d[..., z], q) for z in range(3)]) / w[..., None]; k[1::2] = False; k[:, 1::2] = False; return cKDTree(b.p[k]), d[k], b.n[k]
body_folds = lambda sex: folds(sex, C06, (0, 1)); sleeve_folds = lambda sex: SOFT(sex, C03, (5, 6, 7, 8), 1.4); leg_folds = lambda sex: SOFT(sex, C05, (19, 20), 2.6)
def ends(s):
    """distances to the neck opening, the hem and the cuffs"""
    j, m = joints(s.sex), s.em; x = np.abs(m[:, 0]); s.dn = s.dist(s.lone & (m[:, 1] > j['sh'][1] - 0.03) & (x < 0.135)); s.dl = s.dist(s.lone & (m[:, 1] < j['pel'][1] + 0.10) & (x < j['sh'][0] + 0.06) & (m[:, 1] > j['kn'][1] + 0.05)); s.dc = s.dist(s.lone & (x > j['sh'][0] + 0.045)); s.df = s.dist(s.lone & (m[:, 1] < j['kn'][1] + 0.05)); s.dw = s.dist(s.lone & (m[:, 1] > j['pel'][1] - 0.05) & (x < 0.24)); return s
def hemline(m, sex):
    """height of the hem of a top, for hiding what is under it"""
    e = np.concatenate([m.P[l] for l in rings(m)]); e = e[(e[:, 1] < joints(sex)['pel'][1] + 0.10) & (np.abs(e[:, 0]) < joints(sex)['sh'][0] + 0.08)]; return round(float(np.percentile(e[:, 1], 90)), 4)
low = lambda sex: (lambda c: c[1] < joints(sex)['pel'][1] + 0.12 and abs(c[0]) < 0.06); cuffs = lambda sex: (lambda c: abs(c[0]) > joints(sex)['sh'][0] + 0.10); ankles = lambda sex: (lambda c: c[1] < joints(sex)['kn'][1])
def bands(s, neck=0.018, hem_=0.0, cuff=0.0):
    """knitted bands or simple hems"""
    if neck: s.ribs(s.dn, neck, s.around('neck'), 19)
    s.ribs(s.dl, hem_, s.around('trunk'), 30) if hem_ else s.hem(s.dl)
    s.ribs(s.dc, cuff, s.around('arm'), 7.0) if cuff else s.hem(s.dc); return s
# ---- tops
def tee(name, sex, isl=(0, 1, 2, 3), paint=None, arms='arms'):
    m = dressed(take(sex, C06, isl), sex); s = Wear(name, sex, TOP).add(m, C06, 'jersey').lay().relief().edges().cloth().shade(0.20, 0.07).seams(); ends(s); bands(s)
    if paint: paint(s)
    s.finish(cover=hemline(m, sex), arms=arms); return s
def along(s):
    """how far up the cloth, evenly spaced on the surface: horizontal round the trunk, across the arm on the sleeves"""
    j = joints(s.sex); m = s.J; tg = m.tag % 100; arm = np.zeros(len(m.F), bool); c = m.P[m.F].mean(1)
    for i in np.unique(tg): arm[tg == i] = np.median(np.abs(c[tg == i][:, 0])) > j['sh'][0] - 0.01
    ax = nz(j['sh'] - j['el']); key = np.round(m.P * 2e4).astype(np.int64); f0 = np.zeros(len(m.P), int); f0[m.F.ravel()] = np.repeat(arm, 3); _, first, inv = np.unique(np.column_stack([key, f0]), axis=0, return_index=True, return_inverse=True); inv = np.asarray(inv).ravel(); F = inv[m.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); v = rows_of(Part(m.P[first], F[ok]), None, arm[ok], lambda q: ax[None] * np.where(q[:, :1] > 0, 1.0, -1.0) * [1, 0, 0] + ax[None] * [0, 1, 1])[inv]
    q, _ = H.raster(m.U[m.T.ravel()] / Z2, np.arange(len(m.T) * 3).reshape(-1, 3), v[m.F.ravel()][:, None], (Z2, Z2), 10); return np.asarray(q)[..., 0] + 5.0
@wear
def tee_m(): tee('tee_m', 1)
@wear
def tee_f(): tee('tee_f', 0)
@wear
def teeb_m(): tee('teeb_m', 1, paint=lambda s: s.own_col(((along(s) / 0.044) % 1 < 0.42) & (s.dn > 0.019), '#cfc9ba'))
@wear
def teeb_f(): tee('teeb_f', 0, paint=lambda s: s.own_col(((along(s) / 0.026) % 1 < 0.5) & (s.dn > 0.019), '#d6d0c2'))
def crane(n=400):
    """a harbour crane over three waves, for a shirt print"""
    im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); w = 13
    for a in (((110, 300), (150, 90)), ((210, 300), (190, 90)), ((150, 90), (190, 90)), ((128, 210), (200, 210)), ((60, 90), (370, 90)), ((170, 90), (170, 30)), ((170, 30), (355, 90)), ((170, 30), (70, 90)), ((320, 90), (320, 190)), ((300, 190), (340, 190)), ((300, 190), (300, 225)), ((340, 190), (340, 225)), ((300, 225), (340, 225))): d.line(a, fill=255, width=w)
    for k in range(3): d.line([(x, 325 + 24 * k + 7 * np.sin(x / 19 + k * 1.4)) for x in range(30, 380, 3)], fill=255, width=9)
    return np.asarray(im).astype('f4') / 255
def printed(s):
    j = joints(1); f = (s.p[..., 2] > 0) & (s.pc == 0); s.print_(crane(), '', 0.20, (0.0, j['sh'][1] - 0.115), '#d5cfbf', f); s.print_('PORT MAREN', 'Staatliches.ttf', 0.026, (0.0, j['sh'][1] - 0.235), '#d5cfbf', f)
@wear
def teep_m(): tee('teep_m', 1, paint=printed)
@wear
def teep_f(): tee('teep_f', 0, paint=lambda s: s.print_('UNDERTOW\n101.9 FM', 'Righteous.ttf', 0.034, (0.0, joints(0)['sh'][1] - 0.115), '#d9c9a4', (s.p[..., 2] > 0) & (s.pc == 0)))
@wear
def tank_f():
    m = take(0, C06, (0, 1)); j = joints(0); x, y, z = m.P.T; ny = j['neck'][1]; front = sm(-0.02, 0.04, z); ry = 0.075 + 0.062 * front; f1 = np.hypot(x / 0.092, (y - ny - 0.005) / ry) - 1; f2 = np.where(y > j['sh'][1] - 0.20, (0.128 + 0.050 * sm(j['sh'][1] - 0.05, j['sh'][1] - 0.17, y) - np.abs(x)) / 0.1, 1.0); m = lie(dressed(cut(m, np.minimum(np.where(y > ny - 0.20, f1, 1.0), f2)), 0), 0, j['sh'][1] - 0.11, j['sh'][1] - 0.02); s = Wear('tank_f', 0, TOP).add(m, C06, 'jersey').lay().relief(0.8).edges().cloth().shade(0.18, 0.07).seams(); ends(s); e = s.dist(s.lone & (s.em[:, 1] > j['pel'][1] + 0.15)); s.ribs(e, 0.011, s.around('neck'), 0.0, deep=0.0); s.hem(s.dl); s.finish((3200, 1100, 420, 120), cover=hemline(m, 0), arms='armsfull')
def hood(m, sex, back=0.19, n=46):
    """a hood that lies on the back: stands up round the neck, falls over the shoulders"""
    S = Surf(m); l = ring(m); P = m.P[l]; c = P.mean(0); a = np.arctan2(P[:, 0] - c[0], P[:, 2] - c[2]); o = np.argsort(a); A = np.r_[a[o] - 2 * np.pi, a[o], a[o] + 2 * np.pi]; Q = np.vstack([P[o]] * 3); th = np.linspace(-0.045, 2 * np.pi + 0.045, n); w = np.maximum(np.where(th > np.pi, 2 * np.pi - th, th), 0); B = np.column_stack([np.interp(np.where(th > np.pi, th - 2 * np.pi, th), A, Q[:, i]) for i in range(3)]); B = gaussian_filter(B, (1.0, 0), mode='nearest'); over = 0.0022 * sm(0.30, 0.0, 2 * np.pi - th)[:, None]; B = B + over * np.column_stack([np.sin(th), 0 * th, np.cos(th)]); out = np.column_stack([np.sin(th), 0 * th, np.cos(th)]); up = np.array([0, 1.0, 0]); L = 0.040 + (back - 0.040) * sm(0.6, 2.25, w); h = 0.030 + 0.020 * sm(0.4, 2.4, w); k = 7; R = [B - out * 0.006 - up * 0.016, B + up * 0.004, B + out * 0.004 + up * h[:, None] * 0.75, B + out * 0.016 + up * h[:, None], B + out * 0.032 + up * h[:, None] * 0.86]; W0 = np.array([S.near(p)[2] for p in B]); W = [W0] * 5; step = 0.006; T = [[] for _ in range(n)]
    for i in range(n):
        p = B[i].copy(); d = out[i].copy(); q, nn, _ = S.near(p); g = sm(1.9, 3.0, w[i])
        for _ in range(int(0.34 / step)):
            d = nz(d + np.array([-p[0] * 0.9 * g, -0.10 * g, 0])); d = nz(d - nn * (d @ nn)); q, nn, ww = S.near(p + d * step); p = q; T[i].append((q, nn, ww))
    for r in range(1, k + 1):
        t = r / k; row, wr = [], []
        for i in range(n): u = min(int((0.036 + L[i] * t) / step), len(T[i]) - 1); q, nn, ww = T[i][u]; row.append(q + nn * (0.0015 + 0.027 * (1 - t ** 3) * (0.8 + 0.5 * sm(1.2, 2.8, w[i])) if r < k else 0.0005)); wr.append(ww)
        R.append(np.array(row)); W.append(np.array(wr))
    R = np.array(R); f = 0.010 * (noise(R[2:-1], 13, 5, 2) - 0.5) * 2; O = nz(np.cross(np.gradient(R, axis=0), np.gradient(R, axis=1))); O = O * np.sign((O[6] * np.array([S.near(p)[1] for p in R[6]])).sum()); R[2:-1] += O[2:-1] * f[..., None]; g = outward(grid(R, np.array(W).reshape(-1, W0.shape[1]), D=1.0, tag=50), S); return g
def sweat(name, sex, hood_=True, pocket=True, fab='jersey', paint=None):
    m = take(sex, C02, None, (1,)); push(m, 0.006); gather(m, low(sex), 0.055, 0.004, 0.007); gather(m, cuffs(sex), 0.055, 0.005, 0.006); dressed(m, sex); s = Wear(name, sex, TOP).add(m, None, fab)
    if hood_: s.add(hood(m, sex), None, fab, dens=0.85, nolining=1)
    s.lay().relief(extra=[(1.0, body_folds(sex), 0), (1.15, sleeve_folds(sex), 0)]).edges().cloth().shade(0.22, 0.08).seams(); ends(s); s.dc = s.dist(s.lone & (np.abs(s.em[:, 0]) > joints(sex)['sh'][0] + 0.10), 0); s.dl = np.where(s.on(0), s.dl, 9); s.dn = s.dist(s.lone & (s.em[:, 1] > joints(sex)['sh'][1] - 0.03), 0); bands(s, 0.0 if hood_ else 0.022, 0.055, 0.055); j = joints(sex); x, y, z = np.moveaxis(s.p, -1, 0); f = (z > 0.02) & s.on(0); k = Y(sex, 1.0); hb = hemline(m, sex)
    if pocket:
        yb = hb + 0.062; pts = np.array([(-0.135, yb), (0.135, yb), (0.135, yb + 0.075), (0.088, yb + 0.180), (-0.088, yb + 0.180), (-0.135, yb + 0.075)]) * [k, 1]; s.patch(sdf(x, y, pts), f, 0.0016, (0.004, 0.009))
    if hood_:
        for sg in (-1, 1):
            c = Curve([np.array(ring_at(m, sg * 0.24)) + [0, -0.004, 0.004], *[np.array([sg * (0.040 + 0.006 * np.sin(t * 9)), j['sh'][1] - 0.015 - 0.17 * t * k, 0.0]) + [0, 0, surf_z(m, sg * 0.040, j['sh'][1] - 0.015 - 0.17 * t * k)] for t in np.linspace(0.12, 1, 8)]]); d = c.t.query(s.b.p)[0]; cord = (d < 0.0032) & s.on(0) & (z > 0); s.own_col(cord, '#c9c3b4', 0.8); s.add += np.where(cord, 0.0024 * np.sqrt(np.clip(1 - (d / 0.0034) ** 2, 0, 1)), 0).astype('f4'); s.col *= (1 - 0.45 * np.exp(-((d - 0.0042) / 0.0014) ** 2) * (~cord) * s.on(0) * (z > 0))[..., None]
    if paint: paint(s)
    s.finish(cover=hb, arms='hands'); return s
def ring_at(m, a): P = m.P[ring(m)]; c = P.mean(0); q = np.arctan2(P[:, 0] - c[0], P[:, 2] - c[2]); return P[np.argmin(np.abs(q - a))]
def surf_z(m, x, y): S = m.__dict__.setdefault('_S', Surf(m)); h = S.ray(np.array([x, y, 0.6]), np.array([0, 0, -1.0])); return 0.12 if h is None else h[0][2]
@wear
def hoodie_m(): sweat('hoodie_m', 1)
@wear
def hoodie_f(): sweat('hoodie_f', 0)
def shirt(name, sex, fab='plain', src=C03, shell=(0,), tuck=False, paint=None, col='#cfc8b6', pocket=True, extra=(), **meta):
    m = take(sex, src, None, shell); j = joints(sex); y = m.P[:, 1]
    if tuck: w = waist(sex); m = cut(m, m.P[:, 1] - (w - 0.050)); y = m.P[:, 1]; push(m, 0.007 * sm(w + 0.004, w + 0.030, y) * sm(w + 0.14, w + 0.05, y))
    dressed(m, sex, tuck=tuck)
    s = Wear(name, sex, TOP).add(m, src, fab).lay().relief(0.85, extra).edges().cloth().shade(0.24, 0.09).seams(top=0.004); ends(s); s.hem(s.dl, (0.010,)); s.hem(s.dc, (0.004, 0.058)); x, y, z = np.moveaxis(s.p, -1, 0); f = z > 0.03; hb = m.P[:, 1].min(); top_ = m.P[ring(m)][:, 1].max(); yt = j['sh'][1] + 0.045; [s.line(np.abs(x - 0.004), a, 0.0006, 0.0005, 0.16, f & (y < yt + 0.01)) for a in (0.0165,)]
    if paint: paint(s)
    for yy in np.arange(yt, hb + 0.03, -0.088):
        zz = surf_z(m, 0.004, yy)
        if zz > 0.02: s.button((0.004, yy, zz), 0.0056, col)          # above the opening of the collar there is only the back
    if pocket: k = Y(sex, 1.0); cx, cy = 0.098 * k, j['sh'][1] - 0.125 * k; s.patch(sdf(x, y, [(cx - 0.052, cy + 0.06), (cx - 0.052, cy - 0.058), (cx, cy - 0.074), (cx + 0.052, cy - 0.058), (cx + 0.052, cy + 0.06)]), f, 0.0009, (0.002,))
    s.finish(arms='hands', **(dict(tuck=1) if tuck else dict(cover=hemline(m, sex))), **meta); return s
def checks(per=0.066, a=0.42, b=0.62, thin=1.75):
    """a woven check: dark bands both ways, thin light threads between them"""
    def f(s):
        u, v = s.gr[..., 0] / per, along(s) / per; e = s.D / per; band = lambda t, c, w: sm(w / 2 + e, w / 2 - e, np.abs((t - c + 0.5) % 1 - 0.5)); w = 0.5 + 0.5 * np.sign(np.sin((u + v) * per / 0.0032 * np.pi)); q = 1.0
        for t in (u, v): q = q * (1 - (1 - a) * band(t, 0.25, 0.42)) * (1 - (1 - b) * band(t, 0.66, 0.08)) * (1 + (thin - 1) * band(t, 0.80, 0.035))
        s.col *= q[..., None]
    return f
@wear
def flannel_m(): shirt('flannel_m', 1, 'twill', paint=checks())
@wear
def blouse_f(): shirt('blouse_f', 0, 'plain', FE, (1,), tuck=True, pocket=False, col='#d9d4c6')
def uniform(s):
    j = joints(s.sex); k = Y(s.sex, 1.0); x, y, z = np.moveaxis(s.p, -1, 0); f = z > 0.03
    for sg in (-1, 1):
        cx, cy = sg * 0.098 * k, j['sh'][1] - 0.125 * k; s.patch(sdf(x, y, [(cx - 0.055, cy + 0.052), (cx - 0.055, cy - 0.060), (cx - 0.045, cy - 0.070), (cx + 0.045, cy - 0.070), (cx + 0.055, cy - 0.060), (cx + 0.055, cy + 0.052)]), f, 0.0014, (0.003,)); s.patch(sdf(x, y, [(cx - 0.058, cy + 0.058), (cx - 0.058, cy + 0.026), (cx, cy + 0.008), (cx + 0.058, cy + 0.026), (cx + 0.058, cy + 0.058)]), f, 0.0022, (0.003,)); s.button((cx, cy + 0.018, surf_z(s.L[0]['m'], cx, cy + 0.018)), 0.0056, '#b8b9b4')
        d = np.hypot(np.hypot((y - (j['sh'][1] - 0.075 * k)) / 1.15, z - j['sh'][2]), 0); arm = (x * sg > j['sh'][0] + 0.015); p_ = s.patch(np.where(arm, d - 0.040, 9.0), arm, 0.0014, (0.004,)); s.own_col((p_ > 0.5) & (d < 0.040), '#23304a'); s.own_col((np.abs(d - 0.034) < 0.0022) & arm, '#c2a24a'); star(s, d, y - (j['sh'][1] - 0.075 * k), z - j['sh'][2], arm, 0.019, '#c9ccd0')
    cx, cy = 0.098 * k, j['sh'][1] - 0.052 * k; r, a = np.hypot(x - cx, (y - cy) * 0.86), np.arctan2(x - cx, y - cy); b = (r < 0.024 * (1 + 0.16 * np.cos(a * 6))) & f; s.own_col(b, '#c8c3b0', 0.28); s.add += np.where(b, 0.0024 * np.sqrt(np.clip(1 - (r / 0.030) ** 2, 0, 1)) - 0.0006 * (np.abs(r - 0.015) < 0.0012), 0).astype('f4'); s.col *= (1 - 0.4 * np.exp(-((r - 0.026) / 0.002) ** 2) * f * ~b)[..., None]; q = (np.abs(x + cx) < 0.030) & (np.abs(y - cy - 0.004) < 0.0065) & f; s.own_col(q, '#c9ccd0', 0.3); s.add += np.where(q, 0.0012, 0).astype('f4')
def star(s, d, y, z, m, r, col): a = np.arctan2(z, y); k = (d < r * (0.62 + 0.38 * np.cos(a * 5) ** 2 * np.where(np.cos(a * 5) > 0, 1, 0.1))) & m; s.own_col(k, col, 0.4)
@wear
def police_m(): shirt('police_m', 1, 'twill', tuck=True, paint=uniform, pocket=False, col='#1c2230')
@wear
def police_f(): shirt('police_f', 0, 'twill', tuck=True, paint=uniform, pocket=False, col='#1c2230')
@wear
def oldman_m():
    m = push(take(1, C02, None, (1,)), 0.005); gather(m, low(1), 0.06, 0.003, 0.006); gather(m, cuffs(1), 0.06, 0.004, 0.005); c = push(take(1, C03, (0, 1)), 0.004); c.P[:, 1] += 0.004; x, y, z = m.P.T; m = cut(m, np.where(z > 0, np.maximum(np.abs(x) / 0.062, (1.415 - y) / 0.10 + np.abs(x) / 0.062) - 0.98 + 0.0 * y, 1.0) if False else np.where((z > 0.02) & (y > 1.36), np.abs(x) - 0.62 * (y - 1.405), 1.0)); f = take(1, C03, (3, 4)); f = f.sub((np.abs(f.P[f.F][..., 0]).max(1) < 0.115) & (f.P[f.F][..., 1].min(1) > 1.34)); dressed(m, 1); apart(f, m, 0.0045, -1); apart(c, m, 0.002, 1, where=lambda S: (S[:, 1] > 1.44) * 1.0); s = Wear('oldman_m', 1, TOP).add(m, None, 'rib').add(c, C03, 'plain', col='#c6c2b4', nolining=1).add(f, C03, 'plain', col='#c6c2b4', nolining=1, dens=0.7).lay().relief(extra=[(0.9, body_folds(1), 0), (1.2, sleeve_folds(1), 0)]).edges().cloth().shade(0.24, 0.10).seams(); ends(s); s.dn = s.dist(s.lone & (s.em[:, 1] > 1.36) & (np.abs(s.em[:, 0]) < 0.14), 0); s.dl = np.where(s.on(0), s.dl, 9); s.dc = np.where(s.on(0), s.dc, 9); bands(s, 0.024, 0.060, 0.060); a = s.around('trunk'); k = s.on(0) & (np.abs(s.p[..., 0]) < 0.21) & (s.dl > 0.062) & (s.dn > 0.026); u = a * 0.17 / 0.052; t = np.abs((u % 1) - 0.5) * 2; cab = np.sin(s.p[..., 1] * 2 * np.pi / 0.030 + np.sign((u % 1) - 0.5) * 1.1); s.add += np.where(k, 0.0011 * sm(0.55, 0.40, t) * (0.6 + 0.4 * cab) - 0.0006 * np.exp(-((t - 0.62) / 0.08) ** 2), 0).astype('f4'); s.col *= np.where(k, 1 - 0.16 * np.exp(-((t - 0.62) / 0.09) ** 2) + 0.05 * sm(0.5, 0.3, t), 1)[..., None]
    [s.button((0.004, yy, surf_z(f, 0.004, yy)), 0.0052, '#8e8a7c', s.on(2)) for yy in (1.50, 1.43)]; s.finish(cover=hemline(m, 1), arms='hands')
@wear
def hivis_m():
    m = push(take(1, C02, None, (1,)), 0.004); gather(m, cuffs(1), 0.05, 0.004, 0.005); v = push(take(1, C06, (0, 1)), 0.013); x, y, z = v.P.T; v = cut(v, np.where((z > 0.02) & (y > 1.30), np.abs(x) - 0.40 * (y - 1.335), 1.0)); dressed(m, 1); dressed(v, 1, 0.012, 0.012); apart(m, v, 0.0055, -1, where=lambda S: (np.abs(S[:, 0]) < 0.19) * 1.0); s = Wear('hivis_m', 1, TOP).add(m, None, 'jersey', dens=0.85).add(v, C06, 'plain', col='#c4d22c').lay().relief(1.0, [(0.8, sleeve_folds(1), 0)]).edges().cloth().shade(0.22, 0.08).seams(); ends(s); s.dc = np.where(s.on(0), s.dc, 9); s.dn = np.where(s.on(0), s.dn, 9); s.dl = np.where(s.on(1), s.dl, 9); bands(s, 0.020, 0.0, 0.050); e = s.dist(s.lone, 1); x, y, z = np.moveaxis(s.p, -1, 0); k = s.on(1); s.own_col(k & (e < 0.011), '#2a2c30', 0.8); s.line(np.where(k, e, 9), 0.011, 0.0008, 0.0006, 0.3)
    for b in ((np.abs(y - 1.075) < 0.025), (np.abs(y - 1.195) < 0.025), (np.abs(np.abs(x) - 0.105) < 0.025) & (y > 1.195)): q = k & b & (e > 0.011); s.own_col(q, '#a9adaf', 0.34); s.add += np.where(q, 0.0008, 0).astype('f4')
    s.line(np.where(k & (z > 0), np.abs(x), 9), 0.0, 0.0022, 0.0012, 0.45); s.finish(cover=hemline(v, 1), arms='hands')
# ---- jackets
def jacket(name, sex, fab='twill', under='#3a3a3d', drop=False, grime=0.9, paint=None, ridge=0.10, rough=None, tris=(5200, 2300, 760, 200)):
    m = dressed(take(sex, C05, None, (0, 1)), sex, 0.008, 0.012); u = apart(take(sex, C05, None, (2,)), m, 0.0045, -1); s = Wear(name, sex, TOP).add(m, C05, fab).add(u, C05, 'jersey', col=under, dens=0.75, nolining=1).lay().relief(1.25, [(0.5, body_folds(sex), 0)]).edges().cloth(); r = s.ratio(0, soft=0.1, sat=0.35); s.col *= np.where(s.on(0)[..., None], r ** grime, 1.0); s.shade(0.24, ridge).seams(0.10, top=0.005); ends(s)
    if rough is not None: s.ro[s.on(0)] = rough
    if paint: paint(s)
    s.finish(tris, cover=hemline(m, sex), arms='hands'); return s
@wear
def bomber_m(): jacket('bomber_m', 1)
def tally(s):
    """the Tallymen's sign: five strokes of a tally stencilled on the back, a mustard band round the left arm"""
    j = joints(s.sex); x, y, z = np.moveaxis(s.p, -1, 0); cy = j['sh'][1] - 0.165; g = 0.72 - 0.34 * sm(0.50, 0.70, noise(s.p, 210, 61, 3)); back = s.on(0) & (z < j['neck'][2] - 0.02) & (np.abs(x) < 0.16); d = np.full(x.shape, 9.0, 'f4')
    for i in range(4): cx = -0.066 + 0.044 * i + 0.004 * np.sin(i * 7.0); d = np.minimum(d, sdf(x, y, [(cx - 0.0085, cy - 0.088 + 0.006 * np.sin(i * 3)), (cx + 0.0080, cy - 0.090), (cx + 0.0100, cy + 0.086), (cx - 0.0070, cy + 0.090 - 0.008 * np.sin(i * 5))]))
    d = np.minimum(d, sdf(x, y, [(-0.112, cy - 0.052), (-0.106, cy - 0.070), (0.112, cy + 0.052), (0.106, cy + 0.070)])); s.own_col(np.where(back & (d < 0.0008 + 0.0016 * (noise(s.p, 330, 62, 2) - 0.5)), g, 0) > 0.52, '#c39a2a', 0.78); u = nz(j['el'] - j['sh']); t = (s.p - j['sh']) @ u; k = s.on(0) & (x > j['sh'][0] - 0.01); r = np.linalg.norm(s.p - j['sh'] - t[..., None] * u, axis=-1); k &= r < 0.11; b = k & (np.abs(t - 0.155) < 0.030); s.own_col(b, '#c39a2a', 0.86); s.add += np.where(b, 0.0010, 0).astype('f4'); s.line(np.where(k, np.abs(np.abs(t - 0.155) - 0.030), 9), 0.0, 0.0010, 0.0004, 0.35); s.line(np.where(k, np.abs(np.abs(t - 0.155) - 0.026), 9), 0.0, 0.0005, 0.0003, 0.16, dash=0.0055)
@wear
def tally_m(): jacket('tally_m', 1, paint=tally)
@wear
def hoodt_m(): sweat('hoodt_m', 1, paint=tally)
@wear
def bomber_f(): jacket('bomber_f', 0, under='#b9b2a4')
@wear
def shirt_m(): shirt('shirt_m', 1, 'twill')
def zipper(s, col='#8f8d86'):
    x, y, z = np.moveaxis(s.p, -1, 0); j = joints(s.sex); e = s.dist(s.lone & (np.abs(s.em[:, 0]) < 0.135) & (s.em[:, 2] > 0.04) & (s.em[:, 1] < j['sh'][1] - 0.02), 0); k = s.on(0) & (z > 0.04); s.own_col(k & (e < 0.0055), col, 0.35); s.add += np.where(k & (e < 0.0055), 0.0010 * np.sign(np.sin(y * 2 * np.pi / 0.006)), 0).astype('f4')
def leathery(s):
    k = s.on(0); p = s.p; w = noise(p, 24, 40, 4); c = noise(p, 150, 41, 3); s.col *= np.where(k, 1 + 0.30 * (w - 0.5) + 0.22 * (c - 0.5), 1)[..., None]; worn = np.clip(np.exp(-(s.dseam / 0.004) ** 2) + 0.8 * np.clip(s.hill, 0, 1.3) - 0.35, 0, 1) * sm(0.42, 0.62, w); s.col *= np.where(k, 1 + 0.55 * worn, 1)[..., None]; s.ro = np.where(k, np.clip(0.42 + 0.22 * (w - 0.5) + 0.10 * worn, 0.28, 0.7), s.ro); s.add += np.where(k, -0.00035 * sm(0.52, 0.60, noise(p, 90, 43, 2)) * sm(0.2, -0.8, s.hill), 0).astype('f4'); zipper(s)
@wear
def wren_f(): jacket('wren_f', 0, 'leather', '#a9a498', grime=0.25, paint=leathery, ridge=0.16)
JK, SH = (2, 4, 5, 7, 8, 9, 10), (3, 6, 17, 18, 19, 20)
def longer(m, sex, y0, y1, flare=0.10, swing=0.62):
    """draws the skirts of a jacket down to y1; the lower part goes along with the legs"""
    x, y, z = m.P.T; b = y.min(); t = np.clip((y0 - y) / (y0 - b), 0, 1); cz = 0.01; k = 1 + flare * t ** 0.8; m.P = np.column_stack([x * k, np.where(y < y0, y0 - t * (y0 - y1), y), cz + (z - cz) * k]); W = m.W.copy(); g = sm(0.05, 0.9, t)[:, None] * swing; side = sm(-0.10, 0.10, x)[:, None]; L = np.zeros_like(W); L[:, 0] = 1; Q = np.zeros_like(W); Q[:, 25:26] = side; Q[:, 29:30] = 1 - side; m.W = np.where(t[:, None] > 0, W * (1 - sm(0.0, 0.35, t))[:, None] + sm(0.0, 0.35, t)[:, None] * (L * (1 - g) + Q * g), W); return m
def suited(s, i, tie='#2b3046', white='#cfcdc6'):
    """shirt, collar and tie from the photograph; the tie gets a colour of its own"""
    im = picture(EL, 'diffuse'); h = im.shape[0]; c = bil(im, s.uv[..., 0] * h, s.uv[..., 1] * h); l = lum(c); k = s.on(i); blue = (c[..., 2] > c[..., 0] * 1.22) & (l < 0.32); d = sm(0.45, 0.75, gaussian_filter((blue & k).astype('f4'), 1.6)); st = (l > 0.30); t = hexl(tie); w = np.clip(l / 0.62, 0.25, 1.15)[..., None] * hexl(white); q = np.where((d > 0.5)[..., None], np.where(st[..., None], np.clip(t * 3.2 + 0.05, 0, 0.6), t) * np.clip(l / np.where(st, 0.5, 0.07), 0.5, 1.5)[..., None], w); s.col = np.where(k[..., None], q, s.col); s.tint = np.where(k, 0.0, s.tint); s.ro = np.where(k & (d > 0.5), 0.55, s.ro)
def blouse_in(sex, m, low_=0.12):
    """a plain top under an open jacket: only its front"""
    j = joints(sex); u = dressed(take(sex, C06, (0, 1)), sex, 0.0035, 0); x, y, z = u.P.T; ny = j['neck'][1]; u = cut(u, np.minimum(np.where(z > -0.01, np.hypot(x / 0.082, (y - ny - 0.005) / 0.088) - 1, 1.0), (0.135 - np.abs(x)) / 0.1)); u = cut(u, np.minimum(u.P[:, 1] - (j['pel'][1] + low_), (u.P[:, 2] + 0.01) * 3)); return apart(u, m, 0.0045, -1, reach=0.09)
def seal(m, top, reach=0.11, lap=0.006):
    """draws the two edges of the vent at the back of a jacket together, one over the other"""
    e = np.sort(np.vstack([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1); u, one, cnt = np.unique(e, axis=0, return_index=True, return_counts=True); one = one[cnt == 1]; b = u[cnt == 1]; c = m.P[m.F[one % len(m.F)]].mean(1); P = m.P; q = P[b].mean(1); d = P[b[:, 1]] - P[b[:, 0]]
    k = (q[:, 2] < -0.02) & (np.abs(q[:, 0]) < 0.10) & (q[:, 1] < top) & (np.abs(d[:, 1]) > 1.2 * np.abs(d[:, 0])); bk, q, side = b[k], q[k], np.sign(c[k][:, 0] - q[k][:, 0])          # upright border edges; side: where the cloth lies
    ys = np.arange(P[:, 1][P[:, 2] < -0.02].min(), top + 0.006, 0.006); E = []
    for sg in (1, -1):
        r = q[side == sg]; v = np.array([(r[:, 0] * w).sum() / w.sum() if len(r) and (w := np.exp(-((r[:, 1] - y) / 0.010) ** 2)).sum() > 0.05 else np.nan for y in ys]); E.append(v)
    ok = np.isfinite(E[0]) & np.isfinite(E[1])
    if ok.sum() < 2: return m
    a, b_ = (np.interp(ys, ys[ok], v[ok]) for v in E); y1 = ys[ok].max(); xm = (a + b_) / 2; Q = P.copy()
    fi = sp.coo_matrix((np.ones(len(m.F) * 3), (m.F.ravel(), np.repeat(np.arange(len(m.F)), 3))), (len(P), len(m.F))).tocsr(); cx = np.asarray(fi @ P[m.F].mean(1)[:, 0]) / np.maximum(np.asarray(fi.sum(1)).ravel(), 1)          # the side of the vent a corner belongs to
    for sg, v in ((1, a), (-1, b_)):
        x0, xe = np.interp(P[:, 1], ys, xm), np.interp(P[:, 1], ys, v); i = (P[:, 2] < 0.0) & (P[:, 1] < y1 + 0.05) & ((cx - x0) * sg > 0); t = sm(y1 + 0.05, y1 - 0.01, P[i, 1]); far = (P[i, 0] - xe[i]) * sg; f = np.clip(1 - np.maximum(far, 0) / reach, 0, 1) ** 2 * t; lp = lap * sm(y1, y1 - 0.06, P[:, 1]); Q[i, 0] += (x0[i] - sg * lp[i] - xe[i]) * f; Q[i, 2] -= sg * 0.0016 * f * lp[i] / lap; v_ = np.unique(bk[side == sg]); v_ = v_[P[v_, 1] < y1 + 0.004]; Q[v_, 0] = (x0 - sg * lp)[v_]          # the edge itself lies exactly on the line
    print('  vent %.1f mm wide, %d heights' % (float(np.median((a - b_)[ok])) * 1000, ok.sum())); m.P = Q; m.v = m.bt = None; return m
def suit(name, sex, fab='wool', shirt_=True, long=None, tie='#2b3046', paint=None, soft=0.1, under=None, push_=0.0, tris=(5200, 2300, 800, 200), detail=1.0, flare=0.10, extra=0.45):
    m = take(sex, EL, JK); j = joints(sex)
    if push_: push(m, push_)
    if long: longer(m, sex, j['pel'][1] + 0.03, long, flare)
    seal(m, j['pel'][1] + 0.05); dressed(m, sex, 0.008, 0.010); s = Wear(name, sex, TOP).add(m, EL, fab)
    if shirt_: s.add(take(sex, EL, SH), EL, 'plain', nolining=1)
    if under: s.add(blouse_in(sex, m), None, 'jersey', col=under, nolining=1, dens=0.7)
    s.lay().relief(1.0, [(extra, SOFT(sex, C05, (6, 12), 1.8), 0), (extra * 0.6, body_folds(sex), 0)]).edges().cloth(); r = s.heal(s.ratio(0, soft=soft, sat=0.4, lo=0.12, hi=2.2), m); s.col *= np.where(s.on(0)[..., None], r, 1.0); s.shade(0.20, 0.07).seams(0.12); ends(s)
    if shirt_: suited(s, 1, tie)
    if paint: paint(s, m)
    s.finish(tris, detail=detail, cover=hemline(m, sex) if not long else round(j['pel'][1] - 0.03, 4), arms='hands'); return s
def buttons2(s, m):
    j = joints(s.sex)
    h = holes(m); f = sorted([p for p in h if p[2] > 0.05 and abs(p[0]) < 0.07], key=lambda p: -p[1])[:2]
    for i in range(2): y = j['pel'][1] + 0.165 - 0.105 * i; s.button(f[i] if len(f) == 2 else (0.008, y, surf_z(m, 0.008, y)), 0.0095, '#1a1817')
    for p in h:
        if abs(p[0]) > 0.2: s.button(p, 0.0062, '#1a1817')
@wear
def suit_m(): suit('suit_m', 1, paint=buttons2)
@wear
def blazer_f(): suit('blazer_f', 0, shirt_=False, under='#cfc9ba', paint=buttons2)
def lapel(s, m):
    buttons2(s, m); x, y, z = np.moveaxis(s.p, -1, 0); q = sdf(x, y, [(0.085, 1.352), (0.135, 1.360), (0.128, 1.385), (0.112, 1.372), (0.100, 1.392), (0.090, 1.370)]); k = (q < 0) & (z > 0) & s.on(0); s.own_col(k, '#8c1f26', 0.5); s.add += np.where(k, 0.002, 0).astype('f4'); u = s.gr[..., 0]; s.col *= np.where(s.on(0) & ((u % 0.019) < 0.0012), 1.55, 1)[..., None]
@wear
def pell_m(): suit('pell_m', 1, long=0.80, tie='#5e1319', paint=lapel, flare=0.05)
def lie(m, sex, y0, y1, keep=0.0045, k=0.88):
    """straps that stand off the shoulder lie down on it"""
    t, P, N = skinwall(sex); j = t.query(m.P)[1]; h = ((m.P - P[j]) * N[j]).sum(1); m.P = m.P - N[j] * (np.clip(h - keep, 0, 0.03) * k * sm(y0, y1, m.P[:, 1]))[:, None]; m.v = m.bt = None; return m
def ring_scarf(sex, m, n=56, k=22):
    """a knitted scarf wound twice round the neck, one end hanging down"""
    S = Surf(m); j = joints(sex); c = j['neck'] + [0, 0.000, 0.006]; th = np.linspace(0, 2 * np.pi, n, endpoint=False); ph = np.linspace(0, 2 * np.pi, k, endpoint=False); R = []
    for a in ph:
        o = 0.5 + 0.5 * np.cos(a); fold = 0.0052 * np.sin(5 * a + 2.2 * np.sin(2 * th + 0.5) + 2 * th) + 0.0026 * np.sin(9 * a - 3 * th); r = 0.058 + (0.0175 + 0.0045 * np.sin(2 * th + 0.8) + 0.0025 * np.sin(5 * th)) * 2 * o + fold * (0.25 + 0.75 * o) + 0.010 * sm(0, -1, np.sin(a)) * o
        yy = (0.040 + 0.007 * np.sin(3 * th + 1)) * np.sin(a) - 0.024 * np.cos(th) + 0.0035 * np.sin(3 * a + 2 * th) - 0.010; R.append(np.column_stack([c[0] + np.sin(th) * r, c[1] + yy, c[2] + np.cos(th) * r * 1.06]))
    R = np.array(R); W = np.zeros((n * k, 33)); W[:, 3] = 0.65; W[:, 4] = 0.35; g = grid(np.concatenate([R, R[:1]]), np.concatenate([W, W[:n]]), wrap=True, D=1.0, tag=60); c0 = R.mean(0); N = g.N(); o = g.P - np.tile(c0, (k + 1, 1))
    if (N * o).sum() < 0: g.F = g.F[:, ::-1].copy(); g.T = g.T[:, ::-1].copy()
    t = np.linspace(0, 1, 15); rows_ = []
    for x0 in np.linspace(-0.5, 0.5, 9):
        row = []
        for q in t: y = c[1] - 0.030 - 0.40 * q; x = -0.040 + x0 * (0.052 + 0.050 * float(sm(0.0, 0.45, q))) + 0.010 * np.sin(q * 4.2); row.append([x, y, surf_z(m, x, y) + 0.0025 + 0.0105 * np.sqrt(max(1 - (2 * x0) ** 4, 0)) * (1 - 0.35 * q) + 0.0032 * np.sin(x0 * 13 + q * 3.0) * (1 - (2 * abs(x0)) ** 4)])
        rows_.append(row)
    E = np.array(rows_); We = np.array([S.near(p)[2] for p in E.reshape(-1, 3)]); e = outward(grid(E, We, D=1.0, tag=61), S); return g, e
@wear
def coat_f():
    def fringe(s, m): y = s.p[..., 1]; q = s.on(1, 2); u = s.gr[..., 0] / 0.030; s.col *= np.where(q, np.where((u % 1) < 0.30, 0.62, 1.0), 1.0)[..., None]; buttons2(s, m)
    sex = 0; j = joints(0); m = push(take(0, EL, JK), 0.006); longer(m, 0, j['pel'][1] + 0.03, 0.62, 0.16); seal(m, j['pel'][1] + 0.05); dressed(m, 0, 0.010, 0.014); u = blouse_in(0, m); g, e = ring_scarf(0, m); s = Wear('coat_f', 0, TOP).add(m, EL, 'wool').add(g, None, 'rib', slot=EXT, nolining=1, dens=0.9).add(e, None, 'rib', slot=EXT, nolining=1, dens=0.9).add(u, None, 'jersey', col='#c9c3b4', nolining=1, dens=0.6).lay().relief(1.0, [(0.45, SOFT(0, C05, (6, 12), 1.8), 0), (0.3, body_folds(0), 0)]).edges().cloth(); r = s.heal(s.ratio(0, soft=0.1, sat=0.4, lo=0.12, hi=2.2), m); s.col *= np.where(s.on(0)[..., None], r, 1.0); s.shade(0.20, 0.07).seams(0.12); fringe(s, m); s.finish((5600, 2600, 900, 230), cover=round(float(j['pel'][1]) - 0.03, 4), arms='hands')
def strap(S, y0, h, off, n=44, tag=70, tilt=0.0):
    """a belt round the trunk"""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); rows_, w_ = [], []; prof = ((-0.5, 0.0), (-0.5, 1.0), (0.0, 1.25), (0.5, 1.0), (0.5, 0.0))
    H_ = [S.polar(a, y0 + tilt * np.cos(a)) for a in th]; P = np.array([x[0] for x in H_]); N = np.array([x[1] for x in H_]); N[:, 1] = 0; N = nz(N); W = np.array([x[2] for x in H_]); r = gaussian_filter(np.linalg.norm(P[:, [0, 2]] - [0, 0.015], axis=1), 1.2, mode='wrap'); P[:, 0] = np.sin(th) * r; P[:, 2] = 0.015 + np.cos(th) * r; W = gaussian_filter(W, (2, 0), mode='wrap')
    for v, o in prof: rows_.append(P + np.outer(np.ones(n), [0, v * h, 0]) + N * (off * o - 0.001)); w_.append(W)
    return outward(grid(np.array(rows_), np.array(w_).reshape(-1, W.shape[1]), wrap=True, D=1.0, tag=tag), S, c=(np.array([0, 0, 0.015]), np.array([0, 1.0, 0]))), (th, P, N, W)
def box(p, n, w, h, d, W, tag=71, up=(0, 1.0, 0), round_=0.86, k=16):
    """a small case on a belt, corners rounded"""
    n = nz(np.asarray(n, float)); up = np.asarray(up, float); t = nz(np.cross(up, n)); up = np.cross(n, t); a = np.linspace(0, 2 * np.pi, k, endpoint=False) + np.pi / k; c, s_ = np.cos(a), np.sin(a); e = 0.35; X = np.sign(c) * np.abs(c) ** e; Y_ = np.sign(s_) * np.abs(s_) ** e; ring_ = lambda q, z: p + np.outer(X * q * w / 2, t) + np.outer(Y_ * q * h / 2, up) + n * z; R = np.array([ring_(1, 0), ring_(1, d * 0.72), ring_(round_, d), ring_(0.4, d * 1.02), ring_(0.01, d * 1.02)]); g = grid(R, np.tile(W, (5 * k, 1)), wrap=True, D=1.0, tag=tag); N = g.N(); 
    if (N * n).sum() < 0: g.F = g.F[:, ::-1].copy(); g.T = g.T[:, ::-1].copy()
    return g
def trench(s, m):
    j = joints(0); x, y, z = np.moveaxis(s.p, -1, 0); f = (z > 0) & s.on(0)
    for sg in (-1, 1):
        for i in range(3): yy = j['pel'][1] + 0.215 - 0.10 * i; xx = 0.008 + sg * 0.050; s.button((xx, yy, surf_z(m, xx, yy)), 0.0105, '#3a2a1c')
        s.patch(sdf(np.abs(x), y, [(0.065, j['pel'][1] - 0.02), (0.150, j['pel'][1] - 0.035), (0.150, j['pel'][1] - 0.075), (0.065, j['pel'][1] - 0.060)]), f, 0.0016, (0.003,))
    s.line(np.where(s.on(0), np.abs(x), 9) + np.where(z < 0, 0, 9), 0.0, 0.0012, 0.0010, 0.25); s.line(np.where(s.on(0) & (z < 0), np.abs(y - (j['sh'][1] - 0.115 + 0.03 * np.cos(x * 14))), 9), 0.0, 0.0011, 0.0016, 0.28)
@wear
def haran_f():
    sex = 0; j = joints(0); m = push(take(0, EL, JK), 0.004); longer(m, 0, j['pel'][1] + 0.03, 0.66, 0.15); seal(m, j['pel'][1] + 0.05); dressed(m, 0, 0.009, 0.013); S = Surf(m); b, (th, P, N, W) = strap(S, j['pel'][1] + 0.075, 0.042, 0.004); a = 3; bk = box(P[a] + N[a] * 0.004, N[a], 0.052, 0.050, 0.006, W[a], tag=72); s = Wear('haran_f', 0, TOP).add(m, EL, 'twill').add(b, None, 'twill', nolining=1).add(bk, None, 'leather', col='#33261a', nolining=1).add(take(0, EL, SH), EL, 'plain', nolining=1).lay().relief(1.0, [(0.6, SOFT(0, C05, (6, 12), 1.8), 0), (0.35, body_folds(0), 0)]).edges().cloth(); r = s.heal(s.ratio(0, soft=0.25, sat=0.3, lo=0.12, hi=2.0), m); s.col *= np.where(s.on(0)[..., None], r, 1.0); s.shade(0.24, 0.10).seams(0.14, top=0.005); trench(s, m); suited(s, 3, '#1f2a3c', '#b9c0c9'); e = s.dist(s.lone, 1); s.line(np.where(s.on(1), e, 9), 0.006, 0.0006, 0.0005, 0.2); s.finish((5600, 2600, 880, 230), cover=round(float(j['pel'][1]) - 0.03, 4), arms='hands')
# ---- bottoms
def jeans(name, sex, src, isl, extra=(), worn=1.0, soft=0.22, sat=0.55, k=1.0, photo_=None):
    m = take(sex, src, isl); s = Wear(name, sex, BOT).add(m, src, 'denim').lay().relief(k, extra).edges().cloth(); s.col = s.col * s.ratio(0, soft=soft, sat=sat) if photo_ is None else s.carry(photo_).col; s.shade(0.22, 0.10 * worn); ends(s); f = noise(s.p, 300, 5, 2); s.col *= (1 + 0.35 * worn * np.exp(-(s.df / 0.0022) ** 2) * f - 0.16 * np.exp(-((s.df - 0.016) / 0.008) ** 2) * f)[..., None]; s.line(s.df, 0.014, 0.0006, 0.0005, 0.20); s.finish((4200, 1712, 640, 150), hem=round(float(m.P[:, 1].min()) + 0.012, 4)); return s
@wear
def jeans_m(): jeans('jeans_m', 1, C02, (0, 1))
@wear
def jeans_f(): jeans('jeans_f', 0, F1, (4, 5), [(0.9, folds(0, C02, (0, 1)), 0)], photo_=tints(0, C02, (0, 1)))
def trouser_lines(s, fly=True, pockets=True, crease=0.0):
    """waistband, fly, pockets, ironed crease"""
    j = joints(s.sex); k = Y(s.sex, 1.0); x, y, z = np.moveaxis(s.p, -1, 0); c = s.on(0); s.line(np.where(c, s.dw, 9), 0.036, 0.0009, 0.0007, 0.24); s.line(np.where(c, s.dw, 9), 0.004, 0.0006, 0.0004, 0.12); t = s.lone & (s.em[:, 1] > j['pel'][1] - 0.02); yw = float(np.median(s.em[t][:, 1])) if t.any() else j['pel'][1] + 0.09
    if fly: s.line(np.where(c & (z > 0) & (y < yw - 0.034) & (y > yw - 0.17), np.abs(x - 0.002), 9), 0.0, 0.0010, 0.0012, 0.30); s.line(np.where(c & (z > 0) & (y < yw - 0.034), np.abs(sdf(x, y, [(-0.002, yw), (0.034, yw), (0.034, yw - 0.125), (0.020, yw - 0.155), (-0.002, yw - 0.170)])), 9), 0.0, 0.0006, 0.0004, 0.15, dash=0.0055)
    if pockets:
        q = np.abs((np.abs(x) - (0.105 * k)) * 0.90 + (y - (yw - 0.055)) * 0.43); s.line(np.where(c & (z > 0) & (y < yw - 0.036) & (y > yw - 0.185), q, 9), 0.0, 0.0013, 0.0016, 0.34); s.line(np.where(c & (z > 0) & (y < yw - 0.036) & (y > yw - 0.185), q, 9), 0.007, 0.0006, 0.0004, 0.12, dash=0.0055)
        for sg in (-1, 1): b = sdf(x, y, [(sg * 0.045 * k, yw - 0.100), (sg * 0.165 * k, yw - 0.094), (sg * 0.165 * k, yw - 0.083), (sg * 0.045 * k, yw - 0.089)]); s.patch(np.where(z < 0, b, 9), c & (z < 0), 0.0010, ()); s.button((sg * 0.105 * k, yw - 0.112, -0.30), 0.005, '#2a2622') if False else None
    if crease:
        for sg in (-1, 1): hx = np.interp(y, [j['an'][1], j['kn'][1], j['hip'][1]], [j['an'][0], j['kn'][0], j['hip'][0]]) * sg; d = np.where(c & (y < j['pel'][1] - 0.04), np.abs(x - hx), 9); s.add += (crease * np.exp(-(d / 0.010))).astype('f4'); s.col *= (1 + 0.10 * np.exp(-(d / 0.003) ** 2))[..., None]
    return yw
def trousers(name, sex, fab='twill', k=0.75, crease=0.0, cutoff=None, gather_=0.0, extra=None, paint=None, add=(), **meta):
    m = iron(take(sex, EL, (0, 1)), 8); j = joints(sex)
    if cutoff: m = cut(m, m.P[:, 1] - cutoff); y = m.P[:, 1]; push(m, 0.008 * sm(cutoff + 0.20, cutoff, y))
    if gather_: gather(m, ankles(sex), gather_, 0.012, 0.004)
    s = Wear(name, sex, BOT).add(m, None, fab)
    for q in add(m) if callable(add) else add: s.add(q[0], None, q[1], **q[2])
    s.lay().relief(1.0, [(k, leg_folds(sex), 0)]).edges().cloth().shade(0.24, 0.10).seams(0.14, top=0.0); ends(s); s.df = np.where(s.on(0), s.df, 9); s.dw = np.where(s.on(0), s.dist(s.lone & (s.em[:, 1] > j['pel'][1] - 0.02), 0), 9)
    if cutoff: s.df = s.dist(s.lone & (s.em[:, 1] < cutoff + 0.05), 0)
    yw = trouser_lines(s, crease=crease)
    if gather_: s.ribs(s.df, gather_, s.around('trunk') * 0 + leg_angle(s), 9)
    else: s.hem(s.df, (0.022,) if not cutoff else (0.018, 0.022))
    if paint: paint(s, m, yw)
    s.finish((4400, 1750, 640, 150) if not add else (5600, 2350, 860, 200), hem=round(float(m.P[:, 1].min()) + 0.012, 4), **meta); return s
def leg_angle(s): j = joints(s.sex); x = np.abs(s.p[..., 0]); y = s.p[..., 1]; hx = np.interp(y, [j['an'][1], j['kn'][1]], [j['an'][0], j['kn'][0]]); hz = np.interp(y, [j['an'][1], j['kn'][1]], [j['an'][2], j['kn'][2]]); return np.arctan2(x - hx, s.p[..., 2] - hz)
@wear
def chinos_m(): trousers('chinos_m', 1, crease=0.0006)
@wear
def trousers_f(): trousers('trousers_f', 0, 'wool', 0.6, crease=0.0012)
@wear
def joggers_m(): trousers('joggers_m', 1, 'jersey', 1.0, gather_=0.060)
@wear
def shorts_m(): trousers('shorts_m', 1, 'twill', 0.6, cutoff=0.565, legs='legs')
def thigh_pockets(s, m, yw):
    j = joints(s.sex); k = Y(s.sex, 1.0); y = s.p[..., 1]; t = np.interp(y, [j['kn'][1], j['hip'][1]], [0, 1]); hx = j['kn'][0] + (j['hip'][0] - j['kn'][0]) * t; hz = j['kn'][2] + (j['hip'][2] - j['kn'][2]) * t; a = np.arctan2(s.p[..., 2] - hz, (np.abs(s.p[..., 0]) - hx)) * 0.088; c = j['kn'][1] + 0.165 * k; out = np.abs(a) < 0.12; box_ = sdf(a, y, [(-0.080, c + 0.075), (0.080, c + 0.075), (0.080, c - 0.095), (-0.080, c - 0.095)]); s.patch(np.where(out, box_, 9), s.on(0) & out, 0.0040, (0.003, 0.008)); s.patch(np.where(out, sdf(a, y, [(-0.084, c + 0.095), (0.084, c + 0.095), (0.084, c + 0.040), (0.0, c + 0.028), (-0.084, c + 0.040)]), 9), s.on(0) & out, 0.0060, (0.003, 0.008)); q = s.on(0) & out & (np.abs(box_) < 0.012); s.col *= (1 - 0.22 * np.exp(-np.maximum(box_, 0) / 0.006) * (box_ > 0) * q)[..., None]; kn = np.exp(-((y - j['kn'][1]) / 0.07) ** 2) * (s.p[..., 2] > hz); s.col *= (1 + 0.10 * kn)[..., None]
@wear
def cargo_m(): trousers('cargo_m', 1, 'twill', 0.95, paint=thigh_pockets)
@wear
def cargo_f(): trousers('cargo_f', 0, 'twill', 0.95, paint=thigh_pockets)
def duty(sex):
    def add(m):
        j = joints(sex); S = Surf(m); b, (th, P, N, W) = strap(S, j['pel'][1] + 0.062, 0.050, 0.006); L = [(b, 'leather', dict(col='#15161a', nolining=1))]; at = lambda a: int(round(a / (2 * np.pi) * len(th))) % len(th)
        for a, w, h, d, dy in ((0.0, 0.058, 0.052, 0.006, 0.0), (0.62, 0.052, 0.085, 0.032, -0.012), (-0.95, 0.060, 0.070, 0.030, -0.006), (-0.55, 0.040, 0.080, 0.026, -0.010), (2.45, 0.070, 0.060, 0.034, -0.004), (-2.2, 0.052, 0.120, 0.036, 0.012)): i = at(a); L.append((box(P[i] + N[i] * 0.005 + [0, dy, 0], N[i], w, h, d, W[i]), 'leather', dict(col='#1a1b1f' if a else '#a8a498', nolining=1, dens=0.8)))
        i = at(np.pi / 2 * 1.02); p = P[i] + N[i] * 0.012 + np.array([0, -0.075, 0]); w = W[i].copy(); w = 0.55 * w + 0.45 * np.eye(33)[25 if p[0] > 0 else 29]; L.append((box(p, N[i], 0.062, 0.165, 0.040, w), 'leather', dict(col='#121316', nolining=1))); L.append((box(p + [0, 0.098, 0.006], N[i], 0.034, 0.060, 0.034, w), 'leather', dict(col='#0f1013', nolining=1, dens=0.8))); return L
    return add
@wear
def duty_m(): trousers('duty_m', 1, 'twill', 0.8, crease=0.0006, add=duty(1))
@wear
def duty_f(): trousers('duty_f', 0, 'twill', 0.8, crease=0.0006, add=duty(0))
@wear
def leggings_f():
    m = take(0, FS, (4, 5)); s = Wear('leggings_f', 0, BOT).add(m, None, 'jersey').lay().relief(extra=[(0.25, leg_folds(0), 0)]).edges().cloth().shade(0.14, 0.05).seams(0.12, top=0.003); ends(s); s.ro[:] = 0.62; j = joints(0); x, y, z = np.moveaxis(s.p, -1, 0); s.line(s.dw, 0.060, 0.0008, 0.0005, 0.16); s.hem(s.df, (0.018,)); a = leg_angle(s); q = np.abs(a - np.pi / 2 - 0.25 * np.sin((y - 0.3) * 6)); s.col *= np.where((q < 0.24) & (y < j['hip'][1]), 0.62, 1.0)[..., None]; [s.line(np.where(y < j['hip'][1], np.abs(q - 0.24) * 0.055, 9), 0.0, 0.0007, 0.0004, 0.12)]; s.finish((3200, 1200, 420, 130), hem=round(float(m.P[:, 1].min()) + 0.01, 4))
@wear
def skirt_f():
    m = take(0, FE, None, (0,)); s = Wear('skirt_f', 0, BOT).add(m, None, 'wool').lay().relief(extra=[(0.35, leg_folds(0), 0)]).edges().cloth().shade(0.2, 0.08).seams(0.14); ends(s); j = joints(0); x, y, z = np.moveaxis(s.p, -1, 0); lo = s.dist(s.lone & (s.em[:, 1] < 0.75)); up = s.dist(s.lone & (s.em[:, 1] > 0.9)); s.hem(lo, (0.030,)); s.line(up, 0.034, 0.0009, 0.0006, 0.2); [s.line(np.where((y > j['pel'][1] - 0.05), np.abs(np.abs(x) - 0.075 - (j['pel'][1] + 0.06 - y) * 0.12), 9), 0.0, 0.0008, 0.0006, 0.18)]; f = 0.0016 * sm(0.80, 0.62, y) * np.sin(np.arctan2(x, z) * 11 + 2 * noise(s.p, 6, 3, 2)); s.add += f.astype('f4'); s.col *= (1 + 40 * f)[..., None]; s.finish((2600, 900, 320, 110), hem=round(float(m.P[:, 1].min()), 4), legs='legs')
@wear
def shorts_f():
    m = take(0, F2, None, (0,)); j = joints(0); y = m.P[:, 1]; b = y.min(); y0 = j['hip'][1] - 0.03; t = np.clip((y0 - y) / (y0 - b), 0, 1); m.P[:, 1] = np.where(y < y0, y0 - t * (y0 - 0.700), y); push(m, 0.004 * t); s = Wear('shorts_f', 0, BOT).add(m, F2, 'denim').lay().relief(0.9).edges().cloth(); s.col *= s.ratio(0, soft=0.30, sat=0.5); s.shade(0.2, 0.1); ends(s); s.finish((2600, 960, 420, 100), hem=round(float(m.P[:, 1].min()), 4), legs='legsfull')
def flowers(s, col='#d9cfb4', heart='#c08a2c', per=0.034, r0=0.0085):
    """a print of small flowers strewn evenly over the cloth itself instead of over a grid: nothing is stretched or cut anywhere"""
    m = s.J; r = np.random.default_rng(8); A = m.P[m.F]; g = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); a = np.linalg.norm(g, axis=1); n = int(a.sum() / 2 / per ** 2 * 9); i = r.choice(len(a), n, p=a / a.sum()); u, v = r.random((2, n)); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; C = (A[i] * np.column_stack([1 - u - v, u, v])[:, :, None]).sum(1); N = g[i] / a[i][:, None]; near = cKDTree(C).query_ball_point(C, per * 0.80); dead = np.zeros(n, bool); keep_ = []
    for k in range(n):
        if not dead[k]: keep_.append(k); dead[near[k]] = True
    C, N = C[keep_], N[keep_]; z = r.random((len(C), 3)); cov = s.b.cov; p = s.p[cov]; nt = s.b.n[cov]; X = nz(np.cross([0, 1.0, 0], N) + 1e-6); Y = np.cross(N, X); d_, j = cKDTree(C).query(p, k=3, workers=4); F_ = [np.zeros(cov.shape, 'f4') for _ in range(3)]; e = 0.7 * s.D
    for k in range(3):
        t = j[:, k]; o = p - C[t]; x, y = (o * X[t]).sum(1), (o * Y[t]).sum(1); ok = (nt * N[t]).sum(1) > 0.3; d, an = np.hypot(x, y), np.arctan2(y, x) + z[t, 1] * 6; R = r0 * (0.6 + 0.6 * z[t, 2]); lx, ly = np.cos(z[t, 1] * 6 + 2.0), np.sin(z[t, 1] * 6 + 2.0)
        for F0, h in ((F_[0], np.hypot(x - R * 1.2 * lx, y - R * 1.2 * ly) - R * 0.45), (F_[1], d - R * (0.66 + 0.34 * np.cos(an * 5))), (F_[2], d - R * 0.26)): F0[cov] = np.maximum(F0[cov], sm(e, -e, h) * ok)
    s.col *= (1 - 0.45 * F_[0])[..., None]; s.soft_col(F_[1], col); s.soft_col(F_[2], heart)
@wear
def dress_f():
    j = joints(0); w = j['pel'][1] + 0.075; t = take(0, C06, (0, 1)); t = cut(t, t.P[:, 1] - (w - 0.012)); x, y, z = t.P.T; ny = j['neck'][1]; f1 = np.hypot(x / 0.098, (y - ny - 0.005) / (0.060 + 0.050 * sm(-0.02, 0.04, z))) - 1; t = cut(t, np.where(y > ny - 0.2, f1, 1.0)); y = t.P[:, 1]; push(t, -0.010 * sm(w + 0.14, w + 0.02, y)); k = take(0, FE, None, (0,)); x, y, z = k.P.T; b = y.min(); q = np.clip((w - y) / (w - b), 0, 1); a = np.arctan2(x, z - 0.01); g = 1 + 0.30 * q ** 1.1 + 0.055 * q ** 1.3 * np.sin(a * 8 + 1.3 * np.sin(a * 2)); k.P = np.column_stack([x * g, np.where(y > w, w + (y - w) * 0.15, y), 0.01 + (z - 0.01) * g]); push(k, 0.004 * (1 - q)); W = k.W; side = sm(-0.10, 0.10, k.P[:, 0])[:, None]; gg = (0.55 * sm(0.1, 0.9, q))[:, None]; L = np.zeros_like(W); L[:, 0] = 1 - gg[:, 0]; L[:, 25:26] = side * gg; L[:, 29:30] = (1 - side) * gg; k.W = L; lie(t, 0, j['sh'][1] - 0.11, j['sh'][1] - 0.02); s = Wear('dress_f', 0, TOP).add(t, C06, 'plain').add(k, None, 'plain').lay().relief(0.9).edges().cloth().shade(0.24, 0.08).seams(0.12); ends(s); s.hem(s.dn, (0.006,)); s.hem(s.dist(s.lone & (s.em[:, 1] < 0.7)), (0.02,)); s.hem(s.dist(s.lone & (np.abs(s.em[:, 0]) > 0.13) & (s.em[:, 1] > w + 0.1), 0), (0.006,)); y = s.p[..., 1]; aa = np.arctan2(s.p[..., 0], s.p[..., 2] - 0.01); fo = 0.0022 * sm(w, w - 0.12, y) * np.sin(aa * 16 + 2.4 * noise(s.p, 5, 3, 2) + 1.5 * np.sin(aa * 3)) * s.on(1); s.add += fo.astype('f4'); s.col *= (1 + 45 * fo)[..., None]; s.line(np.where(s.b.cov, np.abs(y - w), 9), 0.0, 0.0012, 0.0010, 0.3); flowers(s); s.finish((4600, 1900, 640, 180), cover=round(float(k.P[:, 1].min()), 4), arms='armsfull', dress=1)
# ---- whole outfits in one piece
def dungarees(name, sex):
    u = dressed(take(sex, WK, None, (0,)), sex, 0.0035, 0); o = apart(take(sex, WK, (2, 3, 4, 5, 6, 7)), u, 0.0050, 1); s = Wear(name, sex, BOT).add(u, WK, 'jersey', slot=TOP, dens=0.85).add(o, WK, 'denim').add(take(sex, WK, None, (3, 4, 5)), None, 'plain', col='#8d8b84', nolining=1, dens=0.5).lay().relief(1.0, [(0.45, leg_folds(sex), 1), (0.45, body_folds(sex), 0)]).edges().cloth(); s.col *= s.ratio(1, soft=0.60, sat=0.45, lo=0.3); s.shade(0.08, 0.05); s.seams(0.12); s.finish((5800, 2600, 900, 230), cave=0.30, kind='top', dress=1, arms='arms', hem=0.075); return s
@wear
def dung_m(): dungarees('dung_m', 1)
@wear
def dung_f(): dungarees('dung_f', 0)
@wear
def worker_m():
    """work shirt, belt and jeans in one: the suit with the deepest folds"""
    a = take(1, C01, (0, 1, 4, 5)); b = take(1, C01, (2, 3)); s = Wear('worker_m', 1, BOT).add(a, C01, 'twill', slot=TOP).add(b, C01, 'denim').lay().relief(1.0).edges().cloth(); s.col *= s.ratio(0, soft=0.05, sat=0.4) * s.ratio(1, soft=0.10, sat=0.5); s.shade(0.16, 0.08); s.finish((6400, 3000, 1000, 250), kind='top', dress=1, arms='hands', hem=0.085)
def hull_(P, th):
    """how far the cloth reaches in the directions th if it is stretched round these points"""
    return (P[:, 0:1] * np.sin(th)[None] + P[:, 2:3] * np.cos(th)[None]).max(0)
def apron(name, sex):
    """a work apron with bib, neck strap, tapes tied at the waist and a pocket: goes over any shirt or tee with trousers"""
    j = joints(sex); k = Y(sex, 1.0); walls = [dressed(take(sex, C03, None, (0,)), sex), dressed(take(sex, C06, (0, 1, 2, 3)), sex), take(sex, EL, (0, 1))]; walls += [take(sex, C02, (0, 1))] if sex else [take(sex, F1, (4, 5))]
    keep = [m.sub(np.abs(m.P[m.F].mean(1)[:, 0]) < j['sh'][0] - 0.012) for m in walls]; J = join_mesh([Mesh(m.P, m.F, m.T, m.U, m.W, m.tag * 0) for m in keep]); S = Surf(J); C, _, _ = spread(J, 0.006)[:3] if False else (spread(J, 0.006)[1], 0, 0)
    y0 = j['kn'][1] + 0.105 * k; yw = j['pel'][1] + 0.088 * k; y1 = j['sh'][1] - 0.075 * k; n = 37; th = np.linspace(-1, 1, n); full = np.linspace(-np.pi, np.pi, 145)
    low_ = np.r_[np.linspace(y0, yw, 24)]; bib = np.linspace(yw, y1, 15)[1:]; ys = np.r_[low_, bib]; H_ = np.array([hull_(C[np.abs(C[:, 1] - y) < 0.016], full) for y in ys]) + 0.0065
    for i in range(len(low_) - 2, -1, -1): H_[i] = np.maximum(H_[i], H_[i + 1] - 0.10 * (ys[i + 1] - ys[i]) * np.clip(np.cos(full), 0.0, 1))          # below the belly the cloth hangs, it does not follow the thighs
    H_ = gaussian_filter(H_, (1.6, 1.0), mode=('nearest', 'wrap')); dH = np.gradient(H_, full, axis=1)
    R = []
    for i, y in enumerate(ys):
        if y <= yw: ph = np.interp(y, [y0, yw - 0.05, yw], [1.50, 1.80, 1.72]); a = th * ph
        else:          # the bib: straight sides that run in towards the top
            w = np.interp(y, [yw, yw + 0.045, yw + 0.10, y1], [0.170 * k, 0.140 * k, 0.126 * k, 0.108 * k]); x_ = H_[i] * np.sin(full) + dH[i] * np.cos(full); f = np.abs(full) < 1.6; a = np.interp(th * w, x_[f], full[f])
        h, d = np.interp(a, full, H_[i]), np.interp(a, full, dH[i]); R.append(np.column_stack([h * np.sin(a) + d * np.cos(a), np.full(n, y), h * np.cos(a) - d * np.sin(a)]))
    R = np.array(R); i0 = len(low_) - 1          # folds: a few long soft ones that open downwards, the pull of the tapes at the waist
    q = np.clip((yw - ys) / (yw - y0), 0, 1)[:, None]; N = np.dstack([np.gradient(R[..., 2], axis=1), np.zeros(R.shape[:2]), -np.gradient(R[..., 0], axis=1)]); N = -N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); N *= np.sign((N * (R - [0, 0, 0.0])).sum(-1, keepdims=True).mean()); f_ = 0.0060 * q ** 0.8 * (np.sin(th * 8.2 + 0.8 + 0.7 * q) + 0.55 * np.sin(th * 14.1 - 1.1 * q + 2.0)) * (0.35 + 0.65 * np.abs(th) ** 0.7); R += N * np.maximum(f_, -0.004)[..., None]
    W = np.array([S.near(p)[2] for p in R.reshape(-1, 3)]).reshape(len(ys), n, -1); W = gaussian_filter(W, (1.5, 2.2, 0), mode='nearest'); W /= W.sum(-1, keepdims=True)
    ax = (np.array([0, 0, 0.015]), np.array([0, 1.0, 0])); m = outward(grid(R, W.reshape(-1, W.shape[-1]), D=1.0, tag=80), S, c=ax); I = R - N * 0.0022; b = grid(I, W.reshape(-1, W.shape[-1]), D=1.0, tag=81); o = outward(b, S, c=ax); b = Mesh(o.P, o.F[:, ::-1].copy(), o.T[:, ::-1].copy(), o.U, o.W, o.tag)
    Sa = Surf(join_mesh([J, Mesh(m.P, m.F, m.T, m.U, m.W, m.tag * 0)])); t, (tt, P, Nt, Wt) = strap(Sa, yw - 0.004, 0.021, 0.0035, n=52, tag=82)
    # neck strap: from the corners of the bib over the shoulders round the back of the neck
    c0 = R[-1, 0], R[-1, -1]; pts = np.array([c0[0], [-0.098 * k, j['sh'][1] + 0.030 * k, 0.085], [-0.078 * k, j['neck'][1] - 0.010, 0.010], [-0.050 * k, j['neck'][1] + 0.002, -0.055], [0, j['neck'][1] + 0.000, -0.085], [0.050 * k, j['neck'][1] + 0.002, -0.055], [0.078 * k, j['neck'][1] - 0.010, 0.010], [0.098 * k, j['sh'][1] + 0.030 * k, 0.085], c0[1]])
    from scipy.interpolate import splprep, splev
    g = np.array(splev(np.linspace(0, 1, 45), splprep(pts.T, s=0, k=3)[0])).T
    for _ in range(3): h = [S.near(p) for p in g]; g = np.array([x[0] + x[1] * 0.0040 for x in h]); g[[0, -1]] = c0[0] + [0.012, -0.010, 0.003], c0[1] + [-0.012, -0.010, 0.003]; g = gaussian_filter(g, (1.4, 0), mode='nearest')
    h = [S.near(p) for p in g]; Nn = nz(gaussian_filter(np.array([x[1] for x in h]), (1.5, 0), mode='nearest')); T_ = nz(np.gradient(g, axis=0)); X_ = nz(np.cross(Nn, T_)); Wn = gaussian_filter(np.array([x[2] for x in h]), (1.5, 0), mode='nearest'); ns = outward(grid(np.array([g + X_ * (v * 0.020) + Nn * u for v, u in ((-0.5, -0.002), (-0.5, 0.0012), (0.0, 0.0020), (0.5, 0.0012), (0.5, -0.002))]), np.tile(Wn, (5, 1)), D=1.0, tag=83), S)
    # the knot at the back: two loops and two ends
    ib = int(round(0.5 * len(tt))); p, nb, wb = P[ib] + Nt[ib] * 0.006, nz(Nt[ib]), Wt[ib]; sx = nz(np.cross([0, 1.0, 0], nb)); K = [box(p, nb, 0.026, 0.024, 0.012, wb, tag=84)]
    for sg, ang, l in ((-1, 0.55, 0.075), (1, 0.45, 0.070), (-1, -1.20, 0.190), (1, -1.32, 0.165)):
        d_ = sx * np.cos(ang) * sg + np.array([0, 1.0, 0]) * np.sin(ang); c_ = nz(np.cross(nb, d_)); v = np.linspace(0, 1, 9); mid = p + np.outer(v * l, d_) + np.outer(0.006 + (0.012 * np.sin(v * np.pi) if ang > 0 else 0.004 * np.sin(v * 5)), nb); wd = (0.011 + 0.010 * np.sin(v * np.pi)) if ang > 0 else 0.0105 + 0 * v; K.append(outward(grid(np.array([mid + np.outer(wd * u, c_) for u in (-1, 0, 1)]), np.tile(wb, (27, 1)), D=1.0, tag=85), S, c=ax))
    s = Wear(name, sex, EXT).add(m, None, 'twill', nolining=1).add(b, None, 'twill', nolining=1, dens=0.45).add(t, None, 'twill', nolining=1).add(ns, None, 'twill', nolining=1)
    for x in K: s.add(x, None, 'twill', nolining=1, dens=0.8)
    s.lay().relief(1.0, [(0.45, body_folds(sex), 0), (0.30, leg_folds(sex), 0)]).edges().cloth().shade(0.22, 0.10); f = s.on(0); s.hem(np.where(f, s.dist(s.lone & (s.epc == 0), 0), 9), (0.010, 0.0125), 0.12); x, y, z = np.moveaxis(s.p, -1, 0); yp = yw - 0.075 * k
    for sg in (-1, 1): s.patch(sdf(x, y, [(sg * 0.004, yp), (sg * 0.128 * k, yp), (sg * 0.128 * k, yp - 0.150 * k), (sg * 0.118 * k, yp - 0.165 * k), (sg * 0.004, yp - 0.165 * k)][::sg]), f & (z > 0), 0.0011, (0.0025, 0.0045)); s.line(np.where(f & (np.abs(x) < 0.126 * k), np.abs(y - yp + 0.014), 9), 0.0, 0.0006, 0.0004, 0.12)
    st = noise(s.p, 26, 77, 4) * sm(yw + 0.12, yw - 0.12, y); s.soft_col(np.where(f, 0.30 * sm(0.60, 0.78, st), 0), '#1b1815'); s.finish((2600, 1300, 460, 120), kind='over'); return s
@wear
def apron_m(): apron('apron_m', 1)
@wear
def apron_f(): apron('apron_f', 0)
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(ALL)): t = time.time(); print(n, flush=True); ALL[n](); print('  ', round(time.time() - t, 1), 's', flush=True)
