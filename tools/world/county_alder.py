# ============================================================ Aldermoor: a walled cathedral city on its hill, streets in rings and spokes (runs inside city_county.py)
import oldtown as OT
ra = np.random.default_rng(4401); AB = town_blocks('alder'); AC = np.array(LY.ALD); AL = []      # AL: all lots
def pol(p): d = np.asarray(p, float) - AC; return float(np.hypot(*d)), float(np.degrees(np.arctan2(d[0], -d[1])) % 360)
def ap(r, a): return np.array([float(v) for v in LY.polar(r, a)])
def ablock(r, a): q = sg.Point(ap(r, a)); return min(AB, key=lambda b: b['poly'].distance(q))
# ------------------------------------------------------------ what stands along which street
ASIGN = ['shop01', 'shop03', 'shop04', 'shop10', 'shop13', 'shop15', 'shop16', 'shop17', 'shop20', 'shop22', 'shop29', 'shop36', 'shop37', 'shop43', 'shop15', 'shop20', 'shop16', 'shop10']
AW = {'Shambles Ring': dict(timber_shop=5, brick_shop=1.4, stone_shop=1.4, timber=1.6), 'Cornmarket': dict(timber_shop=4, stone_shop=2, brick_shop=2), 'Minster Street': dict(timber_shop=2.6, stone_shop=3, brick_shop=2, georgian=1.3), 'Market': dict(timber_shop=4, stone_shop=2.2, brick_shop=2.2),
      'North Gate Street': dict(georgian=2.6, baywin=2, timber_shop=1.6, stone_shop=1.6, timber=1.6), 'Scholars Walk': dict(georgian=4, stone_shop=1, timber=1.2), 'Minster Close': dict(georgian=4, baywin=1.5, timber=1.2), 'lane': dict(cottage=4, timber=3.2, baywin=1.4, georgian=1)}
AW['East Gate Street'] = AW['West Gate Street'] = AW['North Gate Street']
def apick(W):
    def f(r):
        k = by(r, W)
        if k.endswith('_shop'): w = r.uniform(4.95, 5.6) if r.random() < 0.72 else r.uniform(9.9, 11.0)
        elif k == 'georgian': w = 3.2 * int(r.choice([2, 2, 3, 3, 4])) * r.uniform(0.98, 1.06)
        elif k == 'baywin': w = 3.8 * int(r.choice([1, 2, 2, 2])) * r.uniform(1.0, 1.08) + (0.9 if k == 'baywin' else 0)
        elif k == 'timber': w = r.uniform(4.6, 7.6)
        else: w = r.uniform(5.4, 8.2)
        return k, w
    return f
def ahouse(l, r):
    """One house of the old city; the walls, roofs and windows differ from neighbour to neighbour"""
    k, w = l['kind'], l['w']; big = l.get('corner'); shop = k.endswith('_shop'); slate, tile = SLATE[r.integers(5)], TILESN[r.integers(6)]; B = dict(signs=ASIGN); l['shop'] = shop
    if k in ('timber_shop', 'timber'): ac = not big and w < 8.6 and r.random() < 0.64; B.update(main=['timber_frame', 'timber_brace', 'timber_frame'][r.integers(3)], ground='shop_wood' if shop else ('house_door', 'cottage_case'), floors=int(r.choice([1, 2, 2, 2, 3] if shop else [1, 1, 2, 2])), roof='hip' if big else 'across' if ac else 'along', jetty=float(r.uniform(0.40, 0.60)), slope=float(r.uniform(1.15, 1.5) if ac else r.uniform(0.95, 1.15)), tiles=tile if r.random() < 0.62 else slate, dormers=0 if ac else int(r.integers(0, 3)), stacks=1)
    elif k in ('stone_shop', 'georgian'): B.update(main='stone_sash', ground='shop_wood' if shop else ('georgian_door', 'stone_sash'), floors=int(r.choice([1, 2, 2, 2, 3])), roof='hip' if big else 'along', slope=float(r.uniform(0.62, 0.85)), tiles=slate, dormers=int(min(r.integers(0, 3), w // 3)), stacks=2, clad=(('ashlar', STONEG) if r.random() < 0.6 else ('red', None) if r.random() < 0.6 else ('buff', None)))
    elif k in ('brick_shop', 'baywin'): ac = not big and w < 9 and r.random() < 0.45; B.update(main='brick_bay', ground='shop_wood' if shop else ('georgian_door', 'brick_bay'), floors=int(r.choice([1, 2, 2])), roof='hip' if big else 'across' if ac else 'along', slope=float(r.uniform(0.95, 1.2)), tiles=slate if r.random() < 0.7 else tile, dormers=0 if ac else int(r.integers(0, 2)), stacks=2)
    else: B.update(main='cottage_case', ground=('house_door', 'cottage_case'), floors=int(r.choice([0, 1, 1, 1])), roof='hip' if big else 'along', slope=float(r.uniform(0.95, 1.2)), tiles=tile if r.random() < 0.5 else slate, dormers=int(r.integers(1, 3)), stacks=1)
    if isinstance(B['ground'], tuple): B['door'] = int(r.integers(4)); l['sill'] = 0.12
    if l.get('fix'): B.update(l['fix'])
    return B
# ------------------------------------------------------------ rows
def intervals(S, s0, s1, keep):
    """Pieces of a side that are free of the kept areas"""
    if keep is None: return [(s0, s1)]
    t = np.arange(s0, s1 + 0.01, 0.5); f = [not keep.contains(sg.Point(S.pt(v) - S.at(v)[2] * 0.6)) for v in t]; out = []; a = None
    for v, q in zip([*t, None], [*f, False]):
        if q and a is None: a = v
        if not q and a is not None: b_ = t[-1] if v is None else v - 0.5; (b_ - a > 4.4) and out.append((float(a), float(b_))); a = None
    return out
def row(b, S, s0, s1, W, r, D, L, keep=None, alley=0.0, over=None, pick=None, jit=1.0):
    """Houses along side S from s0 to s1; an alley here and there leads into the yard behind"""
    new = []; pick = pick or apick
    for a, c in intervals(S, s0, s1, keep):
        parts = [(a, c)]
        if c - a > 34 and r.random() < alley: g = r.uniform(a + 11, c - 14); parts = [(a, g), (g + 3.1, c)]; p, _, n = S.at(g + 1.55); b.setdefault('alleys', []).append((p, n, 3.1))
        for a_, c_ in parts:
            t = a_
            Q_ = []; u_ = a_
            for k, w in fill_row(r, c_ - a_, pick(W)):                    # on the outside of a bend a wide shop gets too narrow at the back for its rooms: two small ones instead
                two = k.endswith('_shop') and w > 8 and np.hypot(*(S.pt(u_ + w) - S.face(u_ + w) * 8 - S.pt(u_) + S.face(u_) * 8)) < w - 0.36; Q_ += [(k, w / 2)] * 2 if two else [(k, w)]; u_ += w
            T_ = a_ + np.r_[0, np.cumsum([w for _, w in Q_])]; C_ = [nof((S.pt(v) - S.pt(u)) / np.hypot(*(S.pt(v) - S.pt(u)))) for u, v in zip(T_, T_[1:])]; F_ = [S.face(a_)] + [(u + v) / np.hypot(*(u + v)) for u, v in zip(C_, C_[1:])] + [S.face(c_)]; i_ = -1      # the wall between two houses halves the angle between them
            for k, w in Q_:
                i_ += 1
                d = D + jit * (r.uniform(-1.2, 1.4) if not k.endswith('_shop') else r.uniform(-0.5, 1.6)); q = lot_quad(S, t, t + w, d, None, F_[i_], F_[i_ + 1]); p0, p1 = S.pt(t), S.pt(t + w); t += w
                if any(q.intersection(o['poly']).area > 0.5 for o in L + new) or over is not None and q.difference(over).area > 0.5 or keep is not None and q.intersection(keep).area > 0.5: continue
                new.append(dict(poly=q, kind=k, w=w, front=sg.LineString([p0, p1]), side=S, D=d, block=b))
    L += new; return new
def ring_rows(b, r, spec, D=11.0, keep=None, alley=0.6, ends=11.0, deep=None):
    """Houses all round a block, one on every corner. spec(side, street) -> weights, or None for a side without houses"""
    g = biggest(b['inner']); S_, K = sides_of(g); n = len(S_); nm = [street_by(s, b['sw']) for s in S_]; W = [spec(s, e) for s, e in zip(S_, nm)]; DD = [(deep or {}).get(e['name'], D) for e in nm]; L = []; U = [[0.0, s.L] for s in S_]; over = g.buffer(0.35)
    for k in range(len(K)):
        a, c = (k - 1) % n, k
        if W[a] is None and W[c] is None: continue
        if W[a] is None: U[c][0] = ends; continue
        if W[c] is None: U[a][1] -= ends; continue
        q, u, v = corner_lot(S_[a], S_[c], K[k], min(DD[a], DD[c], D))
        if not q.is_valid or q.area < 40 or keep is not None and q.intersects(keep) or q.difference(over).area > 0.8 or U[a][1] - u < U[a][0] or v > U[c][1]: U[a][1] -= 0.4; U[c][0] += 0.4; continue
        P = np.array(q.exterior.coords); wt = max((W[a], W[c]), key=lambda t: sum(x for y, x in t.items() if y.endswith('_shop')) / sum(t.values())); kd = by(r, wt); f = sg.LineString([S_[a].pt(S_[a].L - u), *([K[k]['p0'], K[k]['p1']] if len(P) == 6 else [K[k]['C']]), S_[c].pt(v)]); L.append(dict(poly=q, kind=kd, w=f.length / 2, front=f, side=S_[c], D=D, block=b, corner=True)); U[a][1] -= u; U[c][0] = v
    for k, s in enumerate(S_):
        if W[k] is not None: row(b, s, U[k][0], U[k][1], W[k], r, DD[k], L, keep, alley, over, None, 1.0 if DD[k] == D else 0.0)
    b['sides'] = S_; return L
def yards(b, L, r, keep=(), G=(9, 17), mats=(None, None), court='setts'):
    """Gardens behind the houses with walls between them; what is left in the middle is a yard that belongs to all"""
    inn = b['inner']; bl = shapely.union_all([l['poly'].buffer(0.02) for l in L] + list(keep)); al = [sg.LineString([p + n * 0.2, p - n * (l_ := 15.0)]).buffer(w / 2, cap_style='flat') for p, n, w in b.get('alleys', [])]; free = inn.difference(bl).difference(shapely.union_all(al)) if al else inn.difference(bl); gs = []; done = []
    for l in L:
        if l.get('corner') or l.get('nogarden') or 'side' not in l: continue
        P = np.array(l['poly'].exterior.coords)[:4]; n = P[3] - P[0]; n = n / np.hypot(*n); m = P[2] - P[1]; m = m / np.hypot(*m); g_ = r.uniform(*G); q = biggest(sg.Polygon([P[3], P[2], P[2] + m * g_, P[3] + n * g_]).buffer(0).intersection(free))
        if q is None or q.area < 26: continue
        q = q.simplify(0.05); free = free.difference(q); gs.append((q, l)); C = ccw(q)
        for u, v in zip(C, np.roll(C, -1, 0)):
            c = (u + v) / 2
            if np.hypot(*(v - u)) < 0.8 or bl.distance(sg.Point(c)) < 0.3 and np.hypot(*(v - u)) < 30 and bl.buffer(0.3).contains(sg.LineString([u, v])): continue
            if any(np.hypot(*(c - e)) < 1.3 for e in done): continue
            done.append(c); e_ = (v - u) / np.hypot(*(v - u)); gwall(u, v, r.uniform(1.35, 1.9), 0.28, mats[r.integers(2)] or (GWB if r.random() < 0.5 else GWM))
    if gs: U = shapely.union_all([q for q, _ in gs]); ground(U, 'grass', CURB, b['ang']); LAWN.append((U, 0.85)); b.setdefault('gaps', []).append((U, 'vacant'))
    b['gardens'] = gs; return free
def fill_gardens(b, oc, r):
    for q, l in b.get('gardens', []):
        A_ = q.area; W = [(['tree_apple', 'tree_birch', 'tree_maple', 'tree_apple'][r.integers(4)], 1.9)] if r.random() < 0.55 and A_ > 45 else []; ex = [('washing', 1.3), ('shed', 1.5), ('veg', 1.2), ('patio', 1.2), ('bench', 0.8), ('bbq', 0.6), ('shrub', 0.7), ('shrub', 0.7), ('flowers', 0.6), ('flowers', 0.6), ('lavender', 0.6), ('wheelie', 0.5), ('swing', 1.5), ('gnome', 0.3), ('potplant', 0.3)]
        scatter(oc, q, W + [ex[i] for i in r.permutation(len(ex))[:int(np.clip(A_ / 17, 3, 7))]], r)
def alley_ways(b, r, yard, lay='setts'):
    """Paving and light in the passages between two houses, and a way for people through them"""
    for p, n, w in b.get('alleys', []):
        e = np.array([-n[1], n[0]]); q = p - n * 7.0; y_ = hy(*q) + 3.3; lights.append((*q, 7.5, WARM_L, 0.6)); c = q + e * (w / 2 - 0.06); OT.wall_lamp(cell(*c), c, y_, yawof(-e)); g = biggest(yard) if yard is not None else None; t = p - n * 14.0
        if g is not None and g.distance(sg.Point(t)) < 4: d = np.array(g.representative_point().coords[0]); YARDW.append([p + n * 0.9, q, t] + ([d] if g.contains(sg.LineString([t, d]).buffer(0.4).difference(sg.Point(t).buffer(4))) else []))
        else: YARDW.append([p + n * 0.9, q, t])
def lattice(q, dx, dz, inset=1.4):
    """Places in rows inside a piece of land, lined up with its longer side"""
    C = np.array(q.minimum_rotated_rectangle.exterior.coords)[:4]; u, v = C[1] - C[0], C[3] - C[0]; (u, v) = (u, v) if np.hypot(*u) >= np.hypot(*v) else (v, u); L1, L2 = np.hypot(*u), np.hypot(*v); u, v = u / L1, v / L2; g = q.buffer(-inset); shapely.prepare(g); o1, o2 = (L1 % dx) / 2, (L2 % dz) / 2
    return u, v, [(C[0] + u * (o1 + dx * (i + 0.5)) + v * (o2 + dz * (j + 0.5)), i, j) for j in range(int(L2 / dz)) for i in range(int(L1 / dx)) if g.contains(sg.Point(C[0] + u * (o1 + dx * (i + 0.5)) + v * (o2 + dz * (j + 0.5))))]
def yard_life(b, oc, r, lay, more=()):
    """The inside of a block: a paved court where the alleys come out, and behind it something people do there: an orchard, plots for vegetables, a small garden, a place to play"""
    cut = [f.buffer(-0.5) for f in b['cut']] + [g_[0] for g_ in b.get('gaps', [])] + list(more); rest = b['inner'].difference(shapely.union_all(cut)) if cut else b['inner']; ends = [(p - n * 14.0, n) for p, n, w in b.get('alleys', [])]; big = max(geoms(rest), key=lambda t: t.area, default=None); mid = np.array(big.representative_point().coords[0]) if big is not None else None
    way = [sg.Point(e).buffer(r.uniform(6.5, 9.5)) for e, n in ends] + [sg.LineString([e, e - n * 9, mid]).buffer(1.35) for e, n in ends if mid is not None] + [sg.LineString([e + n * 14.2, e]).buffer(1.9) for e, n in ends]; court = shapely.union_all(way).intersection(rest) if way else sg.Polygon(); slim = rest.difference(rest.buffer(-1.3).buffer(1.6)); court = court.union(slim).buffer(0.01); green = rest.difference(court); beds, paths, G_ = [], [], []
    for q in geoms(green):
        if q.area < 90: continue
        U = [('orchard', 3 if q.area > 260 else 0), ('plots', 3 if q.area > 240 else 0), ('garden', 3 if q.area > 380 else 0), ('play', 1.3 if q.area > 300 else 0), ('green', 1.2)]; k = by(r, dict(U)); u, v, _ = lattice(q, 5, 5)
        if k == 'plots':
            for p, i, j in lattice(q, 8.6, 4.4, 2.4)[2]:
                if not all(oc.can(*(p + u * t), 1.4) for t in (-2.6, 0, 2.6)): continue
                bed = sg.Polygon([p + u * a * 3.3 + v * c * 1.35 for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); beds.append(bed); kd = ['veg', 'cabbage', 'veg', 'corn', 'cabbage', 'flowers'][r.integers(6)]; [prop(kd, *(p + u * a + v * c), yawof(u), r.uniform(0.85, 1.1), hy(*(p + u * a))) for a in (-2.4, -0.8, 0.8, 2.4) for c in (-0.62, 0.62) if r.random() < 0.88]; oc.paint(bed); w = r.random()
                if w < 0.2: oc.put('shed', p + u * 5.2, u, 1.3)
                elif w < 0.5: oc.put(['barrelw', 'scarecrow', 'wheelie', 'crate'][r.integers(4)], p + u * 4.2, u, 0.5)
            oc.done()
        elif k == 'garden':
            c = np.array(q.buffer(-min(8, math.sqrt(q.area) * 0.22)).representative_point().coords[0]) if not q.buffer(-min(8, math.sqrt(q.area) * 0.22)).is_empty else np.array(q.representative_point().coords[0]); X = [sg.LineString([c - w * 60, c + w * 60]).buffer(1.05) for w in (u, v)] + [sg.Point(c).buffer(4.6)]; X = shapely.union_all(X).intersection(q); paths.append(X); [oc.put('flowerbed', c + np.array([math.sin(t), math.cos(t)]) * 0.1, u, 1.2) for t in (0,)]
            for t in np.arange(4) * math.pi / 2 + math.atan2(u[0], u[1]) + math.pi / 4: d = np.array([math.sin(t), math.cos(t)]); oc.put('bench', c + d * 3.9, -d, 0.8); oc.put('lamp_old', c + d * 5.4, -d, 0.5) and t < 3 and lights.append((*(c + d * 5.0), 13, WARM_L, 0.8))
            oc.paint(X.buffer(0.2)); oc.done(); [oc.put(kd, p + r.normal(0, 0.5, 2), u, 0.8, r.uniform(0.8, 1.1)) for p, i, j in lattice(q, 4.4, 4.0, 1.2)[2] for kd in [['lavender', 'shrub', 'flowers', 'hedge', 'flowers', 'shrub'][r.integers(6)]] if r.random() < 0.62]; [oc.put(['tree_birch', 'tree_maple', 'tree_apple'][r.integers(3)], p, u, 1.7, r.uniform(0.7, 0.95)) for p, i, j in lattice(q, 9, 9, 2.4)[2] if r.random() < 0.6]
        elif k == 'play': scatter(oc, q, [('swing', 1.6), ('trampoline', 1.6), ('hoop', 1.0), ('picnic', 1.2), ('picnic', 1.2), ('bench', 0.8), ('bench', 0.8), ('lamp_old', 0.6), ('tree_maple', 2.2), ('tree_oak', 2.2), ('tree_birch', 1.8), ('shrub', 0.8), ('shrub', 0.8)], r)
        elif k == 'orchard':
            [oc.put('tree_apple', p + r.normal(0, 0.3, 2), u, 1.5, r.uniform(0.75, 1.05)) for p, i, j in lattice(q, 5.8, 5.4, 1.9)[2] if r.random() < 0.9]; scatter(oc, q, [('beehive', 0.6)] * int(r.integers(0, 5)) + [('crate_fruit', 0.7), ('crate_fruit', 0.7), ('bench', 0.8), ('barrelw', 0.5), ('flowers', 0.5), ('flowers', 0.5), ('washing', 1.2)], r)
        else: scatter(oc, q, [(['tree_maple', 'tree_oak', 'tree_birch', 'tree_plane'][r.integers(4)], 2.4) for _ in range(int(min(q.area / 90, 8)))] + [('shrub', 0.8)] * int(min(q.area / 60, 7)) + [('bench', 0.9), ('washing', 1.3), ('flowers', 0.6), ('flowers', 0.6), ('patio', 1.2)], r)
        G_.append(k)
    B_ = shapely.union_all(beds) if beds else sg.Polygon(); P_ = shapely.union_all(paths) if paths else sg.Polygon(); green = green.difference(B_).difference(P_); ground(court, lay, CURB, b['ang']); ground(green, 'grass', CURB, b['ang']); LAWN.append((green, 0.8)); ground(B_, 'dirt', CURB, b['ang']); ground(P_, 'sand', CURB, b['ang'])
    for q in geoms(court.difference(slim)):
        if q.area > 50: scatter(oc, q, [('car', 2.4)] * int(min(q.area / 90, 3)) + [('lamp_old', 0.6), ('wheelie', 0.6), ('wheelie', 0.6), ('bikerack', 1.0), ('barrelw', 0.5), ('crate', 0.6), ('boxes', 0.6), ('planter', 0.8), ('dumpster', 1.4)], r)
    return G_
# ------------------------------------------------------------ the blocks
MIN = ablock(0, 0); MKT = ablock(139, 158); COL = ablock(138, 222); WALLR = {id(b) for b in AB if b['dist'] == 'oldcity' and pol(b['poly'].centroid.coords[0])[0] > 200}
ring_ = TOWNS['alder']['core']; WLINE = ring_.buffer(-(6.1 + 2.1 + 3.0 + 1.6)); BANK = ring_.difference(WLINE.buffer(-(1.6 + 5.0)))      # the city wall stands three metres behind the pavement, a grass bank inside
def aspec(b):
    def f(S, e): return None if e['name'] == 'Wall Road' else AW.get(e['name'], AW['lane'])
    return f
for b in AB:
    if b['dist'] != 'oldcity': continue
    r = np.random.default_rng(int(7000 + pol(b['poly'].centroid.coords[0])[1] * 3 + pol(b['poly'].centroid.coords[0])[0])); keep = BANK if id(b) in WALLR else None
    if b is MKT: MK_ = OT.market_plan(b, sides_of(biggest(b['inner'])), street_by); keep = MK_['open']
    if b is MIN: b['yard'] = None; LOTS2[id(b)] = []; b['r'] = r; continue
    L = ring_rows(b, r, aspec(b), 11.0, keep, 0.75, 14.5, MK_['deep'] if b is MKT else None)
    if b is MKT:
        for S, d_ in MK_['lines']: row(b, S, 0.2, S.L - 0.2, AW['Market'], r, d_, L, None, 0.0, b['inner'].buffer(0.35), None, 0.0)
    b['yard'] = yards(b, L, r, [keep] if keep is not None else []); LOTS2[id(b)] = L; AL += L; b['r'] = r
print('Aldermoor: lots', len(AL), round(time.time() - t0, 1), 's', flush=True)
AN = lambda r, a: ap(r, a)
for l in AL: l.setdefault('shop', l['kind'].endswith('_shop'))
assign([l for l in AL if l['shop']], [('weapons', 'Bulwark Supply', 'shop41', AN(186, 60), 5.3), ('clothes', 'Thread Theory', 'shop43', AN(186, 195), 5.3), ('food', 'Kettle & Crumb', 'shop20', AN(110, 180), 5.3), ('food', 'Saffron House', 'shop17', AN(186, 110), 5.3), ('food', 'Slab Pizza', 'shop31', AN(186, 330), 5.3), ('clinic', 'Northlight Clinic', 'shop26', AN(250, 91), 5.3), ('pharmacy', 'Tidewell Pharmacy', 'shop04', AN(186, 170), 5.3), ('bank', 'Ledger Bank', 'shop13', AN(140, 134), 5.3), ('station', 'Aldermoor Police Station', 'shop45', AN(250, 180), 5.3), ('home', 'Blue Door Lodgings', 'shop18', AN(186, 290), 5.3)])
for b in AB:
    if b['dist'] == 'oldcity': build_lots(b, LOTS2[id(b)], ahouse, b['r'])
print('Aldermoor: houses', round(time.time() - t0, 1), 's', flush=True)
# ------------------------------------------------------------ the city wall, its gates, the market, the minster
WX_ = OT.city_wall(cell, H, WLINE, AC, town_edges('alder'), TOWNS['alder']['gate'], nodes, lights, prop, hy)
for b in AB:
    if id(b) in WALLR: w_ = b['inner'].intersection(BANK); ground(w_, 'grass', CURB, b['ang']); LAWN.append((w_, 0.7)); b.setdefault('gaps', []).append((w_, 'vacant')); b['res'].append(w_)
OCA = OCC['alder'] = Occ(TOWNS['alder']['zone'].buffer(20).bounds); OCA.paint(shapely.union_all([l['poly'] for l in AL])); OCA.paint(WLINE.exterior.buffer(1.9) if WLINE.geom_type == 'Polygon' else WLINE.boundary.buffer(1.9)); OCA.done()
for x_ in WX_: OCA.mark(*x_['p'], 7.5 if not x_['gate'] else 11.0)       # nothing grows in the gateways
doors_free(AL, OCA)
OT.market(cell, H, hy, MKT, MK_, prop, poi, lights, ground, OCA, np.random.default_rng(4), CURB)
MIN['paths'] = OT.minster_close(cell, H, hy, MIN, AC, prop, poi, lights, ground, LAWN, YARDW, OCA, np.random.default_rng(6), CURB, gwall)
YL_ = []
for b in AB:
    if b['dist'] != 'oldcity' or b is MIN: continue
    alley_ways(b, b['r'], b['yard']); fill_gardens(b, OCA, b['r']); al_ = shapely.union_all([sg.LineString([p + n * 0.2, p - n * 15.0]).buffer(w / 2, cap_style='flat') for p, n, w in b.get('alleys', [])]) if b.get('alleys') else sg.Polygon(); more = [MK_['open']] if b is MKT else []
    YL_ += yard_life(b, OCA, b['r'], 'setts' if (b is MKT or b['r'].random() < 0.6) else 'plaza', more + ([b['inner'].intersection(BANK)] if id(b) in WALLR else []))
print('Aldermoor: yards', round(time.time() - t0, 1), 's', {k: YL_.count(k) for k in set(YL_)}, flush=True)
# ------------------------------------------------------------ outside the wall: villas in their gardens, terraces of brick
VW = dict(villa=1.0)
def vhouse(l, r):
    k = int(r.integers(4)); w = l['w']; slate, tile = SLATE[r.integers(5)], TILESN[r.integers(6)]; B = dict(signs=ASIGN, stacks=2, floors=int(r.choice([1, 1, 2])), door=1, tiles=slate if r.random() < 0.6 else tile); l['sill'] = 0.35; l['free'] = 'side'
    if k < 2: B.update(main='brick_bay', ground=('georgian_door', 'brick_bay'), roof=['along', 'hip'][r.integers(2)], slope=float(r.uniform(0.9, 1.15)), dormers=int(r.integers(0, 3)))
    elif k == 2: B.update(main='stone_sash', ground=('georgian_door', 'stone_sash'), roof='hip', slope=float(r.uniform(0.6, 0.8)), clad=('ashlar', STONEG) if r.random() < 0.6 else ('buff', None), dormers=int(r.integers(0, 2)))
    else: B.update(main='timber_frame', ground=('house_door', 'cottage_case'), roof='along', slope=float(r.uniform(1.0, 1.3)), jetty=0.35, dormers=int(r.integers(0, 2)), floors=1)
    return B
for b in AB:
    if b['dist'] != 'villas': continue
    r = np.random.default_rng(int(9000 + b['poly'].area)); g = biggest(b['inner']); S_, K = sides_of(g); L = []; paved = []; b['r'] = r
    S = min(S_, key=lambda s: min(abs(np.hypot(*(s.pt(s.L / 2) - AC)) - 318), 60) - s.L * 0.1); t = 5.0; HG = []      # the side towards the ring road
    deepth = float(np.median([sg.LineString([S.pt(q), S.pt(q) - S.at(q)[2] * 90]).intersection(g).length for q in np.linspace(S.L * 0.2, S.L * 0.8, 7)]))
    while t < S.L - 15:
        w = float(r.choice([7.6, 9.6, 11.4])) * r.uniform(0.97, 1.05); gap = r.uniform(5.0, 9.5); 
        if t + w + 4 > S.L: break
        p0, e, n = S.at(t + w / 2); sb = r.uniform(5.0, 7.0); d = r.uniform(9.0, 11.5); c = p0 - n * (sb + d / 2); q = sg.Polygon([c + e * u * w / 2 + n * v * d / 2 for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]); q = sg.polygon.orient(q, 1)
        if g.contains(q.buffer(1.0)):
            fr = sg.LineString([c - e * w / 2 + n * d / 2, c + e * w / 2 + n * d / 2]); l = dict(poly=q, kind='villa', w=w, front=fr, side=S, D=d, block=b, nogarden=True); L.append(l); HG.append((t, w, p0, e, n, sb, d, c)); 
        t += w + gap
    build_lots(b, L, vhouse, r); LOTS2[id(b)] = L; AL += L; OCA.paint(shapely.union_all([l['poly'].buffer(0.3) for l in L])) if L else None; OCA.done()
    for (t, w, p0, e, n, sb, d, c), l in zip(HG, L):
        B = l['B']; f = [q for q in B.get('fronts', []) if q[3].mid] or B.get('fronts', []); dr = f[0][0] if f else c + n * d / 2; path = sg.LineString([dr - n * 0.3, dr + n * (sb + 0.5)]).buffer(0.7, cap_style='flat'); paved.append(path); HOUSES.append((float(dr[0]), hy(*dr), float(dr[1]), yawof(n))); OCA.paint(path, 1)
        if r.random() < 0.55: dv = c + e * (w / 2 + 2.3) + n * (d / 2 - 2.5); dq = sg.LineString([dv - n * 3, dv + n * (sb + 3.2)]).buffer(1.5, cap_style='flat').intersection(g); paved.append(dq); OCA.paint(dq, 1); r.random() < 0.7 and park(dv + n * 1.0, n if r.random() < 0.5 else -n)
        kind = ['hedge', 'hedge', 'wall', 'picket'][r.integers(4)]; W_ = w + 6
        for u in np.arange(-W_ / 2 + 1, W_ / 2, 2.0 if kind == 'hedge' else 2.4):
            q = p0 + e * u - n * 0.45
            if kind != 'wall' and not any(v.buffer(0.7).contains(sg.Point(q)) for v in paved[-2:]) and g.contains(sg.Point(q)): prop(kind, *q, yawof(n), 1.0, hy(*q)); OCA.mark(*q, 1.0)
        if kind == 'wall':
            for a_, c_ in ((-W_ / 2, float((dr - p0) @ e) - 1.0), (float((dr - p0) @ e) + 1.0, w / 2 + 0.4)): c_ - a_ > 1 and gwall(p0 + e * a_ - n * 0.3, p0 + e * c_ - n * 0.3, 0.75, 0.3, GWB if r.random() < 0.5 else GWM)
        for sgn in (-1, 1): q0, q1 = c + e * sgn * (w / 2 + 3.0) - n * (d / 2 - 4), c + e * sgn * (w / 2 + 3.0) - n * (min(deepth - sb - 1.2, d / 2 + 24)); r.random() < 0.6 and g.contains(sg.LineString([q0, q1])) and gwall(q0, q1, 1.6, 0.26, GWB)
        bk = sg.Polygon([c + e * u - n * v for u, v in ((-w / 2 - 2, d / 2 + 1), (w / 2 + 2, d / 2 + 1), (w / 2 + 2, d / 2 + 17), (-w / 2 - 2, d / 2 + 17))]).intersection(g); fg = sg.Polygon([p0 + e * u - n * v for u, v in ((-w / 2 - 2, 1.0), (w / 2 + 2, 1.0), (w / 2 + 2, sb - 0.6), (-w / 2 - 2, sb - 0.6))])
        for q in geoms(bk): b.setdefault('gardens', []).append((q, l))
        scatter(OCA, fg, [('shrub', 0.8), ('shrub', 0.8), ('flowers', 0.6), ('lavender', 0.6), ('flowerbed', 0.9)] + ([('tree_birch', 1.8)] if r.random() < 0.3 else []), r)
    fill_gardens(b, OCA, r); PV = shapely.union_all(paved).intersection(g) if paved else sg.Polygon(); ground(PV, 'concrete', CURB, b['ang']); ground_rest(b, 'grass', [PV]); hd = [l['poly'] for l in L]; scatter(OCA, g, [(['tree_oak', 'tree_maple', 'tree_birch', 'tree_plane', 'tree_spruce'][r.integers(5)], 3.0) for _ in range(int(g.area / 260))], r)
shop_fronts(AL, OCA, ra); dress_streets('alder', OCA, ra, shapely.union_all([sg.Point(x_['p']).buffer(9.5 if x_['gate'] else 5.5) for x_ in WX_]))
print('Aldermoor: streets', round(time.time() - t0, 1), 's  props', sum(len(v) for c_ in cells.values() for v in c_.props.values()), flush=True)
