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
row.__globals__['apick'] = apick                              # the rows come from county_rows.py and choose their houses with this unless told otherwise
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
assign([l for l in AL if l['shop']], [('weapons', 'Bulwark Supply', 'shop41', AN(186, 60), 5.3), ('clothes', 'Thread Theory', 'shop43', AN(186, 195), 5.3), ('food', 'Kettle & Crumb', 'shop20', AN(110, 180), 5.3), ('food', 'Saffron House', 'shop17', AN(186, 110), 5.3), ('food', 'Slab Pizza', 'shop31', AN(186, 330), 5.3), ('clinic', 'Northlight Clinic', 'shop26', AN(250, 91), 5.3), ('pharmacy', 'Tidewell Pharmacy', 'shop04', AN(186, 170), 5.3), ('bank', 'Ledger Bank', 'shop13', AN(140, 134), 5.3), ('station', 'Aldermoor Police Station', 'shop57', AN(250, 180), 5.3), ('home', 'Blue Door Lodgings', 'shop18', AN(186, 290), 5.3)])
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
