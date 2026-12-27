# ============================================================ a place beside a road: a local frame with everything one builds on it (read by county_sites.py and county_coast.py)
import casinos as CS, oldtown as OT
ts_ = time.time(); WAYS = LAND.setdefault('ways', []); SOFT = ('dirt', 'sand', 'dry'); T_ = CS.T_; SLT = ['#3f4449', '#4a4c4e', '#43474c']; TIL = ['#7a4f3c', '#6e4a3a', '#85604a', '#5d4a40']; SG48 = ['shop48']; NOFOOD = ['shop49', 'shop20', 'shop11']
STN, STN2 = Mat('#8f8674', 0.92, 0, 'stone'), Mat('#7f7767', 0.92, 0, 'stone'); SLR = Mat('#454a4f', 0.85, 0, 'shingle'); TIN = Mat('#7d837f', 0.5, 0, 'corrugated'); WOOD_, WOODD = Mat('#7b664c', 0.9, 0, 'planks'), Mat('#5a4938', 0.92, 0, 'planks'); WTT = Mat('#c4c6c2', 0.5, 0, 'smooth'); CONC_ = Mat('#8f8b82', 0.9, 0, 'concrete'); STEELP = Mat('#5b5f60', 0.6, 0, 'paintworn'); CRM_ = Mat('#d9d0b8', 0.75, 0, 'smooth'); GRNB = Mat('#22463a', 0.65, 0, 'paintworn')
class Place:
    """Local frame of a site: x to the right, y away from the road, seen from the road; the front line is y = 0"""
    def __init__(s, S, up=0.0, b=None): s.S = S; s.up = up; s.b = b; s.laid = []; s.n = np.array(S['n'], float); s.n /= np.hypot(*s.n); s.e = np.array([s.n[1], -s.n[0]]); s.f = np.array(S['front'], float); s.y = S['y']; s.yaw = yawof(s.n); s.r = np.random.default_rng(int(S.get('seed', 0)) * 7 + int(abs(S['x'] * 3 + S['z']))); s.busy = []; b is None and LEVEL.append(S['poly'].buffer(9.0)); s.hh = lambda x, y: float(H(*s.at(x, y))) + up
    def at(s, x, y): return s.f + s.e * x - s.n * y
    def poly(s, P): return sg.Polygon([s.at(*p) for p in P]).buffer(0)
    def box(s, x0, x1, y0, y1): return s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def prop(s, kind, x, y, t=0.0, sc=1.0, dy=0.0, tint=(1, 1, 1)): p = s.at(x, y); prop(kind, *p, s.yaw + t, sc, float(H(*p)) + s.up + dy, tint)
    def many(s, L): [s.prop(*q) for q in L]
    def site(s, x=0.0, y=0.0, t=0.0): p = s.at(x, y); return CS.Site(cell(*p), p, float(H(*p)) + s.up, s.yaw + t)
    def lay(s, q, layer, lift=0.05, bare=True):
        """Ground of a yard or a drive: never on the road itself, never under a house"""
        if s.b is not None:                                  # in a town everything lies on one level: what comes later is cut out of what is there
            q = q.intersection(s.b['inner']).difference(shapely.union_all(s.busy + s.b.setdefault('laid', [sg.Polygon()]))); s.b['laid'].append(q.buffer(0.001)); s.b.setdefault('gaps', []).append((q, 'paved')); ground(q, layer, CURB, math.atan2(s.e[1], s.e[0])); return q
        q = q.difference(shapely.union_all([rural.buffer(-0.12)] + s.busy)); LEVEL.append(q.buffer(4.0)); WAYS.append(q); BARE.append(q) if bare else None; ground(q, layer, lift, math.atan2(s.e[1], s.e[0])); layer in SOFT and LAND.setdefault('soft', []).append((q, layer)); return q
    def drive(s, x, y1, w=3.2, layer='dirt', flare=1.6):
        """from the road to the depth y1"""
        o = s.S.get('off', 8) + 1.2; return s.lay(s.poly([(x - w / 2 - flare, -o), (x + w / 2 + flare, -o), (x + w / 2, -o + 3.2), (x + w / 2, y1), (x - w / 2, y1), (x - w / 2, -o + 3.2)]), layer, 0.04)
    def house(s, x, y, w, d, t=0.0):
        c = s.at(x, y); R_ = house(cell(*c), c, s.yaw + t, w, d, (lambda x, z: H(x, z) + s.up) if s.up else H, s.r); BUILD.append((R_['plan'], dict(y0=R_['y0'], top=R_['y0'] + 7, main='house'))); s.busy.append(R_['plan'].buffer(-0.3)); HOUSES.append((float(R_['door'][0]), float(H(*R_['door'])) + s.up, float(R_['door'][1]), s.yaw + t)); s.b is not None and s.b['cut'].append(R_['plan']); return R_
    def loc(s, p): d = np.asarray(p, float) - s.f; return float(d @ s.e), float(-d @ s.n)
    def lot(s, x, y, w, d, make, poi_=None, shop=False):
        """A house in the manner of the old towns (emit), with a room to walk into if it is a shop"""
        q = s.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + d), (x - w / 2, y + d)]); l = dict(poly=q, front=sg.LineString([s.at(x + w / 2, y), s.at(x - w / 2, y)]), kind='cottage', w=w, free='side', shop=shop)
        if poi_: l['poi'] = poi_
        b = dict(fp=[], cut=[], poly=s.S['poly'], inner=s.S['poly'], ang=math.atan2(s.e[1], s.e[0])); f = lambda l_, r_: {**make(l_, r_), 'y0': s.hh(x, y) + ((0.06 if s.up else 0.10) if shop else 0.30)}; build_lots(b, [l], f, s.r); s.busy.append(q.buffer(-0.3)); s.b is not None and s.b['cut'].append(q)
        if not shop: p = s.at(x, y); HOUSES.append((float(p[0] + s.n[0] * 1.6), float(H(*p)) + s.up, float(p[1] + s.n[1] * 1.6), s.yaw))
        return l
    def fence(s, kind, pts, gaps=(), inset=0.0):
        """Hedge, boards, wall ... along a line of local points; gaps = [(x, y, half width)]"""
        st = dict(hedge=2.0, fence_wood=2.4, fence_post=2.4, picket=2.4, wall=4.0, hedgerow=3.8, fence_chain=3.0)[kind]
        for a, b in zip(pts, pts[1:]):
            A, B = np.array(a, float), np.array(b, float); L_ = np.hypot(*(B - A)); n = max(1, int(math.ceil(L_ / st - 0.05)) if 'hedge' in kind else int(round(L_ / st))); d = (B - A) / L_; t = math.atan2(-d[1], d[0])
            for i in range(n):
                u0, u1 = L_ * i / n, L_ * (i + 1) / n; m = A + d * (u0 + u1) / 2
                if any(np.hypot(m[0] - g[0], m[1] - g[1]) < g[2] + st * 0.45 for g in gaps): continue
                p = s.at(*m)
                if rural.distance(sg.Point(p)) < 0.6: continue
                if kind == 'wall': gwall(s.at(*(A + d * u0)), s.at(*(A + d * u1)), 0.95, 0.40)
                else: s.prop(kind, m[0], m[1], t, 1.0, -0.04)
    def board(s, x, y, text, sub='', w=2.4, h=0.95, col=None, z=0.85, t=0.0):
        """A painted name board on two posts beside the drive"""
        Z = s.site(x, y, t); M = Z.M; M.box((-w / 2, -0.03, z), (w / 2, 0.03, z + h), 0.01, col or GRNB); [M.box((u - 0.05, 0.03, -0.5), (u + 0.05, 0.12, z + h + 0.08), 0, WOODD) for u in (-w * 0.36, w * 0.36)]; CS.letters(M, text, 'PlayfairSC', h * (0.40 if sub else 0.46), (0, -0.036, z + h * (0.46 if sub else 0.30)), CRM_, None, 0.0, fit=w * 0.88); sub and CS.letters(M, sub, 'Oswald', h * 0.20, (0, -0.036, z + h * 0.14), CRM_, None, 0.0, fit=w * 0.84); Z.o.cbox(Z.w(0, 0.07, z), (w * 0.42, z, 0.06), Z.yaw); CS.to(Z, 'trim')
    def clear(s, x, y, r): p = sg.Point(s.at(x, y)); return all(q.distance(p) > r for q in s.busy) and rural.distance(p) > 2.0
    def green(s, L, x0, x1, y0, y1, keep=()):
        """Trees and shrubs of a garden"""
        for kind, n, sc in L:
            for _ in range(n):
                for _t in range(9):
                    x, y = s.r.uniform(x0, x1), s.r.uniform(y0, y1); rad = 3.2 if kind.startswith('tree') else 0.9
                    if s.clear(x, y, rad) and all(q.distance(sg.Point(s.at(x, y))) > 0.8 for q in keep): s.prop(kind, x, y, s.r.uniform(0, 6.28), sc * s.r.uniform(0.85, 1.15), -0.05); break
def cottagelook(l, r):
    k = int(r.integers(4)); st = r.random() < 0.55; B = dict(signs=NOFOOD, stacks=int(r.integers(1, 3)), door=1, floors=int(r.choice([0, 0, 1])), roof='along', slope=float(r.uniform(0.95, 1.2)), dormers=int(r.integers(0, 3)), tiles=SLT[r.integers(3)] if r.random() < 0.6 else TIL[r.integers(4)])
    if k == 0: B.update(main='timber_frame', ground=('house_door', 'cottage_case'), floors=1, jetty=0.30)
    elif k == 1: B.update(main='stone_sash', ground=('georgian_door', 'stone_sash'), floors=1, slope=float(r.uniform(0.7, 0.9)), dormers=0)
    else: B.update(main='cottage_case', ground=('house_door', 'cottage_case'))
    return B
def gable(M, x0, x1, y0, y1, z, rise, mat, wall, ov=0.35, t=0.12):
    """A pitched roof over a rectangle, ridge along y, with the two triangles of wall below it"""
    xm = (x0 + x1) / 2; w = (x1 - x0) / 2; e = ov * rise / w; r_ = [(xm, y0 - ov, z + rise), (xm, y1 + ov, z + rise)]
    for s in (-1, 1):
        a, b = (xm + s * (w + ov), y0 - ov, z - e), (xm + s * (w + ov), y1 + ov, z - e); Q = (a, b, r_[1], r_[0]) if s > 0 else (b, a, r_[0], r_[1]); M.quad(*Q, mat); U = [(q[0], q[1], q[2] - t) for q in Q]; M.quad(*U[::-1], wall); M.quad(U[0], U[1], Q[1], Q[0], wall)
        for p, q in ((Q[1], Q[2]), (Q[3], Q[0])): M.quad((p[0], p[1], p[2] - t), (q[0], q[1], q[2] - t), q, p, wall)
    M.add([(x0, y0, z), (x1, y0, z), (xm, y0, z + rise)], [(0, 1, 2)], False, wall); M.add([(x0, y1, z), (x1, y1, z), (xm, y1, z + rise)], [(2, 1, 0)], False, wall)
def roofsolid(S, x0, x1, y0, y1, z, rise, ov=0.35): xm = (x0 + x1) / 2; [S.o.solid([S.w(*p) for p in ((xm + s * ((x1 - x0) / 2 + ov), y0 - ov, z), (xm + s * ((x1 - x0) / 2 + ov), y1 + ov, z), (xm, y1 + ov, z + rise), (xm, y0 - ov, z + rise))], (0, 1, 0)) for s in (-1, 1)]
def booked(S, main):
    for q, top in getattr(S, 'fp', []): BUILD.append((q, dict(y0=S.y, top=top, main=main, bays=[], fronts=[])))
    return [q for q, _ in getattr(S, 'fp', [])]
def church(P, y=12.0, D=36.0):
    """A small stone church with a tower, in its churchyard"""
    r = P.r; kt = D - 1.5
    Z = P.site(2.0, y); M = Z.M; t = T_('#a39a86', 'ashlar'); CS.mass(Z, CS.rect(-3.9, 3.9, 4.6, 20.6), 0, 5.0, 'stone_lancet', t, 0.33, par=0.0, mat=STN); gable(M, -3.9, 3.9, 4.6, 20.6, 5.0, 4.9, SLR, STN); roofsolid(Z, -3.9, 3.9, 4.6, 20.6, 5.0, 4.9); CS.mass(Z, CS.rect(-2.4, 2.4, 0, 4.7), 0, 11.6, 'render_blank', t, 0.37, par=0.9, mat=STN); [M.box((x - 0.35, y - 0.35, 11.6), (x + 0.35, y + 0.35, 13.2), 0, STN) for x in (-2.15, 2.15) for y in (0.25, 4.45)]; M.add([(-2.2, 0.2, 12.0), (2.2, 0.2, 12.0), (2.2, 4.5, 12.0), (-2.2, 4.5, 12.0), (0, 2.35, 19.0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], False, SLR); M.tube([(0, 2.35, 18.9), (0, 2.35, 20.4)], 0.05, 5, STEELP, False); [M.box((sx * 3.9, y, 0), (sx * 4.5, y + 0.6, 3.4), 0, STN2) for sx in (-1, 1) for y in (4.6, 9.8, 15.0, 20.0)] if False else [M.box((min(sx * 3.9, sx * 4.5), y, -0.5), (max(sx * 3.9, sx * 4.5), y + 0.6, 3.4), 0, STN2) for sx in (-1, 1) for y in (4.6, 9.8, 15.0, 20.0)]
    [M.box((x - 0.55, y0, 8.0), (x + 0.55, y0 + 0.06, 10.2), 0, WOODD) for x in (0,) for y0 in (-0.05, 4.71)]; M.box((-0.85, -0.05, 0), (0.85, 0.0, 2.6), 0, WOODD); M.box((-1.15, -0.10, 0), (-0.85, 0.02, 2.9), 0, STN2); M.box((0.85, -0.10, 0), (1.15, 0.02, 2.9), 0, STN2); M.box((-1.15, -0.10, 2.6), (1.15, 0.02, 3.0), 0, STN2); CS.to(Z, 'roof'); P.busy += booked(Z, 'stone_lancet'); P.lay(P.box(1.1, 2.9, -8, y), 'setts', 0.05); P.fence('wall', [(-14, kt), (-14, 1.0), (14, 1.0), (14, kt), (-14, kt)], [(2.0, 1.0, 1.5)])
    [P.prop(['gravea', 'graveb', 'gravec'][r.integers(3)], x + r.normal(0, 0.15), yy + r.normal(0, 0.2), r.normal(0, 0.06) + math.pi * 0, 1.0, -0.03) for x in np.arange(-12.4, -3.8, 2.0) for yy in np.arange(6.0, kt - 2.5, 3.1) if r.random() < 0.82]; P.many([('tree_cypress', -13, 4, 0, 1.0), ('tree_cypress', 9.4, 8, 0, 1.1), ('tree_oak', 10.6, y + 15, 0, 1.2), ('bench', 7.4, y + 4, 1.57), ('lamp_old', 3.8, 3.0, 0), ('flowers', 0.4, y - 1.2, 0), ('flowers', 3.8, y - 1.2, 0)]); lights.append((*P.at(3.8, 3.0), 9.0, WARM_L, 0.7))
