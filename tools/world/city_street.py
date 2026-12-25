# ============================================================ street furniture, trees, expressway, countryside, seafront (runs inside city.py)
NZ = LY.NZ; rs = np.random.default_rng(404); SG_ = []                     # stunt ramps
OS, ox0, oz0 = 0.5, -1110.0, -670.0; occ_ = Image.new('L', (int(2330 / OS), int(1750 / OS)), 0); od_ = ImageDraw.Draw(occ_)
def paint_(g, v=1):
    for q in geoms(g): od_.polygon([((x - ox0) / OS, (z - oz0) / OS) for x, z in q.exterior.coords], fill=v); [od_.polygon([((x - ox0) / OS, (z - oz0) / OS) for x, z in h.coords], fill=0) for h in q.interiors]
paint_(R)
for b in blocks: [paint_(f) for f in b['fp']]; [paint_(b[k]) for k in ('pave', 'pond', 'sand') if k in b]; [paint_(g_[0]) for g_ in b.get('gaps', []) if g_[1] != 'vacant']
paint_(ramp); OC = np.array(occ_) > 0
def can(x, z, r=0.5): i, j, k = int((x - ox0) / OS), int((z - oz0) / OS), max(1, int(round(r / OS))); return not OC[max(j - k + 1, 0):j + k, max(i - k + 1, 0):i + k].any()
def mark(x, z, r=0.5): i, j, k = int((x - ox0) / OS), int((z - oz0) / OS), max(1, int(round(r / OS))); OC[max(j - k + 1, 0):j + k, max(i - k + 1, 0):i + k] = True
def put_(kind, p, n, r=0.45, sc=1.0, tint=(1, 1, 1), extra=0.0, force=False, y=None):
    if not force and not can(*p, r): return False
    prop(kind, float(p[0]), float(p[1]), yawof(n), sc, hy(*p) if y is None else y, tint, extra); mark(*p, r + 0.15); return True
WARM_L, COOL_L, SOD = (1.0, 0.78, 0.48), (0.86, 0.93, 1.0), (1.0, 0.62, 0.28)
LAMP = {'downtown': ('lamp_mod', COOL_L), 'midtown': ('lamp_street', WARM_L), 'oldquay': ('lamp_old', WARM_L), 'beach': ('lamp_old', WARM_L), 'northside': ('lamp_street', SOD), 'industrial': ('lamp_street', SOD), 'port': ('lamp_street', SOD), 'suburb': ('lamp_street', WARM_L)}
TREE = {'downtown': ['tree_plane'], 'midtown': ['tree_maple', 'tree_plane'], 'oldquay': ['tree_birch'], 'beach': ['palm', 'palm', 'palm_b'], 'northside': ['tree_plane', 'tree_birch'], 'industrial': [], 'port': [], 'suburb': ['tree_maple', 'tree_birch', 'tree_plane']}
wires = {}; frontpts = []
for _, B in BUILD: frontpts += [tuple(f[:4]) for f in B.get('fronts', [])]
import fronts as SF
DOORS = [(np.array(v.at((SF.WAY[v.style][0] + SF.WAY[v.style][1]) / 2 * v.w / 5, 0, 0))[[0, 2]], v.n) for _, B in BUILD for v in B.get('bays', []) if v.room]      # nothing may stand in front of a door
[mark(*(c_ + n_ * q + np.array([-n_[1], n_[0]]) * u), 1.3) for c_, n_ in DOORS for q in (0.3, 0.75) for u in (-0.4, 0.4)]                       # 3.3 m wide, 2 m deep
def beside(v, c, u, half):                                               # a place along the shop front that leaves the way to the door free
    d = float((np.array(v.at((SF.WAY[v.style][0] + SF.WAY[v.style][1]) / 2 * v.w / 5, 0, 0))[[0, 2]] - c) @ u) if v.room else 0.0; L = [t for t in np.arange(-v.w / 2 + 0.45, v.w / 2 - 0.44, 0.1) if abs(t - d) > 1.0 + half]
    return float(L[rs.integers(len(L))]) if L else None
def wire(p, q, sag, r=0.012, bulbs=0, n=7, mat=None):
    p, q = np.asarray(p, float), np.asarray(q, float); o = cell(*((p + q) / 2)[[0, 2]]); t = np.linspace(0, 1, n); P = p + (q - p) * t[:, None]; P[:, 1] -= sag * 4 * t * (1 - t); M = Mesh(); M.tube(P * (1, 1, 1), r, 3, mat or rk.BLK, False)
    for k in range(bulbs): s_ = (k + 0.5) / bulbs; c = p + (q - p) * s_; c[1] -= sag * 4 * s_ * (1 - s_) + 0.09; M.sphere(0.055, 4, c, mat=SP.GLW)
    V = M.v; M.v = [np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1) for v in V]; put(o.trim, kit_arrays(M), (0, 0, 0))     # points already are in game space
for n, L_ in deg.items():                                                # the places of the traffic lights are taken before anything else is put down
    if not isinstance(n, tuple) or len(L_) < 3 or n not in sig: continue
    for i in L_:
        e = E[i]
        if e['elev'] is None: end = 0 if e['a'] == n else 1; s = trims[(i, end)] + 3.6; p, v = along(e, s if end == 0 else e['len'] - s); v = v if end == 0 else -v; mark(*(p + np.array([v[1], -v[0]]) * (e['hw'] + 0.75)), 1.0)
for e in edges:
    if e['elev'] is not None or not (isinstance(e['a'], tuple) and isinstance(e['b'], tuple)): continue
    L_, ta, tb, hw, cl = e['len'], e['ta'], e['tb'], e['hw'], e['cls']; m_, _ = along(e, L_ / 2); dist = LY.district(*m_); lk, lc = LAMP[dist]; s0, s1 = ta + 3.5, L_ - tb - 3.5; sidew = SWALK[dist]
    if s1 - s0 < 8: continue
    # boulevard island with kerb, grass and trees
    if cl == 'blvd':
        a_, c_ = ta + 5.5, L_ - tb - 5.5
        if c_ - a_ > 8:
            LN = [along(e, s)[0] for s in np.linspace(a_, c_, max(3, int((c_ - a_) / 8)))]; LN_ = sg.LineString(LN); isl = LN_.buffer(1.25, quad_segs=5); ground(isl, 'grass' if dist != 'beach' else 'sand', CURB, 0); LAWN.append((isl, 0.7)) if dist != 'beach' else None; io_ = LN_.buffer(1.47, quad_segs=5); rm_ = io_.difference(isl); ground(rm_, 'granite', CURB); C = np.array(io_.exterior.coords)[::-1]; C = C if not sg.LinearRing(C).is_ccw else C[::-1]; vwall(list(C), lambda x, z: float(H(x, z)) - 0.1, lambda x, z: float(H(x, z)) + CURB, 'granite', 0.95)
            for k, s in enumerate(np.arange(a_ + 3, c_ - 2, 9.5)): p, v = along(e, s); prop(('palm' if dist == 'beach' else 'tree_plane') if k % 2 == 0 else ('lamp_double' if k % 4 == 1 else 'shrub'), *p, yawof(np.array([-v[1], v[0]])), rs.uniform(0.85, 1.1) if k % 2 == 0 else 1.0, hy(*p)); k % 4 == 1 and lights.extend([(*(p + np.array([-v[1], v[0]]) * q * 2.6), 20, lc, 0.95) for q in (-1, 1)])
    n_l = max(1, int(round((s1 - s0) / 31)));
    for q in (-1, 1):
        for k in range(n_l + 1):
            s = s0 + (s1 - s0) * (k + (0.25 if q > 0 else 0.75)) / (n_l + 1) if n_l else L_ / 2; p, v = along(e, s); r_ = np.array([-v[1], v[0]]) * q; c = p + r_ * (hw + 0.62)
            if put_(lk, c, -r_, 0.45): lights.append((*(p + r_ * (hw - 1.6)), 21.0 if cl != 'lane' else 17.0, lc, 0.95))
        # tree pits
        if TREE[dist] and cl != 'blvd' and sidew >= 2.6 and not (dist == 'oldquay' and rs.random() < 0.6):
            gap = {'downtown': 13, 'midtown': 12, 'suburb': 14}.get(dist, 13)
            for s in np.arange(s0 + 4, s1 - 3, gap):
                p, v = along(e, s + rs.uniform(-1, 1)); r_ = np.array([-v[1], v[0]]) * q; c = p + r_ * (hw + 0.95); kd = TREE[dist][rs.integers(len(TREE[dist]))]
                if rs.random() < 0.86 and put_(kd, c, r_, 0.8, rs.uniform(0.55, 0.82) if not kd.startswith('palm') else rs.uniform(0.8, 1.15)): decal('patch', c, v, 1.35, 1.35, (0.42, 0.3, 0.2), 0.95, hy) if dist != 'suburb' else None; dist in ('downtown', 'midtown') and rs.random() < 0.35 and prop('tree_guard', *c, 0, 1.0, hy(*c))
        # small things in the kerb zone
        W_ = {'downtown': [('bin', 5), ('hydrant', 3), ('newsbox', 3), ('planter', 4), ('bikerack', 2), ('ebox', 2), ('bench', 3), ('bollards', 3), ('kiosk', 1), ('postbox', 1)], 'midtown': [('bin', 5), ('hydrant', 3), ('newsbox', 3), ('bikerack', 3), ('ebox', 2), ('postbox', 2), ('trash', 3), ('planter', 2), ('vending', 1), ('boxes', 2), ('scooter', 2)], 'oldquay': [('bin', 4), ('planter', 5), ('bollards', 5), ('bench', 3), ('barrelw', 3), ('crate', 2), ('postbox', 1), ('bikerack', 2), ('trash', 2)], 'beach': [('bin', 4), ('bench', 4), ('planter', 4), ('bikerack', 4), ('vending', 2), ('newsbox', 2), ('surfrack', 2)], 'northside': [('bin', 4), ('trash', 6), ('ebox', 3), ('hydrant', 3), ('mattress', 1), ('boxes', 3), ('trolley', 2), ('vending', 1), ('postbox', 1), ('tyres', 1)], 'industrial': [('trash', 4), ('pallet', 4), ('barrel', 3), ('ebox', 3), ('hydrant', 2), ('cone', 3), ('skip', 1), ('spool', 1), ('barrel_red', 1)], 'port': [('barrel', 2), ('pallet', 2), ('cone', 2), ('ebox', 1), ('barrier', 2)], 'suburb': [('hydrant', 3), ('ebox', 2), ('postbox', 1), ('bin', 1), ('shrub', 2), ('basketball', 1)]}[dist]; ks, wt = [w[0] for w in W_], np.array([w[1] for w in W_], float); wt /= wt.sum()
        for s in np.arange(s0 + 1.5, s1 - 1.5, 6.2 if dist != 'suburb' else 19):
            if rs.random() < 0.62: p, v = along(e, s + rs.uniform(-2, 2)); r_ = np.array([-v[1], v[0]]) * q; kd = str(rs.choice(ks, p=wt)); f = kd in ('bench', 'postbox', 'newsbox', 'vending', 'ebox', 'kiosk'); put_(kd, p + r_ * (hw + (0.72 if kd in ('hydrant', 'bollards', 'postbox') else 1.05)), r_ if f else -r_, 0.6 if kd not in ('kiosk', 'skip') else 1.4, 1.0, (1, 1, 1), int(rs.integers(4)))
        if cl == 'st':
            for s in np.arange(ta + 4.6 + 5, L_ - tb - 4.6 - 11, 6.4):
                p, v = along(e, s + 3.2); r_ = np.array([-v[1], v[0]]) * q
                if rs.random() < {'downtown': 0.6, 'midtown': 0.58, 'northside': 0.55, 'oldquay': 0.45, 'suburb': 0.32, 'industrial': 0.4}.get(dist, 0.45): park(p + r_ * (hw - 1.2), v * q)
                dist in ('downtown', 'midtown') and rs.random() < 0.6 and put_('meter', p + r_ * (hw + 0.45), -r_, 0.3)
        # overhead lines on poorer and leafier streets
        if q > 0 and dist in ('northside', 'industrial', 'suburb', 'port') and cl in ('st', 'lane') and L_ > 40:
            ps = []
            for s in np.linspace(s0 + 2, s1 - 2, max(2, int((s1 - s0) / 34) + 1)):
                p, v = along(e, s); r_ = np.array([-v[1], v[0]]); c = p + r_ * (hw + 1.25)
                for t in (0, 1.6, -1.6, 3): 
                    if can(*(c + v * t), 0.4): put_('pole_util', c + v * t, v, 0.4); ps.append((c + v * t, r_)); break
            for (a_, ra), (c_, rb) in zip(ps, ps[1:]):
                for u, y_ in ((-0.95, 8.35), (0.0, 8.5), (0.95, 8.35), (0.12, 6.7)): A_, C_ = a_ + ra * u, c_ + rb * u; wire((A_[0], hy(*a_) + y_, A_[1]), (C_[0], hy(*c_) + y_, C_[1]), 0.55 if y_ > 7 else 0.8, 0.014 if y_ > 7 else 0.024, n=6)
        # bus shelters
        if cl in ('ave', 'blvd') and L_ > 75 and rs.random() < 0.3: p, v = along(e, L_ * 0.5 + q * L_ * 0.16); r_ = np.array([-v[1], v[0]]) * q; put_('bus_shelter', p + r_ * (hw + 2.0), -r_, 1.7) and (prop('sign_bus', *(p + r_ * (hw + 0.6) + v * 2.8), yawof(v * q), 1, hy(*p)), poi('bus', e['name'], (*(p + r_ * (hw + 1.1)),)[:1] + (hy(*p), (p + r_ * (hw + 1.1))[1]), yawof(-r_)))
    # strings of bulbs across the old lanes
    if dist == 'oldquay' and cl == 'st':
        for s in np.arange(s0 + 6, s1 - 4, 17.0): p, v = along(e, s); r_ = np.array([-v[1], v[0]]); w_ = hw + sidew + 0.1; a_, c_ = p - r_ * w_, p + r_ * w_; y_ = hy(*p) + 5.6; (not can(*(a_ - r_ * 1.2), 0.5) and not can(*(c_ + r_ * 1.2), 0.5)) and wire((a_[0], y_ + rs.uniform(-0.3, 0.3), a_[1]), (c_[0], y_ + rs.uniform(-0.3, 0.3), c_[1]), 0.55, 0.012, bulbs=9, n=9)
# junctions: signals, stop signs, street names, corner bollards
for n, L_ in deg.items():
    if not isinstance(n, tuple) or len(L_) < 3: continue
    for i in L_:
        e = E[i]
        if e['elev'] is not None: continue
        end = 0 if e['a'] == n else 1; t = trims[(i, end)]; s = t + 3.6; p, v = along(e, s if end == 0 else e['len'] - s); v = v if end == 0 else -v; rh = np.array([v[1], -v[0]]); c = p + rh * (e['hw'] + 0.75); ax_ = 0 if abs(v[1]) > abs(v[0]) else 1
        if n in sig: k_ = 'signal_long' if e['cls'] in ('ave', 'blvd') else 'signal'; prop(k_, *c, yawof(v), 1.0, hy(*c), (1, 1, 1), sig[n] + 100 * ax_); mark(*c, 0.6)
        elif e['cls'] in ('st', 'lane') and len(L_) >= 3: put_('sign_stop', c, v, 0.3); 
        if ax_ == 0 and rs.random() < 0.5: c2 = p - rh * (e['hw'] + 0.9) - v * 1.4; put_('sign_street', c2, v, 0.35, 1.0, (1, 1, 1), int(rs.integers(8)))
        if e['cls'] in ('ave', 'blvd') and end == 0 and rs.random() < 0.4: p2, v2 = along(e, min(t + 26, e['len'] / 2)); r2 = np.array([-v2[1], v2[0]]); put_(['sign_limit', 'sign_nopark'][rs.integers(2)], p2 + r2 * (e['hw'] + 0.55), -v2, 0.3)
# shop fronts and doorways: cafe tables, a-boards, plants, sacks
for c, n, s_, v_ in frontpts:
    if rs.random() < 0.55: continue
    u = np.array([n[1], -n[0]]); k = rs.random(); food = s_ in ('shop00', 'shop02', 'shop03', 'shop06', 'shop17', 'shop20', 'shop30', 'shop31', 'shop32', 'shop33', 'shop35', 'shop36')
    kd, out_, half, r_ = ('cafe', 1.5, 0.75, 0.75) if food else ('aboard', 1.0, 0.35, 0.45) if s_ and k < 0.3 else ('crate_fruit', 0.7, 0.45, 0.45) if s_ and k < 0.42 else ('potplant', 0.5, 0.2, 0.3) if s_ is None and k < 0.7 else (['trash', 'boxes', 'milkcrate'][rs.integers(3)], 0.6, 0.35, 0.4)
    if k >= 0.85 and not food: continue
    if kd == 'potplant': [put_('potplant', c + n * 0.5 + u * e_, n, 0.3, rs.uniform(0.8, 1.2)) for e_ in (-1.35, 1.35)]; continue
    e_ = beside(v_, c, u, half)
    if e_ is None: continue
    put_(kd, c + n * out_ + u * e_, n, r_, 1.0, CANVAS[rs.integers(6)] if food else (1, 1, 1), 0.0 if kd in ('cafe', 'crate_fruit') else int(rs.integers(4)))
# courtyards and back lanes
for b in blocks:
    r = np.random.default_rng(b['id'] + 50); gr_ = b.get('green', [])
    for q in b['courts']:
        A_ = q.area; green = any(q.intersection(g_).area > A_ * 0.4 for g_ in gr_); x0, z0, x1, z1 = q.bounds; inn = q.buffer(-1.2); shapely.prepare(inn); wants = (['tree_maple', 'tree_birch', 'tree_plane'] * int(A_ / 260 + 1) + ['bench', 'washing', 'swing', 'veg', 'shrub', 'shrub', 'shrub', 'flowers', 'flowers', 'bbq', 'patio', 'lamp_park']) if green else (['dumpster', 'dumpster', 'trash', 'trash', 'trash', 'pallets', 'boxes', 'crate', 'ebox', 'barrel', 'trolley', 'milkcrate', 'mattress', 'cone', 'lamp_street'] + ['tree_birch'] * int(A_ / 700) + ['car'] * int(A_ / 90))
        for k_ in wants:
            for _ in range(8):
                p = np.array([r.uniform(x0, x1), r.uniform(z0, z1)])
                if not inn.contains(sg.Point(p)): continue
                a_ = -b['ang'] + r.integers(4) * math.pi / 2; n = np.array([math.sin(a_), math.cos(a_)]); rad = {'car': 2.6}.get(k_, 2.2 if k_.startswith('tree') else 1.1)
                if not can(*p, rad): continue
                if k_ == 'car': park(p, n); mark(*p, rad)
                else: put_(k_, p, n, rad, r.uniform(0.55, 0.85) if k_.startswith('tree') else 1.0, (1, 1, 1), int(r.integers(4))); k_.startswith('lamp') and lights.append((*p, 11, WARM_L, 0.7))
                break
# park planting
g = parkP; x0, z0, x1, z1 = g.bounds; got = []; r = np.random.default_rng(8); near_ = shapely.union_all([pathP.buffer(1.4), pond.buffer(2.0), b['sand'] if 'sand' in b else sg.Point(0, 0)] + [f.buffer(1) for bb in blocks if bb.get('special') == 'park' for f in bb['fp']]); shapely.prepare(near_)
for _ in range(1500):
    p = np.array([r.uniform(x0 + 2, x1 - 2), r.uniform(z0 + 2, z1 - 2)]); pt = sg.Point(p)
    if len(got) < 120 and g.buffer(-1.5).contains(pt) and not near_.contains(pt) and all(np.hypot(*(p - q)) > 6.2 for q in got) and NZ.fbm(p[0] / 40, p[1] / 40, 3) > -0.12: got.append(p); prop(['tree_oak', 'tree_maple', 'tree_plane', 'tree_birch', 'tree_oak'][r.integers(5)], *p, r.uniform(0, 6.28), r.uniform(0.7, 1.15), hy(*p))
for i in range(70): a_ = pond.buffer(0.9).exterior.interpolate(i / 70, normalized=True); r.random() < 0.7 and prop(['reeds', 'reeds', 'rock_s', 'shrub'][r.integers(4)], a_.x + r.normal(0, 0.3), a_.y + r.normal(0, 0.3), r.uniform(0, 6.28), r.uniform(0.7, 1.2), hy(a_.x, a_.y) - 0.1)
s_ = np.array(lp(0, -0.12)); [prop('flowerbed', *(s_ + 8.2 * np.array([math.cos(a_), math.sin(a_)])), math.atan2(math.cos(a_), math.sin(a_)), 1.0, hy(*s_)) for a_ in np.arange(0.35, 6.2, 0.62)]
for u in np.arange(0, g.exterior.length, 2.0): a_ = g.buffer(-0.6).exterior.interpolate(u); not pathP.buffer(1.2).contains(a_) and prop('hedge', a_.x, a_.y, math.atan2(*(lambda t: (t[1], -t[0]))(np.subtract(g.buffer(-0.6).exterior.interpolate(u + 0.5).coords[0], a_.coords[0]))), 1.0, hy(a_.x, a_.y))
# ------------------------------------------------------------ expressway
con = Mat('#99958c', 0.88, 0, 'concrete'); n = len(XP); DV = np.gradient(XP, axis=0); DV /= np.hypot(*DV.T)[:, None]; NV = np.stack([-DV[:, 1], DV[:, 0]], -1); DY = np.array([float(H(*XP[i])) + XL[i] for i in range(n)]); kk = 1 / KIT_M[con.layer]
WALLH = np.where((np.arange(n) >= 5) & (np.arange(n) <= n - 6), 0.95, 0.05)
for i in range(n - 1):
    a, c = XP[i], XP[i + 1]; o = cell(*(a + c) / 2); w = XH; ya, yc = DY[i], DY[i + 1]; l = np.hypot(*(c - a)); A0, A1, C0, C1 = a - NV[i] * w, a + NV[i] * w, c - NV[i + 1] * w, c + NV[i + 1] * w; k5 = 1 / 5; low = min(XL[i], XL[i + 1]) < 4.7
    if i == 0: A0, A1 = A0 - DV[0] * 0.5, A1 - DV[0] * 0.5          # a little under the street at both ends, so that no slit is left
    if i == n - 2: C0, C1 = C0 + DV[-1] * 0.5, C1 + DV[-1] * 0.5
    Pq = [(A0[0], ya, A0[1]), (A1[0], ya, A1[1]), (C1[0], yc, C1[1]), (C0[0], yc, C0[1])]; o.ground.quad(*Pq, (0, 1, 0), [(0, i * 8 * k5), (2 * w * k5, i * 8 * k5), (2 * w * k5, (i + 1) * 8 * k5), (0, (i + 1) * 8 * k5)], (0, 0), (0.95, 0.95, 0.95, 1)); o.solid(Pq, (0, 1, 0))
    ha, hb = WALLH[i], WALLH[i + 1]                                 # height of the walls: they slope up from nothing where the junction ends
    for sgn, P0, P1 in ((-1, A0, C0), (1, A1, C1)):
        nn = NV[i] * sgn; q0, q1 = P0 + nn * 0.45, P1 + nn * 0.45; prof = [(P0 - nn * 0.05, P1 - nn * 0.05, 0.0, 0.0), (P0 + nn * 0.16, P1 + nn * 0.16, ha, hb), (q0, q1, ha, hb), (q0, q1, *((-1.25, -1.25) if not low else (None, None)))]
        for (u0, u1, h0, k0), (v0_, v1_, h1, k1) in zip(prof, prof[1:]):
            y00, y01 = ya + h0, yc + k0; y10, y11 = (ya + h1, yc + k1) if h1 is not None else (float(H(*v0_)) - 1.0, float(H(*v1_)) - 1.0); V_ = [(u0[0], y00, u0[1]), (u1[0], y01, u1[1]), (v1_[0], y11, v1_[1]), (v0_[0], y10, v0_[1])]
            top = h1 is not None and h0 == h1 and h1 > 0; N_ = np.array([-nn[0], 0.3, -nn[1]]) if h0 == 0 else ((0, 1, 0) if top else np.array([nn[0], 0, nn[1]])); N_ = np.asarray(N_, float); N_ /= np.linalg.norm(N_); hh_ = 0.3 if top else max(abs(y10 - y00), abs(y11 - y01)); o.trim.quad(*V_, N_, [(i * 8 * kk, 0), ((i + 1) * 8 * kk, 0), ((i + 1) * 8 * kk, hh_ * kk), (i * 8 * kk, hh_ * kk)], (con.layer, con.rough), (*con.col, 0.95)); o.solid(V_, N_)
    if max(ha, hb) > 0.1:                                           # the barrier in the middle: wide foot, slanting sides
        fa, fb = ha / 0.95, hb / 0.95; pr_ = [(-0.31, -0.05), (-0.31, 0.08), (-0.17, 0.33), (-0.09, 0.95), (0.09, 0.95), (0.17, 0.33), (0.31, 0.08), (0.31, -0.05)]
        for (u0, h0), (u1, h1) in zip(pr_, pr_[1:]):
            f0, f1 = (fa if h0 > 0 else 1, fb if h0 > 0 else 1), (fa if h1 > 0 else 1, fb if h1 > 0 else 1); t0_, t1_ = np.array([u1 - u0, h1 - h0]), 0; m_ = np.array([-t0_[1], t0_[0]]) / np.hypot(*t0_); N_ = (NV[i][0] * m_[0], m_[1], NV[i][1] * m_[0])
            V_ = [(a[0] + NV[i][0] * u0, ya + h0 * f0[0], a[1] + NV[i][1] * u0), (c[0] + NV[i + 1][0] * u0, yc + h0 * f0[1], c[1] + NV[i + 1][1] * u0), (c[0] + NV[i + 1][0] * u1, yc + h1 * f1[1], c[1] + NV[i + 1][1] * u1), (a[0] + NV[i][0] * u1, ya + h1 * f1[0], a[1] + NV[i][1] * u1)]
            l0 = float(np.hypot(*t0_)); o.trim.quad(*V_, N_, [(i * 8 * kk, 0), ((i + 1) * 8 * kk, 0), ((i + 1) * 8 * kk, l0 * kk), (i * 8 * kk, l0 * kk)], (con.layer, con.rough), (*con.col, 0.75 if h1 < 0.1 or h0 < 0.1 else 0.95))
        for sgn in (-1, 1): w0, w1 = a + NV[i] * 0.22 * sgn, c + NV[i + 1] * 0.22 * sgn; o.solid([(w0[0], ya - 0.1, w0[1]), (w1[0], yc - 0.1, w1[1]), (w1[0], yc + hb, w1[1]), (w0[0], ya + ha, w0[1])], (NV[i][0] * sgn, 0, NV[i][1] * sgn))
        w0, w1, w2, w3 = a - NV[i] * 0.22, c - NV[i + 1] * 0.22, c + NV[i + 1] * 0.22, a + NV[i] * 0.22; o.solid([(w0[0], ya + ha, w0[1]), (w1[0], yc + hb, w1[1]), (w2[0], yc + hb, w2[1]), (w3[0], ya + ha, w3[1])], (0, 1, 0))
    if not low:
        ug = 1.25; B_ = [(A0[0] - NV[i][0] * 0.45, ya - ug, A0[1] - NV[i][1] * 0.45), (A1[0] + NV[i][0] * 0.45, ya - ug, A1[1] + NV[i][1] * 0.45), (C1[0] + NV[i + 1][0] * 0.45, yc - ug, C1[1] + NV[i + 1][1] * 0.45), (C0[0] - NV[i + 1][0] * 0.45, yc - ug, C0[1] - NV[i + 1][1] * 0.45)]; o.trim.quad(*B_, (0, -1, 0), [(0, 0), (20 * kk, 0), (20 * kk, 8 * kk), (0, 8 * kk)], (con.layer, con.rough), (*con.col, 0.55)); o.solid(B_, (0, -1, 0))
for s in np.arange(120, XP.shape[0] * 8 - 120, 30.0):
    i = int(s / 8)
    if XL[i] < 4.7: continue
    for ds in (0, 1, -1, 2, -2):
        c = XP[i + ds]; nn = NV[i + ds]; legs = [c + nn * q for q in (-5.4, 5.4)]
        if any(is_road(*(l_ + t_)) for l_ in legs for t_ in (np.array([1.1, 0]), np.array([-1.1, 0]), np.array([0, 1.1]), np.array([0, -1.1]))): continue
        o = cell(*c); y1 = DY[i + ds] - 1.25; yw = math.atan2(-nn[1], nn[0]); M = Mesh(); M.box((-8.6, -0.85, -1.3), (8.6, 0.85, 0.0), 0, con); put(o.trim, kit_arrays(M), (c[0], y1, c[1]), yw)
        for l_ in legs: y0 = float(H(*l_)) - 0.6; M = Mesh(); M.lathe([(0.85, y0 - y1 + 1.3), (0.85, 0)], 12, mat=con, caps=False); put(o.trim, kit_arrays(M), (l_[0], y1 - 1.3, l_[1]), 0); o.cbox((l_[0], (y0 + y1) / 2, l_[1]), (0.75, (y1 - y0) / 2, 0.75)); mark(*l_, 1.2)
        break
for k, s in enumerate(np.arange(60, n * 8 - 60, 38.0)): i = min(int(s / 8), n - 2); prop('lamp_double', *XP[i], yawof(NV[i]), 1.0, DY[i] + 0.9); lights.extend([(*(XP[i] + NV[i] * q * 4), 15, SOD, 0.7) for q in (-1, 1)])
for i, tx in ((30, 0), (75, 1), (130, 2), (190, 3)):
    if i < n - 2: o = cell(*XP[i]); M = Mesh(); [M.box((q - 0.2, -0.2, 0), (q + 0.2, 0.2, 7.2), 0, SP.ST) for q in (-XH - 0.2, XH + 0.2)]; M.box((-XH - 0.2, -0.25, 6.5), (XH + 0.2, 0.25, 6.8), 0, SP.ST); M.box((-XH - 0.2, -0.25, 5.7), (XH + 0.2, 0.25, 5.9), 0, SP.ST); [M.box((q - 2.9, -0.36, 5.3), (q + 2.9, -0.26, 7.5), 0, Mat('#0f5a45', 0.5, 0, 'paintworn')) for q in (-4.8, 4.8)]; yw = yawof(DV[i]); put(o.trim, kit_arrays(M), (XP[i][0], DY[i], XP[i][1]), yw); R3 = np.array([math.cos(yw), 0, -math.sin(yw)]); [atlas(o.atlas, f'street{(tx * 2 + j) % 8}', np.array([XP[i][0], DY[i] + 6.4, XP[i][1]]) + R3 * q + np.array([DV[i][0], 0, DV[i][1]]) * 0.38, R3, (0, 1, 0), 5.2, 1.3, 0.35) for j, q in enumerate((-4.8, 4.8))]
print('streets', round(time.time() - t0, 1), 's', flush=True)
# ------------------------------------------------------------ seafront: pier, sand, lighthouse
PX = float(wp(-150, 700)[0]); zs = np.linspace(700, 760, 121); PZ = next(float(z) for z in zs if not zone.contains(sg.Point(PX, z))) - 0.4; py_ = hy(PX, PZ - 1.5); pr_ = SP.pier(cell, PX, PZ, PZ + 205, py_, H); poi('pier', 'Strand Pier', (PX, py_, PZ + 20), math.pi, end=[PX, py_, PZ + 190], wheel=[round(float(v), 2) for v in pr_['wheel']])
for k, z_ in enumerate(np.arange(PZ + 8, PZ + 200, 13.0)): [prop('lamp_old' if (k + (q > 0)) % 2 else 'bench', PX + q * 8.1, z_, yawof((-q, 0)), 1.0, py_) for q in (-1, 1)]; lights.append((PX, z_, 10, WARM_L, 0.8))
[prop('telescope', PX + q, PZ + 203.6, 0.0, 1.0, py_) for q in (-16, -6, 6, 16)]; [prop('stall', PX + q, PZ + 172 + w_, yawof((-np.sign(q), 0)), 1.0, py_, c_, 0) for q, w_, c_ in ((-17, 0, CANVAS[0]), (-17, 14, CANVAS[1]), (17, 8, CANVAS[4]))]
prom = [np.array(p) for g_ in geoms(zone) for p in LY.resample(np.array([q for q in g_.exterior.coords if q[1] > 640 and -610 < q[0] < 940]), 2.4)] if True else []
for a, c in zip(prom, prom[1:]):
    l = np.hypot(*(c - a)); m_ = (a + c) / 2
    if l > 4 or m_[1] < 660: continue
    d = (c - a) / l; nn = np.array([d[1], -d[0]]); nn = nn if nn[1] > 0 else -nn; opening = int((m_[0] + 700) // 42) % 3 == 0 and (m_[0] + 700) % 42 < 7
    if abs(m_[0] - PX) > 9.5 and not opening: prop('rail_prom', *(m_ - nn * 0.25), yawof(nn), 1.0, hy(*(m_ - nn * 0.5)))
    if opening and (m_[0] + 700) % 42 < 2.5:                # steps down to the sand
        o = cell(*m_); y1 = hy(*(m_ - nn * 0.5)); y0 = float(H(*(m_ + nn * 4.5))); ns = max(2, int(math.ceil((y1 - y0) / 0.17))); M = Mesh(); [M.box((-2.8, -0.34 * (i + 1), -(i + 1) * 0.17 - 0.9), (2.8, -0.34 * i, -(i + 0) * 0.17 - (0.17 if i else 0.0)), 0, con, skip='zY') for i in range(ns)]; mm_ = m_ + d * 2.2; put(o.trim, kit_arrays(M), (mm_[0], y1, mm_[1]), yawof(nn)); q = [mm_ - d * 2.8, mm_ + d * 2.8, mm_ + d * 2.8 + nn * 0.34 * ns, mm_ - d * 2.8 + nn * 0.34 * ns]; o.solid([(q[0][0], y1, q[0][1]), (q[1][0], y1, q[1][1]), (q[2][0], y0 - 0.1, q[2][1]), (q[3][0], y0 - 0.1, q[3][1])], (0, 1, 0))
r = np.random.default_rng(66)
def sandy(x, z): y = float(H(x, z)); return 0.7 < y < 3.0 and land.contains(sg.Point(x, z)) and not zone.buffer(3).contains(sg.Point(x, z)) and abs(x - PX) > 14
UC = SUNNED
for _ in range(4200):
    p = np.array([r.uniform(-560, 1250), r.uniform(690, 1000)])
    if _ > 1500 and not float(H(*p)) < 1.9: continue               # the crowd settles near the water
    if sandy(*p) and can(*p, 2.0) if p[1] < 1070 and p[0] < 1210 else sandy(*p):
        k = r.random(); y = float(H(*p)); t_ = UC[r.integers(6)]
        if k < 0.42 and NZ.fbm(p[0] / 90, p[1] / 90, 2) > -0.1: prop('umbrella', *p, r.uniform(0, 6.28), 1.0, y, t_); a_ = r.uniform(0, 6.28); [prop('lounger' if r.random() < 0.5 else 'towel', p[0] + math.cos(a_) * q, p[1] + math.sin(a_) * q, a_ + r.normal(0, 0.1), 1.0, float(H(p[0] + math.cos(a_) * q, p[1] + math.sin(a_) * q)), UC[r.integers(6)]) for q in (-1.1, 1.1)]; mark(*p, 2.0) if p[0] < 1200 else None
        elif k < 0.5: prop(['cooler', 'beachball', 'surfboard', 'sandcastle', 'driftwood', 'driftwood'][r.integers(6)], *p, r.uniform(0, 6.28), 1.0, y, t_)
        elif k < 0.53: prop('dinghy', *p, r.uniform(0, 6.28), 1.0, y, t_)
        elif k < 0.6 and float(H(*p)) > 2.0: prop(['palm', 'palm_b'][r.integers(2)], *p, r.uniform(0, 6.28), r.uniform(0.8, 1.25), y - 0.05)
        elif k < 0.7: prop(['dune', 'rock_s'][int(r.random() < 0.15)], *p, r.uniform(0, 6.28), r.uniform(0.7, 1.3), y - 0.03)
for x in np.arange(-420, 1150, 190): z = next((z for z in np.arange(690, 1000, 2.0) if sandy(x, z) and float(H(x, z)) < 2.1), None); z and (prop('lifeguard', x, z, 0.0, 1.0, float(H(x, z))), prop('net_volley', x + 40, z - 6, r.uniform(-0.2, 0.2), 1.0, float(H(x + 40, z - 6))) if sandy(x + 40, z - 6) else None)
x, z, y = PADS['light']; SP.lighthouse(cell(x, z), x, z, y); poi('light', 'Calder Point Light', (x, y, z - 8), 0); lights.append((x, z - 6, 12, WARM_L, 0.8))
# ------------------------------------------------------------ countryside
x, z, y = PADS['lookout']; SP.radiomast(cell(x, z), x, z, y); poi('lookout', 'Beacon Lookout', (x - 14, float(H(x - 14, z + 8)), z + 8), 0); rail_c = [(x + math.cos(a_) * 19, z + math.sin(a_) * 19) for a_ in np.linspace(0.1, 2.9, 22)]
for a, c in zip(rail_c, rail_c[1:]): m_ = (np.array(a) + c) / 2; prop('rail_prom', *m_, yawof(m_ - np.array([x, z])), 1.0, float(H(*m_)))
[prop(k_, x + u, z + v, a_, 1.0, float(H(x + u, z + v))) for k_, u, v, a_ in (('bench', -4, 13, 0), ('bench', 4, 13.4, 0), ('telescope', 0, 16.5, 0), ('telescope', 9, 14, 0.4), ('bin', -8, 11, 0), ('picnic', -10, 3, 0.6), ('sign_info', -6, 15.5, 0))]
x, z, y = PADS['farm']; o = cell(x, z); r = np.random.default_rng(21); FR = house(o, np.array([x - 12.0, z - 16.0]), 0.3, 13.5, 8.8, H, r); HOUSES.append((float(FR['door'][0]), float(H(*FR['door'])), float(FR['door'][1]), 0.3)); SP.barn(o, (x + 16, z - 8), y, 0.15); SP.silo(o, x + 31, z - 20, y); SP.silo(o, x + 37.5, z - 18, y, 9.0); SP.windpump(o, x - 26, z + 14, y); poi('farm', 'Harrow Farm', (x + 4, y, z + 10), 0, barn=[x + 16, y, z - 5])
[prop(k_, x + u, z + v, a_, 1.0, float(H(x + u, z + v))) for k_, u, v, a_ in (('tractor', 6, 2, 0.8), ('haybale', 22, 6, 0.2), ('haybale', 24, 8, 1.4), ('haybale', 20, 9, 2.2), ('trough', -4, 14, 0), ('crate', 10, -6, 0.3), ('barrel', 11.4, -6.4, 0), ('barrel_red', 12.6, -5.8, 0), ('pallets', 28, -2, 0.2), ('washing', -24, -8, 0.4), ('veg', -22, -18, 0.3), ('scarecrow', -40, 34, 0), ('tyres', 27, 1.5, 0))]; park((x + 1, z + 4), (0.6, 0.8), 'pickup')
FIELDS = []
for cx, cz, w_, h_, a_, kd in ((-470, -1010, 74, 46, 0.25, 'corn'), (-600, -985, 60, 50, -0.1, 'wheat'), (-430, -880, 56, 40, 0.5, 'cabbage'), (-585, -890, 58, 38, 0.1, 'corn'), (-90, -760, 60, 60, 0.05, 'orchard'), (-115, -900, 60, 70, 0.2, 'orchard')):
    F = af.rotate(sg.box(cx - w_ / 2, cz - h_ / 2, cx + w_ / 2, cz + h_ / 2), a_, use_radians=True).difference(rural.buffer(5)); F = biggest(F); FIELDS.append((F, kd, a_)); C = F.exterior
    for u in np.arange(0, C.length - 2.4, 2.4): p, q = np.array(C.interpolate(u + 1.2).coords[0]), np.array(C.interpolate(u + 1.7).coords[0]); d = (q - p) / 0.5; 6 < u % 90 and prop('fence_post', *p, yawof((d[1], -d[0])), 1.0, float(H(*p)))
    for u in np.arange(-w_ / 2 + 2, w_ / 2 - 1, 7.0 if kd == 'orchard' else 2.4):
        for v in np.arange(-h_ / 2 + 2, h_ / 2 - 1, 7.0 if kd == 'orchard' else 2.0): p = np.array([cx + u * math.cos(a_) - v * math.sin(a_), cz + u * math.sin(a_) + v * math.cos(a_)]); F.buffer(-1).contains(sg.Point(p)) and prop({'orchard': 'tree_apple', 'corn': 'corn', 'wheat': 'wheat', 'cabbage': 'cabbage'}[kd], *p, a_ if kd != 'orchard' else r.uniform(0, 6.28), r.uniform(0.85, 1.1), float(H(*p)) - 0.03)
x, z, y = PADS['quarry']; SP.quarry(cell(x, z), x, z, y, r); poi('quarry', 'Ridge Quarry', (x - 8, y, z - 16), 0); [prop(k_, x + u, z + v, a_, 1.0, float(H(x + u, z + v))) for k_, u, v, a_ in (('barrel_red', -14, -18, 0), ('barrel_red', -13, -17.2, 0), ('barrel', -15.2, -17, 0), ('pallets', 6, -26, 0.4), ('cone', -20, -26, 0), ('cone', -17, -27, 0), ('barrier', -23, -25, 0.3), ('skip', 26, -20, 1), ('portaloo', 30, -14, 1), ('cement', 9, -24, 0), ('pipes', 14, -30, 0.2), ('spool', -26, -10, 0), ('rubble', -4, 10, 0), ('rubble', 2, -4, 0), ('rock_l', -34, 20, 0), ('rock_l', 34, 24, 1), ('rock_s', -30, 2, 1))]; park((x + 4, z - 34), (1, 0.2), 'truck'); park((x - 12, z - 34), (1, 0.1), 'pickup')
RUR = [e for e in edges if e['cls'] == 'rural']; rb_ = rural.buffer(3.2); shapely.prepare(rb_); zb_ = zone.buffer(5); shapely.prepare(zb_)
for e in RUR:
    L_ = float(np.hypot(*np.diff(e['pts'], axis=0).T).sum())
    for s in np.arange(6, L_ - 4, 4.0):
        p, v = along(e, s); r_ = np.array([-v[1], v[0]])
        if zone.contains(sg.Point(p)): continue
        for q in (-1, 1):
            c = p + r_ * q * (e['hw'] + 1.0); h0, h1 = float(H(*c)), float(H(*(p + r_ * q * (e['hw'] + 11)))); (h0 - h1 > 2.6 and not rural.buffer(0.4).contains(sg.Point(c))) and prop('guardrail', *c, yawof(-r_ * q), 1.0, h0 - 0.05)
        if int(s / 4) % 12 == 0: q = 1 if int(s / 48) % 2 else -1; c = p + r_ * q * (e['hw'] + 1.6); not rural.buffer(0.6).contains(sg.Point(c)) and prop('marker_post', *c, yawof(-v * q), 1.0, float(H(*c)))
    for s in np.arange(60, L_ - 60, 34.0):
        p, v = along(e, s); p2, v2 = along(e, s + 26)
        if abs(v[0] * v2[1] - v[1] * v2[0]) > 0.5: r_ = np.array([-v[1], v[0]]); c = p + r_ * (e['hw'] + 1.5); prop('sign_bend', *c, yawof(-v), 1.0, float(H(*c)))
    nn_ = max(2, int(L_ / 38)); ps = []
    if e['name'] in ('Orchard Road', 'Lighthouse Road', 'Ridge Road'):
        for s in np.linspace(12, L_ - 12, nn_): p, v = along(e, s); r_ = np.array([-v[1], v[0]]); c = p + r_ * (e['hw'] + 4.5); (zone.contains(sg.Point(c)) or rural.buffer(1).contains(sg.Point(c))) or (prop('pole_util', *c, yawof(v), 1.0, float(H(*c))), ps.append((c, r_)))
        for (a_, ra), (c_, rb) in zip(ps, ps[1:]):
            if np.hypot(*(a_ - c_)) < 60: [wire(((a_ + ra * u)[0], float(H(*a_)) + 8.4, (a_ + ra * u)[1]), ((c_ + rb * u)[0], float(H(*c_)) + 8.4, (c_ + rb * u)[1]), 0.8, 0.014, n=6) for u in (-0.95, 0.0, 0.95)]
fl_ = shapely.union_all([f[0].buffer(4) for f in FIELDS] + [sg.Point(v[0], v[1]).buffer({'farm': 46, 'quarry': 58, 'light': 24, 'lookout': 27}[k]) for k, v in PADS.items()]); shapely.prepare(fl_); G_ = 7.5; ax_ = np.arange(-HALF + 5, HALF - 5, G_); X, Z = np.meshgrid(ax_, ax_); X = X.ravel() + r.uniform(-3, 3, X.size); Z = Z.ravel() + r.uniform(-3, 3, Z.size); Y = H(X, Z); e_ = 3.0; sl = np.hypot(H(X + e_, Z) - H(X - e_, Z), H(X, Z + e_) - H(X, Z - e_)) / (2 * e_); den = NZ.fbm(X / 170 + 9, Z / 170 - 4, 4); ok = (Y > 3.4) & shapely.contains_xy(land, X, Z) & ~shapely.contains_xy(zb_, X, Z) & ~shapely.contains_xy(rb_, X, Z) & ~shapely.contains_xy(fl_, X, Z) & (Z < 600) | (X > 1150) & (Z > 400) & (Y > 4.5) & ~shapely.contains_xy(rb_, X, Z) & ~shapely.contains_xy(fl_, X, Z) & ~shapely.contains_xy(zb_, X, Z) & shapely.contains_xy(land, X, Z)
forest = ok & (sl < 0.75) & (den > 0.02) & (r.random(X.size) < np.clip(0.25 + 1.9 * den, 0, 0.8)); lone = ok & ~forest & (sl < 0.6) & (r.random(X.size) < 0.018); bush = ok & (sl < 0.9) & (r.random(X.size) < 0.075); rocks = ok & (sl > 0.42) & (r.random(X.size) < np.clip((sl - 0.4) * 0.35, 0, 0.16))
for x, z, y in zip(X[forest | lone], Z[forest | lone], Y[forest | lone]): hi = y + 26 * float(NZ(x / 60, z / 60)); kd = ['tree_pine', 'tree_pine', 'tree_spruce'][r.integers(3)] if hi > 72 else ['tree_oak', 'tree_maple', 'tree_birch', 'tree_oak', 'tree_pine'][r.integers(5)]; prop(kd, x, z, r.uniform(0, 6.28), r.uniform(0.75, 1.35), y - 0.12)
for x, z, y in zip(X[bush], Z[bush], Y[bush]): prop(['shrub', 'shrub', 'fern', 'heather'][r.integers(4)], x + r.uniform(-2, 2), z + r.uniform(-2, 2), r.uniform(0, 6.28), r.uniform(0.8, 1.6), None)
for x, z, y in zip(X[rocks], Z[rocks], Y[rocks]): prop(['rock_l', 'rock_s', 'rock_s'][r.integers(3)], x, z, r.uniform(0, 6.28), r.uniform(0.6, 1.7), y - 0.2)
cg = land.boundary.intersection(sg.box(-HALF, -HALF, HALF, HALF)); cg = max(getattr(cg, 'geoms', [cg]), key=lambda t: t.length)
hard_ = shapely.union_all([b['poly'].buffer(1.2) for b in blocks if b['dist'] in ('port', 'industrial')])
for s in np.arange(0, cg.length, 5.0): p = cg.interpolate(s); (p.y < -620 or p.x > 1230) and r.random() < 0.7 and prop(['rock_l', 'rock_s'][r.integers(2)], p.x + r.normal(0, 3), p.y + r.normal(0, 3), r.uniform(0, 6.28), r.uniform(0.9, 2.4), None)
for s in np.arange(0, cg.length, 1.7):                    # rock armour along the harbour, wherever there is no quay wall
    p = cg.interpolate(s)
    if p.x < -870 and p.y < 470 and hard_.distance(p) > 0.5: q_ = (p.x + r.normal(0, 2.2), p.y + r.normal(0, 2.2)); hard_.contains(sg.Point(q_)) or prop(['rock_l', 'rock_l', 'rock_s'][r.integers(3)], *q_, r.uniform(0, 6.28), r.uniform(0.6, 1.5), None)
# ------------------------------------------------------------ glass floats and ramps
FLOATS = [(PX + 19, py_, PZ + 201), (PADS['light'][0] + 9, None, PADS['light'][1] + 8), (PADS['lookout'][0] + 5, None, PADS['lookout'][1] - 12), (PADS['farm'][0] + 34, None, PADS['farm'][1] - 25), (PADS['quarry'][0] + 18, None, PADS['quarry'][1] + 34), tuple(float(v) for v in (cs.w(-9, 5, 18.05))), tuple(float(v) for v in shp['float']), tuple(float(v) for v in MADE['wh']['office']), (float(lp(-0.5, -0.02)[0]), hy(*lp(-0.5, -0.02)) + 0.62, float(lp(-0.5, -0.02)[1]) + 1.5), (-1048.0, None, -560.0), (1360.0, None, 960.0), (-700.0, None, -840.0), (505.0, None, -1330.0)]
cts = [q for b in blocks for q in b['courts'] if q.area > 250]; r = np.random.default_rng(17); r.shuffle(cts)
for q in cts:
    if len(FLOATS) >= 30: break
    c = q.representative_point()
    for _ in range(12):
        p = (c.x + r.uniform(-6, 6), c.y + r.uniform(-6, 6))
        if q.contains(sg.Point(p)) and can(*p, 1.0) and all(np.hypot(p[0] - f[0], p[1] - f[2]) > 170 for f in FLOATS): FLOATS.append((p[0], hy(*p), p[1])); break
FLOATS = [(round(x, 2), round(float(H(x, z)) if y is None else y, 2), round(z, 2)) for x, y, z in FLOATS]
for x, z, a_ in ((-985, -240, 0.0), (-985, 420, math.pi), (-880, 640, 1.57), (-905, 560, 0.0), (PADS['quarry'][0] - 4, PADS['quarry'][1] - 40, 1.7), (PX + 120, PZ + 30, 1.57)): prop('stunt', x, z, a_, 1.0, float(H(x, z)) + (CURB if zone.contains(sg.Point(x, z)) else 0)); SG_.append((x, z, a_))
print('countryside', round(time.time() - t0, 1), 's  floats', len(FLOATS), ' trees', sum(len(l) for c in cells.values() for k, l in c.props.items() if k.startswith(('tree', 'palm'))), flush=True)
