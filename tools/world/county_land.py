# ============================================================ open country of the wider county: fields with hedges, woods, moor, desert, coast, and what stands beside its roads (runs inside city_county.py, last)
import shapely.ops as sops, heapq
import casinos as CS
rl = np.random.default_rng(4401); tl_ = time.time(); OLDB = sg.box(-HALF, -HALF, HALF, HALF); RN = [e for e in NE if e['rural']]; HILO = {}
GXL, GZL = np.meshgrid(X0 + HSTEP * np.arange(HRES), Z0 + HSTEP * np.arange(HRES)); NEWL = (GXL > HALF) | (GZL < -HALF)
def ras(gs, fn=None):
    """Shapes on the 3 m grid of the land"""
    im = Image.new('L', (HRES, HRES), 0); d = ImageDraw.Draw(im); f = lambda C: [((x - X0) / HSTEP, (z - Z0) / HSTEP) for x, z in C]
    for q in sorted([q for g in gs for q in geoms(g)], key=lambda q: -q.envelope.area): d.polygon(f(q.exterior.coords), fill=255); [d.polygon(f(h.coords), fill=0) for h in q.interiors]
    return np.asarray(im) > 0
def look(A, x, z): return A[np.clip(((np.asarray(z) - Z0) / HSTEP + 0.5).astype(int), 0, HRES - 1), np.clip(((np.asarray(x) - X0) / HSTEP + 0.5).astype(int), 0, HRES - 1)]
gyl, gxl = np.gradient(HF, HSTEP); SLP = np.hypot(gxl, gyl); DESG = desert_at(GXL.ravel(), GZL.ravel()).reshape(GXL.shape).astype('f4'); LANDM = ras([land.buffer(-2)])
S_POLY = [s['poly'].buffer(2.5 if not s.get('free') else 0) for s in SITES] + [q.buffer(1.5) for q in LAND.get('ways', [])]
BLK = ras([rural.buffer(3.4), zone.buffer(5), *S_POLY]); DROAD = ndi.distance_transform_edt(~ras([rural])) * HSTEP
# ------------------------------------------------------------ what the land is good for, in broad strokes (12 m)
X4, Z4 = GXL[::4, ::4], GZL[::4, ::4]; up4 = lambda F: ndi.map_coordinates(F, np.meshgrid(np.arange(HRES) / 4, np.arange(HRES) / 4, indexing='ij'), order=1).astype('f4')
def lump(x, z, a, b=None, ang=0.0): u, v = X4 - x, Z4 - z; c, s = math.cos(ang), math.sin(ang); return np.exp(-(((u * c + v * s) / a) ** 2 + ((-u * s + v * c) / (b or a)) ** 2))
sway = NZ.fbm(X4 / 640 + 8.3, Z4 / 640 - 2.9, 3); wob = 170 * sway; VALE = smooth(-2230, -2430, Z4 + wob) * (1 - smooth(2250, 2700, X4 + wob)); MTN = np.clip(1.25 * lump(3300, -3500, 860, 560, 0.12), 0, 1); NWH = np.clip(1.15 * lump(-420, -3930, 560, 250), 0, 1); MIDH = np.clip(1.15 * lump(1480, -3580, 470, 240, -0.2), 0, 1)
SOUTH = smooth(-420, -120, Z4 + wob) * smooth(1500, 1600, X4) * (1 - smooth(3280, 3480, X4 + wob)); HEAD = smooth(3280, 3480, X4 + wob) * smooth(-900, -650, Z4 + wob); MOOR = smooth(1500, 1640, X4) * smooth(-2430, -2230, Z4 + wob) * (1 - smooth(-420, -120, Z4 + wob)); RIDGE = (1 - smooth(1500, 1640, X4)) * smooth(-2430, -2230, Z4 + wob)
FARM = up4(np.clip(VALE * (1 - 1.2 * NWH) * (1 - 1.2 * MIDH) + 0.95 * SOUTH + 0.62 * HEAD, 0, 1) * (1 - MTN)) * np.clip(1 - 2.2 * DESG, 0, 1); WALLY = up4(np.clip(HEAD + 0.55 * SOUTH + 0.5 * MOOR, 0, 1)); MOORG, RIDGEG, MTNG, HILLG = up4(MOOR), up4(RIDGE), up4(MTN), up4(np.clip(NWH + MIDH, 0, 1))
AREA = land.difference(OLDB); AREA = AREA if WIN is None else AREA.intersection(WIN); REG = AREA.buffer(-17).simplify(1.2).difference(shapely.union_all([rural.buffer(4.6).simplify(0.4), zone.buffer(11), *[q.buffer(1.5) for q in S_POLY]]))
def carve(q, out, r, lv=0):
    """Halve a piece of land again and again, across its longer side and never quite in the middle: old field patterns come out"""
    for g in geoms(q):
        if g.area < 700: continue
        if g.area < 15500 * r.uniform(0.55, 1.75) or lv > 16: out.append(g); continue
        C = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; u, v = C[1] - C[0], C[3] - C[0]; (u, v) = (u, v) if np.hypot(*u) >= np.hypot(*v) else (v, u); t, w = r.uniform(0.36, 0.64), r.normal(0, 0.07) if lv > 2 else r.normal(0, 0.16); a, b_ = C[0] + u * (t + w), C[0] + u * (t - w) + v; d = (b_ - a) * 0.6; k = u / np.hypot(*u) * r.normal(0, 5.0); m = (a + b_) / 2
        try: P = sops.split(g, sg.LineString([m - d * 1.6, a * 0.7 + b_ * 0.3 + k, a * 0.3 + b_ * 0.7 - k * 0.6, m + d * 1.6])).geoms
        except Exception: P = [g]
        if len(P) < 2: P = sops.split(g, sg.LineString([m - d * 2, m + d * 2])).geoms
        for h in P: carve(h, out, r, lv + 1)
PCS = []; carve(REG, PCS, rl); PCS = [q.buffer(0) for q in PCS if q.area > 700]
LABI = Image.new('I', (HRES, HRES), 0); d_ = ImageDraw.Draw(LABI); [d_.polygon([((x - X0) / HSTEP, (z - Z0) / HSTEP) for x, z in g.exterior.coords], fill=i + 1) for i, q in enumerate(PCS) for g in geoms(q)[:1]]; LAB = np.array(LABI).astype(np.int32); idx_ = np.arange(1, len(PCS) + 1); me = lambda A: np.nan_to_num(ndi.mean(A, LAB, idx_)) if len(PCS) else np.zeros(0)
SM, FM, YM_, WM_, DM_, NM_ = me(SLP), me(FARM), me(HF), me(WALLY), me(DESG), me(DROAD)
# ------------------------------------------------------------ fields: what grows where
USE = {  # share of bare earth, of dry grass; density and shortness of the grass that follows the camera; colour from above; stripes: metres, strength
 'pasture': (0, 0.10, 0.85, 0.40, (0.372, 0.428, 0.212), 0, 0), 'rough': (0, 0.38, 0.95, 0.12, (0.415, 0.415, 0.245), 0, 0), 'meadow': (0, 0.14, 0.85, 0.38, (0.425, 0.485, 0.245), 13, 0.050), 'hay': (0, 0.55, 0.55, 0.44, (0.545, 0.530, 0.315), 9, 0.050),
 'wheat': (0.12, 0.80, 1.0, 0.0, (0.655, 0.560, 0.335), 24, 0.0), 'barley': (0.10, 0.75, 1.0, 0.08, (0.690, 0.625, 0.410), 24, 0.0), 'green': (0.05, 0.05, 1.0, 0.22, (0.345, 0.440, 0.205), 24, 0.0), 'corn': (0.45, 0.10, 0.10, 0.4, (0.285, 0.365, 0.160), 6.5, 0.045), 'plough': (1.0, 0.0, 0.0, 0.0, (0.425, 0.340, 0.250), 6.5, 0.035),
 'stubble': (0.40, 0.60, 0.22, 0.45, (0.610, 0.545, 0.390), 9, 0.045), 'lavender': (0.55, 0.10, 0.0, 0.0, (0.430, 0.372, 0.475), 6.5, 0.085), 'orchard': (0, 0.14, 0.7, 0.40, (0.385, 0.435, 0.220), 0, 0), 'firs': (0.10, 0.45, 0.25, 0.1, (0.260, 0.290, 0.175), 0, 0)}
KIND = []
for i, q in enumerate(PCS):
    f, s, a = FM[i], SM[i], q.area; W = None
    if f > 0.42 and s < 0.30 and a > 2600: W = dict(wheat=2.3, barley=1.1, green=1.2, corn=1.1, plough=1.4, stubble=1.0, meadow=1.7, hay=0.8, pasture=2.4, orchard=0.55, lavender=0.35, rough=0.5, wood=0.9) if s < 0.13 and WM_[i] < 0.6 else dict(pasture=4.0, meadow=1.3, hay=0.5, rough=1.8, wood=1.0, corn=0.25, stubble=0.3)
    elif s < 0.42 and a > 4000 and DM_[i] < 0.1 and 0.18 < f + 0.6 * WM_[i] and rl.random() < 0.22: W = dict(firs=2.0, rough=1.3, pasture=0.7)
    KIND.append(by(rl, W) if W else None)
TCOL = np.zeros((HRES, HRES, 3), 'f4'); TALP, SOIL, DRYV, GDEN, GLOW_ = [np.zeros((HRES, HRES), 'f4') for _ in range(5)]; DRYV[:] = GDEN[:] = np.nan; NF1 = NZ.fbm(GXL / 34 + 3, GZL / 34 - 8, 3).astype('f4'); CULT = np.zeros((HRES, HRES), bool); ANGC = np.zeros((HRES, HRES), 'f4'); CROPS = []
for i, (q, k) in enumerate(zip(PCS, KIND)):
    if k is None or k == 'wood': continue
    x0, z0, x1, z1 = q.bounds; j0, j1, i0, i1 = max(int((z0 - Z0) / 3) - 1, 0), int((z1 - Z0) / 3) + 2, max(int((x0 - X0) / 3) - 1, 0), int((x1 - X0) / 3) + 2; sl = (slice(j0, j1), slice(i0, i1)); m = LAB[sl] == i + 1
    if m.sum() < 60: continue
    C = np.array(q.minimum_rotated_rectangle.exterior.coords)[:4]; u = C[1] - C[0]; v = C[3] - C[0]; u = u if np.hypot(*u) >= np.hypot(*v) else v; u = u / np.hypot(*u); a_ = math.atan2(u[1], u[0]); ac = -GXL[sl] * u[1] + GZL[sl] * u[0]; so_, dr_, gd, sh, col, per, am = USE[k]; inn = ndi.binary_erosion(m, iterations=2); c = np.array(col) * rl.uniform(0.94, 1.06) * (1 + rl.normal(0, 0.018, 3)); t = np.ones(m.shape, 'f4')
    if per and am: t = 1 + am * np.sign(np.sin(ac * 2 * math.pi / per)) + 0.02 * np.sin(ac * 0.9)
    elif per: t = 1 - 0.10 * (np.abs((ac % per) - per / 2) < 1.6)                       # the lines the sprayer drives in
    t = t * (1 + 0.10 * NF1[sl]); w = np.where(inn, 1.0, 0.0)[..., None]; edge = np.array((0.375, 0.420, 0.215)); cc = (c * t[..., None]) * w + edge * (1 + 0.1 * NF1[sl])[..., None] * (1 - w); TCOL[sl][m] = cc[m]; TALP[sl][m] = 0.92; w = w[..., 0]; SOIL[sl][m] = (so_ * w)[m]; DRYV[sl][m] = (dr_ * w + 0.2 * (1 - w))[m]; GDEN[sl][m] = (gd * w + 0.9 * (1 - w))[m]; GLOW_[sl][m] = (sh * w + 0.15 * (1 - w))[m]; CULT[sl] |= m; ANGC[sl][ndi.binary_dilation(m, iterations=2)] = (a_ % math.pi) / math.pi; CROPS.append((i, q, k, u, a_))
print('country: fields', len(CROPS), {k: KIND.count(k) for k in USE if KIND.count(k)}, 'woods', KIND.count('wood'), round(time.time() - tl_, 1), 's', flush=True)
# ------------------------------------------------------------ what stands in the fields
nprop = lambda: sum(len(v) for c_ in cells.values() for v in c_.props.values()); n0_ = nprop()
def rowsof(q, a, dx, dz, inset): C = q.centroid; R_ = af.rotate(q, -a, origin=C, use_radians=True).bounds; X, Z = np.meshgrid(np.arange(R_[0] + inset, R_[2] - inset, dx), np.arange(R_[1] + inset, R_[3] - inset, dz)); X, Z = X.ravel() - C.x, Z.ravel() - C.y; X, Z = C.x + X * math.cos(a) - Z * math.sin(a), C.y + X * math.sin(a) + Z * math.cos(a); g = q.buffer(-inset); ok = shapely.contains_xy(g, X, Z) if not g.is_empty else np.zeros(X.size, bool); return X[ok], Z[ok]
for i, q, k, u, a in CROPS:
    r = np.random.default_rng(7000 + i)
    if k == 'orchard':
        X, Z = rowsof(q, a, 7.0, 6.6, 6.0); [prop('tree_apple', x + r.normal(0, 0.3), z + r.normal(0, 0.3), r.uniform(0, 6.28), r.uniform(0.85, 1.15), float(H(x, z)) - 0.05) for x, z in zip(X[:220], Z[:220])]; [prop(kd, x + 2, z + 1.5, r.uniform(0, 6.28)) for kd, x, z in zip(['crate_fruit'] * 3 + ['beehive'] * int(r.integers(0, 6)), X[::max(len(X) // 9, 1)], Z[::max(len(X) // 9, 1)])]
    elif k == 'firs': X, Z = rowsof(q, a, 5.4, 5.0, 4.5); ok = r.random(X.size) < 0.86; f_ = r.uniform(0.62, 0.92); [prop('tree_spruce', x + r.normal(0, 0.5), z + r.normal(0, 0.5), r.uniform(0, 6.28), f_ * r.uniform(0.82, 1.12), float(H(x, z)) - 0.12) for x, z in zip(X[ok][:460], Z[ok][:460])]
    elif k in ('corn', 'lavender') and NM_[i] < 330:
        X, Z = rowsof(q, a, 2.4 if k == 'corn' else 1.15, 2.0 if k == 'corn' else 1.9, 3.4); d = look(DROAD, X, Z); ok = d < d.min() + (30 if k == 'corn' else 24) if X.size else np.zeros(0, bool); Y = H(X[ok], Z[ok]) if ok.any() else []; [prop(k, x, z, a if k == 'corn' else r.uniform(0, 6.28), r.uniform(0.88, 1.12) if k == 'corn' else r.uniform(0.95, 1.35), float(y) - 0.04) for x, z, y in zip(X[ok][:900], Z[ok][:900], Y)]
    elif k in ('hay', 'stubble') and NM_[i] < 420: X, Z = rowsof(q, a, 26, 19, 9.0); ok = r.random(X.size) < 0.75; [prop('haybale', x + r.normal(0, 3), z + r.normal(0, 1.2), a + math.pi / 2 + r.normal(0, 0.15), r.uniform(0.95, 1.1), float(H(x, z)) - 0.05) for x, z in zip(X[ok][:26], Z[ok][:26])]
    elif k in ('pasture', 'meadow', 'rough') and q.area > 5000:
        X, Z = rowsof(q, a, 24, 24, 9.0); n = int(r.integers(0, 4)); j = r.permutation(X.size)[:n]; [prop(['tree_oak', 'tree_oak', 'tree_maple'][r.integers(3)], X[t], Z[t], r.uniform(0, 6.28), r.uniform(1.05, 1.45), float(H(X[t], Z[t])) - 0.12) for t in j]
        if r.random() < 0.3 and X.size: t = int(r.integers(X.size)); prop('trough', X[t] + 6, Z[t] + 5, a)
    if k == 'corn' and r.random() < 0.5 or k == 'green' and r.random() < 0.25: c = q.representative_point(); prop('scarecrow', c.x, c.y, r.uniform(0, 6.28))
    if k in ('plough', 'hay') and NM_[i] < 200 and r.random() < 0.35: c = q.representative_point(); prop('tractor', c.x, c.y, a + math.pi / 2)
# ------------------------------------------------------------ hedges, walls and fences between them
LN = []; cul = [shapely.set_precision(PCS[i], 0.02) for i, *_ in CROPS]
if cul: LN = shapely.unary_union([g.exterior for q in cul for g in geoms(q)]); LN = sops.linemerge(LN) if hasattr(LN, 'geoms') else LN; LN = list(getattr(LN, 'geoms', [LN]))
HEDG = np.zeros((HRES, HRES), bool); cnt = dict(hedge=0, wall=0, fence=0, trees=0)
def treekind(x, z, y, r):
    if look(MTNG, x, z) > 0.35 or y > 100: return ['tree_spruce', 'tree_spruce', 'tree_pine'][r.integers(3)]
    if look(RIDGEG, x, z) > 0.5: return ['tree_pine', 'tree_pine', 'tree_spruce', 'tree_birch', 'tree_oak'][r.integers(5)] if y > 38 else ['tree_oak', 'tree_maple', 'tree_birch', 'tree_pine'][r.integers(4)]
    if look(MOORG, x, z) > 0.5: return ['tree_birch', 'tree_pine', 'tree_birch', 'tree_oak'][r.integers(4)]
    return ['tree_oak', 'tree_maple', 'tree_birch', 'tree_oak', 'tree_maple', 'tree_pine'][r.integers(6)]
for ln in LN:
    L_ = ln.length
    if L_ < 7: continue
    c = ln.interpolate(L_ / 2)
    if float(H(c.x, c.y)) < 8.5 and land.boundary.distance(c) < 95: continue      # no hedges on the beach
    c = ln.interpolate(L_ / 2); w = float(look(WALLY, c.x, c.y)); near = float(look(DROAD, c.x, c.y)); k = by(rl, dict(hedge=6.2 - 3.0 * w, wall=0.8 + 3.6 * w, fence=1.6, open=1.0)); gate = rl.uniform(0.25, 0.75) * L_ if L_ > 42 else -99; step = {'hedge': 3.8, 'wall': 6.0, 'fence': 2.4, 'open': 26.0}[k]; tr = rl.uniform(8, 40); detail = near < 300 or k == 'wall' and near < 200
    if not detail: step = 13.0
    s = step * 0.5
    while s < L_ - step * 0.3:
        p, q = (np.array(ln.interpolate(np.clip(t, 0, L_)).coords[0]) for t in (s - step / 2, s + step / 2)); m = (p + q) / 2; d = (q - p) / max(np.hypot(*(q - p)), 1e-6); n = np.array([-d[1], d[0]]); y = float(H(*m)); s += step
        if look(BLK, *m) or look(BLK, *p) or look(BLK, *q) or not look(LANDM, *m) or y < 2.6: continue
        if abs(s - step - gate) < (4.2 if k == 'hedge' else 3.4) and detail:
            if k != 'open' and abs(s - step - gate) < step / 2: [prop('fence_wood', *(m + d * t), yawof(n) + tt, 1.0, float(H(*(m + d * t))) - 0.05) for t, tt in ((-1.2, 0.0), (1.2, 0.0))]
            continue
        if not detail: prop('shrub', *(m + rl.normal(0, 0.6, 2)), rl.uniform(0, 6.28), rl.uniform(1.3, 2.1), y - 0.1)
        elif k == 'hedge': g_ = float(H(*q)) - float(H(*p)); prop('hedgerow', *m, yawof(n) + (math.pi if rl.random() < 0.5 else 0), rl.uniform(1.0, 1.16), y - 0.10 - 0.18 * abs(g_)); cnt['hedge'] += 1
        elif k == 'wall': gwall(p, q, rl.uniform(0.95, 1.15), 0.42, None, None); cnt['wall'] += 1
        elif k == 'fence': prop('fence_post', *m, yawof(n), 1.0, y); cnt['fence'] += 1
        tr -= step
        if tr < 0: tr = rl.uniform(16, 62) if k == 'hedge' else rl.uniform(40, 130); o_ = rl.normal(0, 0.4); prop(treekind(*m, y, rl), *(m + n * o_), rl.uniform(0, 6.28), rl.uniform(0.85, 1.35), y - 0.15); cnt['trees'] += 1
    for t in np.arange(0, L_, 2.5): g = ln.interpolate(t); HEDG[min(max(int((g.y - Z0) / 3 + 0.5), 0), HRES - 1), min(max(int((g.x - X0) / 3 + 0.5), 0), HRES - 1)] = k != 'open'
HB = HEDG & NEWL; TCOL[HB] = TCOL[HB] * 0.45 + np.array((0.215, 0.275, 0.130)) * 0.55; print('country: hedges and walls', cnt, round(time.time() - tl_, 1), 's', flush=True)
# ------------------------------------------------------------ woods, scrub, moor and desert plants on everything that is not a field
G_ = 8.4; b_ = AREA.bounds; ax1, az1 = np.arange(b_[0] + 4, b_[2] - 4, G_), np.arange(b_[1] + 4, b_[3] - 4, G_); X, Z = np.meshgrid(ax1, az1); X = X.ravel() + rl.uniform(-3.5, 3.5, X.size); Z = Z.ravel() + rl.uniform(-3.5, 3.5, Z.size); ok = look(LANDM, X, Z) & look(NEWL, X, Z) & ~look(BLK, X, Z) & ~look(CULT, X, Z) & ~look(HEDG, X, Z); ok &= shapely.contains_xy(AREA, X, Z); X, Z = X[ok], Z[ok]; Y = H(X, Z); SL_ = look(SLP, X, Z); DE = look(DESG, X, Z); den = NZ.fbm(X / 190 + 9, Z / 190 - 4, 4); de2 = NZ.fbm(X / 41 - 3, Z / 41 + 7, 3); RG, MR, MT, HI, FA = (look(A, X, Z) for A in (RIDGEG, MOORG, MTNG, HILLG, FARM))
wd_ = np.isin(look(LAB, X, Z), [i + 1 for i, k in enumerate(KIND) if k == 'wood']); bias = 0.10 * RG + 0.20 * HI + 0.17 * MT * (Y < 150) - 0.24 * MR - 0.06 * FA + 0.34 * wd_ - 0.5 * smooth(0.06, 0.2, DE) - 0.6 * smooth(150, 185, Y) - 0.4 * smooth(5.0, 3.0, Y); q_ = den + bias + 0.10 * de2; R0 = rl.random(X.size); forest = (q_ > 0.05) & (SL_ < 0.85) & (R0 < np.clip(0.34 + 1.7 * q_, 0, 0.84)) & (Y > 3.4); lone = ~forest & (SL_ < 0.6) & (R0 < 0.014 * (1 - DE)) & (Y > 3.6)
for x, z, y, s in zip(X[forest | lone], Z[forest | lone], Y[forest | lone], (lone & ~forest)[forest | lone]): prop(treekind(x, z, y, rl), x, z, rl.uniform(0, 6.28), rl.uniform(0.95, 1.4) if s else rl.uniform(0.72, 1.28), y - 0.14)
R1 = rl.random(X.size); rest = ~forest & ~lone & (DE < 0.35); under = forest & (R1 < 0.16); bush = rest & (SL_ < 0.9) & (R1 < 0.055 + 0.10 * np.clip(q_ + 0.18, 0, 0.5) + 0.02 * MR) & (Y > 3.2)
for x, z, m in zip(X[bush | under], Z[bush | under], look(MOORG, X[bush | under], Z[bush | under])): kd = (['heather', 'heather', 'heather', 'shrub'] if m > 0.5 else ['shrub', 'shrub', 'fern', 'fern', 'flowers', 'shrub'])[rl.integers(4 if m > 0.5 else 6)]; prop(kd, x + rl.uniform(-2.4, 2.4), z + rl.uniform(-2.4, 2.4), rl.uniform(0, 6.28), rl.uniform(0.85, 1.7), None)
R2 = rl.random(X.size); rokk = (DE < 0.35) & (((SL_ > 0.45) & (R2 < np.clip((SL_ - 0.42) * 0.30, 0, 0.13))) | (MR > 0.5) & (R2 < 0.014) | (MT > 0.4) & (Y > 120) & (R2 < 0.05))
for x, z, y in zip(X[rokk], Z[rokk], Y[rokk]): prop(['rock_l', 'rock_s', 'rock_s', 'rock_l'][rl.integers(4)], x, z, rl.uniform(0, 6.28), rl.uniform(0.6, 1.75), y - 0.22)
cl = NZ.fbm(X / 58 + 2, Z / 58 - 6, 3); R3 = rl.random(X.size); dp = (DE > 0.35) & (SL_ < 0.55) & (R3 < np.clip(0.075 + 0.30 * cl, 0.012, 0.24)); DKN = ['joshua', 'cactusa', 'cactusb', 'cactusc', 'yucca', 'agave', 'rockd', 'rock_s', 'tumble', 'yucca', 'cactusb', 'agave', 'shrub']
for x, z, y, s in zip(X[dp], Z[dp], Y[dp], SL_[dp]): kd = DKN[rl.integers(len(DKN))]; kd = 'rockd' if s > 0.33 and kd != 'yucca' else kd; prop(kd, x, z, rl.uniform(0, 6.28), rl.uniform(0.8, 1.35), y - 0.06, (0.95, 0.86, 0.68) if kd == 'shrub' else (1, 1, 1))
for x, z, y in zip(X[(DE > 0.6) & (R2 < 0.0011)], Z[(DE > 0.6) & (R2 < 0.0011)], Y[(DE > 0.6) & (R2 < 0.0011)]): prop('skull', x, z, rl.uniform(0, 6.28), 1.0, y)
# beside the desert roads the ground is close to the eye: creosote, low cactus, stones and tumbleweed in loose groups
rd_ = np.random.default_rng(4711); jj_, ii_ = np.nonzero((DESG > 0.42) & (DROAD > 3.2) & (DROAD < 66) & (SLP < 0.5) & (np.asarray(BLK) == 0) & (np.asarray(CULT) == 0) & (np.asarray(LANDM) > 0) & (np.asarray(NEWL) > 0)); xs_, zs_ = X0 + ii_ * HSTEP + rd_.uniform(-1.5, 1.5, ii_.size), Z0 + jj_ * HSTEP + rd_.uniform(-1.5, 1.5, ii_.size); far_ = DROAD[jj_, ii_]
pq_ = np.clip(0.075 + 0.46 * NZ.fbm(xs_ / 21 + 5, zs_ / 21 - 8, 3), 0.022, 0.30) * np.where(far_ < 26, 1.0, 0.62); on_ = (rd_.random(ii_.size) < pq_) & shapely.contains_xy(AREA, xs_, zs_); DK2 = ['shrub'] * 15 + ['rock_s'] * 7 + ['rock_t'] * 3 + ['agave', 'agave', 'yucca', 'yucca', 'cactusb', 'cactusc', 'cactusc', 'tumble', 'rockd']
for x, z, f_ in zip(xs_[on_], zs_[on_], far_[on_]): kd = DK2[rd_.integers(len(DK2))]; kd = 'rock_s' if kd == 'rockd' and f_ < 16 else kd; prop(kd, x, z, rd_.uniform(0, 6.28), rd_.uniform(0.45, 0.95) if kd == 'shrub' else rd_.uniform(0.6, 1.2), None if kd in ('rock_s', 'rock_t', 'rockd') else float(H(x, z)) - 0.05, (0.95, 0.86, 0.68) if kd == 'shrub' else (1, 1, 1))
print('country: plants beside the desert roads', int(on_.sum()), flush=True)
WOODM = np.zeros((HRES, HRES), 'f4'); WOODM[np.clip(((Z[forest] - Z0) / 3).astype(int), 0, HRES - 1), np.clip(((X[forest] - X0) / 3).astype(int), 0, HRES - 1)] = 1; WOODM = np.clip(ndi.gaussian_filter(WOODM, 2.6) * 11.5, 0, 1); print('country: woods', int(forest.sum()), 'single trees', int(lone.sum()), 'bushes', int(bush.sum() + under.sum()), 'rocks', int(rokk.sum()), 'desert', int(dp.sum()), round(time.time() - tl_, 1), 's', flush=True)
# ------------------------------------------------------------ colour of the open land from above
OPENL = ~CULT; a_ = 0.88 * OPENL; n1, n2, n3 = (NZ.fbm(GXL / s + o, GZL / s - o, k).astype('f4') for s, o, k in ((260, 4, 4), (70, 11, 4), (150, 23, 5))); m3 = lambda *c: np.array(c, 'f4'); wv = lambda t: np.clip(t, 0, 1)[..., None]
grass_ = m3(0.375, 0.415, 0.222) * (1 + 0.16 * n1 + 0.12 * n2)[..., None]; dryg = m3(0.485, 0.455, 0.300) * (1 + 0.12 * n2)[..., None]; DM_G = np.clip(smooth(-0.05, 0.30, n3 + 0.3 * n2) * 0.70 + smooth(110, 230, HF) * 0.5, 0, 1); C_ = grass_ + (dryg - grass_) * wv(DM_G * 0.9); HM_ = np.clip(MOORG * smooth(-0.12, 0.12, n1 + 0.5 * n2), 0, 1); heath = m3(0.400, 0.330, 0.285) * (1 + 0.16 * n2)[..., None]; C_ += (heath - C_) * wv(HM_ * 0.80); C_ += (m3(0.285, 0.290, 0.180) * (1 + 0.15 * n2)[..., None] - C_) * WOODM[..., None] * 0.85
pale, red_, grav, salt = m3(0.735, 0.640, 0.500), m3(0.690, 0.535, 0.400), m3(0.600, 0.540, 0.455), m3(0.800, 0.765, 0.690); D_ = pale + (red_ - pale) * wv(smooth(-0.10, 0.28, n1)) ; D_ += (grav - D_) * wv(smooth(0.05, 0.30, n3) * 0.8); wash = smooth(0.030, 0.006, np.abs(n3 + 0.25 * n1 - 0.05)) * smooth(0.30, 0.12, SLP); D_ += (salt - D_) * wv(wash * 0.65); D_ *= (1 + 0.09 * n2)[..., None]; rockc = m3(0.470, 0.435, 0.390) * (1 + 0.2 * n2)[..., None]; rockd_ = m3(0.600, 0.440, 0.330) * (1 + 0.2 * n2)[..., None]
C_ += (D_ - C_) * wv(smooth(0.18, 0.62, DESG + 0.22 * n2)); C_ += (np.where((DESG > 0.4)[..., None], rockd_, rockc) - C_) * wv(smooth(0.55, 0.95, SLP + 0.15 * n2)); sandy = (HF < 5.0) & (SLP < 0.25); C_[sandy] = C_[sandy] * 0.25 + 0.75 * m3(0.700, 0.625, 0.480)
TCOL[OPENL] = C_[OPENL]; TALP = np.maximum(TALP, a_.astype('f4')); DRYV[OPENL] = np.clip(DM_G + 0.6 * HM_, 0, 1)[OPENL]; LAND.update(col=TCOL, alp=TALP, soil=SOIL, dry=DRYV, dens=GDEN, short=GLOW_, wood=WOODM, cult=CULT, ang=ANGC)
# ------------------------------------------------------------ coast
cg_ = land.boundary if WIN is None else land.boundary.intersection(WIN); cg_ = cg_.difference(OLDB.buffer(8)); nr = nb_ = 0
for g in getattr(cg_, 'geoms', [cg_]):
    if g.is_empty or g.geom_type != 'LineString': continue
    for t in np.arange(3, g.length, 7.5):
        p, q = (np.array(g.interpolate(v).coords[0]) for v in (t, min(t + 1.0, g.length))); d = q - p; d = d / max(np.hypot(*d), 1e-6); n = np.array([-d[1], d[0]]); n = n if look(LANDM, *(p + n * 7)) else -n; s18 = float(H(*(p + n * 18))); sandy = s18 < 5.5
        if sandy:
            for k_, lo, hi, pr in (('dune', 26, 60, 0.75), ('dune', 26, 60, 0.6), ('driftwood', 6, 18, 0.045), ('rock_s', 2, 30, 0.10), ('reeds', 30, 60, 0.12)):
                if rl.random() < pr: c = p + n * rl.uniform(lo, hi) + d * rl.uniform(-4, 4); y = float(H(*c)); 0.4 < y < 6.5 and not look(BLK, *c) and prop(k_, *c, rl.uniform(0, 6.28), rl.uniform(0.8, 1.4), y - 0.05); nb_ += 1
        else:
            for _ in range(2):
                if rl.random() < 0.62: c = p + n * rl.uniform(-7, 7) + d * rl.uniform(-4, 4); prop(['rock_l', 'rock_l', 'rock_s'][rl.integers(3)], *c, rl.uniform(0, 6.28), rl.uniform(0.9, 2.3), float(H(*c)) - 0.35); nr += 1
print('country: coast', nr, 'rocks', nb_, 'beach plants', round(time.time() - tl_, 1), 's', flush=True)
# ------------------------------------------------------------ beside the roads
RBO = rural.buffer(0.5); shapely.prepare(RBO); ZB5 = zone.buffer(3); shapely.prepare(ZB5); SGR = Mat('#1d4438', 0.6, 0, 'paintworn'); CREAMT = Mat('#e6dfc9', 0.7, 0, 'smooth'); GALP = Mat('#8b8f8e', 0.45, 0.6, 'galv'); SITEU = shapely.union_all(S_POLY) if S_POLY else sg.Polygon(); shapely.prepare(SITEU)
def free_(c): p = sg.Point(c); return not RBO.contains(p) and not ZB5.contains(p)
POLES = {'Route 9': 1, 'North Road': -1, 'Moor Road': 1, 'Headland Road': -1, 'Cliff Road': 1, 'West Cliff Road': -1, 'Cove Road': 1, 'Sawmill Road': -1, 'Abbey Road': 1, 'Fell Road': 1}; nps = nrl = 0
for e in RN:
    L_ = elen(e); hw = e['hw']; new_ = lambda p: not OLDB.contains(sg.Point(p))
    for s in np.arange(4, L_ - 3, 4.0):
        p, v = along(e, s); r_ = np.array([-v[1], v[0]])
        if not new_(p) or ZB5.contains(sg.Point(p)): continue
        for q in (-1, 1):
            c = p + r_ * q * (hw + 1.15); h0, h1 = float(H(*c)), float(H(*(p + r_ * q * (hw + 13)))); drop_ = h0 - h1 > 2.6
            if drop_ and free_(c) and not SITEU.contains(sg.Point(c)): prop('guardrail', *c, yawof(-r_ * q), 1.0, h0 - 0.05); nrl += 1
            elif int(s / 4) % 12 == 0 and q == (1 if int(s / 48) % 2 else -1): c = p + r_ * q * (hw + 1.6); free_(c) and not SITEU.contains(sg.Point(c)) and prop('marker_post', *c, yawof(-v * q), 1.0, float(H(*c)))
    for s in np.arange(60, L_ - 60, 34.0):
        p, v = along(e, s); p2, v2 = along(e, s + 26); t = v[0] * v2[1] - v[1] * v2[0]
        if abs(t) > 0.42 and new_(p): r_ = np.array([-v[1], v[0]]); c = p + r_ * (hw + 1.6); free_(c) and prop('sign_bend', *c, yawof(-v), 1.0, float(H(*c))); c = p2 - r_ * (hw + 1.6); free_(c) and prop('sign_bend', *c, yawof(v2), 1.0, float(H(*c)))
    if e['name'] in POLES and L_ > 90:
        sd = POLES[e['name']]; ps = []
        for s in np.linspace(14, L_ - 14, max(2, int(L_ / 42))):
            p, v = along(e, s); r_ = np.array([-v[1], v[0]]) * sd; ok = False
            for o_ in (hw + 5.4, hw + 7.5, hw + 3.4):
                c = p + r_ * o_
                if new_(c) and free_(c) and not SITEU.contains(sg.Point(c)) and float(H(*c)) > 2.2: ok = True; break
            if ok: prop('pole_util', *c, yawof(v), 1.0, float(H(*c)) - 0.1); nps += 1
            ps.append((c, r_) if ok else None)
        for a, b in zip(ps, ps[1:]):
            if a and b and np.hypot(*(a[0] - b[0])) < 70: [wire(((a[0] + a[1] * u)[0], float(H(*a[0])) + 8.3, (a[0] + a[1] * u)[1]), ((b[0] + b[1] * u)[0], float(H(*b[0])) + 8.3, (b[0] + b[1] * u)[1]), 0.9, 0.014, n=6) for u in (-0.95, 0.0, 0.95)]
# ------------------------------------------------------------ signposts before the crossroads: where every road leads, and how far
def arrow(M, x, z, a, s, mat, y): ca, sa = math.cos(a), math.sin(a); P = [(-0.5, -0.12), (0.05, -0.12), (0.05, -0.34), (0.5, 0.0), (0.05, 0.34), (0.05, 0.12), (-0.5, 0.12)]; CS.face(M, sg.Polygon([(u * s, v * s) for u, v in P]), lambda u, v: (x + u * ca - v * sa, y, z + u * sa + v * ca), mat)
def signpost(c, n, rows, w=3.0, rh=0.50, z=1.9, col=None, big=None):
    """A board on two posts beside the road; rows = [(text, angle of the arrow or None, right-hand text)]; it looks along n"""
    y = float(H(*c)); S = CS.Site(cell(*c), np.asarray(c, float), y, yawof(n)); M = S.M; hh = rh * len(rows) + 0.16; M.box((-w / 2, -0.035, z), (w / 2, 0.035, z + hh), 0.0, col or SGR); [M.box((-w / 2 + a, -0.045, z + b), (w / 2 - a, -0.036, z + b + 0.022), 0, CREAMT) for a, b in ((0.05, 0.05), (0.05, hh - 0.072))]
    for x in (-w * 0.33, w * 0.33): M.box((x - 0.045, 0.04, -0.6), (x + 0.045, 0.13, z + hh - 0.05), 0, GALP); S.o.cbox(S.w(x, 0.08, 1.4), (0.06, 1.5, 0.06), S.yaw)
    for i, (t, a, km) in enumerate(rows):
        zz = z + hh - 0.08 - rh * (i + 0.74); h = rh * 0.44 * (big or 1.0)
        if a is None and not km: CS.letters(M, t, 'BarlowCondensed-Bold' if 'BarlowCondensed-Bold' in FNT else 'Oswald', h, (0, -0.041, zz), CREAMT, None, 0.0, fit=w * 0.9); continue
        x0 = -w / 2 + 0.62; CS.letters(M, t, 'BarlowCondensed-Bold' if 'BarlowCondensed-Bold' in FNT else 'Oswald', h, ((x0 + w / 2 - 0.62) / 2, -0.041, zz), CREAMT, None, 0.0, fit=w - 1.35); a is not None and arrow(M, -w / 2 + 0.36, zz + h * 0.5, a, 0.36, CREAMT, -0.041); km and CS.letters(M, km, 'Oswald', h * 0.9, (w / 2 - 0.34, -0.041, zz), CREAMT, None, 0.0, fit=0.5)
    CS.to(S, 'trim')
FNT = {f[:-4] for f in os.listdir(CS.FD)}; ADJ = {}
for e in edges:
    if e['elev'] is None and e['cls'] != 'ramp': ADJ.setdefault(e['a'], []).append((e['b'], elen(e), e, 0)); ADJ.setdefault(e['b'], []).append((e['a'], elen(e), e, 1))
GOAL = {'PORT MAREN': (330, -600), 'ALDERMOOR': tuple(TOWNS['alder']['c']), 'CINDER WELLS': tuple(TOWNS['cinder']['c']), 'MERRIN COVE': tuple(TOWNS['merrin']['c']), 'NINE MILE': tuple(TOWNS['strip']['c']), 'HARROW CROSS': (2350, -2690), 'CALDER POINT': (1412, 930)}; GN = {k: min(ADJ, key=lambda n: np.hypot(*(np.array(nodes[n]) - v))) for k, v in GOAL.items()}
def dists(src):
    D = {src: 0.0}; Q = [(0.0, id(src), src)]
    while Q:
        d, _, n = heapq.heappop(Q)
        if d > D[n]: continue
        for m, l, e, _s in ADJ.get(n, ()):
            if d + l < D.get(m, 1e9): D[m] = d + l; heapq.heappush(Q, (d + l, id(m), m))
    return D
GD = {k: dists(n) for k, n in GN.items()}; JN = [n for n in ADJ if len(ADJ[n]) >= 3 and sum(q[2]['rural'] for q in ADJ[n]) >= 2 and not OLDB.contains(sg.Point(nodes[n]))]; nsg = 0
def dirof(e, sd): P = e['pts'] if sd == 0 else e['pts'][::-1]; d = P[min(3, len(P) - 1)] - P[0]; return d / np.hypot(*d)
for n in JN:
    for m0, l0, e0, s0_ in ADJ[n]:
        if not e0['rural'] or l0 < 90: continue
        back = min(62.0, l0 * 0.4); p, v = along(e0, back if s0_ == 0 else elen(e0) - back); v = -v if s0_ == 0 else v; rgt = np.array([-v[1], v[0]]); c = p + rgt * (e0['hw'] + 2.9); rows = []; inn_ = -dirof(e0, s0_)
        if OLDB.contains(sg.Point(c)): continue
        for m1, l1, e1, s1_ in ADJ[n]:
            if e1 is e0: continue
            d = dirof(e1, s1_); a = math.atan2(inn_[0] * d[1] - inn_[1] * d[0], inn_ @ d); T = sorted((l1 + GD[k].get(m1, 1e9), k) for k in GOAL if l1 + GD[k].get(m1, 1e9) < GD[k].get(n, 1e9) + 1.0)[:2 if len(ADJ[n]) == 3 else 1]
            for D, k in T: rows.append((a, k, D))
        if not rows: continue
        rows.sort(key=lambda t: (abs(t[0]) > 0.6, t[0])); q = 0
        while (not free_(c) or SITEU.contains(sg.Point(c)) or look(BLK, *(c + rgt * 0.5)) and np.hypot(*(c - p)) < e0['hw'] + 1.8) and q < 4: c = c - v * 9; q += 1
        if free_(c) and not SITEU.contains(sg.Point(c)): signpost(c, -v, [(k, math.pi / 2 - a, '%.1f' % (D / 1000)) for a, k, D in rows[:4]]); nsg += 1
# the name of every town at its first houses, and the speed that holds from there on
TOWNN = {'alder': ('ALDERMOOR', 'Market city since 1182'), 'cinder': ('CINDER WELLS', 'Elevation 44 m'), 'merrin': ('MERRIN COVE', 'Please drive slowly'), 'strip': ('NINE MILE', 'Fuel - Food - Beds')}
for e in RN:
    L_ = elen(e); ins = lambda s: next((k for k, t in TOWNS.items() if t['zone'].contains(sg.Point(along(e, s)[0]))), None)
    for end in (0, 1):
        s = 1.0 if end == 0 else L_ - 1.0; k = ins(s)
        if not k: continue
        while 0 < s < L_ and ins(s): s += 3.0 if end == 0 else -3.0
        s += 9.0 if end == 0 else -9.0
        if not 5 < s < L_ - 5: continue
        p, v = along(e, s); v = -v if end == 0 else v; rgt = np.array([-v[1], v[0]]); c = p + rgt * (e['hw'] + 3.0); free_(c) and signpost(c, -v, [(TOWNN[k][0], None, ''), (TOWNN[k][1], None, '')], 3.4, 0.52, 1.5, None, 1.0); c = p + rgt * (e['hw'] + 1.6) - v * 11; free_(c) and prop('sign_limit', *c, yawof(-v), 1.0, float(H(*c)))
# a lamp where country roads meet
for n in JN:
    q = np.array(nodes[n], float)
    if OLDB.contains(sg.Point(q)) or zone.contains(sg.Point(q)): continue
    D = [dirof(e, s) for _, _, e, s in ADJ[n]]; best = max(np.linspace(0, 2 * math.pi, 24, False), key=lambda a: min(math.acos(np.clip(np.array([math.cos(a), math.sin(a)]) @ d, -1, 1)) for d in D)); d = np.array([math.cos(best), math.sin(best)]); hw = max(e['hw'] for _, _, e, _ in ADJ[n]); c = q + d * (hw + 3.0)
    for _ in range(12):
        if free_(c): break
        c = c + d * 1.5
    if free_(c): prop('lamp_street', *c, yawof(-d), 1.0, float(H(*c)) - 0.05); lights.append((*(c - d * 2.2), 24.0, SOD, 0.95))
print('country: roadside poles', nps, 'rails', nrl, 'signposts', nsg, ' props', nprop() - n0_, round(time.time() - tl_, 1), 's', flush=True)
# ------------------------------------------------------------ bare earth melts into the land round it instead of ending like a cut-out
SQ_ = LAND.get('soft', []); IN_ = shapely.union_all([rural.buffer(-0.12), zone] + list(LAND['ways']) + [q for q, _ in SQ_]).buffer(0)
for l_ in sorted({l for _, l in SQ_}):
    U_ = shapely.union_all([q for q, l in SQ_ if l == l_]).buffer(0); rim_ = U_.buffer(3.4, quad_segs=3).difference(IN_)
    if not rim_.is_empty: ground(rim_, l_, 0.045, 0.0, 1.0, False, core=U_, fade=3.4)
print('country: soft borders', len(SQ_), 'patches', flush=True)
