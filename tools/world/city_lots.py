# ============================================================ Port Maren: landmarks, lots, shops (runs inside city.py)
# ------------------------------------------------------------ landmark sites
MADE = {}
b = blk(-580, 35); p, y, yaw, q, n, d = reserve(b, wp(-600, 80), 30, 38); o = cell(*p); g_ = SP.garage(o, p - n * 13.0, y, yaw); MADE['garage'] = g_; b['fp'].append(sg.Polygon([p - n * 13 + d * 10.5, p - n * 13 - d * 10.5, p - n * 26 - d * 10.5, p - n * 26 + d * 10.5])); ground(q.intersection(b['inner']), 'asphalt_old', CURB, b['ang'])
poi('garage', 'Calloway Tow & Salvage', g_['bay'], yaw, inside=[round(float(v), 2) for v in g_['inside']], door=[round(float(v), 2) for v in g_['door']], office=[round(float(v), 2) for v in g_['office']], bench=[round(float(v), 2) for v in g_['bench']], yard=[round(float(v), 2) for v in g_['yard']]); park(p - n * 5 + d * 9, n, 'tow'); park(p - n * 6 - d * 2, n, 'sedan')
for i in range(5): s_ = p - n * (29.0 + 2.2 * (i % 2)) + d * (-12 + i * 5.6); prop('wreck', *s_, yaw + 1.2 + i * 0.9, 1.0, y, (0.8, 0.8, 0.8), i)
for s_ in np.arange(-14, 14.1, 3.0): prop('fence_chain', *(p - n * 37.5 + d * s_), yaw, 1.0, y)
for s_ in np.arange(-36, -14, 3.0): [prop('fence_chain', *(p + n * s_ + d * e_ * 14.8), yaw + math.pi / 2, 1.0, y) for e_ in (-1, 1)]
[prop(k_, *(p - n * u + d * v), yaw + t_, 1.0, y) for k_, u, v, t_ in (('tyres', 12, 12.4, 0), ('tyres', 13.4, 12.9, 1), ('barrel', 11.5, -12, 0), ('barrel', 12.2, -12.6, 1), ('barrel_red', 11.2, -13.0, 2), ('pallet', 16, 13, 0.3), ('toolbox', 14.2, 5.6, 0), ('dumpster', 21, -13, 1.57), ('crate', 18, 12.8, 0.2), ('crate', 19.2, 13.1, 0.9), ('jerrycan', 14, -11.4, 0))]
for i, (bx, tg) in enumerate((((-705, -325), (-705, -280)), ((250, -420), (250, -370)), ((600, 645), (560, 700)))):
    b = blk(*bx); p, y, yaw, q, n, d = reserve(b, wp(*tg), 13, 20); g_ = SP.paintshop(cell(*p), p - n * 7.5, y, yaw); b['fp'].append(sg.Polygon([p - n * 7.5 + d * 4.75, p - n * 7.5 - d * 4.75, p - n * 18.5 - d * 4.75, p - n * 18.5 + d * 4.75])); ground(q.intersection(b['inner']), 'concrete', CURB, b['ang']); poi('paint', 'Quick Coat', g_['bay'], yaw, door=[round(float(v), 2) for v in g_['door']]); prop('barrel', *(p - n * 9 + d * 5.6), 0, 1, y); prop('cone', *(p - n * 6 + d * 4.6), 0, 1, y); prop('cone', *(p - n * 6 - d * 4.6), 0, 1, y)
for i, (bx, tg) in enumerate((((725, 130), (690, 130)), ((-580, -420), (-560, -470)), ((470, 420), (430, 360)), ((-150, -420), (-150, -470)))):
    b = blk(*bx); p, y, yaw, q, n, d = reserve(b, wp(*tg), 27, 24); g_ = SP.fuel(cell(*p), p, y, yaw); b['fp'].append(sg.Polygon([p - n * 14.5 + d * 5, p - n * 14.5 - d * 5, p - n * 20 - d * 5, p - n * 20 + d * 5])); ground(q.intersection(b['inner']), 'asphalt', CURB, b['ang']); [prop('pump', w_[0], w_[2], a_, 1.0, y + 0.16) for w_, a_ in g_['pumps']]; poi('fuel', 'Beacon Stop', g_['door'], yaw); PADK.append([(float(w_[0]), float(y), float(w_[2])) for w_, _ in g_['pumps']])
    [prop(k_, *(p - n * u + d * v), yaw + t_, 1.0, y) for k_, u, v, t_ in (('vending', 14.1, -6.2, 0), ('icebox', 14.0, 6.4, 0), ('bin', 13.9, 2.7, 0), ('airpump', 3.0, 12.2, 0), ('post_sign', 1.2, -12.4, 0), ('gasrack', 14.1, 8.0, 0), ('dumpster', 21, 9.5, 1.57), ('hedge', 23.2, -10, 0), ('hedge', 23.2, -8, 0), ('hedge', 23.2, 10, 0))]; park(p - n * 17 + d * 11, n)
# the working harbour
b = blk(-980, 220); pw = b['inner']; base_y = float(H(-980, 220)) + CURB
MADE['wh'] = SP.warehouse(cell(-1000, 300), (-985.0, 322.0), base_y, 0.0); WHP = sg.box(-1002, 276, -968, 322); b['res'].append(WHP.buffer(9)); poi('warehouse', 'Pell Shed 9', MADE['wh']['centre'], 0.0, **{k: [round(float(v), 2) for v in MADE['wh'][k]] for k in ('front', 'office', 'stairs', 'back')})
r9 = np.random.default_rng(91); fl9 = lambda x, z: base_y + 0.03      # oil, tyre marks and patches on the floor of the hall
for q in range(34): a_ = r9.uniform(0, 6.28); w_ = r9.uniform(0.5, 2.6); decal(['stain0', 'stain1', 'stain0', 'scorch'][q % 4], (-985 + r9.uniform(-14.5, 14.5), 299 + r9.uniform(-21, 21)), (math.cos(a_), math.sin(a_)), w_ * r9.uniform(1.0, 1.7), w_, (0.9, 0.85, 0.75), r9.uniform(0.45, 0.95) if q % 4 < 3 else 0.35, fl9, 0.006 + 0.0002 * q)
for q in range(8):
    a_ = 1.5708 + r9.uniform(-0.16, 0.16); c_ = np.array([-985 + r9.uniform(-3.4, 3.4), 299 + r9.uniform(-17, 17)]); v_ = np.array([math.cos(a_), math.sin(a_)]); l_ = r9.uniform(3, 9)
    for o_ in (-0.55, 0.55): decal('skid', c_ + o_ * np.array([-v_[1], v_[0]]), v_, l_, 0.2, (0.8, 0.8, 0.8), r9.uniform(0.35, 0.75), fl9, 0.014)
for q in range(5): decal('patch', (-985 + r9.uniform(-12, 12), 299 + r9.uniform(-18, 18)), (1, 0), r9.uniform(1.2, 2.8), r9.uniform(1.0, 2.2), (2.6, 2.5, 2.3), 0.55, fl9, 0.004)
for i, z_ in enumerate((-20.0, 96.0, 176.0)): SP.quaycrane(cell(-1041, z_), -1040.5, z_, float(H(-1041, z_)) + CURB)
import quay as QY; LADD = QY.quay(cell, hy, decal, prop); SHIPO = CellOut(); SHIP_AT = (-1072.6, 0.0, 115.0); shp = SP.ship(lambda x, z: SHIPO, -1072.6, 40.0, 190.0); MADE['ship'] = shp; poi('ship', 'MV Calder Rose', shp['deck'] if False else shp['bow'], 0.0, gang=[round(float(v), 2) for v in shp['gang']], aft=[round(float(v), 2) for v in shp['aft']], holds=[[round(float(v), 2) for v in h_] for h_ in shp['holds']], bridge=[round(float(v), 2) for v in shp['bridge']])
def cargo(x, z, y, c, k): SHIPO.props.setdefault('container40', []).append((x, y, z, math.pi / 2, 1.0, *c, k)); SHIPO.cbox((x, y + 1.3, z), (6.1, 1.3, 1.22), math.pi / 2)    # rides with the ship
for i, h_ in enumerate(shp['holds']): [cargo(h_[0] + dx, h_[2] + e_, h_[1] + 2.6 * lv, CT, rl.integers(4)) for dx in (-4.9, -2.45, 0, 2.45, 4.9) for lv in range(int(rl.integers(0, 3))) for e_ in (0,) for CT in ([tuple(float(v) for v in srgb(c_)) for c_ in ('#83301f', '#23465f', '#96691f', '#2f5e47', '#8f8d84')][rl.integers(5)],)]
CCOL = [tuple(float(v) for v in srgb(c_)) for c_ in ('#7d2f22', '#24435e', '#94661f', '#2d5b45', '#8b8980', '#5e2431', '#2a384f', '#a3501d')]
def port_block(b, r):
    free = b['inner'].difference(shapely.union_all(b['res'])) if b['res'] else b['inner']; x0, z0, x1, z1 = free.bounds; keep = free.buffer(-3.0); shapely.prepare(keep); mw, md = 44.0, 30.0; crane_lane = sg.box(-1064, -700, -1033, 760)
    for i in range(int((x1 - x0) // mw)):
        for j in range(int((z1 - z0) // md)):
            cx, cz = x0 + 4 + (i + 0.5) * mw, z0 + 4 + (j + 0.5) * md; box_ = sg.box(cx - 17, cz - 9.5, cx + 17, cz + 9.5)
            if not keep.contains(box_) or box_.intersects(crane_lane): continue
            u = r.random(); y = hy(cx, cz)
            if u < 0.56:                                     # container stack: two rows of 40 ft boxes, up to four high
                bx_ = sg.box(cx - 13, cz - 8, cx + 13, cz + 8); b['fp'].append(bx_); b.setdefault('open', set()).add(id(bx_)); hmax = r.integers(1, 5)
                for a in (-6.4, 6.4):
                    for k in range(5 if r.random() < 0.7 else 3):
                        for lv in range(int(np.clip(hmax + r.integers(-1, 2), 0, 4))): prop('container40', cx + a, cz - 5.6 + k * 2.8 + r.normal(0, 0.03), r.normal(0, 0.004) + (math.pi if r.random() < 0.5 else 0), 1.0, y + 2.6 * lv, CCOL[r.integers(8)], int(r.integers(4)))
            elif u < 0.78:                                   # shed
                w_, d_ = r.uniform(26, 34), r.uniform(15, 19); P = sg.box(cx - w_ / 2, cz - d_ / 2, cx + w_ / 2, cz + d_ / 2); B = dict(poly=P, main='metal_highwin' if r.random() < 0.7 else 'factory_steel', floors=1, seed=float(r.random())); emit(cell(cx, cz), B, H, lambda a, c: 'street', r); BUILD.append((P, B)); b['fp'].append(P); b['cut'].append(P); [strip_ao(q0, q1) for q0, q1 in zip(ccw(P), np.roll(ccw(P), -1, 0))]
                [prop(k_, cx + w_ / 2 + 1.6, cz + v, 1.57 + t_, 1.0, None if False else y) for k_, v, t_ in (('pallets', -4, 0), ('crate', -1.4, 0.2), ('barrel', 1.2, 0), ('barrel_red', 2.1, 0), ('dumpster', 5, 1.57)) if r.random() < 0.7]
            elif u < 0.9: [park((cx - 14 + k * 5.2, cz), (0, 1 if k % 2 else -1), 'truck' if r.random() < 0.5 else 'van') for k in range(6) if r.random() < 0.5]; prop('lamp_flood', cx + 16, cz - 9, 0.0, 1.0, y); lights.append((cx + 16, cz - 9, 26, (1.0, 0.88, 0.66), 0.8))
            else: [prop(k_, cx + r.uniform(-14, 14), cz + r.uniform(-8, 8), r.uniform(0, 6.28), 1.0, y) for k_ in ('pallets', 'pallets', 'spool', 'spool', 'pipes', 'crate', 'crate', 'barrel', 'barrel_red', 'forklift', 'tarp')]
            for _ in range(int(r.integers(5, 11))):          # what a working yard leaves lying about, along the edges so the lanes stay open
                sd = r.integers(4); ex, ez = (r.uniform(-16, 16), (-10.6, 10.6)[sd % 2] + r.uniform(-0.7, 0.7)) if sd < 2 else ((-17.2, 17.2)[sd % 2] + r.uniform(-0.6, 0.6), r.uniform(-9, 9))
                k_ = ('pallets', 'pallet', 'pallet', 'crate', 'crate', 'barrel', 'barrel', 'spool', 'cone', 'cone', 'tyres', 'barrier', 'planks', 'bin', 'boxes', 'milkcrate', 'rubble', 'toolbox')[int(r.integers(18))]; prop(k_, cx + ex, cz + ez, r.uniform(0, 6.28), 1.0, y)
                if k_ in ('crate', 'barrel', 'pallet') and r.random() < 0.6: prop(k_, cx + ex + r.uniform(0.7, 1.4), cz + ez + r.uniform(-0.5, 0.5), r.uniform(0, 6.28), 1.0, y)
            YL_ = (0.50, 0.33, 0.04)                         # painted yard: the block's outline, a bay number's worth of ticks, a walkway in white
            for s_ in (-1, 1):
                decal('paint', (cx, cz + s_ * 11.9), (1, 0), 34, 0.14, YL_, 0.8, None, rep=True); decal('paint', (cx + s_ * 18.6, cz), (0, 1), 23.8, 0.14, YL_, 0.8, None, rep=True); decal('paint', (cx + s_ * 21.0, cz), (0, 1), 28, 0.10, (0.6, 0.6, 0.56), 0.55, None, rep=True)
                for k_ in range(-2, 3): decal('paint', (cx + k_ * 6.8, cz + s_ * 11.2), (0, 1), 1.3, 0.12, YL_, 0.7, None)
            if u < 0.56 and r.random() < 0.6: decal('stain0', (cx + r.uniform(-14, 14), cz + r.uniform(-11, 11)), (1, 0), r.uniform(2, 5), r.uniform(2, 5), (0.02, 0.02, 0.02), 0.55)
            if (i + j) % 2 == 0: prop('lamp_flood', cx + mw / 2 - 2, cz + md / 2 - 3, 0.0, 1.0, hy(cx, cz)); lights.append((cx + mw / 2 - 2, cz + md / 2 - 3, 26, (1.0, 0.86, 0.62), 0.85))
# towers of the state: police, hospital
def civic(bx, sign, kind, name, main, floors, tint, car, cars=4):
    b = blk(*bx); g = biggest(b['inner'].difference(xshadow)); c = g.centroid; L_ = af.rotate(g, -b['ang'], origin=(c.x, c.y), use_radians=True); x0, z0, x1, z1 = L_.bounds; bl = biggest(af.rotate(sg.box(x0 + 5, z0 + 15, x1 - 5, z1 - 4).intersection(L_), b['ang'], origin=(c.x, c.y), use_radians=True)).simplify(1.0); B = dict(poly=bl, main=main, floors=floors, seed=0.41, ground='lobby', clad=tint, tiers=[(0, floors - 2), (4, 2)] if floors > 5 else None); r = np.random.default_rng(5); emit(cell(c.x, c.y), B, H, lambda a, c_: 'street', r); BUILD.append((bl, B)); b['fp'].append(bl); b['cut'].append(bl); b['special'] = kind; b['layer'] = 'plaza'; P = ccw(bl); [strip_ao(q0, q1) for q0, q1 in zip(P, np.roll(P, -1, 0))]
    fr = af.rotate(sg.Point((x0 + x1) / 2, z0 + 15), b['ang'], origin=(c.x, c.y), use_radians=True); up = af.rotate(sg.Point((x0 + x1) / 2, z0), b['ang'], origin=(c.x, c.y), use_radians=True); n = np.array([up.x - fr.x, up.y - fr.y]); n /= np.hypot(*n); f = np.array([fr.x, fr.y]); e = np.array([-n[1], n[0]]); yaw = yawof(n); y0 = B['y0']; o = cell(*f); rt = np.array([n[1], -n[0]])
    M = Mesh(); M.box((-6, -3.6, 3.9), (6, 0.2, 4.35), 0.04, SP.CREAM); [M.box((x_ - 0.16, -3.3, -0.4), (x_ + 0.16, -2.98, 3.9), 0.02, SP.ST) for x_ in (-5.5, 5.5)]; put(o.trim, kit_arrays(M), (f[0], y0, f[1]), yaw); atlas(o.atlas, sign, (f[0] + n[0] * 3.68, y0 + 5.2, f[1] + n[1] * 3.68), (rt[0], 0, rt[1]), (0, 1, 0), 11.0, 1.375, 1.0); M = Mesh(); M.box((-5.6, 0.02, 0.28), (5.6, 0.2, 1.8), 0.02, SP.ST); put(o.trim, kit_arrays(M), (f[0] + n[0] * 3.6 - n[0] * 0.05, y0 + 4.2, f[1] + n[1] * 3.6 - n[1] * 0.05), yaw); lights.append((*(f + n * 4), 14, (1.0, 0.96, 0.88), 1.0))
    for k in range(cars): s_ = f + n * 9.0 + e * ((k - (cars - 1) / 2) * 4.0 + (9 if k >= cars / 2 else -9)); park(s_, n if k % 2 else -n, car)
    [prop('flagpole', *(f + n * 13 + e * s), yaw, 1.0) for s in (-3, 0, 3)]; [prop('bollard', *(f + n * 14.4 + e * s), yaw, 1.0) for s in np.arange(-8, 8.1, 2.0)]; [prop('planter', *(f + n * 5 + e * s), yaw, 1.0) for s in (-8, 8)]; [prop('bench', *(f + n * 6.5 + e * s), yaw, 1.0) for s in (-12.5, 12.5)]
    poi(kind, name, (*(f + n * 1.6), hy(*(f + n * 1.6)))[:2] + (0,) if False else (f[0] + n[0] * 2.0, hy(*(f + n * 2.0)), f[1] + n[1] * 2.0), yaw, spawn=[round(float(v), 2) for v in (f[0] + n[0] * 7, hy(*(f + n * 7)), f[1] + n[1] * 7)], top=round(float(B['top']), 2)); return b
civic((355, 125), 'shop45', 'police', 'Port Maren Police HQ', 'ribbon_concrete', 8, ('concrete', ['#8d9092']), 'police'); civic((-355, -235), 'shop46', 'hospital', 'St. Aldwyn Hospital', 'mod_spandrel', 9, ('fine', ['#a4aaa6']), 'ambulance', 3)
# construction frame
b = blk(470, -55); b['special'] = 'site'; b['layer'] = 'dirt'; g = biggest(b['inner']); hc = float(np.mean([H(*v) for v in g.exterior.coords])); flatten(g.buffer(-4), hc, 3.0); cs = SP.construction(cell(g.centroid.x, g.centroid.y), g, hc + CURB, b['ang']); poi('site', 'Orrery Street site', cs.w(0, 0), 0, top=[round(float(v), 2) for v in cs.w(-6, 0, 18.05)]); b['fp'].append(af.rotate(sg.box(g.centroid.x - 13, g.centroid.y - 10, g.centroid.x + 22, g.centroid.y + 10), b['ang'], use_radians=True))
CP = g.exterior; [prop('hoarding', *CP.interpolate(s + 1.5).coords[0], math.atan2(*(lambda t: (t[1], -t[0]))(np.subtract(CP.interpolate(s + 1.6).coords[0], CP.interpolate(s + 1.4).coords[0]))), 1.0, None, (1, 1, 1), int(rl.integers(4))) for s in np.arange(0, CP.length - 3, 3.0) if not 40 < s < 52]
for k_, n_ in (('pallets', 4), ('pipes', 3), ('cement', 5), ('barrier', 5), ('cone', 8), ('spool', 2), ('barrel', 3), ('barrel_red', 2), ('mixer', 2), ('portaloo', 2), ('skip', 2), ('rubble', 6), ('planks', 4)):
    for _ in range(n_ * 4):
        s_ = np.array([rl.uniform(g.bounds[0], g.bounds[2]), rl.uniform(g.bounds[1], g.bounds[3])])
        if g.buffer(-3).contains(sg.Point(s_)) and not b['fp'][0].contains(sg.Point(s_)): prop(k_, *s_, rl.uniform(0, 6.28)); n_ -= 1
        if n_ <= 0: break
# clock plaza in Old Quay
b = blk(-465, 215); b['special'] = 'plaza'; b['layer'] = 'setts'; g = biggest(b['inner']); c = g.centroid; SP.clocktower(cell(c.x, c.y), c.x, c.y, hy(c.x, c.y)); b['fp'].append(sg.Point(c.x, c.y).buffer(4)); poi('plaza', 'Clock Market', (c.x, hy(c.x, c.y), c.y + 9), 0); fx, fz = c.x + 22, c.y + 4; SP.fountain(cell(fx, fz), fx, fz, hy(fx, fz)); b['fp'].append(sg.Point(fx, fz).buffer(5))
an_ = b['ang']; rr = lambda u, v: np.array([c.x + u * math.cos(an_) - v * math.sin(an_), c.y + u * math.sin(an_) + v * math.cos(an_)]); x0, z0, x1, z1 = af.rotate(g, -an_, origin=(c.x, c.y), use_radians=True).bounds; hw_, hd_ = (x1 - x0) / 2 - 5, (z1 - z0) / 2 - 5
for i, u in enumerate(np.arange(-hw_ + 4, hw_ - 3, 5.2)):
    for v in (-hd_ + 6, hd_ - 6): prop('stall', *rr(u, v), -an_ + (0 if v > 0 else math.pi), 1.0, None, CANVAS[(0, 1, 3, 4)[i % 4]], i % 4) if i % 5 != 2 else None
for i in range(14): a_ = i * 2 * math.pi / 14; s_ = np.array([c.x + math.cos(a_) * 13, c.y + math.sin(a_) * 11]); (prop('bench', *s_, math.atan2(math.cos(a_), math.sin(a_)) + math.pi) if i % 2 else prop('tree_plane', *s_, a_, 0.62 + 0.1 * rl.random())) if sg.Point(s_).distance(sg.Point(fx, fz)) > 6 else None
for u, v in ((-hw_ * 0.55, 0), (-hw_ * 0.62, 6), (-hw_ * 0.5, -7), (hw_ * 0.8, -9), (hw_ * 0.75, 10)): prop('cafe', *rr(u, v), rl.uniform(0, 6), 1.0, None, CANVAS[0 if u < 0 else 3])
for u, v in [(a_ * hw_, b_ * hd_) for b_ in (-0.44, 0.44) for a_ in (-0.86, -0.52, -0.18, 0.18, 0.52, 0.86)] + [(-0.9 * hw_, 0), (0.9 * hw_, 0)]:
    q_ = rr(u, v)
    if g.contains(sg.Point(q_)) and math.hypot(q_[0] - fx, q_[1] - fz) > 6.2 and math.hypot(q_[0] - c.x, q_[1] - c.y) > 6: prop('lamp_old', *q_, -an_); lights.append((*q_, 16, (1.0, 0.78, 0.48), 0.95))
# Lantern Park
b = blk(200, -100); b['special'] = 'park'; b['layer'] = 'grass'; g = biggest(b['inner']); c = g.centroid; parkP = g; x0, z0, x1, z1 = g.bounds; pw_, ph_ = x1 - x0, z1 - z0; PC = np.array([c.x, c.y]); lp = lambda u, v: PC + np.array([u * pw_ / 2, v * ph_ / 2])
paths = [LY.catmull([lp(-1.05, -0.9), lp(-0.5, -0.5), lp(0, -0.12), lp(0.45, 0.42), lp(1.05, 0.95)], 3), LY.catmull([lp(1.05, -0.92), lp(0.55, -0.5), lp(0, -0.12), lp(-0.5, 0.35), lp(-1.05, 0.9)], 3), LY.catmull([lp(0, -1.1), lp(0.05, -0.6), lp(0, -0.12), lp(-0.04, 0.5), lp(0, 1.1)], 3), LY.catmull([lp(-0.86, 0), lp(-0.6, -0.68), lp(0, -0.8), lp(0.62, -0.7), lp(0.86, 0), lp(0.6, 0.72), lp(0, 0.8), lp(-0.62, 0.7), lp(-0.86, 0)], 3)]
pathP = shapely.union_all([sg.LineString(p_).buffer(1.7 if i < 3 else 1.35) for i, p_ in enumerate(paths)] + [sg.Point(lp(0, -0.12)).buffer(9.5)]).intersection(g); pond = sg.Polygon(LY.catmull([lp(0.34, -0.1), lp(0.55, -0.3), lp(0.72, -0.12), lp(0.7, 0.14), lp(0.5, 0.2), lp(0.36, 0.1), lp(0.34, -0.1)], 1.5)).buffer(0); pathP = pathP.difference(pond.buffer(1.2)); ground(pathP, 'plaza', CURB); b['pave'] = pathP
SP.bandstand(cell(*lp(-0.5, -0.02)), *lp(-0.5, -0.02), hy(*lp(-0.5, -0.02))); b['fp'].append(sg.Point(lp(-0.5, -0.02)).buffer(5)); s_ = lp(0, -0.12); SP.fountain(cell(*s_), *s_, hy(*s_), 1.15); JETS_ = [('jet', float(s_[0]), float(hy(*s_)) + 4.12, float(s_[1]), 0.0, 0.40, 1.0, 0.0)] + [('jet', float(s_[0] + 3.0 * math.cos(q * math.pi / 3)), float(hy(*s_)) + 0.50, float(s_[1] + 3.0 * math.sin(q * math.pi / 3)), 0.0, 0.50, 1.0, q * 0.17 % 1.0) for q in range(6)]; b['fp'].append(sg.Point(s_).buffer(5.5)); s_ = lp(-0.02, 0.62) + (14, 0); SP.playground(cell(*s_), *s_, hy(*s_), 0.2); b['fp'].append(sg.Point(s_).buffer(7)); ground(sg.Point(s_).buffer(7).difference(pathP), 'sand', CURB + 0.0); b['sand'] = sg.Point(s_).buffer(7)
py = hy(*np.array(pond.centroid.coords[0])) - 0.22; WATER.append((pond, py)); flat(cell(*pond.centroid.coords[0]).trim, pond, py, Mat('#24423f', 0.04)); rim_ = pond.buffer(0.55).difference(pond); ground(rim_, 'rock', CURB + 0.03); flatten(pond.buffer(-2.5), py - 1.6, 0); b['pond'] = pond; poi('park', 'Lantern Park', (*lp(0, 0.05),)[:1] + (hy(*lp(0, 0.05)), lp(0, 0.05)[1]), 0)
for p_ in paths[:4]:
    L__ = sg.LineString(p_)
    for i, s in enumerate(np.arange(6, L__.length - 3, 9.0)):
        a_ = np.array(L__.interpolate(s).coords[0]); t_ = np.array(L__.interpolate(s + 0.5).coords[0]) - a_; t_ /= np.hypot(*t_); m_ = np.array([-t_[1], t_[0]]) * (1 if i % 2 else -1); s_ = a_ + m_ * 2.5
        if g.contains(sg.Point(s_)) and not pathP.buffer(0.3).contains(sg.Point(s_)) and not pond.buffer(1).contains(sg.Point(s_)): kk = i % 3; prop(['lamp_park', 'bench', 'bin'][kk], *s_, math.atan2(-m_[0], -m_[1])); kk == 0 and lights.append((*s_, 9.5, (1.0, 0.8, 0.52), 0.75)); b['fp'].append(sg.Point(s_).buffer(1.2))
# ------------------------------------------------------------ generic lots
WANT = [('weapons', 'Bulwark Supply', 'shop41', (-460, 120)), ('weapons', 'Bulwark Supply', 'shop41', (150, -520)), ('weapons', 'Bulwark Supply', 'shop41', (560, 300)), ('clothes', 'Thread Theory', 'shop43', (150, 130)), ('clothes', 'Thread Theory', 'shop43', (400, -240)), ('clothes', 'Thread Theory', 'shop43', (150, 640)), ('food', "Osei's Kitchen", 'shop06', (-560, 130)), ('food', 'Perch Burger', 'shop30', (50, 230)), ('food', 'Slab Pizza', 'shop31', (240, -330)), ('food', 'Perch Burger', 'shop30', (350, 640)), ('food', 'Noodle Pier', 'shop32', (-250, 640)), ('food', 'Kettle & Crumb', 'shop20', (-330, 120)), ('food', 'Copperline Coffee', 'shop03', (40, -150)), ('food', 'Cinder BBQ', 'shop33', (-240, -430)), ('food', 'Saffron House', 'shop17', (560, 130)),
        ('clinic', 'Northlight Clinic', 'shop26', (420, 420)), ('clinic', 'Northlight Clinic', 'shop26', (-60, -430)), ('station', 'Old Quay Police Station', 'shop45', (-370, 310)), ('dealer', 'Brandt Motors', 'shop05', (470, 180)), ('bank', 'Ledger Bank', 'shop13', (-60, -60)), ('pawn', 'Pilot Pawn', 'shop12', (-250, 310)), ('pharmacy', 'Tidewell Pharmacy', 'shop04', (120, 310)), ('radio', 'Radio Undertow', 'shop01', (-460, 310)),
        ('biz', 'The Gull & Anchor', 'shop00', (-520, 310)), ('biz', 'Lantern Laundry', 'shop09', (130, -430)), ('biz', 'Night Heron Club', 'shop07', (80, 60)), ('biz', 'Strand Arcade', 'shop19', (50, 640)), ('biz', 'Fathom Gym', 'shop08', (360, 310)), ('biz', 'Cormorant Cinema', 'shop14', (300, 520)), ('biz', 'Redline Tyres', 'shop27', (-590, -230)), ('home', 'Blue Door flat', 'shop18', (-410, 60)), ('home', 'Fairlie loft', 'shop37', (500, -330)), ('home', 'Strand penthouse', 'shop18', (-100, 640))]
ALL = []; rl2 = np.random.default_rng(31)
for b in TB:
    if b.get('special') or b['dist'] in ('port', 'suburb') or b['inner'].is_empty: continue
    for p in lots(b, rl2): ALL.append([b, p, None])
CT_ = np.array([[p.centroid.x, p.centroid.y] for _, p, _ in ALL])
for w in WANT:
    o_ = np.argsort(np.hypot(*(CT_ - wp(*w[3])).T)); k = next(i for i in o_ if ALL[i][2] is None and ALL[i][1].distance(ALL[i][0]['inner'].exterior if ALL[i][0]['inner'].geom_type == 'Polygon' else ALL[i][0]['inner'].boundary) < 0.8 and ALL[i][1].area > 120); ALL[k][2] = w
byb = {}
for i, (b, p, w) in enumerate(ALL): byb.setdefault(b['id'], []).append(i)
for bid, idx in byb.items():
    b = ALL[idx[0]][0]; polys = [ALL[i][1] for i in idx]; tr = shapely.STRtree(polys); bd = b['inner'].boundary; prev = None; r = np.random.default_rng(1000 + bid); solidlots = set(range(len(polys)))
    for j, i in enumerate(idx):
        if ALL[i][2] is None and polys[j].area > 170 and r.random() < GAPP[b['dist']]: solidlots.discard(j); gaplot(b, polys[j], r)
    def party(a, c, me=[0]):
        m = (a + c) / 2; pt = sg.Point(m)
        if bd.distance(pt) < 1.3: return 'street'
        e = c - a; n = np.array([e[1], -e[0]]) / max(np.hypot(*e), 1e-6); q = sg.Point(m + n * 0.8); return 'party' if any(int(t) in solidlots for t in tr.query(q, predicate='intersects')) else 'rear'
    for j in sorted(solidlots):
        p = polys[j]; w = ALL[idx[j]][2]; dist = b['dist']; c = p.centroid; mix = MIX[dist]; main = mix[r.integers(len(mix))]
        while main == prev and len(set(mix)) > 1: main = mix[r.integers(len(mix))]
        prev = main; lo, hi = HMIX[dist]
        if dist == 'downtown': k = math.exp(-(((c.x - 10) / 210) ** 2 + ((c.y + 75) / 170) ** 2)); fl = int(np.clip(lo * 0.6 + (hi - lo * 0.6) * k * r.uniform(0.6, 1.12), 6, 44))
        else: fl = int(r.integers(lo, hi + 1))
        if main == 'limestone_deco': fl = min(fl, 30)
        if p.area < 160: fl = min(fl, 7)
        B = dict(poly=p, main=main, floors=fl, seed=float(r.random()))
        if fl > 13:
            if main == 'limestone_deco': B['tiers'] = [(0, int(fl * 0.45)), (3.2, int(fl * 0.33)), (6.4, fl - int(fl * 0.45) - int(fl * 0.33))]
            elif r.random() < 0.6: q = int(r.integers(2, 5)); B['tiers'] = [(0, q), (r.uniform(2.5, 4.5), fl - q)]
            elif r.random() < 0.5: q = int(fl * r.uniform(0.55, 0.8)); B['tiers'] = [(0, q), (3.5, fl - q)]
        elif dist == 'beach' and fl > 7 and r.random() < 0.5: B['tiers'] = [(0, 1), (2.8, fl - 1)]
        elif 3 <= fl <= 9 and r.random() < 0.16: B['billboard'] = True
        if w: B['sign'] = w[2]; B['poi'] = w[0]; B['ground'] = 'shop_glass'; B['main'] = main if 'shop_glass' in STY[main][0] else {'oldquay': 'brick_sash', 'beach': 'deco_eyebrow', 'industrial': 'brick_loft'}.get(dist, 'ribbon_concrete'); B['billboard'] = False
        emit(cell(c.x, c.y), B, H, party, r); BUILD.append((p, B)); b['fp'].append(p); b['cut'].append(p); P = ccw(p); [strip_ao(q0, q1) for q0, q1 in zip(P, np.roll(P, -1, 0)) if party(q0, q1) != 'party']
        if w:
            f = [t for t in B['fronts'] if t[2] == w[2]]
            if not f: print('NO FRONT', w, p.area); continue
            f = min([t for t in f if t[3].room] or f, key=lambda t: np.hypot(*(t[0] - wp(*w[3])))); d_ = f[0] + f[1] * 1.3; f[3].room and f[3].rec.update(poi=w[1]); poi(w[0], w[1], (d_[0], hy(*d_), d_[1]), yawof(f[1])); w[0] in ('clothes', 'weapons', 'food') and prop('aboard', *(f[0] + f[1] * 1.0 + np.array([f[1][1], -f[1][0]]) * (-2.3 if f[3].room and (np.array(f[3].at((SF.WAY[f[3].style][0] + SF.WAY[f[3].style][1]) / 2 * f[3].w / 5, 0, 0))[[0, 2]] - f[0]) @ np.array([f[1][1], -f[1][0]]) > 0.5 else 2.3)), yawof(f[1]) + 0.2, 1.0, hy(*d_), (1, 1, 1), 0)
r = np.random.default_rng(12); [port_block(b, r) for b in TB if b['dist'] == 'port' and not b.get('special')]
print('lots', len(ALL), 'pois', len(POI), round(time.time() - t0, 1), 's', flush=True)
__import__('fronts').tell(BUILD)
for b in TB:                                             # does any house stand on the pavement?
    for q in b['fp']:
        k = q.difference(b['inner'].buffer(0.05)).area
        if k > 1.5 and b['dist'] not in ('port', 'suburb') and not b.get('special'): print('  over the pavement: %.1f m2 of %.0f, block %d %s at %.0f %.0f' % (k, q.area, b['id'], b['dist'], q.centroid.x, q.centroid.y))
# ------------------------------------------------------------ houses
r = np.random.default_rng(99); [suburb(b, r) for b in TB if b['dist'] == 'suburb' and not b.get('special')]
for b in TB:                                                   # what no garden covers: verges under the expressway and the strip round reserved sites
    if b['dist'] != 'suburb' or b.get('special') or b['inner'].is_empty: continue
    free = b['inner'].difference(shapely.union_all(b['res']).buffer(0.4)) if b['res'] else b['inner']; rest = b['inner'].difference(free.difference(xshadow))
    if b['res']: rest = rest.difference(shapely.union_all(b['res']))
    if rest.area > 0.02: ground(rest.intersection(xshadow), 'dirt', CURB, b['ang']); ground(rest.difference(xshadow), 'grass', CURB, b['ang'])
print('houses', len(HOUSES), round(time.time() - t0, 1), 's', flush=True)
# ------------------------------------------------------------ yard ground
LAY = {'downtown': 'plaza', 'midtown': 'concrete', 'oldquay': 'setts', 'beach': 'plaza', 'northside': 'concrete', 'industrial': 'asphalt_old', 'port': 'asphalt_old', 'suburb': 'grass'}
for b in TB:
    if b['inner'].is_empty or b['dist'] == 'suburb' and not b.get('special'): continue
    cut = [f.buffer(-0.5) for f in b['cut']] + [g_[0] for g_ in b.get('gaps', [])] + b['res'] + [b[k] for k in ('pave', 'pond', 'sand') if k in b]; cut = [WHP] + [f.buffer(-0.5) for f in b['cut']] if b['dist'] == 'port' else cut; rest = b['inner'].difference(shapely.union_all(cut)) if cut else b['inner']; lay = b['layer'] or LAY[b['dist']]; r = np.random.default_rng(b['id'])
    if b['courts'] and lay != 'grass' and b['dist'] in ('midtown', 'northside', 'oldquay'):
        for q in b['courts']:
            if r.random() < 0.6: q = q.buffer(-0.9).intersection(rest); ground(q, 'grass', CURB, b['ang']); rest = rest.difference(q); LAWN.append((q, 0.8)); b['green'] = b.get('green', []) + [q]
    ground(rest, lay, CURB, b['ang'])
    if lay == 'grass': LAWN.append((rest, 0.8))
print('yards', round(time.time() - t0, 1), 's', flush=True)
