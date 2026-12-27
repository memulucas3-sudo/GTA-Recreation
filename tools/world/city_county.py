# ============================================================ the rest of the county (runs inside city.py): two more cities, a fishing village, a highway strip, farms, woods and desert
rc = np.random.default_rng(9001); YARDW = []; LOTS2 = {}; JOIN = []; OCC = {}      # YARDW: ways for people through yards and squares
def nof(e): return np.array([e[1], -e[0]])                    # the front of a line lies on its right
def dang(u): return (u + math.pi) % (2 * math.pi) - math.pi
def town_blocks(key): z_ = TOWNS[key]['zone']; return [b for b in NB if z_.contains(b['poly'].representative_point())]
def town_edges(key): return [e for e in NE if not e['rural'] and LY.town_at(*e['pts'][len(e['pts']) // 2]) == key]
class Occ:
    """What already stands where, on a raster of half metres"""
    def __init__(s, b): s.x0, s.z0 = b[0], b[1]; s.im = Image.new('L', (int((b[2] - b[0]) * 2) + 2, int((b[3] - b[1]) * 2) + 2), 0); s.d = ImageDraw.Draw(s.im); s.a = None
    def paint(s, g, v=1):
        for q in geoms(g): s.d.polygon([((x - s.x0) * 2, (z - s.z0) * 2) for x, z in q.exterior.coords], fill=v); [s.d.polygon([((x - s.x0) * 2, (z - s.z0) * 2) for x, z in h.coords], fill=0) for h in q.interiors]
    def done(s): a = np.array(s.im) > 0; s.a = a if s.a is None else s.a | a; return s
    def can(s, x, z, r=0.5): i, j, k = int((x - s.x0) * 2), int((z - s.z0) * 2), max(1, int(round(r * 2))); return 0 < i < s.a.shape[1] and 0 < j < s.a.shape[0] and not s.a[max(j - k + 1, 0):j + k, max(i - k + 1, 0):i + k].any()
    def mark(s, x, z, r=0.5): i, j, k = int((x - s.x0) * 2), int((z - s.z0) * 2), max(1, int(round(r * 2))); s.a[max(j - k + 1, 0):j + k, max(i - k + 1, 0):i + k] = True
    def put(s, kind, p, n, r=0.45, sc=1.0, tint=(1, 1, 1), extra=0.0, force=False, y=None):
        if not force and not s.can(*p, r): return False
        prop(kind, float(p[0]), float(p[1]), yawof(n), sc, hy(*p) if y is None else y, tint, extra); s.mark(*p, r + 0.15); return True
# ------------------------------------------------------------ rows of houses along any line
from city_side import Side
def line(a, c): a, c = np.asarray(a, float), np.asarray(c, float); return Side(a + (c - a) * np.linspace(0, 1, max(int(np.hypot(*(c - a)) * 2), 2))[:, None])
def sides_of(g):
    """The outline of a block, cut at its corners: smooth sides and the corners between them (corner k lies before side k)"""
    P = LY.resample(np.array(sg.polygon.orient(g, 1).exterior.coords), 0.5)[:-1]; n = len(P); d = np.roll(P, -2, 0) - np.roll(P, 2, 0); a = np.arctan2(d[:, 1], d[:, 0]); t = dang(np.roll(a, -11) - np.roll(a, 11)); rate = np.abs(dang(np.roll(a, -1) - np.roll(a, 1))); C = []
    for i in np.argsort(-t):
        if t[i] < 0.6: break
        if all(min((i - c) % n, (c - i) % n) > 14 for c in C): C.append(int(i))
    C.sort(); K = []
    for i in C:
        u = v = i
        while rate[u % n] > 0.06 and i - u < 26: u -= 1
        while rate[v % n] > 0.06 and v - i < 26: v += 1
        K.append((u % n, v % n, float(t[i])))
    if not K: return [Side(np.vstack([P, P[:1]]))], []
    S_ = []; Q = []
    for k, (u, v, tn) in enumerate(K):
        w = K[(k + 1) % len(K)][0]; m = (w - v) % n or n; S_.append(Side(P[[(v + q) % n for q in range(m + 1)]]))
    for k, (u, v, tn) in enumerate(K):
        e0, e1 = (np.array([math.cos(a[q]), math.sin(a[q])]) for q in ((u - 2) % n, (v + 2) % n)); p0, p1 = P[u], P[v]; x = e0[0] * e1[1] - e0[1] * e1[0]; s = ((p1 - p0)[0] * e1[1] - (p1 - p0)[1] * e1[0]) / x if abs(x) > 0.15 else 2.0; Q.append(dict(C=p0 + e0 * s, p0=p0, p1=p1, t0=float(np.hypot(*(p0 + e0 * s - p0))), t1=float(np.hypot(*(p0 + e0 * s - p1))), turn=tn))
    return S_, Q
def corner_lot(S0, S1, K, D):
    """The house on a corner: a chamfered end where the kerb is round. Returns its outline and how much of both sides it takes."""
    sc = D / math.tan((math.pi - K['turn']) / 2); u, v = max(sc - K['t0'], 0.6), max(sc - K['t1'], 0.6); a, na = S0.pt(S0.L - u), S0.face(S0.L - u); c, nc = S1.pt(v), S1.face(v); I = (a - na * D + c - nc * D) / 2; mid = [K['p0'], K['p1']] if np.hypot(*(K['p1'] - K['p0'])) > 2.2 else [K['C']]; return sg.Polygon([a, *mid, c, I]), u, v
def lot_quad(S, s0, s1, D, D1=None, n=None, m=None): p, q, n, m = S.pt(s0), S.pt(s1), S.face(s0) if n is None else n, S.face(s1) if m is None else m; return sg.Polygon([p, q, q - m * (D1 or D), p - n * D])
def fill_row(r, L, pick):
    """Kinds and widths of the houses in a row of length L: drawn at random, then stretched a little so that the row closes"""
    best = None
    for _ in range(14):
        out = []; w = 0.0
        while w < L:
            k, q = pick(r)
            if w + q > L + 0.5 * q: break
            out.append([k, q]); w += q
        if not out: continue
        f = L / w; s = abs(math.log(f))
        if best is None or s < best[0]: best = (s, [(k, q * f) for k, q in out])
        if s < 0.03: break
    return best[1] if best else []
def by(r, W): k = list(W); w = np.array([W[q] for q in k], float); return k[int(r.choice(len(k), p=w / w.sum()))]
def street_by(S, sw=2.1):
    """The street a side of a block looks at"""
    p, _, n = S.at(S.L / 2); q = sg.Point(p + n * (sw + 2.5)); return min(NE, key=lambda e: e['line'].distance(q))
for e in NE: e['line'] = sg.LineString(e['pts'])
def kind_of_edge(lot, tree, polys, others):
    """'street', 'party' (a neighbour's wall) or 'rear' for an edge of a lot"""
    P = ccw(lot['poly']); fr = lot['front']
    def f(a, c):
        m = (np.asarray(a) + c) / 2; d = np.asarray(c) - a; n = nof(d / max(np.hypot(*d), 1e-9)); q = sg.Point(m + n * 0.3)
        if fr.distance(sg.Point(m)) < 0.28 and fr.distance(sg.Point(m + n * 0.6)) > fr.distance(sg.Point(m)): return 'street'
        for i in tree.query(q):
            if polys[i] is not lot['poly'] and polys[i].contains(q): return 'party'
        return lot.get('free', 'rear')
    return f
def build_lots(b, lots, make, r):
    """Put a house on every lot of a block. make(lot, r) returns the description of the house."""
    polys = [l['poly'] for l in lots]; tree = shapely.STRtree(polys) if polys else None
    MADE = [make(l, r) for l in lots]
    for l, B in zip(lots, MADE):
        if B is not None and 'y0' not in B: q = np.array(l['front'].coords); B['y0'] = float(np.mean(H(q[:, 0], q[:, 1]))) + CURB + l.get('sill', 0.06)
    for i_, (l, B) in sorted(enumerate(zip(lots, MADE)), key=lambda t: not t[1][0].get('poi')):       # the places on the map take their rooms first
        if B is None: continue
        nb_ = [polys[j].buffer(0.06, join_style='mitre') for j in tree.query(l['poly'].buffer(0.05)) if j != i_ and MADE[j] is not None and polys[j].distance(l['poly']) < 0.05 and (MADE[j].get('floors', 0) >= 1 or str(MADE[j].get('ground', '')).startswith('shop')) and abs(MADE[j]['y0'] - B['y0']) < 0.6]
        if nb_: B['near'] = shapely.union_all(nb_)
        if l.get('poi'): B['sign'] = l['poi'][2]; B['poi'] = l['poi'][0]; B['ground'] = B['ground'] if isinstance(B.get('ground'), str) else 'shop_wood'; B.pop('door', None)
        p = l['poly']; B.setdefault('poly', p); B.setdefault('seed', float(r.random())); c = p.centroid; f = kind_of_edge(l, tree, polys, None); P = ccw(p)
        emit(cell(c.x, c.y), B, H, f, r); BUILD.append((p, B)); b['fp'].append(p); b['cut'].append(p); l['B'] = B; [strip_ao(q0, q1) for q0, q1 in zip(P, np.roll(P, -1, 0)) if f(q0, q1) != 'party']
        if l.get('poi'): name_place(l)
def name_place(l):
    """A shop, clinic, station ... that the map knows by name"""
    kd, nm, sg_ = l['poi']; B = l['B']; f = [t for t in B['fronts'] if t[2] == sg_] or [t for t in B['fronts'] if t[3].mid] or B['fronts']
    if not f: print('  NO FRONT for', nm, [round(v) for v in l['poly'].centroid.coords[0]]); return
    f = min(f, key=lambda t: (t[3].room is None or not t[3].room, 0)); d_ = f[0] + f[1] * 1.3; f[3].room and f[3].rec.update(poi=nm); poi(kd, nm, (d_[0], hy(*d_), d_[1]), yawof(f[1]))
    if not f[3].room: print('  closed place', nm, f[3].why if hasattr(f[3], 'why') else '')
def assign(lots, wants, near=None):
    """Give the wanted places to lots: wants = [(kind, name, sign, (x, z), least width)]"""
    def fits(l):                                             # is there space behind the front for the room, 7.9 m deep?
        a, c = np.array(l['front'].coords)[[0, -1]]; e = (c - a) / np.hypot(*(c - a)); n = nof(e); k = max(1, round(l['w'] / 5.0)); W_ = l['w'] / k; g = l['poly'].buffer(0.03, join_style='mitre'); return any(sg.Polygon([a + e * (i * W_ + 0.11), a + e * ((i + 1) * W_ - 0.11), a + e * ((i + 1) * W_ - 0.11) - n * 7.92, a + e * (i * W_ + 0.11) - n * 7.92]).difference(g).area < 0.05 for i in range(k))
    for kd, nm, sg_, at, w in wants:
        L = [l for l in lots if l.get('shop') and not l.get('poi') and not l.get('corner') and l['w'] >= w and not any(o.get('poi') and o['poly'].distance(l['poly']) < 6 for o in lots)]; L = [l for l in L if fits(l)] or L
        if not L: print('  no lot for', nm); continue
        l = min(L, key=lambda l: np.hypot(*(np.array(l['poly'].centroid.coords[0]) - at))); l['poi'] = (kd, nm, sg_)
# ------------------------------------------------------------ walls between gardens, low walls, railings
def gwall(a, c, h=1.7, t=0.3, mat=None, cap=None, y=None, col=True):
    """A garden wall that climbs with the land in short steps; solid from both sides"""
    a, c = np.asarray(a, float), np.asarray(c, float); L_ = np.hypot(*(c - a)); mat = mat or GWM; cap = cap or GWC
    if L_ < 0.4: return
    e = (c - a) / L_; n = nof(e); k = max(1, int(math.ceil(L_ / 4.2)))
    for i in range(k):
        p, q = a + e * L_ * i / k, a + e * L_ * (i + 1) / k; m = (p + q) / 2; o = cell(*m); lo = min(float(H(*p)), float(H(*q))) + CURB - 0.35; hi = max(float(H(*p)), float(H(*q))) + CURB + h; l = L_ / k; M = Mesh(); M.box((-l / 2, -t / 2, 0), (l / 2, t / 2, hi - lo), 0, mat, skip='zZ'); M.box((-l / 2 - 0.02, -t / 2 - 0.05, hi - lo), (l / 2 + 0.02, t / 2 + 0.05, hi - lo + 0.09), 0, cap, skip='z'); put(o.trim, kit_arrays(M), (m[0], lo, m[1]), yawof(n)); col and o.cbox((m[0], (lo + hi) / 2, m[1]), (l / 2, (hi - lo) / 2, t / 2), yawof(n))
GWM = Mat('#8d8069', 0.9, 0, 'stone'); GWC = Mat('#9b917e', 0.9, 0, 'stone'); GWB = Mat('#7a4a3a', 0.9, 0, 'brick')
def ground_rest(b, lay, more=(), lawn=0.8):
    """Whatever nothing else covers"""
    cut = [f.buffer(-0.5) for f in b['cut']] + [g_[0] for g_ in b.get('gaps', [])] + list(more); rest = b['inner'].difference(shapely.union_all(cut)) if cut else b['inner']; ground(rest, lay, CURB, b['ang']); lay == 'grass' and LAWN.append((rest, lawn)); return rest
# ------------------------------------------------------------ street furniture of the new towns
STR = {  # lamp, light, metres between lamps, trees, metres between trees, share of parked cars, small things in the kerb zone
 'close': ('lamp_old', WARM_L, 25, [], 0, 0.0, [('bench', 4), ('bollards', 4), ('planter', 2), ('bin', 2)]), 'oldcity': ('lamp_old', WARM_L, 25, [], 0, 0.30, [('planter', 4), ('bench', 2), ('bollards', 4), ('barrelw', 2), ('postbox', 1), ('bin', 3), ('bikerack', 2), ('crate', 1), ('trash', 1)]),
 'villas': ('lamp_street', WARM_L, 31, ['tree_oak', 'tree_maple', 'tree_birch', 'tree_maple'], 15, 0.35, [('hydrant', 2), ('bin', 2), ('postbox', 1), ('ebox', 1), ('bench', 1)]),
 'casino': ('lamp_mod', (1.0, 0.86, 0.62), 27, ['palm', 'palm', 'palm_b'], 12, 0.0, [('bin', 3), ('planter', 6), ('bench', 3), ('bollards', 4), ('vending', 1), ('newsbox', 2)]), 'wells': ('lamp_street', SOD, 31, [], 0, 0.42, [('bin', 3), ('trash', 3), ('barrelw', 3), ('bench', 2), ('ebox', 2), ('hydrant', 2), ('vending', 1), ('barrel', 1), ('tyres', 1), ('newsbox', 1)]),
 'ranch': ('lamp_street', SOD, 34, ['palm_b', 'palm'], 26, 0.30, [('hydrant', 2), ('bin', 1), ('ebox', 2), ('trash', 2), ('postbox', 1)]), 'mainst': ('lamp_old', WARM_L, 27, [], 0, 0.35, [('bench', 3), ('barrelw', 3), ('crate', 3), ('bin', 2), ('planter', 2), ('postbox', 1), ('bollards', 2)]),
 'village': ('lamp_street', WARM_L, 32, ['tree_birch'], 34, 0.3, [('barrelw', 1), ('crate', 1), ('bin', 1), ('hydrant', 1), ('boxes', 1)]), 'strip': ('lamp_street', SOD, 36, [], 0, 0.0, [('trash', 3), ('bin', 2), ('ebox', 2), ('hydrant', 2), ('tyres', 1), ('cone', 1), ('newsbox', 1)])}
FACES = ('bench', 'postbox', 'newsbox', 'vending', 'ebox', 'kiosk')
def dress_streets(key, oc, r, skip=None):
    """Lamps, trees, parked cars, signals and small things along all streets of a town"""
    def ok(p): return skip is None or not skip.contains(sg.Point(p))
    Es = town_edges(key); own = {n for e in Es for n in (e['a'], e['b'])}
    for n in own:                                            # the places of the signals are taken first
        if n in sig:
            for i in deg[n]:
                e = E[i]
                if 'len' in e: end = 0 if e['a'] == n else 1; s = trims[(i, end)] + 3.6; p, v = along(e, s if end == 0 else e['len'] - s); v = v if end == 0 else -v; rh = np.array([v[1], -v[0]]); c = p + rh * (e['hw'] + 0.75); prop('signal_long' if e['cls'] in ('ave', 'blvd', 'trunk') else 'signal', *c, yawof(v), 1.0, hy(*c), (1, 1, 1), sig[n] + 100 * (0 if abs(v[1]) > abs(v[0]) else 1)); oc.mark(*c, 1.0)
    for e in Es:
        if 'ta' not in e: continue
        L_, ta, tb, hw, cl = e['len'], e['ta'], e['tb'], e['hw'], e['cls']; dist = LY.district(*along(e, L_ / 2)[0]); lk, lc, gapl, trees, gapt, cars, small = STR[dist]; s0, s1 = ta + 3.5, L_ - tb - 3.5; sw = SWALK[dist]
        if s1 - s0 < 8: continue
        if cl == 'blvd':
            a_, c_ = ta + 5.5, L_ - tb - 5.5
            if c_ - a_ > 8:
                LN = [along(e, s)[0] for s in np.linspace(a_, c_, max(3, int((c_ - a_) / 8)))]; LN_ = sg.LineString(LN); isl = LN_.buffer(1.25, quad_segs=5); ground(isl, 'dirt' if key == 'cinder' else 'grass', CURB, 0); io_ = LN_.buffer(1.47, quad_segs=5); ground(io_.difference(isl), 'granite', CURB); C = np.array(io_.exterior.coords)[::-1]; C = C if not sg.LinearRing(C).is_ccw else C[::-1]; vwall(list(C), lambda x, z: float(H(x, z)) - 0.1, lambda x, z: float(H(x, z)) + CURB, 'granite', 0.95)
                for k, s in enumerate(np.arange(a_ + 3, c_ - 2, 8.5)): p, v = along(e, s); prop('palm' if k % 2 == 0 else ('lamp_double' if k % 4 == 1 else 'agave'), *p, yawof(np.array([-v[1], v[0]])), r.uniform(0.95, 1.25) if k % 2 == 0 else 1.0, hy(*p)); k % 4 == 1 and lights.extend([(*(p + np.array([-v[1], v[0]]) * q * 2.6), 20, lc, 0.95) for q in (-1, 1)])
        n_l = max(1, int(round((s1 - s0) / gapl)))
        for q in (-1, 1):
            for k in range(n_l + 1):
                s = s0 + (s1 - s0) * (k + (0.25 if q > 0 else 0.75)) / (n_l + 1); p, v = along(e, s); r_ = np.array([-v[1], v[0]]) * q; c = p + r_ * (hw + (0.62 if sw < 5 else 0.8))
                if ok(c) and oc.put(lk, c, -r_, 0.4): lights.append((*(p + r_ * (hw - 1.4)), 21.0 if cl != 'lane' else 18.0, lc, 0.95))
            if trees and cl != 'lane' or trees and dist == 'casino':
                for s in np.arange(s0 + 4, s1 - 3, gapt):
                    p, v = along(e, s + r.uniform(-1, 1)); r_ = np.array([-v[1], v[0]]) * q; c = p + r_ * (hw + (0.95 if sw < 5 else 1.5)); kd = trees[r.integers(len(trees))]
                    if r.random() < 0.88 and ok(c) and oc.put(kd, c, r_, 0.8, r.uniform(0.6, 0.85) if not kd.startswith('palm') else r.uniform(0.85, 1.2)): decal('patch', c, v, 1.35, 1.35, (0.42, 0.3, 0.2), 0.95, hy) if sw >= 2.6 else None
            ks, wt = [k for k, _ in small], np.array([w for _, w in small], float)
            for s in np.arange(s0 + 1.5, s1 - 1.5, 7.0 if dist not in ('villas', 'ranch', 'village') else 20):
                if r.random() < 0.6: p, v = along(e, s + r.uniform(-2, 2)); r_ = np.array([-v[1], v[0]]) * q; kd = str(r.choice(ks, p=wt / wt.sum())); c = p + r_ * (hw + (0.62 if sw < 2.6 or kd in ('hydrant', 'bollards', 'postbox') else 1.05)); ok(c) and oc.put(kd, c, r_ if kd in FACES else -r_, 0.55, 1.0, (1, 1, 1), int(r.integers(4)))
            if cl == 'st' and cars:
                for s in np.arange(ta + 9.6, L_ - tb - 15.6, 6.4): p, v = along(e, s + 3.2); r_ = np.array([-v[1], v[0]]) * q; r.random() < cars and ok(p + r_ * (hw - 1.2)) and park(p + r_ * (hw - 1.2), v * q)
            if dist in ('wells', 'ranch', 'village', 'strip') and q > 0 and cl in ('st', 'lane') and L_ > 40:
                ps = []
                for s in np.linspace(s0 + 2, s1 - 2, max(2, int((s1 - s0) / 34) + 1)):
                    p, v = along(e, s); r_ = np.array([-v[1], v[0]]); c = p + r_ * (hw + 1.25)
                    for t in (0, 1.6, -1.6, 3):
                        if ok(c + v * t) and oc.can(*(c + v * t), 0.4): oc.put('pole_util', c + v * t, v, 0.4); ps.append((c + v * t, r_)); break
                for (a_, ra), (c_, rb) in zip(ps, ps[1:]):
                    for u, y_ in ((-0.95, 8.35), (0.0, 8.5), (0.95, 8.35), (0.12, 6.7)): A_, C_ = a_ + ra * u, c_ + rb * u; wire((A_[0], hy(*a_) + y_, A_[1]), (C_[0], hy(*c_) + y_, C_[1]), 0.55 if y_ > 7 else 0.8, 0.014 if y_ > 7 else 0.024, n=6)
            if cl in ('ave', 'blvd') and L_ > 75 and r.random() < 0.3:
                p, v = along(e, L_ * 0.5 + q * L_ * 0.16); r_ = np.array([-v[1], v[0]]) * q
                if ok(p + r_ * (hw + 2)) and oc.put('bus_shelter', p + r_ * (hw + 2.0), -r_, 1.7): prop('sign_bus', *(p + r_ * (hw + 0.6) + v * 2.8), yawof(v * q), 1, hy(*p)); c = p + r_ * (hw + 1.1); poi('bus', e['name'], (c[0], hy(*c), c[1]), yawof(-r_))
        if dist in ('oldcity', 'mainst') and (r.random() < 0.55 or e['name'] in ('Shambles Ring', 'Cornmarket')):      # bulbs from house to house
            for s in np.arange(s0 + 6, s1 - 4, 16.0): p, v = along(e, s); r_ = np.array([-v[1], v[0]]); w_ = hw + sw + 0.1; a_, c_ = p - r_ * w_, p + r_ * w_; y_ = hy(*p) + 5.9; (not oc.can(*(a_ - r_ * 1.2), 0.5) and not oc.can(*(c_ + r_ * 1.2), 0.5)) and wire((a_[0], y_ + r.uniform(-0.3, 0.3), a_[1]), (c_[0], y_ + r.uniform(-0.3, 0.3), c_[1]), 0.5, 0.012, bulbs=8, n=9)
    for n in own:
        L_ = [i for i in deg[n] if 'ta' in E[i]]
        if len(L_) < 3 or n in sig: continue
        for i in L_:
            e = E[i]; end = 0 if e['a'] == n else 1; s = trims[(i, end)] + 3.6; p, v = along(e, s if end == 0 else e['len'] - s); v = v if end == 0 else -v; rh = np.array([v[1], -v[0]]); c = p + rh * (e['hw'] + 0.7)
            if e['cls'] in ('st', 'lane') and r.random() < 0.7: oc.put('sign_stop', c, v, 0.3)
    
def shop_fronts(lots, oc, r):
    """Tables, boards, plants beside the doors; nothing stands in the way of anybody"""
    for l in lots:
        for c, n, s_, v in l.get('B', {}).get('fronts', []):
            u = np.array([n[1], -n[0]]); k = r.random(); food = s_ is not None and SF.SIGN[int(s_[4:])] in ('cafe', 'diner', 'bar')
            if r.random() < 0.45: continue
            kd, out_, half, rad = ('cafe', 1.25, 0.7, 0.7) if food else ('aboard', 0.9, 0.35, 0.45) if s_ and k < 0.35 else ('crate_fruit', 0.7, 0.45, 0.45) if s_ and k < 0.5 else ('potplant', 0.45, 0.2, 0.3) if k < 0.85 else ('barrelw', 0.6, 0.35, 0.4)
            if s_ is None: [oc.put('potplant', c + n * 0.42 + u * e_, n, 0.25, r.uniform(0.7, 1.05)) for e_ in (-1.05, 1.05) if r.random() < 0.6]; continue
            d = float((np.array(v.at((SF.WAY[v.style][0] + SF.WAY[v.style][1]) / 2 * v.w / 5, 0, 0))[[0, 2]] - c) @ u) if v.room else 0.0; T = [t for t in np.arange(-v.w / 2 + 0.45, v.w / 2 - 0.44, 0.1) if abs(t - d) > 1.0 + half]
            if T: oc.put(kd, c + n * out_ + u * float(T[r.integers(len(T))]), n, rad, 1.0, CANVAS[r.integers(6)] if food else (1, 1, 1), 0.0 if kd in ('cafe', 'crate_fruit') else int(r.integers(4)))
def doors_free(lots, oc):
    D_ = [(np.array(v.at((SF.WAY[v.style][0] + SF.WAY[v.style][1]) / 2 * v.w / 5, 0, 0))[[0, 2]], v.n) for l in lots for v in l.get('B', {}).get('bays', []) if v.room]; DOORS.extend(D_)
    for c_, n_ in D_: [oc.mark(*(c_ + n_ * q + np.array([-n_[1], n_[0]]) * u), 1.1) for q in (0.3, 0.75) for u in (-0.35, 0.35)]
def scatter(oc, g, wants, r, lightcol=WARM_L):
    """Strew things over a yard: [(kind, radius)]"""
    inn = g.buffer(-0.9)
    if inn.is_empty: return
    shapely.prepare(inn); x0, z0, x1, z1 = inn.bounds
    for k_, rad in wants:
        for _ in range(9):
            p = np.array([r.uniform(x0, x1), r.uniform(z0, z1)])
            if not inn.contains(sg.Point(p)) or not oc.can(*p, rad): continue
            a_ = r.uniform(0, 6.28); n = np.array([math.sin(a_), math.cos(a_)])
            if k_ == 'car': park(p, n); oc.mark(*p, rad)
            else: oc.put(k_, p, n, rad, r.uniform(0.6, 0.95) if k_.startswith('tree') else 1.0, (1, 1, 1), int(r.integers(4))); k_.startswith('lamp') and lights.append((*p, 12, lightcol, 0.75))
            break
LAND = {}                                                   # the open country as the maps need it: colour from above, bare earth, dry grass, density of the grass; 'ways' = drives and tracks nothing may stand on
MOVERS = list(globals().get('JETS_', []))                                                 # things that turn, nod or spout: (kind, x, y, z, yaw, scale, speed, phase)
for f_, k_ in (('county_rows.py', None), ('county_alder.py', 'alder'), ('county_cinder.py', 'cinder'), ('county_coast.py', None), ('county_sites.py', None), ('county_land.py', None)):
    if k_ and not town_blocks(k_): continue
    q_ = os.path.join(os.path.dirname(os.path.abspath(LY.__file__)), f_)
    if f_ == 'county_land.py' and WIN is not None and sg.box(-HALF, -HALF, HALF, HALF).contains(WIN): LAND.setdefault('ways', []); continue            # a window of the old town alone has no open country
    if os.path.exists(q_): exec(compile(open(q_).read(), f_, 'exec'), globals() if f_ == 'county_rows.py' else globals() if os.environ.get('HOOK') else dict(globals()))      # each town keeps its own names; what it adds to the shared lists stays
SF.tell(BUILD)
