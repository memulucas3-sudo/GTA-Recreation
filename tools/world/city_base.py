# ============================================================ helpers for everything that is built on the ground (runs inside city.py)
import specials2 as SP, fronts as SF
NZ = LY.NZ; WARM_L, COOL_L, SOD = (1.0, 0.78, 0.48), (0.86, 0.93, 1.0), (1.0, 0.62, 0.28); FIELDS = []; FLOATS = []; BARE = []; DOORS = []; LADD = []; SHIPO = CellOut()
rl = np.random.default_rng(77); POI = []; PARK = []; LAWN = []; BUILD = []; WATER = []; PADK = []
def geoms(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 0.5]
def poi(kind, name, p, yaw=0.0, **k): POI.append(dict(kind=kind, name=name, x=round(float(p[0]), 2), y=round(float(p[1]), 2), z=round(float(p[2]), 2), yaw=round(float(yaw), 3), **k))
def hy(x, z): return float(H(x, z)) + CURB
def wp(x, z): return np.array([float(v) for v in LY.warp(x, z)])
def blk(x, z): p = sg.Point(*wp(x, z)); return min(TB, key=lambda b: b['poly'].distance(p))
def park(p, d, kind=''): PARK.append((float(p[0]), float(p[1]), math.atan2(d[0], d[1]), kind))
for b in blocks: b['res'] = []; b['fp'] = []; b['cut'] = []; b['courts'] = []; b['layer'] = None; b.setdefault('inner', sg.Polygon())
FLAT = np.zeros(HF.shape, bool)
def flatten(poly, h, blend=6.0):
    """Level a site; the land around it eases into the new height over a few metres, so nothing ends in a step."""
    q = poly.buffer(blend + 3.0); x0, z0, x1, z1 = q.bounds; i0, i1 = max(int((x0 - X0) // HSTEP), 0), int((x1 - X0) // HSTEP) + 2; j0, j1 = max(int((z0 - Z0) // HSTEP), 0), int((z1 - Z0) // HSTEP) + 2; X, Z = np.meshgrid(np.arange(i0, i1) * HSTEP + X0, np.arange(j0, j1) * HSTEP + Z0); X, Z = X[:HF[j0:j1, i0:i1].shape[0], :HF[j0:j1, i0:i1].shape[1]], Z[:HF[j0:j1, i0:i1].shape[0], :HF[j0:j1, i0:i1].shape[1]]; inside = shapely.contains_xy(poly.buffer(3.05 if blend else 0.4), X, Z); W = HF[j0:j1, i0:i1]; F = FLAT[j0:j1, i0:i1]
    if blend: t = np.clip((shapely.distance(poly, shapely.points(X, Z)) - 3.05) / blend, 0, 1); k = (1 - t * t * (3 - 2 * t)); W[~F] = (W * (1 - k) + h * k)[~F]; LEVEL.append(poly)
    W[inside & (~F | shapely.contains_xy(poly.buffer(0.4), X, Z))] = h; F |= shapely.contains_xy(poly.buffer(0.4), X, Z)
def reserve(b, target, W, D, flat_=True):
    """Claim a W x D site on the street side of a block, nearest to a target point."""
    best = None; T = np.asarray(target, float)
    for g in geoms(b['inner'].difference(xshadow)):
        P = ccw(g.simplify(1.3)); n_ = len(P)
        for i in range(n_):
            a, c = P[i], P[(i + 1) % n_]; L_ = np.hypot(*(c - a))
            if L_ < W + 1.2: continue
            d = (c - a) / L_; n = np.array([d[1], -d[0]]); t = np.clip((T - a) @ d, W / 2 + 0.6, L_ - W / 2 - 0.6); p = a + d * t; q = sg.Polygon([p - d * W / 2, p + d * W / 2, p + d * W / 2 - n * D, p - d * W / 2 - n * D])
            if any(q.intersection(u).area > 1 for u in b['res']) or q.intersection(g).area < q.area * 0.93 or is_road(*(p - n * D * 0.5)): continue
            s = np.hypot(*(p - T))
            if best is None or s < best[0]: best = (s, p, n, d, q)
    if best is None: raise RuntimeError('no room for a site in block %d %s' % (b['id'], b['dist']))
    _, p, n, d, q = best; y = hy(*p); b['res'].append(q); flat_ and flatten(q, y - CURB); return p, y, yawof(n), q, n, d
def biggest(g): q = geoms(g); return max(q, key=lambda t: t.area) if q else None
def strip_ao(a, b_, w=1.25, k=0.9): L_ = np.hypot(*(b_ - a)); d = (b_ - a) / max(L_, 1e-6); n = np.array([d[1], -d[0]]); L_ > 0.6 and decal('ao', (a + b_) / 2 + n * w / 2, d, L_, w, (0, 0, 0), k, hy, split=12.0)
# ------------------------------------------------------------ generic lots
LOTW = {'downtown': (27, 42), 'midtown': (15, 27), 'oldquay': (9, 16), 'beach': (20, 34), 'northside': (18, 32), 'industrial': (26, 44)}; LOTD = {'downtown': 32, 'midtown': 20, 'oldquay': 14, 'beach': 24, 'northside': 17, 'industrial': 27}; GAPP = {'downtown': 0.05, 'midtown': 0.09, 'oldquay': 0.07, 'beach': 0.08, 'northside': 0.12, 'industrial': 0.14}
def cuts(a, b_, lo, hi, r): W = b_ - a; n = max(1, int(round(W / r.uniform(lo, hi)))); w = r.uniform(0.82, 1.22, n); return a + np.r_[0, np.cumsum(w / w.sum() * W)]
def lots(b, r):
    out = []; dist = b['dist']; free = b['inner'].difference(xshadow); free = free.difference(shapely.union_all(b['res']).buffer(0.35)) if b['res'] else free
    for g in geoms(free):
        if g.area < 90: continue
        c = (g.centroid.x, g.centroid.y); ang = b['ang']; L_ = af.rotate(g, -ang, origin=c, use_radians=True); x0, z0, x1, z1 = L_.bounds; D_, W_ = z1 - z0, x1 - x0; lo, hi = LOTW[dist]; dp = LOTD[dist] * r.uniform(0.92, 1.08); ct = None
        if D_ < dp * 1.75: rows = [(z0, z1)]
        elif D_ < 2 * dp + 9: m = (z0 + z1) / 2; rows = [(z0, m), (m, z1)]
        else: rows = [(z0, z0 + dp), (z1 - dp, z1)]; ct = (z0 + dp, z1 - dp)
        rc = []
        for a, q in rows: X = cuts(x0, x1, lo, hi, r); rc += [sg.box(X[i], a, X[i + 1], q) for i in range(len(X) - 1)]
        if ct:
            s = ct[1] - ct[0] > 13 and W_ > 2 * dp + 12; e = dp * 0.9 if s else 0
            if s:
                for xa, xb in ((x0, x0 + e), (x1 - e, x1)): Z = cuts(*ct, lo, hi, r); rc += [sg.box(xa, Z[i], xb, Z[i + 1]) for i in range(len(Z) - 1)]
            q = af.rotate(sg.box(x0 + e, ct[0], x1 - e, ct[1]).intersection(L_), ang, origin=c, use_radians=True); q.area > 60 and b['courts'].append(q)
        for q in rc:
            p = biggest(q.intersection(L_))
            if p is None or p.area < 60: continue
            p = next((t for t in (p.simplify(k) for k in (0.9, 0.45, 0.2)) if t.difference(L_.buffer(0.05)).area < 1.5), p); m = p.minimum_rotated_rectangle.exterior.coords; w = min(math.dist(m[0], m[1]), math.dist(m[1], m[2])); out.append(af.rotate(p, ang, origin=c, use_radians=True)) if w > 5.5 and p.geom_type == 'Polygon' else None
    return out
def gaplot(b, p, r):
    """Something other than a building: parking, a garden, a court or a vacant plot."""
    k = {'industrial': 'parking', 'downtown': 'garden'}.get(b['dist']) or ['parking', 'garden', 'court', 'vacant'][r.integers(4)]; c = p.centroid; m = np.array(p.minimum_rotated_rectangle.exterior.coords)[:-1]; e0, e1 = m[1] - m[0], m[2] - m[1]; (u, W_), (v, D_) = sorted([(e / np.hypot(*e), np.hypot(*e)) for e in (e0, e1)], key=lambda t: -t[1]); C = np.array([c.x, c.y]); inn = p.buffer(-1.2)
    if min(W_, D_) < 13 and k == 'court': k = 'garden'
    b['gaps'] = b.get('gaps', []) + [(p, k)]; ground(p, {'parking': 'asphalt_old', 'garden': 'grass', 'court': 'asphalt', 'vacant': 'dirt'}[k], CURB, b['ang'])
    if k == 'parking':
        for s in np.arange(-W_ / 2 + 2, W_ / 2 - 1.5, 2.8):
            for e_ in (-1, 1):
                q = C + u * (s + 1.4) + v * e_ * (D_ / 2 - 3.2); decal('paint', C + u * s + v * e_ * (D_ / 2 - 3.2), v, 5.0, 0.1, WHITE_, 0.8, hy, rep=True)
                if inn.contains(sg.Point(q).buffer(1.2)) and r.random() < 0.62: park(q, v * e_ * (1 if r.random() < 0.6 else -1))
        q = C + u * (W_ / 2 - 1.6); prop('booth', *q, yawof(-u)); prop('lamp_street', *(C - u * (W_ / 2 - 1.0)), yawof(u)); lights.append((*(C - u * (W_ / 2 - 3.0)), 13, (1.0, 0.8, 0.52), 0.8))
    elif k == 'garden':
        LAWN.append((p, 0.8)); tr = [np.array([r.uniform(p.bounds[0], p.bounds[2]), r.uniform(p.bounds[1], p.bounds[3])]) for _ in range(26)]; got = []
        for t in tr:
            if inn.buffer(-1).contains(sg.Point(t)) and all(np.hypot(*(t - g_)) > 5.5 for g_ in got): got.append(t); prop(['tree_plane', 'tree_maple', 'tree_birch'][r.integers(3)], *t, r.uniform(0, 6.28), r.uniform(0.55, 0.85), hy(*t))
        [prop('bench', *(C + u * s + v * 1.4), yawof(-v), 1, hy(*(C + u * s))) for s in (-4, 4)]; prop('lamp_park', *(C + v * 2.2), 0, 1, hy(*C)); lights.append((*C, 9, (1.0, 0.8, 0.52), 0.7)); [prop('flowerbed', *(C + u * s - v * 2.0), yawof(v), 1, hy(*(C + u * s))) for s in (-6, -2, 2, 6) if inn.contains(sg.Point(C + u * s - v * 2))]
    elif k == 'court':
        w2, d2 = min(W_ - 3, 24) / 2, min(D_ - 3, 13.5) / 2; [decal('paint', C + v * e_ * d2, u, w2 * 2, 0.09, WHITE_, 0.9, hy, rep=True) for e_ in (-1, 0, 1) if e_]; [decal('paint', C + u * e_ * w2, v, d2 * 2, 0.09, WHITE_, 0.9, hy, rep=True) for e_ in (-1, 0, 1)]; [prop('hoop', *(C + u * e_ * (w2 + 0.4)), yawof(-u * e_), 1, hy(*(C + u * e_ * w2))) for e_ in (-1, 1)]; [prop('fence_chain', *(C + v * e_ * (D_ / 2 - 0.5) + u * s), yawof(v), 1, hy(*(C + u * s))) for e_ in (-1, 1) for s in np.arange(-W_ / 2 + 2, W_ / 2 - 1, 3.0) if abs(s) > 2]; prop('lamp_street', *(C + v * (D_ / 2 - 0.9)), yawof(-v), 1); lights.append((*C, 15, (1.0, 0.9, 0.74), 0.8)); prop('bench', *(C - v * (D_ / 2 - 1.4)), yawof(v), 1)
    else: LAWN.append((p, 0.9)); [prop(k_, *q, r.uniform(0, 6.28)) for k_ in ('rubble', 'rubble', 'tyres', 'mattress', 'pallet', 'trash', 'trash', 'shrub', 'shrub', 'shrub', 'barrel', 'planks', 'trolley') for q in (np.array([r.uniform(p.bounds[0], p.bounds[2]), r.uniform(p.bounds[1], p.bounds[3])]),) if inn.contains(sg.Point(q))]
# ------------------------------------------------------------ houses
HOUSES = []
def suburb(b, r):
    free = b['inner'].difference(shapely.union_all(b['res']).buffer(0.4)) if b['res'] else b['inner']; free = free.difference(xshadow)
    for g in geoms(free):
        if g.area < 300: LAWN.append((g, 0.7)); ground(g, 'grass', CURB); continue
        c = (g.centroid.x, g.centroid.y); ang = b['ang']; L_ = af.rotate(g, -ang, origin=c, use_radians=True); x0, z0, x1, z1 = L_.bounds; D_ = z1 - z0; two = D_ > 44; paved = []; sh = lambda x, z: np.array(af.rotate(sg.Point(x, z), ang, origin=c, use_radians=True).coords[0]); fpx = []
        for side in ((-1, 1) if two else (-1,)):
            X = cuts(x0 + 1, x1 - 1, 19, 25, r); dep = D_ / 2 if two else D_
            for i in range(len(X) - 1):
                xm, lw_ = (X[i] + X[i + 1]) / 2, X[i + 1] - X[i]; ln = L_.intersection(sg.LineString([(xm, z0 - 5), (xm, z1 + 5)]))
                if ln.is_empty: continue
                zf = ln.bounds[1] if side < 0 else ln.bounds[3]; hd = r.uniform(7.6, 9.4); hwid = min(lw_ - 4.2, r.uniform(11.5, 15.5)); sb = r.uniform(6.2, 8.2)
                foot = sg.box(xm - hwid / 2 - 0.5, min(zf - side * (sb + hd + 1), zf - side * (sb - 1.5)), xm + hwid / 2 + 0.5, max(zf - side * (sb + hd + 1), zf - side * (sb - 1.5)))
                if dep < sb + hd + 4 or not L_.contains(foot): continue
                hc = sh(xm, zf - side * (sb + hd / 2)); n = sh(xm, zf) - sh(xm, zf - side); n = n / np.hypot(*n); yaw = yawof(n); u = np.array([n[1], -n[0]]); o = cell(*hc); R_ = house(o, hc, yaw, hwid, hd, H, r); b['cut'].append(R_['plan']); fw_ = af.rotate(foot, ang, origin=c, use_radians=True); fpx.append(fw_); b['fp'].append(fw_); BUILD.append((fw_, dict(y0=R_['y0'], top=R_['y0'] + 7, main='house')))
                fr = sh(xm, zf); dr_ = R_['door']; q = dr_ + n * max((fr - dr_) @ n, 0.1); path = sg.LineString([dr_ - n * 0.8, q]).buffer(0.65, cap_style='flat'); paved.append(path); HOUSES.append((float(dr_[0]), hy(*dr_), float(dr_[1]), yaw))
                if R_['garage'] is not None: gx_ = R_['garage']; q = gx_ + n * max((fr - gx_) @ n, 0.5); paved.append(sg.LineString([gx_ - n * 0.1, q]).buffer(2.3, cap_style='flat')); r.random() < 0.6 and park(gx_ + n * 3.2, n if r.random() < 0.3 else -n)
                style = r.integers(4); kind = ['hedge', 'picket', 'fence_wood', 'hedge'][style]; stp = {'hedge': 2.0, 'picket': 2.4, 'fence_wood': 2.4}[kind]; bz = zf - side * (dep - 0.6)
                for xe in ((X[i] + 0.15,) if i else ()) + (() if i < len(X) - 2 else ()):
                    for t in np.arange(sb - 1, dep - 1.4, stp): s_ = sh(xe, zf - side * (t + stp / 2)); L_.contains(sg.Point(xe, zf - side * (t + stp / 2))) and prop(kind, *s_, yaw + math.pi / 2, 1.0, hy(*s_))
                if side < 0 or not two:
                    for t in np.arange(X[i], X[i + 1] - stp * 0.6, 2.4): s_ = sh(t + 1.2, bz); L_.contains(sg.Point(t + 1.2, bz)) and prop('fence_wood', *s_, yaw, 1.0, hy(*s_))
                s_ = fr - n * 0.35 + u * (1.5 if r.random() < 0.5 else -1.5); prop('mailbox', *s_, yaw, 1.0, hy(*s_)); s_ = hc - n * (hd / 2 + 1.2) + u * r.uniform(-4, 4); prop('wheelie', *s_, yaw + r.normal(0, 0.3), 1.0, hy(*s_), [(0.12, 0.3, 0.16), (0.1, 0.16, 0.3)][r.integers(2)])
                byd = lambda f, e_: hc - n * (hd / 2 + 2.0 + f * max(dep - sb - hd - 5, 1)) + u * e_ * hwid * 0.42
                if r.random() < 0.2 and dep - sb - hd > 9: s_ = byd(0.45, 0); fp_ = sg.LineString([s_ - u * 3.4, s_ + u * 3.4]).buffer(1.9); flat(o.trim, fp_, hy(*s_) + 0.06, Mat('#3fb0c4', 0.03)); ring(o.trim, ccw(fp_.simplify(0.15)), hy(*s_), [(0, -0.3), (0, 0.12), (-0.0, 0.14), (0.45, 0.14), (0.45, -0.3)][::-1], Mat('#cfc9bb', 0.8, 0, 'stone')); b['fp'].append(fp_.buffer(0.6)); [prop('lounger', *(s_ + n * 3.2 + u * e_), yaw, 1.0, hy(*s_)) for e_ in (-1.2, 0.9)]
                else:
                    for k_ in r.permutation(['shed', 'trampoline', 'swing', 'bbq', 'patio', 'veg', 'washing', 'gnome'])[:3]: s_ = byd(r.uniform(0.15, 0.95), r.uniform(-1, 1)); g.buffer(-1.5).contains(sg.Point(s_)) and (prop(str(k_), *s_, yaw + r.integers(4) * math.pi / 2, 1.0, hy(*s_)), b['fp'].append(sg.Point(s_).buffer(1.6)))
                for _ in range(3): s_ = byd(r.uniform(0.2, 1), r.uniform(-1.1, 1.1)) if r.random() < 0.6 else fr - n * r.uniform(1.6, sb - 2.5) + u * r.uniform(-1, 1) * lw_ * 0.42; pt = sg.Point(s_); (not any(f_.buffer(1.4).contains(pt) for f_ in fpx + paved[-2:] + b['fp'][-3:]) and g.contains(pt)) and prop(['tree_maple', 'tree_birch', 'tree_plane', 'tree_cypress', 'tree_maple'][r.integers(5)], *s_, r.uniform(0, 6.28), r.uniform(0.5, 0.9), hy(*s_))
                for e_ in np.linspace(-hwid / 2 + 0.8, hwid / 2 - 0.8, 7): s_ = hc + n * (hd / 2 + 0.75) + u * e_; pt = sg.Point(s_); not any(q_.buffer(0.5).contains(pt) for q_ in paved[-2:]) and np.hypot(*(s_ - dr_)) > 3.0 and prop(['shrub', 'flowers', 'shrub', 'lavender'][r.integers(4)], *s_, r.uniform(0, 6.28), r.uniform(0.6, 1.0), hy(*s_))
        PV = shapely.union_all(paved).intersection(g) if paved else sg.Polygon(); ground(PV, 'concrete', CURB, ang); gr = g.difference(PV); LAWN.append((gr.difference(shapely.union_all(fpx)) if fpx else gr, 0.85)); ground(gr.difference(shapely.union_all([f_.buffer(-0.45) for f_ in b['cut']])) if b['cut'] else gr, 'grass', CURB, ang); b['pave'] = shapely.union_all([b.get('pave', sg.Polygon()), PV])
# ------------------------------------------------------------ wires, with or without bulbs
def wire(p, q, sag, r=0.012, bulbs=0, n=7, mat=None):
    p, q = np.asarray(p, float), np.asarray(q, float); o = cell(*((p + q) / 2)[[0, 2]]); t = np.linspace(0, 1, n); P = p + (q - p) * t[:, None]; P[:, 1] -= sag * 4 * t * (1 - t); M = Mesh(); M.tube(P * (1, 1, 1), r, 3, mat or rk.BLK, False)
    for k in range(bulbs): s_ = (k + 0.5) / bulbs; c = p + (q - p) * s_; c[1] -= sag * 4 * s_ * (1 - s_) + 0.09; M.sphere(0.055, 4, c, mat=SP.GLW)
    V = M.v; M.v = [np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1) for v in V]; put(o.trim, kit_arrays(M), (0, 0, 0))     # points already are in game space
